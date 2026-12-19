"""Reconcile the published 1831–1850 NFS outlines on a common land mask.

Run from the repository root with Shapely 2.1+ and pyproj.
Distances and tolerances below are in metres in the projected CRS.
"""
import base64
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import re
import unicodedata

from pyproj import Transformer
from shapely import make_valid, set_precision, transform as transform_coords, union_all, voronoi_polygons
from shapely.geometry import MultiPoint, Point, mapping, shape
from shapely.ops import transform
from shapely.strtree import STRtree

DATA = Path("historical/nfs")
GRID = 10
GAP_RADIUS = 6_000
ANCHOR_RADIUS = 24_000
MAX_DISTANCE_FROM_KAZA = 60_000
TO_METRES = Transformer.from_crs(4326, 3035, always_xy=True).transform
TO_WGS84 = Transformer.from_crs(3035, 4326, always_xy=True).transform
ALIASES = {
    "boyabad": "boyabat",
    "milasmesudiye": "milas",
    "vezirkopru": "kopru",
}
DISTRICT_CORRECTIONS = ("corum-fihrist-sinirlari", "aglasun-1831-1847-sinir-taslak")


def kaza_key(name):
    value = unicodedata.normalize("NFKD", name.lower().replace("ı", "i"))
    key = "".join(c for c in value if c.isalnum())
    return ALIASES.get(key, key)


def unpack(name):
    return json.loads(gzip.decompress(base64.b64decode((DATA / (name + ".txt")).read_bytes())))


def parts(geometry, kind):
    if geometry.is_empty:
        return
    if geometry.geom_type == kind:
        yield geometry
    elif hasattr(geometry, "geoms"):
        for member in geometry.geoms:
            yield from parts(member, kind)


def merge(geometries):
    return union_all(list(geometries), grid_size=GRID)


def polygons(geometry):
    return merge(parts(geometry, "Polygon"))


def project(geometry):
    return set_precision(polygons(make_valid(transform(TO_METRES, shape(geometry)))), GRID)


def export(geometry):
    return mapping(transform_coords(transform(TO_WGS84, geometry), lambda xy: xy.round(6)))


def overlaps(geometries):
    return sum(g.area for g in geometries) - merge(geometries).area


def load_outlines():
    published = unpack("kaza-koy-havzalari-birlesik")
    base = {}
    overlays = []
    for area in published["areas"]:
        if area.get("kind", "KAZA") == "KAZA":
            base[kaza_key(area["kaza"])] = area
        else:
            overlays.append(area)
    reviewed = set()
    for source in DISTRICT_CORRECTIONS:
        for area in json.loads((DATA / (source + ".json")).read_text()):
            if area.get("kind", "KAZA") == "KAZA":
                key = kaza_key(area["kaza"])
                base[key] = area
                reviewed.add(key)
            else:
                overlays.append(area)
    return published["points"], base, reviewed, overlays


def load_public_points():
    register_names = defaultdict(set)
    register_year = {}
    for start in (1831, 1836, 1841, 1846):
        for number, _, year, _, _, names, _, summary in unpack(f"defter-{start}"):
            if not 1831 <= year <= 1850:
                continue
            subdistrict = re.search(r"kazasına\s+t[âa]bi\s+([^,;]+?)\s+kazas[ıi]\b", summary, re.I)
            if len(names) == 1 and subdistrict and not re.search(r"\bve\b", subdistrict[1], re.I):
                names = [subdistrict[1]]
            register_names[number].update(kaza_key(name) for name in names)
            register_year[number] = year

    locations = json.loads(Path("geo/archive-points.json").read_text())["districts"]
    for rows in locations.values():
        for place, lat, lng, _, references, *_ in rows:
            for number, kaza in references:
                if kaza and kaza_key(kaza) in register_names[number]:
                    yield lat, lng, place, kaza, number, register_year[number]


def load_evidence(points, outlines):
    claims = defaultdict(lambda: defaultdict(set))
    surveyed = []
    missing = Counter()
    region_aliases = defaultdict(set)

    def coordinate(lng, lat):
        return tuple(round(v / 50) * 50 for v in TO_METRES(lng, lat))

    def add(lng, lat, name, reference):
        claims[coordinate(lng, lat)][kaza_key(name)].add(reference)

    for year in range(1831, 1851):
        for row in unpack(str(year))["records"]:
            register, _, _, sancak, name, _, _, _, _, lng, lat, _, _, _, grade = row[:15]
            surveyed.append(row)
            if not name:
                missing["kaza_adi_belirsiz"] += 1
            if name and sancak:
                region_aliases[kaza_key(name)].add(sancak)
            if not grade or lng is None or lat is None:
                missing["konum_teyidi_yok"] += 1
            elif name:
                add(lng, lat, name, register)

    for record in points:
        if record.get("research"):
            continue
        for nfs in record.get("nfs", []):
            if nfs.get("year") is not None and 1831 <= nfs["year"] <= 1850:
                add(*record["coordinates"], record["kaza"], nfs["no"])

    public = defaultdict(list)
    for lat, lng, place, name, register, year in load_public_points():
        owner = kaza_key(name)
        coord = coordinate(lng, lat)
        # A nearby outline and a matching dated kaza heading are both needed.
        if owner in outlines and outlines[owner].distance(Point(coord)) <= 25_000:
            public[coord].append((lat, lng, place, name, register, year))

    new_points = []
    for coord, rows in public.items():
        owners = {kaza_key(row[3]) for row in rows}
        if len(owners) != 1:
            continue
        owner = next(iter(owners))
        existing = claims.get(coord)
        if existing and set(existing) != owners:
            continue
        if not existing:
            new_points.extend(rows)
        claims[coord][owner].update(row[4] for row in rows)

    evidence = defaultdict(list)
    refs = defaultdict(set)
    ambiguous = 0
    distant = 0
    for coord, owners in sorted(claims.items()):
        if len(owners) != 1:
            ambiguous += 1
            continue
        name, records = next(iter(owners.items()))
        point = Point(coord)
        if name in outlines and outlines[name].distance(point) > MAX_DISTANCE_FROM_KAZA:
            distant += 1
            continue
        evidence[name].append(point)
        refs[name].update(records)
    return evidence, refs, region_aliases, len(surveyed), missing, ambiguous, distant, new_points


def point_count(areas, evidence):
    total = 0
    for owner, geometry in areas.items():
        check_area = geometry.buffer(50)
        total += sum(check_area.covers(point) for point in evidence[owner])
    return total


def contiguous_outlines(raw, reviewed, evidence):
    keys = sorted(raw, key=lambda key: (key not in reviewed, -len(evidence[key]), key))
    geometries = [raw[key] for key in keys]
    index = STRtree(geometries)
    result = {}
    for i, key in enumerate(keys):
        geometry = raw[key]
        blockers = merge(geometries[j] for j in index.query(geometry, predicate="intersects") if j < i)
        result[key] = polygons(geometry.difference(blockers, grid_size=GRID))
    return result


def strengthen_village_attachments(areas, evidence, reviewed, land):
    """Adjust a local edge only where two accepted NFS points support the owner."""
    coordinates = [(point, key) for key in areas for point in evidence[key]]
    if not coordinates:
        return 0
    cells = voronoi_polygons(MultiPoint([point for point, _ in coordinates]), ordered=True)
    protected = merge(areas[key] for key in reviewed if key in areas)
    moved = 0
    for (point, owner), cell in zip(coordinates, cells.geoms):
        current = areas[owner]
        if current.is_empty or current.distance(point) > 2_500 or current.buffer(50).covers(point):
            continue
        if sum(point.distance(other) <= 5_000 for other in evidence[owner]) < 2:
            continue
        piece = polygons(set_precision(cell, GRID).intersection(point.buffer(3_000), grid_size=GRID)
                         .intersection(land, grid_size=GRID))
        if owner not in reviewed:
            piece = polygons(piece.difference(protected, grid_size=GRID))
        if not piece.covers(point) or current.boundary.intersection(piece, grid_size=GRID).length < 100:
            continue
        for rival, geometry in list(areas.items()):
            if rival != owner and geometry.intersects(piece):
                areas[rival] = polygons(geometry.difference(piece, grid_size=GRID))
        areas[owner] = polygons(merge([current, piece]))
        moved += 1
    return moved


def connect_neighbors(areas, evidence, land):
    covered = polygons(merge(areas.values()))
    narrow = covered.buffer(GAP_RADIUS, quad_segs=5).buffer(-GAP_RADIUS, quad_segs=5)
    enclosed = merge(shape({"type": "Polygon", "coordinates": [ring.coords]})
                     for part in parts(covered, "Polygon") for ring in part.interiors)
    candidate = polygons(merge([narrow, enclosed]).intersection(land, grid_size=GRID))
    candidate = polygons(candidate.difference(covered, grid_size=GRID))

    names = list(areas)
    borders = [areas[key].boundary for key in names]
    index = STRtree(borders)
    joined = 0
    uncertain = []
    inferred = []
    footprint = [covered]
    for gap in parts(candidate, "Polygon"):
        if gap.area < 250_000:
            continue
        touches = {}
        for j in index.query(gap, predicate="intersects"):
            edge = borders[j].intersection(gap, grid_size=GRID)
            if edge.length >= 350:
                touches[names[j]] = edge
        if len(touches) < 2:
            continue

        seeds = {}
        for key, edge in touches.items():
            nearby = [point for point in evidence[key] if point.distance(edge) <= ANCHOR_RADIUS]
            if not nearby:
                continue
            for point in nearby:
                seeds[(point.x, point.y)] = key
        supported = set(seeds.values())

        # Assign only corridors that can be reached from the bordering kaza
        # records on every side. Broad uncovered areas stay unresolved.
        if supported != set(touches) or gap.area > 1_000_000_000:
            uncertain.append((gap, sorted(touches)))
            continue
        cells = voronoi_polygons(MultiPoint(list(seeds)), extend_to=gap.envelope, ordered=True)
        distribution = defaultdict(list)
        for key, cell in zip(seeds.values(), cells.geoms):
            piece = polygons(set_precision(cell, GRID).intersection(gap, grid_size=GRID))
            if not piece.is_empty:
                distribution[key].append(piece)
        distribution = {key: polygons(merge(pieces)) for key, pieces in distribution.items()}
        if set(distribution) != supported or any(
            borders[names.index(key)].intersection(piece, grid_size=GRID).length < 100
            for key, piece in distribution.items()
        ):
            uncertain.append((gap, sorted(touches)))
            continue
        for key, piece in distribution.items():
            areas[key] = polygons(merge([areas[key], piece]))
        recovered = polygons(merge(distribution.values()))
        footprint.append(recovered)
        inferred.append(recovered)
        joined += 1
    return joined, uncertain, inferred, polygons(merge(footprint))


def make_lines(areas):
    names = list(areas)
    borders = [areas[key].boundary for key in names]
    index = STRtree(borders)
    shared = defaultdict(list)
    lines = []
    for i, boundary in enumerate(borders):
        for j in index.query(boundary, predicate="intersects"):
            if j <= i:
                continue
            line = merge(parts(boundary.intersection(borders[j], grid_size=GRID), "LineString"))
            if not line.is_empty:
                shared[i].append(line)
                shared[j].append(line)
                lines.append({"kazas": [names[i], names[j]], "geometry": export(line)})
    common = len(lines)
    for i, border in enumerate(borders):
        outside = merge(parts(border.difference(merge(shared[i]), grid_size=GRID), "LineString"))
        if not outside.is_empty:
            lines.append({"kazas": [names[i]], "geometry": export(outside)})
    return lines, common


def main():
    points, metadata, reviewed, overlays = load_outlines()
    districts = json.loads(Path("geo/districts.geojson").read_text())["features"]
    land = polygons(merge(project(feature["geometry"]) for feature in districts))
    raw = {key: polygons(project(value["geometry"]).intersection(land, grid_size=GRID))
           for key, value in metadata.items()}
    evidence, refs, regions, surveyed, missing, ambiguous, distant, added = load_evidence(points, raw)
    assessed = sum(len(evidence[key]) for key in raw)
    before = point_count(raw, evidence)

    areas = contiguous_outlines(raw, reviewed, evidence)
    local_adjustments = strengthen_village_attachments(areas, evidence, reviewed, land)
    corridors, uncertain, inferred, expected_area = connect_neighbors(areas, evidence, land)
    areas = {key: geometry for key, geometry in areas.items() if not geometry.is_empty}
    actual_area = polygons(merge(areas.values()))
    overlap = max(0, overlaps(list(areas.values())))
    uncovered = actual_area.symmetric_difference(expected_area, grid_size=GRID).area
    after = point_count(areas, evidence)
    assert overlap <= GRID * GRID, overlap
    assert uncovered <= GRID * GRID, uncovered
    assert after >= before, (before, after)
    assert all(geometry.is_valid for geometry in areas.values())

    records = [
        dict(metadata[key], key=key, nfs=sorted(set(metadata[key].get("nfs", [])) | refs[key]),
             sancaks=sorted(regions[key]), geometry=export(geometry),
             evidence={"points": len(evidence[key]),
                       "inside": point_count({key: geometry}, evidence)})
        for key, geometry in areas.items()
    ]
    edges, common = make_lines(areas)
    stats = {
        "fihrist_satiri": surveyed, **missing,
        "celiskili_nokta": ambiguous, "uzak_adas_nokta": distant, "kaza": len(areas),
        "kaza_destek_noktasi": assessed,
        "ek_katalog_noktasi": len({(row[0], row[1]) for row in added}),
        "once_sinir_icinde": before,
        "sinir_icinde": after, "ortak_kenar": common, "birlesen_aralik": corridors,
        "belirsiz_aralik": len(uncertain), "yerel_duzeltme": local_adjustments,
        "eski_ortusme_km2": round(max(0, overlaps(list(raw.values()))) / 1e6, 2),
        "ortusme_km2": round(overlap / 1e6, 4), "kapsam_disi_degisim_km2": round(uncovered / 1e6, 4),
        "birlestirilen_km2": round(merge(inferred).area / 1e6, 1),
        "disarida_kalan_kaza_etiketi": sorted(set(metadata) - set(areas)),
        "geometrisi_olmayan_adlar": sorted(set(evidence) - set(metadata)),
    }
    output = {"areas": records + overlays, "points": points, "edges": edges,
              "uncertain": [{"geometry": export(gap), "kazas": names} for gap, names in uncertain],
              "public_points": added, "stats": stats}
    payload = json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode()
    file = DATA / "kaza-ortak-sinirlar-1831-1850.txt"
    file.write_bytes(base64.b64encode(gzip.compress(payload, mtime=0)) + b"\n")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(file, file.stat().st_size, "bayt")


if __name__ == "__main__":
    main()

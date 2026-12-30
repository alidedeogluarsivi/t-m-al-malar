"""Build the historical 1831–1850 kaza partition on the covered land.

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
from shapely.geometry import MultiPoint, Point, Polygon, mapping, shape
from shapely.ops import transform
from shapely.strtree import STRtree

DATA = Path("historical/nfs")
GRID = 5
GAP_RADIUS = 12_000
NEW_KAZA_RADIUS = 6_000
MAX_DISTANCE_FROM_KAZA = 60_000
TO_METRES = Transformer.from_crs(4326, 3035, always_xy=True).transform
TO_WGS84 = Transformer.from_crs(3035, 4326, always_xy=True).transform
ALIASES = {
    "boyabad": "boyabat",
    "milasmesudiye": "milas",
    "vezirkopru": "kopru",
    "karahisaritimurlu": "karahisaridemirli",
    "corumemlaknahiyesi": "corum",
    "galatakazasibogazistikameti": "galata",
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
    geographic = transform_coords(geometry, TO_WGS84, interleaved=False)
    return mapping(transform_coords(geographic, lambda xy: xy.round(6)))


def overlaps(geometries):
    return sum(g.area for g in geometries) - merge(geometries).area


def load_outlines():
    published = unpack("kaza-koy-havzalari-birlesik")
    base = {}
    overlays = []
    for area in published["areas"]:
        if area.get("kind", "KAZA") == "KAZA" and not kaza_key(area["kaza"]).endswith("nahiyesi"):
            base[kaza_key(area["kaza"])] = area
        else:
            overlays.append(dict(area, kind="NAHİYE") if kaza_key(area["kaza"]).endswith("nahiyesi") else area)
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


def place_key(name):
    return kaza_key(re.sub(r"\s+(?:Mahallesi|Köyü)$", "", name, flags=re.I))


def local_place_coordinates(districts):
    """Use the current point directory with district and exact normalized name."""
    matches = defaultdict(list)
    district_index = json.loads(Path("districts-local.json").read_text())
    for district in district_index:
        key = district["plate_code"], kaza_key(district["name"])
        if key not in districts:
            continue
        path = Path("geo/points") / (district["id"] + ".geojson")
        if not path.exists():
            continue
        for feature in json.loads(path.read_text())["features"]:
            name = feature["properties"].get("name")
            if name and feature["geometry"]["type"] == "Point":
                matches[key, place_key(name)].append(feature["geometry"]["coordinates"])
    return {key: coordinates[0] for key, coordinates in matches.items()
            if len({tuple(point) for point in coordinates}) == 1}


def supplemental_claims():
    """Use checked readings only, with separately grounded village coordinates."""
    table = json.loads((DATA / "kaza-dogrulanmis-yerlesimler-1831-1850.json").read_text())
    source = Path("catalog/istanbul_okunmus_yerlesimler_20261230.ndjson")
    istanbul = [json.loads(line) for line in source.read_text().splitlines() if line.strip()]
    requested = {(plate, kaza_key(district)) for plate, district, *_ in table}
    for row in istanbul:
        if row.get("eslesme_kesin") and row.get("ilce"):
            plate = "41" if kaza_key(row.get("il", "")) == "kocaeli" else "34"
            requested.add((plate, kaza_key(row["ilce"])))
    coords = local_place_coordinates(requested)
    for plate, district, name, owner, ref, year, page in table:
        point = coords.get(((plate, kaza_key(district)), place_key(name)))
        if point:
            yield point, name, owner, ref, year, page
    for row in istanbul:
        if not row.get("eslesme_kesin") or row.get("tarihi_kayit_turu") == "tarihî kayıt":
            continue
        plate = "41" if kaza_key(row.get("il", "")) == "kocaeli" else "34"
        point = coords.get(((plate, kaza_key(row.get("ilce", ""))), place_key(row.get("koy", ""))))
        if not point:
            continue
        for item in row["defterler"]:
            owner = item.get("tarihi_kaza") or row.get("tarihi_kaza")
            year = re.search(r"\b18(?:3\d|4\d|50)\b", str(item.get("yil", "")))
            if owner and year:
                yield point, row["koy"], owner, item["defter"], int(year[0]), item.get("varak")


def load_evidence(points, outlines):
    # Group coincident positions to detect competing affiliations before assigning a kaza.
    claims = defaultdict(list)
    surveyed = Counter()
    display_names = defaultdict(Counter)

    def add(point, place, name, ref, year, page, priority):
        lon, lat = point
        if not (25 < lon < 46 and 34 < lat < 44):
            return
        key = kaza_key(name)
        projected = TO_METRES(lon, lat)
        cell = tuple(round(value / 50) for value in projected)
        if ref and name:
            display_names[key][name] += 1
            claims[cell].append((key, tuple(point), place, str(ref), year, page, priority))

    for year in range(1831, 1851):
        for row in unpack(str(year))["records"]:
            number, _, _, _, owner, historic, _, _, village, lon, lat, page, _, _, grade = row[:15]
            surveyed["fihrist_satiri"] += 1
            if not owner:
                surveyed["kaza_adi_belirsiz"] += 1
            if not grade or lon is None or lat is None:
                surveyed["konum_teyidi_yok"] += 1
            elif owner:
                add((lon, lat), village or historic, owner, f"BOA NFS.d.{number}", year, page, 2)

    for item in points:
        if item.get("research"):
            continue
        for record in item.get("nfs", []):
            if 1831 <= (record.get("year") or 0) <= 1850:
                add(item["coordinates"], item["name"], record.get("kaza") or item["kaza"],
                    f"BOA NFS.d.{record['no']}", record["year"], record.get("varak") or record.get("page"), 2)

    for lat, lon, place, owner, number, year in load_public_points():
        key = kaza_key(owner)
        if key in outlines and outlines[key].distance(Point(TO_METRES(lon, lat))) <= 25_000:
            add((lon, lat), place, owner, f"BOA NFS.d.{number}", year, None, 1)

    for point, name, owner, ref, year, page in supplemental_claims():
        add(point, name, owner, ref, year, page, 3)

    entries = []
    for _, rows in sorted(claims.items()):
        # If a general catalogue label differs, prefer the located register reading.
        highest = max(row[-1] for row in rows)
        relevant = [row for row in rows if row[-1] == highest or row[-1] >= 2]
        codes = sorted({row[0] for row in relevant})
        row = max(rows, key=lambda row: (row[-1], bool(row[2]), str(row[2])))
        code, xy, place, *_ = row
        refs = sorted({(r[0], r[3], r[4], str(r[5] if r[5] is not None else "")) for r in rows})
        point = set_precision(Point(TO_METRES(*xy)), GRID)
        status = "hesapta"
        if len(codes) != 1:
            status = "baglilik_celiskili"
        elif code in outlines and outlines[code].distance(point) > MAX_DISTANCE_FROM_KAZA:
            status = "uzak_konum"
        entries.append({"ad": place, "konum": xy, "kaza_kodu": code if len(codes) == 1 else None,
                        "kayitlar": refs, "durum": status, "point": point})
    return entries, display_names, dict(surveyed)


def make_coverage(raw, evidence, land):
    """Close gaps in the surveyed footprint without extending it to unsurveyed land."""
    base = polygons(merge(raw.values()))
    close = base.buffer(GAP_RADIUS, quad_segs=6).buffer(-GAP_RADIUS, quad_segs=6)
    # Keep an entire bounded gap between surveyed areas; land removes water separately.
    outer_shell = merge(Polygon(p.exterior) for p in parts(merge([base, close]), "Polygon"))
    new_surveys = [MultiPoint(points).convex_hull.buffer(NEW_KAZA_RADIUS, quad_segs=6)
                   for key, points in evidence.items() if key not in raw]
    connected_points = [point.buffer(NEW_KAZA_RADIUS, quad_segs=6)
                        for points in evidence.values() for point in points
                        if not outer_shell.covers(point) and outer_shell.distance(point) <= NEW_KAZA_RADIUS]
    return polygons(merge([outer_shell, *new_surveys, *connected_points]).intersection(land, grid_size=GRID))


def partition(coverage, seeds):
    ordered = sorted(seeds.items())
    points = MultiPoint([xy for xy, _ in ordered])
    cells = voronoi_polygons(points, extend_to=coverage.envelope, ordered=True)
    grouped = defaultdict(list)
    for (_, code), cell in zip(ordered, cells.geoms, strict=True):
        area = polygons(set_precision(cell, GRID).intersection(coverage, grid_size=GRID))
        if not area.is_empty:
            grouped[code].append(area)
    return {code: polygons(merge(cells)) for code, cells in grouped.items()}


def blocked_enclaves(areas, coverage):
    """Identify isolated polygons surrounded by a single other kaza."""
    keys = list(areas)
    boxes = STRtree([areas[key] for key in keys])
    for owner, geometry in areas.items():
        for part in parts(geometry, "Polygon"):
            border = part.boundary
            if border.intersection(coverage.boundary, grid_size=GRID).length > GRID * 2:
                continue
            for j in boxes.query(border, predicate="intersects"):
                other = keys[j]
                if other == owner:
                    continue
                shared = border.intersection(areas[other].boundary, grid_size=GRID).length
                if shared >= border.length - GRID * 3:
                    yield owner, other, part
                    break


def remove_enclaves(coverage, seeds):
    # Drop only the geographic influence of an enclave. Its coded settlement is still published.
    excluded = set()
    while True:
        areas = partition(coverage, seeds)
        enclosed = list(blocked_enclaves(areas, coverage))
        remove = [xy for owner, _, part in enclosed for xy, key in seeds.items()
                  if key == owner and part.covers(Point(xy))]
        if not remove:
            for owner, outer, part in enclosed:
                areas[owner] = polygons(areas[owner].difference(part, grid_size=GRID))
                areas[outer] = polygons(merge([areas[outer], part]))
            return {code: geom for code, geom in areas.items() if not geom.is_empty}, excluded
        for xy in remove:
            excluded.add(xy)
            del seeds[xy]


def main():
    points, metadata, _, overlays = load_outlines()
    districts = json.loads(Path("geo/districts.geojson").read_text())["features"]
    land = polygons(merge(project(feature["geometry"]) for feature in districts))
    raw = {key: polygons(project(value["geometry"]).intersection(land, grid_size=GRID))
           for key, value in metadata.items()}
    entries, display_names, stats = load_evidence(points, raw)
    candidates = defaultdict(list)
    buffered_land = land.buffer(GRID)
    for entry in entries:
        if entry["durum"] == "hesapta" and buffered_land.covers(entry["point"]):
            candidates[entry["kaza_kodu"]].append(entry["point"])

    # A newly mapped name needs multiple independently located settlements, not a single
    # catalogue entry that may be a subordinate or a homonymous locality.
    new_keys = {key for key, locations in candidates.items() if key not in metadata
                and len(locations) >= 3 and not key.endswith("nahiyesi")}
    for key in new_keys:
        name = {"galata": "Galata"}.get(key) or display_names[key].most_common(1)[0][0]
        metadata[key] = {"kaza": name, "kind": "KAZA", "nfs": []}
    evidence = {key: points for key, points in candidates.items() if key in metadata}
    coverage = make_coverage(raw, {key: sites for key, sites in evidence.items() if sites}, land)
    grouped = defaultdict(set)
    for key, points_for_kaza in evidence.items():
        for point in points_for_kaza:
            if coverage.distance(point) <= GAP_RADIUS:
                grouped[(point.x, point.y)].add(key)
    seeds = {xy: next(iter(owners)) for xy, owners in grouped.items() if len(owners) == 1}
    seeded = set(seeds.values())
    fallback = set()
    for key, geom in raw.items():
        if key not in seeded and not geom.is_empty:
            # Retain a pre-existing source extent at lower certainty without passing it off as a village.
            position = set_precision(geom.representative_point(), GRID)
            xy = (position.x, position.y)
            if xy not in seeds:
                seeds[xy] = key
                fallback.add(xy)

    areas, excluded = remove_enclaves(coverage, seeds)
    actual = merge(areas.values())
    overlap = max(0, overlaps(areas.values()))
    difference = actual.symmetric_difference(coverage, grid_size=GRID).area
    assert overlap <= GRID ** 2, overlap
    assert difference <= GRID ** 2 * 2, difference
    assert all(a.is_valid for a in areas.values())
    assert not list(blocked_enclaves(areas, coverage))

    accepted_count = Counter(seeds.values())
    for entry in entries:
        point = entry.pop("point")
        xy = (point.x, point.y)
        if entry["durum"] != "hesapta":
            continue
        key = entry["kaza_kodu"]
        if xy in excluded:
            entry["durum"] = "cevre_siniri_belirsiz"
        elif seeds.get(xy) != key:
            entry["durum"] = "sinir_destegi_yetersiz"
    edges, common = make_lines(areas)
    fallback_keys = {seeds[xy] for xy in fallback if xy in seeds}
    for edge in edges:
        edge["dayanak"] = "yerlesim_orta_hatti" if (len(edge["kazas"]) == 2 and
            fallback_keys.isdisjoint(edge["kazas"])) else "yaklasik_kapsam"

    refs = defaultdict(set)
    for entry in entries:
        for key, ref, _, _ in entry["kayitlar"]:
            m = re.fullmatch(r"BOA NFS\.d\.(\d+)", ref)
            if m:
                refs[key].add(int(m[1]))
    records = [
        dict(metadata[key], key=key, nfs=sorted(set(metadata[key].get("nfs", [])) | refs[key]),
             geometry=export(geometry),
             evidence={"points": accepted_count[key] - int(key in fallback_keys),
                       "inside": sum(geometry.buffer(GRID).covers(p) for p in evidence.get(key, [])),
                       "needs_review": key in fallback_keys})
        for key, geometry in sorted(areas.items())
    ]
    seed_rows = [[seeds[xy], *TO_WGS84(*xy), xy in fallback] for xy in sorted(seeds)]
    stats.update({
        "kaza": len(areas), "ortak_kenar": common, "yerlesim_kodu": len(entries),
        "orta_hat_destek_noktasi": len(seeds) - len(fallback_keys),
        "eski_kapsam_destegi": len(fallback_keys), "cevre_siniri_belirsiz_nokta": len(excluded),
        "sinir_hesabina_alinmayan_kaza_kodlari": sorted(set(metadata) - set(areas)),
        "bolunmus_kapsam_km2": round(coverage.area / 1e6, 2),
        "ortusme_m2": round(overlap, 4), "ic_bosluk_m2": round(difference, 4),
    })
    names = {key: votes.most_common(1)[0][0] for key, votes in sorted(display_names.items())}
    names.update({key: area["kaza"] for key, area in sorted(metadata.items())})
    output = {"areas": records + overlays, "points": points, "edges": edges, "uncertain": [],
              "memberships": entries, "kaza_names": names, "seeds": seed_rows, "stats": stats}
    payload = json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode()
    file = DATA / "kaza-ortak-sinirlar-1831-1850.txt"
    file.write_bytes(base64.b64encode(gzip.compress(payload, mtime=0)) + b"\n")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(file, file.stat().st_size, "bayt")


if __name__ == "__main__":
    main()

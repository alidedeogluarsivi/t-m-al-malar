"""Join the fihrist-based kaza outlines used on the public map.

Run from the repository root with Shapely 2.1 or later.
"""
import base64
import gzip
import json
import unicodedata
from pathlib import Path

from shapely import make_valid, set_precision, union_all
from shapely.geometry import Point, Polygon, mapping, shape
from shapely.strtree import STRtree

DATA = Path("historical/nfs")
GRID = 0.000001
REGIONAL = (
    "sinop-kaza-havzalari", "bati-fihrist-havzalari",
    "bolvadin-fihrist-havzasi", "dazkiri-aky-fihristi",
    "sarkipare-kaza-taslak-1839-1845", "hafik-tonus-nfs-havzasi",
    "zonguldak-carsamba-kaza", "aky-gokceagac-boyabat-kaza",
)
# Keep the documented local corrections ahead of the surrounding outlines.
CORRECTED = ("Alaçam", "Gerze", "Hacıhamza", "Akyörük", "GÖKÇEAĞAÇ", "Boyabat")


def polygons(geometry):
    if geometry.geom_type == "Polygon":
        if not geometry.is_empty:
            yield geometry
    elif geometry.geom_type in ("MultiPolygon", "GeometryCollection"):
        for part in geometry.geoms:
            yield from polygons(part)


def polygonal(geometry):
    return union_all(list(polygons(geometry)), grid_size=GRID)


def geom(raw):
    return set_precision(polygonal(make_valid(shape(raw))), GRID)


def normalize(value):
    decomposed = unicodedata.normalize("NFKD", value.casefold().replace("ı", "i"))
    return "".join(c for c in decomposed if c.isalnum())


def main():
    areas = {}
    regional_names = set()
    points = {}
    sources = tuple(f"kaza-koy-havzalari-1831-1850-{i}" for i in range(1, 9))
    for source in sources + REGIONAL:
        data = json.loads((DATA / f"{source}.json").read_text())
        for area in data["areas"]:
            areas[area["kaza"]] = area
            if source in REGIONAL:
                regional_names.add(area["kaza"])
        for point in data.get("points", []):
            key = (point["kaza"], tuple(point["coordinates"]))
            if key not in points:
                points[key] = point
                continue
            for field in ("nfs", "tmt"):
                references = points[key].setdefault(field, [])
                references.extend(ref for ref in point.get(field, []) if ref not in references)

    def priority(name):
        if name in CORRECTED:
            return (0, CORRECTED.index(name))
        return (1 if name in regional_names else 2, geometries[name].area, name)

    geometries = {name: geom(area["geometry"]) for name, area in areas.items()
                  if area.get("kind", "KAZA") == "KAZA"}
    aliases = {normalize(name): name for name in geometries}
    for point in points.values():
        point["kaza"] = aliases.get(normalize(point["kaza"]), point["kaza"])

    districts = json.loads(Path("geo/districts.geojson").read_text())["features"]
    district_shapes = [geom(f["geometry"]) for f in districts]
    district_index = STRtree(district_shapes)
    village_data = {}
    claims = {}

    def villages(i):
        if i not in village_data:
            file = Path("geo/villages") / (districts[i]["properties"]["id"] + ".geojson")
            village_data[i] = json.loads(file.read_text())["features"] if file.exists() else []
        return village_data[i]

    for item in points.values():
        if item.get("research") or not item.get("nfs"):
            continue
        owner = item["kaza"]
        location = Point(item["coordinates"])
        entered_name = normalize(item.get("modern_name") or item["name"])
        matched = []
        for i in district_index.query(location, predicate="intersects"):
            for feature in villages(i):
                properties = feature["properties"]
                if normalize(properties["name"]) != entered_name or not feature.get("geometry"):
                    continue
                boundary = geom(feature["geometry"])
                if boundary.covers(location):
                    matched.append((properties["id"], boundary))
        if len(matched) != 1:
            continue
        identifier, boundary = matched[0]
        _, owners = claims.setdefault(identifier, (boundary, {}))
        owners.setdefault(owner, set()).update(ref["no"] for ref in item["nfs"])

    transfers = {}
    for boundary, owners in claims.values():
        if len(owners) != 1:
            continue
        owner, registers = next(iter(owners.items()))
        if owner in geometries and geometries[owner].covers(boundary):
            continue
        transfers.setdefault(owner, []).append(boundary)
        if owner not in areas:
            areas[owner] = {"kaza": owner, "kind": "KAZA", "nfs": sorted(registers),
                            "method": "fihrist_koyleri"}
    if transfers:
        claimed_land = union_all([part for parts in transfers.values() for part in parts],
                                 grid_size=GRID)
        for name, geometry in geometries.items():
            geometries[name] = polygonal(geometry.difference(claimed_land, grid_size=GRID))
        for name, parts in transfers.items():
            geometries[name] = polygonal(union_all(
                [geometries.get(name, Polygon()), *parts], grid_size=GRID))

    names = sorted(geometries, key=priority)
    original = [geometries[name] for name in names]
    index = STRtree(original)
    assigned = {}
    for i, (name, geometry) in enumerate(zip(names, original)):
        blockers = [original[j] for j in index.query(geometry, predicate="intersects") if j < i]
        remainder = geometry.difference(union_all(blockers, grid_size=GRID), grid_size=GRID)
        assigned[name] = polygonal(remainder)

    footprint = union_all(original, grid_size=GRID)
    # Close only enclosed gaps on mapped land. The coastline and exterior stay intact.
    land = union_all(district_shapes, grid_size=GRID)
    rings = [Polygon(ring) for part in polygons(footprint) for ring in part.interiors]
    holes = union_all(rings, grid_size=GRID).difference(footprint, grid_size=GRID)
    gaps = polygonal(holes.intersection(land, grid_size=GRID))
    index = STRtree([assigned[name] for name in names])
    for gap in polygons(gaps):
        edges = [(gap.intersection(assigned[names[j]], grid_size=GRID).length, -j)
                 for j in index.query(gap, predicate="intersects")]
        if edges and max(edges)[0] > 0:
            owner = names[-max(edges)[1]]
            assigned[owner] = assigned[owner].union(gap, grid_size=GRID)

    result = union_all(list(assigned.values()), grid_size=GRID)
    target = footprint.union(gaps, grid_size=GRID)
    assert target.symmetric_difference(result, grid_size=GRID).area < 1e-7
    assert sum(g.area for g in assigned.values()) - result.area < 1e-7
    omitted = [name for name, geometry in assigned.items() if geometry.is_empty]
    print("Tamamen örtüşen sınırlar:", omitted)
    unresolved = [point for point in points.values() if not point.get("research") and
                  (point["kaza"] not in assigned or not assigned[point["kaza"]].buffer(GRID * 2)
                   .covers(Point(point["coordinates"])))]
    print("Sınırı teyit edilemeyen fihrist noktaları:",
          ", ".join(f'{point["kaza"]}/{point["name"]}' for point in unresolved))
    output = [dict(area, geometry=mapping(assigned[name])) if name in assigned else area
              for name, area in areas.items() if name not in omitted]
    payload = json.dumps({"areas": output, "points": list(points.values())},
                         ensure_ascii=False, separators=(",", ":")).encode()
    target_file = DATA / "kaza-koy-havzalari-birlesik.txt"
    target_file.write_bytes(base64.b64encode(gzip.compress(payload, mtime=0)) + b"\n")
    print(f"{len(output)} alan, {len(points)} fihrist noktası, "
          f"{len(list(polygons(gaps)))} kapatılan boşluk, {target_file.stat().st_size} bayt")


if __name__ == "__main__":
    main()

"""Generate the public Çorum boundary corrections from matched fihrist villages.

Run from the repository root with Shapely 2.1 or later.
"""
import base64
import gzip
import json
from pathlib import Path
import runpy

from shapely import union_all
from shapely.geometry import Point, mapping

base = runpy.run_path("scripts/build-published-kaza-map.py")
geom, polygonal, normalize, GRID = (base[key] for key in ("geom", "polygonal", "normalize", "GRID"))
DATA = Path("historical/nfs")

REGISTERS = {
    "Çorum": {1911, 1912, 1914, 1917, 1924},
    "Budaközü": {2051, 2070, 2071, 2072, 2074},
    "Hüseyinabad": {2273, 2332, 2334, 2338},
    "Zünnunabad": {2259, 2262, 2264},
    "Kargı": {1864, 1865, 1866},
    "Gelingiras": {2176},
    "MECİDÖZÜ": {2283, 2376, 2510},
    "Boyabat": {851, 857},
    "Hacıhamza": {1933, 1934},
    "ZEYTUN": {2253, 2254, 2256, 2257},
    "Oğuz (Üğüz)": {1891},
    "Karahisar-ı Demirli": {1949},
    "Keskin": {3526},
    "Gümüş": {2184},
    "Varay": {2249},
    "İskilip": {1935},
    "Osmancık": {1953},
}
ALIASES = {"boyabad": "Boyabat", "uguzoguz": "Oğuz (Üğüz)",
           "corummerkez": "Çorum", "corumkaryeleri": "Çorum"}


def boundary_key(name):
    return normalize(name).removesuffix("mahallesi")


def main():
    raw = (DATA / "kaza-koy-havzalari-birlesik.txt").read_bytes()
    areas = {a["kaza"]: a for a in json.loads(gzip.decompress(base64.b64decode(raw)))["areas"]
             if a.get("kind", "KAZA") == "KAZA"}
    boundaries = {name: geom(a["geometry"]) for name, a in areas.items()}
    footprint = union_all(list(boundaries.values()), grid_size=GRID)
    labels = {normalize(name): name for name in REGISTERS} | ALIASES
    points = json.loads(Path("geo/archive-points.json").read_text())["districts"]
    claims = {}
    for file in sorted(Path("geo/villages").glob("TR-D-19-*.geojson")):
        polygons = json.loads(file.read_text())["features"]
        for name, y, x, _, refs, *_ in points.get(file.stem, []):
            owners = {}
            for number, label in refs:
                owner = labels.get(normalize(label).removesuffix("kazasi"))
                if owner and number in REGISTERS[owner]:
                    owners.setdefault(owner, set()).add(number)
            if len(owners) != 1:
                continue
            matched = [f for f in polygons if f.get("geometry") and
                       boundary_key(f["properties"]["name"]) == boundary_key(name)]
            matched = [(f, geom(f["geometry"])) for f in matched]
            matched = [(f, g) for f, g in matched if g.covers(Point(x, y))]
            if len(matched) != 1:
                continue
            feature, geometry = matched[0]
            identifier = feature["properties"]["id"]
            entry = claims.setdefault(identifier, (geometry, {}))
            for owner, refs in owners.items():
                entry[1].setdefault(owner, set()).update(refs)

    changes = {}
    claimed = []
    for boundary, owners in claims.values():
        if len(owners) != 1:
            continue
        owner, refs = next(iter(owners.items()))
        if owner in boundaries and boundaries[owner].covers(boundary):
            continue
        changes.setdefault(owner, []).append((boundary, refs))
        claimed.append(boundary)
    proposed = {owner: union_all([part for part, _ in parts], grid_size=GRID)
                for owner, parts in changes.items()}
    # Keep the published owner where current village polygons overlap.
    accepted = {owner: polygonal(g.difference(union_all(
        [v for key, v in proposed.items() if key != owner], grid_size=GRID),
        grid_size=GRID).intersection(footprint, grid_size=GRID))
        for owner, g in proposed.items()}
    mask = union_all(list(accepted.values()), grid_size=GRID)
    updated = {name: polygonal(g.difference(mask, grid_size=GRID)) for name, g in boundaries.items()
               if g.intersection(mask, grid_size=GRID).area > GRID ** 2}
    for owner, assigned in accepted.items():
        parts = changes[owner]
        updated[owner] = polygonal(union_all([updated.get(owner, boundaries.get(owner)), assigned],
                                           grid_size=GRID))
        area = areas.setdefault(owner, {"kaza": owner, "kind": "KAZA", "nfs": [],
                                        "method": "fihrist_koyleri"})
        area["nfs"] = sorted(set(area["nfs"]).union(*(refs for _, refs in parts)))
    result = list((boundaries | updated).values())
    merged = union_all(result, grid_size=GRID)
    assert merged.symmetric_difference(footprint, grid_size=GRID).area < 1e-7
    assert sum(g.area for g in result) - merged.area < 1e-7
    assert all(g.is_valid and not g.is_empty for g in updated.values())
    corrections = [dict(areas[name], geometry=mapping(g)) for name, g in sorted(updated.items())]
    target = DATA / "corum-fihrist-sinirlari.json"
    target.write_text(json.dumps(corrections, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"{len(claims)} matched settlement polygons, {len(claimed)} corrections, "
          f"{len(corrections)} affected kaza outlines")
    print({owner: len(parts) for owner, parts in changes.items()})


if __name__ == "__main__":
    main()

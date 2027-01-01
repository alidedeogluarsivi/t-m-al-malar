"""Build the historical 1831–1850 kaza partition on the covered land.

Run from the repository root with Shapely 2.1+ and pyproj.
Distances and tolerances below are in metres in the projected CRS.
"""
import base64
from collections import Counter, defaultdict
from heapq import heappop, heappush
import gzip
import json
from pathlib import Path
import re
import sys
import unicodedata

import numpy as np

from pyproj import Transformer
from shapely import contains_xy, distance as geom_distance, points as point_array, make_valid, set_precision, transform as transform_coords, union_all, voronoi_polygons
from shapely.geometry import LineString, MultiPoint, Point, Polygon, mapping, shape
from shapely.ops import nearest_points, polygonize, transform
from shapely.strtree import STRtree

DATA = Path("historical/nfs")
GRID = 5
GAP_RADIUS = 12_000
NEW_KAZA_RADIUS = 6_000
MAX_DISTANCE_FROM_KAZA = 60_000
TO_METRES = Transformer.from_crs(4326, 3035, always_xy=True).transform
TO_WGS84 = Transformer.from_crs(3035, 4326, always_xy=True).transform
ALIASES = {
    "arapsun": "arabsun",
    "boyabad": "boyabat",
    "milasmesudiye": "milas",
    "vezirkopru": "kopru",
    "karahisaritimurlu": "karahisaridemirli",
    "corumemlaknahiyesi": "corum",
    "galatakazasibogazistikameti": "galata",
    "yoros": "yorosbeykoz",
    "beykozyoros": "yorosbeykoz",
    "beykoz": "yorosbeykoz",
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


def arabsun_card_points():
    """Use located, accepted NFS cards as the boundary anchors and map labels."""
    paths = (
        "catalog/arabsun_1836_nfs1758_fihristi.ndjson",
        "catalog/nigde_edikli_1836_nfs1758.ndjson",
    )
    places = {}
    for path in paths:
        for line in Path(path).read_text().splitlines():
            row = json.loads(line)
            if not row.get("eslesme_kesin") or not row.get("konum"):
                continue
            coordinates = tuple(row["konum"])
            point = places.setdefault(coordinates, {
                "kaza": row["tarihi_kaza"], "name": row["koy"],
                "coordinates": coordinates, "nfs": [],
            })
            for register in row["defterler"]:
                if register["defter"] != "BOA NFS.d.1758":
                    continue
                page = int(re.split(r"[-–—]", str(register["sayfa"]), maxsplit=1)[0])
                point["nfs"].append({
                    "no": 1758, "year": int(register["yil"]), "kaza": row["tarihi_kaza"],
                    "historic": register["kayit_adi"], "page": page,
                    "hane": register["hane"], "erkek": register["erkek"], "verified": True,
                })
    return list(places.values())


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
    return [*published["points"], *arabsun_card_points()], base, reviewed, overlays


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
    for plate, district, name, owner, ref, year, page, *reviewed in table:
        point = coords.get(((plate, kaza_key(district)), place_key(name)))
        if point:
            yield point, name, owner, ref, year, page, 4 if reviewed and reviewed[0] else 3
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
                yield point, row["koy"], owner, item["defter"], int(year[0]), item.get("varak"), 3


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
                    f"BOA NFS.d.{record['no']}", record["year"], record.get("varak") or record.get("page"), 4 if record.get("verified") else 2)

    for lat, lon, place, owner, number, year in load_public_points():
        key = kaza_key(owner)
        if key in outlines and outlines[key].distance(Point(TO_METRES(lon, lat))) <= 25_000:
            add((lon, lat), place, owner, f"BOA NFS.d.{number}", year, None, 1)

    for point, name, owner, ref, year, page, priority in supplemental_claims():
        add(point, name, owner, ref, year, page, priority)

    entries = []
    for _, rows in sorted(claims.items()):
        # If a general catalogue label differs, prefer the located register reading.
        highest = max(row[-1] for row in rows)
        relevant = [row for row in rows if row[-1] == highest or (highest < 4 and row[-1] >= 2)]
        codes = sorted({row[0] for row in relevant})
        row = max(rows, key=lambda row: (row[-1], bool(row[2]), str(row[2])))
        code, xy, place, *_ = row
        refs = sorted({(r[0], r[3], r[4], str(r[5] if r[5] is not None else "")) for r in rows},
                      key=lambda ref: (ref[0], ref[1], ref[2] or 0, ref[3]))
        point = set_precision(Point(TO_METRES(*xy)), GRID)
        status = "hesapta"
        if len(codes) != 1:
            status = "baglilik_celiskili"
        elif highest < 3 and code in outlines and outlines[code].distance(point) > MAX_DISTANCE_FROM_KAZA:
            status = "uzak_konum"
        entries.append({"ad": place, "konum": xy, "kaza_kodu": code if len(codes) == 1 else None,
                        "kayitlar": refs, "durum": status, "point": point, "yerlesim_teyidi": highest == 4})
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
                        if not outer_shell.covers(point)]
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


def component_support(geometry, sites):
    counts = []
    for part in parts(geometry, "Polygon"):
        inside = part.buffer(GRID * 2)
        counts.append((part, sum(inside.covers(point) for point in sites)))
    return sorted(counts, key=lambda row: (row[1], row[0].area), reverse=True)


def merge_unanchored(areas, anchors):
    """Give an unanchored fragment to its longest shared neighbour."""
    touched = {}
    for code in sorted(areas):
        own = areas[code]
        for part, count in component_support(own, anchors[code])[1:]:
            if count:
                continue
            other = [(part.boundary.intersection(g.boundary, grid_size=GRID).length, key)
                     for key, g in areas.items() if key != code and g.intersects(part)]
            if not other or max(other)[0] < GRID * 3:
                continue
            _, rival = max(other)
            areas[rival] = polygons(merge([areas[rival], part]))
            areas[code] = polygons(areas[code].difference(part, grid_size=GRID))
            touched[code] = merge([touched.get(code, Polygon()), part])
            touched[rival] = merge([touched.get(rival, Polygon()), part])
    return touched


def joined_patch(code, line, width, areas, land, anchor_tree, anchor_keys, anchors,
                 *, allow_split=False, touching=None):
    band = line.buffer(width, quad_segs=3)
    patch = polygons(set_precision(band, GRID).intersection(land, grid_size=GRID))
    if patch.is_empty or any(anchor_keys[i] != code for i in anchor_tree.query(patch, predicate="intersects")):
        return None
    owned = areas[code]
    united = polygons(merge([owned, patch]))
    if touching is None and len(list(parts(united, "Polygon"))) >= len(list(parts(owned, "Polygon"))):
        return None
    if touching is not None and (len(list(parts(united, "Polygon"))) > len(list(parts(owned, "Polygon")))
                                 or patch.intersection(touching, grid_size=GRID).area < width ** 2):
        return None

    changed = {code: united}
    split = []
    for key, geom in areas.items():
        if key == code or not patch.intersects(geom):
            continue
        remaining = polygons(geom.difference(patch, grid_size=GRID))
        if remaining.is_empty:
            return None
        before = sum(count > 0 for _, count in component_support(geom, anchors[key]))
        after = sum(count > 0 for _, count in component_support(remaining, anchors[key]))
        if after > before:
            if not allow_split:
                return None
            split.append(key)
        changed[key] = remaining
    return changed, patch, split


def paths_between(a, b):
    start, end = nearest_points(a, b)
    distance = start.distance(end)
    direct = LineString([start, end])
    if distance < GRID:
        x, y = start.coords[0]
        direct = LineString([(x - GRID, y), (x + GRID, y)])
    yield direct
    if distance <= 180:
        return
    dx, dy = end.x - start.x, end.y - start.y
    middle_x, middle_y = (start.x + end.x) / 2, (start.y + end.y) / 2
    for scale in (.18, -.18, .4, -.4, .75, -.75, 1.15, -1.15, 1.6, -1.6, 2.6, -2.6):
        via = Point(middle_x - dy * scale, middle_y + dx * scale)
        s = nearest_points(a, via)[0]
        e = nearest_points(b, via)[0]
        yield LineString([s, via, e])
    for fraction in (.08, .18, .28, .38, .48, .58, .68, .78, .88, .98):
        for origin, goal, reverse in ((a, b, False), (b, a, True)):
            s = origin.exterior.interpolate(fraction, normalized=True)
            e = nearest_points(goal, s)[0]
            if s.distance(e) < distance + 16000:
                yield LineString([e, s] if reverse else [s, e])


def add_adjustment(changes, patch, adjusted):
    for key in changes:
        adjusted[key] = merge([adjusted.get(key, Polygon()), patch])


def boundary_routes(a, b, areas, land, anchor_tree, anchor_keys, owner):
    """Find a connection along adjacent borders when a direct chord would split a rival."""
    near_a, near_b = nearest_points(a, b)
    distance = near_a.distance(near_b)
    window = a.union(b).envelope.buffer(min(20000, max(7000, distance * .65)))
    network = merge(geometry.boundary.intersection(window) for geometry in areas.values()
                    if geometry.intersects(window))
    graph = defaultdict(dict)
    safe_land = land.buffer(GRID * 2)
    for line in parts(network, "LineString"):
        for u, v in zip(line.coords, list(line.coords)[1:]):
            if u == v:
                continue
            segment = LineString([u, v])
            if not safe_land.covers(segment):
                continue
            near = anchor_tree.query(segment.buffer(150), predicate="intersects")
            if any(anchor_keys[i] != owner for i in near):
                continue
            graph[u][v] = segment.length
            graph[v][u] = segment.length
    starts = [node for node in graph if a.distance(Point(node)) <= GRID]
    goals = {node for node in graph if b.distance(Point(node)) <= GRID}
    penalties = Counter()
    for _ in range(10):
        previous = {}
        distances = {node: 0 for node in starts}
        queue = [(0, node) for node in sorted(starts)]
        while queue:
            total, u = heappop(queue)
            if total != distances[u]:
                continue
            if u in goals:
                path = [u]
                while u in previous:
                    u = previous[u]
                    path.append(u)
                if len(path) > 1:
                    yield LineString(path)
                    for x, y in zip(path, path[1:]):
                        penalties[tuple(sorted((x, y)))] += 1
                break
            for v, weight in graph[u].items():
                next_total = total + weight * (1 + penalties[tuple(sorted((u, v)))])
                if next_total < distances.get(v, float("inf")):
                    previous[v] = u
                    distances[v] = next_total
                    heappush(queue, (next_total, v))
        else:
            return


def normalize_partition(areas, expected, seeds):
    """Node the entire border network so each face is owned exactly once."""
    old_keys = sorted(areas)
    old_areas = [areas[key] for key in old_keys]
    tree = STRtree(old_areas)
    owner_points = defaultdict(list)
    for xy, owner in seeds.items():
        owner_points[owner].append(Point(xy))
    anchors = {code: MultiPoint(points) for code, points in owner_points.items()}
    borders = merge([expected.boundary, *(shape.boundary for shape in old_areas)])
    by_kaza = defaultdict(list)
    for face in polygonize(list(parts(borders, "LineString"))):
        inside = face.representative_point()
        if not expected.covers(inside):
            continue
        intersects = tree.query(inside, predicate="intersects")
        if len(intersects) == 1:
            chosen = old_keys[intersects[0]]
        elif len(intersects) > 1:
            chosen = min((old_keys[i] for i in intersects),
                         key=lambda key: anchors[key].distance(inside) if key in anchors else float("inf"))
        else:
            query = tree.query(face)
            adjacent = [(face.boundary.intersection(old_areas[i].boundary, grid_size=GRID).length, old_keys[i])
                        for i in query]
            chosen = max(adjacent)[1] if adjacent else old_keys[tree.nearest(inside)]
        by_kaza[chosen].append(face)
    return {code: polygons(merge(faces)) for code, faces in by_kaza.items()}


def grid_routes(a, b, areas, land, anchor_tree, anchor_keys, owner):
    """Search along adjoining edges when cutting directly would separate a rival kaza."""
    pa, pb = nearest_points(a, b)
    for margin in (8000, 15000):
        minx, miny, maxx, maxy = LineString([pa, pb]).bounds
        box = Polygon.from_bounds(minx - margin, miny - margin, maxx + margin, maxy + margin)
        x0, y0, x1, y1 = box.bounds
        step = max(300, int(max(x1 - x0, y1 - y0) / 190))
        xs = np.arange(x0 + step / 2, x1, step)
        ys = np.arange(y0 + step / 2, y1, step)
        gx, gy = np.meshgrid(xs, ys)
        water = ~contains_xy(land.intersection(box), gx, gy)
        around = box.buffer(600)
        blocked = [anchor_tree.geometries[i].buffer(600)
                   for i in anchor_tree.query(around, predicate="intersects") if anchor_keys[i] != owner]
        if blocked:
            water |= contains_xy(merge(blocked), gx, gy)
        borders = merge(geom.boundary.intersection(around) for geom in areas.values() if geom.intersects(box))
        clear = geom_distance(borders, point_array(gx, gy))
        weights = 1 + np.minimum(clear / 550, 6)
        weights[contains_xy(areas[owner].intersection(box), gx, gy)] = .35
        start_mask = contains_xy(a.buffer(step / 2), gx, gy) & ~water
        end_mask = contains_xy(b.buffer(step / 2), gx, gy) & ~water
        start_nodes = [tuple(pos) for pos in np.argwhere(start_mask)]
        nrows, ncols = water.shape
        for _ in range(6):
            best = np.full(water.shape, np.inf)
            best[start_mask] = 0
            origins = {}
            queue = [(0, node) for node in sorted(start_nodes)]
            while queue:
                cost, u = heappop(queue)
                if cost != best[u]:
                    continue
                if end_mask[u]:
                    path = [u]
                    while u in origins:
                        u = origins[u]
                        path.append(u)
                    if len(path) < 2:
                        break
                    coords = [(xs[col], ys[row]) for row, col in path]
                    line = LineString([nearest_points(b, Point(coords[0]))[0], *coords,
                                       nearest_points(a, Point(coords[-1]))[0]])
                    yield line.simplify(step * .23)
                    for row, col in path:
                        weights[max(row - 1, 0):row + 2, max(col - 1, 0):col + 2] *= 1.8
                    break
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                    r, c = u[0] + dr, u[1] + dc
                    if r < 0 or c < 0 or r >= nrows or c >= ncols or water[r, c]:
                        continue
                    if dr and dc and (water[u[0], c] or water[r, u[1]]):
                        continue
                    total = cost + (weights[u] + weights[r, c]) * (1.414 if dr and dc else 1)
                    if total < best[r, c]:
                        best[r, c] = total
                        origins[(r, c)] = u
                        heappush(queue, (total, (r, c)))
            else:
                break


def unanchored_islands(areas, anchors):
    """Drop only unsupported detached pieces with no historical neighbour."""
    removed = []
    for code in sorted(areas):
        for part, count in component_support(areas[code], anchors[code])[1:]:
            if count or any(loc.intersects(part) for key, loc in areas.items() if key != code):
                continue
            areas[code] = polygons(areas[code].difference(part, grid_size=GRID))
            removed.append(part)
    return removed


def all_routes(a, b, areas, land, anchor_tree, anchor_keys, owner):
    yield from paths_between(a, b)
    yield from boundary_routes(a, b, areas, land, anchor_tree, anchor_keys, owner)
    yield from grid_routes(a, b, areas, land, anchor_tree, anchor_keys, owner)


def rebalance_pair(code, a, b, areas, land, anchor_tree, anchor_keys, anchors):
    """Join a kaza and reconnect any one affected neighbour in the same operation."""
    for line in all_routes(a, b, areas, land, anchor_tree, anchor_keys, code):
        first = joined_patch(code, line, 150, areas, land, anchor_tree, anchor_keys, anchors, allow_split=True)
        if not first:
            continue
        changes, patch, split = first
        if not split:
            return changes, patch
        if len(split) != 1:
            continue
        rival, = split
        working = {**areas, **changes}
        rivals = [g for g, inside in component_support(working[rival], anchors[rival]) if inside]
        if len(rivals) != 2:
            continue
        for tail in all_routes(*rivals, working, land, anchor_tree, anchor_keys, rival):
            second = joined_patch(rival, tail, 110, working, land, anchor_tree, anchor_keys, anchors)
            if second:
                next_changes, next_patch, _ = second
                return {**changes, **next_changes}, merge([patch, next_patch])


def open_nested_area(areas, coverage, land, anchor_tree, anchor_keys, anchors, adjusted):
    """Use the nearest adjoining outer edge for a source-backed, formerly enclosed kaza."""
    for code, outer, piece in list(blocked_enclaves(areas, coverage)):
        rival = areas[outer]
        target = polygons(land.difference(rival, grid_size=GRID).difference(piece, grid_size=GRID))
        if target.is_empty:
            continue
        a, b = nearest_points(piece, target)
        local = polygons(target.intersection(b.buffer(6500), grid_size=GRID))
        for line in paths_between(piece, local):
            for width in (400, 200, 115):
                pick = joined_patch(code, line, width, areas, land, anchor_tree, anchor_keys, anchors,
                                    touching=local)
                if pick:
                    changes, patch, _ = pick
                    areas.update(changes)
                    add_adjustment(changes, patch, adjusted)
                    break
            if pick:
                break


def connect_partition(areas, coverage, land, seeds):
    anchors = defaultdict(list)
    anchor_keys, points = [], []
    for xy, key in seeds.items():
        point = Point(xy)
        anchors[key].append(point)
        anchor_keys.append(key)
        points.append(point)
    anchor_tree = STRtree(points)
    lparts = list(parts(land, "Polygon"))
    ltree = STRtree(lparts)

    def land_part(polygon):
        return next(iter(ltree.query(polygon.representative_point(), predicate="within")), -1)

    adjusted = merge_unanchored(areas, anchors)
    before, repaired = [], []
    for key, area in sorted(areas.items()):
        if len(list(parts(area, "Polygon"))) > 1:
            before.append(key)

    progress = True
    while progress:
        progress = False
        for code in before:
            local = component_support(areas[code], anchors[code])
            pairs = sorted((a.distance(b), i, j) for i, (a, _) in enumerate(local)
                           for j, (b, count) in enumerate(local)
                           if j > i and count and land_part(a) == land_part(b))
            for distance, i, j in pairs:
                a, b = local[i][0], local[j][0]
                for line in all_routes(a, b, areas, lparts[land_part(a)], anchor_tree, anchor_keys, code):
                    for width in (420, 230, 115, 60):
                        pick = joined_patch(code, line, width, areas, land, anchor_tree, anchor_keys, anchors)
                        if pick:
                            changes, patch, _ = pick
                            areas.update(changes)
                            add_adjustment(changes, patch, adjusted)
                            repaired.append((code, round(distance / 1000, 2)))
                            progress = True
                            break
                    if pick:
                        break
                if pick:
                    break
        if progress:
            for code, patch in merge_unanchored(areas, anchors).items():
                adjusted[code] = merge([adjusted.get(code, Polygon()), patch])

    for code in before:
        local = [g for g, inside in component_support(areas[code], anchors[code]) if inside]
        if len(local) == 2 and land_part(local[0]) == land_part(local[1]):
            pick = rebalance_pair(code, *local, areas, lparts[land_part(local[0])], anchor_tree, anchor_keys, anchors)
            if pick:
                changes, patch = pick
                areas.update(changes)
                add_adjustment(changes, patch, adjusted)
                print("Rebalanced:", code, flush=True)
    open_nested_area(areas, polygons(merge([coverage, *adjusted.values()])), land,
                     anchor_tree, anchor_keys, anchors, adjusted)
    for code, patch in merge_unanchored(areas, anchors).items():
        adjusted[code] = merge([adjusted.get(code, Polygon()), patch])
    detached = unanchored_islands(areas, anchors)
    unresolved = {}
    for key, geometry in areas.items():
        count = Counter(land_part(part) for part in parts(geometry, "Polygon"))
        if max(count.values(), default=0) > 1:
            unresolved[key] = int(max(count.values()))
    print("Connected pairs:", repaired, "Remaining pieces:", unresolved, flush=True)
    return areas, adjusted, unresolved, detached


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

    areas = partition(coverage, seeds)
    areas, adjusted, unresolved, detached = connect_partition(areas, coverage, land, seeds)
    coverage = polygons(merge([coverage, *adjusted.values()]).difference(merge(detached), grid_size=GRID))
    areas = normalize_partition(areas, coverage, seeds)
    locked = {key: [Point(xy) for xy, owner in seeds.items() if owner == key and xy not in fallback]
              for key in set(seeds.values())}
    for key, sites in locked.items():
        assert all(areas[key].buffer(GRID * 2).covers(site) for site in sites), key
    actual = merge(areas.values())
    overlap = max(0, overlaps(areas.values()))
    difference = actual.symmetric_difference(coverage, grid_size=GRID).area
    print("Topology:", overlap, difference, flush=True)
    assert overlap <= GRID ** 2, overlap
    assert difference <= GRID ** 2 * 2, difference
    assert all(a.is_valid and a.geom_type == "Polygon" for a in areas.values())
    assert not unresolved, unresolved
    assert not list(blocked_enclaves(areas, coverage))


    accepted_count = Counter(seeds.values())
    for entry in entries:
        point = entry.pop("point")
        xy = (point.x, point.y)
        if entry["durum"] != "hesapta":
            continue
        key = entry["kaza_kodu"]
        if seeds.get(xy) != key:
            entry["durum"] = "sinir_destegi_yetersiz"
    edges, common = make_lines(areas)
    fallback_keys = {seeds[xy] for xy in fallback if xy in seeds and seeds[xy] in areas}
    for edge in edges:
        routed = any(key in adjusted for key in edge["kazas"])
        edge["dayanak"] = ("yerlesim_orta_hatti" if (len(edge["kazas"]) == 2 and
            fallback_keys.isdisjoint(edge["kazas"]) and not routed) else "yaklasik_kapsam")
        if routed and len(edge["kazas"]) == 2 and fallback_keys.isdisjoint(edge["kazas"]):
            edge["dayanak"] = "butunluk_duzeltmesi"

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
        "eski_kapsam_destegi": len(fallback_keys), "cevre_siniri_belirsiz_nokta": 0,
        "sinir_hesabina_alinmayan_kaza_kodlari": sorted(set(metadata) - set(areas)),
        "bolunmus_kapsam_km2": round(coverage.area / 1e6, 2),
        "ortusme_m2": round(overlap, 4), "ic_bosluk_m2": round(difference, 4),
        "baglantisi_duzeltilen_kaza": sorted(adjusted), "ayrik_alanlar": unresolved,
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


def update_arabsun():
    """Add Arabsun to the published partition without rebuilding distant kazas."""
    key = "arabsun"
    published = unpack("kaza-ortak-sinirlar-1831-1850")
    points = arabsun_card_points()
    anchors = {set_precision(Point(TO_METRES(*point["coordinates"])), GRID).coords[0]: key
               for point in points}
    footprint = MultiPoint(list(anchors)).convex_hull
    areas = {area["key"]: area for area in published["areas"] if area.get("key")}
    outlines = {code: project(area["geometry"]) for code, area in areas.items()}
    nearby = {code for code, geometry in outlines.items() if geometry.distance(footprint) <= GAP_RADIUS}
    distant = {code: geometry for code, geometry in outlines.items() if code not in nearby}

    districts = json.loads(Path("geo/districts.geojson").read_text())["features"]
    district_shapes = (project(feature["geometry"]) for feature in districts)
    local_land = polygons(merge(geometry for geometry in district_shapes
                                if geometry.distance(footprint) <= 100_000))
    available_land = polygons(local_land.difference(merge(distant.values()), grid_size=GRID))
    local_before = merge(outlines[code] for code in nearby)
    coverage = polygons(merge([local_before, footprint.buffer(NEW_KAZA_RADIUS, quad_segs=6)])
                        .intersection(available_land, grid_size=GRID))
    seeds = {set_precision(Point(TO_METRES(lon, lat)), GRID).coords[0]: code
             for code, lon, lat, _ in published["seeds"] if code in nearby and code != key}
    seeds.update(anchors)

    local, adjusted, unresolved, detached = connect_partition(
        partition(coverage, seeds), coverage, available_land, seeds)
    coverage = polygons(merge([coverage, *adjusted.values()]).difference(merge(detached), grid_size=GRID))
    local = normalize_partition(local, coverage, seeds)
    assert not unresolved, unresolved
    assert set(local) == nearby | {key}
    assert all(shape.is_valid and shape.geom_type == "Polygon" for shape in local.values())
    assert not local[key].interiors
    assert all(local[code].buffer(GRID * 2).covers(Point(xy)) for xy, code in seeds.items())
    assert not list(blocked_enclaves(local, coverage))
    assert overlaps(local.values()) <= GRID ** 2
    assert merge(local.values()).symmetric_difference(coverage, grid_size=GRID).area <= GRID ** 2 * 2
    assert merge(local.values()).intersection(merge(distant.values()), grid_size=GRID).area <= GRID ** 2

    changed = nearby | {key}
    areas[key] = {"key": key, "kaza": "Arabsun", "kind": "KAZA", "nfs": [1758],
                  "evidence": {"points": len(anchors), "inside": len(anchors), "needs_review": False}}
    for code, geometry in local.items():
        areas[code]["geometry"] = export(geometry)
    published["areas"] = [areas[code] for code in sorted(areas)] + [
        area for area in published["areas"] if not area.get("key")]

    edges, _ = make_lines({**distant, **local})
    existing = {tuple(edge["kazas"]): edge.get("dayanak") for edge in published["edges"]}
    for edge in edges:
        if len(edge["kazas"]) == 1:
            edge["dayanak"] = "yaklasik_kapsam"
        else:
            edge["dayanak"] = ("butunluk_duzeltmesi" if adjusted.keys() & set(edge["kazas"])
                               else existing.get(tuple(edge["kazas"])) or "yerlesim_orta_hatti")
    published["edges"] = edges

    published["points"] = [point for point in published["points"] if kaza_key(point["kaza"]) != key] + points
    published["memberships"] = [entry for entry in published["memberships"] if entry.get("kaza_kodu") != key]
    published["memberships"].extend({
        "ad": point["name"], "konum": point["coordinates"], "kaza_kodu": key, "durum": "hesapta",
        "yerlesim_teyidi": True, "kayitlar": [[key, "BOA NFS.d.1758", r["year"], str(r["page"])]
                                              for r in point["nfs"]],
    } for point in points)
    published["seeds"] = [row for row in published["seeds"] if row[0] != key] + [
        [key, *TO_WGS84(*xy), False] for xy in anchors]
    published["kaza_names"][key] = "Arabsun"
    published["stats"].update({
        "kaza": len(areas), "ortak_kenar": sum(len(edge["kazas"]) == 2 for edge in edges),
        "yerlesim_kodu": len(published["memberships"]),
        "orta_hat_destek_noktasi": sum(not row[3] for row in published["seeds"]),
        "bolunmus_kapsam_km2": round((coverage.area + sum(area.area for area in distant.values())) / 1e6, 2),
        "baglantisi_duzeltilen_kaza": sorted(
            (set(published["stats"]["baglantisi_duzeltilen_kaza"]) - changed) | set(adjusted)),
    })
    payload = json.dumps(published, ensure_ascii=False, separators=(",", ":")).encode()
    (DATA / "kaza-ortak-sinirlar-1831-1850.txt").write_bytes(base64.b64encode(gzip.compress(payload, mtime=0)) + b"\n")
    print(f"Arabsun: {len(anchors)} yerleşim, {len(nearby - {key})} komşu kaza, {local[key].area / 1e6:.1f} km²")


if __name__ == "__main__":
    (update_arabsun if sys.argv[1:] == ["--arabsun"] else main)()

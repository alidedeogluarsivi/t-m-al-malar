"""Rebuild the continuous 1831–1850 map from the published NFS and district data.

Run from the repository root with Shapely 2.1 or later.
"""
import base64
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import re
import unicodedata

from shapely import Point, force_2d, make_valid, set_precision, union_all
from shapely.affinity import scale
from shapely.geometry import Polygon, mapping, shape
from shapely.strtree import STRtree


DATA = Path('historical/nfs')
GRID = 0.000001
LONGITUDE_SCALE = 0.766044443  # cos(40 degrees), near the center of the map


def read(path):
    return json.loads(path.read_text())


def unpack(name):
    return json.loads(gzip.decompress(base64.b64decode((DATA / f'{name}.txt').read_bytes())))


def name_key(value):
    value = unicodedata.normalize('NFKD', value.lower().replace('ı', 'i'))
    key = re.sub('[^a-z0-9]', '', value)
    return {'boyabad': 'boyabat', 'kengiri': 'cankiri', 'melan': 'milan',
            'mesudiye': 'milasmesudiye'}.get(key, key)


def polygons(geometry):
    if geometry.geom_type == 'Polygon':
        if not geometry.is_empty:
            yield geometry
    elif geometry.geom_type in ('MultiPolygon', 'GeometryCollection'):
        for part in geometry.geoms:
            yield from polygons(part)


def projected(geometry):
    geometry = scale(force_2d(geometry), xfact=LONGITUDE_SCALE, origin=(0, 0))
    return set_precision(union_all(list(polygons(make_valid(geometry)))), GRID)


def main():
    modern = read(Path('geo/districts.geojson'))['features']
    districts = [projected(shape(feature['geometry'])) for feature in modern]
    by_id = {feature['properties']['id']: i for i, feature in enumerate(modern)}
    district_index = STRtree(districts)
    local = read(Path('districts-local.json'))
    provinces = read(Path('official-addresses/manifest.json'))['provinces']
    district_names = {}
    local_names = {}
    for entry in local:
        province = name_key(provinces[entry['plate_code']])
        district = name_key(entry['name'])
        if entry['id'] in by_id:
            district_names[province, district] = by_id[entry['id']]
            local_names[by_id[entry['id']]] = district
            if district == province:
                district_names[province, 'merkez'] = by_id[entry['id']]

    register_names = defaultdict(set)
    for start in (1831, 1836, 1841, 1846):
        for number, _, _, _, _, names, _, summary in unpack(f'defter-{start}'):
            section = re.search(r'kazasına\s+t[âa]bi\s+(.+?)\s+kazas[ıi]\b', summary, re.I)
            if len(names) == 1 and section and not re.search(r'[,;]|\sve\s', section[1], re.I):
                names = [section[1]]
            register_names[number].update(names)

    old = unpack('kaza-mahalle-alanlari')['areas']
    regional = read(DATA / 'kastamonu-havza-sinirlari.json')
    clips = {(area['kaza'], area['method']): area['geometry'] for area in regional['clip']}
    prior = []
    metadata = {}
    for area in regional['areas'] + old:
        if area.get('kind') in ('NAHİYE', 'ŞEHİR'):
            continue
        raw = clips.get((area['kaza'], area['method']), area['geometry'])
        if not raw:
            continue
        geometry = projected(shape(raw))
        if geometry.is_empty:
            continue
        key = name_key(area['kaza'])
        prior.append((key, geometry, area['method']))
        entry = metadata.setdefault(key, {'kaza': area.get('display_name', area['kaza']).replace(' ≈', ''),
                                         'nfs': set()})
        entry['nfs'].update(area['nfs'])

    def district_for(point, preferred):
        if preferred is not None:
            return preferred if districts[preferred].buffer(GRID * 2).covers(point) else None
        matches = district_index.query(point, predicate='intersects')
        return int(matches[0]) if len(matches) == 1 else None

    documented = defaultdict(dict)
    for entries in read(Path('geo/osmanli_current_map.json'))['by_district'].values():
        for entry in entries:
            current = entry.get('bugun', {})
            ident = current.get('district_id')
            if ident not in by_id or entry.get('eslesme') != 'ilce':
                continue
            if any(re.match(r'^Kazâ \(18(?:3[1-9]|4[0-9]|50)(?:[-–][0-9]+)?\)', line)
                   for line in entry['kayitlar']):
                label = entry['osmanli_adi']
                documented[by_id[ident]][name_key(label)] = label

    claims = defaultdict(lambda: defaultdict(set))

    def claim(x, y, name, number, grade, preferred):
        if not name or not isinstance(x, (float, int)) or not isinstance(y, (float, int)):
            return
        point = Point(x * LONGITUDE_SCALE, y)
        district = district_for(point, preferred)
        if district is None:
            return
        key = name_key(name)
        if key == 'saray' and number in (939, 940):
            key = 'saraydikmen'
            name = 'Saray (Dikmen)'
        if not key:
            return
        entry = metadata.setdefault(key, {'kaza': name, 'nfs': set()})
        entry['nfs'].add(number)
        coord = (round(point.x, 6), round(point.y, 6))
        claims[district][coord].add((grade, key))

    for year in range(1831, 1851):
        for number, _, _, _, name, _, province, district, _, x, y, _, _, _, grade, *_ in unpack(str(year))['records']:
            if not grade:
                continue
            names = register_names[number]
            if not name and len(names) == 1:
                name = next(iter(names))
            claim(x, y, name, number, grade + 1,
                  district_names.get((name_key(province), name_key(district))))

    for ident, places in read(Path('geo/archive-points.json'))['districts'].items():
        for _, y, x, _, registers, *_ in places:
            for number, name in registers:
                names = register_names[number]
                keys = {name_key(value): value for value in names}
                # A multi-kaza register needs an explicit village-level match.
                if len(keys) == 1:
                    canonical = next(iter(keys.values()))
                    if not name or name_key(name) in keys:
                        claim(x, y, canonical, number, 1, by_id.get(ident))
                elif len(keys) > 1 and name_key(name) in keys:
                    claim(x, y, keys[name_key(name)], number, 1, by_id.get(ident))

    prior_index = STRtree([item[1] for item in prior])
    assignments = {}
    evidence = {}
    for i, district in enumerate(districts):
        points = {}
        for coord, choices in sorted(claims[i].items()):
            best = max(rank for rank, _ in choices)
            owners = {owner for rank, owner in choices if rank == best}
            if len(owners) == 1:
                points[coord] = next(iter(owners))
        votes = Counter(points.values())
        matches = documented[i]
        modern_name = local_names.get(i)
        if votes:
            strongest = votes.most_common()
            if modern_name in votes and votes[modern_name] >= 2:
                chosen = modern_name
            elif len(strongest) == 1 or strongest[0][1] > strongest[1][1]:
                chosen = strongest[0][0]
            elif len(matches) == 1 and next(iter(matches)) in votes:
                chosen = next(iter(matches))
            else:
                continue
            assignments[i] = chosen
            evidence[i] = points
        elif len(matches) == 1:
            owner, label = next(iter(matches.items()))
            metadata.setdefault(owner, {'kaza': label, 'nfs': set()})
            assignments[i] = owner
        else:
            footprints = defaultdict(list)
            for j in prior_index.query(district, predicate='intersects'):
                owner, geometry, _ = prior[j]
                footprints[owner].append(district.intersection(geometry, grid_size=GRID))
            coverage = sorted(((union_all(parts, grid_size=GRID).area, owner)
                               for owner, parts in footprints.items()), reverse=True)
            if coverage and coverage[0][0] >= district.area * .30:
                if len(coverage) == 1 or coverage[0][0] >= coverage[1][0] * 1.35:
                    assignments[i] = coverage[0][1]

    # Change a modern district border only where a published village polygon
    # actually meets the neighboring kaza supported by that village's records.
    territory = {i: districts[i] for i in assignments}
    transfers = defaultdict(list)
    for i, points in evidence.items():
        owner = assignments[i]
        rivals = {key for key, count in Counter(points.values()).items() if key != owner and count >= 2}
        if not rivals:
            continue
        ident = modern[i]['properties']['id']
        file = Path('geo/villages') / f'{ident}.geojson'
        if not file.exists():
            continue
        neighbors = defaultdict(list)
        district = districts[i]
        for j in district_index.query(district, predicate='intersects'):
            if j != i and assignments.get(j) in rivals:
                neighbors[assignments[j]].append(districts[j])
        if not neighbors:
            continue
        boundaries = {key: union_all(parts, grid_size=GRID) for key, parts in neighbors.items()}
        claimed_points = [Point(xy) for xy in points]
        claimed_owners = list(points.values())
        point_index = STRtree(claimed_points)
        accepted = []
        for feature in read(file)['features']:
            if not feature.get('geometry'):
                continue
            piece = projected(shape(feature['geometry'])).intersection(territory[i], grid_size=GRID)
            keys = {claimed_owners[j] for j in point_index.query(piece, predicate='covers')}
            if len(keys) != 1:
                continue
            key = next(iter(keys))
            if key in boundaries and piece.intersection(boundaries[key], grid_size=GRID).length > GRID * 20:
                accepted.append(piece)
                transfers[key].extend(polygons(piece))
        if accepted:
            territory[i] = district.difference(union_all(accepted, grid_size=GRID), grid_size=GRID)

    pieces = defaultdict(list)
    for i, geom in territory.items():
        pieces[assignments[i]].extend(polygons(geom))
    for owner, parts in transfers.items():
        pieces[owner].extend(parts)
    land = union_all(districts, grid_size=GRID)
    mainland = max(polygons(land), key=lambda part: part.area)
    shapes = {}
    for owner, pieces_for_owner in pieces.items():
        dissolved = union_all(pieces_for_owner, grid_size=GRID)
        parts = list(polygons(dissolved))
        mainland_parts = [part for part in parts if mainland.covers(part.representative_point())]
        if len(mainland_parts) > 1:
            # Keep the coherent mainland territory with the strongest local
            # evidence. Real islands remain on their own land geometry.
            stationed = [(Point(xy), i) for i, points in evidence.items()
                          if assignments[i] == owner for xy, key in points.items() if key == owner]
            def support(part):
                local = [i for point, i in stationed if part.covers(point)]
                return (any(local_names.get(i) == owner for i in local), len(local), part.area)

            main = max(mainland_parts, key=support)
            parts = [part for part in parts
                     if part is main or not mainland.covers(part.representative_point())]
        shapes[owner] = union_all(parts, grid_size=GRID)

    # A void surrounded by mapped kazas inherits the neighbor with the longest
    # common edge. It never acquires a border made by cutting its interior.
    extent = union_all(list(shapes.values()), grid_size=GRID)
    holes = union_all([Polygon(ring) for part in polygons(extent) for ring in part.interiors],
                      grid_size=GRID).difference(extent, grid_size=GRID)
    gaps = holes.intersection(land, grid_size=GRID)
    owners = list(shapes)
    shape_index = STRtree(list(shapes.values()))
    for gap in polygons(gaps):
        edges = [(gap.intersection(shapes[owners[j]], grid_size=GRID).length, owners[j])
                 for j in shape_index.query(gap, predicate='intersects')]
        if edges and max(edges)[0] > 0:
            owner = max(edges)[1]
            shapes[owner] = shapes[owner].union(gap, grid_size=GRID)

    target = extent.union(gaps, grid_size=GRID)
    partition = union_all(list(shapes.values()), grid_size=GRID)
    gap_area = target.difference(partition, grid_size=GRID).area
    excess_area = partition.difference(target, grid_size=GRID).area
    overlap_area = sum(g.area for g in shapes.values()) - partition.area
    assert max(gap_area, excess_area, overlap_area) < 1e-7, (gap_area, excess_area, overlap_area)

    areas = []
    for owner, geometry in sorted(shapes.items()):
        entry = metadata[owner]
        geographic = scale(geometry, xfact=1 / LONGITUDE_SCALE, origin=(0, 0))
        areas.append({'kaza': entry['kaza'], 'nfs': sorted(entry['nfs']),
                      'method': 'tarihsel_birlestirme', 'geometry': mapping(geographic)})
    for area in regional['areas'] + old:
        if area.get('kind') == 'NAHİYE':
            areas.append(area)
    payload = json.dumps({'areas': areas}, ensure_ascii=False, separators=(',', ':')).encode()
    target_file = DATA / 'kaza-sinirlari-1831-1850.txt'
    target_file.write_bytes(base64.b64encode(gzip.compress(payload, mtime=0)) + b'\n')
    print(f'{len(shapes)} kaza, {sum(map(len, evidence.values()))} değerlendirilen yerleşim noktası, '
          f'{len(list(polygons(gaps)))} kapatılan boşluk. {target_file.stat().st_size} bayt.')


if __name__ == '__main__':
    main()

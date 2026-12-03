"""Rebuild the continuous 1831–1850 map from the published NFS and district data.

Run from the repository root with Shapely 2.1 or later.
"""
import base64
from collections import defaultdict
import gzip
import json
from pathlib import Path
import re
import unicodedata

from shapely import MultiPoint, Point, force_2d, make_valid, set_precision, union_all, voronoi_polygons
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


def split_district(district, seeds):
    owners = set(seeds.values())
    if len(owners) == 1:
        yield next(iter(owners)), district
        return
    cells = voronoi_polygons(MultiPoint(list(seeds)), extend_to=district, ordered=True)
    for owner, cell in zip(seeds.values(), cells.geoms, strict=True):
        piece = district.intersection(set_precision(cell, GRID), grid_size=GRID)
        yield owner, piece


def main():
    modern = read(Path('geo/districts.geojson'))['features']
    districts = [projected(shape(feature['geometry'])) for feature in modern]
    by_id = {feature['properties']['id']: i for i, feature in enumerate(modern)}
    district_index = STRtree(districts)
    local = read(Path('districts-local.json'))
    provinces = read(Path('official-addresses/manifest.json'))['provinces']
    district_names = {}
    for entry in local:
        province = name_key(provinces[entry['plate_code']])
        district = name_key(entry['name'])
        if entry['id'] in by_id:
            district_names[province, district] = by_id[entry['id']]
            if district == province:
                district_names[province, 'merkez'] = by_id[entry['id']]

    register_names = defaultdict(set)
    for start in (1831, 1836, 1841, 1846):
        for number, _, _, _, _, names, *_ in unpack(f'defter-{start}'):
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
        if preferred is not None and districts[preferred].covers(point):
            return preferred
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
    covered = {}
    verified = []
    for i, district in enumerate(districts):
        points = {}
        for coord, choices in sorted(claims[i].items()):
            best = max(rank for rank, _ in choices)
            owners = {owner for rank, owner in choices if rank == best}
            if len(owners) == 1:
                owner = next(iter(owners))
                points[coord] = owner
                verified.append((Point(coord), owner))
        matches = documented[i]
        if not points and len(matches) == 1:
            owner, label = next(iter(matches.items()))
            metadata.setdefault(owner, {'kaza': label, 'nfs': set()})
            point = district.representative_point()
            points[(point.x, point.y)] = owner
        if not points:
            # Use earlier published kaza footprints only where village evidence is absent.
            for j in sorted(prior_index.query(district, predicate='intersects')):
                owner, geometry, method = prior[j]
                overlap = district.intersection(geometry, grid_size=GRID)
                if overlap.area < max(district.area * .07, .00008):
                    continue
                for part in polygons(overlap):
                    if part.area >= max(district.area * .03, .00004):
                        point = part.representative_point()
                        points.setdefault((point.x, point.y), owner)
        if points:
            covered[i] = points

    # Fill enclosed ground without extending an outer boundary across districts
    # for which the published data provides no territorial evidence.
    extent = union_all([districts[i] for i in covered], grid_size=GRID)
    holes = union_all([Polygon(ring) for part in polygons(extent) for ring in part.interiors],
                      grid_size=GRID).difference(extent, grid_size=GRID)
    land = union_all(districts, grid_size=GRID)
    gaps = holes.intersection(land, grid_size=GRID)
    all_seeds = {xy: owner for points in covered.values() for xy, owner in points.items()}
    seed_coords = list(all_seeds)
    seed_index = STRtree([Point(xy) for xy in seed_coords])
    pieces = defaultdict(list)
    for i, points in covered.items():
        for owner, piece in split_district(districts[i], points):
            pieces[owner].extend(polygons(piece))
    for gap in polygons(gaps):
        # Interpolate from adjacent settlements along each enclosed gap.
        search = gap.buffer(.35)
        seeds = {seed_coords[i]: all_seeds[seed_coords[i]]
                 for i in sorted(seed_index.query(search, predicate='intersects'))}
        if not seeds:
            xy = seed_coords[seed_index.nearest(gap)]
            seeds = {xy: all_seeds[xy]}
        for owner, piece in split_district(gap, seeds):
            pieces[owner].extend(polygons(piece))

    shapes = {owner: union_all(parts, grid_size=GRID) for owner, parts in pieces.items() if parts}
    target = extent.union(gaps, grid_size=GRID)
    partition = union_all(list(shapes.values()), grid_size=GRID)
    gap_area = target.difference(partition, grid_size=GRID).area
    excess_area = partition.difference(target, grid_size=GRID).area
    overlap_area = sum(g.area for g in shapes.values()) - partition.area
    assert max(gap_area, excess_area, overlap_area) < 1e-7, (gap_area, excess_area, overlap_area)
    missed = sum(not shapes[owner].buffer(GRID * 2).covers(point) for point, owner in verified)
    assert missed == 0, missed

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
    print(f'{len(shapes)} kaza, {len(covered)} ilçe, {len(verified)} yerleşim noktası, '
          f'{len(list(polygons(gaps)))} kapatılan boşluk. {target_file.stat().st_size} bayt.')


if __name__ == '__main__':
    main()

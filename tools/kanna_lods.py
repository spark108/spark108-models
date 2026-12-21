"""Build Kanna's LODs from the original lofts and the full OBJ's baked palette."""
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def sections(mesh):
    # Each solid has consecutive rings of quads followed by two cap polygons.
    start = 0
    while start < len(mesh.polygons):
        first = mesh.polygons[start].vertices
        width = first[0] - first[-1]
        end = start
        while end < len(mesh.polygons):
            face = mesh.polygons[end].vertices
            if len(face) != 4 or face[0] - face[-1] != width:
                break
            end += 1
        if (width < 4 or start == end or (end - start) % width or end + 1 >= len(mesh.polygons)
                or any(len(mesh.polygons[i].vertices) != width for i in (end, end + 1))):
            raise ValueError(f'Unexpected cross sections in {mesh.name}')
        yield first[-1], width, 1 + (end - start) // width
        start = end + 2


def profile(name, index, width, count, far):
    """Select rings along the part and the number of sides around each ring."""
    last = count - 1
    full = range(count)
    ends = [0, last]
    box = ends, 4
    if name.startswith('Каре'):
        return ([0, 2, 4, 11] if far else [0, 1, 2, 4, 9, 11]), 4
    if name.startswith('Шапка'):
        return [0, 2, 4, 6, 10], 8
    if name.startswith('Верхние пряди'):
        return None if far else ([0, 2, 4], 4)
    if name.startswith('Боковые пряди'):
        return ([0, 2, 7] if far else [0, 1, 3, 5, 7]), 4
    if name.startswith('Чёлка'):
        return ([0, 2, last] if far else [0, 1, 2, last - 1, last]), 4
    if name.startswith('Прядь'):
        if far and index == 1:
            return None
        return ([0, 4, 6, 7] if far else [0, 2, 3, 5, 6, 7]), 4
    if name.startswith('Ободок'):
        return ([0, 2, 4, 6, 7] if far else full), 4
    if name.startswith('Рог'):
        if index == 0:
            return ([0, 3, 6, 8, 10, 11], 4) if far else (full, 8)
        return box if far or index != 2 else ([0, 2, 4, 5], 4)
    if name.startswith('Бусина'):
        return ([0, 2, 4] if far else full), 8
    if name.startswith('Связка'):
        return [0, 2, 4], 4
    if name.startswith('Косичка'):
        return ([0, 3, 5, 6, 8] if far else full), 4
    if name.startswith('Лицо'):
        return [0, 2, 5, 6, 7], 8
    if name.startswith(('Ушко', 'Основа платья')):
        return None
    if name.startswith(('Бант', 'Шея', 'Ножка')):
        return box
    if name.startswith('Гольф'):
        if 'кружево' not in name:
            return ([0, 3, 12] if far else [0, 1, 3, 6, 10, 12]), 4
        if index == 0:
            return [0, 2, 3], 8
        return None if (far and index != 2) or count == 2 else box
    if name.startswith('Туфля'):
        if 'подошва' in name:
            return [0, 2, 4], 4
        return ([0, 1, 3], 4) if 'подъём' in name else box
    if 'стебель' in name:
        if index:
            return None
        return ([0, 3, 5, 8, 12], 4) if far else ([0, 2, 3, 4, 6, 7, 8, 9, 12], 6)
    if 'помпон' in name:
        if index == 0:
            return ([0, 2, 3, 5] if far else full), 8
        # The four equatorial ridges define the tuft's depth at both distances.
        return box if (index > 4 and index % 4 == 0) or (index <= 4 and not far) else None
    if name.startswith('Рукав'):
        return ([0, 3, 5, 6, 8], 8) if far else (full, 12)
    if name.startswith(('Манжета', 'Воротник')):
        if index:
            return None if far else box
        if name.startswith('Манжета'):
            return [0, 1, 3], (8 if far else 12)
        return ends, (8 if far else 16)
    if name.startswith(('Ладошка', 'Планка')):
        return None if index and far else box
    if 'юбка' in name or name.startswith('Блуза'):
        if 'складки' in name:
            return ([0, last - 1, last] if far else full), width // 3
        return None if far else box
    if name.startswith('Пуговица'):
        return box if index else ([0, 2, 5], 4 if far else 8)
    if 'окантовка' in name:
        return None if index in (1, 3) else ([0, 3, 6, 9], 4)
    if name.startswith('Шнуровка'):
        return [0, 2, 4], 4
    if 'сукно' in name:
        return [0, 2, 4, 7, 10], (16 if far else 32)
    if 'фестоны' in name:
        return None if far else box
    if 'жаккард' in name:
        return ([0, 1, 10, 11], 20) if far else ([0, 1, 3, 4, 7, 8, 10, 11], 120)
    raise ValueError(f'No LOD profile for {name}')


def panels(name, rings, rows, sides, far):
    """Yield a panel and the point on the source surface that supplies its color."""
    width = len(rings[0])
    square = sides == 4 and width > 4 and not name.startswith(('Хвост', 'Пуговица'))
    if square or (sides == 8 and width in (10, 14, 18, 22, 28)):
        # Find the eight ends of the chamfers, ignoring subdivisions for color.
        edges = [(rings[0][(i + 1) % width] - p).normalized() for i, p in enumerate(rings[0])]
        corners = sorted(range(width), key=lambda i: edges[i - 1].dot(edges[i]))[:8]
        columns = sorted(corners)[::2 if square else 1]
    elif 'жаккард' in name and not far:
        # Keep the six color boundaries within each repeat of the woven squares.
        columns = [i * 10 + j for i in range(20) for j in (0, 1, 3, 4, 7, 8)]
    else:
        columns = [round(i * width / sides) for i in range(sides)]

    def ring(i):
        points = rings[i]
        result = []
        for j in columns:
            p = points[j]
            if square:
                # Restore the corner at the intersection of the two straight edges.
                p = p + (points[j - 1] - p).project(p - points[(j + 1) % width])
            if far and 'складки' in name:
                # The distant skirt includes the volume of the omitted frills.
                t = i / (len(rings) - 1)
                p = Vector((p.x * (1 + .055 * t), p.y - .013 * t, p.z * (1 + .065 * t)))
            result.append(p)
        return result

    upper = ring(rows[0])
    covered = ('складки', 'Рукав', 'Гольф', 'Ножка', 'Чёлка', 'Косичка', 'Воротник', 'жаккард')
    if not any(label in name for label in covered):
        yield upper, None
    for top, bottom in zip(rows, rows[1:]):
        lower = ring(bottom)
        middle = (top + bottom - 1) // 2
        if ('сукно' in name and top < 4) or 'Верхние пряди' in name:
            middle = bottom - 1
        for j, (left, right) in enumerate(zip(columns, columns[1:] + [width])):
            col = (left + right - 1) // 2
            a, b = rings[middle], rings[middle + 1]
            nxt = (col + 1) % width
            sample = (a[col] + a[nxt] + b[col] + b[nxt]) * .25
            if far and 'складки' in name:
                hem = rings[-1][col]
                sample = Vector((hem.x * 1.15, hem.y - .004, hem.z * 1.15))
            elif 'окантовка' in name and width == 12 and left == 0:
                sample = (a[0] + b[1]) * .5
            k = (j + 1) % sides
            yield [lower[j], lower[k], upper[k], upper[j]], sample
        upper = lower
    if 'жаккард' not in name:
        yield upper[::-1], None


def build(vertices, faces, paint, far):
    source = {}
    for i, (group, shade) in enumerate(paint):
        source.setdefault(group, []).append(i)
    trees = {g: BVHTree.FromPolygons(vertices, [faces[i] for i in ids], all_triangles=True)
             for g, ids in source.items()}
    coords, groups = {}, {}
    bounds = [(min(axis), max(axis)) for axis in zip(*vertices)]

    def add(group, points, shade):
        xyz = [tuple(round(max(lo, min(hi, c)), 7) for c, (lo, hi) in zip(v, bounds))
               for v in points]
        for j in range(1, len(xyz) - 1):
            tri = xyz[0], xyz[j], xyz[j + 1]
            a, b, c = map(Vector, tri)
            if (b - a).cross(c - a).length < 1e-10:
                continue
            ids = [coords.setdefault(v, len(coords) + 1) for v in tri]
            groups.setdefault(group, []).append((ids, shade))

    # Use only the front of each pixel, preserving every eye and cheek color.
    for group in ('eyes', 'ice_eyes', 'face'):
        for i in source[group]:
            a, b, c = (Vector(vertices[j]) for j in faces[i])
            if (b - a).cross(c - a).z > 0:
                add(group, [a, b, c], paint[i][1])

    with bpy.data.libraries.load(str(Path(__file__).with_name('kanna.blend'))) as (src, dst):
        dst.collections = src.collections
    for collection in dst.collections:
        if 'spark108_group' not in collection:
            continue
        for obj in collection.objects:
            if obj.type != 'MESH' or obj.hide_render or obj.get('spark108_flat'):
                continue
            group = obj.get('spark108_group', collection['spark108_group'])
            points = []
            for v in obj.data.vertices:
                x, y, z = obj.matrix_basis @ v.co
                points.append(Vector((x, z, -y)))
            for index, (start, width, count) in enumerate(sections(obj.data)):
                spec = profile(obj.name, index, width, count, far)
                if spec is None:
                    continue
                rings = [points[i:i + width] for i in range(start, start + width * count, width)]
                for polygon, sample in panels(obj.name, rings, *spec, far):
                    if sample is None:
                        sample = sum(polygon, Vector()) / len(polygon)
                    nearest = trees[group].find_nearest(sample)[2]
                    add(group, polygon, paint[source[group][nearest]][1])
    if groups.keys() != source.keys() or [(min(c), max(c)) for c in zip(*coords)] != bounds:
        raise ValueError('Kanna LOD does not match the groups and bounds of the original OBJ')
    return coords, groups

"""Generate two reduced OBJ files per statue, retaining the original palette."""
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kanna_lods
import tohru_lods


MODELS = Path(__file__).resolve().parents[1] / 'src/main/resources/assets/spark108models/models'
STATUES = ('frost_dragon', 'violet_blossom', 'kanna', 'tohru', 'tohru_smile')
TARGETS = (10000, 4000)
FIXED = {'eyes', 'ice_eyes', 'ice_horns', 'ice_brooch', 'ice_frost_petals'}
DELICATE = {'frost_ribbons', 'blossoms', 'tabard', 'arms'}
BLOSSOM_DETAILS = {'gauntlets', 'corset', 'collar', 'horns', 'stockings', 'gloves'}


def read_model(path):
    vertices, shades, faces, paint = [], [], [], []
    for line in path.read_text(encoding='ascii').splitlines():
        fields = line.split()
        if not fields:
            continue
        if fields[0] == 'v':
            vertices.append(tuple(map(float, fields[1:])))
        elif fields[0] == 'vt':
            shades.append(line)
        elif fields[0] == 'g':
            group = fields[1]
        elif fields[0] == 'f':
            corners = [tuple(map(int, pair.split('/'))) for pair in fields[1:]]
            if len(corners) != 3 or len({uv for _, uv in corners}) != 1:
                raise ValueError(f'Expected a triangle with one palette entry in {path.name}')
            faces.append(tuple(v - 1 for v, _ in corners))
            paint.append((group, shades[corners[0][1] - 1]))
    return vertices, faces, paint


def geometry_weights(obj, name, vertices, faces, by_group, bounds):
    # Keep outline extrema, soles and facial inlays fixed. Smaller weights
    # discourage collapses on narrow ornaments and overlapping clothing.
    fixed = {i for i, point in enumerate(vertices)
             if any(coord in limits for coord, limits in zip(point, bounds))}
    movable = obj.vertex_groups.new(name='movable')
    movable.add(list(range(len(vertices))), 1, 'REPLACE')
    for group, indices in by_group.items():
        points = {v for i in indices for v in faces[i]}
        if group in FIXED:
            fixed.update(points)
        elif group == 'porcelain':
            fixed.update(v for v in points if vertices[v][1] > bounds[1][1] * .7)
        elif name == 'frost_dragon' and group == 'stockings':
            # The blue gradient is painted in horizontal bands.
            fixed.update(v for v in points if vertices[v][1] < bounds[1][1] * .30)
        elif group in DELICATE:
            movable.add(list(points), .4, 'REPLACE')
        elif name == 'violet_blossom' and group in BLOSSOM_DETAILS:
            movable.add(list(points), .86, 'REPLACE')
    movable.remove(list(fixed))
    return movable.name


def simplify(name, vertices, faces, paint, target):
    mesh = bpy.data.meshes.new('statue')
    mesh.from_pydata(vertices, [], faces)
    # Do not let the modifier interpolate UVs between unrelated palette cells.
    source = mesh.attributes.new('source_face', 'INT', 'FACE')
    source.data.foreach_set('value', list(range(len(faces))))
    obj = bpy.data.objects.new('statue', mesh)
    bpy.context.collection.objects.link(obj)
    try:
        bounds = [(min(axis), max(axis)) for axis in zip(*vertices)]
        by_group = {}
        for i, (group, _) in enumerate(paint):
            by_group.setdefault(group, []).append(i)
        # A collapsed petal may inherit a dark shade from its base even at its tip.
        # Sample the original surface within the same part and lighting layer.
        surfaces = {group: BVHTree.FromPolygons(vertices, [faces[i] for i in indices], all_triangles=True)
                    for group, indices in by_group.items() if group not in FIXED}
        decimate = obj.modifiers.new('Reduce', 'DECIMATE')
        decimate.ratio = target / len(faces)
        decimate.use_collapse_triangulate = True
        decimate.vertex_group = geometry_weights(obj, name, vertices, faces, by_group, bounds)
        result = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        tags = result.attributes['source_face'].data
        groups = {}
        points = {}
        for poly in result.polygons:
            group, shade = paint[tags[poly.index].value]
            if group in surfaces:
                nearest = surfaces[group].find_nearest(poly.center)[2]
                shade = paint[by_group[group][nearest]][1]
            coords = [tuple(round(max(lo, min(hi, c)), 7)
                            for c, (lo, hi) in zip(result.vertices[i].co, bounds))
                      for i in poly.vertices]
            if len(set(coords)) < 3 or not poly.area:
                continue
            indices = [points.setdefault(p, len(points) + 1) for p in coords]
            groups.setdefault(group, []).append((indices, shade))
        if [(min(axis), max(axis)) for axis in zip(*points)] != bounds:
            raise ValueError('Decimation changed the statue bounds')
        if groups.keys() != by_group.keys():
            raise ValueError(f'Lost groups: {by_group.keys() - groups.keys()}')
        return points, groups
    finally:
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)


def generate(name):
    original = read_model(MODELS / (name + '.obj'))
    for level, target in enumerate(TARGETS, 1):
        if name == 'kanna':
            points, groups = kanna_lods.build(*original, far=level == 2)
        elif name in ('tohru', 'tohru_smile'):
            points, groups = tohru_lods.build(*original, far=level == 2)
        else:
            points, groups = simplify(name, *original, target)
        if sum(map(len, groups.values())) > target:
            raise ValueError(f'{name} LOD {level} exceeds the budget of {target} triangles')
        palette = dict.fromkeys(shade for triangles in groups.values() for _, shade in triangles)
        uv = {shade: i for i, shade in enumerate(palette, 1)}
        path = MODELS / f'{name}_lod{level}.obj'
        with path.open('w', encoding='ascii', newline='\n') as out:
            out.write(f'mtllib {name}.mtl\n')
            for point in points:
                out.write('v %.7f %.7f %.7f\n' % point)
            for shade in uv:
                out.write(shade + '\n')
            out.write('s off\nusemtl Porcelain\n')
            for group, triangles in groups.items():
                out.write('g ' + group + '\n')
                for indices, shade in triangles:
                    out.write('f ' + ' '.join(f'{v}/{uv[shade]}' for v in indices) + '\n')
        print(f'{path.name}: {len(points)} vertices, {sum(map(len, groups.values()))} triangles')


if __name__ == '__main__':
    selected = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for statue in selected or STATUES:
        if statue not in STATUES:
            raise ValueError(f'Unknown statue: {statue}')
        generate(statue)

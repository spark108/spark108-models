"""Export an editable Blender statue through Spark108's common palette baker."""
from pathlib import Path

import bpy

from mesh import V, export, face, faces, part


def emit(obj, group):
    # Keep the original facets. The bevels in the studio scene are for close-ups.
    mesh = obj.data
    pigments = mesh.color_attributes['Pigment'].data
    part(obj.get('spark108_group', group))
    flat = obj.get('spark108_flat', False)
    points = []
    for vertex in mesh.vertices:
        x, y, z = obj.matrix_world @ vertex.co
        points.append(V((x, -z, -y)) * 1000)

    def polygon(indices, poly):
        coords = [points[i] for i in indices]
        edge = coords[1] - coords[0]
        side = coords[-1] - coords[0]
        normal = edge.cross(side)
        # Collinear samples on a cap can produce slivers that collapse at OBJ precision.
        if normal.length <= 0.0005 * max(edge.length, side.length):
            return
        color = V(pigments[poly.loop_start].color_srgb[:3]) * 255
        glow = mesh.materials[poly.material_index].get('spark108_glow', False)
        # Reflected construction coordinates reverse the winding of the Blender mesh.
        face(coords, color, -normal, glow, flat)

    # Bake each quad as one facet. Blender triangulates the concave end caps.
    for poly in mesh.polygons:
        if len(poly.vertices) <= 4:
            polygon(poly.vertices, poly)
    for tri in mesh.loop_triangles:
        poly = mesh.polygons[tri.polygon_index]
        if len(poly.vertices) > 4:
            polygon(tri.vertices, poly)


def export_scene(asset, height):
    source = Path(__file__).with_name(asset + '.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    faces.clear()
    for collection in bpy.data.collections:
        if 'spark108_group' in collection:
            for obj in collection.objects:
                if obj.type == 'MESH' and not obj.hide_render:
                    emit(obj, collection['spark108_group'])
    export(asset, height)

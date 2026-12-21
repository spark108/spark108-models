"""Reduce Tohru's exported lofts without blurring painted bands across triangles."""
from mathutils import Vector


def sections(triangles):
    # mesh.loft emits a strip of pairs (d,c,b), (d,b,a) for each row,
    # then a triangle fan on either end of the solid.
    start = 0
    while start < len(triangles):
        first = triangles[start][0][0]
        end = start
        while end + 1 < len(triangles):
            end += 2
            if triangles[end - 2][0][1] == first:
                break
        stride = end - start
        if stride < 8:
            raise ValueError('Missing ring in Tohru mesh')
        while (end + 1 < len(triangles) and triangles[end + 1][0][2] == triangles[end - stride][0][0]
               and triangles[end][0][0] == triangles[end + 1][0][0]):
            end += stride
        if end + stride > len(triangles):
            raise ValueError('Missing end caps in Tohru mesh')
        yield triangles[start:end + stride], stride // 2, 1 + (end - start) // stride
        start = end + stride


def profile(group, width, count, far):
    last = count - 1
    ends = [0, last]
    full = range(count)
    if group == 'skirt':
        repeat = (0, 2) if far else (0, 2, 3)
        return ([0, 4, 7, 9] if far else [0, 2, 4, 6, 7, 8, 9]), [
            5 * i + j for i in range(20) for j in repeat]
    if group == 'blouse' and width == 14:
        return (ends if far else full), list(range(width))
    if group == 'belt' or (group == 'lace' and width >= 16):
        return (ends if far else full), list(range(0, width, 2))
    # Width includes the extra color subdivisions along each chamfered rectangle.
    # 'front' is the last sample on the front edge, just before the bevel.
    front = {4: 1, 8: 1, 10: 2, 12: 2, 14: 3, 16: 3, 18: 4, 20: 4, 28: 7}[width]
    if group == 'frost_tie' and width == 12:
        front = 3
    half = width // 2
    box = [0, front + 1, half, half + front + 1] if width > 4 else list(range(4))
    bevel = [c + i for c in (0, half) for i in (0, front, front + 1, half - 1)]
    if width == 28:
        return ([0, 2, last - 2, last] if far else full), bevel
    if group == 'hair':
        if width == 10:
            return ([0, 4, 7, 8, 10, 12] if far else full), box
        return ([0, 2, last - 1, last] if far else full), box if far else bevel
    if group == 'lace':
        if width == 12:
            return (ends if far else [0, 1, 3, 4]), box
        return ends, box
    if group == 'stockings' and width == 16:
        return ([0, 2, 6, 7] if far else full), box if far else bevel
    if group in ('arms', 'horns', 'shoes'):
        return (ends if far and width != 20 else full), box if far or width == 8 else bevel
    if group in ('gloves', 'dress', 'headdress', 'frost_tie', 'bow'):
        return ([0, last // 2, last] if far and last > 2 else full), box
    return ends, box


def ring(vertices, solid, width, row, cols):
    # For the first row read the top of each quad, otherwise its bottom.
    start = max(0, row - 1) * 2 * width
    offset, corner = (1, 2) if row == 0 else (0, 0)
    points = [Vector(vertices[solid[start + 2 * j + offset][0][corner]]) for j in range(width)]
    if len(cols) == 4 and width > 4 and cols[1] > 1:
        # Extend each long edge to the original corner when removing a bevel.
        for j in cols:
            p = points[j]
            points[j] = p + (points[j - 1] - p).project(p - points[j + 1])
    return [points[j] for j in cols]


def build(vertices, faces, paint, far):
    source = {}
    for face, (group, shade) in zip(faces, paint):
        source.setdefault(group, []).append((face, shade))
    bounds = [(min(axis), max(axis)) for axis in zip(*vertices)]
    coords, groups = {}, {}

    def add(points, shade):
        xyz = [tuple(round(max(lo, min(hi, c)), 7) for c, (lo, hi) in zip(v, bounds))
               for v in points]
        for j in range(1, len(xyz) - 1):
            tri = xyz[0], xyz[j], xyz[j + 1]
            a, b, c = map(Vector, tri)
            if (b - a).cross(c - a).length < 1e-10:
                continue
            ids = [coords.setdefault(v, len(coords) + 1) for v in tri]
            groups.setdefault(group, []).append((ids, shade))

    for group, triangles in source.items():
        if group in ('eyes', 'ice_eyes', 'face', 'tail', 'frost_tail', 'frost_scales'):
            for i, (face, shade) in enumerate(triangles):
                if group == 'frost_scales' and far:
                    # Each row has five scales, each with five wedges and two rim
                    # triangles per wedge. Keep the two ridges defining the outline.
                    if i % 3 or (i // 15) % 5 not in (2, 3):
                        continue
                add([vertices[k] for k in face], shade)
            continue
        for solid, width, count in sections(triangles):
            if far and group == 'lace' and count == 3 and width == 8:
                continue
            # The hem overlaps a continuous white lining. The small shoulder
            # ruffles share its topology but sit above the waist.
            hem = (group == 'lace' and width == 8 and count == 4
                   and vertices[solid[0][0][0]][1] < .8)
            if hem and far:
                upper = ring(vertices, solid, width, 0, [0, 1])
                lower = ring(vertices, solid, width, 2, [0, 1])
                add(lower + upper[::-1], solid[2 * width][1])
                continue
            if hem:
                rows, cols = [0, 2, 3], [0, 1, 4, 5]
            else:
                rows, cols = profile(group, width, count, far)
            upper = ring(vertices, solid, width, 0, cols)
            if group not in ('arms', 'stockings', 'blouse', 'skirt', 'gloves'):
                add(upper, solid[-2 * width][1])
            for top, bottom in zip(rows, rows[1:]):
                lower = ring(vertices, solid, width, bottom, cols)
                row = bottom - 1 if hem else (top + bottom - 1) // 2
                for i, (left, right) in enumerate(zip(cols, cols[1:] + [width])):
                    j = (i + 1) % len(cols)
                    col = (left + right - 1) // 2
                    shade = solid[2 * (row * width + col)][1]
                    add([lower[i], lower[j], upper[j], upper[i]], shade)
                upper = lower
            add(upper[::-1], solid[-1][1])
    if groups.keys() != source.keys() or [(min(c), max(c)) for c in zip(*coords)] != bounds:
        raise ValueError('Tohru LOD does not match the groups and bounds of the original OBJ')
    return coords, groups

"""Faceted solids and OBJ export. Run inside Blender's Python (see README)."""
from math import cos, sin, tau, sqrt
from pathlib import Path
import struct
import zlib

from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'src/main/resources/assets/spark108models'
OUT = ASSETS / 'models'
NAME = 'frost_dragon'
faces = []
group = 'body'


def part(name):
    global group
    group = name


def rgb(code):
    if isinstance(code, str):
        return V(bytes.fromhex(code))
    return V(code)


def ramp(keys, t):
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return rgb(a).lerp(rgb(b), max(0, (t-t0)/(t1-t0)))
    return rgb(keys[-1][1])


def face(points, color, outside, glow=False, flat=False):
    p = list(map(V, points))
    normal = (p[1]-p[0]).cross(p[-1]-p[0]).normalized()
    if normal.dot(V(outside)) < 0:
        p.reverse()
        normal.negate()
    assert normal.length > 0.99, (group, p)
    faces.append((('ice_' if glow else '') + group, p, normal, rgb(color), glow, flat))


def rect(c=.72):
    return [(-c,1), (c,1), (1,c), (1,-c), (c,-1), (-c,-1), (-1,-c), (-1,c)]


def oval(n=12, power=1):
    def curve(x):
        return (1 if x >= 0 else -1)*abs(x)**power
    return [(curve(sin(tau*(i-.5)/n)), curve(cos(tau*(i-.5)/n))) for i in range(n)]


def loft(rows, colors, profile=None, *, sweep=False, glow=(), ends=True, twist=0, warp=None):
    """Rows are x, y (down), z (front), half width, half depth. Sweep follows the spine."""
    profile = profile or rect()
    centers = [V(r[:3]) for r in rows]
    rings = []
    n = len(profile)
    for i, (row, o) in enumerate(zip(rows, centers)):
        right, front = V((1,0,0)), V((0,0,1))
        if sweep:
            tangent = (centers[min(i+1, len(rows)-1)] - centers[max(0, i-1)]).normalized()
            right = tangent.cross(front).normalized()
            front = right.cross(tangent).normalized()
        a = twist(i) if callable(twist) else twist
        axis = right*cos(a) + front*sin(a)
        depth = front*cos(a) - right*sin(a)
        ring = []
        for j, (u, v) in enumerate(profile):
            p = o + axis*(u*row[3]) + depth*(v*row[4])
            if warp:
                p = warp(p, i, j, u, v)
            ring.append(p)
        rings.append(ring)

    def paint(i, j):
        if callable(colors):
            return colors(i, j)
        return colors if isinstance(colors, str) else colors[i]

    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            k = (j+1) % n
            outward = a[j]+a[k]+b[j]+b[k]-2*(centers[i]+centers[i+1])
            face([a[j], a[k], b[k], b[j]], paint(i,j), outward, i in glow)
    if ends:
        for i, k, row in [(0,1,0), (-1,-2,len(rows)-2)]:
            for j in range(n):
                face([centers[i], rings[i][j-1], rings[i][j]], paint(row, j-1),
                     centers[i]-centers[k], row in glow)


def tube(rows, colors, profile=None, **kw):
    loft(rows, colors, profile, sweep=True, **kw)


def box(x,y,z, w,h,d, color, **kw):
    loft([(x, y-h/2, z, w/2,d/2), (x, y+h/2, z, w/2,d/2)],
         color, [(-1,1),(1,1),(1,-1),(-1,-1)], **kw)


def plate(xy, z, color, *, glow=False, flat=True):
    """Flush inlay, only the front is exposed."""
    pts = [(x,y,z(x,y) if callable(z) else z) for x,y in xy]
    face(pts, color, (0,0,1), glow, flat)


def gem(x,y,z,w,h,d, colors, glow=False, n=6):
    rim = [V((x+sin(tau*i/n)*w, y-cos(tau*i/n)*h,z)) for i in range(n)]
    crown = [p*.55+V((x,y,z))*.45+V((0,0,d*.76)) for p in rim]
    center = V((x,y,z+d))
    for j in range(n):
        outward = rim[j]+rim[j-1]-2*V((x,y,z-d))
        face([rim[j-1],rim[j],crown[j],crown[j-1]], colors[j%len(colors)], outward, glow)
        face([crown[j-1],crown[j],center],colors[(j+1)%len(colors)], (0,0,1), glow)
        face([rim[j],rim[j-1],(x,y,z-d*.6)],colors[0],(0,0,-1))


def png(path, width, height, channels, data):
    def chunk(tag, b):
        return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b))
    line = width*channels
    rows = b''.join(b'\0'+data[i:i+line] for i in range(0,len(data),line))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>IIBBBBB',
                     width,height,8,2 if channels == 3 else 6,0,0,0)) +
                     chunk(b'IDAT',zlib.compress(rows,9))+chunk(b'IEND',b''))


def export(asset=NAME, height=1.8):
    # Turn screen-space construction coordinates into right-handed Y-up OBJ coordinates.
    vertices, groups, palette = {}, {}, {}
    points, polygons = [], []
    for _, poly, _, _, _, flat in faces:
        if flat:
            continue
        polygons.append(list(range(len(points), len(points)+len(poly))))
        points.extend(poly)
    tree = BVHTree.FromPolygons(points, polygons)
    key = V((-.48,-.77,.69)).normalized()
    rays = []
    for i in range(48):
        z = (i+.5)/48
        r = sqrt(1-z*z)
        rays.append(V((cos(2.4*i)*r,sin(2.4*i)*r,z)))
    low = min(p.y for p in points)
    high = max(p.y for p in points)
    scale = height/(high-low)
    print(f'Bounds: y={low:.1f}..{high:.1f}, scale {scale:.8f}')
    for name, poly, normal, c, glow, flat in faces:
        if not flat:
            center = sum(poly, V())/len(poly)
            # Local cavity shadows and cool fill, pre-baked so detail survives flat game lighting.
            rot = normal.to_track_quat('Z','Y')
            occ = 0
            if not glow:
                for r in rays:
                    p = poly[int(r.z*len(poly))]
                    hit = tree.ray_cast(center.lerp(p, .56)+normal*.4,rot @ r,85)[3]
                    if hit is not None:
                        occ += (1-hit/85)*(.4+r.z*1.2)/len(rays)
            light = .81 + .32*max(0,normal.dot(key)) + .05*abs(normal.x)
            if name in ('porcelain','stockings','arms'):
                occ *= .32
            light += .035*max(0, -normal.z)
            if glow:
                light = .97 + .06*max(0,normal.dot(key))
            c = V((c.x*(light-.39*occ), c.y*(light-.36*occ), c.z*(light-.23*occ+.03)))
        tint = bytes(max(0,min(255,round(v))) for v in c)
        if name in ('wing', 'spars', 'aurora', 'tail') and c.y > 140:
            name = 'frost_' + name
        mat = palette.setdefault(tint,len(palette)+1)
        idx = []
        for p in reversed(poly):
            pos = tuple(round(v*scale,7) for v in (p.x,high-p.y,p.z))
            idx.append(vertices.setdefault(pos,len(vertices)+1))
        for j in range(1,len(idx)-1):
            groups.setdefault(name,[]).append((idx[0],idx[j],idx[j+1],mat))

    OUT.mkdir(parents=True, exist_ok=True)
    size = 1
    while size*size < len(palette):
        size *= 2
    colors = list(palette)+[bytes(3)]*(size**2-len(palette))
    atlas = b''.join(b''.join(c*4 for c in colors[i:i+size])*4 for i in range(0,len(colors),size))
    png(OUT/(asset+'.png'),size*4,size*4,3,atlas)
    with (OUT/(asset+'.obj')).open('w',encoding='ascii',newline='\n') as f:
        f.write(f"# Spark108 Models | {asset.replace('_',' ').title()} | Y up, 1 unit = 1 block\n")
        f.write(f'mtllib {asset}.mtl\n')
        for p in vertices:
            f.write('v %.7f %.7f %.7f\n'%p)
        for i in range(len(palette)):
            f.write('vt %.7f %.7f\n'%(((i%size)+.5)/size,1-((i//size)+.5)/size))
        f.write('s off\nusemtl Porcelain\n')
        for name, tris in groups.items():
            f.write('g '+name+'\n')
            for a,b,c,m in tris:
                f.write(f'f {a}/{m} {b}/{m} {c}/{m}\n')
    (OUT/(asset+'.mtl')).write_text('newmtl Porcelain\nKd 1 1 1\nKs 0 0 0\nillum 1\nmap_Kd '+asset+'.png\n',encoding='ascii')
    print(f'{len(vertices)} vertices, {sum(map(len,groups.values()))} triangles, {len(palette)} shades')


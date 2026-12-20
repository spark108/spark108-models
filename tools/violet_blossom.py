"""Lady of the Blossoms. Construction units run downwards from the horn tips."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0,str(Path(__file__).parent))
from mesh import V, part, loft, tube, oval, rect, face, gem, plate, ramp, rgb, export, faces

sides = (-1, 1)
ink = '151020'
jet = '251932'
plum = '492451'
velvet = '341b4d'
iris = '8437b1'
orchid = 'c95aff'
silk = 'ed94fb'
cream = 'ffe4db'
blush = 'f7b6ba'
gold = ['fff5ad','ffc363','b66719','7f391c','e69a35','ffdf77']
pink = ['ffe2f8','ff76d8','c7218e','8f106a','ed3d98','ff64ca']
lavender = ['673196','bb4ce0','ef98ff']
rose = ['932674','e755b0','fface7']
lily = ['e98994','ffe8ed','fffdf3']
lilac = ['783786','d285f5','ffd2ff']
silver = ['706485','baafc9','e9e1eb','fffcff']
hair = [(180,'8d40b5'),(234,'bc5cda'),(281,'a847cf'),(324,'9540c0'),
        (373,'be5fea'),(408,'aa4ad0'),(466,'7b319c'),(570,'5a207e'),
        (678,'8e319f'),(771,'b744ba'),(857,'e75fc7'),(950,'ff9adf')]
square = [(-1,1),(1,1),(1,-1),(-1,-1)]
hexagon = oval(6)


def cord(path, rad, color, profile=square, **kw):
    tube([(*p,rad,rad) for p in path],color,profile,**kw)


def petal(base, axis, normal, width, colors, glow=False, pointed=False):
    """Folded petal with an angular keel on the front and a shaded reverse."""
    x = V(base)
    u = V(axis)
    v = normal.cross(u).normalized()*width
    w = v.cross(u).normalized()*(-width)
    p = [x, x+.43*u-v*.81, x+.77*u-v, x+u-v*.48+w*.35,
         x+u*(1.16 if pointed else .91)+w*.39, x+u+v*.48+w*.35,
         x+.77*u+v, x+.43*u+v*.81]
    if pointed:
        p = [x,x+.48*u-v,x+u+w*.36,x+.48*u+v]
    mid = x+.55*u+w*.39
    back = x+.53*u-w*.32
    for i,pt in enumerate(p):
        near = i in (0,1)
        tip = i in (3,4,5) if not pointed else i in (2,3)
        face([p[i-1],pt,mid],colors[2 if tip else (0 if near else 1)],w,glow and tip)
        face([pt,p[i-1],back],colors[0 if near else 1],-w)


def flower(x,y,z,r,colors=lavender,rot=0,n=5,tilt=(0,0,1),rim=False,rich=False):
    normal = V(tilt).normalized()
    right = V((0,1,0)).cross(normal).normalized()
    down = normal.cross(right)
    origin = V((x,y,z))
    for j in range(n):
        a = rot+j*tau/n
        u = (right*sin(a)-down*cos(a))*r
        if rim:
            petal(origin-normal*r*.12,u*1.14,normal,.49*r,gold[1:4][::-1],pointed=True)
        petal(origin, u*(1+.06*sin(j*4))+normal*r*.09,normal,r*.43,colors)
        if rich:
            petal(origin+normal*r*.12,u*.58+normal*r*.08,normal,r*.125,
                  [colors[0],colors[2],colors[1]],pointed=True)
    center=origin+normal*r*.21
    gem(*center,.205*r,.205*r,.17*r,gold,True)
    if rich:
        for i in range(6):
            a = tau*i/6
            p = center+(right*sin(a)-down*cos(a))*r*.265+normal*r*.1
            gem(*p,r*.052,r*.057,r*.05,gold,True,4)


def mask():
    part('porcelain')
    loft([(0,193,-8,68,70),(0,246,0,122,107),(0,330,4,137,123),
          (0,376,6,137,132),(0,452,6,128,132),(0,475,7,111,131),
          (0,493,9,65,123),(0,505,14,30,106)],
         ['e18d9e','efa8ad','f6b6b9','ffebe2','ffe8df','ffdbd4','e7a6a4'],rect(.765))
    loft([(0,477,-2,40,44),(0,526,-3,40,44),(1,567,-3,57,51)],
         ['d48794','ffd3c8'])
    for s in sides:
        tube([(s*118,439,36,22,18),(s*153,419,39,20,14),(s*186,392,42,4,5)],
             [blush,cream],rect(.52))
        gem(s*151,433,59,9,10,8,gold,True)
        cord([(s*151,439,58),(s*155,467,60)],2.5,gold[1])
        gem(s*155,471,60,8,18,8,pink,True,4)
    part('eyes')
    for s in sides:
        def poly(pts,z,c,lit=False):
            plate([(s*x,y) for x,y in pts],z,c,glow=lit)
        def panel(l,t,r,b,z,c,lit=False):
            poly([(l,t),(r,t),(r,b),(l,b)],z,c,lit)
        poly([(24,412),(91,397),(83,447),(33,451)],138.6,'fffaf8')
        poly([(31,407),(68,405),(66,445),(61,451),(37,451),(32,440)],139,'4a145f')
        for j,c in enumerate(['200b36','491159','772291','9b31bc','cd55dc','f7a4ef']):
            panel(35,414+j*6,63,420+j*6,139.5,c)
        panel(40,417,52,437,140,'340d55')
        panel(43,435,49,441,140.2,'65208b')
        panel(51,418,59,426,141,'fffaff',True)
        panel(55,426,61,429,141.2,'dba8ff')
        panel(35,431,39,435,141.4,'faf0ff',True)
        panel(46,444,55,449,141.6,'ffbeeb')
        poly([(20,419),(33,405),(86,393),(99,404),(78,411),(32,418)],142,'1a0924')
        poly([(77,398),(104,388),(92,410),(80,422)],143,'180b21')
        poly([(81,415),(103,405),(86,429),(81,431)],143.4,'241024')
        poly([(41,402),(94,389),(79,396),(46,405)],143.8,'672369')
        poly([(28,389),(79,367),(88,372),(30,397)],139.5,'773365')
        poly([(62,454),(86,451),(80,458),(62,460)],139,'ffc4c6')
        for t in (64,72,80):
            poly([(t,453),(t+2,453),(t,458),(t-2,458)],139.2,'f99fac')
    plate([(-2,453),(3,459),(-2,459)],139,'efaea8')
    plate([(-12,477),(-6,473),(5,473),(12,477)],138.7,'a34360')
    plate([(-6,478),(7,478),(3,481),(-5,481)],137,'ffc4c7')


def locks():
    part('crown')
    loft([(0,178,-9,45,56),(0,190,-10,105,98),(0,223,-14,136,127),
          (0,257,-24,160,143),(0,315,-38,169,152),(0,389,-56,159,139),
          (0,453,-71,137,116),(0,489,-81,109,91)],
         ['a44acd','bc60d8','9740bc','782693','562076','4f1b6c','390f51'],rect(.625))
    part('cascade')
    # A windswept mantle of individually faceted locks, dark under-hair and a lighter outer fan.
    for j in range(-8,9):
        a = j*.203
        dx, dz = sin(a), -cos(a)
        end = 854+64*cos(j*2.7)+37*sin(j*1.4)
        sweep = -177+dx*90+96*sin(j*2.3)
        rows = []
        for i,(r,y,w,d) in enumerate([(76,189,19,23),(121,219,24,24),(145,257,25,26),
                         (155,317,27,27),(158,389,28,29),(166,463,30,35),
                         (180,532,35,38),(190,610,38,38),(185,692,35,39),
                         (166,end-73,29,30),(137,end-27,17,15),(111,end,3,4)]):
            t = max(0,(y-348)/(end-348))
            x = dx*r+sweep*t**1.32+(t**2)*54*sin(j*.7+t*4)
            z = -31+dz*r-192*t+43*sin(j*4)*t
            rows.append((x,y+11*cos(j*2.1)*sin(i*.28),z,w,d))
        loft(rows,lambda i,k:ramp(hair,rows[i][1]+(29 if j%2 else 4))*
             (.79+.12*cos(j*2.76)+.11*sin(k*.9)),rect(.62),twist=a)
    part('wind')
    locks = [
        [(-138,365,-43,26),(-169,428,-65,38),(-221,491,-91,42),(-286,524,-126,40),
         (-374,544,-143,32),(-427,592,-164,23),(-452,660,-172,14),(-420,711,-166,7),(-382,716,-155,3)],
        [(-129,381,9,28),(-161,466,-9,36),(-210,534,-63,38),(-279,583,-88,42),
         (-360,653,-95,42),(-399,717,-109,28),(-410,798,-130,20),(-381,863,-120,14),(-320,896,-94,3)],
        [(-125,307,-99,28),(-182,395,-127,42),(-248,447,-141,33),(-330,466,-146,27),
         (-386,456,-124,24),(-432,423,-111,16),(-451,365,-112,8),(-430,342,-119,2)],
        [(-122,466,-29,33),(-147,511,-36,38),(-182,577,-69,43),(-244,646,-118,44),
         (-299,717,-141,39),(-326,765,-156,30),(-311,842,-156,25),(-273,882,-132,18),
         (-269,928,-108,10),(-307,970,-98,3)],
        [(120,362,-87,27),(165,445,-90,26),(179,507,-131,28),(171,611,-182,31),
         (148,686,-208,27),(105,769,-233,21),(95,840,-260,13),(117,908,-254,4)]]
    for j,path in enumerate(locks):
        tube([(x,y,z,r,r*.75) for x,y,z,r in path],
             lambda i,k:ramp([(0,'481465'),(.4,'7a2698'),(.66,'ac37b5'),(1,'fa83d7')],
                             i/(len(path)-2))*(.99+.12*cos(j+2*k)),rect(.68))
    part('fringe')
    for s in sides:
        for x,z,w,end in [(134,78,25,450),(116,118,20,423),(86,138,23,388),(52,150,22,378)]:
            rows = [(s*x*.48,189,48,20,27),(s*x*.75,218,z*.59,w+3,28),
                    (s*x*.95,257,z*.81,w+3,26),(s*x,294,z*.95,w+2,24),
                    (s*x,319+int(sin(x)*9),z,w+1,23),(s*x,330+int(sin(x)*9),z+4,w,23),(s*x,356,z+6,w,22),
                    (s*(x-3),end,z+7,w-4,17)]
            loft(rows,['9944bc','b84bd8','cf67e9','b849db','e68bfd','bf65ed','a444c3'],rect(.72))
        for j,(x,z) in enumerate([(135,85),(151,40)]):
            rows=[(s*115,273,z-19,28,27),(s*x,356,z,27,26),(s*(x+7),427,z+9,24,24),
                  (s*(x+4),472,z+6,23,21),(s*(x-4),518,z+8,22,21),(s*(x-10),553,z+21,22,21),
                  (s*(x-4),588,z+38,21,21),(s*(x+15),616,z+44,17,18),
                  (s*(x+24),651,z+42,13,14),(s*(x+9),687,z+39,8,9),(s*(x-5),711,z+25,3,4)]
            if j or s==1:
                rows = rows[:-3]+[(s*(x+24),631,z+52,4,6)]
            loft(rows,lambda i,k:ramp([(273,'762993'),(440,'8337a4'),(510,'9d3cb1'),(596,'ed74e4'),
                                        (660,'ac40b4'),(698,'682778')],rows[i][1])*(1-.18*j),rect(.66))
    for j in sides:
        rows=[(j*15,186,53,24,30),(j*19,206,105,25,27),(j*21,244,138,25,27),
              (j*20,284,156,25,26),(j*20,321,161,23,25),(j*20,335,164,22,25),
              (j*19,358,165,21,25),(j*17-4,392,163,20,20),(j*10-8,406,159,10,13)]
        loft(rows,['ac47cc','cd63e5','c75ee1','b94eda','e781fa','c054e3','a33cc3','8733b4'],rect(.75))
    plate([(-31,323),(-17,323),(-14,331),(-30,331)],190,'ffc1ff')


def regalia():
    part('horns')
    for s in sides:
        rows=[(s*x,y,z,w,w*.89) for x,y,z,w in [
            (102,252,11,45),(131,217,23,53),(162,181,32,49),(177,144,31,44),
            (177,109,24,36),(171,84,17,32),(179,61,6,26),(201,39,-7,21),
            (235,23,-14,14),(268,16,-21,8),(302,14,-30,2)]]
        # Obsidian scales split by amethyst growth rings.
        def horn(i,j):
            base=ramp([(0,'20112d'),(3,'351340'),(6,'662180'),(8,'b045d0'),(9,'e575fa')],i)
            return base*(.95+.19*cos(j*1.41))
        tube(rows,horn,rect(.56))
        for i in [1,2,3,4,5,6,7,8]:
            p=V(rows[i][:3])
            t=(V(rows[i+1][:3])-V(rows[i-1][:3])).normalized()
            r=rows[i][3]
            c=ramp([(0,'31143f'),(3,'622066'),(6,'af43c7'),(8,'ed8bff')],i)
            tube([(*(p-t*5),r,r*.91),(*p,r+3,r*.94),(*(p+t*6),r*.96,r*.90)],
                 [c*.66,c],rect(.56))
    part('diadem')
    for s in sides:
        cord([(s*43,236,163),(s*67,231,154),(s*98,244,142),(s*127,275,116)],
             10,'462059',hexagon)
        for x,y,z,dx,dy in [(83,261,175,41,-49),(90,254,175,52,10),(102,265,165,21,34),
                             (83,259,178,-37,-16)]:
            petal((s*x,y,z),V((s*dx,dy,-15)),V((0,0,1)),16,['8c4217','e7902e','ffe693'],pointed=True)
        gem(s*89,254,183,17,20,10,gold,True,4)
        gem(s*89,254,194,9,10,6,pink,True,4)
    part('wreath')
    for s in sides:
        for i in range(5):
            a=.57*i
            x=s*(137+44*sin(a))
            y=237+100*sin(a*.86)
            z=81-68*i
            if i>=3:
                z+=27
            flower(x,y,z,37-3*i,lilac if i%2 else lavender,i,tilt=(s*.84,-.25,1-i*.4))
        flower(s*148,287,100,54,lavender,.32*s,tilt=(s*.49,-.13,1),rich=True)
        flower(s*183,241,50,32,rose,.1,tilt=(s*.67,0,1))
        flower(s*176,332,55,32,rose,.32,tilt=(s*.65,0,1))
        for j in range(3):
            petal((s*153,315,38),V((s*(27+j*16),83-j*25,-j*24)),V((0,0,1)),
                  20,['2b1944','512369','a548c7'],pointed=True)
        for j in range(3):
            flower(s*(33+j*30),176+j*9,-37-j*18,37-j*4,lilac,j,tilt=(s*.2,-.63,.69))
        flower(s*51,231,-145,41,lavender,.32,tilt=(s*.42,-.19,-1))
    flower(0,175,11,43,lavender,.38,tilt=(0,-.52,1),rich=True)
    flower(0,205,-135,35,rose,.31,tilt=(0,-.65,-1))


def gown():
    part('porcelain')
    # Shoulder line, collarbone and the curved yoke of the sweetheart bodice.
    loft([(0,531,-1,65,56),(0,548,-4,115,68),(0,576,0,168,77),
          (2,614,6,153,95),(7,666,6,144,91),(7,713,1,125,94)],
         [cream,cream,'ffe8db',cream,'f3afb2'],oval(16,.73))
    part('corset')
    loft([(5,656,-2,148,105),(3,708,-7,150,106),(0,756,-9,131,90),(-5,792,-7,115,83),
          (-13,831,-3,105,78),(-25,867,1,119,86),(-33,904,1,148,98),
          (-34,946,0,168,114),(-24,1000,0,172,123),(-18,1050,0,156,111)],
         lambda i,j:rgb(['35203d','271634','1f142c','23162f','22182d','402049',
                         '261731','1b1326','190f29'][i])*(.98+.14*cos(j*2.7)),oval(16,.74))
    for s in sides:
        part('porcelain')
        loft([(s*63+4,599,68,34,26),(s*72+6,617,76,59,58),
              (s*77+7,650,80,74,79),(s*78+8,680,80,77,80),
              (s*76+7,702,78,75,74),(s*75+4,724,72,65,57)],
             ['ffeadd','ffeadd','ffd4cc','f1a5a9','de8c9c'],oval(14,.90))
        part('satin')
        cup=oval(16,.93)
        def contour(p,i,j,u,v):
            return p+V((0,(-s*u*20+v*4)*max(0,1-i/4),0))
        loft([(s*78+7,647,77,78,85),(s*78+7,655,77,81,88),(s*78+6,671,75,85,91),
              (s*78+5,710,70,83,89),(s*75+5,736,61,69,76),(s*68+4,751,53,43,44)],
             lambda i,j:rgb(['63217e','c654dc','9434b2','592371','2b143a'][i])*
                 (.98+.13*cos(j*2.39)),cup,warp=contour)
        # Black binding, violet boning and gold clasps.
        tube([(s*x+6,y,z,r,r*.75) for x,y,z,r in [(8,702,120,7),(27,723,145,10),
              (60,741,142,12),(104,735,135,12),(142,709,114,10),(158,676,95,9),
              (154,626,61,7),(123,579,48,6)]],['301035','291631',jet,ink,jet,'311843',jet])
        tube([(s*107,733,97,11,8),(s*86-6,778,71,13,9),(s*70-13,829,66,9,8),
              (s*96-24,878,67,13,8),(s*111-34,905,82,16,10)],
             ['3c2246','4b2258','452454','382048'])
        for i in range(4):
            x=s*(46-4*i)-3-3*i
            y=747+24*i
            petal((7-6*i,y+28,107-6*i),V((x+4*i,-31,-10)),V((0,0,1)),10,
                  ['311538','732580','c05ace'],pointed=True)
        tube([(s*108,729,-68,12,8),(s*87-6,767,-84,11,7),(s*49-14,827,-85,8,7),
              (-26,862,-91,6,6)],['361d4b','421f4b','682671'])
    part('collar')
    # High black collar with scalloped edges.
    loft([(0,499,0,47,45),(0,513,0,54,52),(0,541,0,62,54),(0,555,0,119,89),
          (0,578,1,149,101),(0,591,5,132,106)],['24112f','171024','1e1429','1a1227','362040'],oval(14,.81))
    for s in sides:
        cord([(s*132,566,33),(s*89,572,96),(s*48,588,110),(0,628,131)],9,ink,hexagon)
        cord([(s*127,573,49),(s*84,581,101),(s*45,596,115),(0,631,135)],4,'73328b')
        cord([(s*49,526,26),(s*27,548,73),(0,562,96)],4,gold[1])
    flower(0,577,112,36,lavender,.38,rich=True)
    gem(0,615,133,10,20,9,pink,True,4)
    flower(3,744,130,38,lavender,.10,rich=True)
    gem(-3,793,97,10,21,7,gold,False,4)
    gem(-3,793,105,6,14,5,pink,True,4)
    part('belt')
    loft([(-20,850,0,118,86),(-23,860,0,124,94),(-29,882,0,140,104),(-32,890,0,144,106)],
         ['662175','321941','4f2563'],oval(16,.76))
    for s in sides:
        cord([(s*124-28,876,55),(s*97-29,901,90),(s*58-28,938,117),(-23,963,133)],
             8,'421c52',hexagon)
        cord([(s*96-28,902,101),(s*58-28,940,123),(-23,966,141)],3,gold[2])
        flower(s*89-23,887,96,31,lavender,.39,tilt=(s*.34,.02,1))
        gem(s*62-26,923,121,8,11,6,gold,True,4)
    flower(-22,877,111,50,lavender,.10,rich=True)
    gem(-22,941,142,15,28,8,pink,True,4)
    flower(-24,892,-105,47,lilac,.48,tilt=(0,0,-1))


def shoulders(s):
    part('pauldrons')
    # Three nested metal plates with chased silver lips and violet inset cabochons.
    for j in range(3):
        x=s*(155+21*j)
        y=543+27*j-(45 if s==1 else 0)
        z=-4+8*j
        def ridge(p,i,k,u,v):
            return p+V((0, -s*u*(26+4*j)-14*u*u,0))
        loft([(x,y,z,51,50),(x,y+11,z,83,76),(x,y+34,z,92,89),
              (x,y+43,z,94,91),(x,y+54,z,95,92),(x,y+65,z,81,83)],
             [silver[1] if j==0 else '564264',jet,'382547',silver[2],silver[0]],oval(14,.75),warp=ridge)
        tubex=s*(186+j*23)
        gem(tubex,y+14,82+j*6,15,17,10,['655474','d4c6df','8c7b9f'],False,4)
        gem(tubex,y+14,94+j*6,9,11,6,pink,True,4)
    for j in range(4):
        x=s*(181+16*j)
        y=602-6*j-(45 if s==1 else 0)
        petal((x,y,35-j*20),V((s*(25+j*8),98-9*j,-7)),V((s*.67,0,1)),
              24,['181025','29123a','51206a'],pointed=True)


def legs(s):
    part('porcelain')
    # The near knee crosses in front of the supporting leg.
    if s<0:
        rows=[(-98,955,12,72,78),(-90,1010,31,86,87),(-72,1071,53,85,87),
              (-52,1137,74,81,82),(-30,1212,90,77,79),(-3,1284,106,72,75),
              (17,1342,116,66,68),(28,1394,115,63,64),(31,1447,101,64,65),
              (25,1513,78,65,68),(9,1583,56,60,65),(-3,1649,40,52,55),
              (-16,1715,33,45,46),(-25,1784,32,41,43),(-26,1819,31,42,45)]
    else:
        rows=[(43,962,-29,72,77),(59,1010,-52,83,84),(66,1070,-73,82,82),
              (66,1137,-84,79,79),(60,1212,-98,74,75),(45,1284,-109,69,72),
              (24,1342,-118,62,64),(6,1394,-137,60,64),(-12,1447,-160,61,65),
              (-31,1513,-179,63,65),(-55,1583,-196,54,57),(-85,1649,-201,51,54),
              (-109,1715,-205,45,46),(-132,1784,-208,40,42),(-139,1819,-205,41,44)]
    loft(rows[:5],['d7889a','ffdbd3','ffdfd7','f5beb8'],oval(14,.82))
    part('stockings')
    def hosiery(i,j):
        return rgb(['2b1632','6f4162','814e70','68405b','53324e','472b45',
                    '573558','603961','42263d','30203c','211630'][i])*(.94+.08*cos(j*2.7))
    loft([(x,y,z,w+2,d+2) for x,y,z,w,d in rows[3:]],hosiery,oval(14,.82))
    def band(index,offset,dr,colors):
        a,b = rows[index:index+2]
        rings=[]
        for i in range(len(colors)+1):
            t=(offset+i*11)/(b[1]-a[1])
            x,y,z,w,d=[u+(v-u)*t for u,v in zip(a,b)]
            rings.append((x,y,z,w+dr,d+dr))
        loft(rings,colors,oval(14,.8))
    band(3,-21,6,[jet,ink,'652479','9237aa',ink,jet])
    band(4,-17,5,['42164e','281331'])
    x,y,z,w,d=rows[3]
    for k in sides:
        cord([(x+k*68,y-18,z+49),(x+k*43,y-47,z+78),(x+k*34,y-76,z+71)],8,jet,hexagon)
        petal((x+k*22,y,z+91),V((k*28,-85,-19)),V((0,0,1)),12,['240e2b','4a2257','271435'],pointed=True)
        petal((x+k*16,y+11,z+95),V((k*36,58,-6)),V((0,0,1)),10,['421349','983ab1','e582ed'],pointed=True)
    flower(x,y,z+95,46,lavender,.23,rich=True)
    for k in (0,1,2):
        gem(x+5*k,y+57+14*k,z+94,4,7,3,gold,True,4)
    part('boots')
    # Lacquered greaves with a scalloped violet top rim and silver inlay.
    band(8,3,7,[jet,'662184','8c39a9',ink])
    loft([(x,y,z,w+5,d+5) for x,y,z,w,d in rows[8:]],
         lambda i,j:rgb(['20142f','231332','321e40','261933','231229','1d112b'][i])*
         (1.39 if j in (1,9) else 1),oval(14,.81))
    for k in sides:
        cord([(x+k*w*.74,y,z+d*.68+6) for x,y,z,w,d in rows[8:]],5,'79328e',hexagon)
        x,y,z,w,d=rows[8]
        petal((x-8,y+39,z+d-7),V((k*49,-78,-17)),V((0,0,1)),15,['2e1643','642478','b454ce'],pointed=True)
    sx,sy,sz,_,sd = rows[9]
    tip = V((x,y,z+d+7)).lerp(V((sx,sy,sz+sd+7)),.69)
    cord([(x,y+12,z+d+2),tip,(sx,sy+10,sz+sd)],12,'41184d',hexagon)
    gem(*tip,15,27,9,gold,False,4)
    gem(*(tip+V((0,0,9))),10,20,6,pink,True,4)
    band(12,21,10,[jet,iris,'8b429c'])
    x,y,z,w,d=rows[-1]
    dx = 1 if s<0 else -1
    loft([(x,1799,z,47,51),(x,1833,z+11,48,59),(x+dx*4,1864,z+37,52,84),
          (x+dx*9,1885,z+62,54,108),(x+dx*10,1909,z+77,54,118),
          (x+dx*10,1920,z+83,50,118)],['1b1229','281734','321640','542162',jet],rect(.62))
    loft([(x+dx*13,1919,z+127,52,74),(x+dx*13,1925,z+128,54,74),
          (x+dx*13,1940,z+129,53,71)],[gold[2],ink],rect(.57))
    loft([(x,1881,z-19,32,28),(x,1915,z-21,23,21),(x,1934,z-25,20,19),
          (x,1940,z-25,22,22)],[ink,'3d184b',gold[1]],rect(.52))
    flower(x+dx*8,1860,z+129,25,lilac,.23,tilt=(0,-.7,1))
    gem(x+dx*10,1910,z+193,11,9,6,gold,True,4)


def train():
    part('train')
    # Fluted, lined panels. Opening migrates from the left hip to the right of the leading knee.
    rows = [(-28,873,-8,140,109,-.46,.01),(-30,919,-6,165,131,-.48,.04),
            (-26,975,-17,189,159,-.50,.24),(-20,1030,-28,207,181,-.55,.61),
            (-17,1114,-43,220,192,-.49,1.05),(-20,1230,-65,235,195,-.29,1.48),
            (-44,1376,-103,263,211,-.13,1.72),(-78,1532,-116,304,250,-.03,1.86),
            (-83,1690,-134,338,267,.01,1.90),(-81,1831,-153,350,291,-.08,1.91),
            (-72,1871,-159,350,288,-.11,1.97),(-67,1884,-159,348,288,-.12,2.0)]
    folds = 32
    grid=[]
    for i,(x,y,z,w,d,a,b) in enumerate(rows):
        line=[]
        for j in range(folds+1):
            u=j/folds
            t=a+b+(tau-2*b)*u
            amp=sin(u*8*tau+sin(i*.46))*(2+min(i,8)*2.1)
            edge = (abs(u-.5)*2)**8
            hem = (max(0,(i-5)/6)**2)*(49*cos(8*tau*u)-105*edge)
            p=V((x+(w+amp)*sin(t),y+hem,z+(d+amp)*cos(t)))
            n=V((sin(t),0,cos(t)))
            line.append((p,n))
        grid.append(line)
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        for j in range(folds):
            quad = [a[j],a[j+1],b[j+1],b[j]]
            outside=a[j][1]+b[j+1][1]
            color=ramp([(0,'311c41'),(2,'25172f'),(5,'190f29'),(8,'301442'),
                        (9,'6b2783'),(10,'bf6bcc')],i)*(.92+.19*cos(j*1.52))
            if j in (0,folds-1):
                color=rgb('50215c' if i<4 else '652779')
            face([p for p,n in quad],color,outside)
            face([p-n*11 for p,n in quad],'47184e' if j%4 else '632061',-outside)
            for k,show in enumerate((i==0,j==folds-1,i==len(rows)-2,j==0)):
                if show:
                    p,n=quad[k]
                    q,m=quad[(k+1)%4]
                    face([p,q,q-m*11,p-n*11],'a34cb7',(p+q)*2-sum((v for v,_ in quad),V()))
    for j in (0,folds):
        cord([p+n*3 for p,n in [line[j] for line in grid]],6,'af4ac7',hexagon)
        cord([p+n*7 for p,n in [line[1 if j==0 else folds-1] for line in grid]],3,gold[2])
    part('embroidery')
    for j in range(2,folds,3):
        p,n=grid[9][j]
        flower(*(p+n*13),31,lavender,j*.42,tilt=n)
        p0,n0=grid[7][j]
        cord([p0+n0*5,grid[8][j][0]+grid[8][j][1]*5,p+n*9],3,'a34db5')
        for side in sides:
            d=V((n.z,0,-n.x))*32*side+V((0,-75,0))
            petal(p+n*10,d,n,12,['5e2072','93359e','ea77d1'],pointed=True)
    for s in sides:
        # Split side peplum.
        tube([(s*103-33,884,23,26,34),(s*139-29,961,12,49,64),
              (s*171-21,1030,-15,51,81),(s*185-18,1095,-49,36,82),
              (s*216-22,1148,-62,21,61),(s*228-28,1193,-91,5,12)],
             ['291534','301c40','20122f','6b287e','431655'],rect(.62))


def arms():
    part('arms')
    tube([(-148,579,-4,45,46),(-180,634,12,48,46),(-218,695,27,42,42),
          (-249,767,58,39,39),(-266,807,68,38,38)],[cream,cream,'f9c5bb',blush],oval(12,.81))
    tube([(144,557,-3,44,44),(202,550,2,43,43),(247,550,26,38,38),(300,545,53,35,34)],
         [cream,blush,cream],oval(12,.8))
    part('gauntlets')
    for s,path in [
        (-1,[(-234,726,43,47),(-241,749,49,47),(-253,773,57,44),(-260,790,61,49),
             (-267,813,66,47),(-277,838,70,43),(-304,906,85,42),(-330,968,102,36),
             (-337,987,104,34),(-345,1006,106,38),(-351,1022,109,32)]),
        (1,[(221,548,11,45),(245,550,19,44),(264,549,33,40),(281,550,42,41),
            (302,549,61,43),(325,542,78,43),(346,488,85,42),(369,437,98,36),
            (385,409,102,35),(396,390,108,38),(399,374,112,35)])]:
        tube([(x,y,z,r,r) for x,y,z,r in path],
             ['251430','180e26','682678','4e205b','22102d','281632','21142e','381939',
              '813092','381447'],oval(12,.70))
        cord([(x+s*r*.69,y,z+r*.74) for x,y,z,r in path[5:]],5,'713189',hexagon)
        x,y,z,r = path[-2]
        flower(x,y,z+r,24,lavender,.28)
        x,y,z,r = path[3]
        gem(x,y,z+r,10,14,9,pink,True)
    part('gloves')
    tube([(-349,1014,111,30,30),(-365,1059,118,39,26),(-377,1090,131,39,24)],
         ['1d122d','21162e'],rect(.65))
    for j in range(4):
        x,y=-405+j*18,1079+j*5
        length=[55,70,67,49][j]
        tube([(x,y,131,10,15),(x-7,y+length*.6,135,10,14),
              (x-1,y+length,141,9,12),(x+18,y+length+10,146,6,9)],
             [jet,ink,'321b42'],rect(.65))
    tube([(-343,1050,121,16,15),(-331,1083,138,14,14),(-339,1117,153,9,9)],
         ['281634','130c23'])
    grip = len(faces)
    tube([(345,380,116,32,29),(342,351,128,40,31),(334,302,135,44,30),(326,277,137,37,25)],
         ['24142e','21122e','2d173c'],rect(.64))
    for j in range(4):
        x,y=304+18*j,289-9*j
        tube([(x,y+21,144,12,15),(x-11,y-6,165,11,15),(x-31,y-13,192,11,14),
              (x-55,y-7,193,10,13),(x-65,y+7,189,7,9)],
             ['321940','411f4e','251731','1c1027'],rect(.63))
        if j==2:
            gem(x-36,y-14,206,8,9,5,gold,True,4)
    tube([(358,348,142,17,17),(335,327,173,16,16),(301,314,196,16,12),(279,311,201,10,9)],
         ['2b1938','1b0e22','25132c'])
    part('branch')
    cord([(223,371,178),(271,321,182),(314,275,177),(365,232,169),
          (392,181,160),(425,131,158),(452,83,151)],11,'572a26',hexagon)
    for path in [[(276,317,178),(232,298,183),(185,304,189)],
                 [(349,242,171),(330,206,180),(319,172,198),(324,119,204)],
                 [(382,196,163),(411,217,180),(458,217,198)],
                 [(426,135,160),(387,91,177),(376,64,185)]]:
        cord(path,6,'7c3e30',hexagon)
    for x,y,z,dx,dy in [(262,333,181,-45,72),(293,295,181,-43,-45),(354,235,174,-29,-70),
                         (382,190,166,81,-34),(394,157,166,-3,-84),(443,87,155,40,-46),
                         (392,196,169,74,78),(329,198,181,-76,-46)]:
        petal((x,y,z),V((dx,dy,8)),V((0,0,1)),19,['562350','ab5839','ffc04d'],pointed=True)
    part('blossoms')
    flower(206,306,211,74,lily,.19,n=6,rich=True)
    flower(320,180,210,56,lavender,1.08,rich=True)
    flower(409,199,208,54,lavender,.07,rim=True,rich=True)
    flower(411,97,195,66,lilac,.04,n=6,rim=True,rich=True)
    flower(326,127,200,30,rose,.31)
    flower(364,90,178,34,lavender,.81)
    gem(231,366,182,14,18,14,pink,True)
    gem(453,68,163,14,26,14,gold,True)
    gem(387,52,170,11,21,10,gold,True)
    # Pose the hand, stems, grip and flowers as a single rigid assembly.
    for _,poly,*_ in faces[grip:]:
        for p in poly:
            p.x += 50


def breeze():
    # A thin band of pink light curls around the train, never crossing the face.
    part('frost_ribbons')
    for path in [
        [(-135,603,-259,5),(-281,549,-250,18),(-405,466,-226,27),(-485,357,-198,28),
         (-487,279,-156,23),(-432,226,-117,21),(-376,222,-78,14),(-334,247,-46,7),(-324,279,-22,2)],
        [(-282,804,-257,7),(-127,952,-265,22),(111,1059,-256,24),(342,1142,-194,22),
         (445,1214,-93,19),(475,1280,3,17),(432,1344,46,15),(337,1369,124,11),(284,1363,152,2)],
        [(234,1449,169,4),(136,1486,204,13),(26,1503,238,17),(-104,1544,211,22),
         (-234,1605,182,23),(-352,1613,112,22),(-440,1568,17,19),(-452,1504,-85,14),(-389,1437,-165,4)],
        [(240,1001,-104,3),(321,966,-129,16),(417,896,-149,21),(469,801,-133,19),
         (448,728,-95,16),(395,703,-62,13),(334,731,-38,3)]]:
        tube([(x,y,z,r,r*.44) for x,y,z,r in path],
             lambda i,j:rgb(['ffb9eb','ff8adc','db5eb8','ce4abe','ed68cf','ff8fdf','ffe0f4','ffe2f8'][j]),
             rect(.58),twist=lambda i:.63*i)
    part('frost_petals')
    for x,y,z,a in [(-394,149,58,.65),(-344,342,-10,1.4),(-475,711,44,2.1),
                     (-481,889,-51,.25),(-411,959,41,3.8),(202,123,-125,2.4),
                     (426,428,23,1.4),(265,676,80,.51),(385,827,-104,5.1),
                     (335,1024,33,1.23),(392,1210,24,5.5),(-346,1271,161,4.7),
                     (-243,1406,230,.7),(247,1590,41,1.1),(256,1790,147,4.1),
                     (-465,1725,-84,1.9)]:
        petal((x,y,z),V((sin(a)*43,-cos(a)*43,10)),V((0,0,1)),12,rose,True,True)


def filigree():
    part('brocade')
    # A spray of flowers and two trailing ties on the reverse of the sash.
    for s in sides:
        rows = [(-27+s*x,y,z,w,d) for x,y,z,w,d in [
            (15,893,-116,23,10),(47,961,-195,31,11),(64,1032,-229,29,11),
            (58,1124,-262,27,11),(73,1234,-284,25,11),(97,1324,-325,22,10),
            (115,1409,-349,14,9),(106,1467,-372,4,4)]]
        tube(rows,['772685','8b3593','612575','672376','562065','913995','bc50bf'],rect(.8))
        for i in range(3):
            x,y,z,r,_=rows[3+i]
            flower(x,y,z-15,23-i*3,lilac,.45*i,tilt=(0,0,-1))
        petal((-24,889,-132),V((s*108,-45,15)),V((0,0,-1)),41,lavender)
        # Draped gold chain and gems over the gauntlet and the front panel.
        cord([(s*76-6,746,107),(s*67-5,775,94),(s*45-5,811,85),(-6,828,83)],
             2.8,gold[2])
        for i in range(3):
            gem(s*45-6,810+i*11,87,4,6,3,gold,True,4)
        cord([(s*68-11,830,67),(s*90-14,849,65),(s*113-20,862,49)],4,iris)
    flower(-23,891,-153,45,lavender,.15,tilt=(0,0,-1))
    for x,y,z in [(-308,895,121),(348,485,126)]:
        for i in range(3):
            gem(x-6*i,y+15*i,z-2*i,5,8,4,gold if i%2 else pink,True,4)


mask()
locks()
regalia()
gown()
train()
for sign in sides:
    shoulders(sign)
    legs(sign)
arms()
filigree()
breeze()
export('violet_blossom',2.16)


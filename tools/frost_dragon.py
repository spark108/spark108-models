"""Frost dragon figurine. Build with blender -b --factory-startup -P tools/frost_dragon.py"""
import sys
from pathlib import Path
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from mesh import V, rgb, ramp, part, loft, oval, tube, rect, box, plate, face, gem, export

sides = (-1, 1)
skin, porcelain = 'ffdfd6', 'fff2e7'
navy, shadow, blue = '20205a', '161443', '464dc7'
frost, ice, snow = '77cfff', 'acfaff', 'f6ffff'
silk, violet, satin = '4042ae', '702fa4', 'b458ca'
ruby = ['ff929b','fa4557','c61b42','891034','e62944','ff5e65']
hair = [(130,'3749b8'),(170,'5266da'),(225,'6487f7'),(275,'6db2ff'),
        (345,'7fe2ff'),(420,'a4faff'),(520,'e3ffff')]


def head():
    part('porcelain')
    # The central plane of the face is broad enough to carry the pixel inlays.
    loft([(0,174,12,86,80),(0,230,18,119,103),(0,307,18,120,112),
          (0,370,18,115,112),(0,391,21,99,109),(0,404,21,57,104),
          (0,405,21,37,77)], ['f1c0c5','ffd2cc','ffece4','ffe2d9',skin,'f4bfb9'],rect(.765))
    loft([(0,384,0,33,35),(0,436,0,31,34),(0,463,0,53,48)],['e7a9ac',skin])
    part('eyes')
    for s in sides:
        def mark(x0,y0,x1,y1,z,color,glow=False):
            plate([(x0*s,y0),(x1*s,y0),(x1*s,y1),(x0*s,y1)],z,color,glow=glow)
        mark(26,318,77,365,130.9,'fffafa')
        mark(29,321,57,365,131.4,'532471')
        for i,col in enumerate(['34134d','491776','7132ae','9653d6','c389fc']):
            mark(30,325+8*i,56,333+8*i,132,col)
        mark(34,326,48,350,132.5,'481c77')
        mark(34,351,52,358,132.5,'b463f5')
        mark(38,358,52,365,132.5,'ecadff')
        mark(45,330,53,338,133,'fff6ff',True)
        mark(31,341,35,345,133,'e5b6ff')
        mark(55,356,58,359,133,'ffe2ff')
        mark(24,315,80,326,134,'231436')
        mark(36,311,78,316,134.3,'2b183f')
        mark(72,323,81,341,134.6,'331735')
        plate([(s*74,317),(s*88,312),(s*81,329),(s*74,328)],135,'21143e')
        plate([(s*76,330),(s*88,328),(s*81,340),(s*77,341)],135.5,'351842')
        mark(19,320,26,326,134.8,'301638')
        plate([(s*26,291),(s*62,285),(s*75,289),(s*26,296)],130.4,'8574b1')
        mark(63,369,82,375,130.7,'ffb6bc')
        for t in (64,72,80):
            plate([(s*t,368),(s*(t+3),368),(s*t,376),(s*(t-3),376)],131.3,'f796a7')
    plate([(-9,381),(9,381),(7,390),(-8,390)],131,'f8989a')
    plate([(-9,380),(9,380),(9,383),(-9,383)],132,'b85b78')
    plate([(-5,386),(5,386),(5,391),(-5,391)],132,'ffcec7')

    part('bob')
    loft([(0,134,-5,65,58),(0,143,-4,105,86),(0,170,-7,137,123),
          (0,215,-17,153,148),(0,297,-41,153,129),(0,365,-41,133,110),
          (0,396,-46,116,95)],['4557c9','495cce','536bd4','4368bb','4785cd','549add'],rect(.70))
    # Faceted locks follow the silhouette around the back of the head.
    for j in range(13):
        a = (j-6)*.286
        x, z = sin(a), -cos(a)
        end = [423,441,431,455,437,461,450][abs(j-6)]
        rows = [(x*r,y,z*r-18, w,d) for r,y,w,d in
                [(82,145,17,14),(121,167,23,19),(141,207,24,20),(146,261,23,20),
                 (147,306,23,20),(149,351,23,19),(148,394,22,18),
                 (143,end-6,20,16),(138,end,19,12)]]
        loft(rows,lambda i,k:ramp(hair,rows[i][1]-22)*(.94+.05*sin(j*4)+.04*cos(k*1.6)),
             rect(.73),twist=a)
    part('fringe')
    for s in sides:
        # Long temple pieces and outer layers frame the chin, leaving the eyes unobstructed.
        for j,(x,z,end,w) in enumerate([(137,50,428,20),(121,93,471,19),(93,108,512,12),(110,121,411,19)]):
            rows = [(s*(x-26),157,z*.65, w,16),(s*(x-6),189,z*.91,w+3,23),
                    (s*x,239,z,w+1,22),(s*(x+2),285,z+4,w,23),(s*(x+1),331,z+9,w,22),
                    (s*x,377,z+13,w,20),(s*(x-2),405,z+12,w-1,18)]
            if end > 430:
                rows.append((s*(x-3),436,z+10,w-2,16))
            rows.append((s*(x-6),end+(s*7 if j==2 else 0),z+8,w-3,13))
            loft(rows,lambda i,k:ramp(hair,rows[i][1]+10)*(.94+.04*j),rect(.73))
        for x,w,end,d in [(72,25,275,116),(34,21,292,138)]:
            rows = [(s*x*.62,146,69,w,28),(s*x*.87,162,100,w+2,24),
                    (s*x,190,d-10,w,19),(s*x,216,d,w,19),(s*x,233,d+5,w,19),
                    (s*x,241,d+6,w,19),(s*x,264,d+8,w,18),(s*x,end,d+7,w-2,17)]
            loft(rows,['4a5bca','5267d5','5871df','678bf6','94c7ff','74acff','85dcff'],rect(.82))
    loft([(0,137,58,23,23),(0,150,108,27,24),(0,185,139,26,22),(0,215,150,25,20),
          (0,231,154,25,20),(0,241,156,25,20),(0,264,158,24,20),(0,291,157,22,19),
          (2,319,155,18,17)],['4257c9','566adc','5c79ed','6f97ff','8dbdff','73adff','83d3ff','a5f5ff'],
         rect(.77))
    # Glints on the center lock.
    plate([(-17,232),(-6,232),(-6,238),(-17,238)],176.5,'c6ebff')

    part('horns')
    for s in sides:
        tube([(s*x,y,z,w,d) for x,y,z,w,d in
              [(65,227,111,30,27),(85,195,121,32,31),(97,160,119,30,29),
               (104,121,108,25,26),(110,76,88,21,22),(114,29,68,17,17),(114,9,65,14,14)]],
             ['1c1647','1a1849','201e58','171641','1f1f58','292867'],rect(.65))
        tube([(s*90,179,128,21,20),(s*81,128,136,18,18),(s*81,94,135,13,14)],
             ['222056','2e2c70'],rect(.69))
        gem(s*91,175,154,26,29,16,ruby,True)
        gem(s*68,228,151,24,27,17,ruby,True)


def body():
    part('bodice')
    loft([(0,429,0,68,47),(0,447,0,115,59),(0,485,2,99,77),(0,519,1,93,77)],
         ['ffd6cc','ffe2d7',skin],rect(.65))
    loft([(0,501,2,97,80),(0,524,1,97,82),(0,561,0,91,74),(0,596,0,84,67),
          (0,633,-2,79,63),(0,663,-2,84,69)],['482586','464bc4','4d56cf','444aba','302c91'],rect(.74))
    for s in sides:
        tube([(s*28,414,21,10,9),(s*36,445,58,10,8),(s*20,477,78,10,7),(0,505,88,9,7)],
             ['25174a','322065','50308c'])
        tube([(s*94,515,37,12,12),(s*63,510,76,12,9),(s*31,506,85,11,9),(0,510,91,12,10)],
             ['552588','7831a7','9233be'])
        tube([(s*93,515,-36,12,12),(s*63,510,-72,12,9),(0,505,-84,12,9)],
             ['52267f','772ca9'])
    part('brooch')
    for s in sides:
        loft([(s*31,484,97,16,7),(s*34,503,103,17,10),(s*31,524,100,16,9)],
             ['a849c0','762996'])
        tube([(s*10,518,101,12,7),(s*22,537,100,12,7),(s*46,550,93,5,4)],
             ['692490','502271'])
        tube([(s*8,518,108,10,6),(s*18,550,100,10,6),(s*27,570,92,4,4)],
             ['bd51c3','8638ae'])
    loft([(0,516,92,13,6),(0,552,89,12,7),(0,596,75,7,5)],['632679','42195f'])
    gem(0,503,109,30,32,15,['fff1cd','ffc8a7','e19b8a','b36472','f8b899','fff4d7'],False,8)
    gem(0,503,124,19,22,13,['fffaff','ffcafb','ed85ea','c364ce','faaff2','fffaff'],True,8)

    part('skirt')
    # A scalloped petticoat, a separate flared over-skirt, and a fitted sash.
    profile = oval(24,.81)
    def pleat(p,i,j,u,v):
        amp = (j%3==1)*i
        return p+V((u*amp*1.8, (i==4)*amp*2, v*amp*1.8))
    loft([(0,681,0,103,78),(0,744,-2,141,100),(0,780,-3,159,120),
          (0,815,-3,177,129),(0,844,-3,183,133)],
         ['546cce','72adf2','d6f1ff','fff8f1'],profile,warp=pleat)
    def flare(p,i,j,u,v):
        drape = abs(u)**2
        return p+V((u*(j%2)*i*.9,(drape*84+(j%3==1)*21+max(0,-v)*63)*(i/6)**2, v*(j%2)*i*.9-max(0,v)*max(0,i-3)*6))
    loft([(0,636,-2,81,66),(0,660,-2,98,78),(0,689,-3,120,89),(0,717,-4,145,101),
          (0,747,-6,167,114),(0,773,-7,186,143),(0,795,-8,199,156)],
         ['32399f','414dc3','5475dc','71adfa','9be2ff','e4ffff'],profile,warp=flare)
    loft([(0,626,-2,84,67),(0,644,-2,87,72),(0,652,-2,90,74),(0,674,-2,94,78)],
         ['282681','24236e','4c51bf'],rect(.76))
    part('ribbons')
    for s in sides:
        for back in sides:
            for t in sides:
                tube([(s*75,650,back*72,11,9),(s*(75+22*t),650+t*6,back*77,17,10),
                      (s*(75+35*t),652+t*8,back*78,14,8)],['262056','322567'])
            box(s*77,651,back*90,19,19,13,'17153e')
            tube([(s*78,655,back*79,9,6),(s*92,704,back*96,10,6),(s*106,750,back*103,9,5)],
                 ['231956','342676'])
            tube([(s*72,658,back*80,9,5),(s*60,704,back*98,8,6)],'211a56')
    part('tabard')
    loft([(0,677,79,66,8),(0,700,95,71,7),(0,740,115,75,7),(0,786,135,78,7),
          (0,834,138,79,7),(0,857,139,79,7)],
         ['383baf','4249c0','454ac2','4952c5','72bafe'],rect(.94))
    def surface(y):
        return min(146,123+(y-740)*.44) if y<786 else 143+(y-786)*.07
    for s in sides:
        for ya,yb,wa,wb in [(700,740,67,71),(740,786,71,73),(786,835,73,74)]:
            plate([(s*(wa-14),ya),(s*wa,ya),(s*wb,yb),(s*(wb-14),yb)],
                  lambda x,y:surface(y)+1,'6da5f2')
    # A pixel wyvern woven into the apron.
    motif = [
        '               #    ',
        '         #    ##   #',
        '        ##   ###  ##',
        '      ####  ###  ## ',
        '     ####  #######  ',
        '    ####  ######    ',
        '   ############     ',
        '  ####   #####   ###',
        '  ###   ######## #  ',
        '   #   ######### ## ',
        '      ###########  #',
        '       ##########  #',
        '        #########  #',
        '#     ###   ###### #',
        '##   ###     ### ###',
        ' #####   #  ## ##   ',
        '   ##    ####  ##   ',
        '              ##    ']
    for j,line in enumerate(motif):
        start = None
        for k,bit in enumerate(line+' '):
            if bit=='#' and start is None:
                start = k
            if bit==' ' and start is not None:
                x0,x1,y = (start-10)*5,(k-10)*5,720+j*6
                plate([(x0,y),(x1,y),(x1,y+6),(x0,y+6)],lambda x,y:surface(y)+2,'1e1969')
                start = None


def limbs(s):
    part('arms')
    def arm(rows, colors, profile=None, **kw):
        tube([(s*x,y,z,w,d) for x,y,z,w,d in rows],colors,profile,**kw)
    arm([(86,456,0,27,34),(110,481,0,36,37),(136,523,6,36,36),
         (173,596,13,31,34),(245,700,34,36,32),(268,757,47,37,26)],
        [skin,'ffe8dc',skin,'f4b8af',skin],rect(.66))
    arm([(262,727,39,34,27),(274,764,51,43,27),(283,783,58,40,25)],['ffd7cf','ffe5d9'])
    for j in range(4):
        x,y = 279+(j-1.5)*19,776-(j-1.5)*8
        length = (38,45,41,31)[j]
        arm([(x,y,58,10,19),(x+8,y+18,60,10,19),
             (x+13,y+length,66,9,16)],['ffe8de','ffd6ce'],rect(.76))
    arm([(245,756,58,14,16),(249,780,79,14,16),(257,796,84,12,12)],['efafa6',skin])
    part('sleeves')
    arm([(133,512,5,39,39),(145,535,7,43,42),(164,572,8,47,46),
         (179,601,12,51,49),(200,632,17,68,65),(219,664,23,82,77),
         (237,694,30,91,85),(246,713,35,96,88)],
        ['7587fa','5562de','3d43b1','4552c7','537de9','7fbcff','d4f5ff'],oval(16,.73))
    arm([(242,701,30,80,80),(253,729,33,85,84),(261,739,39,87,88),(269,755,44,91,92)],
        ['b3e2ff','e4faff','fffafa'],oval(16,.73))
    # Square lace tabs on the two layered bell cuffs.
    for j in range(0,12,2):
        a = j*pi/6
        dx, dz = cos(a),sin(a)
        for x,y,z,r,length,shade in [(244,710,35,89,11,'e6fcff'),(267,752,42,83,16,'fff8ff')]:
            tipx,tipy = x+.87*dx*r,y-.49*dx*r
            arm([(tipx-6,tipy-9,z+dz*r,18,10),
                 (tipx+length*.55,tipy+length*.87,z+dz*(r+6),11,7)],
                shade,rect(.77),twist=a)
    for j in (-1,0,1):
        x,y = 133+24*j*.86,515-24*j*.5
        arm([(x-6,y-11,39-7*abs(j),10,5),(x+6,y+11,43-7*abs(j),11,6)],
            '899eff' if j else 'b2dbff')

    part('stockings')
    # One foot steps forward, both soles meet the same plane.
    z = -s*89
    x = s*54
    rows = [(s*62,758,z*.18,56,59),(s*62,838,z*.43,61,64),
            (s*60,900,z*.65,56,62),(s*57,922,z*.74,54,60),
            (s*56,962,z*.8,53,56),(s*54,1001,z*.91,51,53),
            (s*51,1042,z,49,50),(s*48,1076,z,47,48),
            (s*47,1108,z-5,47,49),(s*48,1143,z-11,47,49),
            (s*51,1176,z-13,45,47),(s*52,1200,z-13,44,43),
            (s*53,1229,z-10,42,41),(x,1258,z-7,41,40),(x,1286,z-3,40,38),
            (x,1315,z,39,37),(x,1344,z,38,36),(x,1377,z+5,37,37)]
    loft(rows,['f1b8b2','ffe8dc',skin,'78aefa','698de7','5464d1','4645ba',
               '36339d','3b3db3','474fd1','5c6eec','6c86f9','7aa5fc','8cc8ff',
               'addbff','d0eeff','f9f8ff'],rect(.70))
    for j in range(14):
        a = j*2*pi/14
        dx,dz = sin(a),cos(a)
        for k in range(3):
            y = 906+26*k+7*cos(7*a)
            posx = s*(59-k)+dx*(58-2*k)/max(.84,abs(dx),abs(dz))
            posz = z*(.685+.055*k)+dz*(63-2*k)/max(.84,abs(dx),abs(dz))
            loft([(posx,y-8,posz,10,7),(posx,y+8,posz,15,7),(posx,y+24,posz,6,6)],
                 [['a0d4ff','8bccff'],['84c2ff','9dd6ff'],['608beb','72a8fc']][k],
                 rect(.67),twist=-a)
    part('feet')
    loft([(x,1344,z,37,34),(x,1375,z+15,38,51),(x+s*3,1398,z+35,40,70),
          (x+s*3,1418,z+37,40,71),(x+s*3,1420,z+37,38,69)],
         ['e4f6ff','fffbfe','fff4ef','eed4e8'],rect(.7))
    for j in range(-1,2):
        loft([(x+s*3+j*25,1387,z+91,11,11),(x+s*3+j*25,1400,z+102,12,20),
              (x+s*3+j*25,1420,z+103,12,19)],['fffbf9','fff0ea'],rect(.84))


wing_color = [(320,'141437'),(455,'13133d'),(545,'181950'),(614,'232869'),
              (680,'30469c'),(749,'4267c7'),(806,'559eec'),(862,'70dafe'),
              (910,'a1f9ff'),(956,'e5ffff')]


def wing(s):
    part('wing')
    # The double skin drapes between radial spars. Each span has its own fluted edge.
    spans = [
        # Root, shoulder arc, tip, depth and asymmetric fall of the frozen fringe
        (64,470,  86,784,-166,-180),
        (102,443,142,853,-201,-214),
        (148,411,201,935,-223,-245),
        (189,378,268,986,-232,-275),
        (233,361,341,929,-243,-291),
        (259,376,410,1040,-237,-267),
        (280,424,462,892,-220,-191)]
    for k,(a,b) in enumerate(zip(spans,spans[1:])):
        grid = []
        for j in range(5):
            u = j/4
            x0,y0,x1,y1,z0,z1 = [v+(w-v)*u for v,w in zip(a,b)]
            scallop = sin(u*pi)
            y1 += scallop*(-49+16*sin(k*2))+(j%2)*14
            if s==1 and k>=4:
                y1 += max(0,1-abs(x1-410)/69)*62
            def pos(t):
                x = x0+(x1-x0)*(1-(1-t)**1.30)
                y = y0+(y1-y0)*t
                z = z0+(z1-z0)*t-24*scallop*sin(pi*t)-13*sin(t*pi)
                return V((s*x,y,z))
            grid.append([pos(t) for t in (0,.12,.24,.35,.45,.54,.61,.68,.74,.8,.86,.91,.96,1)])
        for j,(left,right) in enumerate(zip(grid,grid[1:])):
            for i in range(len(left)-1):
                cells = [left[i],right[i],right[i+1],left[i+1]]
                y = sum(p.y for p in cells)/4
                depth = (i/12)**2
                t = y*.52+(520+489*depth)*.48+12*sin(k*7+j*3+i*.8)
                c = ramp(wing_color,t)*(1+.06*cos(j*1.5))
                if i>=11:
                    c = ramp([(11,'a0f4ff'),(12,'e6ffff')],i)
                if i>=9 and (k*17+j*9+i)%19==0:
                    c = rgb('d1ffff')
                for side in sides:
                    face([p+V((0,0,side*6)) for p in cells],c,(0,0,side), i>=11)
                for edge,show in enumerate((i==0,j==3,i==12,j==0)):
                    if show:
                        p,q = cells[edge],cells[(edge+1)%4]
                        off = V((0,0,6))
                        face([p+off,q+off,q-off,p-off],c,(p+q)*2-sum(cells,V()), i>=11)
        # Crystal drops of varying lengths break the outline.
        for j in (0,2):
            end = grid[j][-1]
            x,y,z = end
            h = (25 if j==0 else 10)+(k*31+j*19)%25
            loft([(x,y-51,z,16,12),(x,y-10,z,14,12),(x+s*2,y+h*.54,z,12,10),
                  (x+s*3,y+h,z,8,7)],['90ebff','bfffff','f2ffff'],rect(.85),glow=(0,1,2))
    part('spars')
    def bone(rows,colors,**kw):
        tube([(s*x,y,z,w,d) for x,y,z,w,d in rows],colors,rect(.68),**kw)
    bone([(59,480,-43,34,35),(105,458,-121,34,39),(160,427,-190,39,42),
          (210,382,-219,37,36),(244,371,-230,43,42)],
         ['161345','1b1a51','1b1d59','252462'])
    bone([(243,377,-229,42,37),(283,441,-222,37,34),(337,519,-227,31,32),
          (382,597,-223,27,25),(421,683,-215,24,23),(440,769,-205,19,19),
          (457,849,-196,15,17),(462,909,-191,13,13),(461,946,-190,9,9)],
         ['191947','21215b','262971','323887','4452ae','658ff1','8be4ff','edffff'],glow=(6,7))
    for idx in (2,3,4,5):
        a,ya,b,yb,za,zb = spans[idx]
        rows = []
        for t in (0,.22,.46,.64,.79,.91,1):
            x = a+(b-a)*(1-(1-t)**1.30)
            z = za+(zb-za)*t-13*sin(t*pi)
            rows.append((x,ya+(yb-ya)*t,z,18-10*t,21-11*t))
        bone(rows,['191a48','1b205b','283683','365bb2','63b2ff','9cfaff'],glow=(5,))
    part('talons')
    bone([(238,367,-214,39,40),(252,329,-219,31,32),(251,292,-221,26,26),
          (230,263,-225,8,10)],['17153e','242158','4e4c92'])
    loft([(s*241,333,-201,48,44),(s*241,354,-201,66,55),
          (s*246,390,-202,64,54),(s*243,414,-204,44,39)],
         ['272564','1f1f58','171644'],rect(.69))
    for j in range(3):
        x = 200+49*j
        bone([(x,375,-197,23,28),(x+j*13,408,-151,24,25),
              (x+j*24,443+(j==1)*33,-140,17,18),(x+j*28,475+(j==1)*27-j*9,-143,6,9)],
             ['1b1b50','262467','3d3d85'])


def tail():
    part('tail')
    spine = [(0,672,-64,63),(-23,739,-148,78),(-85,821,-224,83),
             (-144,878,-284,82),(-201,935,-317,77),(-251,998,-330,72),
             (-286,1064,-328,67),(-301,1120,-310,63),(-295,1174,-283,58),
             (-265,1217,-251,53),(-213,1251,-222,50),(-155,1264,-196,47),
             (-92,1265,-175,44),(-25,1254,-157,42),(40,1241,-144,39),
             (99,1235,-145,36),(155,1232,-158,31),(217,1240,-182,22)]
    colors = [(0,'16133e'),(4,'212155'),(7,'2e2f80'),(10,'363fa0'),(13,'4565da'),
              (15,'66b5ff'),(16,'89ecff')]
    tube([(x,y,z,r,r) for x,y,z,r in spine],
         lambda i,j:ramp(colors,i)*(.92+.10*cos(j*2.7)),oval(12,.81))
    part('spines')
    for i in range(3,14):
        x,y,z,r = spine[i]
        tan = (V(spine[i+1][:3])-V(spine[i-1][:3])).normalized()
        normal = V((-tan.y,tan.x,0)).normalized()
        for side in (-1,1):
            if side==-1 and i%2==0:
                continue
            root = V((x,y,z))
            axis = normal*side
            if side==1 and i%2==0:
                axis = (axis+V((0,0,.98))).normalized()
            tube([(*p,r*w,r*w) for p,w in
                  [(root+axis*r*.81,.38),(root+axis*r*1.21,.36),
                   (root+axis*r*1.53+tan*r*.19,.22),(root+axis*r*1.73+tan*r*.59,.045)]],
                 ['121139','242255','403d80'] if i<11 else ['242675','3856b5','5a8bf1'],rect(.52))
    part('aurora')
    # Five tapering streams of frozen flame running from the tail tip.
    for j,path in enumerate([
        [(70,1226,-150,22),(108,1189,-159,27),(152,1183,-170,22),(185,1147,-177,15),(226,1141,-171,8)],
        [(94,1236,-144,30),(162,1217,-125,29),(211,1221,-117,25),(277,1194,-124,19),(321,1196,-128,12),(355,1212,-140,5)],
        [(140,1240,-159,31),(205,1247,-174,36),(278,1261,-168,30),(346,1255,-176,23),(394,1269,-169,18),(440,1267,-154,6)],
        [(148,1253,-171,23),(217,1280,-176,24),(290,1291,-175,30),(367,1311,-157,35),(413,1320,-140,30),(467,1347,-127,21),(484,1378,-113,8)],
        [(175,1250,-202,24),(222,1302,-212,22),(277,1320,-202,21),(310,1356,-189,17),(359,1365,-183,11),(380,1393,-160,5)]]):
        tube([(x,y,z,r,r*.79) for x,y,z,r in path],
             lambda i,k:ramp([(0,'4f9eff'),(.33,'70dcff'),(.68,'a3faff'),(1,'f5ffff')],i/(len(path)-2)),
             rect(.77),glow=range(1,len(path)))
        for i,(x,y,z,r) in enumerate(path[1:-1]):
            side = (-1)**(j+i)
            box(x+12,y+side*r*.83,z+5,28,21,23,
                'e0ffff' if i>0 else '87eaff',glow=(0,))


head()
body()
for sign in sides:
    limbs(sign)
    wing(sign)
tail()
export()


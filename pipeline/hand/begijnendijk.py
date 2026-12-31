"""Begijnendijk: everything set by hand. Names and coordinates (x east, z south of the church of Houtvenne, in metres) as in hand/README.md."""
START=(-1852,2517)                                                     # Dorpsstraat between the church and the square
# waypoints; the shortest way over the streets is filled in
RIDES=[('dorp','Round the village',[(-1852,2517),(-1838,2534),(-1756,2466),(-1700,2430),(-1650,2400),(-1460,2298),(-1395,2285),(-1475,2420),(-1438,2510),(-1640,2630),(-1727,2680),(-1820,2567),(-1838,2534),(-1852,2517)]),
 ('bos','Forest lanes and the school',[(-1852,2517),(-1873,2490),(-1975,2380),(-2085,2293),(-1950,2220),(-1750,2125),(-1640,2075),(-1550,2145),(-1490,2195),(-1460,2298),(-1650,2400),(-1700,2430),(-1756,2466),(-1838,2534),(-1852,2517)]),
 ('west','The road to Baal',[(-1852,2517),(-1820,2567),(-1945,2630),(-2110,2730),(-2215,2755),(-2445,2862),(-2530,2790),(-2660,2695)]),
 ('zuid','To the white chapel',[(-1852,2517),(-1820,2567),(-1727,2680),(-1605,2850),(-1500,2935),(-1455,3080),(-1420,3180),(-1357,3293),(-1430,3330),(-1455,3080),(-1500,2935),(-1265,2798),(-1275,2700),(-1440,2625),(-1620,2645),(-1727,2680),(-1820,2567),(-1852,2517)]),
 ('oost','Across the big road',[(-1852,2517),(-1838,2534),(-1756,2466),(-1700,2430),(-1460,2298),(-1320,2225),(-1285,2205),(-1050,2080),(-860,2130),(-760,2190),(-645,2150),(-525,1985)])]
PIGEONS=16
# hidden places: id: (x, z, radius or 0, name, sentence, clue)
SECRET={
 'shrine':(-2441.6,2856.5,0,'The shrine on the Baalsesteenweg','A cement pillar with a barred niche under red tiles.','Ride west to the red cycle strips. Someone put a tiny roof beside the road.'),
 'chapel':(-1444,3122.5,0,'The white chapel','A stepped gable and a small bell pier between two lanes.','Go south on the Betekomsesteenweg, to where two lanes run side by side.'),
 'play':(-1859,2678,14,'The playground on the Vissendijk','A tower with a blue slide, hidden behind the houses.','A narrow lane starts beside the chip stand. Listen for the swings.'),
 'arena':(-2622,2678,22,'The riding arena','White sand, tall lights and hoof prints.','Behind the low grey stable in the west, horses go round and round.'),
 'pond':(-1903,3142,25,'The pond of the anglers','Still water, parasols and very quiet people.','Take the lane that leaves the Raamstraat to the west and keep going to the water.')}
TEXT={
 'Sint-Luciakerk':('The parish church, with a slate onion on its square brick tower.','Church of Saint Lucy'),
 'Gemeentehuis Begijnendijk':('The town hall: pale red brick under a slate roof.','Town hall'),
 'Bibliotheek':('The library, on the corner across from the church.','Library'),
 'Oorlogsmonument':('A bluestone pillar for the people of the village who died in the wars.','War memorial'),
 'Begraafplaats Begijnendijk':('The cemetery, behind an old brick wall with tiles on top.','Cemetery'),
 "Apotheek 't Begijntje":('The pharmacy on the corner of the new square.','Pharmacy Het Begijntje'),
 'BENU':('A pharmacy under zigzag balconies.',),
 'Argenta':('A bank on the new village square.',),
 'Huisartsenpraktijk De Dijk':('Doctors, on the square.','Doctors De Dijk'),
 'Groepspraktijk Begijnendijk':('A group practice in a white front with grey frames.','Group practice'),
 'Turf Café':('A café with a glazed terrace, a few steps from the square.',),
 'St. Mary':('A restaurant with a small statue watching the corner.',),
 'Oxfam':('A shop in a pale brick front, opposite the church.',),
 'Parochiezaal':('The parish hall, a white gable at the end of a car park.','Parish hall'),
 'De Begijn':('The old village school, now full of music.',),
 'De Puzzel':('The primary school in De Bruynlaan, at the edge of the forest.','Primary school De Puzzel'),
 'Bakkerij Dons (Begijnendijk)':('The bakery with the round tower.','Bakery Dons'),
 "'t Frituurke":('Chips in a red brick house on the Baalsesteenweg.',),
 'Frietkiosk':('A small chip stand under a thick brown roof.','The chip stand'),
 'Fritcorner':('Chips in a bright crimson corner house.',),
 "' t Snackhuis":('Snacks in an old brick farm on the big road.',),
 'Unal Snacks':('A corner with olive trees in orange pots.',),
 'Coiffure Gimani':('The hairdresser in the narrowest house of the street.',),
 'Tegeltrend':('Tiles behind a big white awning.',),
 'Bpost Begijnendijk':('The post office in the Kerkstraat.','Post office'),
 'Kinderdagverblijf Hupskadee':('Day care in a lavender house.','Day care Hupskadee'),
 'Houthandel Van Rompaey':('A timber yard with red planks stacked outside.','Timber yard Van Rompaey'),
 'Banden Crauwels':('Tyres in a dark hall on the big road.','Tyres Crauwels'),
 'Edelweis':('A care home with a long row of pointed gables.',),
 'Carrefour Express':('Groceries in a dark house at the end of a car park.',),
 "L'air et L'eau":('A shop behind a full glass front on the big road.',),
 "'T Fijnste Ijs":('Ice cream in a quiet street behind the Kerkstraat.',),
 'Vabo':('Doors in a half-round glass showroom.',),
 'De Cock Projects':('A painter behind three arched windows.',),
 'Evenementenzaal Het Brouwershofke':('A hall for parties on the corner of the Puttestraat.','Het Brouwershofke'),
 'Stal de Meeren':('A low grey stable with an arena behind it.','Stable De Meeren'),
 'De Roygaerden':('Small holiday houses round two ponds.','Campsite De Roygaerden'),
 'Brasserie De Roygaerden':('A terrace beside the fishing pond.',),
 'De Meren':('Holiday houses between ponds and pines.','Campsite De Meren')}
import math
import numpy as np
BRICK_R,BRICK_O,BRICK_B,BRICK_D,PLASTER,CONCRETE,WOOD,TILE,SLATE,GRAVEL,METAL,PAINT,GLASS,DOOR,STONE,SOLAR,LOUVRE,LEADED=range(18)      # as in buildings.py
def fr(xl,zl,xr,zr): L=math.hypot(xr-xl,zr-zl); return ((xl,-zl),((xr-xl)/L,-(zr-zl)/L))        # from the left and right end of a front, in map coordinates
def bk(r,g,b,lay=BRICK_B):
    """brick in the colour measured from the street (sRGB): tint = linear colour / twice the mean of the texture"""
    m={BRICK_R:(.33,.147,.107),BRICK_O:(.42,.214,.126),BRICK_B:(.223,.147,.113),BRICK_D:(.078,.078,.074)}[lay]; return lay,tuple(round(min(.97,c**2.2/2/q),3) for c,q in zip((r,g,b),m))
def kit(g,M0,DT,g0,zb,F,L,ku=1.0,kv=1.3):
    """mesh with finer brick, frame, m = block cut to the footprint, b = block on its own rectangle, R = drawing board on the front"""
    M=Fine(M0,ku,kv); at=frame(*F); R,Q,N=face(M,at(0,0),at(L,0),g0); return M,at,(lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)),(lambda *a,**k:mass(None,M,DT,g0,zb,F,*a,**k)),R,Q
def op(s0,s1,z0,z1,kind='win',side='t-',**k): return (side,(s0+s1)/2,s1-s0,z0,z1,kind,k)
def slope(M,at,g0,s0,s1,a,b,lay,tint,lift=.05): fan(M,[P3(*at(s,t),g0+z+lift) for s,t,z in((s0,*a),(s1,*a),(s1,*b),(s0,*b))],lay,tint,g0,True)        # flat piece on a roof between (t,z) and (t,z)
def rooflight(M,at,g0,s0,s1,a,b): slope(M,at,g0,s0-.08,s1+.08,a,b,PAINT,(.10,.10,.11),.10); slope(M,at,g0,s0,s1,a,b,GLASS,(.3,.4,.05),.13)
def chim(M,DT,at,g0,s,t,z0,z1,mat,w=.35): prism(M,DT,rect(at,s-w,s+w,t-w,t+w),g0+z0,g0+z1,*mat,g0,(STONE,(.3,.3,.3)))
def table(M,DT,at,s,t,g0,tint=(.36,.24,.14)):
    y=ground(*at(s,t)); prism(M,DT,rect(at,s-.9,s+.9,t-.38,t+.38),y+.70,y+.75,WOOD,tint,g0,under=True); [prism(M,DT,rect(at,s-.9,s+.9,t+k-.13,t+k+.13),y+.42,y+.46,WOOD,tint,g0,under=True) for k in(-.68,.68)]; [bar(M,at(s+k,t-.7),at(s+k,t+.7),y,y+.0,.07,.42,WOOD,tint,g0) for k in(-.6,.6)]; [post(M,at(s+k,t),y,y+.72,.08,WOOD,tint,g0) for k in(-.6,.6)]
def vends(R,s,w,z1,tint,o=.05): R(s,s+w,.05,z1,PAINT,tint,o); R(s+.08,s+w*.7,.35,z1-.15,GLASS,(.3,.4,.6),o+.02); [R(s+.1,s+w*.68,.35+k*.3,.38+k*.3,PAINT,(.6,.6,.6),o+.03) for k in range(1,5)]; R(s+w*.76,s+w-.05,.95,z1-.4,PAINT,(.45,.46,.47),o+.02)
def disc(M,at,g0,s,t,z,r,mat,w=.04):
    """round sign square to the front"""
    for k in(-1,1): fan(M,[P3(*at(s+k*w,t+r*math.cos(j*math.pi/9)),g0+z+r*math.sin(j*math.pi/9)) for j in range(18)],*mat,g0,True)
def grate(M,at,s,t,g0,w=.55): y=ground(*at(s,t)); [bar(M,at(s+a,t+b),at(s+c,t+d),y+.02,y+.02,.10,.04,PAINT,(.10,.10,.105),g0) for a,b,c,d in((-w,-w,w,-w),(-w,w,w,w),(-w,-w,-w,w),(w,-w,w,w))]
def hoop(M,at,s0,t0,s1,t1,h,g0,tint=(.30,.31,.32)): y=ground(*at(s0,t0)); [post(M,at(s,t),y-.1,y+h,.05,PAINT,tint,g0) for s,t in((s0,t0),(s1,t1))]; bar(M,at(s0,t0),at(s1,t1),y+h,y+h,.05,.05,PAINT,tint,g0)
ANT=(.07,.075,.08); SLT=(.115,.118,.128); BLINDS=(.84,.84,.81)
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
def hb(h,lay=BRICK_B): c=rgb(h); m=sum(c)/3; k=.72 if max(c)>1.35*min(c) else 1; return bk(*[(m+(q-m)*k)*.97 for q in c],lay)                                  # brick in a colour seen in the street, as hex
def li(h): return tuple(round(c**2.2,3) for c in rgb(h))                       # the same for smooth surfaces
def pt(h,lay=None): c=li(h); return (PAINT,c) if lay is None else (lay,(round(c[0]*.86,3),round(c[1]*.80,3),round(c[2]*.72,3)) if lay==PLASTER else c)     # render looks paler and bluer under the open sky
def w(c,wd,z0,h,kind='win',**k): return op(c-wd/2,c+wd/2,z0,z0+h,kind,**k)      # opening by its middle, width, foot and height
# ---------- houses beside the pinned places
def plain(F,L,blocks,deco=None):
    """neighbour: blocks (m = cut to the footprint, b = own rectangle) on one frame"""
    def f(g,M0,DT,g0,zb,col):
        M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,F,L)
        for how,box,rf,mat,ops,k in blocks: (m if how=='m' else b)(box,rf,mat,ops,**({'roof':FLAT_D} if rf[0]=='flat' and 'roof' not in k else {}),**k)
        if deco: deco(M,DT,at,g0,R,Q,col)
        solid(col,g); return 1
    return f
def blinds(R,ws,tint,w=.42):
    for a,c,z0,z1 in ws: R(a-w-.03,a-.03,z0,z1,LOUVRE,tint,.05); R(c+.03,c+w+.03,z0,z1,LOUVRE,tint,.05)
WHT=(.86,.86,.84); BLT=(TILE,(.07,.07,.074)); WSH=dict(shutter=1.0,shc=(.82,.82,.80),frame=WHT); wf=dict(frame=WHT,lit=.15)
def pos(F,s,t): (ox,oy),(dx,dy)=F; return ox+dx*s-dy*t,-(oy+dy*s+dx*t)
def W2(x,z): return x+CX,CY-z                                   # map coordinates to mesh plan
def crumbs(M,at,items,lay,g0,seed=1):
    """rough stones: (s,t,z,size)"""
    import random
    R=random.Random(seed)
    for s,t,z,h in items:
        s+=R.uniform(-.05,.05); t+=R.uniform(-.05,.05); z+=R.uniform(-.04,.04); k=R.uniform(.65,1.35); a0=R.uniform(0,1); y=ground(*at(s,t)); rr=[h*R.uniform(.46,.66) for _ in range(6)]; ring=lambda u,dz:[P3(*at(s+q*u*math.cos(a0+i*math.pi/3),t+q*u*math.sin(a0+i*math.pi/3)),y+z+dz) for i,q in enumerate(rr)]
        A,B,C,D=ring(.55,-h*.5),ring(1,-h*.18),ring(.95,h*.2),ring(.5,h*.5); c=(.17*k,.135*k,.10*k)
        for X,Y in((A,B),(B,C),(C,D)): [fan(M,[X[i],X[(i+1)%6],Y[(i+1)%6],Y[i]],lay,c,g0,True) for i in range(6)]
        fan(M,D,lay,c,g0,True)
def signpost(M,p,h,pc,items,g0,w=.09):
    """post with blank coloured plates (width, height, z, tint, direction)"""
    y=ground(*p); post(M,p,y-.1,y+h,w,PAINT,pc,g0)
    for bw,bh,z,t,(a,b) in items: q=lambda k,o=0:(p[0]+a*k-b*o,p[1]+b*k+a*o); bar(M,q(-bw/2,.07),q(bw/2,.07),y+z,y+z,.03,bh,PAINT,t,g0)
def wires(M,DT,col,pts,hs,h,step,lay,tint,g0,w=.09,th=.02,near=None):
    """fence of posts and wires through map points"""
    for a,b in zip(pts,pts[1:]):
        n=max(1,round(math.dist(a,b)/step)); P=[W2(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
        for p in P: y=ground(*p); post(near or M,p,y-.2,y+h,w,lay,tint,g0)
        for p,q in zip(P,P[1:]): [bar(DT,p,q,ground(*p)+k,ground(*q)+k,th,th,PAINT,(.30,.30,.30) if lay==WOOD else tint,g0) for k in hs]
        solid(col,[P[0],P[-1]])
def shed(M,DT,col,F,L,D,h,mat,ribs=None):
    at=frame(*F); g=ground(*at(L/2,D/2)); q=rect(at,0,L,0,D); prism(M,DT,q,g+.08,g+h,*mat,g,under=False); solid(col,q)
    if ribs:
        for a,b,n in((at(0,0),at(L,0),L),(at(L,D),at(0,D),L)): R=face(M,a,b,g)[0]; [R(i*.3,i*.3+.1,.2,h-.15,PAINT,ribs,.03) for i in range(int(n/.3))]
def chalk(DT,Q,g0,keep=lambda x:True):
    """white lines of a football field; Q in map coordinates, first side is a long one"""
    a,b,c,d=map(np.array,Q); U=np.linalg.norm(b-a); V=np.linalg.norm(d-a); u,v=(b-a)/U,(d-a)/V; P=lambda s,t:W2(*(a+u*s+v*t)); m=2.0
    def ln(p,q):
        n=max(1,round(math.dist(p,q)/6))
        for i in range(n): x,y=[(p[0]+(q[0]-p[0])*k/n,p[1]+(q[1]-p[1])*k/n) for k in(i,i+1)]; X,Y=P(*x),P(*y); keep((X[0]+Y[0])/2-CX) and bar(DT,X,Y,ground(*X)+.02,ground(*Y)+.02,.11,.05,PAINT,(.80,.80,.78),g0)
    box=lambda s0,s1,t0,t1:[ln(*k) for k in(((s0,t0),(s1,t0)),((s1,t0),(s1,t1)),((s1,t1),(s0,t1)),((s0,t1),(s0,t0)))]
    box(m,U-m,m,V-m); ln((U/2,m),(U/2,V-m)); [box(*k) for k in((m,m+16.5,V/2-20,V/2+20),(U-m-16.5,U-m,V/2-20,V/2+20),(m,m+5.5,V/2-9.2,V/2+9.2),(U-m-5.5,U-m,V/2-9.2,V/2+9.2))]
    for i in range(24): f=lambda k:(U/2+9.15*math.cos(k*math.pi/12),V/2+9.15*math.sin(k*math.pi/12)); ln(f(i),f(i+1))
DKT=(TILE,(.050,.051,.055)); GRT=(TILE,(.105,.098,.090)); BRT=(TILE,(.150,.085,.060)); ORT=(TILE,(.300,.125,.072)); SLR=(SLATE,SLT)
DKF=dict(frame=(.030,.032,.036),lit=.2); WTF=dict(frame=(.84,.84,.82),lit=.2); GLZ=dict(sill=0,bars=0,lit=.35,frame=(.030,.032,.036))
BSN=(STONE,(.24,.25,.255)); PLS=(STONE,(.52,.50,.45)); VIO=(.075,.035,.055)
def mason(M,DT,at,g0,zb,BR,PL,CP):
    """walls, buttresses, eaves and low roofs of the church; pts counter-clockwise, wins {edge:[(middle,width,bottom,top,options)]}"""
    LG=dict(kind='win',glass=LEADED,arch=2,frame=(.05,.05,.055),depth=.22,bars=0)
    def walls(pts,top,wins={},skip=(),base=None,mat=None,plinth=.95):
        mat=mat or BR
        for i,(a_,b_) in enumerate(zip(pts,pts[1:]+pts[:1])):
            if i in skip: continue
            a,b=at(*a_),at(*b_); L=math.dist(a,b); T=top.get(i,[(0,top[None]),(1,top[None])]) if isinstance(top,dict) else [(0,top),(1,top)]; ops=[]; R,Q,N=face(M,a,b,g0)
            for c,wd,z0,z1,o in wins.get(i,()): o={**LG,'rise':min(wd*.85,(z1-z0)*.6),**o}; ops.append(dict(s0=c-wd/2,s1=c+wd/2,z0=g0+z0,z1=g0+z1,**o)); o['kind']=='win' and R(c-wd/2-.08,c+wd/2+.08,z0-.13,z0,*CP,.06)
            wall(M,DT,a,b,zb if base is None else g0+base,[(L*u,g0+z) for u,z in T],*mat,ops,g0)
            if plinth and base is None:
                cut=[(c-wd/2-.05,c+wd/2+.05) for c,wd,z0,z1,o in wins.get(i,()) if z0<plinth]; x=0
                for p,q in cut+[(L,L)]: p>x+.05 and (R(x-.02,p+(.02 if p==L else 0),-.5,plinth,*PL,.05),R(x-.02,p+(.02 if p==L else 0),plinth,plinth+.09,*CP,.07)); x=q
    def fin(t,so,si,zo,zi,th=.55):
        """buttress across the aisle with a sloping stone top"""
        for k in(-1,1): e=[(so,-.4),(si,-.4),(si,zi),(so,zo)]; fan(M,[P3(*at(s,t+k*th/2),g0+z) for s,z in e],*BR,g0,True)
        fan(M,[P3(*at(s,t+k*th/2),g0+z) for s,k,z in((so,-1,-.4),(so,1,-.4),(so,1,zo),(so,-1,zo))],*BR,g0,True); fan(M,[P3(*at(s,t+k*(th/2+.05)),g0+z+.10) for s,k,z in((so,-1,zo),(si,-1,zi),(si,1,zi),(so,1,zo))],*CP,g0,True); bar(M,at(so-.03,t-th/2),at(so-.03,t+th/2),g0+zo-.05,g0+zo-.05,.08,.15,*CP,g0)
    def low(b,eave,ridge,wins={},ov=.35,mat=None,SL=(SLATE,(.080,.084,.092)),fas=(.30,.31,.32)):
        s0,s1,t0,t1=b; q=[(s0,t0),(s1,t0),(s1,t1),(s0,t1)]; walls(q,eave,wins); e=[(s0-ov,t0-ov),(s1+ov,t0-ov),(s1+ov,t1+ov),(s0-ov,t1+ov)]; roofto(M,at,e,eave+.02,ridge,*SL,g0)
        for a,b_ in zip(e,e[1:]+e[:1]): bar(M,at(*a),at(*b_),g0+eave-.26,g0+eave-.26,.10,.30,PAINT,fas,g0)
    return walls,fin,low
# ---------- small things in front of the buildings
def parasol(M,at,s,t,r,h,tint,g0,n=8,pole=(.40,.40,.40)):
    p=at(s,t); y=ground(*p); post(M,p,y-.05,y+h,.06,PAINT,pole,g0); c=lambda k:(lambda a:P3(p[0]+r*math.cos(a),p[1]+r*math.sin(a),y+h-.55))(2*math.pi*(k+.5)/n)
    for k in range(n): fan(M,[c(k),c(k+1),P3(*p,y+h)],PAINT,tint,g0,True)
    prism(M,M,rect(lambda a,b:(p[0]+a,p[1]+b),-.32,.32,-.32,.32),y,y+.1,CONCRETE,(.35,.35,.34),g0)
def seats(M,at,s,t,g0,tint=(.05,.05,.055)):
    """table with two chairs"""
    y=ground(*at(s,t)); prism(M,M,rect(at,s-.35,s+.35,t-.35,t+.35),y+.70,y+.74,PAINT,tint,g0,under=True); post(M,at(s,t),y,y+.7,.06,PAINT,(.3,.3,.3),g0)
    for k in(-1,1): prism(M,M,rect(at,s+k*.72-.21,s+k*.72+.21,t-.21,t+.21),y+.42,y+.46,PAINT,tint,g0,under=True); bar(M,at(s+k*.92,t-.21),at(s+k*.92,t+.21),y+.46,y+.46,.03,.42,PAINT,tint,g0); [post(M,at(s+k*.72+a,t+b),y,y+.42,.03,PAINT,tint,g0) for a in(-.18,.18) for b in(-.18,.18)]
def blade(M,at,s,z0,z1,out,tint,g0,th=.10): block(M,at,s-th/2,s+th/2,-out-.08,-.08,z0,z1,PAINT,tint,g0)      # sign square to the front, blank
def pv(M,at,g0,s0,s1,a,b): slope(M,at,g0,s0,s1,a,b,SOLAR,(.5,.5,.5),.12)
def bands(R,L,zs,mat,h=.16,o=.04): [R(-.02,L+.02,z,z+h,*mat,o) for z in zs]
def sgable(M,DT,at,g0,L,ez,rz,n,BR,CP,t=-.05,th=.35,fin=True):
    """stepped gable in front of a roof with its ridge square to the street"""
    P=lambda s,z,t_:P3(*at(s,t_),g0+z); dx=L/2/(n+.6); dz=(rz-ez)/n; pr=[(0,ez)]
    for i in range(n): pr+=[(i*dx,ez+(i+1)*dz),((i+1)*dx,ez+(i+1)*dz)]
    pts=pr+[(L-s,z) for s,z in pr[::-1]]; low=[(L,ez-.02),(0,ez-.02)]
    ring=[q for i,q in enumerate(pts+low) if i==0 or q!=(pts+low)[i-1]]
    for t_,r in((t,0),(t+th,1)): fan_poly(M,[P(s,z,t_) for s,z in ring[::-1]],BR,g0,r)
    for (s0,z0),(s1,z1) in zip(pts,pts[1:]):
        if abs(z0-z1)<.01: s1>s0+.02 and prism(M,DT,rect(at,s0-.04,s1+.04,t-.05,t+th+.05),g0+z0,g0+z0+.10,*CP,g0,under=True)
        else: fan(M,[P(s0,z0,t),P(s0,z0,t+th),P(s0,z1,t+th),P(s0,z1,t)],*BR,g0,True)
def skin(R,s0,s1,z0,z1,holes,mat,d=.03):
    """render over the brick, open at the windows: holes (left, right, foot, head)"""
    x=s0
    for a,c,f,h in sorted(holes): R(x,a,z0,z1,*mat,d); f>z0+.02 and R(a,c,z0,f,*mat,d); h<z1-.02 and R(a,c,h,z1,*mat,d); x=c
    R(x,s1,z0,z1,*mat,d)
def ops(t,e,**k):
    """openings in short: 'middle:width:kind', kinds g window, s shop window, d door, r garage, u window upstairs, v tall window upstairs, x second floor, o recess"""
    o=[]
    for q in t.split():
        c,wd,n=q.split(':'); c,wd=float(c),float(wd); u=min(1.5,e-4.15)
        o.append({'g':lambda:w(c,wd,.95,1.45,bars=1 if wd>.95 else 0,**k),'s':lambda:w(c,wd,.2,2.35,sill=0,bars=2 if wd>2 else 1,**k),'d':lambda:w(c,wd,.05,2.3,'door',color=k.get('door',(.06,.055,.05))),'r':lambda:w(c,wd,.05,2.25,'garage',color=k.get('gar',(.70,.70,.68))),'u':lambda:w(c,wd,3.85,u,bars=1 if wd>.95 else 0,**k),'v':lambda:w(c,wd,3.15,u+.7,sill=0,bars=1 if wd>.95 else 0,**k),'x':lambda:w(c,wd,6.55,1.4,bars=1,**k),'o':lambda:w(c,wd,.05,2.5,sill=0,bars=0,depth=1.6,**k)}[n]())
    return [(a,b,c,d,h,kd,{x:y for x,y in kk.items() if x not in('door','gar')}) for a,b,c,d,h,kd,kk in o]
def hz(F,e,rg,bk_,rear,BR,t,st=WTF,roof=DKT,door=(.06,.055,.05),gar=(.70,.70,.68),deco=None,rf=None,**kk):
    L=LEN[F]; rf=rf or ('t',(0,e),rg,bk_)
    return plain(F,L,[('m',(-1.5,L+4,-1.5,bk_[0] if bk_ else 60),rf,BR,ops(t,e,**st,door=door,gar=gar),{**dict(roof=roof,ov=.2),**kk})]+([('m',(-9,L+9,bk_[0],60),('flat',rear),BR,[],{})] if bk_ else []),deco)
LEN={}
def H(xl,zl,xr,zr): F=fr(xl,zl,xr,zr); LEN[F]=math.hypot(xr-xl,zr-zl); return F
RB=hb('9A5844'); RO=hb('A85A40'); BF=hb('C2B08F'); WPB=(PAINT,(.80,.80,.77)); GBB=hb('B5AA96')
def bench(M,p,d,tint=(.30,.20,.12),leg=(.40,.40,.39),L=1.8,back=True):
    """bench at map point p; d = direction of the seat (x,z)"""
    at=frame(*fr(p[0]-d[0]*L/2,p[1]-d[1]*L/2,p[0]+d[0]*L/2,p[1]+d[1]*L/2)); y=ground(*at(L/2,0)); g0=y; [bar(M,at(0,t),at(L,t),y+.42,y+.42,.12,.05,WOOD,tint,g0) for t in(-.2,-.05,.1)]
    if back: [bar(M,at(0,.22),at(L,.22),y+z,y+z,.05,.12,WOOD,tint,g0) for z in(.58,.76)]
    for s in(.25,L-.25): bar(M,at(s,-.22),at(s,.2),y,y,.1,.42,CONCRETE,leg,g0); back and post(M,at(s,.24),y,y+.88,.06,CONCRETE,leg,g0)
    return [at(0,0),at(L,0)]
def lamp(M,p,g0,h=5.2,arm=(1,0)):
    """burgundy lamp post with two shallow dishes"""
    y=ground(*p); C=li('5E3B40'); post(M,p,y-.1,y+.9,.20,PAINT,C,g0); post(M,p,y+.9,y+h,.10,PAINT,C,g0); a=lambda k:(p[0]+arm[0]*k,p[1]-arm[1]*k); bar(M,a(-.75),a(.75),y+h-.25,y+h-.25,.06,.06,PAINT,C,g0)
    for k in(-.75,.75):
        q=a(k); [fan(M,[P3(q[0]+.36*math.cos(i*math.pi/4),q[1]+.36*math.sin(i*math.pi/4),y+h-.10),P3(q[0]+.36*math.cos((i+1)*math.pi/4),q[1]+.36*math.sin((i+1)*math.pi/4),y+h-.10),P3(*q,y+h+.12)],PAINT,C,g0,True) for i in range(8)]; post(M,q,y+h-.28,y+h-.08,.20,PAINT,(.80,.78,.70),g0)
def pillar(M,p,h,g0,r=.06,tint=VIO): y=ground(*p); at=lambda s,t:(p[0]+s,p[1]+t); pot(M,at,0,0,r,h,tint,g0); post(M,p,y+h*.84,y+h*.88,r*2.3,PAINT,(.35,.33,.35),g0)
GLZ=dict(lit=.35,frame=(.030,.032,.036)); WO=(WOOD,(.27,.195,.135)); DGR=li('2C3035'); BLK=(.022,.024,.027); BKF=dict(frame=(.022,.024,.027),lit=.2); GYF=dict(frame=(.075,.080,.088),lit=.2); BRF=dict(frame=li('3B2E28'),lit=.2); GLB=(GLASS,(.3,.4,.3)); LST=(STONE,(.46,.445,.40)); BSC=(STONE,li('B8B6AE')); CPV=(CONCRETE,(.46,.42,.34))
def sub(F,s0,t0,s1,t1): return fr(*pos(F,s0,t0),*pos(F,s1,t1))
def up(ws,z0,z1,st,**k): return [op(c-a/2,c+a/2,z0,z1,bars=1 if a>.95 else 0,**{**st,**k}) for c,a in ws]          # row of windows: (middle, width)
def bow(M,DT,at,g0,c,wd,out,z0,z1,mat,n=6,frame=WHT,skirt=.35,head=.25,tr=.7,flat=None,gl=GLB):
    """window that bends outwards (n facets) or canted bay (flat = width of its front)"""
    p=[(c-wd/2+wd*i/n,-out*math.sin(math.pi*i/n)) for i in range(n+1)] if flat is None else [(c-wd/2,0),(c-flat/2,-out),(c+flat/2,-out),(c+wd/2,0)]
    for a,b in((z0-skirt,z0),(z1,z1+head)): prism(M,DT,orient(Polygon([at(*q) for q in p]+[at(c+wd/2,.05),at(c-wd/2,.05)])),g0+a,g0+b,*mat,g0,under=True)
    for a,b in zip(p,p[1:]):
        R,_,_=face(M,at(*a),at(*b),g0); L=math.dist(a,b); R(0,L,z0,z1,PAINT,frame,0); k=max(1,round(L/.75)); [(R(.05+i*(L-.05)/k,(i+1)*(L-.05)/k,z0+.06,z0+(z1-z0)*tr-.03,*gl,.015),R(.05+i*(L-.05)/k,(i+1)*(L-.05)/k,z0+(z1-z0)*tr+.03,z1-.06,*gl,.015)) for i in range(k)]
def dormer(M,DT,at,g0,s0,s1,t0,t1,z0,z1,mat,wins,st=BLK,top=(.10,.10,.105)):
    """box dormer with flat top; wins (left, right)"""
    block(M,at,s0,s1,t0,t1,z0,z1,*mat,g0); block(M,at,s0-.12,s1+.12,t0-.15,t1,z1,z1+.12,PAINT,top,g0); R,_,_=face(M,at(s0,t0),at(s1,t0),g0)
    for a,b in wins: R(a-s0-.05,b-s0+.05,z0+.15,z1-.15,PAINT,st,.02); m=(a+b)/2-s0; [R(x,y,z0+.21,z1-.21,*GLB,.035) for x,y in(((a-s0,m-.03),(m+.03,b-s0)) if b-a>1.3 else ((a-s0,b-s0),))]
def hip(M,at,g0,b,ez,rz,ov,rf,k=1.0):
    """hipped roof on a box, ridge along the longer side"""
    s0,s1,t0,t1=b; L,D=s1-s0,t1-t0; d=min(L,D)/2*k; m=(rz-ez)/(min(L,D)/2); z=ez-ov*m*.6; e=[(s0-ov,t0-ov),(s1+ov,t0-ov),(s1+ov,t1+ov),(s0-ov,t1+ov)]
    roofto(M,at,e,z,[(s0+d,(t0+t1)/2,rz),(s1-d,(t0+t1)/2,rz)] if L>D+.1 else [((s0+s1)/2,t0+d,rz),((s0+s1)/2,t1-d,rz)] if D>L+.1 else [((s0+s1)/2,(t0+t1)/2,rz)],*rf,g0); solidcap=prism; solidcap(M,M,rect(at,s0-ov,s1+ov,t0-ov,t1+ov),g0+z-.12,g0+z,PAINT,(.62,.61,.57),g0,under=True)
HP=dict(par=.0)
def sheets(R,L,z0,z1,step,mat,d=.02): [R(i*step,i*step+step*.45,z0,z1,*mat,d) for i in range(int(L/step))]
def tree_pit(M,at,s,t,g0,w=.9): paving(M,at,s-w,s+w,t-w,t+w,GRAVEL,(.09,.08,.07),g0,.04)
def hedge(M,DT,at,s0,s1,t0,t1,h,g0,seed=1): hedgebox(M,DT,at,s0,s1,t0,t1,h,(.045,.10,.03),g0,seed)
def boll(M,at,ps,g0,h=.8,c=(.24,.17,.11),lay=WOOD,w=.16,red=False):
    for s,t in ps:
        y=ground(*at(s,t)); post(M,at(s,t),y-.1,y+h,w,lay,c,g0); red and post(M,at(s,t),y+h-.22,y+h-.12,w+.02,PAINT,(.45,.03,.02),g0)
WPT_=pt('E9E7E0',PLASTER); BRS=hb('8C4F40'); RBR=hb('8A4B3D'); STL=(PAINT,(.35,.36,.37)); CTN=(PAINT,(.20,.075,.035)); BLR=(PAINT,(.022,.024,.027)); CNC=(CONCRETE,(.50,.495,.47)); WWB=pt('CBC6BB',PLASTER); GLR=(GLASS,(.45,.55,.60))
def V(M,at,g0): P=lambda s,t,z:P3(*at(s,t),g0+z); return lambda *p,m,both=True:fan(M,[P(*q) for q in p],*m,g0,both)
def balc(M,DT,at,g0,s0,s1,out,z,mat=CNC,rail_=GLR,h=1.0,th=.22,bar_=BLR):
    """balcony: slab, glass (or None: iron bars) and handrail"""
    prism(M,DT,rect(at,s0,s1,-out,0),g0+z-th,g0+z,*mat,g0,under=True); E=[((s0,-out),(s1,-out)),((s0,0),(s0,-out)),((s1,-out),(s1,0))]
    for a,b in E:
        A,B_=at(*a),at(*b); bar(M,A,B_,g0+z+h,g0+z+h,.05,.05,*bar_,g0)
        if rail_: bar(DT,A,B_,g0+z+.06,g0+z+.06,.03,h-.08,*rail_,g0)
        else: n=max(1,int(math.dist(a,b)/.14)); [post(DT,(A[0]+(B_[0]-A[0])*i/n,A[1]+(B_[1]-A[1])*i/n),g0+z,g0+z+h,.022,*bar_,g0) for i in range(n+1)]
def cube(M,DT,at,s0,s1,t0,t1,h,mat,g0,col=None,z=0): y=ground(*at((s0+s1)/2,(t0+t1)/2)); q=rect(at,s0,s1,t0,t1); prism(M,DT,q,y+z-(.15 if z==0 else 0),y+z+h,*mat,g0,under=z>0); col is not None and solid(col,q)
def planter(M,DT,at,s,t,g0,w_=1.2,h=.6,mat=CTN,col=None,seed=1,r=.5,bh=.9,tint=(.07,.15,.04)): cube(M,DT,at,s-w_/2,s+w_/2,t-w_/2,t+w_/2,h,mat,g0,col); bush(DT,at,s,t,h-.05,r,bh,tint,g0,seed)
def mast(M,p,h,g0,tint=(.05,.052,.055),d=(1,0),arm=1.2):
    """tall street lamp with one arm"""
    y=ground(*p); post(M,p,y-.1,y+h,.11,PAINT,tint,g0); q=(p[0]+d[0]*arm,p[1]-d[1]*arm); bar(M,p,q,y+h-.06,y+h+.05,.07,.07,PAINT,tint,g0); r=(p[0]+d[0]*(arm+.5),p[1]-d[1]*(arm+.5)); bar(M,q,r,y+h+.02,y+h+.04,.22,.07,PAINT,tint,g0)
# ================= Sint-Luciakerk, town hall, blocks round the church
CHU=fr(-1825.3,2472.0,-1810.8,2490.4)                      # s along the west front from the tower southwards, t eastwards along the nave
def church(g,M0,DT,g0,zb,col):
    """Sint-Luciakerk: brown-red brick, one wide tiled roof over nave and aisles, square tower with a slate onion on the north-west corner, transept with five stepped lancets, high choir with a round apse, two low sacristies"""
    M=Fine(M0,1.0,1.5); at=frame(*CHU); BR=hb('85513F'); SB=hb('A98F80'); CP=(STONE,(.42,.40,.36)); RT=(TILE,(.135,.105,.082)); SL=(SLATE,(.075,.082,.092)); GUT=(PAINT,(.10,.085,.075)); P=lambda s,t,z:P3(*at(s,t),g0+z)
    walls,fin,low=mason(M,DT,at,g0,zb,BR,(STONE,(.21,.17,.15)),CP); sl=lambda *p,m=RT:fan(M,[P(*q) for q in p],*m,g0,True); W_=lambda u,wd,a,b,**o:(u,wd,a,b,dict(depth=.28,**o)); cx=12.6; T=24.0; n0,n1=3.0,22.2; rz=14.2; ax,az,ez=6.6,6.3,4.0
    prof=lambda a,b:[((abs(q-a))/(b-a),z) for q,z in((n0,ez),(cx-ax,az),(cx,rz),(cx+ax,az),(n1,ez))]
    tri3=lambda c:[W_(c+d,.52,1.45,3.1) for d in(-.8,0,.8)]; by=[8.6,12.0,15.4,18.8]
    walls([(n0,.3),(n1,.3),(n1,T),(n0,T)],{None:ez,0:prof(n0,n1)},{0:[W_(cx-n0+d,1.0,4.6,b) for d,b in((-1.9,8.6),(0,10.0),(1.9,8.6))]+[(cx-n0,2.0,.3,3.6,dict(kind='door',color=(.10,.055,.030),rise=1.3,depth=.6))],3:[q for t in by for q in tri3(T-t)]},skip=(1,2))
    walls([(n0,.3),(n1,.3),(n1,T),(n0,T)],{None:ez},{1:[q for t in[4.8]+by for q in tri3(t-.3)]},skip=(0,2,3),mat=SB)
    for k in(-1,1):
        sl((cx+k*(n1-cx+.45),0,ez-.16),(cx+k*(n1-cx+.45),T,ez-.16),(cx+k*ax,T,az+.05),(cx+k*ax,0,az+.05)); sl((cx+k*ax,0,az+.05),(cx+k*ax,T+5,az+.05),(cx,T+5,rz+.05),(cx,0,rz+.05)); s=cx+k*(n1-cx+.48); bar(M,at(s,.2),at(s,T),g0+ez-.32,g0+ez-.32,.14,.16,*GUT,g0)
        for a,b in(((n1-cx+.3,ez-.05),(ax,az+.08)),((ax,az+.08),(0,rz+.08))): bar(M,at(cx+k*a[0],.18),at(cx+k*b[0],.18),g0+a[1],g0+b[1],.34,.14,*CP,g0)
    [fin(t,n1+.65,n1,2.4,3.3,.45) for t in(6.7,10.3,13.7,17.1,20.6)]; [fin(t,n0-.65,n0,2.4,3.3,.45) for t in(10.3,13.7,17.1,20.6)]
    f,Q,N=face(M,at(n0,.3),at(n1,.3),g0); u=cx-n0; [f(u-1.32,u-1.05,.3,2.5,*CP,.06),f(u+1.05,u+1.32,.3,2.5,*CP,.06)]
    for i in range(10): q=lambda i,o:(u+(1.0+o)*(i/5-1),2.3+(1.3+o)*(1-abs(i/5-1)**1.6)); fan(M,[Q(*p,.07) for p in(q(i,0),q(i+1,0),q(i+1,.28),q(i,.28))],*CP,g0,True)
    f(u-.02,u+.02,.32,3.1,PAINT,(.02,.012,.008),-.55); [prism(M,DT,rect(at,cx-1.9+.3*i,cx+1.9-.3*i,-1.0+.4*i,.3),zb,g0+.15*(i+1),*CP,g0) for i in(0,1)]
    # transept with chapel annexes on the west side
    t0,t1,tm=23.7,34.3,29.0; k=(rz-7.5)/(tm-t0); aw=[(-2.6,6.2),(-1.3,7.8),(0,9.4),(1.3,7.8),(2.6,6.2)]
    for o,sg in((-1.0,-1),(26.1,1)):
        i=n0 if sg<0 else n1; a,b=min(o,i),max(o,i); e=3 if sg<0 else 1; m=(t1-tm) if sg<0 else tm-t0
        walls([(a,t0),(b,t0),(b,t1),(a,t1)],{None:7.5,e:[(0,7.5),(.5,rz-.1),(1,7.5)]},{e:[W_(m+d*sg,.8,2.4,z) for d,z in aw]},skip=(1,) if sg<0 else (3,))
        for ta,q in((t0-.35,1),(t1+.35,-1)): sl((o+sg*.12,ta,7.5-.35*k+.05),(cx,ta,7.5-.35*k+.05),(cx,tm,rz+.05),(o+sg*.12,tm,rz+.05)); bar(M,at(o+sg*.05,ta),at(o+sg*.05,tm),g0+7.5-.35*k,g0+rz+.02,.34,.15,*CP,g0)
        walls([(a,21.0),(b,21.0),(b,t0),(a,t0)],{None:3.2,e:[(0,3.2 if sg>0 else 5.4),(1,5.4 if sg>0 else 3.2)]},{0:[W_((b-a)/2+d,.5,1.4,2.8) for d in(-.8,0,.8)]} if sg>0 else {0:[((b-a)/2,1.2,.2,2.8,dict(kind='door',color=(.09,.05,.03),rise=.9,depth=.35))]},skip=(2,1) if sg<0 else (2,3)); sl((a-.2 if sg<0 else a,20.75,3.1),(b if sg<0 else b+.2,20.75,3.1),(b if sg<0 else b+.2,t0,5.5),(a-.2 if sg<0 else a,t0,5.5))
    bar(M,at(-1,tm),at(26.1,tm),g0+rz,g0+rz,.28,.12,TILE,(.09,.07,.055),g0); bar(M,at(cx,.2),at(cx,tm),g0+rz,g0+rz,.28,.12,TILE,(.09,.07,.055),g0); chim(M,DT,at,g0,25.2,t1-.6,6,12.6,BR,.4)
    # choir and round apse
    c0,c1,ce=7.4,17.8,40.2; cz,ct=10.4,17.0; walls([(c0,t1-4),(c1,t1-4),(c1,ce),(c0,ce)],{None:cz,0:[(0,cz),(.5,ct),(1,cz)],2:[(0,cz),(.5,ct),(1,cz)]},{},base=5.0,skip=()); [sl((cx+k_*(5.2+.35),t1-4.1,cz-.4),(cx+k_*(5.2+.35),ce+.15,cz-.4),(cx,ce+.15,ct+.05),(cx,t1-4.1,ct+.05)) for k_ in(-1,1)]; bar(M,at(cx,t1-4),at(cx,ce),g0+ct,g0+ct,.28,.12,TILE,(.09,.07,.055),g0)
    ap=[(cx+4.5*math.cos(a),39.4+4.5*math.sin(a)) for a in np.linspace(0,math.pi,9)]; walls([*ap],6.2,{i:[W_(math.dist(ap[i],ap[i+1])/2,.7,2.6,5.2)] for i in(1,3,4,6)},skip=(8,)); e=[(cx+4.85*math.cos(a),39.4+4.85*math.sin(a)) for a in np.linspace(0,math.pi,9)]
    for a,b in zip(e,e[1:]): fan(M,[P(*a,6.05),P(*b,6.05),P(cx,ce-.05,9.6)],*RT,g0,True); bar(M,at(*a),at(*b),g0+5.92,g0+5.92,.12,.16,*GUT,g0)
    # sacristies
    for o,i,sg in((-4.6,c0,-1),(29.8,c1,1)):
        a,b=min(o,i),max(o,i); e=3 if sg<0 else 1; sw=dict(kind='win',arch=0,frame=(.62,.60,.54),bars=1,glass=GLASS,depth=.18)
        walls([(a,33.0),(b,33.0),(b,39.4),(a,39.4)],{None:4.0,e:[(0,4.0),(.5,7.4),(1,4.0)]},{e:[(3.2,1.3,1.2,2.8,sw)],2:[((b-a)*u,1.0,1.2,2.7,sw) for u in(.2,.45)] if sg<0 else [((b-a)*u,1.0,1.2,2.7,sw) for u in(.55,.8)],0:[(1.6 if sg<0 else b-a-1.6,.95,.2,2.35,dict(kind='door',arch=0,color=(.09,.05,.03)))]},skip=(1,) if sg<0 else (3,)); [sl((o+sg*.2,ta,3.75),(i,ta,3.75),(i,36.2,7.45),(o+sg*.2,36.2,7.45)) for ta in(32.75,39.65)]
    # tower
    H=24.3; lv=dict(kind='louv',color=(.055,.058,.065),rise=.55,depth=.3); TW=[(0,0),(6.1,0),(6.1,6.2),(0,6.2)]; bf=[(3.05+d,.85,17.6,z,lv) for d,z in((-1.35,21.6),(0,22.3),(1.35,21.6))]; walls(TW,H,{i:bf for i in range(4)} | {0:bf+[W_(3.05,.7,4.6,8.0)],3:bf+[W_(3.05,.6,4.6,7.6)]}); cap(M,rect(at,0,6.1,0,6.2),g0+H,*CP,g0)
    for i in range(4): f=face(M,at(*TW[i]),at(*TW[(i+1)%4]),g0)[0]; [f(-o,6.15+o,z,z+h,*CP,o) for z,h,o in((16.6,.18,.05),(H-.25,.25,.14))]
    c=(3.05,3.1); r8=lambda r,z:[P(c[0]+r*math.cos(math.pi/8+i*math.pi/4),c[1]+r*math.sin(math.pi/8+i*math.pi/4),z) for i in range(8)]; R_=[(2.75,H),(3.0,H+.7),(2.75,H+1.5),(1.9,H+2.5),(1.0,H+3.3),(.72,H+3.9),(.95,H+4.5),(.62,H+5.4),(.05,H+7.4)]
    for (a,x),(b,y) in zip(R_,R_[1:]): A,B_=r8(a,x),r8(b,y); [fan(M,[A[i],A[(i+1)%8],B_[(i+1)%8],B_[i]],*SL,g0,True) for i in range(8)]
    p=at(*c); post(M,p,g0+H+7.2,g0+H+9.0,.07,*IRON,g0); bar(M,at(c[0]-.4,c[1]),at(c[0]+.4,c[1]),g0+H+8.3,g0+H+8.3,.06,.07,*IRON,g0); solid(col,g); return 1
IRON=(PAINT,(.035,.035,.04))
def lawn(M,DT,col):
    """west of the church: yews along the south side, bus shelter, benches, corten posts, flag-less masts"""
    at=frame(*CHU); g0=ground(*at(12,-6)); [bush(DT,at,24.6,t,0,.55,2.3,(.035,.075,.03),g0,int(t*3),True) for t in(3,7.5,12,16.5)]
    F=frame(*fr(-1846.0,2508.5,-1841.8,2511.9)); y=ground(*F(2.7,.8)); [post(M,F(s,t),y-.1,y+2.5,.09,*STL,g0) for s in(.1,5.3) for t in(.1,1.6)]; prism(M,DT,rect(F,-.1,5.5,-.2,1.8),y+2.5,y+2.66,*STL,g0,under=True); bar(M,F(-.1,-.22),F(5.5,-.22),y+2.46,y+2.46,.04,.24,PAINT,(.70,.55,.03),g0); bar(M,F(.1,1.6),F(5.3,1.6),y+.2,y+.2,.04,2.2,*GLR,g0); [bar(M,F(s,.3),F(s,1.6),y+.2,y+.2,.04,2.2,*GLR,g0) for s in(.1,5.3)]; bar(M,F(1.0,1.2),F(4.4,1.2),y+.42,y+.42,.36,.06,WOOD,(.30,.20,.12),g0); solid(col,[F(.1,1.6),F(5.3,1.6)]); solid(col,[F(.1,1.6),F(.1,.3)]); solid(col,[F(5.3,1.6),F(5.3,.3)])
    for s,t,d in((4,-14,(.62,.79)),(16,-17,(.62,.79)),(20,-8,(.79,-.62))): solid(col,bench(M,pos(CHU,s,t),d))
    for s,t in((-1,-24),(1.2,-24),(-1,-20),(1.2,-20)): p=at(s,t); y=ground(*p); post(M,p,y-.1,y+1.15,.16,*CTN,g0); solid(col,rect(at,s-.1,s+.1,t-.1,t+.1))
HAL=H(-1845.3,2447.7,-1832.2,2437.3)                                      # town hall, seen from the Kerkplein
def _hal(M,DT,at,g0,R,Q,col):
    SV=(PAINT,(.80,.80,.77)); v=V(M,at,g0); SL=(SLATE,(.15,.158,.172)); hip(M,at,g0,(0,16.7,0,12.4),4.7,10.2,.45,SL)
    for s in(1.7,4.6,7.5): dormer(M,DT,at,g0,s-.6,s+.6,.9,3.4,5.6,6.9,SV,[(s-.42,s+.42)],WHT,(.30,.31,.33)); slope(M,at,g0,s-.72,s,(.75,6.95),(3.0,7.5),*SL); slope(M,at,g0,s+.72,s,(.75,6.95),(3.0,7.5),*SL)
    chim(M,DT,at,g0,8.8,6.2,8,11.4,hb('B07766'),.5); bl=[(1.7,1.2),(4.6,1.2),(7.5,1.2)]; blinds(R,[(c-.6,c+.6,1.0,2.7) for c,_ in bl],(.80,.80,.77),.48); R(0,16.7,-.2,.5,STONE,(.33,.33,.32),.03)
    prism(M,DT,rect(at,10.3,15.6,-1.0,.2),zb_(g0),g0+6.7,*hb('B07766'),g0,SL); roofto(M,at,[(10.0,-1.3),(15.9,-1.3),(15.9,3.6),(10.0,3.6)],6.7,[(12.95,1.2,9.0)],*SL,g0); r=face(M,at(10.3,-1.0),at(15.6,-1.0),g0)[0]
    r(1.75,3.55,3.75,6.2,*SV,.04); r(1.85,2.6,3.85,6.1,*GLB,.06); r(2.7,3.45,3.85,6.1,*GLB,.06); r(1.55,3.75,.3,3.1,STONE,(.60,.58,.52),.06); r(1.95,3.35,.3,2.65,PAINT,(.05,.075,.06),.08); [r(a,a+.55,1.1,2.6,*SV,.04) or r(a+.07,a+.48,1.17,2.53,*GLB,.06) for a in(.45,4.3)]
    F=lambda s,t:at(s,t-1.0); balc(M,DT,F,g0,11.4,14.5,.9,3.5,rail_=None); [prism(M,DT,rect(at,11.5-.0,14.4,-2.4-.35*(1-i),-1.0),g0-.3,g0+.15*(i+1),*CNC,g0) for i in(0,1)]
    [cube(M,DT,at,s-.5,s+.5,-3.2,-2.4,1.0,(PAINT,(.60,.61,.60)),g0,col) for s in(16.2,)]
    for s in(3.0,5.5,8.0): p=at(s,-7.0); y=ground(*p); post(M,p,y-.1,y+7.5,.09,PAINT,(.72,.72,.70),g0); solid(col,rect(at,s-.1,s+.1,-7.1,-6.9))
zb_=lambda g0:g0-.4
hal=plain(HAL,16.7,[('m',(-.4,17.4,-2,12.6),('flat',4.7),hb('B07766'),[w(c,1.2,1.0,1.7,bars=1,rails=(1.2,),**WTF) for c in(1.7,4.6,7.5)]+[('s-',t,1.1,1.0,2.7,'win',dict(bars=1,**WTF)) for t in(3,6.5,10)]+[('s+',t,1.1,1.0,2.7,'win',dict(bars=1,**WTF)) for t in(3,6.5)],dict(par=.0)),('m',(-20,18,12.6,40),('flat',4.1),hb('B07766'),[],{}),('m',(-20,-.4,-5,12.6),('flat',4.1),hb('B07766'),[],{})],_hal)
BIB=H(-1869.2,2481.9,-1843.3,2461.4)                                      # library block on the corner Dorpsstraat - Kerkplein
def _bib(M,DT,at,g0,R,Q,col):
    [R(0,33,z,z+.28,*CNC,.05) for z in(3.35,6.45)]; [R(a,b,0,3.35,*CNC,.04) for a,b in((-.1,.3),(9.6,10.0),(19.6,20.0),(32.6,33.0))]
    for c in(2.4,6.2,11.4,15.2,19.4,23.2): [R(c-1.05,c+1.05,z,z+1.0,PAINT,(.045,.047,.05),.07) if 0 else R(c-1.05,c+1.05,z,z+.95,*GLR,.10) for z in(3.75,6.85)]
    balc(M,DT,at,g0,26.4,32.6,1.6,3.6); balc(M,DT,at,g0,26.4,32.6,1.6,6.7)
    for s,t in((-1.2,1.0),(-2.8,3.2)): post(M,at(s,t),g0-.1,g0+3.3,.34,*BLR,g0); solid(col,rect(at,s-.2,s+.2,t-.2,t+.2))
    block(M,at,1.5,31.5,3.0,14.0,9.7,12.4,PAINT,(.60,.60,.58),g0); r=face(M,at(1.5,3.0),at(31.5,3.0),g0)[0]; [r(i*3.3+.6,i*3.3+3.0,9.9,12.0,*GLB,.03) for i in range(9)]; prism(M,DT,rect(at,1.0,32,2.5,14.5),g0+12.4,g0+12.6,PAINT,(.16,.16,.165),g0,under=True)
_bw=[1.7,3.1,5.5,6.9,10.7,12.1,14.5,15.9,18.7,20.1,22.5,23.9]
bib=plain(BIB,33.1,[('m',(0,34,-1,30),('flat',9.6),RBR,[op(a,b,.1,3.1,sill=0,bars=3,**DKF) for a,b in((.5,4.8),(5.1,9.4),(10.2,14.6),(15,19.4),(20.2,25.4))]+[op(26.4,27.6,.05,2.5,'door',color=(.04,.042,.045)),op(28.2,32.3,.1,3.1,sill=0,bars=2,**DKF)]+[w(c,.95,z,2.35,sill=0,**DKF) for c in _bw for z in(3.75,6.85)]+[op(27,32,z,z+2.35,sill=0,bars=3,**DKF) for z in(3.75,6.85)],{}),('m',(-6,0,-1,30),('flat',9.6),RBR,[('s-',t,w_,z,z+2.35,'win',dict(sill=0,bars=1,**DKF)) for t,w_ in((8,2.0),(12.5,2.0),(17,2.0),(21.5,2.0)) for z in(.3,3.75,6.85)],dict())],_bib)
KPL=fr(-1833.0,2432.2,-1825.5,2441.9)
def kpl(g,M0,DT,g0,zb,col):
    """new block east of the town hall: horizontal red brick, three storeys, large dark windows"""
    F=H(-1825.5,2441.9,-1804.1,2426.6); L=LEN[F]; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,F,L)
    m((-3,L+4,-4,45),('flat',9.6),RBR,[op(a,b_,z,z+2.0,sill=0,bars=2,**DKF) for a,b_ in((1.2,4.6),(6.2,9.6),(16.2,19.6),(21.2,24.8)) for z in(.5,3.8,6.9)]+[op(11.6,13.6,.05,2.6,'door',color=(.04,.042,.045),light=1),op(11.2,14.4,3.8,8.9,sill=0,bars=1,rails=(1.6,3.2),**DKF)]+[(sd,t,2.4,z,z+1.8,'win',dict(bars=1,**DKF)) for sd in('s-','s+') for t in(5,10,15) for z in(.7,3.9,7.0)])
    [R(0,L,z,z+.22,*CNC,.04) for z in(3.35,6.45,9.4)]; [balc(M,DT,at,g0,20.8,25.2,1.3,z) for z in(3.7,6.8)]; solid(col,g); return 1
KLA=fr(-1746.18,2479.75,-1775.10,2502.41); KLB=H(-1775.10,2502.41,-1746.18,2479.75)
KLN=H(-1784.6,2491.2,-1784.5,2491.1) if 0 else None
def kerkblok(g,M0,DT,g0,zb,col):
    """apartment block opposite the church, red-brown brick, triple narrow windows, balconies"""
    F=H(-1775.1,2502.4,-1746.2,2479.8); L=LEN[F]; F=((lambda a,b:fr(*a,*b))(pos(fr(-1746.18,2479.75,-1775.10,2502.41),36.75,0),pos(fr(-1746.18,2479.75,-1775.10,2502.41),0,0))); g_=fr(-1746.18,2479.75,-1775.10,2502.41); LL=36.75
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,g_,LL); tr3=lambda c,z:[w(c+d,.6,z,1.75,**dict(frame=(.62,.60,.54),lit=.2)) for d in(-.75,0,.75)]
    m((-1,38,-1,18),('flat',9.3),RBR,[q for c in(3.4,9.6,21.6,27.0,33.4) for z in(.8,3.9,6.9) for q in tr3(c,z)]+[op(14.6,16.4,.05,2.5,'door',color=(.05,.045,.04),light=1),op(14.4,16.6,3.6,8.6,sill=0,bars=1,rails=(1.5,3.0),**DKF)]+[('t+',c,2.4,z,z+2.1,'win',dict(sill=0,bars=1,**DKF)) for c in(4,10,16,22,28,34) for z in(.3,3.5,6.6)]+[(sd,t,1.0,z,z+1.6,'win',dict(**DKF)) for sd in('s-','s+') for t in(4,8.5,13) for z in(.9,3.9,6.9)])
    [balc(M,DT,at,g0,a,a+3.4,1.2,z,rail_=None) for a in(7.9,25.3) for z in(3.55,6.6)]; R(0,LL,9.05,9.35,*CNC,.05); solid(col,g); return 1
# ================= the new village square
APO=H(-1838.53,2543.01,-1848.54,2531.42)                                  # pharmacy, corner building at the Dorpsstraat
SLA=(WOOD,(.20,.125,.080))
def apo(g,M0,DT,g0,zb,col):
    """pharmacy: two storeys of mottled red-brown brick floating over a ground floor of glass, pale concrete and upright brown timber slats"""
    L=LEN[APO]; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,APO,L); W_=dict(sill=0,**DKF); GF=dict(sill=0,bars=0,lit=.6,frame=(.03,.032,.036))
    up_=[op(.35,4.6,3.95,5.55,bars=2,**W_),w(9.6,1.1,4.15,1.2,**W_),w(9.6,1.1,7.0,1.2,**W_),op(1.4,6.4,7.05,7.95,bars=3,**W_),w(13.4,1.0,4.0,2.0,**W_)]
    m((-1,L+1,-1,40),('flat',9.4),RBR,up_+[('s-',t,2.6,z,z+2.1,'win',dict(sill=0,bars=1,depth=1.4,**DKF)) for t in(3.4,8.0,13.0) for z in(3.75,6.75)]+[('s+',t,.8,z,z+2.0,'win',W_) for t in(3,5) for z in(3.9,6.9)]+[('s+',t,.9,z,z+.9,'win',W_) for t in(12,16) for z in(4.4,7.4)],low=3.35)
    q=orient(g.buffer(-.02)); cap(M,q,g0+3.35,PAINT,(.50,.49,.46),g0,False)
    m((.35,L-.35,.35,40),('flat',3.36),CNC,[op(.6,2.4,.05,3.0,**GF),op(4.5,6.3,.05,3.0,**GF),op(6.45,8.25,.05,3.0,**GF),op(8.4,10.0,.05,3.0,**GF),op(10.9,11.9,.05,2.6,'door',color=(.60,.61,.60),light=1),('s-',2.6,3.6,.05,3.0,'win',dict(GF,bars=2)),('s-',7.4,4.2,.05,3.0,'win',dict(GF,bars=2)),('s-',13,4,.05,2.7,'garage',dict(color=(.10,.075,.055))),('s+',3,3.4,.05,3.0,'win',dict(GF,bars=1))],par=.0)
    f=face(M,at(.35,.35),at(L-.35,.35),g0)[0]; [f(2.2+i*.13,2.26+i*.13,.05,3.3,*SLA,.09) for i in range(15)]; f(12.6,14.2,.6,2.7,PAINT,(.60,.24,.05),.05); x,y=11.45,2.95; f(x-.28,x+.28,y-.09,y+.09,PAINT,(.03,.42,.12),.35); f(x-.09,x+.09,y-.28,y+.28,PAINT,(.03,.42,.12),.36)
    g_=face(M,at(.35,20),at(.35,.35),g0)[0]; [g_(8.9+i*.14,8.96+i*.14,.05,3.3,*SLA,.09) for i in range(20)]
    for t in(3.4,8.0,13.0):
        for z in(3.75,6.75): A,B=at(-.05,t+1.4),at(-.05,t-1.4); bar(DT,A,B,g0+z+.05,g0+z+.05,.03,.9,*GLR,g0); bar(M,A,B,g0+z+1,g0+z+1,.05,.05,*STL,g0)
    solid(col,g); return 1
WIT=pt('D2CEC4',PLASTER); WCP=(STONE,(.60,.59,.55))
def french(R,ws,zs,h=.95): [[R(c-a/2+i*.12,c-a/2+i*.12+.022,z,z+h,*BLR,.09) for i in range(int(a/.12)+1)]+[R(c-a/2,c+a/2,z+h,z+h+.05,*BLR,.09)] for c,a in ws for z in zs]
DYK=H(-1886.06,2538.70,-1899.86,2522.68)                                  # white block on the south-west side of the square
def _dyk(M,DT,at,g0,R,Q,col):
    [R(0,21.2,z,z+.3,*WCP,o) for z,o in((3.35,.10),(9.35,.18))]; french(R,[(c,1.15) for c in(1.8,4.7,7.6,10.6,13.6,16.5,19.4)],(3.75,6.6)); block(M,at,2.5,18.5,2.8,24,9.7,12.4,PAINT,(.62,.62,.60),g0); r=face(M,at(2.5,2.8),at(18.5,2.8),g0)[0]; [r(.7+i*3.1,3.2+i*3.1,9.95,12.0,*GLB,.03) for i in range(5)]; prism(M,DT,rect(at,2.1,18.9,2.3,24.4),g0+12.4,g0+12.58,*WCP,g0,under=True); [balc(M,DT,lambda s,t:at(.02-t,14-s),g0,0,3,1.2,z,CTN) for z in(3.7,6.6)] if 0 else 0
dyk=plain(DYK,21.2,[('m',(-1,22,-1,40),('flat',9.65),WIT,[w(c,1.15,z,2.2,sill=0,**DKF) for c in(1.8,4.7,7.6,10.6,13.6,16.5,19.4) for z in(3.75,6.6)]+[op(a,b,.1,3.0,sill=0,bars=2,**DKF) for a,b in((.8,4.6),(5.4,9.0),(12.4,16.0),(16.8,20.4))]+[op(9.9,11.4,.05,2.6,'door',color=(.05,.052,.055),light=1)]+[('t+',c,1.8,z,z+2.2,'win',dict(sill=0,**DKF)) for c in(4,10,16) for z in(.3,3.75,6.6)],{})],_dyk)
WBL=H(-1885.5,2588.8,-1860.6,2566.8)                                      # white block along the Baalsesteenweg, newer than the building register
def witblok(M,DT,col):
    at=frame(*WBL); L=LEN[WBL]; g0=ground(*at(L/2,-1)); zb=g0-.6; q=orient(Polygon([at(*p) for p in((0,0),(L,0),(L,24),(17,24),(17,14.5),(0,14.5))])); M_=Fine(M,1.0,1.3); R=face(M_,at(0,0),at(L,0),g0)[0]; cs=[1.9+i*2.94 for i in range(11)]
    mass(q,M_,DT,g0,zb,WBL,(-1,L+1,-1,15),('flat',9.65),WIT,[w(c,1.2,z,2.2,sill=0,**DKF) for c in cs for z in(3.75,6.6)]+[op(a,a+4.4,.1,3.0,sill=0,bars=2,**DKF) for a in(1,6.4,12.2,17.8,23.4)]+[op(29,30.4,.05,2.6,'door',color=(.05,.052,.055),light=1)]+[('s-',t,1.2,z,z+2.0,'win',dict(sill=0,**DKF)) for t in(4,9) for z in(3.75,6.6)],roof=FLAT_D)
    mass(q,M_,DT,g0,zb,WBL,(16.9,L+1,14.5,25),('flat',9.65),WIT,[],roof=FLAT_D); r=face(M_,at(L,0),at(L,24),g0)[0]
    for t in(3,7,11,15,19): [(r(t-.65,t+.65,z,z+2.2,PAINT,(.03,.032,.036),.02),r(t-.58,t+.58,z+.07,z+2.13,*GLB,.035)) for z in(.6,3.75,6.6)]
    [R(0,L,z,z+.3,*WCP,o) for z,o in((3.35,.10),(9.35,.18))]; french(R,[(c,1.2) for c in cs],(3.75,6.6)); block(M_,at,4,L-3,2.8,12.5,9.7,12.3,PAINT,(.62,.62,.60),g0); p=face(M_,at(4,2.8),at(L-3,2.8),g0)[0]; [p(.6+i*3,3.0+i*3,9.95,12.0,*GLB,.03) for i in range(8)]; prism(M_,DT,rect(at,3.6,L-2.6,2.3,13),g0+12.3,g0+12.48,*WCP,g0,under=True)
    solid(col,rect(at,1,27,-3.2,-2.0)); solid(col,q)
ARG=H(-1908.3,2512.8,-1881.2,2489.1)                                      # north-west side of the square: bank on the ground floor
def _arg(M,DT,at,g0,R,Q,col):
    L=LEN[ARG]; block(M,at,1.2,L-1.2,2.4,8.6,9.6,12.3,PAINT,(.66,.66,.64),g0); r=face(M,at(1.2,2.4),at(L-1.2,2.4),g0)[0]; [r(.8+i*3.3,3.4+i*3.3,9.8,11.9,*GLB,.03) for i in range(10)]; prism(M,DT,rect(at,.8,L-.8,1.9,9.0),g0+12.3,g0+12.48,PAINT,(.70,.70,.68),g0,under=True)
    [balc(M,DT,at,g0,a,a+4.6,1.5,z,(PAINT,(.70,.70,.68))) for a in(3.0,14.5,26.0) for z in(3.6,6.65)]; R(0,L,3.05,3.4,PAINT,(.70,.70,.68),.06); [R(a,a+.35,0,3.05,*CNC,.05) for a in(0,8.8,17.8,26.8,35.5)]
arg=plain(ARG,36,[('m',(0,37,-2,14),('flat',9.5),RBR,[op(a,a+3.8,.1,2.95,sill=0,bars=2,lit=.5,frame=(.03,.032,.036)) for a in(.6,4.8,9.4,18.4,22.6,27.4,31.4)]+[op(14.2,16.6,.05,2.9,'door',color=(.05,.055,.06),light=1)]+[op(a+.4,a+4.2,z,z+2.3,sill=0,bars=2,**DKF) for a in(3.0,14.5,26.0) for z in(3.7,6.7)]+[w(c,1.2,z,2.0,sill=0,**DKF) for c in(1.4,9.6,12.6,21.0,24.0,32.6,34.6) for z in(3.85,6.85)]+[('s+',t,1.4,z,z+2.0,'win',dict(sill=0,**DKF)) for t in(3,6.5) for z in(.6,3.85,6.85)],{}),('m',(-60,0,-40,16),('flat',9.5),WIT,[('t-',c,1.4,z,z+2.0,'win',dict(sill=0,**DKF)) for c in range(-34,0,4) for z in(3.75,6.6)]+[('t+',c,1.6,z,z+2.0,'win',dict(sill=0,**DKF)) for c in range(-34,0,4) for z in(.8,3.75,6.6)],{})],_arg)
def slab(h=3.4,mat=(PAINT,(.62,.62,.60)),th=.18):
    """flat canopy or gallery against a building"""
    def f(g,M0,DT,g0,zb,col): prism(M0,DT,orient(g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area)),g0+h,g0+h+th,*mat,g0,under=True); return 1
    return f
SQ=fr(-1892.5,2517.4,-1885.8,2524.8)
def square(M,DT,col):
    """grey pavers with carpets in rust, yellow and dark stripes, white seat blocks, corten planters with small trees, slim light bollards, rust-brown posts along the kerb"""
    at=frame(*SQ); g0=ground(*at(14,8)); D_,P_,S_,B_=(.165,.140,.128),(.30,.165,.13),(.36,.285,.18),(.24,.165,.125)
    for a,b,c,d,k in((0,10.5,0,2.1,D_),(0,11,2.1,4.2,P_),(0,9,4.2,6.2,B_),(-1.8,.2,6.2,10,D_),(-1.8,.2,10,15.2,P_),(.2,5,7,13,S_),(.2,5,13,15.2,D_),(5,8,12.6,14.8,P_),(8,13,12.6,14.6,P_),(9,15,5.8,8.2,D_),(11.5,18.3,13,15.2,P_),(18.3,21.5,4.5,15.2,S_),(21.5,23.8,4.5,15.2,P_),(23.8,27,4.5,13,D_),(13,25,15.2,17.9,B_),(12,24.5,17.9,20.5,S_),(11,24,20.5,23,D_),(12.5,24,23,25.2,P_),(15,24.5,25.2,27.4,D_)): paving(M,at,a,b,c,d,CONCRETE,k,g0,.035)
    q=rect(at,6.6,18.0,8.4,12.4); y=ground(*at(12,10)); prism(M,DT,q,y-.1,y+.42,PAINT,(.66,.66,.63),g0); solid(col,q)
    for x,z in((-1876.6,2514.5),(-1872.5,2519.6),(-1881.4,2518.2),(-1876.9,2523.6)): solid(col,bench(M,(x,z),(.74,-.67),back=False))
    for j,(x,z) in enumerate(((-1879.9,2510.8),(-1875,2511.7),(-1883.7,2514.1),(-1884.1,2518.4),(-1877.7,2526.6),(-1873,2527),(-1869.2,2523.6),(-1868.6,2518.8))): F=frame(*fr(x,z,x+.67,z+.74)); planter(M,DT,F,0,0,g0,1.1,.75,CTN,col,j,.5,.6,(.06,.13,.035))
    F=frame(*fr(-1857.7,2515.6,-1869.7,2498.1))
    for i in range(15): p=F(i*1.45,0); y=ground(*p); post(M,p,y-.1,y+.9,.12,*CTN,g0); solid(col,[p,(p[0]+.1,p[1])])
    for x,z in((-1890,2511),(-1886,2503),(-1876,2499.5),(-1861.5,2508),(-1858,2526),(-1866,2533),(-1875,2536.5)): p=W2(x,z); y=ground(*p); post(M,p,y-.1,y+1.0,.12,PAINT,(.45,.46,.47),g0); post(M,p,y+.82,y+.95,.125,PAINT,(.85,.82,.70),g0); solid(col,[p,(p[0]+.1,p[1])])
    F=frame(*fr(-1836.2,2541.6,-1846.6,2529.6))
    for i in range(12): p=F(i*1.35,-1.2); y=ground(*p); post(M,p,y-.1,y+.9,.12,*CTN,g0); solid(col,[p,(p[0]+.1,p[1])])
    for x,z,d in((-1849.6,2512.0,(.6,.8)),(-1862.4,2494.6,(-.8,.6)),(-1837.0,2523.2,(-.6,-.8)),(-1877.4,2476.7,(-.8,.6))): p=W2(x,z); mast(M,p,8,g0,(.03,.032,.035),d); solid(col,[p,(p[0]+.12,p[1])])
# ================= Dorpsstraat, Kerkstraat and Baalsesteenweg round the square
MAR=H(-1809.38,2519.06,-1827.78,2533.59)                                  # restaurant St. Mary, front to the church side
def _mar(M,DT,at,g0,R,Q,col):
    hip(M,at,g0,(6.2,23.4,0,8.6),6.1,9.4,.5,(TILE,(.17,.088,.060))); block(M,at,5.8,23.8,-.45,-.05,5.75,6.05,PAINT,(.72,.72,.69),g0); [R(6.3,23.3,z,z+.10,STONE,(.38,.37,.34),.05) for z in(.98,3.88)]; slope(M,at,g0,-.2,6.2,(-.35,2.7),(4.2,4.6),TILE,(.13,.060,.045)); R(1.0,4.6,2.0,2.5,PAINT,(.05,.13,.07),.05)
    dormer(M,DT,at,g0,13.2,15.6,1.2,4,6.9,8.2,(PAINT,(.72,.72,.69)),[(13.5,15.3)],WHT); blade(M,at,22.9,3.4,5.4,.7,(.74,.74,.71),g0); R(21.7,22.3,2.7,3.5,PAINT,(.05,.045,.04),.02); R(21.9,22.1,2.8,3.25,PAINT,(.55,.58,.62),.05); [seats(M,at,s,-2.2,g0) for s in(9,12,15)]; [solid(col,rect(at,s-.9,s+.9,-2.6,-1.8)) for s in(9,12,15)]
mar=plain(MAR,23.4,[('m',(6.2,24,-1,30),('flat',6.1),hb('6E5A4E'),[w(c,1.5,z,1.6,**WSH) for c in(8.0,11.4,14.8) for z in(1.05,3.95)]+[w(21,1.5,z,1.6,**WSH) for z in(1.05,3.95)]+[op(17.2,18.5,.05,2.4,'door',color=(.16,.09,.05),light=1)]+[('s+',t,1.3,z,z+1.5,'win',WSH) for t in(3,6) for z in(1.05,3.95)],dict(par=.0)),('m',(-3,6.2,-1,30),('flat',2.75),hb('6E5A4E'),[w(c,.6,1.2,.7,**WTF) for c in(1.4,2.8,4.2)],dict(par=.0))],_mar)
OXF=H(-1796.56,2508.86,-1802.02,2513.25)                                  # charity shop in the Kerkstraat
def _oxf(M,DT,at,g0,R,Q,col):
    prism(M,DT,rect(at,-.5,7.4,-1.0,13.4),g0+5.85,g0+6.12,WOOD,(.24,.15,.09),g0,FLAT_D,under=True); R(3.1,6.6,2.55,3.2,PAINT,(.04,.24,.10),.06); [R(1.0+i*.12,1.03+i*.12,.1,2.3,*IRON,.03) for i in range(14)]; R(.05,.6,4.0,5.3,LOUVRE,(.45,.40,.34),.04); block(M,at,-.7,0,-.25,.1,-.2,2.0,*hb('7D5A48'),g0)
oxf=plain(OXF,7.0,[('m',(-1,7.4,-1,14),('flat',5.9),pt('CDC8BD',PLASTER),[w(1.5,1.3,3.9,1.45,bars=1,**WTF),op(3.0,6.7,3.9,5.35,bars=3,**WTF),op(.95,2.45,.05,2.35,'door',color=(.05,.04,.035)),op(3.1,6.6,.25,2.45,sill=0,bars=2,**DKF),('s-',4,1.2,1.2,2.4,'win',WTF),('s-',9,1.2,3.9,5.1,'win',WTF)],dict(par=.0)),('m',(7.0,14,-1,14),('flat',3.4),pt('CDC8BD',PLASTER),[op(7.3,9.8,.05,2.7,'garage',color=(.05,.05,.052),depth=3.0)],{}),('m',(-30,14,14,60),('flat',3.3),hb('8F5B47'),[],{})],_oxf)
def carport(g,M0,DT,g0,zb,col): M=Fine(M0,1.0,1.3); mass(g,M,DT,g0,zb,OXF,(6.9,14,-1,20),('flat',3.4),pt('CDC8BD',PLASTER),[op(7.4,9.8,.05,2.7,'garage',color=(.05,.05,.052),depth=2.6)],roof=FLAT_D); solid(col,g); return 1
PAZ=H(-1761.73,2535.28,-1769.97,2541.22)                                  # parish hall at the end of the car park
def _paz(M,DT,at,g0,R,Q,col): R(3.2,7.0,3.6,4.5,PAINT,(.045,.05,.055),.05); [(slope(M,at,g0,a,5.1,(-.12,ez),(-.12,rz),*GRT),0) for a,ez,rz in()]; R(-.1,10.3,-.2,.5,PAINT,(.35,.35,.35),.03); [boll(M,at,[(s,-2.4) for s in(-1,2,8,11)],g0,.8,(.35,.35,.34),PAINT)]
paz=plain(PAZ,10.2,[('m',(-1,11,-1,42),('s',(0,5.0),(5.1,8.3),(10.2,5.0)),pt('E6E4DD',PLASTER),[op(4.0,6.2,.05,2.5,'door',color=(.78,.78,.75)),w(1.8,1.2,1.1,1.5,bars=1,**WTF),w(8.4,1.2,1.1,1.5,bars=1,**WTF)]+[('s+',t,1.6,1.4,3.4,'win',dict(bars=1,**WTF)) for t in(6,11,16,21)],dict(roof=GRT,ov=.25)),('m',(-20,-1,-10,42),('flat',3.4),pt('DAD7CE',PLASTER),[],{}),('m',(11,30,-6,42),('flat',3.4),pt('DAD7CE',PLASTER),[],{})],_paz)
TUR=sub(fr(-1901.62,2597.91,-1893.54,2590.72),-.4,-3.27,14.9,-3.27); LEN[TUR]=15.3
def turf(g,M0,DT,g0,zb,col):
    """café under two overhanging storeys of long grey brick: loggias on the left, ribbon windows on the right, terrace behind glass screens"""
    L=15.3; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,TUR,L); BR=hb('8B8278'); RU=li('6E4632'); GF=dict(sill=0,lit=.6,frame=(.03,.032,.036))
    m((-2,17,-1,20),('flat',3.32),BR,[op(3.6,7.2,.05,2.9,bars=2,**GF),op(7.4,10.8,.05,2.9,bars=2,**GF),op(12.2,13.6,.05,2.6,'door',color=RU)],par=.0)
    b((0,14.9,0,14.8),('flat',9.7),BR,[op(.8,5.6,z,z+2.3,sill=0,bars=2,depth=1.5,**DKF) for z in(3.75,6.75)]+[op(a,a+3.3,z,z+1.5,sill=0,bars=2,**DKF) for a in(6.9,11.2) for z in(4.2,7.2)]+[(sd,t,1.4,z,z+1.5,'win',DKF) for sd in('s-','s+','t+') for t in(4,9) for z in(4.2,7.2)],low=3.32); prism(M,DT,rect(at,0,14.9,0,14.8),g0+3.28,g0+3.34,PAINT,(.50,.49,.46),g0,under=True)
    [(R(.8,5.6,z,z+1.0,*GLR,.03),R(.8,5.6,z+1,z+1.05,*STL,.04)) for z in(3.75,6.75)]; R(12.0,13.8,2.6,2.85,*BLR,.05); r=face(M,at(.4,3.27),at(11.2,3.27),g0)[0]; r(.3,2.8,.05,2.9,WOOD,(.42,.30,.18),.04)
    fan(M,[P3(*at(1.95+.45*math.cos(i*math.pi/3),3.18),g0+1.85+.45*math.sin(i*math.pi/3)) for i in range(6)],PAINT,(.70,.69,.64),g0,True); post(M,at(5.8,.2),g0-.1,g0+3.32,.2,*BLR,g0); solid(col,rect(at,5.7,5.9,.1,.3))
    for a,b_ in((.6,2.8),(3.2,5.4),(6.4,8.6)):                               # glass screens on concrete blocks
        y=ground(*at(a,-1.8)); prism(M,DT,rect(at,a,b_,-2.0,-1.6),y-.1,y+.42,*CNC,g0); bar(M,at(a,-1.8),at(b_,-1.8),y+.42,y+.42,.03,1.0,*GLR,g0); [post(M,at(s,-1.8),y+.4,y+1.5,.06,*BLR,g0) for s in(a,b_)]; solid(col,rect(at,a,b_,-2.0,-1.6))
    [(seats(M,at,s,1.2,g0,(.12,.08,.05)),solid(col,rect(at,s-.9,s+.9,.8,1.6))) for s in(2.2,4.4,7.6)]; solid(col,g); return 1
NBE=H(-1910.7,2603.5,-1903.3,2596.8)
def _nbe(M,DT,at,g0,R,Q,col): balc(M,DT,at,g0,1.6,5.6,.9,3.7,rail_=None); [R(-3,13,z,z+.22,STONE,(.42,.40,.36),.04) for z in(3.35,6.5)]
nbe=plain(NBE,10,[('m',(-30,30,-10,60),('t',(0,7.0),(6,9.4),(14,6.0)),hb('B39E84'),[op(2.2,4.8,3.75,6.0,sill=0,bars=1,**BRF),w(7.6,1.5,4.2,1.6,bars=1,**BRF),op(1.2,5.0,.4,2.6,sill=0,bars=2,**BRF),op(6.6,7.8,.05,2.4,'door',color=(.09,.05,.03))],dict(roof=DKT,ov=.3))],_nbe)
CAR=H(-1850.01,2603.18,-1857.97,2608.80)                                  # supermarket at the end of its car park
def carr(g,M0,DT,g0,zb,col):
    """anthracite two-storey front with dark tiled roof, blank red-white boards, glass doors; long flat hall behind"""
    F=CAR; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,F,15.6); AN=(PAINT,(.055,.058,.064)); OP=[op(1.2,5.4,.1,2.7,sill=0,bars=2,lit=.6,frame=(.03,.032,.036)),op(6.2,8.6,.05,2.7,sill=0,bars=1,lit=.7,frame=(.03,.032,.036)),w(2.6,1.4,4.0,1.5,bars=1,**DKF),w(7.0,1.4,4.0,1.5,bars=1,**DKF),w(12.4,1.4,4.0,1.5,bars=1,**DKF)]
    m((-3,17,0,8),('t',(0,6.4),(4,8.5),(8,6.4)),AN,OP,roof=DKT,ov=.25); m((-20,17,8,90),('flat',3.8),hb('6B5F57'),[]); m((9.6,15.4,-3,0),('flat',2.6),AN,[op(10.2,14.8,.1,2.3,sill=0,bars=2,**DKF)])
    R(1.0,9.0,2.95,3.6,PAINT,(.72,.72,.70),.10); R(1.2,1.9,3.05,3.5,PAINT,(.05,.12,.40),.12); R(8.1,8.8,3.05,3.5,PAINT,(.52,.03,.03),.12); [R(-.0,15.6,z,z+.05,PAINT,(.09,.095,.10),.02) for z in(1.0,2.0,3.0,4.0,5.0,6.0)]; R(3.5,6.2,5.75,6.15,PAINT,(.45,.03,.03),.05)
    for i in range(3): y=ground(*at(-4,-4)); [post(M,at(-5.2+a,-6.5+b_*2.2),y-.1,y+2.1,.06,PAINT,(.45,.03,.03),g0) for a in(0,2.4) for b_ in(0,1)]
    y=ground(*at(-4,-4)); prism(M,DT,rect(at,-5.4,-2.6,-6.7,-4.1),y+2.1,y+2.2,PAINT,(.45,.03,.03),g0,under=True); solid(col,rect(at,-5.3,-2.7,-6.6,-4.2)); solid(col,g); return 1
FRI=H(-1931.71,2636.38,-1939.29,2641.27)                                  # chip stand on the forecourt
def friet(g,M0,DT,g0,zb,col):
    """low kiosk of taupe boards under a thick dark-brown sloping edge"""
    M=Fine(M0,1.0,1.3); at=frame(*FRI); L=9.0; q=orient(g); TP=(PAINT,li('A39483')); DB=(PAINT,li('3A2A22')); prism(M,DT,q,zb,g0+2.75,*TP,g0,FLAT_D); R,Q,N=face(M,at(0,0),at(L,0),g0); [R(0,L,z,z+.03,PAINT,li('7D7063'),.015) for z in np.arange(.3,2.7,.24)]
    R(.6,5.2,.95,2.35,PAINT,(.055,.055,.058),.05); [R(.7,5.1,1.0+i*.11,1.02+i*.11,PAINT,(.10,.10,.105),.06) for i in range(12)]; R(.5,5.3,.85,.96,*STL,.25); R(6.0,6.9,.05,2.2,PAINT,(.74,.74,.71),.05); R(7.4,8.6,1.2,1.9,LOUVRE,(.80,.80,.77),.05); s=face(M,at(L,0),at(L,6),g0)[0]; s(.5,3.4,.9,2.4,PAINT,(.70,.70,.68),.04); s(.6,3.3,1.0,2.3,GLASS,(.3,.4,.5),.06)
    e=[(-.6,-1.5),(L+.6,-1.5),(L+.6,6.4),(-.6,6.4)]; z0,z1=2.65,3.35
    for a,b in zip(e,e[1:]+e[:1]): A,B=at(*a),at(*b); k=lambda p:((p[0]-L/2)*.93+L/2,(p[1]-2.4)*.92+2.4); fan(M,[P3(*A,g0+z0),P3(*B,g0+z0),P3(*at(*k(b)),g0+z1),P3(*at(*k(a)),g0+z1)],*DB,g0,True)
    prism(M,DT,rect(at,-.3,L+.3,-1.2,6.1),g0+z1-.12,g0+z1,*DB,g0,FLAT_D,under=True); [(post(M,at(s_,-1.3),g0-.1,g0+2.75,.07,*STL,g0),solid(col,rect(at,s_-.1,s_+.1,-1.4,-1.2))) for s_ in(0,3,6,9)]
    [(table(M,DT,at,s_,t_,g0),solid(col,rect(at,s_-.9,s_+.9,t_-.8,t_+.8))) for s_,t_ in((2.0,-4.0),(6.4,-4.0))]
    for s_,t_ in((-1.6,-2.2),(10.6,-2.2),(4.2,-5.6)): pot(M,at,s_,t_,.45,.5,(.42,.41,.39),g0); bush(DT,at,s_,t_,.45,.32,1.2,(.05,.11,.035),g0,int(s_*7),True); solid(col,rect(at,s_-.4,s_+.4,t_-.4,t_+.4))
    solid(col,q); return 1
OKA=H(-1958.09,2649.22,-1976.94,2660.81)                                  # supermarket Baalsesteenweg 28
def _oka(M,DT,at,g0,R,Q,col):
    CG=(CONCRETE,(.42,.415,.40)); R(0,8.6,0,5.6,*CG,.05); R(1.6,4.6,3.0,5.0,PAINT,(.04,.12,.36),.10); R(5.4,7.6,.05,2.7,PAINT,(.035,.037,.04),.09); R(5.6,7.4,.1,2.5,*GLB,.11); block(M,at,8.7,9.1,-1.6,0,0,4.0,*BLR,g0); block(M,at,13.7,14.1,-1.6,0,0,4.0,*BLR,g0); block(M,at,8.7,14.1,-1.6,0,3.7,4.1,*BLR,g0); [R(14.2+i*.24,14.3+i*.24,0,5.4,PAINT,li('8E3F2A'),.05) for i in range(33)]; R(9.6,10.8,.05,2.4,PAINT,(.05,.05,.055),.05); R(11.4,13.4,.3,2.6,*GLB,.05)
    y=ground(*at(-5,-6)); [post(M,at(s,-6),y-.1,y+4.6,.14,*STL,g0) for s in(-6,-3.6)]; bar(M,at(-6.1,-6),at(-3.5,-6),y+2.7,y+2.7,.16,1.9,PAINT,(.74,.74,.72),g0); bar(M,at(-6.0,-6),at(-3.6,-6),y+2.8,y+2.8,.2,.85,PAINT,(.04,.12,.36),g0); solid(col,rect(at,-6.2,-3.4,-6.2,-5.8))
oka=plain(OKA,22.1,[('m',(-6,23,-1,40),('flat',5.4),(PAINT,li('9C4A32')),[],{}),('b',(9.2,16,2,9),('flat',6.4),(PAINT,(.68,.68,.65)),[],{})],_oka)
FRT=H(-2020.80,2694.26,-2028.88,2700.11)                                  # 't Frituurke
def _frt(M,DT,at,g0,R,Q,col):
    R(0,8.5,6.05,6.55,PAINT,(.76,.76,.73),.12); R(.2,8.3,2.75,3.4,PAINT,(.62,.63,.62),.10); [R(a,b,.95,1.25,PAINT,(.40,.41,.42),-.08) for a,b in((.5,3.2),(5.3,8.0))]; R(8.6,9.9,.05,1.95,PAINT,(.45,.45,.44),.02); R(8.6,9.9,1.2,1.9,PAINT,li('B5613A'),.04)
    for a,b in((.4,3.0),(5.4,8.2)): bar(M,at(a,-1.2),at(b,-1.2),g0+.45,g0+.45,.3,.05,WOOD,(.30,.20,.12),g0); [post(M,at(s,-1.2),g0-.1,g0+.45,.08,*BLR,g0) for s in(a+.2,b-.2)]; solid(col,rect(at,a,b,-1.35,-1.05))
    [potted(M,DT,at,s,-.9,1.2,.3,g0,seed=int(s*3)) for s in(3.5,4.9)]
frt=plain(FRT,10,[('m',(-.5,8.55,-1,13),('flat',6.4),hb('8E4A3B'),[w(2.2,1.6,3.95,1.55,bars=1,**WTF),w(6.3,1.6,3.95,1.55,bars=1,**WTF),op(.5,3.2,.25,2.6,sill=0,bars=1,**DKF),op(3.4,5.1,.05,2.6,'door',color=(.03,.032,.036),light=1),op(5.3,8.0,.25,2.6,sill=0,bars=1,**DKF)],dict(par=.05)),('m',(8.55,14,1,60),('flat',3.0),hb('8E4A3B'),[],{}),('m',(-8,8.55,13,60),('flat',3.5),hb('8E4A3B'),[],{}),('m',(-8,-.5,-1,13),('flat',3.5),hb('8E4A3B'),[],{})],_frt)
# ================= crossing Betekomsesteenweg - Kleinesteenweg - Puttestraat
GIM=H(-1738.26,2660.79,-1735.93,2664.11)
def _gim(M,DT,at,g0,R,Q,col): awn(M,at,(.25,-.05),(3.85,-.05),2.95,1.1,.5,(.10,.075,.06),g0); [potted(M,DT,at,s,-.55,1.0,.26,g0,seed=int(s*9)) for s in(.35,3.75)]; R(0,4.06,-.2,.4,STONE,(.20,.20,.20),.03)
gim=plain(GIM,4.06,[('m',(-1,5,-1,25),('t',(0,7.0),(4.5,8.9),(12,6.0)),hb('8A5C48'),[w(1.1,.95,4.0,1.6,**WTF),w(2.95,.95,4.0,1.6,**WTF),op(.4,2.5,.35,2.5,sill=0,bars=0,**DKF),op(2.75,3.7,.05,2.4,'door',color=(.05,.045,.04),light=1)],dict(roof=DKT,ov=.05))],_gim)
UNA=H(-1735.93,2664.11,-1731.89,2669.90); UNS=H(-1723.3,2666.8,-1712.9,2662.0)
def una(g,M0,DT,g0,zb,col):
    """corner block: black ground floor with dark awnings, one white storey, second storey set back behind a black railing, wide white eave"""
    L=LEN[UNA]; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,UNA,L); WH=(PAINT,(.76,.76,.73)); g_=orient(g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area)); BK=(PAINT,(.030,.031,.034))
    def ring(p,z0,z1,mat,dz,wd,h,st,step,dep=.13):
        c=list(p.exterior.coords)
        for a,b_ in zip(c,c[1:]):
            l=math.dist(a,b_); n=int(l/step); ops=[dict(s0=(i+.5)*l/n-wd/2,s1=(i+.5)*l/n+wd/2,z0=g0+dz,z1=g0+dz+h,kind='win',bars=0,**st) for i in range(n)] if n and l>wd+.4 else []; wall(M,DT,a,b_,g0+z0,[(0,g0+z1),(l,g0+z1)],*mat,ops,g0,0,dep)
    ring(g_,-.4,3.4,BK,.35,1.9,2.4,dict(frame=(.03,.03,.034),lit=.6,sill=0),2.5); ring(g_,3.4,6.6,WH,4.0,1.0,1.7,dict(frame=(.03,.032,.036),lit=.2),2.5); cap(M,g_,g0+6.6,*CNC,g0)
    e=orient(g_.buffer(-1.3,join_style=2)); e=e if e.geom_type=='Polygon' else max(e.geoms,key=lambda q:q.area); ring(e,6.6,9.5,WH,6.75,1.4,2.1,dict(frame=(.03,.032,.036),lit=.2,sill=0),2.6); q=orient(g_.buffer(.35,join_style=2)); prism(M,DT,q,g0+9.5,g0+9.85,PAINT,(.70,.70,.68),g0,FLAT_D,under=True); prism(M,DT,orient(g_.buffer(.12,join_style=2)),g0+6.45,g0+6.68,PAINT,(.70,.70,.68),g0,under=True); prism(M,DT,orient(g_.buffer(.10,join_style=2)),g0+3.28,g0+3.45,*WH,g0,under=True)
    c=list(g_.buffer(-.1,join_style=2).exterior.coords)
    for a,b_ in zip(c,c[1:]): bar(M,a,b_,g0+7.6,g0+7.6,.05,.05,*BLR,g0); bar(DT,a,b_,g0+7.15,g0+7.15,.03,.03,*BLR,g0); n=max(1,int(math.dist(a,b_)/.3)); [post(DT,(a[0]+(b_[0]-a[0])*i/n,a[1]+(b_[1]-a[1])*i/n),g0+6.65,g0+7.6,.025,*BLR,g0) for i in range(n)]
    F=frame(*UNS); l=LEN[UNS]; awn(M,F,(.3,-.05),(l-.3,-.05),3.2,1.5,.5,(.035,.055,.045),g0); awn(M,at,(.4,-.05),(L-.4,-.05),3.2,1.3,.5,(.035,.055,.045),g0)
    for i,s in enumerate((1.0,3.6,6.2,8.8)): pot(M,F,s,-2.4,.36,.55,(.55,.20,.05),g0); bush(DT,F,s,-2.4,.8,.45,1.0,(.12,.17,.09),g0,i); post(M,F(s,-2.4),ground(*F(s,-2.4))+.5,ground(*F(s,-2.4))+1.1,.07,WOOD,(.20,.14,.09),g0); solid(col,rect(F,s-.35,s+.35,-2.75,-2.05))
    [(seats(M,F,s,-1.3,g0),solid(col,rect(F,s-.9,s+.9,-1.7,-.9))) for s in(2.3,5.0,7.6)]; solid(col,g); return 1
BNU=H(-1713.03,2660.90,-1704.39,2655.84)
def _bnu(M,DT,at,g0,R,Q,col):
    L=10.0; YB=hb('B08F62'); GN=(PAINT,(.03,.30,.10)); N=8; pr=[(5.0*(1-math.cos(a)),11.0+3.6*math.sin(a)) for a in np.linspace(0,math.pi/2,N)]
    for (t,z),(t2,z2) in zip(pr,pr[1:]): fan(M,[P3(*at(s,q),g0+y) for s,q,y in((-.02,t,z),(L+.02,t,z),(L+.02,t2,z2),(-.02,t2,z2))],SLATE,(.075,.08,.088),g0,True)
    for s in(-.02,L+.02): fan(M,[P3(*at(s,t),g0+z) for t,z in pr+[(9.0,14.6),(13,11.0)]],*YB,g0,True)
    fan(M,[P3(*at(s,q),g0+y) for s,q,y in((0,5.0,14.6),(L,5.0,14.6),(L,9,14.6),(0,9,14.6))],SLATE,(.075,.08,.088),g0,True); fan(M,[P3(*at(s,q),g0+y) for s,q,y in((0,9,14.6),(L,9,14.6),(L,13,11.0),(0,13,11.0))],SLATE,(.075,.08,.088),g0,True)
    [rooflight(M,at,g0,a,a+1.0,(1.35,13.2),(2.6,13.95)) for a in(1.6,4.5,7.4)]
    for z in(3.6,7.2):                                                     # zigzag balconies with iron railings
        p=[(0,-.35),(1.7,-1.35),(3.35,-.55),(5.0,-1.35),(6.7,-.55),(8.3,-1.35),(10,-.35)]; q=orient(Polygon([at(*k) for k in p]+[at(10,0),at(0,0)])); prism(M,DT,q,g0+z-.2,g0+z,*CNC,g0,under=True)
        for a,b_ in zip(p,p[1:]): A,B=at(*a),at(*b_); bar(M,A,B,g0+z+.95,g0+z+.95,.05,.05,*BLR,g0); n=12; [post(DT,(A[0]+(B[0]-A[0])*i/n,A[1]+(B[1]-A[1])*i/n),g0+z,g0+z+.95,.028,*BLR,g0) for i in range(n+1)]; [bar(DT,(A[0]+(B[0]-A[0])*(i+.1)/n,A[1]+(B[1]-A[1])*(i+.1)/n),(A[0]+(B[0]-A[0])*(i+.9)/n,A[1]+(B[1]-A[1])*(i+.9)/n),g0+z+.25+.3*(i%2),g0+z+.55-.3*(i%2),.02,.03,*BLR,g0) for i in range(n)]
    R(0,10,3.0,3.32,*GN,.05); R(3.3,6.7,3.02,3.3,PAINT,(.66,.68,.66),.07); x,y=9.4,4.3; block(M,at,x-.06,x+.06,-1.1,-.3,y-.12,y+.12,*GN,g0); block(M,at,x-.06,x+.06,-.82,-.58,y-.4,y+.4,*GN,g0)
bnu=plain(BNU,10.0,[('m',(-3,11,-3,20),('flat',11.0),hb('B08F62'),[w(c,1.8,.05,2.75,sill=0,arch=1,rise=.35,bars=1,lit=.5,frame=(.03,.032,.036)) for c in(1.35,6.2,8.65)]+[w(3.75,2.3,.05,2.75,sill=0,arch=1,rise=.4,bars=2,lit=.6,frame=(.03,.032,.036))]+[w(c,1.7,z,2.3,sill=0,bars=1,**DKF) for c in(1.7,5.0,8.3) for z in(3.65,7.25)],dict(par=.0))],_bnu)
GEM=H(-1703.62,2656.59,-1697.09,2652.77)
def _gem(M,DT,at,g0,R,Q,col):
    R(.15,1.25,0,9.0,*CNC,.05); R(.4,1.0,.4,8.7,*GLB,.07); curve(M,at,(7.6-1.6,1.55),1.6,-90,0,6.4,9.1,*hb('6E4B46'),g0) if 0 else 0; post(M,at(7.1,-.35),g0-.1,g0+6.3,.38,*CNC,g0); solid(col,rect(at,6.9,7.3,-.55,-.15)); block(M,at,-.05,7.65,-.12,.2,9.0,9.3,METAL,(.42,.43,.44),g0)
    prism(M,DT,rect(at,1.6,6.2,-1.7,-.6),g0-.2,g0+.5,*hb('6E4B46'),g0,CNC); solid(col,rect(at,1.6,6.2,-1.7,-.6)); [bush(DT,at,2.0+i*.75,-1.15,.45,.4,.55,(.07,.14,.05),g0,i) for i in range(6)]
    for i in range(3): p=at(1.0+i*2.2,-3.0); y=ground(*p); post(M,p,y-.1,y+7.5,.09,PAINT,(.74,.74,.72),g0); solid(col,[p,(p[0]+.1,p[1])])
gem=plain(GEM,7.57,[('m',(-1,9,-1,20),('flat',9.05),hb('6E4B46'),[op(1.7,6.6,z,z+1.35,sill=0,bars=3,**DKF) for z in(4.1,7.0)]+[op(1.6,4.6,.8,2.5,sill=0,bars=2,**DKF),op(5.0,6.2,.05,2.5,'door',color=(.05,.055,.06),light=1)],{})],_gem)
BEG=H(-1699.26,2637.20,-1672.14,2620.91)                                  # the old school, now rooms for music and meetings
def _beg(M,DT,at,g0,R,Q,col):
    WB=(PAINT,(.66,.63,.56)); [R(0,31.6,z,z+.2,*WB,.03) for z in(1.0,3.05,5.55,7.9,9.6)]; [R(31.6,38.3,z,z+.2,*WB,.03) for z in(5.55,7.9,9.6)]; R(0,31.6,-.2,.65,STONE,(.24,.24,.235),.04); [chim(M,DT,at,g0,s,3.7,11.8,13.6,hb('9A5341'),.4) for s in(4,13,24,33)]
    bar(M,at(0,-.35),at(38,-.35),g0+10.3,g0+10.3,.16,.16,PAINT,(.62,.60,.54),g0); y=ground(*at(15,-9))
    for i,s in enumerate((3,10,17,24)): cube(M,DT,at,s-2.4,s+2.4,-9.6,-8.9,.55,(PAINT,(.17,.22,.045)),g0,col); [bush(DT,at,s-2.0+k*.65,-9.25,.2,.42,.5,(.24,.30,.06),g0,i*9+k) for k in range(7)]
_gb=[(1.6,'r'),(4.2,'r'),(7.4,'a'),(10.2,'a'),(13.0,'a'),(15.8,'a'),(19.4,'r'),(22.0,'r'),(24.6,'r'),(28.2,'a')]
beg=plain(BEG,31.6,[('m',(-1,38.3,0,12.3),('t',(0,10.5),(3.5,12.7),(12.3,6.9)),hb('9A5341'),[w(c,1.45,6.3,2.35,bars=1,rails=(1.5,),**({**DKF,'arch':1,'rise':.28} if k=='a' else DKF)) for c,k in _gb]+[w(33.6,1.4,6.3,2.3,bars=1,**DKF),w(36.4,1.4,6.3,2.3,bars=1,**DKF)]+[op(1.0,2.3,.1,2.95,'door',color=(.05,.055,.06),light=1)]+[w(c,2.1,1.25,1.9,bars=2,rails=(1.25,),**DKF) for c in(4.9,8.4,11.9)]+[op(14.4,16.0,.1,2.95,'door',color=(.05,.055,.06),light=1)]+[w(c,2.1,1.25,1.9,bars=2,rails=(1.25,),**DKF) for c in(18.6,22.1,25.6,29.1)]+[('s-',t,1.4,z,z+2.2,'win',dict(bars=1,**DKF)) for t in(3,6.5) for z in(1.3,5.6)],dict(roof=ORT,ov=.35)),('m',(31.6,40,-20,0),('flat',3.0),hb('9A5341'),[('s-',t,1.8,1.0,2.4,'win',dict(bars=1,**DKF)) for t in(-12,-8,-4)],{}),('m',(-1,40,12.3,20),('flat',2.7),hb('9A5341'),[],{})],_beg)
BRO=H(-1683.80,2668.23,-1698.58,2674.61)                                  # hall and bistro on the corner of the Puttestraat
def _bro(M,DT,at,g0,R,Q,col):
    hip(M,at,g0,(0,16.1,0,10),4.1,8.7,.5,DKT) if 0 else 0; [parasol(M,at,s,-3.2,1.5,2.7,c,g0) for s,c in((3,(.04,.10,.34)),(8,(.48,.03,.03)),(13,(.04,.10,.34)))]; [(seats(M,at,s,-3.0,g0),solid(col,rect(at,s-.95,s+.95,-3.4,-2.6))) for s in(1.4,4.6,9.6,11.4,14.6)]; R(5.2,12.2,2.95,3.5,PAINT,(.055,.05,.045),.06); awn(M,at,(4.6,-.05),(8.0,-.05),3.0,1.1,.4,li('7A2A22'),g0); R(0,16,-.2,.5,STONE,(.20,.19,.18),.03)
bro=plain(BRO,16.1,[('m',(4.0,17,-1,10),('t',(0,6.4),(3.2,8.8),(10,5.8)),hb('80523F'),[op(4.9,7.6,.5,2.6,sill=0,bars=2,**BRF),op(8.3,9.5,.05,2.5,'door',color=(.09,.055,.035),light=1),op(10.2,12.6,.5,2.6,sill=0,bars=2,**BRF),w(14.6,1.3,.9,1.6,bars=1,**BRF)]+[w(c,1.1,4.0,1.6,bars=1,**BRF) for c in(6.0,9.0,12.0,14.6)],dict(roof=DKT,ov=.35)),('m',(-9,4.0,-1,14),('flat',4.0),hb('80523F'),[op(.6,3.4,.5,2.6,sill=0,bars=2,**BRF)],{}),('m',(4,17,10,33),('flat',4.1),hb('80523F'),[],{}),('m',(-9,4,14,33),('flat',4.1),hb('80523F'),[],{})],_bro)
CHA=H(-1652.51,2659.74,-1659.07,2661.84)                                  # house with the steep gable next to the memorial
cha=plain(CHA,6.89,[('m',(-1,9,-1,16),('s',(-.6,4.2),(3.45,9.9),(7.5,4.2)),hb('7A5140'),[op(1.0,3.2,.6,2.5,bars=1,**WTF),op(4.4,5.4,.05,2.4,'door',color=(.76,.76,.73),light=1),op(2.0,4.9,3.6,5.6,sill=0,bars=2,**WTF)],dict(roof=DKT,ov=.6))],lambda M,DT,at,g0,R,Q,col:(balc(M,DT,at,g0,1.5,5.4,.9,3.45,(WOOD,(.20,.12,.07)),None),fan(M,[P3(*at(s,-.04),g0+z) for s,z in((1.45,6.6),(5.45,6.6),(3.45,9.5))],WOOD,(.24,.145,.085),g0)))
PRA=H(-1617.12,2649.79,-1633.47,2655.22)                                  # group practice Puttestraat 19
def _pra(M,DT,at,g0,R,Q,col):
    ZN=(METAL,(.30,.31,.325)); block(M,at,5.4,10.6,1.0,5.5,7.2,9.7,PAINT,(.76,.76,.73),g0); r=face(M,at(5.4,1.0),at(10.6,1.0),g0)[0]; [(r(a,a+2.0,7.6,9.3,PAINT,(.05,.052,.058),.03),r(a+.07,a+1.93,7.67,9.23,*GLB,.05)) for a in(.45,2.75)]; [bar(M,at(i*.6+.2,.05),at(i*.6+.2,5.4),g0+7.2,g0+11.2,.03,.06,*ZN,g0) for i in range(29) if not 5.2<i*.6+.2<10.8]; [bush(DT,at,.5+i*.6,-.8,0,.35,.4,(.07,.14,.045),g0,i) for i in range(9)]
pra=plain(PRA,17.2,[('m',(-1,18,-1,11),('t',(0,7.1),(5.5,11.2),(11,7.0)),WPT_,[w(2.0,1.7,4.1,1.6,bars=1,**GYF),w(7.4,3.6,4.1,1.6,bars=2,**GYF),w(11.4,.9,4.1,.9,**GYF),w(13.4,.9,4.1,.9,**GYF),w(16.0,.9,4.1,.9,**GYF),w(1.7,1.5,.8,1.7,bars=1,**GYF),op(3.2,4.3,.05,2.4,'door',color=(.16,.165,.175),light=1),w(5.2,.7,.5,2.0,**GYF),w(8.4,3.4,.5,2.0,bars=1,**GYF),op(11.0,12.1,.05,2.4,'door',color=(.05,.055,.06)),op(13.0,16.2,.05,2.5,'garage',color=(.06,.062,.068))],dict(roof=(METAL,(.30,.31,.325)),ov=.1,edge=(.2,.2,.21))),('m',(-1,18,11,20),('flat',3.4),WPT_,[],{})],_pra)
DON=H(-1620.23,2597.73,-1631.96,2577.23)                                  # bakery with the round tower
def dons(g,M0,DT,g0,zb,col):
    """yellow-buff brick: round glazed corner tower with an open roof terrace, wing under a dark roof with triangular glass bays"""
    L=23.6; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,DON,L); BR=hb('C7A873'); BG=(.10,.135,.165); GB=dict(sill=0,frame=BG,lit=.4); RF=DKT
    m((-1,24.4,-1,11.2),('t',(0,7.0),(5.5,11.3),(11.2,7.2)),BR,[op(a,a+2.6,.1,2.8,bars=1,**GB) for a in(1.0,4.2)]+[op(8.6,9.9,.05,2.6,'door',color=BG,light=1),op(11.0,14.6,.3,2.7,bars=2,**GB),op(16.0,17.1,.05,2.5,'door',color=BG),op(18.2,21.4,.3,2.6,bars=2,**GB)]+[w(c,1.4,4.0,2.0,bars=1,**GB) for c in(2.2,9.6,13.6,18.2,21.6)],roof=RF,ov=.3)
    m((-8,6.0,11.2,40),('s',(-7.4,6.4),(-.6,11.4),(6.0,5.9)),BR,[('s-',t,1.6,z,z+1.6,'win',dict(bars=1,frame=BG,lit=.2)) for t in(14,18,22,26) for z in(.9,4.0)],roof=RF,ov=.25); m((-8,0,6.6,11.2),('s',(-7.4,6.4),(-.6,11.4),(6.0,5.9)),BR,[],roof=RF,ov=.1); m((6.0,25,11.2,40),('flat',3.2),BR,[])
    c=(-3.2,3.4); r=3.45; n=20; A=[(c[0]+r*math.cos(i*2*math.pi/n),c[1]+r*math.sin(i*2*math.pi/n)) for i in range(n)]; q=orient(Polygon([at(*p) for p in A])); prism(M,DT,q,g0-.4,g0+8.7,*BR,g0,CNC)
    for i in range(n):
        a,b_=A[i],A[(i+1)%n]; mt=(a[1]+b_[1])/2; ms=(a[0]+b_[0])/2
        if mt>c[1]+2.2 or ms>c[0]+2.9: continue
        f=face(M,at(*a),at(*b_),g0)[0]; l=math.dist(a,b_); f(0,l,.1,3.0,PAINT,BG,.03); f(.05,l-.05,.2,2.9,*GLB,.05); f(0,l,4.2,5.9,PAINT,BG,.03); f(.04,l-.04,4.3,5.8,*GLB,.05); f(-.02,l+.02,3.15,3.45,*CNC,.07); f(-.02,l+.02,8.45,8.85,*CNC,.10); f(0,l,6.7,8.2,PAINT,(.055,.055,.06),.03)
    B_=[(c[0]+3.35*math.cos(i*2*math.pi/n),c[1]+3.35*math.sin(i*2*math.pi/n)) for i in range(n)]; [(bar(M,at(*a),at(*b_),g0+9.6,g0+9.6,.05,.05,*STL,g0),bar(DT,at(*a),at(*b_),g0+9.2,g0+9.2,.03,.03,*STL,g0),post(M,at(*a),g0+8.7,g0+9.65,.05,*STL,g0)) for a,b_ in zip(B_,B_[1:]+B_[:1])]
    for s in(6.2,15.6):                                                      # triangular glass bays through the eaves
        v=V(M,at,g0); ap=(s,-1.1); v((s-1.5,0,3.0),(ap[0],ap[1],3.0),(ap[0],ap[1],8.8),(s-1.5,0,8.0),m=GLB); v((ap[0],ap[1],3.0),(s+1.5,0,3.0),(s+1.5,0,8.0),(ap[0],ap[1],8.8),m=GLB); v((s-1.6,0,8.0),(ap[0],ap[1]-.1,8.85),(s,4.0,10.4),m=RF); v((ap[0],ap[1]-.1,8.85),(s+1.6,0,8.0),(s,4.0,10.4),m=RF); v((s-1.5,0,3.0),(ap[0],ap[1],3.0),(s+1.5,0,3.0),m=(PAINT,BG)); [bar(M,at(*a),at(*b_),g0+z,g0+z,.08,.08,PAINT,BG,g0) for z in(3.0,5.0,7.0) for a,b_ in(((s-1.5,0),ap),(ap,(s+1.5,0)))]; post(M,at(*ap),g0+3.0,g0+8.8,.09,PAINT,BG,g0)
    [rooflight(M,at,g0,a,a+1.0,(1.7,8.35),(3.2,9.5)) for a in(2.4,9.4,12.0,19.6)]; R(10.8,14.8,3.6,3.95,WOOD,(.34,.22,.13),.04)
    [potted(M,DT,at,s,-.8,1.0,.3,g0,seed=int(s)) for s in(8.2,10.3)]; solid(col,g); return 1
MEM=fr(-1660.1,2648.0,-1658.3,2649.0)
def memorial(M,DT,col):
    """war memorial: bluestone pillar on a stepped foot with a low pointed cap, round cobbled path, clipped hedges"""
    o=W2(-1659.2,2648.5); g0=ground(*o); d=frame(*MEM); at=lambda s,t:d(s+1.03,t); D=lambda k,z0,z1,m=BSN,**kk:prism(M,DT,rect(at,-k,k,-k,k),g0+z0,g0+z1,*m,g0,**kk); BS=(STONE,(.30,.31,.31))
    n=20; [fan(M,[P3(o[0]+r*math.cos(a),o[1]+r*math.sin(a),ground(o[0]+r*math.cos(a),o[1]+r*math.sin(a))+.04) for r,a in((1.0,i*2*math.pi/n),(2.9,i*2*math.pi/n),(2.9,(i+1)*2*math.pi/n),(1.0,(i+1)*2*math.pi/n))],GRAVEL,(.27,.26,.24),g0) for i in range(n)]
    D(1.05,-.2,.18,BS); D(.82,.18,.36,BS); D(.6,.36,.8,BS)
    def tap(k0,k1,z0,z1): A=[(-k0,-k0),(k0,-k0),(k0,k0),(-k0,k0)]; B=[(-k1,-k1),(k1,-k1),(k1,k1),(-k1,k1)]; [fan(M,[P3(*at(*A[i]),g0+z0),P3(*at(*A[(i+1)%4]),g0+z0),P3(*at(*B[(i+1)%4]),g0+z1),P3(*at(*B[i]),g0+z1)],*BS,g0,True) for i in range(4)]
    tap(.55,.40,.8,1.0); tap(.36,.30,1.0,2.3); D(.40,2.3,2.42,BS); tap(.36,.02,2.42,2.68); f=face(M,at(-.33,-.345),at(.33,-.345),g0)[0]; f(.29,.37,1.15,2.1,STONE,(.40,.40,.385),.03); f(.18,.48,1.85,1.93,STONE,(.40,.40,.385),.035)
    [bush(DT,at,.75*math.cos(a),.75*math.sin(a),.1,.2,.28,(.45,.05,.06) if i%2 else (.55,.52,.45),g0,i) for i,a in enumerate((.6,2.5,3.8,5.5))]; solid(col,rect(at,-1.0,1.0,-1.0,1.0)); solid(col,bench(M,(-1664.6,2650.6),(-.45,.9),back=False))
    for a in(.9,1.7,2.5,4.0,4.8,5.6): b=a+.55; [bush(DT,at,3.5*math.cos(a+(b-a)*i/3),3.5*math.sin(a+(b-a)*i/3),0,.42,.65,(.20,.24,.05),g0,int(a*9)+i) for i in range(4)]; solid(col,[at(3.5*math.cos(a),3.5*math.sin(a)),at(3.5*math.cos(b),3.5*math.sin(b))])
# ================= Kerkstraat, Dorpsstraat north, Kleinesteenweg, Liersesteenweg
PST=H(-1543.08,2327.89,-1531.78,2321.75)                                  # post office
def _pst(M,DT,at,g0,R,Q,col):
    R(0,12.8,2.85,3.45,PAINT,li('B8431F'),.12); R(4.2,8.2,2.4,2.85,PAINT,(.74,.74,.72),.30); [[R(s,s+.75,z,z+.28,PAINT,(.03,.032,.035) if i%2 else (.30,.31,.32),.08) for i,z in enumerate(np.arange(0,2.8,.28))] for s in(0,3.95,8.1,12.1)]; block(M,at,-.12,12.95,-.3,.2,6.55,6.95,PAINT,(.76,.76,.73),g0)
pst=plain(PST,12.86,[('m',(-1,12.9,-1,14),('flat',6.6),WPT_,[w(c,2.7,3.95,1.75,bars=3,**WTF) for c in(2.3,6.45,10.6)]+[op(a,b,.1,2.8,sill=0,bars=2,**DKF) for a,b in((.85,3.85),(9.0,12.0))]+[op(4.85,6.3,.05,2.6,'door',color=(.05,.055,.06),light=1),op(6.4,8.0,.1,2.8,sill=0,bars=1,**DKF)],{}),('m',(-9,18,14,50),('flat',3.1),hb('9A6A52'),[],{}),('m',(12.9,18,-1,50),('flat',3.1),hb('9A6A52'),[],{})],_pst)
TEG=H(-1998.95,2342.49,-1993.45,2347.81)                                  # tile shop
def _teg(M,DT,at,g0,R,Q,col):
    dormer(M,DT,at,g0,1.9,5.7,1.1,3.6,7.4,8.9,(PAINT,(.74,.74,.71)),[(2.1,3.75),(3.85,5.5)],WHT); A=(.76,.75,.70); awn(M,at,(.3,-.05),(7.3,-.05),3.2,1.6,.6,A,g0)
    for i in range(14): a=.3+i*.5; fan(M,[P3(*at(a,-1.62),g0+2.4),P3(*at(a+.25,-1.62),g0+2.22),P3(*at(a+.5,-1.62),g0+2.4)],PAINT,A,g0,True)
    R(.3,7.3,0,.55,STONE,(.40,.39,.36),.03); R(3.5,4.1,0,3.0,*hb('A65A3E'),.05)
teg=plain(TEG,7.65,[('m',(-1,9,-1,8.5),('t',(0,6.9),(4,9.4),(8.5,6.6)),hb('A65A3E'),[w(c,1.35,4.05,1.55,**WSH) for c in(2.0,5.6)]+[op(.5,3.4,.55,2.8,sill=0,bars=1,depth=.6,**DKF),op(4.2,5.2,.05,2.6,'door',color=(.05,.045,.04),light=1,depth=.6),op(5.4,7.2,.55,2.8,sill=0,bars=0,depth=.6,**DKF)],dict(roof=(TILE,(.15,.058,.045)),ov=.2)),('m',(-1,9,8.5,30),('flat',6.3),hb('A65A3E'),[],{})],_teg)
HUP=H(-1220.60,2396.22,-1234.60,2404.52); LAV=pt('B2AABD',PLASTER)                # day care
def _hup(M,DT,at,g0,R,Q,col):
    R(0,10.9,-.2,.5,PAINT,li('5A3E63'),.03); R(.6,10.3,2.95,3.6,PAINT,(.74,.74,.73),.07); [bar(M,at(s,-.45),at(s,0),g0+3.75,g0+3.75,.05,.05,*BLR,g0) for s in(1.8,4.4,7,9.4)]; hip(M,at,g0,(0,10.9,0,8.7),6.8,9.7,.5,DKT); [R(a,a+.9,4.05,5.5,PAINT,li('6F9A3C'),.03) for a in(6.55,)]
    P_=(PAINT,(.30,.31,.32)); at2=lambda s,t:at(s,t-2.6); cube(M,DT,at,13.2,16.2,-4.6,-1.9,2.1,(WOOD,(.30,.20,.12)),g0,col); roofto(M,at,[(13.0,-4.8),(16.4,-4.8),(16.4,-1.7),(13.0,-1.7)],2.1,[(13.4,-3.25,3.0),(16.0,-3.25,3.0)],GRASSY[0],GRASSY[1],g0)
GRASSY=(TILE,(.075,.13,.035))
hup=plain(HUP,16.3,[('m',(0,10.9,-1,8.7),('flat',6.8),LAV,[op(1.0,3.9,4.05,5.55,bars=3,**DKF),op(4.7,6.2,4.05,5.55,bars=1,**DKF),op(6.55,9.9,4.05,5.55,bars=3,**DKF),op(.8,3.6,.5,2.7,sill=0,bars=2,**DKF),op(4.3,6.9,.1,2.7,sill=0,bars=2,**DKF),op(7.6,10.2,.5,2.7,sill=0,bars=2,**DKF)],dict(par=.0)),('m',(10.9,17,-1,60),('flat',3.2),LAV,[w(13.3,2.4,.9,1.6,bars=2,frame=WHT,lit=.3)],{}),('m',(-12,10.9,8.7,60),('flat',3.4),LAV,[],{})],_hup)
LUC=H(-1100.01,2379.40,-1116.40,2366.29)                                  # shop on the Liersesteenweg, now bicycles
def _luc(M,DT,at,g0,R,Q,col):
    BK=(PAINT,(.045,.047,.052)); BR=hb('5E4A40'); [R(a,b,4.1,6.2,*BK,.08) for a,b in((.6,4.4),(16.4,20.4))]; R(2.0,19.5,2.95,3.55,*BK,.10); dormer(M,DT,at,g0,2.6,9.6,.35,4.5,7.2,9.4,BR,[(3.0,5.2),(6.8,9.2)],BLK); [rooflight(M,at,g0,a,a+1.1,(1.8,9.15),(3.2,10.3)) for a in(12.4,16.2)]
luc=plain(LUC,21,[('m',(-1,22,-1,11),('t',(0,7.4),(5.4,12.2),(11,7.2)),hb('5E4A40'),[w(c,1.7,4.2,1.7,bars=1,**DKF) for c in(6.6,10.4,14.2)]+[op(a,b,.1,2.9,sill=0,bars=2,lit=.6,frame=(.03,.032,.036)) for a,b in((1.6,5.6),(6.0,10.0),(12.8,16.4),(16.8,20.4))]+[op(10.4,12.4,.05,2.9,sill=0,bars=1,lit=.7,frame=(.03,.032,.036))],dict(roof=DKT,ov=.3)),('m',(-1,22,11,20),('flat',3.4),hb('5E4A40'),[],{})],_luc)
SNA=H(-464.97,2870.08,-485.96,2853.78)                                    # chip shop in the old farm
def _sna(M,DT,at,g0,R,Q,col):
    MB=hb('98705C'); RT=(TILE,(.150,.075,.052))
    for c in(2.3,5.9):                                                     # brick gabled dormers with an arched window
        v=V(M,at,g0); v((c-1.15,-.02,4.9),(c+1.15,-.02,4.9),(c+1.15,-.02,6.0),(c,-.02,7.3),(c-1.15,-.02,6.0),m=MB); [v((c+k*1.3,-.2,5.85),(c,-.2,7.35),(c,4.4,7.35),(c+k*1.3,1.9,5.85),m=RT) for k in(-1,1)]; [v((c+k*1.15,-.02,4.9),(c+k*1.15,1.8,4.9),(c+k*1.15,1.8,6.0),(c+k*1.15,-.02,6.0),m=MB) for k in(-1,1)]; r=face(M,at(c-1,-.02),at(c+1,-.02),g0)[0]; r(.45,1.55,4.75,6.1,*WPB,.03); r(.53,.97,4.83,6.02,*GLB,.045); r(1.03,1.47,4.83,6.02,*GLB,.045)
    for a,b in((.2,7.4),): y=ground(*at(a,-3.4)); prism(M,DT,rect(at,a,b,-3.55,-3.25),y-.1,y+.9,PAINT,li('8FA0AC'),g0); solid(col,rect(at,a,b,-3.55,-3.25))
    [(seats(M,at,s,-1.9,g0),solid(col,rect(at,s-.9,s+.9,-2.3,-1.5))) for s in(1.6,6.2)]; R(2.7,5.3,2.65,3.2,PAINT,(.70,.70,.68),.05); chim(M,DT,at,g0,9.4,5.4,9,11.4,MB)
_bg=dict(frame=(.16,.22,.27),lit=.3)
sna=plain(SNA,26.6,[('m',(-1,8.7,-1,30),('t',(0,4.9),(7.4,8.4),(22,2.6)),hb('98705C'),[op(.6,2.9,.4,2.5,sill=0,bars=1,**DKF),op(3.3,4.4,.05,2.4,'door',color=(.05,.055,.06),light=1),op(4.9,7.8,.4,2.5,sill=0,bars=2,**DKF)],dict(roof=(TILE,(.150,.075,.052)),ov=.15)),('m',(8.7,19.3,-1,10.4),('t',(0,7.1),(5.0,10.4),(10.4,7.4)),hb('98705C'),[w(c,1.2,4.2,1.7,bars=1,**WTF) for c in(10.8,14,17.2)]+[w(10.8,1.2,.95,1.6,bars=1,**WTF),op(12.6,13.7,.05,2.6,'door',color=(.16,.22,.27),arch=1,rise=.3,light=1),w(15.2,.7,1.3,1.0,**WTF),w(17.4,1.2,.95,1.6,bars=1,**WTF)],dict(roof=(SLATE,(.085,.09,.10)),ov=.2)),('m',(8.7,19.3,10.4,30),('flat',2.7),hb('98705C'),[],{}),('m',(19.3,28,-1,30),('s',(19.3,4.7),(22.9,6.4),(26.6,4.4)),hb('98705C'),[op(20.6,22.0,.05,2.3,'garage',color=(.78,.78,.75)),op(23.6,25.4,.9,2.2,shutter=1.0,shc=(.82,.82,.80),frame=WHT)],dict(roof=(SLATE,(.085,.09,.10)),ov=.15))],_sna)
FTC=H(-530.19,1955.54,-525.36,1967.89); CRI=(PAINT,li('A3222B'))          # crimson corner house
def _ftc(M,DT,at,g0,R,Q,col):
    roofto(M,at,[(3.7,-.45),(13.4,-.45),(15.4,1.2),(15.4,10.2),(3.7,10.2)],6.45,[(9.4,4.9,9.4)],*ORT,g0); e=[(3.7,-.45),(13.4,-.45),(15.4,1.2),(15.4,10.2)]; [bar(M,at(*a),at(*b),g0+6.2,g0+6.2,.10,.28,*WPB,g0) for a,b in zip(e,e[1:])]; [cap(M,orient(Polygon([at(*p) for p in((3.7,-.45),(13.4,-.45),(15.4,1.2),(15.4,10.2),(3.7,10.2))])),g0+6.22,PAINT,(.70,.70,.67),g0,False)]
    R(9.4,12.2,2.7,3.5,PAINT,(.78,.78,.75),.05); R(9.5,12.1,2.78,3.42,*CRI,.07); a,b=at(13.2,0),at(14.8,1.4); f,q,_=face(M,a,b,g0); u=math.dist(a,b)/2; [fan(M,[q(u+r*math.cos(i*math.pi/9),4.7+r*math.sin(i*math.pi/9),d) for i in range(18)],PAINT,c,g0) for r,d,c in((.62,.05,(.78,.78,.75)),(.52,.07,(.50,.10,.06)))]
    [planter(M,DT,at,s,-1.1,g0,.6,.55,(PAINT,(.10,.105,.11)),col,int(s),.32,.8) for s in(5.0,9.2)]; [(table(M,DT,at,s,-4.4,g0),solid(col,rect(at,s-.9,s+.9,-5.2,-3.6))) for s in(6.5,10.5)]
ftc=plain(FTC,14.9,[('m',(4,16,-1,11),('flat',6.4),CRI,[w(c,1.3,4.0,1.6,**WSH) for c in(6.2,10.6)]+[op(5.0,6.9,.05,2.5,sill=0,bars=1,**WTF),op(8.0,11.8,.6,2.5,sill=0,bars=2,**DKF),('s+',5.5,1.3,4.0,5.6,'win',WSH),('s+',5.5,2.0,.9,2.4,'win',WTF)],dict(par=.0)),('m',(-1,4,-1,11),('flat',3.0),CRI,[op(.9,3.2,.05,2.3,'garage',color=(.76,.76,.74))],{})],_ftc)
ROM=H(-1520.69,1982.88,-1499.30,1999.73)                                  # timber yard
def _rom(M,DT,at,g0,R,Q,col):
    DB=(PAINT,(.045,.048,.053)); [R(.2+i*.45,.26+i*.45,.2,7.0,PAINT,(.42,.43,.44),.02) for i in range(60)]; v=V(M,at,g0)
    v((7.6,-.06,0),(15.2,-.06,0),(12.6,-.06,3.2),(7.6,-.06,3.2),m=GLB); v((7.4,-.04,-.1),(15.6,-.04,-.1),(12.7,-.04,3.4),(7.4,-.04,3.4),m=DB); [R(a,a+.08,.1,3.1,*DB,.09) for a in(7.6,9.4,11.2)]; R(0,27.2,3.4,3.75,*DB,.05); R(17.0,24.5,4.3,5.9,PAINT,(.70,.71,.70),.07); f=face(M,at(-15.6,15.4),at(0,0),g0)[0]; [(f(a,a+1.4,.3,3.0,*DB,.03),f(a+.1,a+1.3,.4,2.9,*GLB,.05)) for a in(12.5,16.5)]
rom=plain(ROM,27.2,[('m',(-20,28,-2,31),('flat',7.1),(METAL,(.56,.57,.58)),[op(21.5,22.7,.05,2.3,'door',color=(.76,.76,.74))],dict(edge=(.07,.075,.08))),('m',(-20,120,31,120),('flat',6.0),(METAL,(.50,.51,.52)),[],dict(edge=(.07,.075,.08)))],_rom)
def timber(M,DT,col):
    """stacks of planks beside the hall, red with white ends, and a wooden fence"""
    at=frame(*ROM); g0=ground(*at(33,8)); import random; r=random.Random(3)
    for i in range(6):
        for k,c in enumerate(((.27,.06,.035),(.38,.26,.15),(.30,.075,.045))):
            y=ground(*at(30.6,3+i*4.2)); prism(M,DT,rect(at,29.4,31.9,1.4+i*4.2,5.0+i*4.2),y+.12+k*.85,y+.86+k*.85,WOOD,c,g0,under=True); [bar(M,at(s,1.38+i*4.2),at(s+.5,1.38+i*4.2),y+.2+k*.85,y+.2+k*.85,.03,.55,PAINT,(.66,.65,.60),g0) for s in(29.6,30.4,31.2)]
        solid(col,rect(at,29.4,31.9,1.4+i*4.2,5.0+i*4.2))
CRA=H(-1481.95,2020.52,-1466.66,2032.76)                                  # tyres
def _cra(M,DT,at,g0,R,Q,col):
    CR=(PAINT,(.66,.56,.27)); DK=(PAINT,(.060,.063,.070)); v=V(M,at,g0); R(0,.9,0,7.4,*CR,.05); R(13.6,19.5,3.1,7.4,PAINT,(.68,.64,.50),.05); v((14.2,-.08,3.3),(18.6,-.08,3.3),(16.6,-.08,7.1),(14.2,-.08,7.1),m=DK); R(2.0,12.6,5.2,6.6,PAINT,(.62,.62,.60),.05); [R(.9+i*.5,.95+i*.5,.1,7.3,PAINT,(.045,.047,.052),.02) for i in range(25)]
    for s in(3,9,15): p=at(s,-12); y=ground(*p); post(M,p,y-.1,y+6.5,.09,PAINT,(.72,.72,.70),g0); solid(col,[p,(p[0]+.1,p[1])])
    for i in range(3): y=ground(*at(21.5,4+i*1.1)); [prism(M,DT,orient(Polygon([(at(21.5,4+i*1.1)[0]+.36*math.cos(a),at(21.5,4+i*1.1)[1]+.36*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]])),y+k*.24,y+k*.24+.22,PAINT,(.025,.025,.027),g0) for k in range(5)]; solid(col,rect(at,21.1,21.9,3.6+i*1.1,4.4+i*1.1))
cra=plain(CRA,19.5,[('m',(-1,21,-1,15.1),('flat',7.4),(METAL,(.070,.073,.080)),[op(1.6,5.0,.05,4.4,'garage',color=(.045,.047,.052)),op(5.8,9.0,.05,3.4,'garage',color=(.045,.047,.052)),op(9.7,12.9,.05,3.4,'garage',color=(.045,.047,.052)),op(14.0,19.0,.1,2.9,sill=0,bars=3,lit=.6,frame=(.03,.032,.036))],{}),('m',(-8,21,15.1,40),('flat',5.0),(METAL,(.50,.51,.52)),[],{}),('m',(-8,-1,-1,15.1),('flat',4.0),(METAL,(.50,.51,.52)),[],{})],_cra)
EDE=H(-1265.95,2253.00,-1283.25,2239.82); YB_=hb('A98A66'); EDR=(TILE,(.150,.088,.062)); MRF=dict(frame=li('5A2328'),lit=.25)
def edelweis(g,M0,DT,g0,zb,col):
    """care home: yellow-brown brick, brown tiles, row of pointed gables with slanted windows, dark-red frames, glazed entrance porch"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,EDE,21.7); GB=[(-59,6.4,9.6),(-48.5,7.0,10.0),(-39,6.4,9.6),(-14,6.2,10.4),(-4.0,6.6,10.8),(7.5,6.8,11.2),(18,6.4,10.6)]
    wn=lambda c:[w(c-1.5,1.3,.8,1.7,bars=1,**MRF),w(c+1.5,1.3,.8,1.7,bars=1,**MRF),w(c-.85,1.2,3.9,2.2,sill=0,**MRF),w(c+.85,1.2,3.9,2.2,sill=0,**MRF)]; flat=[w(c,1.5,z,1.6,bars=1,**MRF) for c in(-54,-43.6,-9.2,1.8,12.9,23.6) for z in(.9,3.9)]
    m((-66,-34.9,-1,14.2),('t',(0,6.4),(7,9.0),(14.2,6.6)),YB_,[q for c,_,_ in GB[:3] for q in wn(c)]+flat[:4],roof=EDR,ov=.35); m((-34.9,-18.6,-1,14.2),('t',(5,6.4),(9.5,8.8),(14.2,6.6)),YB_,[w(c,1.6,z,1.7,bars=1,**MRF) for c in(-32.5,-29,-24.5,-21) for z in(.8,3.9)],roof=EDR,ov=.3); m((-18.6,27,-1,13.6),('t',(0,6.4),(7,9.0),(13.6,6.6)),YB_,[q for c,_,_ in GB[3:] for q in wn(c)]+flat[4:],roof=EDR,ov=.35)
    m((-50,-28,14.2,70),('flat',6.4),YB_,[(sd,t,1.5,z,z+1.6,'win',dict(bars=1,**MRF)) for sd in('s-','s+') for t in(20,28,34,42,52,58) for z in(.9,3.8)]); m((-28,-9,14.2,60),('s',(-28,3.6),(-22,6.6),(-11,3.3)),YB_,[('s+',t,1.5,.9,2.4,'win',dict(bars=1,**MRF)) for t in(24,33,39,46)],roof=EDR,ov=.3); m((-9,27,13.6,30),('flat',3.1),YB_,[])
    v=V(M,at,g0)
    for c,wd,h in GB:                                                      # gables standing out of the long roof
        a,z=wd/2,6.3; v((c-a,-.05,z),(c+a,-.05,z),(c,-.05,h),m=YB_); [v((c+k*(a+.3),-.3,z-.25),(c,-.3,h+.12),(c,7.0,h+.12),(c+k*(a+.3),3.0,z-.25),m=EDR) for k in(-1,1)]; f,q,_=face(M,at(c-a,-.05),at(c+a,-.05),g0); [fan(M,[q(a+r*math.cos(i*math.pi/6),h-1.25+r*math.sin(i*math.pi/6),d) for i in range(12)],PAINT,cc,g0) for r,d,cc in((.34,.03,(.42,.40,.36)),(.25,.05,(.05,.05,.055)))]
        for k in(-1,1): fan(M,[q(a+k*x,y,.03) for x,y in((.25,6.2),(1.45,6.2),(1.45,6.75),(.25,7.6))][::k],PAINT,li('5A2328'),g0); fan(M,[q(a+k*x,y,.05) for x,y in((.33,6.28),(1.37,6.28),(1.37,6.72),(.33,7.45))][::k],*GLB,g0)
    prism(M,DT,rect(at,-33.5,-20,.8,5.2),g0+3.0,g0+3.18,PAINT,li('5A2328'),g0,(GLASS,(.4,.5,.4)),under=True); [(post(M,at(s,1.0),g0-.1,g0+3.0,.14,PAINT,li('5A2328'),g0),solid(col,rect(at,s-.1,s+.1,.9,1.1))) for s in(-33.2,-29,-24.5,-20.3)]; solid(col,g); return 1
def edelsite(M,DT,col):
    """tall beech hedge along the road with an opening, blank sign under a small lantern roof"""
    at=frame(*EDE); g0=ground(*at(0,-14)); 
    for a,b in((-60,-32),(-22,20)): solid(col,rect(at,a,b,-17.6,-16.5))
    y=ground(*at(-30.4,-17)); post(M,at(-30.4,-17),y-.1,y+2.3,.12,WOOD,(.16,.10,.06),g0); bar(M,at(-31,-17),at(-29.8,-17),y+1.2,y+1.2,.06,.7,PAINT,(.70,.70,.66),g0); roofto(M,at,[(-31.1,-17.4),(-29.7,-17.4),(-29.7,-16.6),(-31.1,-16.6)],y-g0+2.1,[(-30.4,-17,y-g0+2.6)],*EDR,g0); solid(col,rect(at,-30.5,-30.3,-17.1,-16.9))
VAB=H(-1116.16,2303.56,-1113.31,2306.12)
def vabo(g,M0,DT,g0,zb,col):
    """showroom for doors: half-round glass front in white frames under a blue-white edge, dark-blue flat hall behind"""
    M=Fine(M0,1.0,1.3); at=frame(*VAB); ln=lambda o:[(-40,6+o-27*.49),(40,6+o+53*.49)]; big=lambda o,up_:Polygon([at(*p) for p in ln(o)]+[at(40,80 if up_ else -60),at(-40,80 if up_ else -60)]).buffer(0); NB=(METAL,(.035,.055,.13)); WH=(PAINT,(.76,.77,.76)); g=g.buffer(0)
    fr_,md,bk_=(max(polys(q),key=lambda p:p.area) for q in (g.intersection(big(0,False)),g.intersection(big(0,True)).intersection(big(2.8,False)),g.intersection(big(2.8,True)))); prism(M,DT,orient(fr_),zb,g0+4.0,PAINT,(.70,.71,.70),g0,FLAT_D); prism(M,DT,orient(md),zb,g0+6.0,*WH,g0,FLAT_D); prism(M,DT,orient(bk_),zb,g0+4.8,*NB,g0,FLAT_D)
    c=list(orient(fr_).exterior.coords); o=at(1.4,13.6); acc=0
    for a,b in zip(c,c[1:]):
        L=math.dist(a,b); m_=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if L<.3 or fr_.buffer(.3).intersection(md).buffer(.35).contains(Point(*m_)): continue
        R=face(M,a,b,g0)[0]; n=max(1,round(L/1.4)); [R(i*L/n+.05,(i+1)*L/n-.05,.35,2.95,*GLB,.03) for i in range(n)]; R(-.03,L+.03,3.05,3.6,PAINT,(.05,.14,.42),.06); R(-.03,L+.03,3.6,4.1,*WH,.07); R(-.02,L+.02,1.6,1.68,*WH,.05)
    for p in((-1113.6,2310.6),(-1110.6,2311.4)): F=frame(*fr(p[0]-.45,p[1]-.12,p[0]+.45,p[1]+.12)); cube(M,DT,F,0,.9,0,.14,2.6,(PAINT,(.70,.71,.70)),g0,col); y=ground(*F(.4,0)); prism(M,DT,rect(F,-.02,.92,-.02,.16),y+1.9,y+2.62,PAINT,(.05,.14,.42),g0)
    for p in((-1111.6,2308.4),(-1109.7,2309.0)): p=W2(*p); post(M,p,ground(*p)-.1,g0+3.1,.12,*WH,g0); solid(col,[p,(p[0]+.1,p[1])])
    solid(col,g); return 1
COC=H(-1068.49,2363.92,-1059.92,2370.67)
def _coc(M,DT,at,g0,R,Q,col):
    [rooflight(M,at,g0,a,a+.9,(1.4,8.2),(2.6,9.3)) for a in(1.6,5.0,8.4)]; R(0,10.9,-.2,.7,PAINT,(.07,.073,.08),.03); [post(M,at(6.9,-.22),g0+1.5+i*.16,g0+1.66+i*.16,.15,PAINT,((.55,.02,.03),(.75,.75,.73),(.03,.08,.40))[i%3],g0) for i in range(5)]
    f=face(M,at(8.0,14.3),at(20.3,14.3),g0)[0]; f(.3,11.8,2.75,3.35,PAINT,(.70,.70,.68),.05)
    for s in(13,17,21): p=at(s,3.5); y=ground(*p); post(M,p,y-.1,y+6,.08,PAINT,(.72,.72,.70),g0); q=at(s+.95,3.5); bar(M,p,q,y+3.7,y+3.7,.03,2.1,PAINT,(.035,.037,.042),g0); solid(col,[p,(p[0]+.1,p[1])])
_aw=dict(arch=1,rise=.45,sill=1,frame=(.03,.032,.036),lit=.2)
coc=plain(COC,10.9,[('m',(-1,12,-1,9.4),('t',(0,7.0),(4.3,10.7),(9.4,6.4)),pt('B9B7B2',PLASTER),[w(c,1.25,3.9,2.2,bars=1,**_aw) for c in(2.0,5.45,8.9)]+[op(.9,3.9,.9,2.5,bars=2,**DKF),op(5.0,6.1,.05,2.5,'door',color=(.05,.052,.056),light=1),w(8.8,1.2,1.0,1.4,bars=1,**DKF)],dict(roof=DKT,ov=.25)),('m',(-1,8.4,9.4,14.3),('flat',2.7),pt('B9B7B2',PLASTER),[],{}),('m',(-1,26,14.3,40),('flat',3.7),(PAINT,(.032,.034,.038)),[op(8.8,12.6,.1,2.6,sill=0,bars=2,**DKF),op(13.0,14.4,.05,2.6,'door',color=(.05,.052,.056),light=1),op(14.9,19.6,.1,2.6,sill=0,bars=3,**DKF)],{})],_coc)
STB=H(-2627.63,2705.19,-2614.59,2715.25)
def _stb(M,DT,at,g0,R,Q,col):
    for a in(3.2,10.0): R(a,a+3.4,.05,2.35,PAINT,(.70,.70,.68),.05); [R(a+.1+i*.42,a+.31+i*.42,.1,2.3,PAINT,(.24,.25,.26),.07) for i in range(8)]; bar(M,at(a-.3,-.08),at(a+3.7,-.08),g0+2.36,g0+2.36,.06,.1,*STL,g0)
    R(7.2,9.4,1.5,2.4,PAINT,(.05,.14,.38),.05); solid(col,rect(at,-9,-2,-3.2,-2.2))
    for s in(17.6,22.4): y=ground(*at(s,-1)); cube(M,DT,at,s-.25,s+.25,-1.25,-.75,1.9,hb('8E5646'),g0,col)
    y=ground(*at(20,-1)); [bar(M,at(17.8,-1),at(22.2,-1),y+z,y+z,.05,.06,*IRON,g0) for z in(.15,1.2)]; [post(DT,at(17.9+i*.18,-1),y+.1,y+1.2+.5*math.sin(i*math.pi/23),.025,*IRON,g0) for i in range(24)]; solid(col,[at(17.8,-1),at(22.2,-1)])
stb=plain(STB,16.5,[('m',(-1,17.5,-1,19.6),('s',(0,2.55),(8.2,3.5),(16.5,2.55)),(CONCRETE,(.40,.405,.40)),[('s-',t,1.0,1.4,2.0,'win',WTF) for t in(4,9,14)],dict(roof=(METAL,(.17,.175,.185)),ov=.3)),('m',(-1,8,19.6,40),('flat',2.4),(CONCRETE,(.40,.405,.40)),[],{})],_stb)
_o=fr(-1769.84,2162.56,-1807.62,2181.57); SCH=sub(_o,-27.3,-13.2,61.7,-13.2); LEN[SCH]=89.0
def school(g,M0,DT,g0,zb,col):
    """primary school: long low wing of red-brown brick with a concrete band, high rows of small white windows between concrete piers, recessed entrance, taller gym on the right and classrooms round the yard"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,SCH,89); BR=hb('8A4F3F'); C_=(CONCRETE,(.46,.455,.43)); HI=lambda c:[op(c-1.75,c+1.75,1.65,2.75,bars=5,rails=(.55,),**WTF)]; cs=[4.0,8.6,16.0,20.6,25.2,29.8,34.4,39.0,49.0,53.6,58.2,62.8,67.4]
    m((-1,71.2,-4,13.3),('flat',3.5),BR,[q for c in cs for q in HI(c)]+[op(42.0,45.4,.05,2.6,sill=0,bars=3,frame=(.42,.43,.44),lit=.5)]+[('t+',c,2.8,.9,2.7,'win',dict(bars=2,rails=(1.1,),**WTF)) for c in range(30,70,4)]+[('s-',t,2.8,1.65,2.75,'win',dict(bars=3,**WTF)) for t in(2,8)])
    m((71.2,91,-1,50),('t',(4.6,5.2),(24.0,6.9),(45,5.2)),BR,[op(a,a+3,3.4,4.6,bars=3,**WTF) for a in(74,79,84)]+[(sd,t,3.0,3.3,4.5,'win',dict(bars=2,**WTF)) for sd in('s-','s+') for t in(14,20,26,32)]+[op(73,74.2,.05,2.3,'door',color=(.42,.43,.44))],roof=FLAT_D,ov=.2,edge=(.45,.45,.43))
    m((3,28,13.3,48.6),('flat',7.0),BR,[('s+',t,3.2,z,z+1.7,'win',dict(bars=2,rails=(1.1,),**WTF)) for t in(17,22,27,32,37,42) for z in(1.0,4.3)]+[('s-',t,3.0,z,z+1.7,'win',dict(bars=2,rails=(1.1,),**WTF)) for t in(18,24,30,36) for z in(1.0,4.3)]); m((3,30,48.6,60),('flat',4.0),BR,[]); 
    for a,b_,t in((0,12.7,-2.0),(12.7,41.3,.45),(46.1,70.8,-.15)): f=face(M,at(a,t),at(b_,t),g0)[0]; l=b_-a; f(0,l,3.0,3.45,*C_,.06); f(0,l,-.2,.35,*C_,.04)
    for c in cs: t=-2.0 if c<12.7 else .45 if c<41.3 else -.15; f=face(M,at(c-2.3,t),at(c+2.3,t),g0)[0]; [f(x,x+.32,.35,3.0,*C_,.07) for x in(0,4.28)]
    f=face(M,at(41.3,6.7),at(46.1,6.7),g0)[0]; f(.5,4.3,2.62,3.0,PAINT,(.62,.62,.60),.04); prism(M,DT,rect(at,41.3,46.1,-1.4,6.6),g0+3.0,g0+3.3,*C_,g0,under=True)
    for k in(-.35,.35): bar(M,at(91.0-.6,30+k),at(90.4+.02,30+k),g0+1,g0+1,.05,6,*STL,g0) if 0 else 0
    solid(col,g); return 1
# ================= small places outside
def shrine(M,DT,col):
    """wayside shrine on the Baalsesteenweg: cement pillar with a barred arched niche under a little red-tiled roof"""
    at=frame(*fr(-2442.1,2854.9,-2441.1,2854.3)); g0=ground(*at(.5,0)); G_=(CONCRETE,(.33,.33,.32)); L=1.1; prism(M,DT,rect(at,-.25,L+.25,-.5,1.2),g0-.2,g0+.18,*G_,g0); prism(M,DT,rect(at,0,L,0,1.0),g0+.18,g0+2.15,*G_,g0); v=V(M,at,g0)
    [v((-.02,t,2.15),(L+.02,t,2.15),(L/2,t,2.62),m=G_) for t in(0,1.0)]; [v((L/2+k*(L/2+.16),-.14,2.05),(L/2+k*(L/2+.16),1.14,2.05),(L/2,1.14,2.72),(L/2,-.14,2.72),m=(TILE,(.27,.085,.052))) for k in(-1,1)]
    f,Q,_=face(M,at(0,0),at(L,0),g0); f(.12,.98,.8,2.02,PAINT,(.74,.74,.71),.03); a=lambda w_,z0,z1:[(L/2-w_,z0),(L/2+w_,z0)]+[(L/2+w_*math.cos(i*math.pi/8),z1+w_*math.sin(i*math.pi/8)) for i in range(9)]; fan(M,[Q(*p,.045) for p in a(.28,1.0,1.62)],PAINT,(.035,.04,.06),g0); [bar(M,at(L/2+x,-.07),at(L/2+x+.02,-.07),g0+1.0,g0+1.0,.02,.85,*IRON,g0) for x in(-.2,-.07,.06,.19)]; f(L/2-.07,L/2+.07,1.1,1.55,PAINT,(.35,.42,.62),.05)
    p=at(2.3,.2); y=ground(*p); post(M,p,y-.1,y+1.0,.08,*STL,g0); q=rect(at,2.05,2.55,0,.4); prism(M,DT,q,y+.95,y+1.5,PAINT,(.45,.02,.03),g0,under=True); solid(col,q); solid(col,rect(at,-.25,L+.25,-.5,1.2)); [bush(DT,at,-.7+i*.55,-.2 if i in(0,4) else -.45,0,.2,.35,(.5,.45,.1) if i%2 else (.45,.06,.14),g0,i) for i in(0,4)]
def chapel(M,DT,col):
    """white brick chapel between two lanes: stepped front gable with a small bell pier, red-brown tiles, dark arched niche, grey steps"""
    at=frame(*fr(-1442.4,3125.2,-1445.6,3125.2)); g0=ground(*at(1.6,1)); L,D,e,rz=3.2,3.6,2.7,4.3; WB=(PAINT,(.77,.77,.74)); RT=(TILE,(.20,.085,.055)); BK=(PAINT,(.045,.046,.05)); q=rect(at,0,L,0,D); wall_=lambda a,b,top:wall(M,DT,at(*a),at(*b),g0-.3,[(u*math.dist(a,b),g0+z) for u,z in top],BRICK_B,(.97,.97,.97),[],g0)
    prism(M,DT,q,g0-.3,g0+e,*WB,g0); v=V(M,at,g0); v((0,D,e),(L,D,e),(L/2,D,rz),m=WB); [v((L/2+k*(L/2+.2),.3,e-.2),(L/2+k*(L/2+.2),D+.2,e-.2),(L/2,D+.2,rz+.06),(L/2,.3,rz+.06),m=RT) for k in(-1,1)]; sgable(M,DT,at,g0,L,e,rz+.35,4,WB,hb('9A5A46'),t=-.04,th=.34)
    prism(M,DT,rect(at,L/2-.34,L/2+.34,-.05,.32),g0+rz+.3,g0+rz+1.15,*WB,g0,hb('9A5A46')); f,Q,_=face(M,at(0,-.04),at(L,-.04),g0); f(L/2-.17,L/2+.17,rz+.5,rz+.95,*BK,.04); p=at(L/2,.13); post(M,p,g0+rz+1.15,g0+rz+1.95,.045,*IRON,g0); bar(M,at(L/2-.2,.13),at(L/2+.2,.13),g0+rz+1.65,g0+rz+1.65,.04,.045,*IRON,g0)
    a=lambda w_,z0,z1:[(L/2-w_,z0),(L/2+w_,z0)]+[(L/2+w_*math.cos(i*math.pi/8),z1+w_*math.sin(i*math.pi/8)) for i in range(9)]; fan(M,[Q(*p,.03) for p in a(.75,.5,1.75)],*hb('9A5A46'),g0); fan(M,[Q(*p,.05) for p in a(.6,.5,1.75)],PAINT,(.028,.03,.036),g0); [f(L/2+x-.012,L/2+x+.012,.5,2.2,*IRON,.08) for x in(-.4,-.2,0,.2,.4)]; f(L/2-.1,L/2+.1,.95,1.6,PAINT,(.40,.50,.68),.06)
    for a_,b_ in(((0,-.04),(L,-.04)),((L,0),(L,D)),((L,D),(0,D)),((0,D),(0,0))): r=face(M,at(*a_),at(*b_),g0)[0]; r(0,math.dist(a_,b_),-.2,.35,*BK,.03)
    [prism(M,DT,rect(at,.5-.2*(1-i),L-.5+.2*(1-i),-.9+.4*i,0),g0-.2,g0+.16*(i+1),*CNC,g0) for i in(0,1)]; solid(col,rect(at,0,L,-.9,D)); solid(col,bench(M,(-1447.2,3123.0),(.25,.97),back=False)); [potted(M,DT,at,s,-.5,.6,.22,g0,(.40,.17,.09),(.45,.08,.14),False,int(s*5)) for s in(-.35,L+.35)]
def playground(M,DT,col):
    """playground at the Vissendijk: play tower with a blue slide, swings, red shed, black mesh fence"""
    at=frame(*fr(-1868,2684,-1850,2672)); g0=ground(*at(9,6)); WD=(WOOD,(.30,.20,.11)); BL=(PAINT,(.03,.16,.45))
    cube(M,DT,at,7.0,9.2,5.0,7.2,.12,WD,g0,None,1.45); [post(M,at(s,t),ground(*at(s,t))-.1,g0+2.9,.12,*WD,g0) for s in(7.05,9.15) for t in(5.05,7.15)]; roofto(M,at,[(6.8,4.8),(9.4,4.8),(9.4,7.4),(6.8,7.4)],2.85,[(8.1,6.1,3.8)],PAINT,(.42,.05,.04),g0); [bar(M,at(*a),at(*b),g0+2.2,g0+2.2,.05,.08,*WD,g0) for a,b in(((7,5),(7,7.2)),((7,7.2),(9.2,7.2)))]
    v=V(M,at,g0); v((9.2,5.7,1.55),(12.4,5.7,.25),(12.4,6.4,.25),(9.2,6.4,1.55),m=BL); [bar(M,at(9.2,t),at(12.4,t),g0+1.55,g0+.25,.05,.18,*BL,g0) for t in(5.7,6.4)]; [bar(M,at(6.3+.12*i,5.5),at(6.3+.12*i,6.7),g0+.25*i,g0+.25*i,.06,.06,*WD,g0) for i in range(6)]; solid(col,rect(at,6.3,12.4,5.0,7.2))
    for s in(2.2,6.0): [bar(M,at(s,9+k*1.1),at(s,9+k*.05),g0,g0+2.3,.09,.09,*WD,g0) for k in(-1,1)]
    bar(M,at(2.1,9),at(6.1,9),g0+2.3,g0+2.3,.1,.1,*WD,g0); [(bar(M,at(c-.22,9),at(c+.22,9),g0+.5,g0+.5,.18,.04,*BLR,g0),[post(DT,at(c+x,9),g0+.52,g0+2.3,.02,*STL,g0) for x in(-.2,.2)]) for c in(3.3,4.9)]; solid(col,[at(2.2,9),at(6,9)])
    cube(M,DT,at,14.5,17,9.5,11.6,2.2,(WOOD,(.27,.05,.035)),g0,col); solid(col,bench(M,pos(fr(-1868,2684,-1850,2672),4,2.2),(1,.0)))
def roygaerden(M,DT,col):
    """terrace of the brasserie at the pond: tables under parasols, wooden fishing platforms, lifebuoy"""
    F=fr(-1914,3141,-1903,3137); at=frame(*F); g0=ground(*at(5,2)); [(parasol(M,at,s,t,1.5,2.7,(.62,.58,.46),g0),seats(M,at,s+.1,t+.5,g0),solid(col,rect(at,s-.9,s+.9,t-.2,t+.9))) for s,t in((2.0,3.5),(6.0,3.5),(10.0,3.5),(4.0,7.5),(8.0,7.5))]
    p=at(12.5,1.5); y=ground(*p); post(M,p,y-.1,y+1.5,.09,*WPB,g0); disc(M,lambda s,t:at(s,t),g0,12.5,1.5,1.25,.34,(PAINT,(.55,.10,.03)),.06); solid(col,[p,(p[0]+.1,p[1])])
def meren(M,DT,col):
    """by the ponds of De Meren: benches along the water, swing frame, blank board"""
    g0=ground(*W2(-2612,2180)); [solid(col,bench(M,(x,z),d)) for x,z,d in((-2645,2232,(.70,.71)),(-2630,2250,(.70,.71)),(-2597,2222,(-.6,-.8)))]
    at=frame(*fr(-2560,2166,-2554,2163)); y=ground(*at(3,0)); [bar(M,at(s,k*1.1),at(s,k*.05),y,y+2.3,.09,.09,WOOD,(.30,.20,.11),g0) for s in(0,5) for k in(-1,1)]; bar(M,at(-.1,0),at(5.1,0),y+2.3,y+2.3,.1,.1,WOOD,(.30,.20,.11),g0); [(bar(M,at(c-.22,0),at(c+.22,0),y+.5,y+.5,.18,.04,*BLR,g0),[post(DT,at(c+x,0),y+.52,y+2.3,.02,*STL,g0) for x in(-.2,.2)]) for c in(1.6,3.4)]; solid(col,[at(0,0),at(5,0)])
def poles(M,DT,col):
    """crossing of the Liersesteenweg with the Haltestraat: signals on black and yellow posts"""
    g0=ground(*W2(-1080,2338))
    for x,z,(a,b) in SIG:
        p=W2(x,z); y=ground(*p); [post(M,p,y-.1+i*.5,y+.4+i*.5,.12,PAINT,(.62,.45,.03) if i%2 else (.03,.03,.033),g0) for i in range(6)]; q=(p[0]+a*.13,p[1]-b*.13); prism(M,DT,orient(Polygon([(q[0]+i*.15,q[1]+j*.15) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])),y+2.2,y+3.15,PAINT,(.025,.025,.027),g0,under=True)
        for k,c in enumerate(((.02,.35,.12),(.10,.07,.01),(.10,.01,.01))): bar(M,(q[0]+a*.17+b*.08,q[1]-b*.17+a*.08),(q[0]+a*.17-b*.08,q[1]-b*.17-a*.08),y+2.28+k*.3,y+2.28+k*.3,.03,.18,PAINT,c,g0)
        solid(col,[p,(p[0]+.12,p[1])])
SIG=[(-1118.5,2323.0,(-.55,.83)),(-1106.5,2347.5,(.8,.6)),(-1122.5,2350.5,(.6,-.8)),(-1094.0,2333.5,(-.6,.8))]
KER=fr(-1704.5,2444.0,-1744.0,2472.0)                                     # cemetery: s along the Kerkstraat, t southwards
def kerkhof(M,DT,col,part):
    """cemetery behind the old brick wall with tiles on top: double rows of dark stones, straight path, lawn"""
    import random
    at=frame(*KER); g0=ground(*at(24,10)); r=random.Random(11+part); BR=hb('8A4C3C'); TL=(TILE,(.23,.095,.055)); STN=((.10,.10,.105),(.16,.16,.165),(.24,.23,.22),(.30,.29,.27),(.07,.07,.075))
    def grave(s,t,k):
        y=ground(*at(s,t)); c=STN[r.randrange(5)]; prism(DT,DT,rect(at,s-.42,s+.42,*sorted((t+k*.18,t+k*1.95))),y-.05,y+.18+.1*r.random(),STONE,c,g0); prism(M,DT,rect(at,s-.40,s+.40,*sorted((t+k*.05,t+k*.18))),y,y+.7+.45*r.random(),STONE,c,g0); r.random()<.10 and bush(DT,at,s,t+k*1.2,.25,.15,.2,((.35,.05,.12),(.5,.4,.08),(.25,.08,.3),(.5,.5,.48))[r.randrange(4)],g0,r.randrange(99))
    rows=[(2.5,4.6,21),(8,5,21.5),(13.5,5.2,21.8),(19,5.6,21.2),(24,5.8,21),(29,6.4,21)] if part==0 else [(34.3,6.4,20.4),(39.6,6.6,20.4),(45.8,7.6,20),(51.6,8,20),(3.6,26.5,45),(9.2,26.5,45),(15,26.5,45)]
    for t,a,b in rows: [grave(a+i*1.12,t,k) for k in(-1,1) for i in range(int((b-a)/1.12)) if r.random()<.88]
    W=[[(22.0,-5.2),(0,-4.8),(-1.8,-2),(-.2,20),(1.0,40),(2.4,57)],[(24.9,-5.2),(47.2,-4.6),(48.2,20),(48.8,40),(49,59.6),(42.6,60),(2.4,57)]][part]
    for a,b in zip(W,W[1:]):
        n=max(1,round(math.dist(a,b)/5)); P=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]; solid(col,[at(*a),at(*b)])
        for p,q in zip(P,P[1:]):
            y=min(ground(*at(*p)),ground(*at(*q))); u=np.array(q)-p; u=u/np.linalg.norm(u); v=np.array((-u[1],u[0])); k=lambda h:orient(Polygon([at(*(np.array(x)+v*o*h)) for x,o in((p,-1),(q,-1),(q,1),(p,1))])); prism(M,DT,k(.15),y-.4,y+1.95,*BR,g0); pr=lambda x,o,z:P3(*at(*(np.array(x)+v*o)),y+z)
            [fan(M,[pr(p,o*.30,1.9),pr(q,o*.30,1.9),pr(q,0,2.18),pr(p,0,2.18)],*TL,g0,True) for o in(-1,1)]; prism(M,DT,rect(at,p[0]-.24,p[0]+.24,p[1]-.24,p[1]+.24),y-.4,y+1.95,*BR,g0)
    if part==0:
        y=ground(*at(23.4,-5.2)); IG=(PAINT,li('222624'))
        for s in(22.0,24.9): q=rect(at,s-.35,s+.35,-5.55,-4.85); prism(M,DT,q,y-.3,y+2.5,*BR,g0); roofto(M,at,[(s-.45,-5.65),(s+.45,-5.65),(s+.45,-4.75),(s-.45,-4.75)],y-g0+2.5,[(s,-5.2,y-g0+2.95)],*TL,g0); solid(col,q)
        for s0,s1 in((22.4,22.5),(24.5,24.4)): [bar(M,at(s0,-5.1),at(s1,-3.8),y+z,y+z,.04,.05,*IG,g0) for z in(.12,.9,1.5)]; [post(DT,at(s0+(s1-s0)*i/9,-5.1+1.3*i/9),y+.05,y+1.7,.025,*IG,g0) for i in range(10)]; solid(col,[at(s0,-5.1),at(s1,-3.8)])
    else: solid(col,bench(M,pos(KER,30,24),(-1,0))); [bush(DT,at,37.5+1.2*math.sin(t*.4),t,0,.5,1.0,(.06,.12,.035),g0,int(t)) for t in range(30,46,2)]
def redcross(M,DT,col):
    """red cycle strips across the junction with the Peuterstraat"""
    for a,b in(((-2454.5,2864.6),(-2437.6,2855.6)),((-2450.6,2871.4),(-2433.8,2861.8))): F=fr(*a,*b); paving(M,frame(*F),0,math.dist(a,b),-.9,.9,CONCRETE,(.36,.085,.075),ground(*W2(*a)),.04)
# ================= lists
BUILD={2781413:church,2780752:hal,7124276:bib,7710998:kpl,7124294:kerkblok,5775333:apo,7740146:dyk,7740130:arg,355975:slab(3.3,(PAINT,(.035,.037,.042))),355983:slab(3.1,(PAINT,(.70,.71,.70))),2781464:mar,2781463:oxf,355954:carport,2781453:paz,6490962:turf,2780818:nbe,2780714:carr,2780716:friet,2780711:oka,5023810:frt,
 2781449:gim,2781448:una,2781447:bnu,2781446:gem,6553476:beg,2781419:bro,2781420:cha,5023828:pra,2781442:dons,2781278:pst,2780742:teg,2781189:hup,2781180:luc,2779308:sna,2780501:ftc,2781091:rom,6820742:cra,5023804:edelweis,2781050:vabo,5957833:coc,6553479:stb,5023803:school}
_at=lambda f,*k:lambda *a:f(*a,*k)
SITES={-2:(pos(CHU,12,-6),lawn),-3:((-1878,2520),square),-4:((-1874,2574),witblok),-5:((-1659.2,2648.5),memorial),-6:(pos(ROM,30,14),timber),-7:(pos(EDE,-20,-17),edelsite),-8:((-2441.6,2854.6),shrine),-9:((-1444,3127),chapel),-10:((-1859,2677),playground),-11:((-1908,3137),roygaerden),-12:((-2612,2180),meren),-13:((-1108,2336),poles),-14:(pos(KER,12,15),_at(kerkhof,0)),-15:(pos(KER,30,30),_at(kerkhof,1)),-16:((-2444,2863),redcross)}
# ground, green, parked cars around the pinned places
PAVED=[(SQ,-8,30,-5,28),(fr(-1112.0,2308.6,-1109.4,2309.3),.2,2.5,-9,0),(APO,-1,16,-4,0),(DYK,0,21,-4,0),(ARG,0,36,-6,0),(OXF,0,7,-3,0),(MAR,0,23,-3.4,0),(TUR,0,15.3,-3,3.3),(WBL,0,33,-1.8,0),(FRI,-4,12,-6.5,0),(OKA,0,22,-10,0),(FRT,-1,10,-6,0),(GIM,0,4,-2.5,0),(UNA,0,7,-2.5,0),(UNS,0,11,-3.6,0),(BNU,0,10,-3,0),(GEM,0,7.6,-4,0),(BEG,0,31,-16,0),(BRO,0,16,-4.6,0),(PRA,0,17,-4,0),(DON,-6,23.6,-4,0),(PST,0,12.8,-9,0),(TEG,0,7.6,-3,0),(HUP,0,16,-7,0),(LUC,0,21,-4,0),(FTC,0,14.9,-6,0),(CRA,0,20,-10,0),(ROM,0,27,-10,0),(COC,11,24,0,14.2),(COC,0,11,-2,0),(STB,0,24,-4,0),(HAL,-4,16.7,-9,0),(KPL,0,26,-2.5,0),(SCH,41,46.5,-4,6.5),(KER,22.4,24.5,-9,-5)]
NOCAR=[(F,s,-5,r_) for F,s,r_ in((APO,7,12),(DYK,10,14),(ARG,18,20),(OXF,3,8),(MAR,12,12),(TUR,8,11),(WBL,16,18),(FRI,4,9),(OKA,8,10),(FRT,5,9),(GIM,2,6),(UNA,4,8),(UNS,5,9),(BNU,5,9),(GEM,4,8),(BRO,8,11),(PRA,8,10),(DON,8,14),(PST,6,8),(TEG,4,7),(HUP,8,9),(LUC,10,11),(SNA,10,12),(FTC,8,10),(CRA,9,9),(ROM,13,12),(COC,6,8),(STB,9,9),(HAL,8,9),(SCH,43,9))]+[(SQ,13,12,24),(CHU,10,-12,18),(KER,23.4,-7,9),(MEM,1,0,7),(fr(-1444,3124,-1443,3124),0,0,9),(fr(-2442,2856,-2441,2856),0,0,9)]
def _green():
    P=lambda F,s,t,r_:(*pos(F,s,t),r_); hedges=[(-1868.5,2488.2,-1846,2506,.55,.6),(*pos(CHU,25,1),*pos(CHU,25,19),.6,.6),(-1447.6,3132.5,-1441.2,3132.5,1.7,.8),(*pos(WBL,1,-2.6),*pos(WBL,27,-2.6),.7,1.1),(*pos(EDE,-60,-17),*pos(EDE,-32,-17),2.4,1.1),(*pos(EDE,-22,-17),*pos(EDE,20,-17),2.4,1.1),(*pos(STB,-9,-2.7),*pos(STB,-2,-2.7),2.3,1.0)]; trees=[]
    trees+=[(x,z,7.5+(i%3)*.5,1.4,0) for i,(x,z) in enumerate(((-1873,2501.2),(-1865.7,2509.4),(-1855.9,2520.5),(-1865.2,2498.5),(-1888.5,2530),(-1883.3,2497.4),(-1868.5,2537.5)))]          # hornbeams on the square
    trees+=[(x+.13,z+.0,3.7,.95,0) for x,z in((-1879.9,2510.8),(-1875,2511.7),(-1883.7,2514.1),(-1884.1,2518.4),(-1877.7,2526.6),(-1873,2527),(-1869.2,2523.6),(-1868.6,2518.8))]
    trees+=[(*pos(CHU,28,46),14,5,0),(*pos(CHU,20,-13),6,1.6,0),(*pos(CHU,8,-15),6,1.6,0),(*pos(CHU,14,-26),6,1.5,0)]+[(*pos(BEG,s,-9.3),4.6,1.3,0) for s in(3,10,17,24)]+[(-1447.8,3130.6,12,3.6,0),(-1439.6,3129.5,12,3.4,0),(-2438.2,2850.2,11,3.6,0),(-1666,2653.5,11,3.4,0),(-1652.8,2645.5,11,3.4,0),(-1871,2688,10,3,0),(-1848,2682,10,3,0)]
    clears=[P(F,s,t,r_) for F,s,t,r_ in((APO,3,-4,5),(APO,12,-4,5),(DYK,5,-4,6),(DYK,16,-4,6),(ARG,6,-5,7),(ARG,18,-5,7),(ARG,30,-5,7),(OXF,3,-3,4),(MAR,6,-3,5),(MAR,17,-3,5),(TUR,4,-3,5),(TUR,12,-3,5),(FRI,4,-4,7),(OKA,4,-6,7),(OKA,15,-6,7),(FRT,4,-4,6),(GIM,2,-3,4),(UNA,4,-3,5),(UNS,5,-3,6),(BNU,5,-3,6),(GEM,4,-3,6),(BEG,8,-5,6),(BEG,22,-5,6),(BRO,4,-3,5),(BRO,12,-3,5),(CHA,3,-3,4),(PRA,4,-3,5),(PRA,13,-3,5),(DON,-3,-3,6),(DON,8,-3,6),(DON,18,-3,6),(PST,6,-5,8),(TEG,4,-3,5),(HUP,5,-4,6),(HUP,14,-4,5),(LUC,5,-4,6),(LUC,16,-4,6),(SNA,5,-5,7),(SNA,16,-5,7),(FTC,6,-4,5),(FTC,12,-4,5),(ROM,5,-5,7),(ROM,20,-5,7),(ROM,31,14,6),(CRA,5,-6,7),(CRA,16,-6,7),(COC,5,-3,5),(COC,16,6,7),(STB,4,-3,5),(STB,13,-3,5),(HAL,4,-5,6),(HAL,13,-5,6),(KPL,6,-3,5),(KPL,18,-3,5),(BIB,6,-4,6),(BIB,18,-4,6),(BIB,29,-4,5),(KLA,8,-3,5),(KLA,28,-3,5),(CHU,10,-6,8),(CHU,2,-22,3),(EDE,-50,-6,7),(EDE,-27,-6,8),(EDE,0,-6,8),(EDE,16,-6,8),(SCH,46,-3,6),(VAB,2,-6,7),(VAB,-12,2,5))]
    clears+=[P(WBL,s,t,7) for s in(3,12,21,30) for t in(-2,7)]+[P(WBL,25,19,8)]+[P(SCH,s,-3,5) for s in range(4,90,9)]+[P(SCH,s,24,8) for s in range(36,70,10)]+[P(KER,s,t,6.5) for s in range(4,48,9) for t in range(1,56,9)]+[P(SQ,s,t,6) for s in(0,8,16,24) for t in(1,10,19,27)]
    clears+=[(-1659.2,2648.5,4.5),(-1444,3127,3.2),(-1444,3121.5,3.4),(-2441.6,2855.5,2.6),(-1859,2677,8),(-1908,3137,8),(-2557,2164,5)]
    return hedges,[t for t in trees if t[2]],[tuple(map(float,q)) for q in clears]
GREEN=_green()
PATHS=[]
SLABS=['Dorpsstraat','Betekomsesteenweg','Baalsesteenweg','Mechelbaan','Sleutelbaan','De Bruynlaan','Cardijnlaan','Dreef','Kleinesteenweg','Pandhoevestraat']
WIRED=['Mechelbaan','Sleutelbaan','Puttestraat','Kleinesteenweg','Pandhoevestraat','Raamstraat','Remerstraat','Zandstraat','Veldstraat','Goreweg','Vijversstraat']
CENTRE=['Liersesteenweg']
SECOND=['Liersesteenweg','Puttestraat','Raamstraat','Baalsesteenweg']
_p=lambda name,F,s,kind,t=2.0:dict(name=name,**dict(zip('xz',(round(v,1) for v in pos(F,s,t)))),kind=kind)
PLACES=[_p('Bibliotheek',BIB,17,'library'),dict(name='Oorlogsmonument',x=-1659.2,z=2648.5,kind='memorial'),dict(name='Begraafplaats Begijnendijk',**dict(zip('xz',(round(v,1) for v in pos(KER,23.4,-2)))),kind='cemetery'),_p('Frietkiosk',FRI,3,'fast_food',.5)]
_m=lambda F,s,t=2.0,**k:dict(x=round(pos(F,s,t)[0],1),z=round(pos(F,s,t)[1],1),**k)
MOVED={'Argenta':_m(ARG,15.4),"Apotheek 't Begijntje":_m(APO,11.4),'Huisartsenpraktijk De Dijk':_m(DYK,10.6),'Turf Café':_m(TUR,7,4),'St. Mary':_m(MAR,17.8),'Oxfam':_m(OXF,4.8),'Parochiezaal':_m(PAZ,5.1),'Carrefour Express':_m(CAR,7.4),'Okay':_m(OKA,11),"'t Frituurke":_m(FRT,4.2),'Unal Snacks':_m(UNS,5,1),'BENU':_m(BNU,3.8),'De Begijn':_m(BEG,15.2),'Evenementenzaal Het Brouwershofke':_m(BRO,8.9),'Groepspraktijk Begijnendijk':_m(PRA,3.7),'Bakkerij Dons (Begijnendijk)':_m(DON,9.2),'Bpost Begijnendijk':_m(PST,5.6),'Tegeltrend':_m(TEG,4.7),'Kinderdagverblijf Hupskadee':_m(HUP,5.6),"L'air et L'eau":_m(LUC,11.4),"' t Snackhuis":_m(SNA,3.8),'Fritcorner':_m(FTC,6),'Houthandel Van Rompaey':_m(ROM,11),'Banden Crauwels':_m(CRA,16),'Edelweis':_m(EDE,-27,2),'Vabo':_m(VAB,1,3),'De Cock Projects':_m(COC,13.7,16),'Stal de Meeren':_m(STB,8),'Gemeentehuis Begijnendijk':_m(HAL,13,1),'De Puzzel':_m(SCH,43.7,8),'Sint-Luciakerk':_m(CHU,12.6,2)}
GONE=()

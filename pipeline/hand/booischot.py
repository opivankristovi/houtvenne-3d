"""Booischot: everything set by hand. Names and coordinates (x east, z south of the church of Houtvenne, in metres) as in hand/README.md."""
START=(-2100,-1201)                                                     # Dorpsstraat at the church square
# waypoints; the shortest way over the streets is filled in
RIDES=[('dorp','Round the village',[(-2100,-1201),(-2230,-1140),(-2350,-1075),(-2570,-1038),(-2680,-1060),(-2620,-1262),(-2715,-1300),(-2750,-1335),(-2865,-1370),(-2870,-1540),(-2820,-1615),(-2765,-1725),(-2530,-1592),(-2180,-1435),(-2110,-1300),(-2075,-1250),(-2040,-1225),(-2100,-1201)]),
 ('sport','To the sports park',[(-2100,-1201),(-2350,-1075),(-2570,-1038),(-2660,-930),(-2860,-895),(-3000,-875),(-2985,-650),(-2970,-470),(-3130,-185)]),
 ('zuid','Lanes of the south',[(-2100,-1201),(-2040,-1225),(-1945,-1228),(-1915,-1070),(-1875,-980),(-1970,-800),(-1995,-670),(-2050,-555),(-2280,-625),(-2365,-690),(-2350,-1075),(-2230,-1140),(-2100,-1201)]),
 ('oost','On the way to Houtvenne',[(-2100,-1201),(-2040,-1225),(-1940,-1228),(-1800,-1215),(-1580,-1157)])]
PIGEONS=16
# hidden places: id: (x, z, radius or 0, name, sentence, clue)
SECRET={
 'maria':(-2839.5,-1767.5,0,'The Mariakapel','A steep brick gable with a blue niche, on a small green triangle.','Three roads meet west of the village. Look for a roof that almost touches the grass.'),
 'bos':(-1757,-1791,0,'The chapel in the wood','Eight walls of brick and rough timber, with coloured panes.','Leave the Hofdreef before the castle and follow the path into the trees.'),
 'gate':(-2178,-1438,0,'The gate of the Hofdreef','Black iron leaves at the start of the old castle lane.','Every castle has a lane. This one starts in the Ter Laken, beside the farm.'),
 'cross':(-1755.2,-1277.9,0,'The cross of the cemetery','A calvary at the end of a straight path.','Go through the brick gate posts on the way to Houtvenne and keep straight on.'),
 'diamond':(-2925,-318,30,'The baseball diamond','Clay, four white bases and a very Belgian sky.','Behind the running track, people play a sport from across the ocean.'),
 'play':(-2786,-1420,14,'The playground under the chestnuts','A slide, two swings and a lot of shade.','Winterheide has a green heart. Listen for the swings.')}
TEXT={
 'Sint-Salvatorkerk':('The parish church, with a brick tower that you can see from far away.','Church of Saint Salvator'),
 'Hof Ter Laken':('A brick castle with towers, at the end of a long lane.','Castle Hof Ter Laken'),
 'Brasserie Hof Ter Laken':('The old castle farm, now a place to eat and drink.',),
 'Feestzaal De Kasteelhoeve':('A closed farmyard with a red and white gate.','De Kasteelhoeve'),
 'Vrije Basisschool Booischot':('The primary school in the Ter Laken.','Primary school Booischot'),
 'GO! Freinetschool Triangel Booischot':('A school under a zigzag roof.','Freinet school Triangel'),
 'Wijkschool Booischot':('The small school of the southern hamlet.','Neighbourhood school'),
 'Parochiezaal Booischot':('The hall of the parish, a few steps from the church.','Parish hall'),
 'Chiro Booischot':('The youth movement has its rooms round this yard.',),
 'KVC Booischot':('The football club: two pitches and a canteen in between.',),
 'Sporthal De Lichten':('The sports hall, next to the running track.','Sports hall De Lichten'),
 'Jims':('A gym in a long low hall.',),
 'Begraafplaats Booischot':('The cemetery, behind a Gothic gate.','Cemetery'),
 'Boekenkastje':('Take a book, leave a book.','The little book case'),
 'Bread':('Fresh bread from a machine, day and night.','Bread machine'),
 "Frituur 't Dorp":('Chips in the shadow of the church.',),
 'Frituur Monty':('Chips behind a yellow wall.',),
 'De Chef':('Chips with a terrace, on the western side of the Dorpsstraat.',),
 'Brouwershuis':('The house of the brewer, now a café.',),
 "Café 't Vermaak":('A cream-coloured café front with a balcony.',),
 'Eetcafe Victoria':('A corner of the Dorpsstraat with a terrace.',),
 'Oud Gemeentehuis':('The town hall from the time when Booischot was a municipality of its own.','The old town hall'),
 'Huys10':('A stately house with two curved gables.',),
 'Station St. Salvador':('Fuel, a car wash and a small shop.',),
 'Apotheek Hendriks':('The pharmacy in the middle of the Dorpsstraat.','Pharmacy Hendriks'),
 'Apotheek Peeters':('The pharmacy in the dark brick block.','Pharmacy Peeters'),
 'Huisarts & Co':('Doctors and physiotherapists in a low pale building.',),
 'Oogartsenpraktijk HOB':('The eye doctor, under two small gables.','Eye clinic'),
 'Dageraad':('The bakery on the corner of the Pleinstraat.','Bakery Dageraad'),
 'Broodhuisje':('Bread under an arch.',),
 'Beenhouwerij Meys':('The butcher on the corner.','Butcher Meys'),
 'Petcomfort':('Everything for animals, under green shingles.',),
 "Kinderdagverblijf 't Heiveldje":('Day care behind a hedge.','Day care Het Heiveldje')}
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
CR_=(STONE,(.50,.48,.42)); GOLD=(PAINT,(.62,.44,.10)); RDD=(.38,.030,.022); IRON=(PAINT,(.035,.035,.04)); IRG=(PAINT,(.022,.032,.026)); BST=(STONE,(.24,.25,.255))
CHU=fr(-2098.37,-1224.06,-2096.89,-1220.03)                  # s southwards along the west front, t eastwards along the nave
def church(g,M0,DT,g0,zb,col):
    """Sint-Salvatorkerk, 1856-1863: red-brown brick on a high stone foot, west tower with octagonal belfry and spire, gabled bays beside it, aisles, transept, many-sided choir"""
    M=Fine(M0,1.0,1.5); at=frame(*CHU); BR=hb('9B6345'); PL=(STONE,(.46,.445,.40)); CP=CR_; SL=(SLATE,(.080,.088,.100)); GUT=(PAINT,li('8E4634')); P=lambda s,t,z:P3(*at(s,t),g0+z); PH=1.35
    walls_,fin,low=mason(M,DT,at,g0,zb,BR,PL,CP); walls=lambda *a,**k:walls_(*a,**{'plinth':PH,**k}); sl=lambda *p,m=SL:fan(M,[P(*q) for q in p],*m,g0,True)
    W_=lambda u,wd,a,b,**o:(u,wd,a,b,dict(depth=.30,**o)); cx=8.8; n0,n1=4.35,13.25; ez,rz=14.4,19.2; k=(rz-ez)/(cx-n0); ai,ao=10.35,8.15; w0,w1=-.45,17.95; T0,T1=17.9,25.6; tm=(T0+T1)/2; s0,s1=-1.0,18.6; CE=38.4
    def trac(a,b,items):
        """stone tracery: mullions, two small arches and a ring in the head of a window; items (middle, width, foot, head, lights)"""
        f,Q,N=face(M,at(*a),at(*b),g0)
        for c,wd,z0,z1,n in items:
            r=min(wd*.85,(z1-z0)*.6); zs=z1-r; [f(c-wd/2+wd*i/n-.05,c-wd/2+wd*i/n+.05,z0,zs+(.62*r if n==4 and i==2 else .30*r),*CP,-.17) for i in range(1,n)]
            for i in range(n):
                m=c-wd/2+wd*(i+.5)/n; h=wd/n/2; q=lambda j,o:(m+(h-o)*(j/4-1),zs-.12+(h*1.5-o)*(1-abs(j/4-1)**1.6)); [fan(M,[Q(*p,-.17) for p in(q(j,.08),q(j+1,.08),q(j+1,0),q(j,0))],*CP,g0,True) for j in range(8)]
            cz=zs+r*.46; rr=wd*.15; [fan(M,[Q(c+a_*math.cos(j*math.pi/5+b_),cz+a_*math.sin(j*math.pi/5+b_),-.17) for a_,b_ in((rr,0),(rr,math.pi/5),(rr-.07,math.pi/5),(rr-.07,0))],*CP,g0,True) for j in range(10)]
    # aisles with four bays, buttresses and lean-to roofs
    by=(5.55,9.0,12.45,15.95); aw=[(t,1.55,2.9,6.9) for t in by]; cl=[(t,1.25,11.35,13.65) for t in(2.1,*by)]
    walls([(w0,4.3),(n0,4.3),(n0,T0),(w0,T0)],{None:ao},{3:[W_(T0-t,a,b,c) for t,a,b,c in aw]},skip=(0,1,2)); walls([(n1,4.3),(w1,4.3),(w1,T0),(n1,T0)],{None:ao},{1:[W_(t-4.3,a,b,c) for t,a,b,c in aw]},skip=(0,2,3))
    trac((w0,T0),(w0,4.3),[(T0-t,a,b,c,2) for t,a,b,c in aw]); trac((w1,4.3),(w1,T0),[(t-4.3,a,b,c,2) for t,a,b,c in aw])
    for o,i,sg in((w0,n0,-1),(w1,n1,1)):
        sl((o+sg*.3,4.2,ao-.13),(o+sg*.3,T0,ao-.13),(i,T0,ai),(i,4.2,ai)); bar(M,at(o+sg*.34,4.2),at(o+sg*.34,T0),g0+ao-.32,g0+ao-.32,.16,.18,*GUT,g0)
        for t in(7.25,10.7,14.15): fin(t,o+sg*.85,o,5.3,6.9,.6)
        f=face(M,at(o,T0) if sg<0 else at(o,4.3),at(o,4.3) if sg<0 else at(o,T0),g0)[0]; f(0,T0-4.3,ao-.75,ao-.6,*CP,.04); [f(.1+i_*.42,.30+i_*.42,ao-.58,ao-.36,*BR,.07) for i_ in range(32)]
    f=face(M,at(w1,4.3),at(w1,T0),g0)[0]; f(by[1]-4.3-.6,by[1]-4.3+.6,1.5,2.75,STONE,(.40,.40,.38),.05)
    # gabled bays beside the tower
    for o,i,sg in((w0,n0,-1),(w1,n1,1)):
        a,b=min(o,i),max(o,i); q=[(a,0),(b,0),(b,4.3),(a,4.3)]; e=3 if sg<0 else 1; gb=[(0,8.0),(.5,11.5),(1,8.0)]; sw=2.45 if sg<0 else 2.45
        walls(q,{None:8.0,e:gb},{0:[W_(sw,1.45,2.9,6.6)],e:[W_(2.15,1.85,2.7,7.4)]},skip=(2,3-e+1) if e==1 else (1,2)); trac((a,0),(b,0),[(sw,1.45,2.9,6.6,2)]); trac((o,4.3) if sg<0 else (o,0),(o,0) if sg<0 else (o,4.3),[(2.15,1.85,2.7,7.4,2)])
        for t0,d in((-.25,1),(4.55,-1)): sl((o+sg*.12,t0,7.6),(i,t0,7.6),(i,2.15,11.5),(o+sg*.12,2.15,11.5))
        [bar(M,at(o+sg*.05,t),at(o+sg*.05,2.15),g0+7.75,g0+11.6,.34,.14,*CP,g0) for t in(-.2,4.5)]; disc(M,at,g0,0,0,0,.01,CP); f,Q,N=face(M,at(o,4.3) if sg<0 else at(o,0),at(o,0) if sg<0 else at(o,4.3),g0); fan(M,[Q(2.15+.45*math.cos(j*math.pi/8),9.3+.45*math.sin(j*math.pi/8),.03) for j in range(16)],BR[0],tuple(c*.7 for c in BR[1]),g0)
        for t in(.25,3.95): fin(t,o+sg*.95,o,5.6,7.3,.65)
        prism(M,DT,rect(at,o-.35,o+.35,-.75,0),zb,g0+6.2,*BR,g0,CP)
    # nave, transept and choir under one height
    walls([(n0,0),(n1,0),(n1,T0),(n0,T0)],{None:ez,0:[(0,ez),(.5,rz),(1,ez)]},{1:[W_(t,a,b,c) for t,a,b,c in cl],3:[W_(T0-t,a,b,c) for t,a,b,c in cl]},skip=(2,),base=7.0); trac((n1,0),(n1,T0),[(t,a,b,c,2) for t,a,b,c in cl]); trac((n0,T0),(n0,0),[(T0-t,a,b,c,2) for t,a,b,c in cl])
    ch=[(t,1.35,8.6+1.6,13.6) for t in(27.9,)]+[(t,1.5,8.2,13.5) for t in(32.2,35.6)]; walls([(n0,T1),(n1,T1),(n1,CE),(n0,CE)],{None:ez},{1:[W_(t-T1,a,b,c) for t,a,b,c in ch],3:[W_(CE-t,a,b,c) for t,a,b,c in ch]},skip=(0,2)); trac((n1,T1),(n1,CE),[(t-T1,a,b,c,2) for t,a,b,c in ch]); trac((n0,CE),(n0,T1),[(CE-t,a,b,c,2) for t,a,b,c in ch])
    for s,sg in((n0,-1),(n1,1)):
        for a,b in((0,T0),(T1,CE)):
            bar(M,at(s+sg*.42,a),at(s+sg*.42,b),g0+ez-.62,g0+ez-.62,.16,.18,*GUT,g0); f=face(M,at(s,b) if sg<0 else at(s,a),at(s,a) if sg<0 else at(s,b),g0)[0]; [f(.1+i_*.42,.30+i_*.42,ez-.78,ez-.45,*BR,.08) for i_ in range(int((b-a)/.42)-1)]
        for a,b in((0,tm),(tm,CE)): sl((s+sg*.38,a,ez-.38*k),(s+sg*.38,b,ez-.38*k),(cx,b,rz),(cx,a,rz))
        for t in(7.25,10.7,14.15): prism(M,DT,rect(at,s-.22,s+.22,t-.25,t+.25),g0+10.0,g0+12.9,*BR,g0,CP)
    bar(M,at(cx,.0),at(cx,CE),g0+rz-.03,g0+rz-.03,.26,.12,PAINT,(.05,.055,.06),g0); kt=(rz-.3-ez)/(tm-T0)
    TW_=[(tm-T0,3.1,3.1,11.4)]
    for o,sg in((s0,-1),(s1,1)):
        i=n0 if sg<0 else n1; a,b=min(o,i),max(o,i); e=3 if sg<0 else 1; walls([(a,T0),(b,T0),(b,T1),(a,T1)],{None:ez,e:[(0,ez),(.5,rz-.3),(1,ez)]},{e:[W_(u,wd,z,z1) for u,wd,z,z1 in TW_]},skip=(1,) if sg<0 else (3,))
        A,B=((o,T1),(o,T0)) if sg<0 else ((o,T0),(o,T1)); trac(A,B,[(u,wd,z,z1,4) for u,wd,z,z1 in TW_]); f,Q,N=face(M,at(*A),at(*B),g0); u=tm-T0; [fan(M,[Q(u+r*math.cos(j*math.pi/8),15.7+r*math.sin(j*math.pi/8),d) for j in range(16)],*m,g0) for r,d,m in((.62,.03,CP),(.48,.05,(LEADED,(.3,.4,.05))))]; f(0,T1-T0,14.0,14.16,*CP,.04)
        for t0 in(T0-.3,T1+.3): sl((o+sg*.12,t0,ez-.3*kt),(cx,t0,ez-.3*kt),(cx,tm,rz-.3),(o+sg*.12,tm,rz-.3)); bar(M,at(o+sg*.03,t0),at(o+sg*.03,tm),g0+ez-.25,g0+rz-.2,.36,.15,*CP,g0)
        for t in(T0+.35,T1-.35): fin(t,o+sg*1.0,o,7.2,9.4,.75); fin(t,o+sg*.55,o,11.0,12.4,.6)
    chim(M,DT,at,g0,13.9,T1+.6,8,19.6,BR,.42)
    # aisles of the choir and the low sacristies
    for o,i,sg in((w0,n0,-1),(w1,n1,1)):
        a,b=min(o,i),max(o,i); e=3 if sg<0 else 1; walls([(a,T1),(b,T1),(b,30.2),(a,30.2)],{None:ao,2:[(0,ao if sg>0 else ai),(1,ai if sg>0 else ao)]},{e:[W_(2.3,1.45,2.9,6.6)]},skip=(0,1) if sg<0 else (0,3)); trac((o,30.2) if sg<0 else (o,T1),(o,T1) if sg<0 else (o,30.2),[(2.3,1.45,2.9,6.6,2)]); sl((o+sg*.3,T1,ao-.13),(o+sg*.3,30.4,ao-.13),(i,30.4,ai),(i,T1,ai)); bar(M,at(o+sg*.34,T1),at(o+sg*.34,30.4),g0+ao-.32,g0+ao-.32,.16,.18,*GUT,g0); fin(29.9,o+sg*.8,o,5.3,6.9,.6)
    barw=lambda u:(u,1.3,1.75,2.95,dict(kind='win',arch=0,frame=RDD,bars=1,depth=.2))
    for o,i,sg,t1 in((w0,n0,-1,37.9),(17.7,n1,1,35.3)):
        a,b=min(o,i),max(o,i); e=3 if sg<0 else 1; L=t1-30.2; dr=(L-5.3,1.45,.3,2.6,dict(kind='door',arch=0,color=RDD)) if sg<0 else None; walls([(a,30.2),(b,30.2),(b,t1),(a,t1)],{None:4.0,2:[(0,4.0 if sg>0 else 6.4),(1,6.4 if sg>0 else 4.0)]},{e:[barw(L-2.6 if sg<0 else 2.2)]+([dr] if dr else [])},skip=(0,1) if sg<0 else (0,3)); tr=t1-1.9
        sl((o+sg*.3,30.2,3.87),(o+sg*.3,t1+.3,3.87),(i,tr,6.6),(i,30.2,6.6)); sl((o+sg*.3,t1+.3,3.87),(i,t1+.3,3.87),(i,tr,6.6)); bar(M,at(o+sg*.33,30.2),at(o+sg*.33,t1+.3),g0+3.68,g0+3.68,.14,.18,*GUT,g0)
        if sg<0: stone(M,at,w0-1.2,w0,t1-3.3,t1-1.7,.28,g0)
    # many-sided end of the choir
    ap=[(n0,CE),(n1,CE),(12.55,41.0),(10.2,42.7),(7.4,42.7),(5.0,41.0)]; L=lambda i:math.dist(ap[i],ap[(i+1)%6]); aw=[(L(i)/2,1.35,7.0,13.4) for i in range(6)]
    walls(ap,ez,{i:[W_(*aw[i])] for i in(2,4)},skip=(0,)); [trac(ap[i],ap[i+1],[(*aw[i],2)]) for i in(2,4)]; e=[(n0-.35,CE),(n1+.35,CE),(12.85,41.2),(10.35,43.05),(7.25,43.05),(4.7,41.2)]; roofto(M,at,e,ez-.38,[(cx,CE-.1,rz)],*SL,g0)
    for a,b in zip(e[1:],e[2:]+e[:1]): bar(M,at(*a),at(*b),g0+ez-.62,g0+ez-.62,.14,.2,*GUT,g0)
    for (s,t) in ap[2:]:
        d=np.array((s-cx,t-38.6)); d=d/np.linalg.norm(d); f=lambda u,v:at(s+d[0]*u-d[1]*v,t+d[1]*u+d[0]*v)
        for a,z0,z1 in((.95,-.4,4.0),(.75,4.0,8.2),(.5,8.2,11.8)): q=orient(Polygon([f(-.2,-.33),f(a,-.33),f(a,.33),f(-.2,.33)])); prism(M,DT,q,g0+z0,g0+z1,*BR,g0,CP); prism(M,DT,q.buffer(.05,join_style=2),g0+z1,g0+z1+.12,*CP,g0,under=True)
    # tower: three square stages, octagonal belfry, crown of gablets, spire
    a0,a1,b0,b1=5.75,11.85,-5.6,.4; ct=(b0+b1)/2; H=21.4; TW=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]; mid=3.05
    walls(TW,H,{0:[W_(mid,1.75,8.6,13.6)]+[(mid+d,.42,15.6,17.6,dict(depth=.2,glass=BR[0])) for d in(-.75,0,.75)],1:[W_(mid,1.3,9.0,12.6)]+[(mid+d,.42,15.6,17.6,dict(depth=.2,glass=BR[0])) for d in(-.75,0,.75)],3:[W_(mid,1.3,9.0,12.6)]+[(mid+d,.42,15.6,17.6,dict(depth=.2,glass=BR[0])) for d in(-.75,0,.75)]},skip=(2,)); walls([TW[3],TW[2],TW[1],TW[0]][:2]+[(a1,b1+.01),(a0,b1+.01)],H,{},skip=(0,1,3),base=10); trac(TW[0],TW[1],[(mid,1.75,8.6,13.6,2)])
    fan(M,[P(a1,b1,8),P(a0,b1,8),P(a0,b1,H),P(a1,b1,H)],*BR,g0,True)
    for i in range(4):
        f,Q,N=face(M,at(*TW[i]),at(*TW[(i+1)%4]),g0); [f(-o,6.1+o,z,z+h,*CP,o) for z,h,o in((7.6,.2,.08),(14.4,.22,.10),(H-.3,.35,.18))]
        if i!=2:                                                    # open clock: golden ring, marks and hands
            q=lambda r,a,d=.14:Q(mid+r*math.cos(a),19.3+r*math.sin(a),d); [fan(M,[q(1.0,j*math.pi/12),q(1.0,(j+1)*math.pi/12),q(.90,(j+1)*math.pi/12),q(.90,j*math.pi/12)],*GOLD,g0,True) for j in range(24)]; [fan(M,[q(.62,j*math.pi/6-.07),q(.86,j*math.pi/6-.05),q(.86,j*math.pi/6+.05),q(.62,j*math.pi/6+.07)],*GOLD,g0,True) for j in range(12)]
            for r,a in((.50,2.5),(.78,.9)): e_=(math.cos(a),math.sin(a)); fan(M,[Q(mid+e_[0]*u-e_[1]*v,19.3+e_[1]*u+e_[0]*v,.17) for u,v in((-.1,-.05),(r,-.03),(r,.03),(-.1,.05))],*GOLD,g0,True)
    for s,sg in((a0,-1),(a1,1)):                                    # stepped corner buttresses and the shoulders beside the tower
        for z0,z1,o in((-.4,7.6,1.3),(7.6,14.2,.95),(14.2,18.4,.5)):
            for bx in((*sorted((s-sg*.1,s+sg*o)),b0,b0+1.0),(*sorted((s-sg*.95,s)),b0-o,b0+.1),(*sorted((s-sg*.1,s+sg*o)),b1-1.6,b1-.6)): q=rect(at,*bx); prism(M,DT,q,g0+z0,g0+z1,*BR,g0,CP); prism(M,DT,q.buffer(.05,join_style=2),g0+z1,g0+z1+.14,*CP,g0,under=True)
    r8=lambda h,z,sq=0,c0=0:[(lambda a:(lambda c_,s_:P(cx+(np.sign(c_)*h*(1 if abs(c_)>.5 else .5))*sq+h/math.cos(math.pi/8)*c_*(1-sq),ct+(np.sign(s_)*h*(1 if abs(s_)>.5 else .5))*sq+h/math.cos(math.pi/8)*s_*(1-sq),z))(math.cos(a),math.sin(a)))(math.pi/8+i*math.pi/4) for i in range(8)]
    oc=lambda h:[(cx+h/math.cos(math.pi/8)*math.cos(math.pi/8+i*math.pi/4),ct+h/math.cos(math.pi/8)*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]; O=2.45; A,B=r8(3.05,H,1),r8(O+.05,23.2); [fan(M,[A[i],A[(i+1)%8],B[(i+1)%8],B[i]],*CP,g0,True) for i in range(8)]
    ol=2*O*math.tan(math.pi/8); lv=dict(kind='louv',color=(.055,.058,.065),rise=.9,depth=.3); walls(oc(O),30.4,{i:[(ol/2,1.15,23.9,28.6,lv)] for i in range(8)},base=23.0)
    for i in range(8):
        a,b=oc(O)[i],oc(O)[(i+1)%8]; f,Q,N=face(M,at(*a),at(*b),g0); f(-.05,ol+.05,23.2,23.45,*CP,.06); f(-.05,ol+.05,29.3,29.55,*CP,.08); f(-.05,ol+.05,30.2,30.45,*CP,.10); fan(M,[Q(0,30.4,.05),Q(ol,30.4,.05),Q(ol/2,34.0,.05)],*BR,g0,True); [bar(M,at(*(np.array(a)*(1-u)+np.array(b)*u)),at(*(np.array(a)+np.array(b))/2),g0+30.45,g0+34.05,.22,.16,*CP,g0) for u in(0,1)]; fan(M,[Q(ol/2+.24*x,31.1+1.5*z,.08) for x,z in((-1,0),(1,0),(1,.6),(0,1),(-1,.6))],LOUVRE,(.055,.058,.065),g0); post(M,at(*a),g0+28.8,g0+33.2,.26,*BR,g0); post(M,at(*a),g0+33.2,g0+34.0,.16,*CP,g0)
    lv=[r8(2.42,30.5),r8(1.72,34.0),r8(1.25,38.2),r8(.05,48.6)]; [fan(M,[A[i],A[(i+1)%8],B[(i+1)%8],B[i]],*SL,g0,True) for A,B in zip(lv,lv[1:]) for i in range(8)]
    c=at(cx,ct); post(M,c,g0+48.3,g0+50.6,.09,*IRON,g0); bar(M,at(cx-.5,ct),at(cx+.5,ct),g0+49.6,g0+49.6,.07,.08,*IRON,g0); bar(M,at(cx-.3,ct),at(cx+.35,ct),g0+50.6,g0+50.6,.05,.35,*GOLD,g0)
    # portal with its own gable and red doors
    p0=-7.0; walls([(6.05,p0),(11.55,p0),(11.55,b0),(6.05,b0)],{None:4.4,0:[(0,4.4),(.5,7.7),(1,4.4)]},{0:[(2.75,2.3,.32,4.7,dict(kind='door',color=RDD,rise=1.6,depth=.9))]},skip=(2,)); [sl((s,p0-.15,4.25),(s,b0,4.25),(cx,b0,7.85),(cx,p0-.15,7.85)) for s in(5.85,11.75)]; [bar(M,at(s,p0-.05),at(cx,p0-.05),g0+4.3,g0+7.85,.34,.16,*CP,g0) for s in(5.9,11.7)]
    f,Q,N=face(M,at(6.05,p0),at(11.55,p0),g0); f(2.735,2.765,.32,3.9,PAINT,(.05,.008,.006),-.85)
    for i in range(10): q=lambda i,o:(2.75+(1.15+o)*(i/5-1),3.1+(1.6+o)*(1-abs(i/5-1)**1.6)); fan(M,[Q(*p,.05) for p in(q(i,0),q(i+1,0),q(i+1,.26),q(i,.26))],*CP,g0,True)
    [f(u-.13,u+.13,.32,3.1,*CP,.05) for u in(1.47,4.03)]; f(.12,1.1,1.5,2.4,PAINT,(.045,.047,.05),.06); f(.2,1.02,1.58,2.32,PAINT,(.62,.62,.58),.07); f(4.4,5.1,1.6,2.1,PAINT,(.52,.52,.50),.05)
    [prism(M,DT,rect(at,7.0-.3*(1-i),10.6+.3*(1-i),p0-.7+.35*i,p0+.02),zb,g0+.16*(i+1),*CP,g0) for i in(0,1)]
    solid(col,g); return 1
# ================= helpers for this village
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
# ================= round the church
FRI=fr(-2089.30,-1258.68,-2091.79,-1265.23)
def _fri(M,DT,at,g0,R,Q,col):
    YL=(PAINT,li('E6C229')); GN=(PAINT,li('1F6F3D')); L=7.01
    for s in(.08,1.85,2.95,5.05,6.93): R(s-.08,s+.08,0,2.5,*YL,.05)
    for a,b,n in((at(0,0),at(L,0),L),(at(L,0),at(L,5.3),5.3),(at(0,5.3),at(0,0),5.3),(at(L,5.3),at(0,5.3),L)): f=face(M,a,b,g0)[0]; f(-.05,n+.05,2.42,2.72,*GN,.07); f(-.05,.12,0,2.5,*YL,.05); f(n-.12,n+.05,0,2.5,*YL,.05)
    R(.45,1.35,1.15,2.05,PAINT,(.035,.04,.045),.05)
    for c in(2.4,5.0):                                                  # two small gables in the roof
        fan(M,[P3(*at(c-.8,.55),g0+3.05),P3(*at(c+.8,.55),g0+3.05),P3(*at(c,.55),g0+3.85)],PAINT,(.70,.68,.60),g0,True); [fan(M,[P3(*at(c+k*.95,.42),g0+2.95),P3(*at(c+k*.95,1.0),g0+2.98),P3(*at(c,2.1),g0+3.92),P3(*at(c,.42),g0+3.92)],SLATE,(.10,.105,.115),g0,True) for k in(-1,1)]
    p=at(2.0,5.5); post(M,p,g0+1.9,g0+4.6,.36,METAL,(.55,.56,.57),g0); post(M,p,g0+4.6,g0+4.75,.5,METAL,(.45,.46,.47),g0); block(M,at,.1,1.6,5.35,6.1,0,1.9,PAINT,(.07,.075,.08),g0); solid(col,rect(at,.1,1.6,5.35,6.1))
    for s,t in((-.6,-.9),(6.6,-1.1),(7.7,-.7),(7.9,.6)): y=ground(*at(s,t)); post(M,at(s,t),y,y+1.0,.55,WOOD,(.22,.13,.07),g0); [post(M,at(s,t),y+z,y+z+.05,.58,PAINT,(.12,.12,.12),g0) for z in(.2,.75)]; prism(M,DT,rect(at,s-.4,s+.4,t-.4,t+.4),y+1.0,y+1.06,WOOD,(.30,.20,.12),g0,under=True); solid(col,rect(at,s-.3,s+.3,t-.3,t+.3))
    signpanel(M,at,9.2,.4,1.7,1.1,2.1,(.03,.035,.04),g0,ds=0,dt=1,pc=(.04,.04,.045)); solid(col,[at(9.2,-.5),at(9.2,1.3)])
fri=plain(FRI,7.01,[('b',(0,7.01,0,5.3),('t',(0,2.7),(2.65,4.2),(5.3,2.7)),(PAINT,li('E6E0CF')),[op(2.0,2.85,.1,2.25,rails=(.95,),sill=0,bars=0,frame=li('1F6F3D'),lit=.4),op(3.15,4.9,.95,2.2,bars=1,frame=li('1F6F3D'),lit=.5),op(5.2,5.95,.1,2.25,sill=0,bars=0,rails=(.95,),frame=li('1F6F3D'),lit=.4),op(6.05,6.8,.95,2.2,bars=0,frame=li('1F6F3D')),w(.9,.7,1.5,.7,side='s+',frame=li('1F6F3D')),w(1.6,.8,.05,2.1,'door',side='s-',color=li('1F6F3D')),w(2.2,.95,.05,2.1,'door',side='t+',color=li('1F6F3D'))],dict(roof=(SLATE,(.10,.105,.115)),edge=li('1F6F3D'),ov=.3))],_fri)
def monument(M,DT,col):
    """church lawn: stepped stele for the war dead with flowers and flagpole, obelisk with sloping shoulders, two grave slabs, stone cross, low posts with one rail, benches, lamps"""
    g0=ground(*W2(-2085.7,-1233.2)); LS=(STONE,(.47,.455,.40)); GS=(STONE,(.30,.305,.30)); at=frame(*fr(-2083.9,-1234.1,-2087.5,-1232.8)); D=lambda *b,z0,z1,m,**k:prism(M,DT,rect(at,*b),g0+z0,g0+z1,*m,g0,**k)
    D(-.2,4.0,-.5,1.5,z0=-.2,z1=.16,m=GS); D(.05,3.75,-.15,1.2,z0=.16,z1=.34,m=GS); D(.25,3.55,.3,.8,z0=.34,z1=1.75,m=LS); D(.95,2.85,.25,.85,z0=1.75,z1=2.2,m=LS); D(1.25,2.55,.22,.88,z0=2.2,z1=2.5,m=LS); [D(a,a+.38,.2,.9,z0=.34,z1=1.95,m=LS) for a in(.1,3.32)]
    f=face(M,at(0,.24),at(3.8,.24),g0)[0]; [f(a,b,.6,1.6,STONE,(.36,.35,.31),.0) for a,b in((.55,1.0),(2.8,3.25))]; f(1.2,2.6,.55,1.95,STONE,(.40,.385,.34),.03); fan(M,[P3(*at(1.9+.17*math.cos(i*math.pi/6),.19),g0+2.18+.17*math.sin(i*math.pi/6)) for i in range(12)],*GOLD,g0,True); solid(col,rect(at,-.2,4.0,-.5,1.5))
    p=at(1.9,2.3); y=ground(*p); post(M,p,y-.2,y+7.5,.09,PAINT,(.62,.63,.62),g0); post(M,p,y+7.5,y+7.62,.16,*GOLD,g0); solid(col,[p,(p[0]+.1,p[1])]); paving(M,at,.7,3.1,-5.6,-.5,GRAVEL,(.42,.36,.27),g0,.05)
    for i in range(12): [bush(DT,at,s,-5.3+i*.42,0,.2,.32,(.50,.03,.04) if i%2 else (.55,.52,.48),g0,i) for s in(.45,3.35)]
    at=frame(*fr(-2077.4,-1234.6,-2079.6,-1233.8)); g=ground(*at(1.1,.9)); D=lambda *b,z0,z1,m,**k:prism(M,DT,rect(at,*b),g+z0,g+z1,*m,g0,**k); D(-.05,2.4,-.1,1.95,z0=-.2,z1=.25,m=GS); D(.15,2.2,.1,1.75,z0=.25,z1=1.0,m=GS); lo=[(.15,.1),(2.2,.1),(2.2,1.75),(.15,1.75)]; hi=[(.72,.5),(1.63,.5),(1.63,1.35),(.72,1.35)]; tp=[(.85,.62),(1.5,.62),(1.5,1.23),(.85,1.23)]; ap=(1.175,.925)
    q=lambda a,z:P3(*at(*a),g+z); [(fan(M,[q(lo[i],1.0),q(lo[(i+1)%4],1.0),q(hi[(i+1)%4],1.45),q(hi[i],1.45)],*GS,g0,True),fan(M,[q(hi[i],1.45),q(hi[(i+1)%4],1.45),q(tp[(i+1)%4],3.2),q(tp[i],3.2)],STONE,(.36,.36,.35),g0,True),fan(M,[q(tp[i],3.2),q(tp[(i+1)%4],3.2),q(ap,3.55)],STONE,(.36,.36,.35),g0,True)) for i in range(4)]
    f=face(M,at(.15,.1),at(2.2,.1),g)[0]; f(.7,1.35,.4,.8,PAINT,(.62,.62,.59),.02); fan(M,[P3(*at(1.175+.17*math.cos(i*math.pi/6),.55),g+2.8+.17*math.sin(i*math.pi/6)) for i in range(12)],*GS,g0,True); solid(col,rect(at,-.05,2.4,-.1,1.95))
    at=frame(*CHU); [prism(M,DT,rect(at,-.72,-.56,t,t+.75),ground(*at(-.6,t))-.1,ground(*at(-.6,t))+1.7,STONE,(.33,.33,.31),g0) for t in(26.4,28.3)]; c=at(-.75,12.45); y=ground(*c); post(M,c,y-.1,y+1.5,.18,*GS,g0); bar(M,at(-.75,12.0),at(-.75,12.9),y+.95,y+.95,.16,.18,*GS,g0)
    rl=[(-3.6,5.5),(-12.6,5.5),(-14.6,14.5),(-14.6,27.5),(-6.0,31.5)]; PO=(STONE,(.36,.355,.33)); gp=lambda a,b:a
    for a,b in zip(rl,rl[1:]):
        n=max(1,round(math.dist(a,b)/2.4)); P=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
        for i,p in enumerate(P): y=ground(*at(*p)); post(M,at(*p),y-.15,y+.62,.2,*PO,g0); i<n and abs((p[1]+P[i+1][1])/2-19.6)>1.3 and (bar(M,at(*p),at(*P[i+1]),y+.45,ground(*at(*P[i+1]))+.45,.05,.05,*IRON,g0),solid(col,[at(*p),at(*P[i+1])]))
    for x,z,d in((-2092.5,-1236.0,(.35,-.94)),(-2071.5,-1236.8,(.35,-.94))): solid(col,bench(M,(x,z),d,tint=(.50,.50,.47),back=False))
    for x,z,d in((-2101.5,-1241.5,(-.8,-.5)),(-2074.0,-1248.0,(.5,.8)),(-2092.0,-1251.5,(.9,.3))):
        p=W2(x,z); lamp(M,p,g0,6.2,d); solid(col,[p,(p[0]+.12,p[1])]); y=ground(*p); bar(M,(p[0]+.12,p[1]),(p[0]+.72,p[1]),y+3.0,y+3.0,.03,1.6,PAINT,(.10,.28,.42) if x<-2090 else (.45,.40,.30),g0)
    at=frame(*fr(-2102.5,-1206.5,-2098.8,-1204.2)); y=ground(*at(1.8,1)); q=rect(at,0,4.2,0,2.0); prism(M,DT,q,y-.1,y+.3,*GS,g0,(GRAVEL,(.05,.035,.02))); [bush(DT,at,.35+(i%8)*.5,.35+(i//8)*.65,.25,.26,.35,((.20,.06,.24),(.08,.17,.05),(.30,.12,.32))[i%3],g0,i) for i in range(24)]; solid(col,q); solid(col,bench(M,(-2103.6,-1230.0),(-.92,.36)))
# ================= Dorpsstraat, south side opposite the church
EXI=fr(-2061.85,-1201.02,-2076.44,-1195.84); PLG=(PLASTER,(.44,.43,.39))
def exing(part):
    def f(g,M0,DT,g0,zb,col):
        M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,EXI,15.4); X=11.45; us=[]
        for z in(4.0,7.0): us+=[op(1.0,4.3,z,z+2.0,sill=0,bars=2,**BKF),op(5.6,6.8,z,z+2.0,sill=0,bars=1,**BKF),op(8.3,9.5,z,z+2.0,sill=0,bars=1,**BKF)]
        if part==0:
            m((-1,X,-1,40),('flat',9.6),WO,us+[op(.7,2.9,.25,2.65,sill=0,bars=0,**GLZ),op(3.0,4.1,.05,2.65,sill=0,bars=0,rails=(2.2,),**GLZ),op(4.2,6.6,.25,2.65,sill=0,bars=0,**GLZ),op(8.2,9.6,.05,2.5,'door',color=(.05,.045,.04),depth=1.0)],roof=FLAT_D,mats={'s-':hb('8B5242'),'s+':hb('8B5242'),'t+':hb('8B5242')})
            [R(a,c,-.2,z,*PLG,.03) for a,c,z in((.05,.7,3.0),(6.6,7.6,3.0))]; R(.05,7.6,2.65,3.35,*PLG,.03); R(1.3,6.1,2.72,3.32,PAINT,(.38,.375,.35),.09); R(7.62,8.2,-.2,3.3,PAINT,(.70,.70,.67),.03)
            for s in(.85,6.95):                                          # striped poles of the barber
                p=at(s,-.28); [post(M,p,g0+1.5+i*.16,g0+1.66+i*.16,.17,PAINT,((.55,.02,.03),(.75,.75,.73),(.03,.08,.40))[i%3],g0) for i in range(5)]; post(M,p,g0+2.3,g0+2.48,.2,PAINT,(.80,.80,.78),g0); post(M,p,g0+1.42,g0+1.5,.2,PAINT,(.45,.46,.47),g0); bar(M,at(s,-.28),at(s,0),g0+1.9,g0+1.9,.05,.05,PAINT,(.4,.4,.4),g0)
            R(7.75,7.95,1.3,1.6,PAINT,(.45,.33,.08),.05); solid(col,g)
        else:
            m((X,16,-1,40),('flat',9.6),WO,[op(11.9,15.0,4.0,6.0,sill=0,bars=2,**BKF),op(11.9,15.0,7.0,9.0,sill=0,bars=2,**BKF)],roof=FLAT_D,low=3.25,mats={'t+':hb('8B5242')}); q=orient(g.buffer(-.02)); cap(M,q,g0+3.25,PAINT,(.55,.55,.53),g0,False)
        for z in(4.0,7.0): [R(a,c,z-.05,z+1.0,GLASS,(.55,.65,.72),.10) or R(a,c,z+1.0,z+1.04,PAINT,(.4,.41,.42),.11) for a,c in(((.95,4.35),) if part==0 else ((11.85,15.05),))]; [R(a,c,z,z+.7,PAINT,BLK,-.09) for a,c in(((5.65,6.75),(8.35,9.45)) if part==0 else ())]
        n=int((11.4 if part==0 else 3.9)/.3); o=0 if part==0 else X; [R(o+i*.3,o+i*.3+.012,3.4,9.55,PAINT,(.10,.075,.055),.012) for i in range(1,n)]
        return 1
    return f
VIC=fr(-2047.32,-1207.98,-2062.29,-1202.05)
def _vic(M,DT,at,g0,R,Q,col):
    SG=(STONE,(.42,.385,.32)); h=[(1.0,3.1,.55,2.55),(3.9,6.0,.55,2.55),(6.8,8.9,.55,2.55),(10.0,11.6,.05,2.5),(12.8,14.9,.55,2.55)]; skin(R,0,16.1,-.2,2.75,h,SG,.04); R(0,16.1,2.75,3.35,PLASTER,(.62,.58,.48),.10); chim(M,DT,at,g0,15.6,3.6,8.2,9.8,hb('8B5242')); R(12.0,12.45,1.2,1.9,PAINT,(.05,.04,.035),.06)
    f=face(M,at(0,9),at(0,0),g0)[0]; f(6.0,8.2,4.4,5.3,PAINT,(.72,.72,.69),.06)
    for a,b in(((-6.5,.4),(-6.5,8.4)),((-6.5,8.4),(-.4,8.4)),((-6.5,.4),(-3.2,.4)),((-1.8,.4),(-.4,.4))):   # wind screens round the terrace
        n=max(1,round(math.dist(a,b)/2)); P=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]; solid(col,[at(*a),at(*b)])
        for p,q in zip(P,P[1:]): y=ground(*at(*p)); bar(M,at(*p),at(*q),y+.08,y+.08,.03,.9,PAINT,(.62,.57,.44),g0); bar(M,at(*p),at(*q),y+.98,y+.98,.02,.6,GLASS,(.45,.5,.5),g0); post(M,at(*q),y,y+1.65,.05,PAINT,(.45,.45,.43),g0); post(M,at(*p),y,y+1.65,.05,PAINT,(.45,.45,.43),g0)
    [table(M,DT,at,s,t,g0,(.42,.41,.38)) for s,t in((-4.6,2.6),(-4.6,6.0))]; [solid(col,rect(at,-5.5,-3.7,t-.7,t+.7)) for t in(2.6,6.0)]
vic=plain(VIC,16.1,[('m',(-1,17,-1,12),('t',(0,6.7),(3.5,8.7),(12,3.6)),hb('8B5242'),up([(2.2,1.0),(6.1,1.0),(10.0,1.0),(13.9,1.0)],4.4,5.9,BRF)+[op(a,b,.55,2.55,bars=1,sill=0,**BRF) for a,b in((1.0,3.1),(3.9,6.0),(6.8,8.9),(12.8,14.9))]+[op(10.0,11.6,.05,2.5,'door',color=li('3B2E28'),depth=.9),w(3.4,2.6,.9,1.5,side='s-',bars=2,**BRF)],dict(roof=BRT,ov=.25)),('m',(-4,20,12,60),('flat',3.5),hb('8B5242'),[],{})],_vic)
D37=H(-2076.49,-1196.06,-2081.21,-1194.47)
# north side, from the brewery to the corner beside the church
PZ=fr(-2079.69,-1268.13,-2072.53,-1257.52); PZH=sub(PZ,-1.5,10,11.16,12.94)
def parish(g,M0,DT,g0,zb,col):
    """parish hall: front block of buff brick, vestibule under a twin barrel canopy, long hall behind"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,PZ,12.8); BR=hb('A2978B'); WD=dict(frame=(.84,.84,.82),lit=.25); body=rect(at,-3,18,-2,10); rest=g.difference(body)
    m((-1,12.8,-1,10),('t',(0,7.0),(5,9.6),(10,6.8)),BR,[op(.6,2.4,.1,2.45,sill=0,rails=(.6,),bars=1,**WD),op(3.95,5.25,.35,2.55,rails=(.65,),bars=1,**WD),op(6.35,7.65,.35,2.55,rails=(.65,),bars=1,**WD),op(8.5,10.3,.1,2.45,sill=0,rails=(.6,),bars=1,**WD),op(.6,2.4,4.2,5.65,bars=1,**WD),op(4.15,5.25,4.2,5.65,bars=1,**WD),op(6.55,7.65,4.2,5.65,bars=1,**WD),op(8.7,10.3,4.2,5.65,bars=1,**WD)],roof=SLR,edge=(.45,.46,.47)); m((12.8,17,-1,10),('flat',3.5),hb('7D6D62'),[op(13.2,15.4,.05,2.45,'door',color=(.80,.80,.78))],roof=FLAT_D)
    mass(rest,M,DT,g0,zb,PZH,(-3,20,-3,45),('s',(0,5.5),(6.5,8.4),(13,5.5)),hb('8E7F72'),[(sd,t,1.6,2.6,4.2,'win',dict(frame=(.84,.84,.82),bars=1)) for sd in('s-','s+') for t in range(5,34,5)],roof=(METAL,(.40,.41,.42)),ov=.25); R(0,12.8,-.2,.45,*BSC,.03)
    for k in(7.4,): R(k,k+4.5,3.15,3.5,PAINT,li('B83B2E'),.10); [fan(M,[Q(k+u+.24*math.cos(j*math.pi/7),3.32+.24*math.sin(j*math.pi/7),.14) for j in range(14)],PAINT,(.68,.62,.45),g0) for u in(.6,3.9)]
    f=face(M,at(12.8,0),at(12.8,2.2),g0)[0]; f(.1,2.1,3.75,4.1,PAINT,li('B83B2E'),.06)
    for o in(12.75,14.35):                                              # twin barrel canopy
        pr=[(o+.8+.8*math.cos(math.pi*(1-i/8)),2.55+.55*math.sin(math.pi*i/8)) for i in range(9)]; [fan(M,[P3(*at(a[0],-1.4),g0+a[1]),P3(*at(c[0],-1.4),g0+c[1]),P3(*at(c[0],0),g0+c[1]),P3(*at(a[0],0),g0+a[1])],PAINT,(.72,.74,.74),g0,True) for a,c in zip(pr,pr[1:])]; [bar(M,at(s,-1.4),at(s,0),g0+2.5,g0+2.5,.06,.07,PAINT,(.62,.63,.63),g0) for s in(o,o+1.6)]
    post(DT,at(.08,-.08),g0,g0+6.9,.09,METAL,(.4,.41,.42),g0); solid(col,g); return 1
PAR=fr(-2037.09,-1235.49,-2026.52,-1233.81)
def _par(M,DT,at,g0,R,Q,col):
    WB=(PAINT,(.66,.67,.68)); P=[(3.6,23.8),(-5.7,2.5),(0,0),(10.7,0)]
    for a,b in zip(P,P[1:]):
        f=face(M,at(*a),at(*b),g0)[0]; L=math.dist(a,b); f(-.05,L+.05,2.95,3.55,*WB,.07)
        if a!=P[0]: f(-.03,L+.03,9.5,9.85,CONCRETE,(.40,.38,.35),.05)
    R(7.0,10.6,-.2,2.95,PLASTER,(.55,.56,.57),.03); blade(M,at,-.1,4.2,4.65,.5,(.05,.05,.055),g0); [parasol(M,at,s,t,1.9,2.8,(.022,.024,.028),g0) for s,t in((-4.6,-2.2),(-.6,-3.2),(3.8,-3.0))]
    fe=[(-9.0,2.0),(-7.4,-3.6),(-3.0,-5.4),(6.4,-5.0)]                    # planters of grey slats round the terrace
    for a,b in zip(fe,fe[1:]): y=ground(*at(*a)); [bar(M,at(*a),at(*b),y+.08+i*.19,ground(*at(*b))+.08+i*.19,.32,.15,WOOD,(.26,.22,.18),g0) for i in range(5)]; n=int(math.dist(a,b)/.7); [bush(DT,at,a[0]+(b[0]-a[0])*(i+.5)/n,a[1]+(b[1]-a[1])*(i+.5)/n,.9,.32,.45,(.05,.13,.035),g0,i) for i in range(n)]; solid(col,[at(*a),at(*b)])
    for s,t in((-6.0,-.6),(-3.4,-3.6),(-1.8,-1.6),(1.8,-1.7),(2.2,-3.9),(5.2,-2.0)): seats(M,at,s,t,g0,(.06,.06,.065))
    solid(col,rect(at,-6.6,5.6,-4.2,-1.2)); aboard(M,at,7.4,-4.4,.6,1.0,(.03,.03,.033),g0)
parle=plain(PAR,10.7,[('m',(-9,20,-2,16),('flat',9.6),hb('8E5B4C'),[op(a,b,z0,z1,bars=1,sill=0 if z0<1 else 1,**(dict(frame=(.45,.46,.47),lit=.4) if z0<1 else WTF)) for a,b in((-4.9,-2.9),(-2.7,-.8)) for z0,z1 in((.15,2.75),(4.6,5.9),(7.6,8.9))]+[op(a,b,z0,z0+1.3,bars=2,**WTF) for a,b in((.8,4.0),(5.6,8.8)) for z0 in(4.6,7.6)]+[op(.5,2.3,.15,2.75,sill=0,bars=1,frame=(.45,.46,.47),lit=.4),op(2.45,4.25,.05,2.75,sill=0,bars=1,frame=(.45,.46,.47),lit=.4,depth=.8),op(4.4,6.2,.15,2.75,sill=0,bars=1,frame=(.45,.46,.47),lit=.4)]+[w(t,2.0,z0,1.3,side='s-',bars=1,**WTF) for t in(6,11.5) for z0 in(4.6,7.6)]+[w(t,1.7,.9,1.6,side='s-',bars=1,**GYF) for t in(5,8,11.5)],dict(par=.2)),('m',(-9,20,16,40),('flat',3.8),hb('8E5B4C'),[],{})],_par)
OGH=fr(-2118.03,-1326.17,-2109.53,-1310.28)
def _ogh(M,DT,at,g0,R,Q,col):
    PK=(PLASTER,(.60,.54,.47)); J=(PAINT,(.38,.33,.28)); TR=(PAINT,li('8F3D31')); holes=[(.72,1.32,1.5,2.2),(2.25,3.2,.15,2.3),(6.1,7.5,.95,3.35),(9.95,11.2,.15,3.0),(13.6,15.0,.95,3.35)]
    skin(R,0,3.0,.85,3.1,[h for h in holes if h[0]<3],PK); skin(R,0,3.0,-.2,.85,[(2.25,3.2,.15,.85)],TR,.05); skin(R,3.0,18,.85,4.55,[h for h in holes if h[0]>3],PK); skin(R,3.0,18,-.2,.85,[(9.95,11.2,.15,.85)],TR,.05)
    for i in range(1,8):
        z=.85+i*.47; x0=0 if z<3.05 else 3.0; xs=[x0]
        for a,b,c,d in holes:
            if c-.02<z<d+.02: R(xs[-1],a,z,z+.014,*J,.034); xs.append(b)
        z<4.5 and R(xs[-1],18,z,z+.014,*J,.034)
    R(3.0,18.05,4.5,4.75,PLASTER,(.62,.57,.50),.12); R(3.0,18.05,4.75,4.95,PLASTER,(.62,.57,.50),.2); R(0,3,3.05,3.25,PLASTER,(.62,.57,.50),.08)
    R(9.6,9.95,.15,3.35,*PK,.08); R(11.2,11.55,.15,3.35,*PK,.08); R(9.6,11.55,3.05,3.4,*PK,.09); prism(M,DT,rect(at,9.7,11.45,-.5,0),g0-.2,g0+.15,*BSC,g0)
    for k in range(5): u=6.18+k*.27; bar(M,at(u,-.06),at(u+.13,-.06),g0+1.05,g0+1.95,.03,.03,PAINT,(.70,.70,.67),g0); bar(M,at(u+.13,-.06),at(u+.26,-.06),g0+1.95,g0+1.05,.03,.03,PAINT,(.70,.70,.67),g0)
    [bar(M,at(s,0),at(s+k*.35,-.9),g0+3.5,g0+4.4,.05,.05,*IRON,g0) for s,k in((10.3,-1),(10.85,1))]; R(12.0,12.45,1.3,1.75,PAINT,(.75,.76,.74),.09); R(12.08,12.37,1.38,1.62,PAINT,(.02,.30,.10),.11)
    f=face(M,at(18,0),at(18,9.3),g0)[0]; f(.02,9.2,.0,3.6,PLASTER,(.19,.195,.20),.02); signpost(M,at(3.6,-1.5),2.6,(.4,.41,.42),[(.55,.55,1.9,(.03,.12,.42),OGH[1])],g0)
ogh=plain(OGH,18,[('m',(3,20,-1,9.4),('t',(0,4.9),(3.6,8.0),(9.3,5.2)),hb('8C5642'),[op(6.1,7.5,.95,3.35,bars=1,rails=(1.6,),frame=(.62,.61,.57),lit=.1),op(9.95,11.2,.15,3.0,'door',color=li('8C3B2E'),depth=.35,transom=.6),op(13.6,15.0,.95,3.35,bars=1,rails=(1.6,),frame=(.62,.61,.57),lit=.1),w(3.0,.55,5.7,.55,side='s+',**BRF),w(5.4,.55,5.7,.55,side='s+',**BRF)],dict(roof=GRT,ov=.05,mats={'s+':(PLASTER,(.36,.355,.32))})),('m',(-1,3,-1,9.4),('flat',3.0),hb('8C5642'),[op(.72,1.32,1.5,2.2,frame=(.07,.05,.04),bars=0),op(2.25,3.2,.15,2.3,'door',color=li('8C3B2E'))],{}),('m',(-9,22,9.4,20),('flat',3.0),hb('8C5642'),[],{})],_ogh)
# ================= school in the Ter Laken
SCO=fr(-2152.34,-1368.40,-2160.10,-1384.65)
def _sco(M,DT,at,g0,R,Q,col):
    WB=(PAINT,(.76,.76,.73)); R(0,18,-.2,.45,*hb('4F4540'),.03); R(3.5,6.7,4.1,6.9,PAINT,(.45,.45,.44),.08); R(3.6,6.6,4.2,6.8,*WB,.10); R(10.4,16.4,4.5,6.6,PAINT,(.45,.45,.44),.08); R(10.5,16.3,4.6,6.5,*WB,.10); R(.05,.6,1.2,1.65,*WB,.05); R(9.7,10.15,1.4,1.85,PAINT,(.04,.30,.10),.05); R(9.65,9.9,.95,1.3,PAINT,BLK,.10)
    for c in(1.5,5.1,12.6,16.3): R(c-.75,c+.75,2.72,2.98,PAINT,(.06,.062,.066),.10)
    for c in(1.5,8.7,17.0): R(c-.75,c+.75,6.35,6.6,PAINT,(.06,.062,.066),.10)
    for i in(0,1): prism(M,DT,rect(at,7.7,9.7,-.7+.35*i,0),g0-.2,g0+.14*(i+1),*BSC,g0)
    hip(M,at,g0,(0,18,0,12),8.1,11.0,.75,(TILE,(.17,.135,.105)))
sco=plain(SCO,18,[('m',(-1,18.2,-1,12),('flat',8.05),hb('9B573F'),up([(1.5,1.3),(5.1,1.3),(12.6,1.3),(16.3,1.3)],.95,2.75,WTF,rails=(1.3,))+up([(1.5,1.3),(8.7,1.3),(17.0,1.0)],4.7,6.35,WTF)+[op(8.0,9.4,.28,2.75,'door',color=(.76,.76,.74),transom=.4,depth=.35)]+[w(t,1.3,z,1.6,side=sd,bars=1,**WTF) for sd in('s-','s+') for t in(3,6,9) for z in(.95,4.7)],dict(par=.02)),('m',(-1,18.2,12,20),('flat',3.0),hb('9B573F'),[],{}),('m',(18.2,22,-1,20),('flat',3.0),hb('9B573F'),[op(18.7,21.4,.05,2.4,'door',color=(.05,.12,.30))],{})],_sco)
def _scn(M,DT,at,g0,R,Q,col):
    ST=(STONE,(.27,.27,.245)); CB=(PLASTER,(.62,.60,.54)); R(22,71,-.2,.9,*ST,.05); [R(22,67,z,z+.2,*CB,.05) for z in(.92,2.95,4.0,5.85)]; R(26,30.5,3.2,3.95,PAINT,(.74,.73,.68),.09); block(M,at,62.6,66.4,-1.6,0,2.75,2.95,PAINT,(.45,.46,.47),g0); [post(M,at(s,-1.45),g0-.1,g0+2.75,.09,PAINT,(.45,.46,.47),g0) for s in(62.8,66.2)]
    for i in range(6): rooflight(M,at,g0,25+i*7,25.8+i*7,(2.0,7.3),(3.2,8.0))
    bar(M,at(22,-.25),at(67,-.25),g0+6.05,g0+6.05,.14,.16,PAINT,(.10,.105,.11),g0)
_cw=[24.4,28.2,40.6,44.4,48.2,52.0,55.8,59.6]
scn=plain(SCO,71,[('m',(22,67,-1,11.5),('t',(0,6.2),(5.6,8.9),(11.5,5.0)),hb('8B5242'),[op(c-1.4,c+1.4,z,z+1.75,bars=3,rails=(1.2,),**WTF) for c in _cw for z in(1.15,4.2)]+[op(34.2,36.2,.95,5.8,bars=1,rails=(2.1,3.2),frame=WHT,lit=.3),op(31.4,33.4,.05,2.4,'door',color=(.78,.78,.76)),op(63.4,65.6,.05,2.5,'door',color=(.78,.78,.76)),op(62.6,66.0,4.2,5.95,bars=3,rails=(1.2,),**WTF)]+[('t+',c,2.6,z,z+1.6,'win',dict(bars=2,**WTF)) for c in(26,31,36,41,46,51,56,61) for z in(1.1,4.0)],dict(roof=(TILE,(.24,.115,.075)),ov=.35,edge=(.12,.12,.13))),('m',(67,75,-1,30),('flat',4.6),hb('8B5242'),[op(68,70.4,1.1,2.8,bars=2,**WTF)],{}),('m',(22,67,11.5,30),('flat',3.8),hb('8B5242'),[],{})],_scn)
def _scz(M,DT,at,g0,R,Q,col):
    R(-31,-5,-.2,.6,*hb('5A4A42'),.03); R(-12.5,-8,3.35,4.15,PAINT,(.76,.76,.72),.07)
scz=plain(SCO,18,[('m',(-60,-4.6,-3,13),('t',(0,7.4),(6.4,12.6),(12.6,7.4)),hb('96543F'),[op(c-1.4,c+1.4,z,z+1.8,bars=3,rails=(1.2,),**WTF) for c in(-28,-24.2,-20.4,-16.6,-12.8,-9.0) for z in(1.0,4.7)]+[('s+',c,1.3,z,z+1.7,'win',dict(bars=1,**WTF)) for c in(3.5,9) for z in(1.0,4.7)]+[('t+',c,2.6,z,z+1.7,'win',dict(bars=2,**WTF)) for c in(-27,-22,-17,-12) for z in(1.0,4.7)],dict(roof=ORT,ov=.35,edge=(.16,.18,.21))),('m',(-60,-4.6,13,40),('flat',3.6),hb('96543F'),[],{})],_scz)
def schoolyard(M,DT,col):
    """blue gates, red-striped bollards along the pavement, bicycle hoops"""
    at=frame(*SCO); g0=ground(*at(5,-2)); BL=(PAINT,(.02,.10,.34)); boll(M,at,[(1.0+i*2.7,-4.0) for i in range(26) if not 18.4<1.0+i*2.7<22],g0,.8,(.22,.17,.12),red=True); [solid(col,rect(at,1.0+i*2.7-.1,1.0+i*2.7+.1,-4.1,-3.9)) for i in range(26) if not 18.4<1.0+i*2.7<22]
    for s in(-4.4,-.15): y=ground(*at(s,.3)); prism(M,DT,rect(at,s-.22,s+.22,.1,.54),y-.1,y+1.5,*hb('8B5242'),g0,BSC)
    y=ground(*at(-2.3,.3)); [bar(M,at(-4.2,.3),at(-.35,.3),y+z,y+z,.05,.06,*BL,g0) for z in(.12,1.1,1.85)]; [post(DT,at(-4.1+i*.15,.3),y+.1,y+2.0+.12*math.sin(i*.24),.025,*BL,g0) for i in range(25)]; solid(col,[at(-4.6,.3),at(.1,.3)])
    p=at(20,-4.2); post(M,p,ground(*p)-.1,ground(*p)+3.0,.09,PAINT,(.5,.51,.52),g0); disc(M,at,g0,20,-4.2,2.6,.34,(PAINT,(.70,.62,.05))); [hoop(M,at,-6-i*.8,-1.2,-6-i*.8,-.4,.8,g0,STEEL) for i in range(6)]; solid(col,rect(at,-10.2,-5.8,-1.2,-.4))
# ================= Dorpsstraat, north side
DCH=fr(-2194.27,-1172.77,-2179.23,-1181.02); AXA=fr(-2179.23,-1181.02,-2172.00,-1184.99); DUP=fr(-2205.38,-1166.63,-2194.27,-1172.77)
def _dch(M,DT,at,g0,R,Q,col):
    DS=(PAINT,(.030,.035,.040)); R(0,8.9,8.0,8.55,PAINT,(.30,.31,.32),.12)                                                                  # white block (no. 60)
    [R(a,c,z,z+.9,GLASS,(.5,.6,.65),.12) for a,c in((.7,3.5),(5.2,8.3)) for z in(3.3,6.0)]; [R(a,c,z+.9,z+.95,PAINT,(.25,.26,.27),.13) for a,c in((.7,3.5),(5.2,8.3)) for z in(3.3,6.0)]
    R(10.9,11.25,-.2,3.0,*DS,.05); R(16.9,17.2,-.2,3.0,*DS,.05); R(10.9,17.2,2.62,3.05,*DS,.05); R(9.0,10.9,-.2,.35,*BSC,.03); R(10.7,10.85,1.5,1.75,PAINT,(.66,.60,.30),.05)
    dormer(M,DT,at,g0,9.2,17.0,.7,5.5,8.0,9.9,(PAINT,(.033,.036,.042)),[(9.8+i*1.9,10.7+i*1.9) for i in range(4)]); bar(M,at(9,-.2),at(17.2,-.2),g0+7.55,g0+7.55,.14,.16,PAINT,BLK,g0)
dch=plain(DCH,17.2,[('m',(-1,9.0,-1,12),('flat',8.6),pt('EBECE8',PLASTER),[op(.7,3.5,3.3,5.4,sill=0,bars=2,**BKF),op(5.2,8.3,3.3,5.4,sill=0,bars=2,**BKF),op(.7,3.5,6.0,7.8,sill=0,bars=2,**BKF),op(5.2,8.3,6.0,7.8,sill=0,bars=2,**BKF),op(.6,3.6,.2,2.7,sill=0,bars=2,**GLZ),op(4.0,5.1,.05,2.4,'door',color=(.05,.055,.06)),op(5.5,8.5,.2,2.7,sill=0,bars=2,**GLZ)],{}),('m',(9.0,19,-1,12),('t',(0,7.6),(6,10.6),(12,7.0)),hb('8B5242'),up([(10.7,1.1),(13.1,1.1),(15.5,1.1)],3.9,5.7,BKF,rails=(1.35,))+[op(9.75,10.65,.05,2.3,'door',color=(.05,.055,.06),depth=.7),op(11.3,12.4,.05,2.6,sill=0,bars=0,rails=(2.2,),**GLZ),op(12.5,16.8,.2,2.6,sill=0,bars=2,frame=(.022,.024,.027),lit=.15)],dict(roof=DKT,ov=.15)),('m',(-1,19,12,40),('flat',3.1),hb('8B5242'),[],{})],_dch)
def _axa(M,DT,at,g0,R,Q,col):
    DS=(PAINT,li('5C6066')); skin(R,.0,1.6,-.2,2.9,[(.3,1.3,.05,2.3)],DS,.03); skin(R,2.2,7.0,-.2,2.9,[(2.6,6.4,1.1,2.25)],DS,.03); R(2.6,6.4,.2,1.05,PAINT,(.04,.043,.048),.05); dormer(M,DT,at,g0,2.0,6.4,1.0,5.5,8.0,9.9,(PAINT,(.045,.05,.058)),[(2.35+i*1.3,3.25+i*1.3) for i in range(3)]); chim(M,DT,at,g0,7.9,6.0,9.8,11.8,hb('854D3E'))
    f=face(M,at(8.25,0),at(8.25,13),g0)[0]; f(1.0,6.5,2.8,6.0,PAINT,(.70,.71,.68),.07); hedge(M,DT,at,9.0,9.8,-6.5,5,1.1,g0,3); solid(col,rect(at,9.0,9.8,-6.5,5))
axa=plain(AXA,8.25,[('m',(-1,9.5,-1,13.5),('t',(0,7.6),(6,10.7),(13.5,6.6)),pt('EBECE8',PLASTER),up([(1.5,1.05),(4.0,1.05),(6.6,1.05)],4.1,5.85,GYF)+[op(.3,1.3,.05,2.3,'door',color=(.07,.075,.08),depth=.5),op(2.6,6.4,1.1,2.25,bars=2,**WTF)],dict(roof=SLR,ov=.15,mats={'s+':hb('854D3E')})),('m',(-1,9.5,13.5,30),('flat',3.0),hb('854D3E'),[],{})],_axa)
def _dup(M,DT,at,g0,R,Q,col):
    DS=(PAINT,li('2C3035')); skin(R,0,12.7,-.2,3.05,[(1.2,9.6,.12,2.6),(10.8,11.9,.05,2.35)],DS,.04); dormer(M,DT,at,g0,1.0,6.4,.9,4.0,7.9,9.6,(PAINT,(.033,.036,.042)),[(1.5,3.2),(4.2,5.9)]); [rooflight(M,at,g0,s,s+.8,(1.2,8.25),(2.3,8.95)) for s in(8.2,10.6)]; bar(M,at(0,-.2),at(12.7,-.2),g0+7.0,g0+7.0,.14,.16,PAINT,BLK,g0)
dup=plain(DUP,12.7,[('m',(-1,14,-1,11.3),('t',(0,7.2),(3.9,10.2),(11.3,5.6)),(PAINT,(.76,.77,.74)),up([(1.9,1.05),(4.9,1.05),(7.9,1.05),(10.9,1.05)],4.2,5.7,BKF)+[op(1.2,3.2,.12,2.6,sill=0,bars=0,**GLZ),op(3.3,5.3,.12,2.6,sill=0,bars=0,**GLZ),op(5.4,6.5,.05,2.6,sill=0,bars=0,rails=(2.2,),**GLZ),op(6.6,9.6,.12,2.6,sill=0,bars=1,**GLZ),op(10.8,11.9,.05,2.35,'door',color=(.05,.055,.06))],dict(roof=DKT,ov=.15,mats={'t+':hb('8B5242')})),('m',(-1,14,11.3,40),('flat',3.1),hb('8B5242'),[],{})],_dup)
BRD=fr(-2297.61,-1118.10,-2286.83,-1123.71)
def _brd(M,DT,at,g0,R,Q,col):
    CR=(PAINT,(.76,.75,.70)); R(.2,6.4,2.62,3.27,*CR,.12); [rooflight(M,at,g0,s,s+.8,(1.4,10.4),(2.4,11.38)) for s in(1.2,4.2,7.2,10.2)]; bar(M,at(0,-.25),at(12.15,-.25),g0+8.8,g0+8.8,.16,.2,PAINT,WHT,g0); chim(M,DT,at,g0,.4,4.5,13.0,14.6,hb('8B6A58')); post(DT,at(12.0,-.08),g0,g0+8.8,.09,METAL,(.4,.41,.42),g0)
    hh=2.35; y=ground(*at(13,-2)); [bar(M,at(12.6,t),at(12.6,t+2.5),y+z,y+z,.04,.04,PAINT,li('3D694D'),g0) for t in(-7,-4.5,-2,.5) for z in(.1,.5,.9,1.3,1.75)]; [post(M,at(12.6,-7+i*2.5),y-.1,y+1.8,.06,PAINT,li('3D694D'),g0) for i in range(5)]; solid(col,[at(12.6,-7),at(12.6,3)])
brd=plain(BRD,12.15,[('m',(-1,13,-1,11),('t',(0,9.0),(4.5,13.4),(11,7.4)),hb('A98874'),[op(.5,3.9,.2,2.45,sill=0,bars=2,arch=1,rise=.45,**GYF),op(4.4,5.9,.05,2.35,'door',color=(.60,.60,.57),depth=.35),op(6.9,10.5,.05,2.65,'garage',color=(.035,.034,.033),depth=1.2,arch=1,rise=.5)]+[op(a,b,z,z+1.4,bars=n,frame=WHT,shutter=q,shc=(.80,.80,.77)) for z,k in((4.1,0),(6.9,1)) for a,b,n,q in((.9,3.3,2,.45*k),(4.6,5.5,0,1.0 if not k else .5),(7.3,9.8,2,1.0))]+[w(3,1.1,4.1,1.3,side='s+',**WTF),w(6.5,1.1,6.9,1.3,side='s+',**WTF)],dict(roof=GRT,ov=.25,edge=WHT)),('m',(-1,13,11,30),('flat',3.2),hb('A98874'),[],{})],_brd)
HER=fr(-2231.63,-1151.60,-2218.84,-1158.45); HEM=sub(HER,-16.7,-8.0,.7,-6.0)
def heritage(part):
    def f(g,M0,DT,g0,zb,col):
        M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,HEM if part else HER,17.5 if part else 23); CS=dict(frame=li('E9E2CC'),lit=.15)
        if part==0:
            m((-1,24,-1,11),('t',(0,4.4),(3,8.7),(10,4.0)),hb('8C5343'),[op(1.6,2.3,3.4,4.1,**CS),op(4.8,5.5,3.4,4.1,**CS),op(1.5,2.5,1.0,2.0,**CS),op(3.4,4.5,.05,2.2,'door',color=li('6B4A35')),op(5.6,6.6,1.0,2.0,**CS),op(8.0,9.0,2.95,4.05,'door',color=li('6B4A35')),op(9.8,12.4,.05,2.3,'garage',color=(.40,.41,.42)),op(13.1,14.1,.05,2.2,'door',color=li('6B4A35'))],roof=(TILE,(.33,.14,.078)),ov=.12); m((14.6,22,-4,0),('flat',4.6),hb('8C5343'),[],roof=(TILE,(.33,.14,.078)))
            y=ground(*at(5,-3.4)); q=rect(at,.4,14.4,-3.55,-3.25); prism(M,DT,q,y-.2,y+2.0,*hb('8C5B49'),g0,BSC); solid(col,q)
        else:
            m((-2,19,-1,10.4),('t',(0,6.3),(5.2,9.7),(10.4,6.3)),hb('8B5848'),[op(c-.52,c+.52,1.05,2.85,bars=1,rails=(1.1,),**CS) for c in HC if c!=HC[3]]+[op(c-.5,c+.5,4.2,5.55,frame=li('E9E2CC'),shutter=1.0,shc=(.78,.77,.71)) for c in HC]+[op(HC[3]-.6,HC[3]+.6,.32,2.8,'door',color=li('6B4A2E'),arch=1,rise=.35)],roof=SLR,ov=.2,mats={'s-':(PLASTER,(.36,.33,.28))}); m((-3,19,10.4,40),('flat',4.4),hb('8B5848'),[],roof=FLAT_D)
            o=0; [R(o+c+k*.86-.27,o+c+k*.86+.27,1.0,2.9,LOUVRE,(.78,.77,.70),.05) for c in HC if c!=HC[3] for k in(-1,1)]; R(0,17.5,-.2,.65,*LST,.05); [R(o+c-.3,o+c+.3,.2,.42,PAINT,(.03,.03,.03),.06) for c in HC if c!=HC[3]]
            for i,(z,d) in enumerate(((5.85,.06),(6.0,.12),(6.15,.2))): R(0,17.5,z,z+.12,PAINT,(.76,.76,.72),d)
            for a,c in((-.95,-.62),(.62,.95)): R(o+HC[3]+a,o+HC[3]+c,.0,3.05,*BSC,.08)
            R(o+HC[3]-1.05,o+HC[3]+1.05,3.0,3.35,*BSC,.14); [prism(M,DT,rect(at,HC[3]-1.1,HC[3]+1.1,HT-.8+.4*i,HT),g0-.2,g0+.16*(i+1),*BSC,g0) for i in(0,1)]; [bar(M,at(c,HT-.05),at(c+.18,HT-.05),g0+3.5,g0+3.9,.04,.05,*IRON,g0) for c in(HC[0]-1,(HC[2]+HC[3])/2,HC[5]+.9)]; p=at(8.7,5.2); post(M,p,g0+9.6,g0+11.6,.06,*IRON,g0)
        solid(col,g); return 1
    return f
HT=0; HC=[1.9,4.6,7.3,10.0,12.7,15.4]
def ironfence(M,DT,col):
    """wrought-iron fence of the old brewery garden: stone posts, spearheads, rings below"""
    a,b=(-2284.5,-1121.5),(-2251.5,-1138.5); a=pos(HER,-52,-7.2); b=pos(HER,-16.8,-7.2); at=frame(*fr(*a,*b)); L=math.dist(a,b); g0=ground(*at(L/2,0)); G=(PAINT,li('2B302C')); PS=(STONE,(.40,.39,.36)); n=9
    prism(M,DT,rect(at,0,L,-.12,.12),g0-.4,g0+.28,*PS,g0)
    for i in range(n+1): s=L*i/n; prism(M,DT,rect(at,s-.17,s+.17,-.17,.17),g0-.4,g0+1.5,*PS,g0); prism(M,DT,rect(at,s-.21,s+.21,-.21,.21),g0+1.5,g0+1.6,*PS,g0,under=True)
    for i in range(n):
        u,v=L*i/n+.17,L*(i+1)/n-.17; [bar(M,at(u,0),at(v,0),g0+z,g0+z,.04,.05,*G,g0) for z in(.35,.72,1.42)]; k=int((v-u)/.13); [(post(DT,at(u+(j+.5)*(v-u)/k,0),g0+.35,g0+1.62,.022,*G,g0),bar(DT,at(u+j*(v-u)/k,0),at(u+(j+1)*(v-u)/k,0),g0+(.38 if j%2 else .68),g0+(.68 if j%2 else .38),.02,.02,*G,g0)) for j in range(k)]
    solid(col,[at(0,0),at(L,0)])
# ================= Dorpsstraat, south side west of the church
D71=fr(-2200.95,-1144.61,-2206.76,-1141.30)
def _d71(M,DT,at,g0,R,Q,col): R(-2.5,6.7,-.2,.65,*BSC,.04); [R(s,s+.6,.1,1.2,PAINT,(.42,.43,.44),.35) for s in(-2.3,-1.6)]
CSH=dict(shutter=1.0,shc=(.74,.71,.60),frame=(.60,.58,.50))
d71=plain(D71,6.7,[('m',(-3,7.5,-1,9.5),('t',(0,7.5),(3.5,10.9),(9.5,6.2)),hb('6E584B'),[op(-1.7,-.1,.95,2.4,**CSH),op(.6,1.55,.05,2.3,'door',color=(.35,.36,.37)),op(2.4,5.8,.75,2.45,**CSH)]+[op(c-.55,c+.55,4.0,5.5,**CSH) for c in(-1.4,1.1,3.6,5.8)],dict(roof=DKT,ov=.2)),('m',(-4,9,9.5,40),('flat',3.3),hb('6E584B'),[],{})],_d71)
BRW=fr(-2228.14,-1129.03,-2243.76,-1120.51)                                                                                 # brewery house: two footprints, one front
def _brw(M,DT,at,g0,R,Q,col):
    R(4,17.8,-.2,.45,*BSC,.03); GS=(STONE,(.42,.415,.39)); [(R(c-w_/2-.14,c+w_/2+.14,z1,z1+.16,*GS,.04),[R(c+k*(w_/2+.07)-.07,c+k*(w_/2+.07)+.07,z0,z1,*GS,.04) for k in(-1,1)]) for c,w_,z0,z1 in((5.8,1.8,.95,2.45),(8.0,1.2,.05,2.35),(12.45,1.05,.05,2.35))]
    blade(M,at,4.9,3.6,5.3,.6,li('424448'),g0); blade(M,at,4.9,3.5,3.62,.6,(.45,.04,.03),g0,.12); fan(M,[Q(8.0+.48*math.cos(j*math.pi/10),2.85+.28*math.sin(j*math.pi/10),.06) for j in range(20)],*GOLD,g0); fan(M,[Q(8.0+.43*math.cos(j*math.pi/10),2.85+.23*math.sin(j*math.pi/10),.08) for j in range(20)],PAINT,(.75,.74,.70),g0)
    [R(a,b,z0,z1,PAINT,(.66,.66,.63),.08) for a,b,z0,z1 in((7.0,7.1,3.3,5.3),(9.2,9.3,3.3,5.3),(7.0,9.3,5.2,5.3))]; R(13.1,13.4,1.2,1.55,PAINT,(.5,.51,.52),.08); R(4,17.8,6.3,6.55,PAINT,(.76,.76,.73),.12); chim(M,DT,at,g0,17.3,3.5,9.2,10.8,hb('8B4A3B'))
    f=face(M,at(4,14),at(4,0),g0)[0]; [(f(a,a+.85,4.3,4.95,PAINT,(.70,.71,.70),.35),f(a+.2,a+.65,4.36,4.88,PAINT,(.15,.155,.16),.36)) for a in(8.4,9.8)]
    y=ground(*at(3.2,3)); q=rect(at,3.35,3.75,1.2,2.8); prism(M,DT,q,y-.1,y+.45,WOOD,(.55,.53,.48),g0,(GRAVEL,(.05,.035,.02))); [bush(DT,at,3.55,1.35+i*.25,.4,.18,.28,(.55,.18,.02) if i%2 else (.07,.17,.04),g0,i) for i in range(6)]; solid(col,q)
_bo=[op(4.9,6.7,.95,2.45,bars=1,frame=(.45,.45,.43),lit=.1),op(7.4,8.6,.05,2.35,'door',color=(.45,.45,.43),depth=.4,light=1),op(9.3,11.2,.95,2.45,bars=1,**GYF),op(11.93,12.98,.05,2.35,'door',color=(.07,.075,.08),depth=.4),op(13.7,15.8,.95,2.45,bars=1,**GYF),op(4.9,6.7,4.0,5.25,bars=1,**GYF),op(9.3,11.1,4.0,5.25,bars=1,**GYF),op(12.05,12.85,4.0,5.25,**GYF),op(13.7,15.8,4.0,5.25,bars=1,**GYF),w(4,.8,1.0,1.1,side='s-',**GYF),w(4,.8,4.1,.9,side='s-',**GYF),w(11,1.8,4.1,1.0,side='s-',bars=1,**GYF)]
brw=lambda k:plain(BRW,17.8,[('m',(-1,19,-1,7),('t',(0,6.4),(3.5,9.7),(7,6.4)),hb('8B4A3B'),_bo,dict(roof=(TILE,(.085,.075,.068)),ov=.2)),('m',(-1,19,7,17),('flat',6.2),hb('8B4A3B'),_bo[-1:],{}),('m',(-1,20,17,50),('flat',3.4),hb('8B4A3B'),[],{})],_brw if k==0 else None)
ELG=fr(-2243.76,-1120.51,-2263.27,-1110.24)
def _elg(M,DT,at,g0,R,Q,col):
    YB=hb('B5946D'); DF=(PAINT,li('36383B')); CW=(PAINT,(.72,.71,.65)); L=22.0
    for a,b,k in((1.0,10.4,0),(11.6,21.0,1)):
        R(a,b,2.68,3.45,*((PAINT,(.70,.69,.64)) if k else (PAINT,(.03,.10,.32))),.16); not k and R(a+5.6,b,2.70,3.43,PAINT,(.50,.03,.03),.17); k and R(a,b,.05,.5,PAINT,li('B62E57'),.03)
        [(post(M,at(a+i*(b-a)/4,-.32),g0-.1,g0+2.7,.16,*CW,g0)) for i in range(5)]; block(M,at,a-.2,b+.2,-.42,0,3.45,3.55,*CW,g0)
    [R(0,L,z,z+.22,*hb('A78561'),.02) for z in(3.78,5.62)]
    for c,h in((4.2,.25),(11.0,0),(17.2,.25)): bow(M,DT,at,g0,c,3.0,.75,4.0,5.5+h*.0,CW,n=7); [fan(M,[P3(*at(c-1.7+3.4*i/7,-1.0*math.sin(math.pi*i/7)-.05),g0+5.75),P3(*at(c-1.7+3.4*(i+1)/7,-1.0*math.sin(math.pi*(i+1)/7)-.05),g0+5.75),P3(*at(c,1.9),g0+8.15)],TILE,(.125,.115,.105),g0,True) for i in range(7)]
    [rooflight(M,at,g0,s,s+.8,(1.8,8.0),(2.9,8.85)) for s in(1.0,7.2,13.6,20.2)]; blade(M,at,11.0,2.7,3.2,.5,(.72,.72,.69),g0); [feather(M,at,s,-1.6,2.6,c,g0) for s,c in((2.0,(.50,.03,.03)),(8.5,(.03,.10,.35)))]; aboard(M,at,6.0,-1.6,.6,1.0,(.03,.03,.033),g0); post(DT,at(.1,-.08),g0,g0+6.5,.09,METAL,(.4,.41,.42),g0)
_eo=[op(1.1,4.0,.25,2.6,sill=0,bars=1,**GLZ),op(4.1,6.3,.25,2.6,sill=0,bars=0,**GLZ),op(6.4,7.7,.05,2.6,'door',color=(.045,.048,.052),depth=.9,light=1),op(7.8,10.3,.25,2.6,sill=0,bars=1,**GLZ),op(11.7,15.2,.5,2.6,sill=0,bars=2,frame=(.04,.043,.047),lit=.5),op(15.4,16.7,.05,2.6,'door',color=(.045,.048,.052),depth=.7,light=1),op(16.9,20.9,.5,2.6,sill=0,bars=2,frame=(.04,.043,.047),lit=.5)]+[op(c-.5,c+.5,4.1,5.45,bars=0,**WTF) for c in(1.4,7.6,14.1,20.6)]
elg=lambda k:plain(ELG,22,[('m',(-1,23,-1,9.5),('t',(0,6.6),(4.5,9.8),(9.5,6.0)),hb('B5946D'),_eo,dict(roof=(TILE,(.095,.092,.088)),ov=.25,edge=(.74,.73,.68))),('m',(-2,24,9.5,60),('flat',3.6),hb('9A7A5C'),[],{})],_elg if k==0 else None)
NDO=fr(-2263.27,-1110.24,-2271.96,-1104.79)
def _ndo(M,DT,at,g0,R,Q,col):
    BR=hb('924F41'); CP=(CONCRETE,(.36,.345,.32)); L=10.25; st=[(0,1.6,6.6),(1.6,3.4,7.1),(3.4,6.85,7.7),(6.85,8.65,7.1),(8.65,L,6.6)]
    for a,b,z in st: block(M,at,a,b,-.02,.3,5.9,z,*BR,g0); block(M,at,a-.05,b+.05,-.1,.36,z,z+.13,*CP,g0)
    R(0,L,-.2,.4,*CP,.03); R(1.0,8.8,2.5,3.25,PAINT,(.72,.73,.73),.12); R(3.4,6.4,2.5,3.25,PAINT,li('1E4D8C'),.13); bow(M,DT,at,g0,5.1,1.5,.55,3.95,5.3,(PAINT,(.70,.69,.65)),frame=WHT,flat=.8); R(4.83,5.37,5.85,6.5,*LST,.06); R(4.93,5.27,5.95,6.4,STONE,(.36,.35,.31),.08)
    [R(.12,.87,z,z+.95,PAINT,c,.05) for z,c in((.5,(.10,.10,.105)),(1.5,(.55,.42,.10)))]; R(8.95,9.7,.9,2.0,PAINT,(.35,.10,.08),.05); [R(9.8,10.1,.9+i*.38,1.22+i*.38,PAINT,BLK,.1) for i in range(3)]
ndo=plain(NDO,10.25,[('m',(-1,11.5,-1,14),('flat',6.0),hb('924F41'),[op(1.1,3.7,.35,2.45,sill=0,bars=1,**GLZ),op(3.8,6.0,.05,2.45,sill=0,bars=1,depth=1.0,**GLZ),op(6.1,8.7,.35,2.45,sill=0,bars=1,**GLZ),op(1.1,3.3,3.95,5.2,bars=1,**WTF),op(6.9,9.1,3.95,5.2,bars=1,**WTF)],{}),('m',(-2,13,14,60),('flat',4.2),hb('924F41'),[],{})],_ndo)
HEN=fr(-2271.96,-1104.79,-2281.16,-1100.06); GRC=(.03,.42,.12)
def _hen(M,DT,at,g0,R,Q,col):
    DS=(PAINT,(.032,.035,.040)); R(.9,9.4,2.55,2.95,*DS,.06); R(.9,1.05,-.2,2.55,*DS,.06); R(9.25,9.4,-.2,2.55,*DS,.06); bar(M,at(0,-.22),at(10.34,-.22),g0+6.45,g0+6.45,.18,.26,PAINT,BLK,g0); blade(M,at,8.9,3.6,4.2,.7,(.72,.73,.72),g0); f=[(at(8.9+k*.07,0)) for k in(-1,1)]
    for k,(a,b) in((-1,((8.83,-.2),(8.83,-.66))),(1,((8.97,-.66),(8.97,-.2)))): r=face(M,at(*b),at(*a),g0)[0]; r(.05,.41,3.83,3.97,PAINT,GRC,.02); r(.16,.30,3.70,4.10,PAINT,GRC,.02)
    post(DT,at(.1,-.08),g0,g0+6.5,.09,METAL,(.4,.41,.42),g0); y=ground(*at(10.0,-.8)); post(M,at(9.9,-.7),y,y+1.0,.08,PAINT,(.4,.41,.42),g0); q=rect(at,9.7,10.1,-.85,-.55); prism(M,DT,q,y+.95,y+1.5,PAINT,(.52,.10,.03),g0,under=True); solid(col,q)
hen=plain(HEN,10.34,[('m',(-1,11.5,-1,11),('t',(0,6.7),(5,9.6),(11,6.2)),pt('E4E2D8',PLASTER),[op(1.1,2.5,.05,2.5,'door',color=(.040,.043,.048),depth=1.0,light=1),op(2.7,9.2,.15,2.5,sill=0,bars=2,frame=(.040,.043,.048),lit=.5),op(1.1,5.9,4.0,5.35,bars=1,**GYF)],dict(roof=DKT,ov=.15,mats={'s-':hb('8A4F41')})),('m',(-1,11.5,11,40),('flat',3.4),hb('8A4F41'),[],{})],_hen)
D89=fr(-2281.16,-1100.06,-2290.59,-1095.20)
def _d89(M,DT,at,g0,R,Q,col): block(M,at,-.05,10.65,-.5,.3,9.2,9.6,CONCRETE,(.50,.495,.47),g0); R(3.7,9.9,2.45,2.9,PAINT,(.62,.63,.63),.08); R(10.1,10.5,0,.95,PAINT,(.45,.46,.47),.4); post(DT,at(.1,-.08),g0,g0+9.2,.09,METAL,(.4,.41,.42),g0)
d89=plain(D89,10.61,[('m',(-1,11.5,-1,14),('flat',9.3),hb('875345'),[op(.35,3.15,.05,2.7,'garage',color=(.03,.03,.032),depth=1.4),op(3.8,5.7,.45,2.4,bars=1,**GYF),op(6.6,7.65,.05,2.3,'door',color=(.05,.055,.06),light=1),op(7.9,9.7,.45,2.4,bars=1,**GYF)]+[op(a,b,z,z+h,bars=n,**GYF) for z in(3.9,6.7) for a,b,h,n in((.5,2.9,1.4,1),(4.0,4.9,.95,0),(6.3,9.8,1.4,3))],{}),('m',(-1,11.5,14,40),('flat',3.4),hb('875345'),[],{})],_d89)
MON=fr(-2347.37,-1086.34,-2336.46,-1090.57)
def _mon(M,DT,at,g0,R,Q,col):
    YL=(PAINT,li('DFBA3B')); OC=(PAINT,li('C48A2A')); f=face(M,at(0,11),at(0,0),g0)[0]; R(0,11.7,-.2,.9,*OC,.02); f(0,11,-.2,.9,*OC,.02); f(9.6,10.5,2.0,2.6,PAINT,(.03,.28,.10),.05); f(9.67,10.43,2.07,2.53,PAINT,(.72,.72,.69),.06); [f(a-.05,a+1.0+1.05,.85,.95,*YL,.08) for a in(1.4,6.9)]; [f(c,c+.2,2.6,2.75,PAINT,BLK,.12) for c in(4.0,6.2)]
    p=at(1.2,4.0); post(M,p,g0+3,g0+6.8,.34,METAL,(.52,.53,.54),g0); post(M,p,g0+6.8,g0+6.95,.46,METAL,(.40,.41,.42),g0)
    for t in(3.0,8.5): y=ground(*at(-1.6,t)); post(M,at(-1.6,t),y,y+1.05,.12,WOOD,(.12,.08,.05),g0); prism(M,DT,rect(at,-1.95,-1.25,t-.35,t+.35),y+1.05,y+1.1,WOOD,(.14,.09,.06),g0,under=True); solid(col,rect(at,-1.9,-1.3,t-.3,t+.3))
_ws=dict(shutter=1.0,shc=(.80,.80,.78),frame=WHT)
mon=plain(MON,11.7,[('m',(-1,12.5,-2.5,5.6),('t',(0,3.6),(2.7,5.7),(5.6,3.9)),(PAINT,li('DFBA3B')),[op(9.2,10.4,.9,2.0,**_ws),w(1.4,2.0,.95,1.4,side='s-',**_ws),w(4.0,1.0,.05,2.1,'door',side='s-',color=(.66,.67,.67))],dict(roof=DKT,ov=.35,edge=(.76,.77,.76))),('m',(-1,12.5,5.6,30),('flat',3.0),(PAINT,li('DFBA3B')),[w(7.4,2.0,.95,1.4,side='s-',**_ws)],dict(edge=(.76,.77,.76)))],_mon)
# ================= Dorpsstraat east of the church
HUY=fr(-1878.3,-1247.4,-1869.91,-1244.70)
def _huy(M,DT,at,g0,R,Q,col):
    ST=(STONE,(.60,.56,.46)); CD=(PAINT,(.76,.75,.71)); BR=hb('8C5242'); BK_=dict(frame=(.05,.045,.042)); rr=lambda s:s*13.7
    R(0,13.7,-.2,.95,*ST,.04); [R(0,13.7,z,z+.16,*ST,.04) for z in(1.3,3.45,4.1,6.35)]; prism(M,DT,rect(at,-.3,14.0,-3.2,-.62),g0-.3,g0+.85,*ST,g0,CPV); [prism(M,DT,rect(at,5.4-.0,8.2,-3.2-.35*(4-i),-3.2),g0-.3,g0+.17*(i+1),*ST,g0) for i in range(4)]; solid(col,rect(at,-.3,5.3,-3.2,0)); solid(col,rect(at,8.3,14,-3.2,0))
    for s in(5.3,8.3): rail(M,[(s,-4.6),(s,-3.2)],at,1.2,g0,tint=(.05,.05,.055))
    for c in(2.1,11.5): bow(M,DT,at,g0,c,2.7,.75,1.35,3.4,ST,frame=(.055,.045,.040),flat=1.5,skirt=1.2)
    # curved gables over the outer bays
    for c in(2.1,11.5):
        pr=[(-2.0,8.0),(-2.0,8.6),(-1.65,8.75),(-1.45,9.4),(-1.05,9.75),(-1.0,10.4),(-.6,10.75),(0,11.35)]; pts=[(c+a,z) for a,z in pr]+[(c-a,z) for a,z in pr[-2::-1]]
        for t,r in((-.06,0),(.3,1)): fan_poly(M,[P3(*at(s,t),g0+z) for s,z in [pts[0]]+pts[:0:-1]],BR,g0,r)
        [fan(M,[P3(*at(a[0],-.12),g0+a[1]),P3(*at(b_[0],-.12),g0+b_[1]),P3(*at(b_[0],.36),g0+b_[1]),P3(*at(a[0],.36),g0+a[1])],*ST,g0,True) for a,b_ in zip(pts,pts[1:])]; R(c-.5,c+.5,8.35,9.4,PAINT,(.05,.045,.042),.08); R(c-.43,c-.03,8.42,9.33,*GLB,.095); R(c+.03,c+.43,8.42,9.33,*GLB,.095); [R(c-.62,c+.62,z,z+.12,*ST,.08) for z in(8.2,9.4)]
        slope(M,at,g0,c-1.9,c,(0,8.7),(4.0,10.6),*ORT); post(M,at(c,.1),g0+11.3,g0+11.9,.16,*ST,g0)
        prism(M,DT,rect(at,c-1.9,c+1.9,-.9,0),g0+4.25,g0+4.38,*ST,g0,under=True); y=g0+4.38                       # white iron balconies
        for a,b_ in(((c-1.85,-.85),(c+1.85,-.85)),((c-1.85,0),(c-1.85,-.85)),((c+1.85,-.85),(c+1.85,0))): n=int(math.dist(a,b_)/.13)+1; bar(M,at(*a),at(*b_),y+.92,y+.92,.05,.05,*CD,g0); bar(M,at(*a),at(*b_),y+.08,y+.08,.04,.04,*CD,g0); [post(DT,at(a[0]+(b_[0]-a[0])*i/n,a[1]+(b_[1]-a[1])*i/n),y,y+.92,.022,*CD,g0) for i in range(n+1)]
    awn(M,at,(4.9,-.05),(8.7,-.05),3.5,2.0,.7,li('8A3B31'),g0); R(4.9,8.7,3.6,4.05,*hb('7E4A3B'),.05); bar(M,at(0,-.35),at(13.7,-.35),g0+7.75,g0+7.75,.35,.22,PAINT,li('6E352C'),g0); chim(M,DT,at,g0,12.9,5.5,9.0,12.4,BR); chim(M,DT,at,g0,.8,5.5,9.0,12.4,BR)
    for a,b_ in((-9,-1.2),(15.2,20)): hedge(M,DT,at,a,b_,-13.5,-12.8,.8,g0,4); solid(col,rect(at,a,b_,-13.5,-12.8))
huy=plain(HUY,13.7,[('m',(-.5,13.7,-1.2,11.6),('t',(0,7.9),(4.2,10.7),(11.6,6.6)),hb('8C5242'),[op(4.0,4.9,1.2,3.4,bars=0,frame=(.05,.045,.042)),op(5.6,8.0,.9,3.35,'door',color=(.05,.04,.035),light=1,depth=.4),op(8.7,9.6,1.2,3.4,bars=0,frame=(.05,.045,.042))]+[op(c-.55,c+.55,4.45,6.6,bars=1,rails=(1.5,),arch=1,rise=.2,**WTF) for c in(1.2,3.1,6.8,10.5,12.4)],dict(roof=(TILE,(.16,.08,.058)),ov=.35,edge=li('6E352C'))),('m',(-3,20,11.6,40),('flat',3.6),hb('8C5242'),[],{}),('m',(13.7,20,5,11.6),('flat',3.0),hb('8C5242'),[op(14.2,16.6,.05,2.3,'garage',color=(.45,.46,.47))],{})],_huy)
PET=fr(-1924.07,-1239.06,-1918.41,-1239.14)
def petcomfort(g,M0,DT,g0,zb,col):
    """pet shop: annex at the street, low showroom under a green shingle skirt with a pointed porch, tall sheet hall behind"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,PET,5.66); GN=(SLATE,(.055,.088,.052)); BW=(WOOD,(.16,.10,.065)); RF=dict(frame=li('98342E'),lit=.2); DW=dict(frame=(.05,.035,.025),lit=.4); SH=(METAL,(.60,.61,.62))
    m((-1,5.8,-1,15),('flat',2.95),BW,[op(.6,4.1,.05,2.3,'garage',color=(.78,.78,.76)),op(4.5,5.4,.05,2.2,'door',color=(.16,.10,.065))]+[('s+',t,2.2,1.4,2.3,'win',dict(bars=2,**DW)) for t in(2.5,5.5,9)],roof=FLAT_D); m((-6,10.4,15,70),('flat',3.9),BW,[],roof=FLAT_D)
    m((10.4,45,14,70),('flat',6.1),SH,[('t-',c,1.5,4.2,5.1,'win',dict(bars=1,**RF)) for c in(11.9,13.6,16.8)]+[op(10.9,13.2,.2,2.4,sill=0,bars=1,**DW),op(13.3,15.3,.05,2.4,sill=0,bars=1,**DW),op(15.4,17.6,.2,2.4,sill=0,bars=1,**DW)]+[('s+',t,2.0,3.9,4.7,'win',dict(bars=1,frame=(.08,.03,.025),sill=0)) for t in range(18,52,5)],mats={'t-':hb('9D5C4B')},roof=(METAL,(.42,.43,.44)),edge=li('7A322C'))
    f=face(M,at(5.7,0),at(5.7,15),g0)[0]
    for a,b_,x in(((-.1,-.05),(5.75,-.05),0),((5.7,-.05),(5.7,15),1),((5.7,15),(10.5,15),0)):               # skirt of green shingles
        A,B=at(*a),at(*b_); L=math.dist(A,B); n=((B[1]-A[1])/L*.75,(A[0]-B[0])/L*.75); fan(M,[P3(A[0]+n[0],A[1]+n[1],g0+2.45),P3(B[0]+n[0],B[1]+n[1],g0+2.45),P3(*B,g0+4.1),P3(*A,g0+4.1)],*GN,g0,True)
    pk=at(13.6,13.6); C_=[(11.2,12.2),(16.0,12.2),(16.0,15.0),(11.2,15.0)]; [fan(M,[P3(*at(*C_[i]),g0+2.75),P3(*at(*C_[(i+1)%4]),g0+2.75),P3(*pk,g0+4.6)],*GN,g0,True) for i in range(4)]; prism(M,DT,rect(at,11.2,16,12.2,15),g0+2.55,g0+2.75,*BW,g0,under=True); [(post(M,at(s,12.5),g0-.1,g0+2.6,.24,*BW,g0),solid(col,rect(at,s-.15,s+.15,12.4,12.7))) for s in(11.5,15.7)]
    [fan(M,[P3(*at(12.2,15.6),g0+6.2),P3(*at(16.4,15.6),g0+6.2),P3(*at(14.3,15.6),g0+8.3)],PAINT,(.62,.60,.42),g0,True)]
    for s in(20.0,22.0): post(M,at(s,1.5),g0-.1,g0+5.6,.14,PAINT,(.50,.51,.52),g0)                        # lattice pylon with blank boards
    [bar(M,at(20,1.5),at(22,1.5),g0+z0,g0+z1,.04,.04,PAINT,(.50,.51,.52),g0) for z0,z1 in((.3,1.4),(1.4,.3),(1.6,1.6))]; [bar(M,at(20.1,1.5),at(21.9,1.5),g0+z,g0+z,.1,1.15,PAINT,c,g0) for z,c in((1.8,(.70,.71,.68)),(3.05,(.10,.32,.08)),(4.3,(.70,.62,.22)))]; solid(col,rect(at,19.9,22.1,1.4,1.6)); signpanel(M,at,24.0,1.0,1.2,.7,1.6,(.70,.70,.67),g0,pc=BLK)
    solid(col,g); return 1
STA=fr(-1759.84,-1190.36,-1795.31,-1201.83)
def _sta(M,DT,at,g0,R,Q,col):
    BG=(PAINT,li('4F2A27')); block(M,at,21.8,37.2,-.35,0,3.0,4.1,*BG,g0); R(.1,.9,.3,3.4,PAINT,(.45,.46,.47),.06); [R(.18,.82,.4+i*.74,1.05+i*.74,PAINT,c,.08) for i,c in enumerate(((.55,.55,.52),(.05,.12,.32),(.55,.55,.52),(.40,.03,.03)))]; block(M,at,5.5,9.5,-.03,.3,5.0,5.8,*hb('864538'),g0); vends(R,13.0,1.1,1.9,(.50,.04,.04))
sta=plain(STA,37,[('m',(-1.5,14.5,-1,9),('flat',4.9),hb('864538'),[op(1.2,3.4,1.0,2.4,bars=1,frame=(.72,.72,.69),lit=.5),op(3.8,4.8,.05,2.35,sill=0,bars=0,rails=(1.0,),frame=(.45,.04,.03),lit=.6),op(4.9,6.3,1.0,2.4,bars=0,frame=(.45,.04,.03),lit=.5),op(7.2,10.4,.05,3.2,'garage',color=(.05,.05,.052),depth=1.5),op(11.2,12.4,1.1,2.1,bars=0,**WTF)],{}),('m',(14.5,21.8,-1,9),('flat',6.5),hb('864538'),[op(15.2,16.2,.05,2.3,'door',color=(.45,.04,.03)),op(16.6,17.6,.05,2.3,'door',color=(.45,.04,.03)),op(15.2,17.4,3.9,5.2,bars=1,**WTF),op(18.6,20.8,3.9,5.2,bars=1,**WTF)],{}),('m',(-4,21.8,9,17),('t',(9,6.0),(13,8.8),(17,6.0)),hb('864538'),[],dict(roof=(TILE,(.24,.12,.068)))),('m',(21.8,40,-1,16.2),('flat',3.7),hb('864538'),[op(22.8,27.2,.05,2.85,'garage',color=(.04,.04,.042),depth=3.0),op(27.8,29.2,1.1,2.4,bars=0,frame=(.45,.04,.03)),op(30.0,34.4,.05,2.85,'garage',color=(.04,.04,.042),depth=3.0)],dict(edge=li('4F2A27'))),('m',(-6,40,16.2,50),('flat',4.3),hb('864538'),[],{})],_sta)
def pumps(g,M0,DT,g0,zb,col):
    """canopy of the fuel station with three pump islands"""
    M=Fine(M0,1.0,1.3); at=frame(*STA); q=orient(g); prism(M,DT,q,g0+4.35,g0+5.05,PAINT,(.035,.038,.042),g0,(PAINT,(.12,.12,.125)),under=True); cap(M,q.buffer(-.1),g0+4.34,PAINT,(.62,.63,.62),g0,False)
    for s in(1.5,8.2,15.0,21.7): post(M,at(s,-4.2),g0-.1,g0+4.4,.2,PAINT,(.70,.70,.68),g0); solid(col,rect(at,s-.15,s+.15,-4.35,-4.05)); prism(M,DT,rect(at,s-.35,s+.35,-4.6,-3.8),g0-.1,g0+.4,CONCRETE,(.35,.34,.32),g0)
    for s in(4.8,11.6,18.4):
        q=rect(at,s-1.3,s+1.3,-3.6,-2.6); prism(M,DT,q,g0-.1,g0+.16,CONCRETE,(.45,.44,.42),g0); solid(col,q)
        for k in(-.65,.65): prism(M,DT,rect(at,s+k-.38,s+k+.38,-3.35,-2.85),g0+.16,g0+1.75,PAINT,(.66,.67,.66),g0); [(f:=face(M,at(s+k-x*.38,t),at(s+k+x*.38,t),g0)[0])(.08,.68,1.05,1.6,PAINT,(.05,.055,.06),.02) or f(.04,.72,.3,.75,PAINT,(.45,.03,.03),.02) for x,t in((1,-3.35),(-1,-2.85))]
    return 1
CEM=fr(-1800,-1212,-1742,-1197)
def cemetery(M,DT,col,part):
    """municipal cemetery: Gothic gate and railing, brick walls, straight path, rows of dark stones, calvary cross"""
    import random
    at=frame(*CEM); g0=ground(*at(28,13)); r=random.Random(5+part); BR=hb('8F4D3D'); GS=(STONE,(.27,.28,.27)); IG=(PAINT,li('222624')); T0=13.2
    STN=((.10,.10,.105),(.16,.16,.165),(.24,.23,.22),(.30,.29,.27),(.07,.07,.075))
    def pier(s,h=2.6):
        y=ground(*at(s,T0)); q=lambda k:rect(at,s-k,s+k,T0-k,T0+k); prism(M,DT,q(.42),y-.2,y+.45,*GS,g0); prism(M,DT,q(.37),y+.45,y+h,*BR,g0); prism(M,DT,q(.46),y+h,y+h+.14,*GS,g0,under=True); e=.42
        for i in range(4): a,b_=[(s+x*e,T0+z*e) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))][i:i+2] if i<3 else ((s-e,T0+e),(s-e,T0-e)); m=((a[0]+b_[0])/2,(a[1]+b_[1])/2); fan(M,[P3(*at(*a),y+h+.14),P3(*at(*b_),y+h+.14),P3(*at(*m),y+h+.95)],*GS,g0,True); [fan(M,[P3(*at(*p),y+h+.14),P3(*at(*m),y+h+.95),P3(*at(s,T0),y+h+.95)],*GS,g0,True) for p in(a,b_)]
        post(M,at(s,T0),y+h+.9,y+h+1.4,.09,*GS,g0); bar(M,at(s-.17,T0),at(s+.17,T0),y+h+1.2,y+h+1.2,.09,.09,*GS,g0); solid(col,q(.42))
    def grave(s,t,k):
        y=ground(*at(s,t)); c=STN[r.randrange(5)]; prism(DT,DT,rect(at,s-.95,s+.95,t-.42,t+.42),y-.05,y+.2+.1*r.random(),STONE,c,g0); h=.7+.45*r.random(); e=.86*k; prism(M,DT,rect(at,s+e-.07,s+e+.07,t-.40,t+.40),y,y+h,STONE,c,g0); r.random()<.4 and bush(DT,at,s-.3*k,t+.1,.25,.16,.22,((.35,.05,.12),(.5,.4,.08),(.25,.08,.3),(.5,.5,.48))[r.randrange(4)],g0,r.randrange(99))
    t0,t1=((15,52),(52,100))[part]; S_=lambda s,ts,k:[grave(s,t,k) for t in ts if t0<=t<t1 and r.random()<.86]; fr_=lambda a,b_,d=1.25:[a+i*d for i in range(int((b_-a)/d))]
    [S_(s,fr_(33,92),k) for s,k in((11.2,1),(14.6,-1),(17.0,1),(20.6,-1),(24.6,1))]; [S_(s,fr_(28,72),k) for s,k in((32.0,-1),(35.0,1),(38.4,-1),(41.4,1),(44.6,-1))]; [S_(s,fr_(16,28),k) for s,k in((3,1),(6,-1),(9,1),(12,-1),(15,1),(18,-1),(41,1),(44,-1),(47,1),(50,-1),(53,1))]; [S_(s,fr_(33,46),1) for s in(3,6)]; [S_(s,fr_(61,96),1) for s in(3,6.2)]; [S_(s,fr_(32,72),k) for s,k in((49,1),(53,-1))]; [S_(s,fr_(84,99),1) for s in(29,32,35,38)]
    W=((-1.0,t0-(1.8 if part==0 else 0)),(-1.0,t1)),((58.0,t0-(1.8 if part==0 else 0)),(58.0,t1)); W=(*W,((-1,100),(58,107))) if part else W
    for a,b_ in W:                                                     # brick wall with piers
        if a[0]==58.0 and part: b_=(58.0,107.0)
        n=max(1,round(math.dist(a,b_)/4.5)); P=[(a[0]+(b_[0]-a[0])*i/n,a[1]+(b_[1]-a[1])*i/n) for i in range(n+1)]; solid(col,[at(*a),at(*b_)])
        for p,q in zip(P,P[1:]): y=min(ground(*at(*p)),ground(*at(*q))); u=np.array(q)-p; u=u/np.linalg.norm(u); v=np.array((-u[1],u[0])); c=[tuple(np.array(x)+v*k*.13) for x,k in((p,-1),(q,-1),(q,1),(p,1))]; prism(M,DT,orient(Polygon([at(*x) for x in c])),y-.4,y+2.0,*BR,g0,GS); prism(M,DT,rect(at,p[0]-.2,p[0]+.2,p[1]-.2,p[1]+.2),y-.4,y+2.15,*BR,g0,GS)
    if part==0:
        [pier(s) for s in(26.0,30.1)]; [pier(s,2.3) for s in(-1.0,58.0)]
        for a,b_ in((-.6,25.6),(30.5,57.6)):
            n=round((b_-a)/3); y=ground(*at((a+b_)/2,T0)); prism(M,DT,rect(at,a,b_,T0-.15,T0+.15),y-.3,y+.42,*GS,g0); [bar(M,at(a,T0),at(b_,T0),y+z,y+z,.04,.05,*IG,g0) for z in(.55,1.35)]; [post(M,at(a+(b_-a)*i/n,T0),y+.42,y+1.65,.07,*IG,g0) for i in range(n+1)]; [post(DT,at(a+.2*i,T0),y+.42,y+1.55,.025,*IG,g0) for i in range(int((b_-a)/.2))]; solid(col,[at(a,T0),at(b_,T0)])
        y=ground(*at(28,T0)); [([bar(M,at(s0,T0+.05),at(s1,T0+1.5),y+z,y+z,.04,.05,*IG,g0) for z in(.12,.9,1.45)],[post(DT,at(s0+(s1-s0)*i/11,T0+.05+1.45*i/11),y+.05,y+1.7,.025,*IG,g0) for i in range(12)]) for s0,s1 in((26.45,26.55),(29.65,29.55))]; [solid(col,[at(s0,T0),at(s1,T0+1.5)]) for s0,s1 in((26.45,26.55),(29.65,29.55))]
        p=at(31.4,T0-.2); bar(M,at(31.1,T0-.2),at(31.8,T0-.2),y+.95,y+.95,.03,.35,PAINT,(.70,.70,.68),g0)
    else:
        c=(27,78); p=at(*c); y=ground(*p); B_=lambda k,z0,z1:prism(M,DT,rect(at,c[0]-k,c[0]+k,c[1]-k,c[1]+k),y+z0,y+z1,*LST,g0); B_(1.2,-.2,.25); B_(.85,.25,.5); B_(.55,.5,1.5); BZ=(PAINT,li('5A4A38')); post(M,p,y+1.5,y+4.6,.18,*BZ,g0); bar(M,at(c[0]-.75,c[1]),at(c[0]+.75,c[1]),y+3.7,y+3.7,.16,.18,*BZ,g0); solid(col,rect(at,c[0]-1.2,c[0]+1.2,c[1]-1.2,c[1]+1.2)); solid(col,bench(M,pos(CEM,33.5,75),(-1,0)))
KVC=sub(fr(-1900,-1330,-1780,-1330),44,107,68,101.5)          # clubhouse, seen from the north pitch side; s eastwards, t southwards is negative here
KVS=sub(fr(-1900,-1330,-1780,-1330),41.5,96,66,90)           # south front of the clubhouse
def _kvc(M,DT,at,g0,R,Q,col):
    R(0,25.2,2.55,2.75,PAINT,(.05,.055,.06),.35); prism(M,DT,rect(at,4,21,-2.8,0),g0+2.6,g0+2.75,PAINT,(.10,.105,.11),g0,under=True); [(post(M,at(s,-2.6),g0-.1,g0+2.6,.12,PAINT,(.10,.105,.11),g0),solid(col,rect(at,s-.1,s+.1,-2.7,-2.5))) for s in(4.3,9.8,15.2,20.7)]; [(table(M,DT,at,s,-1.4,g0),solid(col,rect(at,s-.9,s+.9,-2.1,-.7))) for s in(7,12.5,18)]; vends(R,22.0,1.0,1.9,(.45,.03,.03))
kvc=plain(KVS,25.2,[('m',(-2,28,-3,20),('t',(0,3.0),(5.7,6.0),(11.4,3.0)),hb('B3A48F'),[op(1.2,3.2,1.0,2.2,bars=1,**BKF),op(5.0,8.6,.4,2.4,sill=0,bars=2,**BKF),op(9.6,11.6,.05,2.4,'door',color=(.05,.055,.06),light=1),op(12.6,16.2,.4,2.4,sill=0,bars=2,**BKF),op(17.6,20.4,1.0,2.2,bars=1,**BKF),('s+',5.7,2.6,.9,2.3,'win',dict(bars=1,**BKF)),('t+',6,2.4,1.0,2.2,'win',dict(bars=1,**BKF)),('t+',12.5,1.2,.05,2.3,'door',dict(color=(.05,.055,.06))),('t+',19,2.4,1.0,2.2,'win',dict(bars=1,**BKF))],dict(roof=DKT,ov=.4))],_kvc)
def kvcyard(M,DT,col,part):
    """football club: rails, floodlights, dugouts, kiosk at the entrance corner"""
    B_=fr(-1900,-1330,-1780,-1330); at=frame(*B_); g0=ground(*at(50,60)); n=lambda s,t:(lambda q:(q[0],-q[1]))(pos(B_,s,t)); GR=(.42,.44,.45)
    P=[[(2,31),(99,10.5),(110,72),(12,93.5)],[(15,122),(118,99),(130,160),(24,182.5)]][part]; mid=(sum(p[0] for p in P)/4,sum(p[1] for p in P)/4)
    for a,b_ in zip(P,P[1:]+P[:1]):
        k=max(1,round(math.dist(a,b_)/3)); Z=[(a[0]+(b_[0]-a[0])*i/k,a[1]+(b_[1]-a[1])*i/k) for i in range(k+1)]
        [rail(DT,[p,q],at,1.05,g0,tint=GR,mids=(),col=col,step=3.0) for p,q in zip(Z,Z[1:]) if not(part==0 and 90<p[0]<104 and p[1]>72 or part==1 and 60<p[0]<74 and p[1]<118)]
    for s,t in((P[0][0]+18,P[0][1]-5.5),(P[1][0]-18,P[1][1]+1.0),(P[2][0]-18,P[2][1]+5.5),(P[3][0]+18,P[3][1]-1.0)):
        p=at(s,t); mast(M,DT,n(s,t),n(*mid),g0,16); solid(col,rect(at,s-.2,s+.2,t-.2,t+.2))
    if part==0:
        q=rect(at,103.6,106.4,70.4,73.4); y=ground(*at(105,72)); prism(M,DT,q,y-.1,y+2.4,PAINT,(.62,.60,.50),g0,(PAINT,(.70,.70,.68))); solid(col,q); f=face(M,at(106.4,70.4),at(106.4,73.4),y)[0]; f(.6,2.4,1.1,1.9,GLASS,(.3,.4,.3),.02)
    else:
        for s in(52,60):
            U=sub(B_,s,118.5-(s-52)*.23,s+5,117.4-(s-52)*.23); a2=frame(*U); y=ground(*a2(2.5,.5)); [post(M,a2(x,t),y-.1,y+2.1,.07,PAINT,GR,g0) for x in(0,5) for t in(0,-1.4)]; prism(M,DT,rect(a2,-.2,5.2,-1.6,.2),y+2.1,y+2.2,PAINT,(.70,.71,.70),g0,under=True); bar(M,a2(0,-1.4),a2(5,-1.4),y,y,.05,2.1,PAINT,(.50,.52,.53),g0); bar(M,a2(.2,-1.0),a2(4.8,-1.0),y+.45,y+.45,.35,.05,WOOD,(.26,.18,.12),g0); solid(col,[a2(0,-1.4),a2(5,-1.4)])
NEO=fr(-1716,-1002.5,-1729.7,-1002.3)
def _neo(M,DT,at,g0,R,Q,col): chim(M,DT,at,g0,9.0,.9,8.4,9.8,hb('A86D50')); hedge(M,DT,at,3,15,-3.4,-2.5,1.7,g0,5); solid(col,rect(at,3,15,-3.4,-2.5)); [R(3.6,14,3.0,3.1,PAINT,(.35,.36,.37),.04)]
neo=plain(NEO,13.7,[('m',(3.6,16,-1,17),('s',(3.6,3.6),(9.3,8.6),(15,3.6)),hb('B98B72'),[op(4.1,4.8,1.0,1.9,frame=(.06,.05,.045),bars=0),op(6.5,7.05,5.6,6.25,bars=0,**WTF),op(10.9,11.45,5.6,6.25,bars=0,**WTF),op(7.6,9.4,.9,2.3,bars=1,**WTF),op(10.6,12.4,.9,2.3,bars=1,**WTF),('s+',4,2,.9,2.3,'win',dict(bars=1,**WTF)),('s+',9,2,.9,2.3,'win',dict(bars=1,**WTF)),('t+',9.3,3.4,.1,2.4,'win',dict(bars=2,sill=0,**WTF))],dict(roof=ORT,edge=(.35,.36,.37),ov=.2)),('m',(-2,3.6,-1,17),('flat',3.0),pt('E6E6E2',PLASTER),[op(1.4,3.0,1.0,2.2,bars=1,**WTF),('s-',4,2.4,.3,2.4,'win',dict(bars=1,sill=0,**DKF))],{})],_neo)
# ================= Dorpsstraat west, Pleinstraat, Kleine steenweg, south
CHF=fr(-2851.78,-1077.08,-2858.94,-1078.75)
def _chf(M,DT,at,g0,R,Q,col):
    LG=pt('BDBBB5',PLASTER); skin(R,0,7.35,-.2,3.35,[(.4,2.9,.3,2.6),(3.2,4.2,.05,2.6),(4.5,7.0,.3,2.6)],LG,.03); R(.3,7.1,2.68,3.2,PAINT,BLK,.08); R(.3,7.1,3.2,3.42,PAINT,(.74,.74,.71),.25); rooflight(M,at,g0,4.6,5.4,(1.6,8.15),(2.7,8.8)); [table(M,DT,at,s,-2.2,g0) for s in(1.4,5.6)]
    for s0,s1 in((-.1,2.6),(4.6,7.4)): y=ground(*at(s0,-3.8)); q=rect(at,s0,s1,-4.0,-3.55); prism(M,DT,q,y-.1,y+.62,WOOD,(.24,.17,.11),g0,(GRAVEL,(.05,.035,.02))); [bush(DT,at,s0+.25+i*.45,-3.78,.55,.24,.4,(.05,.13,.035),g0,i) for i in range(int((s1-s0)/.45))]; solid(col,q)
    solid(col,rect(at,.4,6.6,-3.0,-1.4))
chf=plain(CHF,7.35,[('m',(-1,8.5,-1,13),('t',(0,7.0),(5,10.0),(13,5.4)),(PLASTER,(.52,.36,.13)),[op(.4,2.9,.3,2.6,sill=0,bars=1,**GLZ),op(3.2,4.2,.05,2.6,sill=0,bars=0,rails=(2.2,),**GLZ),op(4.5,7.0,.3,2.6,sill=0,bars=1,**GLZ),op(.6,2.8,4.2,5.6,bars=1,**WTF),op(4.4,6.7,4.2,5.6,bars=1,**WTF)],dict(roof=DKT,ov=.15)),('m',(-1,8.5,13,40),('flat',3.3),hb('8B5242'),[],{})],_chf)
VER=fr(-2440.56,-1040.09,-2452.06,-1037.58)
def _ver(M,DT,at,g0,R,Q,col):
    NV=(PAINT,li('26344F')); L=11.8; R(0,L,-.2,.6,*NV,.03); R(0,L,3.35,3.55,PLASTER,(.66,.62,.52),.08); R(0,L,6.55,6.85,PAINT,(.05,.05,.055),.15); block(M,at,8.9,11.7,-1.1,0,3.45,3.62,PLASTER,(.62,.58,.48),g0); [bar(M,at(s,-.95),at(s,0),g0+3.35,g0+2.85,.12,.14,PAINT,(.05,.05,.055),g0) for s in(9.2,11.4)]
    for a,b in(((8.95,-1.05),(11.65,-1.05)),((8.95,0),(8.95,-1.05)),((11.65,-1.05),(11.65,0))): n=int(math.dist(a,b)/.12); bar(M,at(*a),at(*b),g0+4.5,g0+4.5,.05,.05,*NV,g0); [post(DT,at(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n),g0+3.62,g0+4.5,.022,*NV,g0) for i in range(n+1)]
    for c in(1.7,4.6,7.4): [R(*k,*PLS,.02) for k in((c-.62,c+.62,5.95,6.1),(c-.62,c+.62,3.95,4.05))]
    table(M,DT,at,3.0,-1.6,g0); table(M,DT,at,6.4,-1.6,g0); solid(col,rect(at,2.1,7.3,-2.3,-.9))
NVF=dict(frame=li('26344F'),lit=.35)
ver=plain(VER,11.8,[('m',(-1,13,-1,7.5),('t',(0,6.8),(3.5,10.2),(7.5,6.8)),(PLASTER,(.66,.62,.50)),[op(.7,2.8,.9,1.7,bars=1,**NVF),op(.7,2.8,1.85,2.65,bars=1,**NVF),op(4.0,7.4,1.2,2.6,bars=2,**NVF),op(9.3,11.0,.05,3.0,'door',color=li('26344F'),transom=.6)]+[op(c-.45,c+.45,4.1,5.9,bars=1,rails=(.9,),**WTF) for c in(1.7,4.6,7.4)]+[op(9.6,10.9,3.65,5.9,sill=0,bars=1,rails=(1.6,),**WTF)],dict(roof=DKT,ov=.1)),('m',(-2,14,7.5,40),('flat',3.6),hb('8B5242'),[],{})],_ver)
PEE=fr(-2423.07,-1043.07,-2437.55,-1038.66)
PEG=sub(PEE,-6.8,-1.7,12.8,-1.7); LEN[PEG]=19.6
def pee(g,M0,DT,g0,zb,col):
    """pharmacy in a block of dark long brick: upper floors stand out over a recessed entrance on slanted concrete columns, passage at the right"""
    L=19.6; PC=(CONCRETE,(.52,.51,.48)); DB=hb('45464A',BRICK_D); at=frame(*PEG); G=orient(Polygon([at(*p) for p in((0,0),(L,0),(L,13.6),(0,13.6))])); M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,PEG,L); _,_,up_,_,_,_=kit(G,M0,DT,g0,zb,PEG,L)
    big=[(2.0,5.0,3.6),(13.0,15.0,3.6),(15.9,18.4,3.6) ,(1.6,4.6,6.7),(13.6,16.6,6.7)]; small=[(7.4,3.9),(10.0,3.9),(11.4,3.9),(19.0,3.9),(7.0,7.0),(10.6,7.0),(11.9,7.0),(17.7,7.0),(18.8,7.0)]
    up_((-1,L+1,-1,14),('t',(0,9.7),(7.7,13.9),(13.6,9.6)),DB,[op(a,c,z,z+2.2,sill=0,bars=2 if c-a>2.5 else 1,frame=WHT,depth=.3) for a,c,z in big]+[op(c-.42,c+.42,z,z+1.6,bars=0,**WTF) for c,z in small]+[('t+',s,1.4,z,z+1.6,'win',dict(bars=1,**WTF)) for s in(3,8,13,17) for z in(3.9,7.0)],roof=DKT,ov=.12,low=3.0)
    cap(M,G.buffer(-.02),g0+3.0,PAINT,(.56,.56,.54),g0,False); [R(a-.12,a,z-.05,z+2.3,PAINT,(.70,.70,.67),.04) or R(c,c+.12,z-.05,z+2.3,PAINT,(.70,.70,.67),.04) or R(a,c,z+2.2,z+2.32,PAINT,(.70,.70,.67),.04) or R(a,c,z,z+.95,GLASS,(.55,.65,.70),.06) for a,c,z in big]
    m((-1,6.8,-1,13.6),('flat',3.0),PC,[op(.4,5.7,.35,2.85,sill=0,bars=3,**GLZ)],roof=FLAT_D); m((6.8,L,-1,13.6),('flat',3.0),PC,[op(12.7,16.0,.3,2.8,sill=0,bars=2,**GLZ)],roof=FLAT_D); m((-1,L,13.6,60),('flat',3.4),DB,[],roof=FLAT_D)
    N=lambda s,z:P3(*at(s,1.62),g0+z); fan(M,[N(7.4,.3),N(12.4,.3),N(12.4,2.8),N(7.4,2.8)],PAINT,(.035,.035,.038),g0)
    for a,c,w_,tint,d in((7.7,9.4,.55,(.42,.43,.43),.02),(9.1,9.6,.07,(.30,.50,.03),.03),(9.9,10.4,.07,(.30,.50,.03),.03),(11.0,10.0,.6,(.42,.43,.43),.02),(11.0,11.6,.07,(.30,.50,.03),.03)): fan(M,[P3(*at(a,1.62-d),g0+.3),P3(*at(a+w_,1.62-d),g0+.3),P3(*at(c+w_,1.62-d),g0+2.8),P3(*at(c,1.62-d),g0+2.8)],PAINT,tint,g0,True)
    for a,c in((9.4,10.3),(12.8,12.0),(15.0,15.4)):                         # slanted columns
        A=[(a-.24,.15),(a+.24,.15),(a+.24,.6),(a-.24,.6)]; B_=[(c-.24,.15),(c+.24,.15),(c+.24,.6),(c-.24,.6)]
        for i in range(4): j=(i+1)%4; fan(M,[P3(*at(*A[i]),g0-.15),P3(*at(*A[j]),g0-.15),P3(*at(*B_[j]),g0+3.0),P3(*at(*B_[i]),g0+3.0)],*PC,g0,True)
        solid(col,rect(at,a-.25,a+.25,.1,.6))
    prism(M,DT,rect(at,6.8,16.2,.1,1.7),g0-.3,g0+.12,*PC,g0); blade(M,at,8.4,6.4,7.9,.7,(.05,.05,.055),g0); [(r:=face(M,at(8.4+k*.08,a),at(8.4+k*.08,c),g0)[0])(.05,.53,7.05,7.25,PAINT,GRC,.02) or r(.21,.37,6.85,7.45,PAINT,GRC,.02) for k,a,c in((-1,-.14,-.72),(1,-.72,-.14))]
    solid(col,g); return 1
VWH=fr(-2403,-1050.6,-2453.87,-1037.0)
def _vwh(M,DT,at,g0,R,Q,col):
    DB=(PAINT,(.035,.038,.042)); [R(-1.6,13.6,z,z+.25,PLASTER,(.70,.69,.65),.12) for z in(3.0,5.95,8.6)]; [post(M,at(s,-.12),g0-.1,g0+3.0,.24,PAINT,(.72,.72,.69),g0) for s in(.4,4.6,9.0,13.0)]; [R(4.9+i*.16,4.98+i*.16,.05,2.95,*WO,.03) for i in range(24)]
vwh=plain(VWH,52,[('m',(-8,14.2,-2,60),('flat',8.7),pt('DAD6CB',PLASTER),[op(a,b,z,z+1.9,sill=0,bars=3,**BKF) for z in(3.6,6.5) for a,b in((-1.2,3.6),(5.0,8.6),(9.8,13.2))]+[op(-.9,4.2,.2,2.7,sill=0,bars=2,**GLZ),op(9.4,12.6,.2,2.7,sill=0,bars=2,**GLZ)],{})],_vwh)
HUI=fr(-2376.77,-809.68,-2375.69,-830.96)
def _hui(M,DT,at,g0,R,Q,col): R(0,21.3,3.3,3.5,PAINT,(.30,.31,.32),.04); [bar(M,at(.6+i*.35,-.12),at(.72+i*.35,-.12),g0+.05,g0+.05,.18,3.1,PAINT,(.04,.043,.047),g0) for i in range(9)]; hedge(M,DT,at,4.5,20,-3.2,-2.5,.9,g0,6); solid(col,rect(at,4.5,20,-3.2,-2.5)); boll(M,at,[(4+i*2,-3.8) for i in range(9)],g0,.7)
hui=plain(HUI,21.3,[('m',(-2,24,-2,30),('flat',3.3),pt('CBC9C4'),[op(.4,3.9,.05,3.0,sill=0,bars=3,**GLZ),op(5.0,6.2,.05,2.6,'door',color=(.05,.055,.06),light=1)]+[op(c-.9,c+.9,.9,2.5,bars=1,**BKF) for c in(9,13,17.5)]+[('s-',t,2.4,.2,2.8,'win',dict(sill=0,bars=2,**GLZ)) for t in(3,8,13)]+[('s+',t,1.8,.9,2.5,'win',dict(bars=1,**BKF)) for t in(4,10)],dict(par=.2))],_hui)
HOB=fr(-2672.11,-909.56,-2685.31,-907.27)
def _hob(M,DT,at,g0,R,Q,col):
    pr=[(6.0+1.1*math.cos(math.pi*(1-i/8)),2.55+.6*math.sin(math.pi*i/8)) for i in range(9)]; [fan(M,[P3(*at(a[0],-1.6),g0+a[1]),P3(*at(c[0],-1.6),g0+c[1]),P3(*at(c[0],0),g0+c[1]),P3(*at(a[0],0),g0+a[1])],GLASS,(.45,.5,.5),g0,True) for a,c in zip(pr,pr[1:])]; [bar(M,at(s,-1.6),at(s,0),g0+2.5,g0+2.5,.07,.08,PAINT,(.18,.11,.07),g0) for s in(4.9,7.1)]; [post(M,at(s,-1.55),g0-.1,g0+2.5,.09,PAINT,(.18,.11,.07),g0) for s in(4.9,7.1)]
hob=plain(HOB,13.4,[('m',(-1,7.5,-1,16),('s',(0,3.1),(3.75,4.3),(7.5,3.1)),WPB,[op(1.0,3.6,.9,2.2,bars=2,frame=li('6B4A35'),lit=.3),op(5.1,6.9,.05,2.4,'door',color=li('6B4A35'),light=1)],dict(roof=DKT,ov=.2)),('m',(7.5,15,-1,16),('s',(7.5,3.0),(10.4,3.9),(13.4,3.0)),WPB,[op(8.4,10.0,.9,2.2,bars=1,frame=li('6B4A35')),op(11.0,12.4,.9,2.2,bars=1,frame=li('6B4A35'))],dict(roof=DKT,ov=.2)),('m',(-2,16,16,40),('flat',3.0),WPB,[],{})],_hob)
DAG=fr(-2589.05,-995.85,-2576.92,-1029.27)                                                                                   # one frame along the whole new block
DGF=fr(-2582.74,-1013.24,-2578.62,-1024.67)
OPB=hb('B4806C'); BLS=(STONE,(.115,.125,.135))
def _dgr(M,at,g0,a,b,z,G=(PAINT,BLK)):                                 # railing in front of a tall window
    [bar(M,at(a,-.12),at(b,-.12),g0+z+k,g0+z+k,.04,.05,*G,g0) for k in(.08,1.0)]; n=int((b-a)/.13); [post(M,at(a+(b-a)*i/n,-.12),g0+z+.08,g0+z+1.0,.022,*G,g0) for i in range(n+1)]
def dageraad(k):
    F,L,s0,s1,up3=((DGF,22.4,-6.7,15.7,1),(DGF,22.4,-3,15.5,0),(DGF,22.4,-3,15.5,0))[k]
    def f(g,M0,DT,g0,zb,col):
        M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,F,s1-s0); FW=dict(frame=(.03,.032,.036),lit=.25,sill=0,bars=1); cs=[-4.6,-.8,3.0,6.8,10.2]
        sh=[op(c-1.35,c+1.35,.35,2.75,bars=2,rails=(1.6,),arch=1,rise=.3,**{**BKF,'sill':0}) for c in cs]; u=[op(c-.6,c+.6,3.75,6.0,**FW) for c in cs]
        if k==0:
            m((-8,18,-3,9.2),('t',(0,7.7),(3.6,9.9),(9.2,6.8)),OPB,sh+u,roof=DKT,ov=.2,edge=(.05,.05,.055)); R(-6.6,11.8,-.2,.35,*BLS,.04)
            for c in cs: [R(*q,*BLS,.04) for q in((c-1.55,c-1.35,.35,2.6),(c+1.35,c+1.55,.35,2.6),(c-1.55,c+1.55,2.78,3.0))]; _dgr(M,at,g0,c-.6,c+.6,3.75); dormer(M,DT,at,g0,c-.9,c+.9,.9,3.4,7.9,9.5,(PAINT,(.045,.048,.054)),[(c-.6,c+.6)])
            A,B=at(12.0,.0),at(15.7,3.5); r,q_,_=face(M,A,B,g0); LL=math.dist(A,B); r(0,LL,-.2,.35,*BLS,.04)
            for z in(.35,3.75,6.6): r(LL/2-1.0,LL/2+1.0,z,z+2.25,PAINT,BLK,.03); [r(LL/2+x,LL/2+x+.88,z+.07,z+2.18,*GLB,.045) for x in(-.93,.05)]; z>1 and [r(LL/2-1.05,LL/2+1.05,z+h,z+h+.05,PAINT,BLK,.14) for h in(.1,1.0)]
            for z in(.35,): [r(LL/2+x,LL/2+x+.2,z,z+2.25,*BLS,.05) for x in(-1.2,1.0)]; r(LL/2-1.2,LL/2+1.2,2.6,2.85,*BLS,.05)
            r(0,LL,8.75,9.0,PAINT,(.05,.05,.055),.12)
        else:
            t0=9.2 if k==1 else 22.4; m((-20,30,t0-.5,60),('flat',9.0),OPB,[('s+',t0+x,1.2,z,z+2.2,'win',FW) for x in(2,5.5,9,12) for z in(3.75,6.4)]+[('s+',t0+x,2.6,.35,2.75,'win',{**FW,'bars':2,'arch':1,'rise':.3}) for x in(3,8)]+[('s-',t0+x,1.4,z,z+1.6,'win',dict(bars=1,**BKF)) for x in(3,8) for z in(1,4,6.8)]+[('t+',s,1.4,z,z+1.6,'win',dict(bars=1,**BKF)) for s in(2,8) for z in(1,4,6.8)],roof=FLAT_D)
        solid(col,g); return 1
    return f
GOY=fr(-2540.75,-1009.03,-2553.01,-1004.60)
def _goy(M,DT,at,g0,R,Q,col):
    WB=(PAINT,(.75,.75,.72)); block(M,at,-.3,13.3,-.7,0,7.4,7.65,*WB,g0); bow(M,DT,at,g0,2.6,3.4,.8,.8,2.5,(hb('B5704A')),frame=WHT,flat=2.4,skirt=.9); prism(M,DT,rect(at,5.6,10.4,-1.7,0),g0+3.0,g0+3.18,*WB,g0,under=True); [(post(M,at(s,-1.45),g0-.1,g0+3.0,.24,*WB,g0),solid(col,rect(at,s-.15,s+.15,-1.6,-1.3))) for s in(5.9,10.1)]
    for a,b in(((5.7,-1.6),(10.3,-1.6)),((5.7,0),(5.7,-1.6)),((10.3,-1.6),(10.3,0))): n=int(math.dist(a,b)/.14); [bar(M,at(*a),at(*b),g0+z,g0+z,.04,.05,*IRON,g0) for z in(3.3,4.15)]; [post(DT,at(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n),g0+3.2,g0+4.15,.022,*IRON,g0) for i in range(n+1)]
goy=plain(GOY,13.0,[('m',(-1,14,-1,10),('t',(0,7.5),(5,9.9),(10,7.5)),hb('B5704A'),[op(6.6,7.8,.05,2.5,'door',color=(.03,.03,.033)),op(8.3,9.6,.6,2.5,bars=1,**WTF),op(11.0,12.4,.8,2.4,bars=1,**WTF),op(1.2,3.8,4.2,5.9,bars=2,**WTF),op(6.4,8.0,3.3,5.6,sill=0,bars=1,**WTF),op(8.6,9.6,4.2,5.9,bars=0,**WTF),op(11.0,12.4,4.2,5.9,bars=1,**WTF)],dict(roof=DKT,ov=.1)),('m',(-1,14,10,40),('flat',3.3),hb('B5704A'),[],{})],_goy)
JIM=fr(-3106.3,-192.2,-3069.24,-171.56)
def _jim(M,DT,at,g0,R,Q,col):
    SH=(METAL,(.56,.57,.58)); L=42.4; R(2,L,3.15,3.4,PAINT,(.70,.71,.71),.05); f=face(M,at(1.95,46),at(1.95,0),g0)[0]
    # mirrored pointed entrance between white triangular fronts
    [fan(M,[P3(*at(1.9,t0),g0+3.3),P3(*at(1.9,t1),g0+3.3),P3(*at(1.9,(t0+t1)/2+k),g0+6.6)],PAINT,(.72,.73,.72),g0,True) for t0,t1,k in((12,23,5.4),(28,39,-5.4))]
    prism(M,DT,orient(Polygon([at(1.9,22.5),at(-1.6,25.5),at(1.9,28.5)])),g0-.1,g0+6.4,GLASS,(.40,.45,.48),g0); [bar(M,at(a,t),at(-1.6,25.5),g0+z,g0+z,.07,.08,PAINT,(.06,.065,.07),g0) for a,t in((1.9,22.5),(1.9,28.5)) for z in(0,2.4,4.4,6.3)]
    for u in(8,13,33,38): fan(M,[P3(*at(1.86,u+a),g0+z) for a,z in((-1.1,1.9),(0,.9),(1.1,1.9),(0,2.9))],GLASS,(.12,.13,.15),g0,True); fan(M,[P3(*at(1.88,u+a),g0+z) for a,z in((-1.3,1.9),(0,.7),(1.3,1.9),(0,3.1))],PAINT,BLK,g0,True)
    solid(col,[at(1.9,22.5),at(-1.6,25.5),at(1.9,28.5)])
jim=plain(JIM,42.4,[('m',(-3,46,-3,20.5),('t',(0,3.4),(20.4,5.4),(20.5,5.4)),(METAL,(.56,.57,.58)),[op(c-1,c+1,1.0,2.2,bars=1,**BKF) for c in(9,15,21,33)]+[op(c-.6,c+.6,.05,2.2,'door',color=(.04,.14,.36)) for c in(26,29,38)],dict(roof=(METAL,(.42,.43,.44)),ov=.15)),('m',(-3,46,20.5,30),('flat',5.6),(PAINT,(.06,.065,.07)),[],{}),('m',(-3,46,30,60),('t',(30,5.4),(30.1,5.4),(46,4.0)),(METAL,(.56,.57,.58)),[],dict(roof=(METAL,(.42,.43,.44)),ov=.15))],_jim)
SPH=fr(-3024.4,-268.9,-3045.46,-238.18)
def _sph(M,DT,at,g0,R,Q,col):
    for a,b in(((0,-6.5),(8,-6.5)),((0,43),(0,-6.5)),((33,0),(33,43)),((8,0),(33,0))): f=face(M,at(*a),at(*b),g0)[0]; n=math.dist(a,b); f(0,n,4.4,4.95,PAINT,(.03,.26,.30),.04); f(0,n,4.95,5.3,PAINT,(.10,.36,.16),.04)
sph=plain(SPH,37,[('m',(-1,8,-8,45),('flat',6.6),(METAL,(.62,.63,.63)),[op(1.2,3.4,.05,2.6,sill=0,bars=1,**GLZ),op(4.2,6.8,.8,2.4,bars=2,**BKF)]+[('s-',t,2.2,1.0,2.3,'win',dict(bars=1,**BKF)) for t in(4,10,16,22)],{}),('m',(8,33,-1,45),('s',(8,7.6),(20.5,8.8),(33,7.6)),(METAL,(.50,.51,.52)),[('s+',t,3.0,5.5,6.7,'win',dict(bars=2,**BKF)) for t in(6,14,22,30,38)],dict(roof=(METAL,(.40,.41,.42)),ov=.1)),('m',(33,40,-1,45),('flat',3.2),(METAL,(.62,.63,.63)),[('s+',t,1.2,.05,2.3,'door',dict(color=(.03,.26,.30))) for t in(8,24)],{})],_sph)
SPR=sub(fr(-2341.28,-998.80,-2342.11,-980.20),0,-1.2,18.6,-1.2); LEN[SPR]=18.6
def _spr(M,DT,at,g0,R,Q,col):
    WB=(PAINT,(.70,.70,.68)); prism(M,DT,rect(at,6.3,14.3,.02,1.4),g0+2.8,g0+6.7,*hb('6E5B50'),g0,under=True); R(3.75,14.6,3.9,6.2,*WB,.05); [(R(4.4+i*1.27,5.3+i*1.27,4.4,5.8,PAINT,(.05,.055,.06),.07),R(4.46+i*1.27,5.24+i*1.27,4.46,5.74,*GLB,.085)) for i in range(8)]; skin(R,3.7,6.3,-.2,2.7,[],(STONE,(.30,.28,.24)),.04)
spr=plain(SPR,18.6,[('m',(-3,3.6,-3,14.2),('flat',3.4),hb('6E5B50'),[op(.4,2.4,.05,2.3,'garage',color=(.78,.78,.76)),op(2.6,3.4,.05,2.2,'door',color=(.74,.74,.71))],{}),('m',(3.6,22,-3,13.7),('flat',6.7),hb('6E5B50'),[op(6.6,9.0,.3,2.65,sill=0,bars=1,**GLZ),op(9.2,11.4,.05,2.65,sill=0,bars=1,**GLZ),op(11.6,14.0,.3,2.65,sill=0,bars=1,**GLZ),op(15.0,17.6,.8,2.4,bars=1,**DKF)],{}),('m',(-9,30,13.7,80),('flat',4.0),hb('8E8175'),[],{})],_spr)
def sprcan(g,M0,DT,g0,zb,col):
    """long blue fascia over the shop front, on slim posts"""
    M=Fine(M0,1.0,1.3); at=frame(*SPR); q=orient(g); prism(M,DT,q,g0+2.75,g0+3.4,PAINT,li('2A5C8A'),g0,(PAINT,(.30,.31,.32)),under=True); [(post(M,at(s,-.8),g0-.1,g0+2.8,.1,PAINT,(.50,.51,.52),g0),solid(col,rect(at,s-.1,s+.1,-.9,-.7))) for s in(6.4,12.4,18.4)]; return 1
KAS=fr(-2212.44,-1461.76,-2181.83,-1445.82); KOR=hb('A8634A'); KRF=(TILE,(.24,.095,.058)); KW=dict(frame=(.74,.73,.67),lit=.2,arch=1,rise=.15)
def _kas(M,DT,at,g0,R,Q,col):
    WB=(PAINT,(.75,.75,.71)); L=34.5
    for s0,s1,sm,ez,rz in((24,34.5,28.6,6.3,8.7),):                    # white bargeboard with scallops on the gable
        for a,b in((s0,sm),(s1,sm)): bar(M,at(a,-.22),at(b,-.22),g0+ez-.3,g0+rz-.3,.06,.3,*WB,g0); n=12; [fan(M,[P3(*at(a+(b-a)*(i+.5)/n+.16*math.cos(q),-.2),g0+ez-.32+(rz-ez)*(i+.5)/n+.16*math.sin(q)) for q in np.linspace(math.pi,2*math.pi,6)],*WB,g0,True) for i in range(n)]
    [bar(M,at(s,-.05),at(s+.3,-.05),g0+4.3,g0+4.8,.05,.06,*IRON,g0) for s in(3,7.5,12)]; [bar(M,at(s,-.05),at(s,-.04),g0+3.4,g0+4.1,.06,.06,*IRON,g0) for s in(26.2,31.6)]
    for i in range(14): R(18.2+i*.36,18.56+i*.36,.05,2.9,PAINT,(.50,.03,.03) if i%2 else (.74,.73,.70),.05)
    R(18.0,18.2,-.2,3.05,*KOR,.08); R(23.24,23.5,-.2,3.05,*KOR,.08)
kas=plain(KAS,34.5,[('m',(-1,17.2,-1,17.2),('t',(0,5.4),(6,8.1),(17,3.8)),KOR,[op(c-.45,c+.45,1.2,2.4,bars=1,**KW) for c in(2.2,5.4,8.6,14.8)]+[op(11.2,12.4,.05,2.3,'door',color=(.45,.04,.03),arch=1,rise=.2)]+[('s-',t,.9,1.2,2.4,'win',dict(bars=1,**KW)) for t in(3,6.5,10,13.5)],dict(roof=KRF,ov=.3,edge=(.74,.74,.70))),('m',(17.2,23.6,-1,40),('t',(0,3.7),(4,5.7),(8,4.2)),KOR,[],dict(roof=KRF,ov=.3)),('m',(23.6,36,-2,40),('s',(24,6.3),(28.6,8.7),(34.5,5.2)),KOR,[op(c-.5,c+.5,1.1,2.4,bars=1,**KW) for c in(26.2,31.4)]+[op(28.2,29.4,.05,2.4,'door',color=(.45,.04,.03),arch=1,rise=.2)]+[op(c-.4,c+.4,4.2,5.3,bars=1,**KW) for c in(27.4,30.2)]+[('s+',t,.9,1.1,2.3,'win',dict(bars=1,**KW)) for t in(3,7,11,15,19,23)],dict(roof=KRF,ov=.25,edge=(.74,.74,.70)))],_kas)
kab=plain(KAS,17,[('m',(-1,19,17.2,30),('t',(17.4,4.9),(21.6,7.3),(26.5,4.6)),KOR,[('s-',t,.9,1.2,2.4,'win',dict(bars=1,**KW)) for t in(19.5,24)]+[('t+',s,.9,1.2,2.4,'win',dict(bars=1,**KW)) for s in(3,7,11,15)],dict(roof=KRF,ov=.25))])
FRE=fr(-2354.44,-758.39,-2355.52,-737.34)
def _fre(M,DT,at,g0,R,Q,col):
    MT=(METAL,(.30,.31,.32))
    for i,(a,b,c) in enumerate(((-.4,5.0,9.2),(9.2,14.6,21.4))):       # butterfly roofs over the classrooms
        for x0,z0,x1,z1 in((a,4.7,b,3.5),(b,3.5,c,4.9)): fan(M,[P3(*at(x0,-.7),g0+z0),P3(*at(x1,-.7),g0+z1),P3(*at(x1,17),g0+z1),P3(*at(x0,17),g0+z0)],*MT,g0,True); fan(M,[P3(*at(x0,-.72),g0+z0-.22),P3(*at(x1,-.72),g0+z1-.22),P3(*at(x1,-.72),g0+z1+.03),P3(*at(x0,-.72),g0+z0+.03)],PAINT,(.70,.70,.67),g0,True); fan(M,[P3(*at(x0,-.02),g0+3.2),P3(*at(x1,-.02),g0+3.2),P3(*at(x1,-.02),g0+z1),P3(*at(x0,-.02),g0+z0)],*GLB,g0,True)
    [(hoop(M,at,-3.5,1+i*.9,-2.7,1+i*.9,.8,g0,STEEL)) for i in range(8)]; solid(col,rect(at,-3.6,-2.6,.8,7.6))
fre=plain(FRE,21,[('m',(-3,9.2,-1,60),('flat',3.3),hb('8A5444'),[op(1.0,3.6,.9,2.6,bars=2,**WTF),op(4.6,7.4,.9,2.6,bars=2,**WTF)]+[('s-',t,2.8,.9,2.6,'win',dict(bars=2,**WTF)) for t in(4,9,14)],{}),('m',(9.2,14.0,.8,60),('flat',3.3),(GLASS,(.4,.45,.45)),[op(10.2,12.8,.05,2.5,sill=0,bars=1,frame=(.70,.70,.67),lit=.5)],{}),('m',(14.0,45,-10,60),('flat',3.3),hb('9C8A5E'),[op(15.0,17.4,.9,2.6,bars=2,**WTF),op(18.2,20.4,.9,2.6,bars=2,**WTF)]+[('s+',t,2.8,.9,2.6,'win',dict(bars=2,**WTF)) for t in(-1,5,14,20,26,32)]+[('t+',s,2.8,.9,2.6,'win',dict(bars=2,**WTF)) for s in(18,23,28)],{})],_fre)
JPT=fr(-2801.22,-916.38,-2783.26,-918.57)
def _jpt(M,DT,at,g0,R,Q,col):
    RD=(PAINT,(.45,.03,.03))
    for a in(11.0,14.8): post(M,at(a,-2),g0-.1,g0+.95,.18,*RD,g0); solid(col,rect(at,a-.1,a+.1,-2.1,-1.9))
    y=ground(*at(22,3)); q=rect(at,20.8,21.4,3,3.5); prism(M,DT,q,y-.1,y+1.6,PAINT,(.55,.56,.55),g0); solid(col,q); [R(5.4+i*1.1,6.2+i*1.1,3.2,3.75,PAINT,(.75,.76,.75),.02) for i in range(4)]
RDF=dict(frame=(.40,.03,.03),lit=.2)
jpt=plain(JPT,18,[('m',(-2,18.6,-2,18.4),('flat',7.4),hb('A07D70'),[op(5.0,10.0,.05,4.6,'garage',color=(.40,.03,.03)),op(1.0,2.0,.05,2.3,'door',color=(.40,.03,.03)),op(2.3,3.9,.9,2.3,bars=1,**RDF),op(12.4,15.6,1.0,2.4,bars=2,**RDF),op(1.4,3.8,4.6,5.9,bars=1,**RDF),op(12.4,15.6,4.6,5.9,bars=2,**RDF)],{}),('m',(-2,18.6,18.4,70),('flat',3.9),hb('A07D70'),[],{}),('m',(18.6,50,-2,70),('flat',5.0),(METAL,(.45,.46,.47)),[op(24,28,.05,4.0,'garage',color=(.40,.03,.03))],{})],_jpt)
WSC=fr(-2461.36,205.36,-2451.91,199.00)
def _wsc(M,DT,at,g0,R,Q,col):
    R(0,11.4,3.5,3.75,PAINT,(.30,.31,.32),.06); y=ground(*at(13,1)); [bar(M,at(12.0+i*1.6,1.0),at(13.4+i*1.6,1.0),y+z,y+z,.05,.06,PAINT,((.03,.16,.42),(.62,.22,.03))[i],g0) for i in(0,1) for z in(.1,1.2)]; [post(DT,at(12.0+i*1.6+j*.14,1.0),y+.1,y+1.25,.03,PAINT,((.03,.16,.42),(.62,.22,.03))[i],g0) for i in(0,1) for j in range(11)]; solid(col,[at(11.5,1),at(15.1,1)])
wsc=plain(WSC,11.4,[('m',(-2,13,-2,40),('flat',3.7),hb('8C4A3A'),[op(1.0,5.0,.9,2.6,bars=3,**WTF),op(5.6,6.8,.05,2.4,'door',color=(.03,.16,.42),light=1),op(7.4,10.6,.9,2.6,bars=3,**WTF)]+[(sd,t,5.0,.9,2.6,'win',dict(bars=4,**WTF)) for sd in('s-','s+') for t in(4,11,18,25)],{})],_wsc)
MEY=fr(-2990.18,-1247.5,-2981.74,-1229.26)
MEY=sub(fr(-2994.4,-1256.7,-2981.74,-1229.26),20,0,30.2,0)
def _mey(M,DT,at,g0,R,Q,col):
    bl=(PAINT,li('8396A8')); R(.5,9.6,2.75,3.05,PAINT,(.74,.74,.71),1.6); awn(M,at,(.5,-.05),(9.6,-.05),3.3,1.6,.35,(.74,.74,.71),g0); [R(s-.18,s+.18,-.2,2.75,PAINT,(.05,.053,.058),.05) for s in(.3,4.9,9.8)]; hip(M,at,g0,(0,10.2,0,11.3),6.7,8.8,.4,DKT)
mey=plain(MEY,10.2,[('m',(-.2,10.4,-1,11.4),('flat',6.65),hb('D2CFC8'),[op(.8,4.4,.3,2.6,sill=0,shutter=1.0,shc=(.60,.62,.63),frame=WHT),op(5.4,9.4,.3,2.6,sill=0,shutter=1.0,shc=(.60,.62,.63),frame=WHT),op(.9,2.7,4.1,5.6,shutter=1.0,shc=li('8396A8'),frame=WHT),op(3.8,5.6,4.1,5.6,shutter=1.0,shc=li('8396A8'),frame=WHT),op(6.8,9.7,3.7,6.0,sill=0,bars=0,depth=1.4,frame=(.3,.31,.32),lit=.2)],dict(par=.02)),('m',(-40,-.2,-3,60),('flat',3.2),hb('D2CFC8'),[],{}),('m',(-.2,20,11.4,60),('flat',3.2),hb('D2CFC8'),[],{})],_mey)
EXE=fr(-2980.09,-1168.42,-2995.54,-1171.82)
def _exe(M,DT,at,g0,R,Q,col):
    LM=(.30,.50,.04); OB=hb('A8583E'); R(0,8.1,-.2,.35,*BSC,.05); R(0,8.1,4.05,4.2,*hb('8C4A3A'),.04)
    for c,h in((2.55,6.05),(4.05,6.35),(5.55,6.05)):                        # three blind arches with a pale line of bricks
        for r_,mat,d in((.72,hb('B9A184'),.03),(.60,hb('7C4032'),.045),(.42,OB,.055)): fan(M,[Q(c+r_,h,d)]+[Q(c+r_*math.cos(j*math.pi/10),h+r_*math.sin(j*math.pi/10),d) for j in range(1,10)]+[Q(c-r_,h,d)],*mat,g0)
    R(2.0,6.1,4.0,6.0,PAINT,(.05,.053,.058),.10); R(2.08,6.02,4.08,5.92,PAINT,(.50,.51,.50),.115); R(-.05,1.9,3.05,3.55,PAINT,BLK,.14); R(1.9,5.0,3.05,3.55,PAINT,LM,.14); R(6.4,7.4,1.3,3.7,PAINT,(.55,.56,.56),.05); R(6.35,7.45,3.8,4.0,*BSC,.05); R(1.3,4.5,.55,1.05,PAINT,(.50,.52,.53),.05); blade(M,at,6.5,4.4,5.4,.35,LM,g0)
    for sd in(0,1): bar(M,at((0,8.1)[sd]+(-.4,.4)[sd],-.25),at(4.05,-.25),g0+6.0,g0+9.75,.10,.28,PAINT,(.10,.09,.085),g0)
    for a,b,z in((8.1,10.6,5.5),(10.6,13.2,5.05),(13.2,15.8,4.6)): block(M,at,a,b,-.03,.3,3.6,z,*OB,g0); block(M,at,a-.04,b+.04,-.1,.36,z,z+.1,PAINT,(.09,.085,.08),g0)
    chim(M,DT,at,g0,4.05,.6,9.2,10.7,hb('6E4436'),.45); [feather(M,at,s,-1.4,2.6,c,g0) for s,c in((-1.2,(.45,.04,.05)),(-.7,(.04,.08,.30)))]; f=face(M,at(0,14),at(0,0),g0)[0]; f(12.2,14.0,3.05,3.55,PAINT,BLK,.14)
exe=plain(EXE,15.8,[('m',(-1,8.1,-1,14),('s',(0,6.2),(4.05,9.8),(8.1,6.2)),hb('A8583E'),[op(1.3,4.5,1.1,2.95,sill=0,bars=1,frame=(.05,.053,.058),lit=.5)]+[('s-',2.2,2.8,1.0,2.9,'win',dict(sill=0,bars=1,**GLZ)),('s-',5.2,1.1,.05,2.5,'door',dict(color=(.05,.055,.06),light=1)),('s-',9,1.4,1.0,2.4,'win',dict(bars=1,**WTF)),('s-',4.5,1.1,4.3,5.7,'win',dict(bars=1,**WTF)),('s-',9,1.1,4.3,5.7,'win',dict(bars=1,**WTF))],dict(roof=DKT,ov=.35)),('m',(8.1,18,-1,14),('flat',4.5),hb('A8583E'),[op(9.6,14.0,.6,2.9,'garage',color=(.68,.68,.66))],{}),('m',(-3,20,14,40),('flat',3.6),hb('A8583E'),[],{})],_exe)
STH=fr(-2640.97,-1276.90,-2635.59,-1274.83)
def _sth(M,DT,at,g0,R,Q,col): [pv(M,at,g0,.5+i*1.7,2.0+i*1.7,(1.0,7.1),(3.2,8.2)) for i in range(3)]
sth=plain(STH,5.77,[('m',(-.5,7,-1,9),('t',(0,6.3),(4,8.6),(9,5.6)),hb('8C4A3A'),[op(.4,1.4,.05,2.3,'door',color=(.05,.055,.06)),op(2.2,4.8,.8,2.4,bars=2,**DKF),op(.6,2.0,4.0,5.4,bars=1,**DKF),op(3.4,5.0,4.0,5.4,bars=1,**DKF)],dict(roof=DKT,ov=.2)),('m',(-.5,7,9,30),('flat',3.0),hb('8C4A3A'),[],{})],_sth)
def _sta2(M,DT,at,g0,R,Q,col): f=face(M,at(-4.8,1.6),at(0,1.6),g0)[0]; f(.3,1.4,1.2,2.2,PAINT,(.03,.03,.033),.06)
sth2=plain(STH,5.77,[('m',(-8,.2,-1,30),('flat',3.0),hb('55504C',BRICK_D),[op(-3.2,-.5,.05,2.3,'garage',color=(.35,.36,.37))],{})],_sta2)
ABR=fr(-2310.11,-630.25,-2316.58,-634.90)
def _abr(M,DT,at,g0,R,Q,col):
    [post(M,at(s,-5.2),g0-.1,g0+1.9,.09,PAINT,BLK,g0) for s in(1.0,2.6)]; bar(M,at(1.0,-5.2),at(2.6,-5.2),g0+.9,g0+.9,.05,.9,PAINT,(.74,.74,.71),g0); solid(col,[at(1,-5.2),at(2.6,-5.2)]); block(M,at,.1,1.9,-1.1,0,3.05,3.2,PAINT,(.05,.055,.06),g0); _dgr(M,lambda s,t:at(s,t-.95),g0,.15,1.85,3.2)
SHW=dict(shutter=.35,shc=(.80,.80,.78),frame=WHT)
abr=plain(ABR,7.97,[('m',(-1,9,-1,10),('t',(0,6.5),(5,8.1),(10,6.5)),hb('A9906A'),[op(.4,1.5,.05,2.35,'door',color=(.05,.055,.06)),op(3.0,5.6,.3,2.4,sill=0,bars=1,**SHW),op(.4,1.6,3.25,5.4,sill=0,bars=0,**SHW),op(3.2,5.2,4.0,5.4,bars=1,**SHW),op(6.0,7.4,4.0,5.4,bars=1,**SHW)],dict(roof=DKT,ov=.2)),('m',(-1,9,10,30),('flat',3.1),hb('A9906A'),[],{})],_abr)
HEI=fr(-2675.04,-1126.57,-2668.87,-1147.23)
def _hei(M,DT,at,g0,R,Q,col):
    WB=(PAINT,(.74,.74,.72)); prism(M,DT,rect(at,9.0,13.0,-2.0,0),g0+2.6,g0+2.8,*WB,g0,under=True); [(post(M,at(s,-1.8),g0-.1,g0+2.6,.14,*WB,g0),solid(col,rect(at,s-.1,s+.1,-1.9,-1.7))) for s in(9.2,12.8)]; rail(M,[(8.8,-4.4),(8.8,-2.0)],at,.95,g0,tint=(.70,.70,.68)); hedge(M,DT,at,13.6,22,-3.4,-2.7,1.2,g0,3); solid(col,rect(at,13.6,22,-3.4,-2.7)); boll(M,at,[(-1+i*2,-7.0) for i in range(5)],g0,.45)
hei=plain(HEI,21.6,[('m',(-4,26,-5,30),('flat',3.4),hb('B8AD9B'),[op(10.3,11.6,.05,2.3,'door',color=(.35,.36,.37),light=1)]+[op(c-1.1,c+1.1,.9,2.3,bars=1,**WTF) for c in(3,6.2,15.5,19)]+[(sd,t,2.2,.9,2.3,'win',dict(bars=1,**WTF)) for sd in('s-','s+') for t in(4,9)],{})],_hei)
# ================= castle Hof Ter Laken, its farm, chapels
CAS=fr(-1848.01,-1917.51,-1839.66,-1916.70); CBR=hb('8B5546'); CST=(STONE,(.56,.53,.45)); CSL=(SLATE,(.11,.118,.13)); RWS=((.45,.035,.03),(.74,.73,.69))
def castle(g,M0,DT,g0,zb,col):
    """neo-Renaissance castle: red-brown brick with pale bands, white basement, slate roofs, red and white shutters, square south tower, high north entrance tower and slim turret"""
    M=Fine(M0,1.0,1.4); at=frame(*CAS); S_=lambda *q,m=CSL:fan(M,[P3(*at(s,t),g0+z) for s,t,z in q],*m,g0,True); FW=dict(kind='win',glass=GLASS,arch=0,frame=(.70,.69,.64),bars=1,depth=.18)
    base=orient(g.buffer(.05,join_style=2)); 
    def body(b,ez,wins={},rz=None,ov=.35,base_=1.7,par=None,k=1.0,low=None):
        """one wing: white foot, brick with bands and corner stones, hipped slate roof; wins {side: [(middle, width, foot, head)]}, side 0 south 1 east 2 north 3 west"""
        s0,s1,t0,t1=b; P=[(s0,t0),(s1,t0),(s1,t1),(s0,t1)]; zl=g0-1.0 if low is None else g0+low
        for i in range(4):
            a,b_=P[i],P[(i+1)%4]; L=math.dist(a,b_); o=[dict(s0=c-w_/2,s1=c+w_/2,z0=g0+z0,z1=g0+z1,**{**FW,**(x[0] if x else {})}) for c,w_,z0,z1,*x in wins.get(i,())]; wall(M,DT,at(*a),at(*b_),zl,[(0,g0+ez),(L,g0+ez)],*CBR,o,g0); R,Q,N=face(M,at(*a),at(*b_),g0); hs=[(q[0]-q[1]/2,q[0]+q[1]/2,q[2],q[3]) for q in wins.get(i,())]
            if low is None: skin(R,-.03,L+.03,-1.0,base_,[h for h in hs if h[3]<=base_+.05],(PAINT,(.74,.73,.69)),.03); R(-.05,L+.05,base_,base_+.2,*CST,.07)
            z=(base_ if low is None else low)+1.1
            while z<ez-.7:                                              # pale bands, interrupted by the windows
                x=0
                for h in sorted(h for h in hs if h[2]<z+.16 and h[3]>z): R(x,h[0],z,z+.16,*CST,.02); x=h[1]
                R(x,L,z,z+.16,*CST,.02); z+=1.15
            z=(base_ if low is None else low)+.25
            for j in range(int((ez-z-.4)/.5)): d=.5 if j%2 else .3; R(-.02,d,z+j*.5,z+j*.5+.46,*CST,.03); R(L-d,L+.02,z+j*.5,z+j*.5+.46,*CST,.03)
            R(-.08,L+.08,ez-.4,ez-.12,*CST,.10); R(-.08,L+.08,ez-.12,ez,*CST,.2)
            for h in hs:
                if h[2]<base_: continue
                R(h[0]-.16,h[1]+.16,h[3],h[3]+.26,*CST,.05); R(h[0]-.12,h[1]+.12,h[2]-.16,h[2],*CST,.07); wd=(h[1]-h[0])*.5
                if h[1]-h[0]<1.6:
                    for x0 in(h[0]-wd-.05,h[1]+.05): m=x0+wd/2; zz=(h[2]+h[3])/2; q=lambda u,v:Q(x0+u,v,.06); A,B,C_,D=q(0,h[2]),q(wd,h[2]),q(wd,h[3]),q(0,h[3]); c=Q(m,zz,.06); fan(M,[A,B,c],PAINT,RWS[0],g0); fan(M,[C_,D,c],PAINT,RWS[0],g0); fan(M,[B,C_,c],PAINT,RWS[1],g0); fan(M,[D,A,c],PAINT,RWS[1],g0)
        if rz: hip(M,at,g0,b,ez,rz,ov,CSL,k); [post(M,at(*p),g0+rz-.1,g0+rz+.9,.09,*IRON,g0) for p in ([((s0+s1)/2,(t0+t1)/2)] if abs((s1-s0)-(t1-t0))<.2 else [(s0+(t1-t0)/2*k,(t0+t1)/2),(s1-(t1-t0)/2*k,(t0+t1)/2)] if s1-s0>t1-t0 else [((s0+s1)/2,t0+(s1-s0)/2*k),((s0+s1)/2,t1-(s1-s0)/2*k)])]
        solid(col,rect(at,*b))
    low=lambda L,n:[(L*(i+.5)/n,.8,.35,1.15) for i in range(n)]; row_=lambda L,n,z0,z1,w_=1.05,**x:[(L*(i+.5)/n,w_,z0,z1,*([x] if x else [])) for i in range(n)]
    def gab(s,t,z,sg,wd=2.2):                                             # dormer with pediment
        a,b_=(at(s-sg*wd/2,t),at(s+sg*wd/2,t)); f,Q,N=face(M,a,b_,g0); f(0,wd,z,z+1.9,*CBR,.0); f(wd/2-.55,wd/2+.55,z+.25,z+1.6,PAINT,(.70,.69,.64),.03); [f(wd/2+x,wd/2+x+.45,z+.33,z+1.52,*GLB,.045) for x in(-.48,.03)]; f(-.1,wd+.1,z+1.9,z+2.08,*CST,.12); fan(M,[Q(-.1,z+2.08,.1),Q(wd+.1,z+2.08,.1),Q(wd/2,z+3.1,.1)],*CST,g0,True); fan(M,[Q(.35,z+2.18,.12),Q(wd-.35,z+2.18,.12),Q(wd/2,z+2.8,.12)],*CBR,g0,True); f(-.02,.2,z,z+1.9,*CST,.02); f(wd-.2,wd+.02,z,z+1.9,*CST,.02)
        for k in(0,1): e=s+(-1 if k else 1)*wd/2; S_((e,t,z),(e,t+sg*2.4,z+1.9),(e,t,z+1.9),m=CBR); S_((e+(-.1 if k else .1),t-sg*.1,z+2.0),(s,t-sg*.1,z+3.1),(s,t+sg*3.6,z+3.1),(e+(-.1 if k else .1),t+sg*2.4,z+2.0))
    body((0,21,0,10),10.4,{0:low(21,7)+[(c,1.05,z,z+2.0) for c in(1.6,4.4,6.9,15.2,18.6) for z in(3.0,6.9)],2:low(21,6)+[(c,1.05,z,z+2.0) for c in(1.6,4.4,16.5,19.3) for z in(3.0,6.9)]},14.2)
    body((-10.7,0,.2,9.6),6.0,{0:low(10.7,3)+row_(10.7,3,2.9,4.9),3:low(9.4,3)+row_(9.4,3,2.9,4.9),2:low(10.7,3)+row_(10.7,3,2.9,4.9)},9.0); body((21,32,.2,9.8),6.4,{0:low(11,3)+row_(7,2,2.9,4.9),1:low(9.6,3)+row_(9.6,3,2.9,4.9),2:low(11,3)+row_(11,3,2.9,4.9)},9.2); body((25.6,32,-1.7,5),8.2,{0:low(6.4,2)+row_(6.4,2,3.0,5.0)+row_(6.4,2,6.0,7.4),1:row_(6.7,2,3.0,5.0)},11.4)
    body((8.3,13.2,-3.5,1),14.6,{0:low(4.9,2)+[(2.45,1.5,z,z+2.1) for z in(3.0,6.9)]+[(2.45,1.3,10.9,12.9)],1:[(1.8,.9,z,z+1.9) for z in(3.0,6.9,10.9)],3:[(2.7,.9,z,z+1.9) for z in(3.0,6.9,10.9)]},19.4,k=1.0); body((8.0,13.6,8.5,12.5),13.4,{2:[(2.8,1.7,2.0,4.9,dict(kind='door',color=(.16,.09,.05),arch=1,bars=0)),(2.8,1.5,6.4,8.6),(2.8,1.3,10.2,12.0)],1:[(2.6,.9,6.4,8.4),(2.6,.9,10.2,12.0)],3:[(1.4,.9,6.4,8.4),(1.4,.9,10.2,12.0)]},17.6)
    body((14.0,16.4,8.8,11.4),14.6,{2:[(1.2,.6,z,z+1.3) for z in(3,6.2,9.4,12.4)]}); S4=[(13.8,8.6),(16.6,8.6),(16.6,11.6),(13.8,11.6)]; [S_((*S4[i],14.5),(*S4[(i+1)%4],14.5),(15.2,10.1,20.6)) for i in range(4)]; post(M,at(15.2,10.1),g0+20.4,g0+21.8,.09,*IRON,g0)
    [gab(s,-.02,10.4,1) for s in(4.0,17.0)]; [gab(s,10.02,10.4,-1) for s in(3.4,18.8)]; gab(-5.3,.15,6.0,1); gab(-5.3,9.65,6.0,-1); gab(26.5,9.85,6.4,-1)
    for s,t,h in((-1.2,5,13.5),(6.6,7.0,17.2),(14.6,3.2,17.2),(20.2,5,16.6),(24.6,6.4,13.0)):
        q=lambda k:rect(at,s-k,s+k,t-k,t+k); prism(M,DT,q(.5),g0+6,g0+h,*CBR,g0); [prism(M,DT,q(.53),g0+h-2.6+i*.75,g0+h-2.42+i*.75,*CST,g0) for i in range(4)]; prism(M,DT,q(.62),g0+h,g0+h+.25,*CST,g0,under=True); [post(M,at(s+k,t),g0+h+.25,g0+h+.85,.26,*CBR,g0) for k in(-.22,.22)]
    for i in range(8): q=rect(at,8.9,12.7,12.5,12.5+.34*(8-i)); prism(M,DT,q,g0-.4,g0+.23*(i+1),*CST,g0)                              # stairs up to the door
    solid(col,rect(at,8.9,12.7,12.5,15.2))
    for s,t,sg in((10.75,-3.5,-1),(4.4,0,-1),(18.6,0,-1)):                    # iron balconies
        prism(M,DT,rect(at,s-1.1,s+1.1,*sorted((t,t+sg*.9))),g0+6.62,g0+6.8,*CST,g0,under=True)
        for a,b_ in(((s-1.05,t+sg*.85),(s+1.05,t+sg*.85)),((s-1.05,t),(s-1.05,t+sg*.85)),((s+1.05,t),(s+1.05,t+sg*.85))): bar(M,at(*a),at(*b_),g0+7.65,g0+7.65,.05,.05,*IRON,g0); n=int(math.dist(a,b_)/.14); [post(DT,at(a[0]+(b_[0]-a[0])*i/n,a[1]+(b_[1]-a[1])*i/n),g0+6.8,g0+7.65,.022,*IRON,g0) for i in range(n+1)]
    return 1
FAR=fr(-1760,-1938,-1715,-1938); FBR=hb('9A5C48'); FRF=(TILE,(.27,.112,.066)); FW_=dict(frame=(.68,.66,.58),lit=.25,arch=1,rise=.15); FD=dict(color=(.08,.13,.09),arch=1,rise=.35)
def farm(g,M0,DT,g0,zb,col):
    """restored farm round a yard, now a brasserie: long tiled wings and a high barn"""
    M=Fine(M0,1.0,1.3); m=lambda *a,**k:mass(g,M,DT,g0,zb,FAR,*a,**k); at=frame(*FAR); tile=dict(roof=FRF,ov=.3)
    m((-3,12,-3,20),('s',(3.6,4.4),(7.6,8.0),(11.8,4.4)),FBR,[('s-',t,1.0,1.1,2.4,'win',dict(bars=1,**FW_)) for t in(5,8.5,12,15.5)]+[('s+',t,1.1,1.1,2.5,'win',dict(bars=1,**FW_)) for t in(10,13,16.5)]+[('t-',7.6,1.4,.05,2.5,'door',FD),('t-',5.4,.9,1.1,2.4,'win',dict(bars=1,**FW_)),('t-',9.8,.9,1.1,2.4,'win',dict(bars=1,**FW_)),('t-',7.6,.9,4.6,5.8,'win',dict(bars=1,**FW_))],**tile)
    m((-3,19,20,34),('t',(20,6.0),(26.8,12.7),(34,6.0)),FBR,[('s-',27,3.4,.05,3.8,'garage',dict(color=(.08,.13,.09),arch=1,rise=.7)),('s+',27,3.4,.05,3.8,'garage',dict(color=(.08,.13,.09),arch=1,rise=.7)),('s+',27,.9,7.2,8.4,'win',dict(bars=1,**FW_)),('s-',27,.9,7.2,8.4,'win',dict(bars=1,**FW_)),('t-',14.4,1.0,1.2,2.4,'win',dict(bars=1,**FW_))],**tile)
    m((-3,12,34,60),('s',(3.6,4.4),(7.6,8.0),(11.8,4.4)),FBR,[('s-',t,1.0,1.1,2.4,'win',dict(bars=1,**FW_)) for t in(37,41,45)],**tile); m((12,40,36.5,60),('t',(37.6,4.4),(44.4,8.2),(51.4,4.4)),FBR,[('t-',s,1.1,1.1,2.5,'win',dict(bars=1,**FW_)) for s in(14,17,20.5,26,29,32.5)]+[('t-',s,1.5,.05,2.6,'door',FD) for s in(23.4,35)]+[('t+',s,1.0,1.1,2.4,'win',dict(bars=1,**FW_)) for s in(15,19,23,27,31)]+[('s+',44.4,2.6,.05,3.0,'garage',dict(color=(.08,.13,.09),arch=1,rise=.5)),('s+',44.4,.9,4.8,5.9,'win',dict(bars=1,**FW_))],**tile)
    m((12,40,-3,20),('t',(1.2,3.0),(4.8,4.6),(8.4,3.0)),FBR,[('t-',s,2.2,.1,2.5,'win',dict(sill=0,bars=2,frame=(.06,.07,.06),lit=.5)) for s in(14.5,18,21.5,25,28.5,32)]+[('t+',s,2.0,.1,2.5,'win',dict(sill=0,bars=1,frame=(.06,.07,.06),lit=.5)) for s in(15,19,23,27,31)],**tile)
    for i in range(4): s=16+i*5.4; parasol(M,at,s,13.4,1.9,2.7,(.70,.66,.55),g0); [seats(M,at,s+k,13.4,g0,(.30,.20,.12)) for k in(-1.2,1.2)]; solid(col,rect(at,s-1.9,s+1.9,12.6,14.2))
    solid(col,g); return 1
def farmhut(g,M0,DT,g0,zb,col): mass(g,Fine(M0,1.0,1.3),DT,g0,zb,FAR,(20,32,28,42),('t',(30.6,3.4),(35.2,5.9),(39.6,3.4)),FBR,[('t-',26,1.4,.05,2.4,'door',FD)],roof=FRF,ov=.25); solid(col,g); return 1
def farmshed(g,M0,DT,g0,zb,col): mass(g,Fine(M0,1.0,1.3),DT,g0,zb,FAR,(38,52,0,24),('s',(40,3.8),(45,6.2),(50,3.8)),FBR,[('s-',t,2.6,.05,3.0,'garage',dict(color=(.08,.13,.09))) for t in(6.5,11.5,16.5)],roof=FRF,ov=.25); solid(col,g); return 1
def castlepark(M,DT,col):
    """round lawn before the castle, basin with a stone rim, black gate of the Hofdreef, lime trees come from the plant list"""
    g0=ground(*W2(-1838,-1900)); IR=IRON
    at=frame(*fr(-1846,-1899,-1830,-1897.6)); [stone(M,at,*b,.28,g0,tint=(.40,.39,.35)) for b in((0,16,-.35,0),(0,16,7.0,7.35),(-.35,0,-.35,7.35),(16,16.35,-.35,7.35))]; solid(col,rect(at,-.35,16.35,-.35,7.35)); y=ground(*at(8,3.5)); fan(M,[P3(*at(*p),y+.12) for p in((0,0),(16,0),(16,7),(0,7))],GLASS,(.10,.14,.12),g0,True)
def hofgate(M,DT,col):
    """black iron fence and gate leaves at the start of the Hofdreef"""
    at=frame(*fr(-2183.4,-1441.6,-2173.6,-1436.4)); g0=ground(*at(5,0)); PS=(STONE,(.40,.39,.36))
    for s in(1.0,10.0): prism(M,DT,rect(at,s-.25,s+.25,-.25,.25),g0-.3,g0+2.0,*hb('A8634A'),g0,PS); prism(M,DT,rect(at,s-.32,s+.32,-.32,.32),g0+2.0,g0+2.14,*PS,g0,under=True); solid(col,rect(at,s-.25,s+.25,-.25,.25))
    for s0,s1,t1 in((1.25,1.9,3.0),(9.75,9.1,3.0)): [bar(M,at(s0,0),at(s1,t1),g0+z,g0+z,.05,.06,*IRON,g0) for z in(.15,1.0,1.7)]; [post(DT,at(s0+(s1-s0)*i/16,t1*i/16),g0+.15,g0+1.85,.03,*IRON,g0) for i in range(17)]; solid(col,[at(s0,0),at(s1,t1)])
    rail(M,[(10.3,0),(17,1.0),(26,4.0)],at,1.1,g0,tint=(.035,.035,.04),mids=(.15,.5),col=col,step=1.6)
def mariachapel(M,DT,col):
    """Heilige Mariakapel: steep brick gable down to the ground, blue niche, path between two clipped hedges, low bench"""
    at=frame(*fr(-2842.6,-1766.0,-2837.4,-1764.6)); g0=ground(*at(2.6,0)); BR=hb('8F4E3E'); L=5.4; H_=5.6; D=3.6; P=lambda s,t,z:P3(*at(s,t),g0+z)
    fan(M,[P(0,0,-.3),P(L,0,-.3),P(L,0,.35),P(L/2,0,H_),P(0,0,.35)],*BR,g0); fan(M,[P(L,D,-.3),P(0,D,-.3),P(0,D,.35),P(L/2,D,H_),P(L,D,.35)],*BR,g0); [fan(M,[P(L/2+k*(L/2+.12),-.2,.22),P(L/2+k*(L/2+.12),D+.2,.22),P(L/2,D+.2,H_+.12),P(L/2,-.2,H_+.12)],TILE,(.085,.075,.07),g0,True) for k in(-1,1)]
    f,Q,_=face(M,at(0,0),at(L,0),g0); ar=lambda w_,z0,z1,d:[Q(L/2-w_,z0,d),Q(L/2+w_,z0,d)]+[Q(L/2+w_*math.cos(j*math.pi/8),z1+w_*math.sin(j*math.pi/8),d) for j in range(9)]; fan(M,ar(.62,1.75,2.85,.03),*LST,g0); fan(M,ar(.5,1.85,2.85,.05),PAINT,(.06,.16,.42),g0); f(L/2-.6,L/2+.6,1.68,1.8,*LST,.12)
    [post(M,at(L/2,-.1),g0+z0,g0+z1,w_,PAINT,c,g0) for z0,z1,w_,c in((1.8,2.5,.24,(.70,.71,.72)),(2.5,2.72,.14,(.62,.52,.44)))]; prism(M,DT,rect(at,1.5,3.9,-.7,0),g0-.2,g0+.45,*BR,g0,LST); [bush(DT,at,1.7+i*.4,-.35,.45,.16,.25,((.5,.05,.08),(.55,.5,.1),(.5,.5,.5))[i%3],g0,i) for i in range(6)]; solid(col,rect(at,0,L,-.7,D))
    paving(M,at,1.9,3.5,-5.6,-.7,GRAVEL,(.30,.25,.19),g0,.05); [(hedge(M,DT,at,s,s+.6,-5.4,-1.9,.75,g0,int(s*10)),solid(col,rect(at,s,s+.6,-5.4,-1.9))) for s in(1.1,3.7)]; x,z=pos(fr(-2842.6,-1766.0,-2837.4,-1764.6),5.8,-1.6); solid(col,bench(M,(x,z),(-.3,.95),back=False))
def forestchapel(M,DT,col):
    """Boskapel: eight-sided chapel of brick and rough timber on an ironstone foot, flat pointed roof, small coloured panes"""
    o=W2(-1757.0,-1794.5); g0=ground(*o); at=lambda s,t:(o[0]+s,o[1]+t); oc=lambda r:[(o[0]+r*math.cos(math.pi/8+i*math.pi/4),o[1]+r*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]; poly=lambda r:orient(Polygon(oc(r))); IR=(STONE,(.115,.080,.058)); WD=(WOOD,(.17,.115,.075)); BR=hb('9A5F48')
    prism(M,DT,poly(2.75),g0-.4,g0+.7,*IR,g0); prism(M,DT,poly(2.6),g0+.7,g0+2.7,*BR,g0); C=[(.55,.06,.03),(.05,.20,.42),(.55,.42,.05),(.05,.30,.12)]
    q=oc(2.6)
    for i in range(8):
        a,b=q[i],q[(i+1)%8]; f=face(M,a,b,g0)[0]; L=math.dist(a,b); f(-.05,.12,.7,2.7,*WD,.05); f(L-.12,L+.05,.7,2.7,*WD,.05); f(0,L,2.45,2.7,*WD,.06)
        if i==6: f(L/2-.75,L/2+.75,-.1,2.35,PAINT,(.03,.025,.02),.04); [f(L/2+x,L/2+x+.12,-.1,2.4,*WD,.08) for x in(-.85,.73)]; [f(L/2-.7+j*.2,L/2-.66+j*.2,.05,1.2,*IRON,.09) for j in range(8)]
        else: [f(L/2-.5+j*.26,L/2-.28+j*.26,1.5,2.2,PAINT,C[(i+j)%4],.04) for j in range(4)]
    e,ap=oc(3.2),(o[0],o[1]); [fan(M,[P3(*e[i],g0+2.6),P3(*e[(i+1)%8],g0+2.6),P3(*ap,g0+4.6)],SLATE,(.055,.055,.055),g0,True) for i in range(8)]; post(M,ap,g0+4.5,g0+5.6,.08,*WD,g0); bar(M,(ap[0]-.28,ap[1]),(ap[0]+.28,ap[1]),g0+5.2,g0+5.2,.08,.08,*WD,g0); solid(col,poly(2.75)); solid(col,bench(M,(-1761.5,-1788.6),(.5,-.85),back=False))
# ================= small places
def bookcase(M,DT,col):
    at=frame(*fr(-2419.0,-1540.6,-2418.0,-1541.2)); y=ground(*at(.4,0)); q=rect(at,0,.85,0,.42); prism(M,DT,q,y-.1,y+1.75,WOOD,(.24,.15,.09),y,(PAINT,(.06,.06,.065))); f=face(M,at(0,0),at(.85,0),y)[0]; f(.06,.79,.25,1.65,PAINT,(.05,.04,.035),.01); [f(.08,.77,.3+k*.45,.33+k*.45,WOOD,(.30,.20,.12),.03) for k in range(4)]; [f(.1+i*.08,.16+i*.08,.34+k*.45,.62+k*.45,PAINT,((.5,.1,.05),(.05,.2,.4),(.6,.5,.2),(.1,.3,.1),(.5,.5,.5),(.3,.05,.2),(.2,.2,.22),(.55,.25,.05))[(i+k*3)%8],.03) for i in range(8) for k in range(3)]; solid(col,q)
def corner(M,DT,col):
    """crossing Dorpsstraat - Kleine steenweg: finger posts, stop sign"""
    p=W2(-2341.2,-1071.1); y=ground(*p); post(M,p,y-.1,y+3.0,.09,PAINT,(.5,.51,.52),y); BL=(.03,.10,.34)
    for z,(a,b),c in((2.75,(.95,-.3),BL),(2.5,(-.9,.44),BL),(2.25,(-.15,-1),(.70,.71,.70)),(2.0,(.95,-.3),(.70,.71,.70))): bar(M,(p[0]+a*.08,p[1]+b*.08),(p[0]+a*1.0,p[1]+b*1.0),y+z,y+z,.03,.2,PAINT,c,y); bar(M,(p[0]+a*.15,p[1]+b*.15),(p[0]+a*.85,p[1]+b*.85),y+z+.07,y+z+.07,.045,.06,PAINT,(.70,.71,.70) if c==BL else BL,y)
    solid(col,[p,(p[0]+.1,p[1])])
def chiro(M,DT,col):
    """youth club behind the hall: yard with goal, benches; gate at the lane"""
    g0=ground(*W2(-2005,-1330)); at=frame(*fr(-2016,-1322,-1994,-1330)); paving(M,at,2,20,1,17,CONCRETE,(.44,.41,.35),g0,.05); BL=(PAINT,(.62,.62,.60))
    for s in(4,): [post(M,at(s,t),g0-.1,g0+2.1,.09,*BL,g0) for t in(6.5,9.5)]; bar(M,at(s,6.5),at(s,9.5),g0+2.05,g0+2.05,.09,.09,*BL,g0); solid(col,[at(s,6.5),at(s,9.5)])
    solid(col,bench(M,pos(fr(-2016,-1322,-1994,-1330),12,2.0),(-.3,-.95),back=False)); y=ground(*at(18,3)); post(M,at(18,3),y,y+6,.1,PAINT,(.62,.63,.62),g0); q=at(18.8,3); bar(M,at(18.05,3),at(19.2,3),y+4.9,y+4.9,.03,.9,PAINT,(.60,.10,.05),g0); solid(col,[at(18,3),at(18.1,3)])
SPO=fr(-3120,-130,-2820,-130)                                            # sports park: s east, t north of (-3120,-130)
def _spo():
    at=frame(*SPO); g0=ground(*at(200,80)); return at,g0,lambda s,t,l=.07:P3(*at(s,t),ground(*at(s,t))+l)
def _ring(M,G,A,B,r0,r1,mat,g0,l,n=16,k=1):
    """band between the radii r0 and r1 round the line A-B (stadium shape), following the ground"""
    d=np.subtract(B,A); a0=math.atan2(d[1],d[0]); L=math.hypot(*d); pt=[]
    for c,b in((B,a0-math.pi/2),(A,a0+math.pi/2)): pt+=[(c,b+math.pi*i/n) for i in range(n+1)]; e=A if c is B else B; q=b+math.pi; pt+=[((c[0]+(e[0]-c[0])*i/8,c[1]+(e[1]-c[1])*i/8),q) for i in range(1,8)]
    for (c,b),(e,f) in zip(pt,pt[1:]+pt[:1]):
        for j in range(k): u,v=r0+(r1-r0)*j/k,r0+(r1-r0)*(j+1)/k; fan(M,[G(c[0]+u*math.cos(b),c[1]+u*math.sin(b),l),G(c[0]+v*math.cos(b),c[1]+v*math.sin(b),l),G(e[0]+v*math.cos(f),e[1]+v*math.sin(f),l),G(e[0]+u*math.cos(f),e[1]+u*math.sin(f),l)],*mat,g0)
def track(M,DT,col):
    """athletics track of eight lanes, red up to the grass in the western bend"""
    at,g0,G=_spo(); A,B=(156.5,77.0),(229.5,19.0); RD=(CONCRETE,(.36,.125,.090)); W=(PAINT,(.70,.68,.66)); _ring(M,G,A,B,31.6,40.4,RD,g0,.07,16,2); [_ring(DT,G,A,B,31.6+i*1.1-.03,31.6+i*1.1+.03,W,g0,.095) for i in range(9)]
    b0=math.atan2(-58,73)+math.pi/2
    for j in range(4):
        for i in range(12):
            r0,r1=31.5*j/4,31.5*(j+1)/4; a,b=b0+math.pi*i/12,b0+math.pi*(i+1)/12; P=[(A[0]+r*math.cos(q),A[1]+r*math.sin(q)) for r,q in((r0,a),(r1,a),(r1,b),(r0,b))]; fan(M,[G(*q) for q in (P if j else P[1:])],*RD,g0)
    for s,t,w_,d_,h in((163,82,5.5,4.5,.7),(215,72,6,4,.7),(172,21,5,4,.7)): q=rect(at,s-w_/2,s+w_/2,t-d_/2,t+d_/2); y=ground(*at(s,t)); prism(M,DT,q,y-.1,y+h,PAINT,(.10,.24,.42),g0,under=False); solid(col,q)
def diamond(M,DT,col):
    """baseball field: clay infield with bases, two dugouts, net behind the home plate"""
    at,g0,G=_spo(); CL=(GRAVEL,(.52,.33,.24)); W=(PAINT,(.76,.76,.74)); H_=(195.5,173.5); a0,a1=math.radians(38),math.radians(142)
    for j in range(5):
        for i in range(10):
            r0,r1=39*j/5,39*(j+1)/5; a,b=a0+(a1-a0)*i/10,a0+(a1-a0)*(i+1)/10; P=[(H_[0]+r*math.cos(q),H_[1]-2+r*math.sin(q)) for r,q in((r0,a),(r1,a),(r1,b),(r0,b))]; fan(M,[G(*q) for q in (P if j else P[1:])],*CL,g0)
    B_=[H_,(H_[0]+13.7,H_[1]+13.7),(H_[0],H_[1]+27.4),(H_[0]-13.7,H_[1]+13.7)]
    for s,t in B_: y=ground(*at(s,t)); prism(DT,DT,rect(at,s-.25,s+.25,t-.25,t+.25),y,y+.13,*W,g0)
    for (s0,t0),(s1,t1) in((H_,(H_[0]+34,H_[1]+34)),(H_,(H_[0]-34,H_[1]+34))): [fan(DT,[G(s0+(s1-s0)*u-.05,t0+(t1-t0)*u,.1),G(s0+(s1-s0)*u+.05,t0+(t1-t0)*u,.1),G(s0+(s1-s0)*v+.05,t0+(t1-t0)*v,.1),G(s0+(s1-s0)*v-.05,t0+(t1-t0)*v,.1)],*W,g0,True) for u,v in((k/6,(k+1)/6) for k in range(6))]
    n=11; N=[(H_[0]+9*math.cos(q),H_[1]+9*math.sin(q)) for q in np.linspace(math.radians(200),math.radians(340),n)]; GR=(PAINT,(.34,.36,.37)); y=ground(*at(*H_))
    for a,b in zip(N,N[1:]): [bar(DT,at(*a),at(*b),y+z,y+z,.03,.03,*GR,g0) for z in np.arange(.1,5.1,.5)]; [bar(DT,at(a[0]+(b[0]-a[0])*k/4,a[1]+(b[1]-a[1])*k/4),at(a[0]+(b[0]-a[0])*k/4+.01,a[1]+(b[1]-a[1])*k/4),y+2.5,y+2.5,.02,5,*GR,g0) for k in range(1,4)]; solid(col,[at(*a),at(*b)])
    [post(M,at(*p),y-.2,y+5.1,.09,*GR,g0) for p in N]
    for a,b in(((174.5,184.5),(181,179)),((211.5,180),(218,187.5))):      # open sheds for the players
        u=np.subtract(b,a); L=math.hypot(*u); u=u/L; v=np.array((u[1],-u[0])); q=[tuple(np.add(p,v*k)) for p,k in((a,0),(b,0),(b,2.2),(a,2.2))]; P=orient(Polygon([at(*p) for p in q])); y=ground(*at(*a)); prism(M,DT,P,y+2.35,y+2.5,METAL,(.66,.67,.67),g0,under=True); [post(M,at(*p),y-.1,y+2.35,.1,*GR,g0) for p in q]; bar(M,at(*q[2]),at(*q[3]),y+1.1,y+1.1,.06,2.3,WOOD,(.30,.24,.17),g0); m=[tuple(np.add(p,v*1.6)) for p in(a,b)]; bar(M,at(*m[0]),at(*m[1]),y+.45,y+.45,.35,.06,WOOD,(.30,.22,.14),g0); solid(col,P)
def courts(M,DT,col):
    """green hard court and sand court beside the sports hall, with fence"""
    at,g0,G=_spo(); Q_=[[(101,148),(113.5,139.5),(135,170),(122.5,178.5)],[(114.5,138.5),(126.5,130.5),(148,160.5),(136,168.8)]]
    for q,mat in zip(Q_,((CONCRETE,(.085,.20,.145)),(GRAVEL,(.80,.72,.56)))):
        f=lambda u,v,l=.08:G(*(np.array(q[0])*(1-u)*(1-v)+np.array(q[1])*u*(1-v)+np.array(q[2])*u*v+np.array(q[3])*(1-u)*v),l); [fan(M,[f(i/3,j/7),f((i+1)/3,j/7),f((i+1)/3,(j+1)/7),f(i/3,(j+1)/7)],*mat,g0) for i in range(3) for j in range(7)]
        if q is Q_[0]:
            for (a,b),(c,d) in(((.06,.04),(.94,.04)),((.94,.04),(.94,.96)),((.94,.96),(.06,.96)),((.06,.96),(.06,.04)),((.06,.5),(.94,.5))):
                w_=.004 if a==c else 0; h=.0015 if b==d else 0; [fan(DT,[f(a+(c-a)*k/6-w_,b+(d-b)*k/6-h,.11),f(a+(c-a)*k/6+w_,b+(d-b)*k/6+h,.11),f(a+(c-a)*(k+1)/6+w_,b+(d-b)*(k+1)/6+h,.11),f(a+(c-a)*(k+1)/6-w_,b+(d-b)*(k+1)/6-h,.11)],PAINT,(.72,.73,.72),g0,True) for k in range(6)]
        else:
            for v in(.2,.5,.8): a,b=[tuple(np.array(q[0])*(1-u)*(1-v)+np.array(q[1])*u*(1-v)+np.array(q[2])*u*v+np.array(q[3])*(1-u)*v) for u in(.1,.9)]; y=ground(*at(*a)); [post(M,at(*p),y-.1,y+2.45,.09,PAINT,(.45,.46,.47),g0) for p in(a,b)]; [bar(DT,at(*a),at(*b),y+z,y+z,.02,.03,PAINT,(.70,.71,.70),g0) for z in(1.5,1.75,2.0,2.4)]; solid(col,[at(*a),at(*b)])
    F=[(101,148),(122.5,178.5),(135,170)]
    for a,b in zip(F,F[1:]): k=round(math.dist(a,b)/3); P=[tuple(np.add(a,np.subtract(b,a)*i/k)) for i in range(k+1)]; [rail(DT,[p,q],at,2.4,g0,tint=(.05,.13,.08),mids=(.1,.8,1.6),col=col,step=3) for p,q in zip(P,P[1:])]
RD5=(TILE,(.30,.12,.085)); IND=fr(-3317.7,-631.4,-3340.5,-700.1)         # the two buildings the automatic builder cannot make
ind=plain(IND,72.4,[('m',(-1,11,-1,15),('flat',6.1),(METAL,(.60,.61,.61)),[op(3.0,7.5,.05,4.2,'garage',color=(.45,.46,.47))],{}),('m',(11,44.8,-1,15),('flat',4.3),hb('8E8175'),[op(14+i*7,17.4+i*7,1.6,2.9,bars=2,**WTF) for i in range(4)]+[op(20.0,20.9,.05,2.2,'door',color=(.35,.36,.37))],{}),('m',(44.8,75,-1,15),('t',(0,4.9),(5,6.9),(14,3.1)),hb('9A5C48'),[op(48+i*5.5,49.6+i*5.5,1.0,2.4,bars=1,**WTF) for i in range(4)]+[op(66.5,67.5,.05,2.2,'door',color=(.20,.13,.09))],dict(roof=RD5,ov=.3))])
HSE=fr(-1798.2,-17.9,-1782.4,-12.9)
hse=plain(HSE,17.3,[('m',(-1,8.6,-3,9),('flat',2.9),hb('8B5848'),[op(1.0,3.6,.9,2.2,bars=1,**WTF),op(4.6,5.6,.05,2.2,'door',color=(.25,.17,.11))],{}),('m',(8.6,18.5,1.6,9),('s',(8.6,5.4),(12.9,9.2),(17.3,5.2)),hb('8B5848'),[op(9.6,11.6,.9,2.3,bars=1,**WTF),op(13.6,15.8,.9,2.3,bars=1,**WTF),op(11.6,13.6,3.7,5.1,bars=1,**WTF),('t+',12.8,2.2,.9,2.3,'win',dict(bars=1,**WTF)),('t+',12.8,1.8,3.7,5.1,'win',dict(bars=1,**WTF))],dict(roof=DKT,ov=.3)),('m',(8.6,18.5,-3,1.6),('flat',2.4),hb('8B5848'),[],{})])
def overhang(M,DT,col):
    """upper floors of the barber's block that stand out over the pavement"""
    g=orient(Polygon([W2(x,z) for x,z in((-2067.5,-1183.1),(-2072.5,-1197.2),(-2076.2,-1195.9),(-2073.0,-1185.9),(-2070.6,-1184.4),(-2070.0,-1182.1))])); g0=ground(*W2(-2068,-1200)); exing(1)(g,M,DT,g0,g0-.4,[])
def yardpark(M,DT,col):
    """playground on the green of the Winterheide"""
    g0=ground(*W2(-2786,-1425)); SA=(GRAVEL,(.70,.61,.45)); WD=(WOOD,(.24,.16,.10)); at=lambda s,t:(W2(-2786,-1425)[0]+s,W2(-2786,-1425)[1]+t); G=lambda s,t:P3(*at(s,t),ground(*at(s,t))+.05); [fan(M,[G(0,0),G(5.2*math.cos(k*math.pi/10),4.2*math.sin(k*math.pi/10)),G(5.2*math.cos((k+1)*math.pi/10),4.2*math.sin((k+1)*math.pi/10))],*SA,g0,True) for k in range(20)]
    y=ground(*at(0,0)); [post(M,at(s,t),y-.1,y+2.6,.12,*WD,g0) for s in(-1,.6) for t in(-.8,.8)]; prism(M,DT,rect(at,-1.05,.65,-.85,.85),y+1.3,y+1.38,*WD,g0,under=True); [fan(M,[P3(*at(-1.2,k*1.0),y+2.5),P3(*at(.8,k*1.0),y+2.5),P3(*at(.8,0),y+3.2),P3(*at(-1.2,0),y+3.2)],PAINT,(.50,.06,.04),g0,True) for k in(-1,1)]; fan(M,[P3(*at(3.4,-.3),y+.25),P3(*at(.6,-.3),y+1.38),P3(*at(.6,.3),y+1.38),P3(*at(3.4,.3),y+.25)],PAINT,(.55,.56,.57),g0,True); [bar(M,at(3.4,t),at(.6,t),y+.25,y+1.38,.05,.2,PAINT,(.05,.18,.45),g0) for t in(-.3,.3)]; solid(col,rect(at,-1.1,3.4,-.9,.9))
    a=[at(s,7) for s in(-2,2)]; [bar(M,(p[0],p[1]+k),p,y,y+2.3,.09,.09,*WD,g0) for p in a for k in(-.9,.9)]; bar(M,*a,y+2.3,y+2.3,.1,.1,*WD,g0); [(bar(M,at(s-.22,7),at(s+.22,7),y+.5,y+.5,.16,.04,PAINT,BLK,g0),[bar(M,at(s+k,7),at(s+k,7.01),y+.5,y+.5,.015,1.8,PAINT,(.4,.4,.4),g0) for k in(-.2,.2)]) for s in(-.9,.9)]; solid(col,a); solid(col,bench(M,(-2794,-1428),(1,.1)))
# ================= ochre cycle strips on both sides of the Dorpsstraat, Pleinstraat and Oude Aarschotsebaan: (half width of the road, centre line)
OCHRE=[[(3.7,[(np.float64(-2231.3),np.float64(-1136.6)),(np.float64(-2235.2),np.float64(-1134.5)),(np.float64(-2239.5),np.float64(-1132.2)),(np.float64(-2243.8),np.float64(-1129.8)),(np.float64(-2248.0),np.float64(-1127.5)),(np.float64(-2252.3),np.float64(-1125.2)),(np.float64(-2256.6),np.float64(-1122.9))]),(3.7,[(np.float64(-2256.6),np.float64(-1122.9)),(np.float64(-2260.8),np.float64(-1120.6)),(np.float64(-2265.2),np.float64(-1118.2)),(np.float64(-2269.5),np.float64(-1115.7)),(np.float64(-2273.9),np.float64(-1113.3)),(np.float64(-2278.2),np.float64(-1110.9)),(np.float64(-2282.6),np.float64(-1108.5))]),(3.7,[(np.float64(-2282.6),np.float64(-1108.5)),(np.float64(-2287.0),np.float64(-1106.1)),(np.float64(-2291.3),np.float64(-1103.7)),(np.float64(-2295.7),np.float64(-1101.3)),(np.float64(-2300.0),np.float64(-1098.9)),(np.float64(-2304.3),np.float64(-1096.6)),(np.float64(-2308.7),np.float64(-1094.3))]),(3.7,[(np.float64(-2169.9),np.float64(-1169.9)),(np.float64(-2172.3),np.float64(-1168.7)),(np.float64(-2176.0),np.float64(-1166.7)),(np.float64(-2179.7),np.float64(-1164.7)),(np.float64(-2184.9),np.float64(-1162.0)),(np.float64(-2190.0),np.float64(-1159.3)),(np.float64(-2195.2),np.float64(-1156.6))]),(3.7,[(np.float64(-2195.2),np.float64(-1156.6)),(np.float64(-2199.9),np.float64(-1154.1))]),(3.7,[(np.float64(-2199.9),np.float64(-1154.1)),(np.float64(-2205.4),np.float64(-1151.2)),(np.float64(-2205.7),np.float64(-1151.0)),(np.float64(-2209.9),np.float64(-1148.7)),(np.float64(-2214.1),np.float64(-1146.4)),(np.float64(-2218.4),np.float64(-1144.1)),(np.float64(-2222.6),np.float64(-1141.8))]),(3.7,[(np.float64(-2222.6),np.float64(-1141.8)),(np.float64(-2226.8),np.float64(-1139.5)),(np.float64(-2231.5),np.float64(-1136.9))])],[(3.7,[(np.float64(-2308.7),np.float64(-1094.3)),(np.float64(-2313.0),np.float64(-1092.0)),(np.float64(-2317.3),np.float64(-1089.7)),(np.float64(-2321.6),np.float64(-1087.5)),(np.float64(-2325.9),np.float64(-1085.2)),(np.float64(-2331.1),np.float64(-1082.8)),(np.float64(-2336.3),np.float64(-1080.4))]),(3.7,[(np.float64(-2336.3),np.float64(-1080.4)),(np.float64(-2341.5),np.float64(-1078.1)),(np.float64(-2345.7),np.float64(-1076.2)),(np.float64(-2350.0),np.float64(-1074.4)),(np.float64(-2351.7),np.float64(-1073.7))]),(3.7,[(np.float64(-2392.4),np.float64(-1061.3)),(np.float64(-2396.7),np.float64(-1060.0)),(np.float64(-2401.1),np.float64(-1058.6)),(np.float64(-2405.6),np.float64(-1057.3)),(np.float64(-2410.0),np.float64(-1055.9)),(np.float64(-2414.5),np.float64(-1054.6)),(np.float64(-2418.8),np.float64(-1053.5))]),(3.7,[(np.float64(-2418.8),np.float64(-1053.5)),(np.float64(-2423.1),np.float64(-1052.4)),(np.float64(-2427.4),np.float64(-1051.4)),(np.float64(-2432.3),np.float64(-1050.2)),(np.float64(-2437.2),np.float64(-1049.1)),(np.float64(-2442.2),np.float64(-1048.0)),(np.float64(-2446.9),np.float64(-1047.1))]),(3.7,[(np.float64(-2446.9),np.float64(-1047.1)),(np.float64(-2451.5),np.float64(-1046.1)),(np.float64(-2456.2),np.float64(-1045.2)),(np.float64(-2460.9),np.float64(-1044.3)),(np.float64(-2465.3),np.float64(-1043.4)),(np.float64(-2466.8),np.float64(-1043.1))]),(3.7,[(np.float64(-2357.1),np.float64(-1072.1)),(np.float64(-2362.5),np.float64(-1070.3)),(np.float64(-2367.5),np.float64(-1068.6)),(np.float64(-2372.5),np.float64(-1067.0)),(np.float64(-2377.5),np.float64(-1065.5)),(np.float64(-2382.6),np.float64(-1064.0)),(np.float64(-2387.7),np.float64(-1062.6))]),(3.7,[(np.float64(-2387.7),np.float64(-1062.6)),(np.float64(-2392.4),np.float64(-1061.3))]),(3.7,[(np.float64(-2472.2),np.float64(-1042.5)),(np.float64(-2476.1),np.float64(-1042.0)),(np.float64(-2480.0),np.float64(-1041.4)),(np.float64(-2485.2),np.float64(-1040.9)),(np.float64(-2490.4),np.float64(-1040.4)),(np.float64(-2495.6),np.float64(-1039.8)),(np.float64(-2500.8),np.float64(-1039.3))]),(3.7,[(np.float64(-2500.8),np.float64(-1039.3)),(np.float64(-2505.6),np.float64(-1038.9)),(np.float64(-2510.4),np.float64(-1038.4)),(np.float64(-2515.1),np.float64(-1038.0)),(np.float64(-2519.9),np.float64(-1037.6)),(np.float64(-2525.5),np.float64(-1037.4)),(np.float64(-2531.2),np.float64(-1037.3))]),(3.7,[(np.float64(-2531.2),np.float64(-1037.3)),(np.float64(-2536.8),np.float64(-1037.1)),(np.float64(-2543.5),np.float64(-1036.7)),(np.float64(-2547.9),np.float64(-1036.9)),(np.float64(-2552.3),np.float64(-1037.1)),(np.float64(-2556.7),np.float64(-1037.3)),(np.float64(-2561.4),np.float64(-1037.5))]),(3.05,[(np.float64(-2466.8),np.float64(-1043.2)),(np.float64(-2466.8),np.float64(-1039.4)),(np.float64(-2466.7),np.float64(-1035.6)),(np.float64(-2466.6),np.float64(-1031.7)),(np.float64(-2471.8),np.float64(-1030.4)),(np.float64(-2477.0),np.float64(-1029.1)),(np.float64(-2482.2),np.float64(-1027.8))]),(3.05,[(np.float64(-2482.2),np.float64(-1027.8)),(np.float64(-2487.5),np.float64(-1026.5)),(np.float64(-2492.7),np.float64(-1025.2)),(np.float64(-2497.9),np.float64(-1023.9)),(np.float64(-2502.9),np.float64(-1022.8)),(np.float64(-2507.9),np.float64(-1021.7)),(np.float64(-2512.8),np.float64(-1020.5))]),(3.05,[(np.float64(-2512.8),np.float64(-1020.5)),(np.float64(-2517.8),np.float64(-1019.4)),(np.float64(-2522.8),np.float64(-1018.3)),(np.float64(-2527.6),np.float64(-1017.2)),(np.float64(-2532.4),np.float64(-1016.0)),(np.float64(-2537.2),np.float64(-1014.9)),(np.float64(-2542.4),np.float64(-1013.7))]),(3.05,[(np.float64(-2542.4),np.float64(-1013.7)),(np.float64(-2546.0),np.float64(-1012.5)),(np.float64(-2550.8),np.float64(-1010.7)),(np.float64(-2555.7),np.float64(-1008.9)),(np.float64(-2561.0),np.float64(-1007.0)),(np.float64(-2566.2),np.float64(-1005.0)),(np.float64(-2571.4),np.float64(-1004.8))])],[(3.7,[(np.float64(-2089.5),np.float64(-1200.7)),(np.float64(-2094.0),np.float64(-1199.0)),(np.float64(-2098.6),np.float64(-1197.3)),(np.float64(-2103.1),np.float64(-1195.7)),(np.float64(-2107.7),np.float64(-1194.0)),(np.float64(-2112.2),np.float64(-1192.3)),(np.float64(-2116.9),np.float64(-1190.5))]),(3.7,[(np.float64(-2116.9),np.float64(-1190.5)),(np.float64(-2121.5),np.float64(-1188.7)),(np.float64(-2126.2),np.float64(-1186.9)),(np.float64(-2130.9),np.float64(-1185.2)),(np.float64(-2135.6),np.float64(-1183.4)),(np.float64(-2140.2),np.float64(-1181.6)),(np.float64(-2144.9),np.float64(-1179.8))]),(3.7,[(np.float64(-2144.9),np.float64(-1179.8)),(np.float64(-2149.0),np.float64(-1178.2)),(np.float64(-2153.1),np.float64(-1176.6)),(np.float64(-2157.2),np.float64(-1174.9)),(np.float64(-2161.3),np.float64(-1173.3)),(np.float64(-2165.6),np.float64(-1171.6)),(np.float64(-2169.9),np.float64(-1169.9))]),(3.7,[(np.float64(-2100.6),np.float64(-1234.2)),(np.float64(-2101.1),np.float64(-1232.0)),(np.float64(-2102.1),np.float64(-1229.7)),(np.float64(-2103.5),np.float64(-1227.5)),(np.float64(-2104.9),np.float64(-1225.8)),(np.float64(-2110.2),np.float64(-1220.7)),(np.float64(-2113.6),np.float64(-1217.7))]),(3.7,[(np.float64(-2113.6),np.float64(-1217.7)),(np.float64(-2117.1),np.float64(-1214.7)),(np.float64(-2121.8),np.float64(-1210.8)),(np.float64(-2126.5),np.float64(-1206.8)),(np.float64(-2131.3),np.float64(-1203.1)),(np.float64(-2137.3),np.float64(-1198.9)),(np.float64(-2142.7),np.float64(-1195.2))]),(3.7,[(np.float64(-2142.7),np.float64(-1195.2)),(np.float64(-2148.1),np.float64(-1191.7)),(np.float64(-2152.8),np.float64(-1188.9)),(np.float64(-2158.1),np.float64(-1186.0)),(np.float64(-2163.4),np.float64(-1183.2)),(np.float64(-2164.7),np.float64(-1182.4)),(np.float64(-2165.8),np.float64(-1181.6))]),(3.7,[(np.float64(-2165.8),np.float64(-1181.6)),(np.float64(-2166.9),np.float64(-1180.3)),(np.float64(-2168.1),np.float64(-1175.9)),(np.float64(-2169.4),np.float64(-1171.5)),(np.float64(-2169.3),np.float64(-1169.9))])],[(3.05,[(np.float64(-2576.6),np.float64(-1004.8)),(np.float64(-2578.3),np.float64(-1001.1)),(np.float64(-2579.1),np.float64(-999.6)),(np.float64(-2579.9),np.float64(-998.3)),(np.float64(-2580.8),np.float64(-997.2)),(np.float64(-2581.7),np.float64(-996.1)),(np.float64(-2583.2),np.float64(-994.7))]),(3.05,[(np.float64(-2583.2),np.float64(-994.7)),(np.float64(-2586.4),np.float64(-992.2)),(np.float64(-2590.4),np.float64(-989.5)),(np.float64(-2594.4),np.float64(-986.8)),(np.float64(-2598.4),np.float64(-984.0)),(np.float64(-2602.4),np.float64(-981.3)),(np.float64(-2605.8),np.float64(-979.0))]),(3.05,[(np.float64(-2605.8),np.float64(-979.0)),(np.float64(-2609.3),np.float64(-976.6))]),(3.05,[(np.float64(-2566.2),np.float64(-1037.7)),(np.float64(-2567.2),np.float64(-1033.6)),(np.float64(-2568.3),np.float64(-1029.5)),(np.float64(-2569.3),np.float64(-1025.4)),(np.float64(-2569.5),np.float64(-1024.9)),(np.float64(-2571.4),np.float64(-1019.2)),(np.float64(-2573.4),np.float64(-1013.6))]),(3.05,[(np.float64(-2573.4),np.float64(-1013.6)),(np.float64(-2575.0),np.float64(-1009.2)),(np.float64(-2576.5),np.float64(-1004.7))]),(3.05,[(np.float64(-2571.4),np.float64(-1004.8)),(np.float64(-2576.5),np.float64(-1004.7))]),(3.05,[(np.float64(-2609.2),np.float64(-976.5)),(np.float64(-2611.1),np.float64(-975.3)),(np.float64(-2613.1),np.float64(-974.1))]),(3.05,[(np.float64(-2616.8),np.float64(-970.2)),(np.float64(-2620.7),np.float64(-966.4)),(np.float64(-2624.3),np.float64(-963.0)),(np.float64(-2627.8),np.float64(-959.6)),(np.float64(-2631.3),np.float64(-956.2)),(np.float64(-2635.1),np.float64(-952.7)),(np.float64(-2638.9),np.float64(-949.1))]),(3.05,[(np.float64(-2638.9),np.float64(-949.1)),(np.float64(-2642.7),np.float64(-945.6)),(np.float64(-2646.4),np.float64(-942.0)),(np.float64(-2650.2),np.float64(-939.2)),(np.float64(-2654.0),np.float64(-936.5)),(np.float64(-2658.4),np.float64(-933.9)),(np.float64(-2663.0),np.float64(-932.2))]),(3.05,[(np.float64(-2663.0),np.float64(-932.2)),(np.float64(-2666.7),np.float64(-931.1)),(np.float64(-2670.3),np.float64(-930.0)),(np.float64(-2676.9),np.float64(-928.4)),(np.float64(-2681.7),np.float64(-927.6)),(np.float64(-2686.5),np.float64(-926.8)),(np.float64(-2691.3),np.float64(-926.1))]),(3.05,[(np.float64(-2691.3),np.float64(-926.1)),(np.float64(-2696.2),np.float64(-925.2)),(np.float64(-2701.1),np.float64(-924.4)),(np.float64(-2706.1),np.float64(-923.5)),(np.float64(-2711.0),np.float64(-922.7)),(np.float64(-2716.0),np.float64(-921.9)),(np.float64(-2720.9),np.float64(-921.0))]),(3.05,[(np.float64(-2720.9),np.float64(-921.0)),(np.float64(-2725.8),np.float64(-920.2)),(np.float64(-2730.8),np.float64(-919.4)),(np.float64(-2735.7),np.float64(-918.5)),(np.float64(-2740.7),np.float64(-917.7)),(np.float64(-2745.6),np.float64(-916.8)),(np.float64(-2750.5),np.float64(-916.0))]),(3.15,[(np.float64(-2613.1),np.float64(-974.1)),(np.float64(-2617.3),np.float64(-979.4)),(np.float64(-2619.9),np.float64(-982.6)),(np.float64(-2622.4),np.float64(-985.9)),(np.float64(-2625.4),np.float64(-989.7)),(np.float64(-2628.4),np.float64(-993.5)),(np.float64(-2631.4),np.float64(-997.2))]),(3.15,[(np.float64(-2631.4),np.float64(-997.2)),(np.float64(-2634.4),np.float64(-1001.0)),(np.float64(-2637.4),np.float64(-1004.8)),(np.float64(-2639.6),np.float64(-1007.5)),(np.float64(-2642.9),np.float64(-1011.6)),(np.float64(-2646.2),np.float64(-1015.7)),(np.float64(-2649.6),np.float64(-1019.8))]),(3.15,[(np.float64(-2649.6),np.float64(-1019.8)),(np.float64(-2652.9),np.float64(-1023.8)),(np.float64(-2656.2),np.float64(-1027.9)),(np.float64(-2659.5),np.float64(-1032.0)),(np.float64(-2662.9),np.float64(-1036.1)),(np.float64(-2666.2),np.float64(-1040.2)),(np.float64(-2667.2),np.float64(-1041.5))]),(3.15,[(np.float64(-2667.2),np.float64(-1041.5)),(np.float64(-2667.9),np.float64(-1042.8)),(np.float64(-2668.3),np.float64(-1044.2)),(np.float64(-2668.5),np.float64(-1045.7)),(np.float64(-2668.5),np.float64(-1047.0)),(np.float64(-2668.0),np.float64(-1051.2)),(np.float64(-2667.4),np.float64(-1055.3))]),(3.15,[(np.float64(-2554.8),np.float64(-911.1)),(np.float64(-2557.7),np.float64(-914.9)),(np.float64(-2560.6),np.float64(-918.6)),(np.float64(-2563.8),np.float64(-922.6)),(np.float64(-2567.0),np.float64(-926.7)),(np.float64(-2570.2),np.float64(-930.7)),(np.float64(-2573.4),np.float64(-934.8))]),(3.15,[(np.float64(-2573.4),np.float64(-934.8)),(np.float64(-2576.6),np.float64(-938.8)),(np.float64(-2579.8),np.float64(-942.9)),(np.float64(-2583.0),np.float64(-946.9)),(np.float64(-2586.2),np.float64(-950.9)),(np.float64(-2589.4),np.float64(-955.0)),(np.float64(-2593.1),np.float64(-959.2))]),(3.15,[(np.float64(-2593.1),np.float64(-959.2)),(np.float64(-2596.8),np.float64(-963.5)),(np.float64(-2600.4),np.float64(-967.7)),(np.float64(-2604.6),np.float64(-972.3)),(np.float64(-2608.7),np.float64(-976.9))])],[(3.05,[(np.float64(-2849.4),np.float64(-899.5)),(np.float64(-2856.0),np.float64(-898.4)),(np.float64(-2861.0),np.float64(-897.5))]),(3.05,[(np.float64(-2860.9),np.float64(-897.1)),(np.float64(-2863.7),np.float64(-896.7)),(np.float64(-2871.0),np.float64(-895.5)),(np.float64(-2876.6),np.float64(-894.5)),(np.float64(-2881.5),np.float64(-893.7)),(np.float64(-2886.3),np.float64(-892.9)),(np.float64(-2891.1),np.float64(-892.1))]),(3.05,[(np.float64(-2891.1),np.float64(-892.1)),(np.float64(-2896.4),np.float64(-891.2)),(np.float64(-2901.6),np.float64(-890.3)),(np.float64(-2906.1),np.float64(-889.6)),(np.float64(-2910.5),np.float64(-888.9)),(np.float64(-2914.9),np.float64(-888.1)),(np.float64(-2919.5),np.float64(-887.3))]),(3.05,[(np.float64(-2919.5),np.float64(-887.3)),(np.float64(-2924.1),np.float64(-886.5)),(np.float64(-2929.8),np.float64(-885.5)),(np.float64(-2935.4),np.float64(-884.5)),(np.float64(-2941.0),np.float64(-883.5)),(np.float64(-2945.2),np.float64(-882.8)),(np.float64(-2949.4),np.float64(-882.1))]),(3.05,[(np.float64(-2949.4),np.float64(-882.1)),(np.float64(-2953.6),np.float64(-881.4)),(np.float64(-2958.9),np.float64(-880.5)),(np.float64(-2964.1),np.float64(-879.6)),(np.float64(-2969.3),np.float64(-878.6)),(np.float64(-2969.9),np.float64(-878.5)),(np.float64(-2974.1),np.float64(-877.8))]),(3.05,[(np.float64(-2974.1),np.float64(-877.8)),(np.float64(-2978.2),np.float64(-877.1)),(np.float64(-2984.6),np.float64(-876.0)),(np.float64(-2987.6),np.float64(-875.5))]),(3.05,[(np.float64(-2809.8),np.float64(-906.0)),(np.float64(-2814.8),np.float64(-905.1)),(np.float64(-2819.7),np.float64(-904.3)),(np.float64(-2824.7),np.float64(-903.4)),(np.float64(-2829.6),np.float64(-902.6)),(np.float64(-2834.5),np.float64(-901.8)),(np.float64(-2839.5),np.float64(-900.9))]),(3.05,[(np.float64(-2839.5),np.float64(-900.9)),(np.float64(-2844.4),np.float64(-900.1)),(np.float64(-2849.4),np.float64(-899.3))])],[(3.05,[(np.float64(-2750.5),np.float64(-916.0)),(np.float64(-2755.5),np.float64(-915.2)),(np.float64(-2760.4),np.float64(-914.3)),(np.float64(-2765.4),np.float64(-913.5)),(np.float64(-2770.3),np.float64(-912.7)),(np.float64(-2775.2),np.float64(-911.8)),(np.float64(-2780.2),np.float64(-911.0))]),(3.05,[(np.float64(-2780.2),np.float64(-911.0)),(np.float64(-2785.1),np.float64(-910.1)),(np.float64(-2790.1),np.float64(-909.3)),(np.float64(-2795.0),np.float64(-908.5)),(np.float64(-2800.0),np.float64(-907.6)),(np.float64(-2804.9),np.float64(-906.8)),(np.float64(-2809.8),np.float64(-906.0))])],[(3.15,[(np.float64(-1537.2),np.float64(-24.0)),(np.float64(-1538.1),np.float64(-25.8)),(np.float64(-1538.9),np.float64(-27.6))]),(3.15,[(np.float64(-1540.8),np.float64(-32.1)),(np.float64(-1542.9),np.float64(-36.4)),(np.float64(-1545.4),np.float64(-41.4)),(np.float64(-1547.9),np.float64(-46.5)),(np.float64(-1550.4),np.float64(-51.5)),(np.float64(-1552.9),np.float64(-56.5)),(np.float64(-1555.1),np.float64(-61.1))]),(3.15,[(np.float64(-1480.7),np.float64(89.0)),(np.float64(-1482.8),np.float64(84.6)),(np.float64(-1485.0),np.float64(80.2)),(np.float64(-1487.1),np.float64(75.9)),(np.float64(-1489.3),np.float64(71.5)),(np.float64(-1491.4),np.float64(67.2)),(np.float64(-1493.6),np.float64(62.8))]),(3.15,[(np.float64(-1493.6),np.float64(62.8)),(np.float64(-1495.7),np.float64(58.4)),(np.float64(-1497.9),np.float64(54.1)),(np.float64(-1500.0),np.float64(49.7)),(np.float64(-1502.3),np.float64(45.2)),(np.float64(-1504.6),np.float64(40.6)),(np.float64(-1506.9),np.float64(36.1))]),(3.15,[(np.float64(-1506.9),np.float64(36.1)),(np.float64(-1509.2),np.float64(31.6)),(np.float64(-1511.5),np.float64(27.1)),(np.float64(-1513.8),np.float64(22.5)),(np.float64(-1516.1),np.float64(18.0)),(np.float64(-1518.4),np.float64(13.5)),(np.float64(-1520.7),np.float64(9.0))]),(3.15,[(np.float64(-1520.7),np.float64(9.0)),(np.float64(-1523.0),np.float64(4.4)),(np.float64(-1525.3),np.float64(-0.1)),(np.float64(-1527.4),np.float64(-4.4)),(np.float64(-1529.6),np.float64(-8.7)),(np.float64(-1531.7),np.float64(-13.0)),(np.float64(-1534.4),np.float64(-18.5))])],[(3.15,[(np.float64(-2046.0),np.float64(-553.1)),(np.float64(-2050.2),np.float64(-554.3)),(np.float64(-2054.3),np.float64(-555.5)),(np.float64(-2058.4),np.float64(-556.7))]),(3.15,[(np.float64(-1896.2),np.float64(-409.1)),(np.float64(-1898.7),np.float64(-413.4)),(np.float64(-1901.3),np.float64(-417.7)),(np.float64(-1903.9),np.float64(-422.0)),(np.float64(-1906.6),np.float64(-426.1)),(np.float64(-1909.3),np.float64(-430.2)),(np.float64(-1912.0),np.float64(-434.2))]),(3.15,[(np.float64(-1912.0),np.float64(-434.2)),(np.float64(-1914.7),np.float64(-438.3)),(np.float64(-1917.4),np.float64(-442.4)),(np.float64(-1920.0),np.float64(-446.5)),(np.float64(-1922.7),np.float64(-450.6)),(np.float64(-1925.4),np.float64(-454.8)),(np.float64(-1928.0),np.float64(-458.9))]),(3.15,[(np.float64(-1928.0),np.float64(-458.9)),(np.float64(-1930.7),np.float64(-463.0)),(np.float64(-1933.8),np.float64(-467.3)),(np.float64(-1936.9),np.float64(-471.6)),(np.float64(-1938.1),np.float64(-473.2)),(np.float64(-1939.7),np.float64(-475.2)),(np.float64(-1942.9),np.float64(-479.0))]),(3.15,[(np.float64(-1942.9),np.float64(-479.0)),(np.float64(-1946.0),np.float64(-482.6)),(np.float64(-1949.7),np.float64(-486.5)),(np.float64(-1952.1),np.float64(-488.9)),(np.float64(-1954.4),np.float64(-491.0)),(np.float64(-1957.7),np.float64(-493.9)),(np.float64(-1962.4),np.float64(-497.9))]),(3.15,[(np.float64(-1962.4),np.float64(-497.9)),(np.float64(-1966.1),np.float64(-501.0)),(np.float64(-1969.8),np.float64(-504.1)),(np.float64(-1973.5),np.float64(-507.2)),(np.float64(-1977.2),np.float64(-510.3)),(np.float64(-1980.9),np.float64(-513.4)),(np.float64(-1984.6),np.float64(-516.5))]),(3.15,[(np.float64(-1984.6),np.float64(-516.5)),(np.float64(-1988.4),np.float64(-519.6)),(np.float64(-1992.1),np.float64(-522.7)),(np.float64(-1995.8),np.float64(-525.8)),(np.float64(-1999.5),np.float64(-528.9)),(np.float64(-2003.2),np.float64(-532.0)),(np.float64(-2006.9),np.float64(-535.1))]),(3.15,[(np.float64(-2006.9),np.float64(-535.1)),(np.float64(-2009.9),np.float64(-537.4)),(np.float64(-2012.9),np.float64(-539.6)),(np.float64(-2013.1),np.float64(-539.8)),(np.float64(-2016.9),np.float64(-542.2)),(np.float64(-2018.8),np.float64(-543.3)),(np.float64(-2021.3),np.float64(-544.6))]),(3.15,[(np.float64(-2021.3),np.float64(-544.6)),(np.float64(-2023.9),np.float64(-545.7)),(np.float64(-2027.8),np.float64(-547.4)),(np.float64(-2031.8),np.float64(-549.0)),(np.float64(-2033.5),np.float64(-549.5)),(np.float64(-2036.3),np.float64(-550.5)),(np.float64(-2039.5),np.float64(-551.4))]),(3.15,[(np.float64(-2039.5),np.float64(-551.4)),(np.float64(-2046.0),np.float64(-553.2))])],[(3.15,[(np.float64(-1646.7),np.float64(-248.5)),(np.float64(-1647.9),np.float64(-250.2)),(np.float64(-1650.6),np.float64(-254.3)),(np.float64(-1654.5),np.float64(-259.4)),(np.float64(-1655.2),np.float64(-260.2)),(np.float64(-1656.5),np.float64(-261.8))]),(3.15,[(np.float64(-1658.0),np.float64(-263.3)),(np.float64(-1659.1),np.float64(-264.6)),(np.float64(-1660.0),np.float64(-265.7)),(np.float64(-1662.0),np.float64(-267.6)),(np.float64(-1663.3),np.float64(-269.0)),(np.float64(-1665.0),np.float64(-270.5)),(np.float64(-1667.3),np.float64(-272.5))]),(3.15,[(np.float64(-1667.3),np.float64(-272.5)),(np.float64(-1669.7),np.float64(-274.5)),(np.float64(-1672.9),np.float64(-276.8)),(np.float64(-1674.9),np.float64(-278.1)),(np.float64(-1677.2),np.float64(-279.5)),(np.float64(-1679.6),np.float64(-280.9)),(np.float64(-1682.2),np.float64(-282.2))]),(3.15,[(np.float64(-1682.2),np.float64(-282.2)),(np.float64(-1686.4),np.float64(-284.3)),(np.float64(-1691.0),np.float64(-286.3)),(np.float64(-1695.0),np.float64(-287.9)),(np.float64(-1697.8),np.float64(-289.0)),(np.float64(-1701.8),np.float64(-290.3)),(np.float64(-1704.7),np.float64(-291.2))]),(3.15,[(np.float64(-1704.7),np.float64(-291.2)),(np.float64(-1709.3),np.float64(-292.3)),(np.float64(-1714.4),np.float64(-293.6)),(np.float64(-1716.4),np.float64(-294.1)),(np.float64(-1721.1),np.float64(-295.3)),(np.float64(-1725.9),np.float64(-296.4)),(np.float64(-1730.7),np.float64(-297.5))]),(3.15,[(np.float64(-1730.7),np.float64(-297.5)),(np.float64(-1735.5),np.float64(-298.7)),(np.float64(-1740.3),np.float64(-299.8)),(np.float64(-1745.0),np.float64(-300.9)),(np.float64(-1749.8),np.float64(-302.1)),(np.float64(-1754.6),np.float64(-303.2)),(np.float64(-1759.4),np.float64(-304.3))]),(3.15,[(np.float64(-1759.4),np.float64(-304.3)),(np.float64(-1764.3),np.float64(-305.5)),(np.float64(-1769.1),np.float64(-306.6)),(np.float64(-1774.0),np.float64(-307.8)),(np.float64(-1778.9),np.float64(-308.9)),(np.float64(-1783.8),np.float64(-310.1)),(np.float64(-1788.7),np.float64(-311.2))]),(3.15,[(np.float64(-1788.7),np.float64(-311.2)),(np.float64(-1793.5),np.float64(-312.4)),(np.float64(-1798.4),np.float64(-313.6)),(np.float64(-1803.3),np.float64(-314.7)),(np.float64(-1808.2),np.float64(-315.9)),(np.float64(-1813.1),np.float64(-317.0)),(np.float64(-1817.6),np.float64(-318.0))]),(3.15,[(np.float64(-1608.8),np.float64(-169.3)),(np.float64(-1610.9),np.float64(-173.8)),(np.float64(-1613.1),np.float64(-178.4)),(np.float64(-1615.2),np.float64(-182.9)),(np.float64(-1617.3),np.float64(-187.4)),(np.float64(-1619.4),np.float64(-191.9)),(np.float64(-1621.6),np.float64(-196.5))]),(3.15,[(np.float64(-1621.6),np.float64(-196.5)),(np.float64(-1623.7),np.float64(-201.0)),(np.float64(-1625.8),np.float64(-205.5)),(np.float64(-1628.0),np.float64(-210.1)),(np.float64(-1630.1),np.float64(-214.6)),(np.float64(-1632.1),np.float64(-218.8)),(np.float64(-1634.1),np.float64(-222.9))]),(3.15,[(np.float64(-1634.1),np.float64(-222.9)),(np.float64(-1636.1),np.float64(-227.1)),(np.float64(-1638.1),np.float64(-231.3)),(np.float64(-1640.1),np.float64(-235.4)),(np.float64(-1642.1),np.float64(-239.6)),(np.float64(-1643.6),np.float64(-242.5)),(np.float64(-1645.1),np.float64(-245.4))]),(3.15,[(np.float64(-1645.1),np.float64(-245.4)),(np.float64(-1645.3),np.float64(-245.8))])],[(3.15,[(np.float64(-2058.4),np.float64(-556.9)),(np.float64(-2062.9),np.float64(-558.5)),(np.float64(-2067.5),np.float64(-560.1)),(np.float64(-2072.2),np.float64(-561.8)),(np.float64(-2076.9),np.float64(-563.5)),(np.float64(-2081.6),np.float64(-565.1)),(np.float64(-2086.1),np.float64(-566.9))]),(3.15,[(np.float64(-2086.1),np.float64(-566.9)),(np.float64(-2090.6),np.float64(-568.6)),(np.float64(-2095.1),np.float64(-570.4)),(np.float64(-2099.6),np.float64(-572.2)),(np.float64(-2104.1),np.float64(-573.9)),(np.float64(-2108.7),np.float64(-575.7)),(np.float64(-2113.3),np.float64(-577.6))]),(3.15,[(np.float64(-2113.3),np.float64(-577.6)),(np.float64(-2118.0),np.float64(-579.5)),(np.float64(-2122.7),np.float64(-581.4)),(np.float64(-2127.4),np.float64(-583.2)),(np.float64(-2132.1),np.float64(-585.1)),(np.float64(-2137.2),np.float64(-587.0)),(np.float64(-2142.4),np.float64(-588.9))]),(3.15,[(np.float64(-2142.4),np.float64(-588.9)),(np.float64(-2147.6),np.float64(-590.8)),(np.float64(-2152.3),np.float64(-592.1)),(np.float64(-2157.0),np.float64(-593.4)),(np.float64(-2161.8),np.float64(-594.7))]),(3.15,[(np.float64(-2161.8),np.float64(-594.7)),(np.float64(-2167.1),np.float64(-596.2)),(np.float64(-2172.5),np.float64(-597.6)),(np.float64(-2177.9),np.float64(-599.1)),(np.float64(-2183.3),np.float64(-600.5)),(np.float64(-2187.7),np.float64(-601.7)),(np.float64(-2192.2),np.float64(-602.9))]),(3.15,[(np.float64(-2192.2),np.float64(-602.9)),(np.float64(-2196.7),np.float64(-604.1)),(np.float64(-2201.2),np.float64(-605.2)),(np.float64(-2205.7),np.float64(-606.4)),(np.float64(-2210.7),np.float64(-607.8)),(np.float64(-2215.7),np.float64(-609.1)),(np.float64(-2220.7),np.float64(-610.5))]),(3.15,[(np.float64(-2220.7),np.float64(-610.5)),(np.float64(-2225.7),np.float64(-611.8)),(np.float64(-2230.8),np.float64(-613.2)),(np.float64(-2235.8),np.float64(-614.5)),(np.float64(-2240.8),np.float64(-615.9)),(np.float64(-2245.9),np.float64(-617.2)),(np.float64(-2250.9),np.float64(-618.5))]),(3.15,[(np.float64(-2250.9),np.float64(-618.5)),(np.float64(-2256.0),np.float64(-619.9)),(np.float64(-2261.1),np.float64(-621.2)),(np.float64(-2268.2),np.float64(-623.0)),(np.float64(-2274.0),np.float64(-624.8)),(np.float64(-2276.5),np.float64(-625.7)),(np.float64(-2279.6),np.float64(-627.1))]),(3.15,[(np.float64(-2279.6),np.float64(-627.1)),(np.float64(-2282.4),np.float64(-628.4)),(np.float64(-2286.0),np.float64(-630.4)),(np.float64(-2288.0),np.float64(-631.7)),(np.float64(-2288.4),np.float64(-632.0)),(np.float64(-2292.5),np.float64(-634.9)),(np.float64(-2296.6),np.float64(-637.7))])],[(3.15,[(np.float64(-2296.6),np.float64(-637.7)),(np.float64(-2300.2),np.float64(-640.2)),(np.float64(-2303.7),np.float64(-642.6)),(np.float64(-2307.6),np.float64(-645.3)),(np.float64(-2311.5),np.float64(-648.0)),(np.float64(-2315.4),np.float64(-650.8)),(np.float64(-2319.2),np.float64(-653.5))]),(3.15,[(np.float64(-2319.2),np.float64(-653.5)),(np.float64(-2323.1),np.float64(-656.2)),(np.float64(-2326.8),np.float64(-658.9)),(np.float64(-2330.4),np.float64(-661.7)),(np.float64(-2334.7),np.float64(-664.8)),(np.float64(-2339.1),np.float64(-667.9)),(np.float64(-2343.4),np.float64(-671.0))])],[(3.15,[(np.float64(-2343.4),np.float64(-671.0)),(np.float64(-2347.7),np.float64(-674.0)),(np.float64(-2352.0),np.float64(-677.1)),(np.float64(-2356.3),np.float64(-680.2)),(np.float64(-2359.1),np.float64(-682.0)),(np.float64(-2360.1),np.float64(-682.6)),(np.float64(-2361.2),np.float64(-683.1))]),(3.15,[(np.float64(-2361.2),np.float64(-683.1)),(np.float64(-2362.4),np.float64(-683.4)),(np.float64(-2365.9),np.float64(-683.9)),(np.float64(-2370.0),np.float64(-684.3))]),(3.15,[(np.float64(-2496.9),np.float64(-841.0)),(np.float64(-2500.4),np.float64(-845.3)),(np.float64(-2503.8),np.float64(-849.4)),(np.float64(-2507.3),np.float64(-853.5)),(np.float64(-2510.7),np.float64(-857.7)),(np.float64(-2514.1),np.float64(-861.8)),(np.float64(-2517.5),np.float64(-865.9))]),(3.15,[(np.float64(-2517.5),np.float64(-865.9)),(np.float64(-2520.7),np.float64(-869.7)),(np.float64(-2523.9),np.float64(-873.5)),(np.float64(-2527.1),np.float64(-877.3)),(np.float64(-2530.2),np.float64(-881.1)),(np.float64(-2533.4),np.float64(-884.8)),(np.float64(-2536.6),np.float64(-888.6))]),(3.15,[(np.float64(-2536.6),np.float64(-888.6)),(np.float64(-2539.8),np.float64(-892.4)),(np.float64(-2542.9),np.float64(-896.2)),(np.float64(-2546.1),np.float64(-900.0)),(np.float64(-2549.0),np.float64(-903.7)),(np.float64(-2551.9),np.float64(-907.4)),(np.float64(-2554.8),np.float64(-911.1))]),(3.15,[(np.float64(-2368.6),np.float64(-697.9)),(np.float64(-2373.4),np.float64(-698.4)),(np.float64(-2378.2),np.float64(-698.9)),(np.float64(-2382.4),np.float64(-700.8)),(np.float64(-2385.9),np.float64(-703.2)),(np.float64(-2387.8),np.float64(-705.2)),(np.float64(-2388.8),np.float64(-706.3))]),(3.15,[(np.float64(-2388.8),np.float64(-706.3)),(np.float64(-2392.0),np.float64(-710.2)),(np.float64(-2395.3),np.float64(-714.1)),(np.float64(-2398.5),np.float64(-718.0)),(np.float64(-2401.4),np.float64(-721.6)),(np.float64(-2404.3),np.float64(-725.2)),(np.float64(-2407.2),np.float64(-728.9))]),(3.15,[(np.float64(-2407.2),np.float64(-728.9)),(np.float64(-2410.2),np.float64(-732.6)),(np.float64(-2413.2),np.float64(-736.4)),(np.float64(-2416.2),np.float64(-740.1)),(np.float64(-2419.2),np.float64(-743.8)),(np.float64(-2422.2),np.float64(-747.6)),(np.float64(-2425.2),np.float64(-751.3))]),(3.15,[(np.float64(-2425.2),np.float64(-751.3)),(np.float64(-2428.2),np.float64(-755.0)),(np.float64(-2431.2),np.float64(-758.8)),(np.float64(-2434.4),np.float64(-762.7)),(np.float64(-2437.6),np.float64(-766.7)),(np.float64(-2440.8),np.float64(-770.6)),(np.float64(-2444.0),np.float64(-774.5))]),(3.15,[(np.float64(-2444.0),np.float64(-774.5)),(np.float64(-2447.2),np.float64(-778.5)),(np.float64(-2450.3),np.float64(-782.4)),(np.float64(-2453.5),np.float64(-786.3)),(np.float64(-2456.7),np.float64(-790.3)),(np.float64(-2459.9),np.float64(-794.2)),(np.float64(-2463.1),np.float64(-798.1))]),(3.15,[(np.float64(-2463.1),np.float64(-798.1)),(np.float64(-2466.3),np.float64(-802.1)),(np.float64(-2469.5),np.float64(-806.1)),(np.float64(-2472.7),np.float64(-810.1)),(np.float64(-2475.9),np.float64(-814.1)),(np.float64(-2479.2),np.float64(-818.1)),(np.float64(-2482.4),np.float64(-822.1))]),(3.15,[(np.float64(-2482.4),np.float64(-822.1)),(np.float64(-2485.6),np.float64(-826.1)),(np.float64(-2488.8),np.float64(-830.1)),(np.float64(-2492.0),np.float64(-834.1)),(np.float64(-2494.7),np.float64(-837.4)),(np.float64(-2497.3),np.float64(-840.7))])],[(3.15,[(np.float64(-1817.6),np.float64(-318.0)),(np.float64(-1819.1),np.float64(-318.4)),(np.float64(-1823.0),np.float64(-319.4)),(np.float64(-1827.8),np.float64(-320.9)),(np.float64(-1830.2),np.float64(-321.8)),(np.float64(-1834.1),np.float64(-323.6)),(np.float64(-1836.4),np.float64(-324.7))]),(3.15,[(np.float64(-1836.4),np.float64(-324.7)),(np.float64(-1838.3),np.float64(-325.7)),(np.float64(-1840.4),np.float64(-327.0)),(np.float64(-1842.0),np.float64(-328.0)),(np.float64(-1843.3),np.float64(-329.0)),(np.float64(-1845.7),np.float64(-330.8)),(np.float64(-1847.4),np.float64(-332.2))]),(3.15,[(np.float64(-1847.4),np.float64(-332.2)),(np.float64(-1850.7),np.float64(-335.3)),(np.float64(-1854.0),np.float64(-338.4)),(np.float64(-1855.2),np.float64(-339.7)),(np.float64(-1857.2),np.float64(-342.0)),(np.float64(-1857.7),np.float64(-342.7)),(np.float64(-1860.9),np.float64(-347.6))]),(3.15,[(np.float64(-1860.9),np.float64(-347.6)),(np.float64(-1863.1),np.float64(-351.3)),(np.float64(-1866.3),np.float64(-356.7))]),(3.15,[(np.float64(-1866.4),np.float64(-356.6)),(np.float64(-1868.4),np.float64(-360.2)),(np.float64(-1870.4),np.float64(-363.8)),(np.float64(-1873.0),np.float64(-368.4)),(np.float64(-1875.6),np.float64(-373.0)),(np.float64(-1878.1),np.float64(-377.6)),(np.float64(-1880.7),np.float64(-382.2))]),(3.15,[(np.float64(-1880.7),np.float64(-382.2)),(np.float64(-1883.3),np.float64(-386.7)),(np.float64(-1885.8),np.float64(-391.3)),(np.float64(-1888.4),np.float64(-395.9)),(np.float64(-1891.0),np.float64(-400.5)),(np.float64(-1893.6),np.float64(-404.8)),(np.float64(-1896.2),np.float64(-409.1))])],[(3.15,[(np.float64(-1555.1),np.float64(-61.1)),(np.float64(-1557.4),np.float64(-65.7)),(np.float64(-1559.7),np.float64(-70.2)),(np.float64(-1561.9),np.float64(-74.8)),(np.float64(-1564.2),np.float64(-79.4)),(np.float64(-1566.5),np.float64(-83.9)),(np.float64(-1568.7),np.float64(-88.5))]),(3.15,[(np.float64(-1568.7),np.float64(-88.5)),(np.float64(-1571.0),np.float64(-93.1)),(np.float64(-1573.2),np.float64(-97.7)),(np.float64(-1575.5),np.float64(-102.2)),(np.float64(-1577.8),np.float64(-106.8)),(np.float64(-1580.0),np.float64(-111.2)),(np.float64(-1581.1),np.float64(-113.4))]),(3.15,[(np.float64(-1582.0),np.float64(-114.6)),(np.float64(-1584.4),np.float64(-119.5)),(np.float64(-1586.6),np.float64(-124.0)),(np.float64(-1588.9),np.float64(-128.6)),(np.float64(-1591.2),np.float64(-133.1)),(np.float64(-1593.4),np.float64(-137.6)),(np.float64(-1595.6),np.float64(-142.1))]),(3.15,[(np.float64(-1595.6),np.float64(-142.1)),(np.float64(-1597.9),np.float64(-146.6)),(np.float64(-1600.2),np.float64(-151.2)),(np.float64(-1602.4),np.float64(-155.7)),(np.float64(-1604.5),np.float64(-160.2)),(np.float64(-1606.7),np.float64(-164.8)),(np.float64(-1608.8),np.float64(-169.3))])]]
def ochre(M,DT,col,k):
    g0=ground(*W2(*OCHRE[k][0][1][0])); G=lambda x,z:P3(*W2(x,z),ground(*W2(x,z))+.035)
    for hw,L in OCHRE[k]:
        V=[]
        for i,p in enumerate(L): u=np.subtract(L[min(i+1,len(L)-1)],L[max(i-1,0)]); u=u/np.linalg.norm(u); V.append((-u[1],u[0]))
        for s in(-1,1):
            for (p,v),(q,w) in zip(zip(L,V),list(zip(L,V))[1:]): fan(M,[G(p[0]+v[0]*s*(hw-1.55),p[1]+v[1]*s*(hw-1.55)),G(p[0]+v[0]*s*(hw-.12),p[1]+v[1]*s*(hw-.12)),G(q[0]+w[0]*s*(hw-.12),q[1]+w[1]*s*(hw-.12)),G(q[0]+w[0]*s*(hw-1.55),q[1]+w[1]*s*(hw-1.55))],CONCRETE,(.42,.33,.16),g0,True)
D37=H(-2076.49,-1196.06,-2081.21,-1194.47); D39=sub(fr(-2037.09,-1212.06,-2081.21,-1194.47),47.5,0,52,0); LEN[D39]=4.5; D40=sub(fr(-2037.09,-1212.06,-2081.21,-1194.47),52,0,56.5,0); LEN[D40]=4.5
WPT=pt('E9E7E0',PLASTER)
HOUSES_={3635516:hz(D37,6.3,(4.5,9.0),(9.5,6.3),3.2,WPT,'1.0:.95:d 3.2:1.6:g 1.2:1.0:u 3.5:1.0:u',DKF,roof=DKT),3635503:hz(D39,6.2,(4.5,8.8),(9.5,6),3.2,RB,'.9:.9:d 2.9:1.6:g 1.2:1.0:u 3.2:1.0:u'),3635441:hz(D40,8.4,(6,12.6),(11.5,8.2),3.4,RB,'1.2:1.0:d 3.1:1.6:g 1.2:1.0:u 3.3:1.0:u 1.2:1.0:x 3.3:1.0:x'),
}
BUILD={3635478:church,3635488:fri,3635533:exing(0),3635557:vic,3635517:parish,3635588:parle,5872044:ogh,7451938:sco,7451932:scn,6730502:scz,7447088:dch,7447638:axa,3635329:dup,3635141:brd,3635274:heritage(0),3635250:heritage(1),3635339:d71,3635278:brw(0),3635269:brw(1),3635251:elg(0),3635229:elg(1),3635210:ndo,5872983:hen,5872038:d89,3635008:mon,
 3635817:huy,3635762:petcomfort,3635868:sta,277919:pumps,6407345:kvc,3635928:neo,3633665:chf,3634736:ver,5468308:pee,3634832:vwh,7048917:hui,3634154:hob,3634132:hob,6917411:dageraad(0),6917410:dageraad(1),6917409:dageraad(2),3634499:goy,3632988:jim,3633170:sph,3635041:spr,671710:sprcan,7783969:kas,7783968:kab,6683569:fre,7002573:jpt,3634678:wsc,3633327:mey,5871987:exe,4627487:sth,7784082:sth2,3635092:abr,5365485:hei,
 5871969:ind,3635869:hse,
 3635834:castle,3635903:farm,3635924:farmhut,7784186:farmshed,**HOUSES_}
_at=lambda f,*k:lambda *a:f(*a,*k)
SITES={**{-30-k:((OCHRE[k][0][1][len(OCHRE[k][0][1])//2]),_at(ochre,k)) for k in range(len(OCHRE))},-2:((-2085,-1236),monument),-3:((-2150,-1380),schoolyard),-4:((-2268,-1130),ironfence),-5:((-1772,-1235),_at(cemetery,0)),-6:((-1785,-1275),_at(cemetery,1)),-7:((-1850,-1385),_at(kvcyard,0)),-8:((-1833,-1470),_at(kvcyard,1)),-9:((-1838,-1895),castlepark),-10:((-2178,-1437),hofgate),-11:((-2840,-1766),mariachapel),-12:((-1757,-1794),forestchapel),-13:((-2418.7,-1540.8),bookcase),-14:((-2341,-1071),corner),-15:((-2005,-1332),chiro),-16:((-2786,-1425),yardpark),-17:((-2070,-1190),overhang),-18:((-2927,-178),track),-19:((-2925,-315),diamond),-20:((-2996,-285),courts)}
# ================= ground, green, parked cars around the pinned places
PAVED=[(BRW,4,18,-2.5,0),(ELG,0,22,-3,0),(NDO,0,10,-3,0),(HEN,0,10.3,-3,0),(D89,0,10.6,-3,0),(DUP,0,12.7,-3,0),(DCH,0,17.2,-3,0),(AXA,0,8.2,-3,0),(BRD,-1,12.5,-6,0),(CHF,-2,9,-6,0),(VER,0,11.8,-3,0),(PEE,-7,17,-5,0),(HOB,-1,14,-8,0),(HUY,-2,16,-12.6,0),(PET,-1,40,-6,0),(PET,10,40,0,14),(STA,-2,38,-9,0),(EXE,-2,16.5,-4,0),(MEY,-1,11,-5,0),(DGF,-6,15,-3,0),(JIM,-16,0,-4,48),(NEO,-1,14,-2,0),(HUI,-1,4.4,-6,0),(WSC,-1,12,-6,0),(SPR,-1,19,-8,0),(CEM,25.5,31,-2,13.5)]
NOCAR=[(F,s,-5,r_) for F,s,r_ in((BRW,10,12),(ELG,11,14),(NDO,5,9),(HEN,5,9),(D89,5,9),(DUP,6,10),(DCH,8,12),(AXA,4,8),(BRD,6,9),(CHF,4,10),(VER,6,9),(PEE,8,10),(HUY,7,11),(HOB,7,10),(DGF,4,14),(EXE,11,10),(MEY,5,10),(SPR,11,10),(GOY,7,9),(EXI,6,10),(MON,6,8),(HER,8,12),(HEI,11,10))]+[(SCO,9,-4,13),(SCO,34,-4,16),(SCO,56,-4,14),(JIM,0,25,12),(PET,14,8,9),(fr(-2095,-1238,-2093,-1238),0,0,24),(fr(-2341,-1071,-2339,-1071),0,0,10),(CEM,28,6,12),(fr(-2178,-1437,-2176,-1437),0,0,9),(fr(-2840,-1766,-2838,-1766),0,0,14)]
def _green():
    P=lambda F,s,t,r_:(*pos(F,s,t),r_); W_=lambda s,t:(-3120+s,-130-t)
    hedges=[(*pos(CEM,-.4,13.9),*pos(CEM,24.4,13.9),1.45,.7),(*pos(CEM,31.8,13.9),*pos(CEM,57.4,13.9),1.45,.7),(*W_(70,155),*W_(100,197),1.3,.9),(*W_(85,160),*W_(113,190),1.3,.9),(-2184,-1449,-2205,-1470,1.0,.7)]
    trees=[]
    lane=[(-2161,-1461),(-2078,-1623),(-2050,-1678),(-1965,-1844),(-1934,-1905)]
    for a,b in zip(lane,lane[1:]):                                       # limes on both sides of the Hofdreef
        L=math.dist(a,b); u=((b[0]-a[0])/L,(b[1]-a[1])/L)
        for i in range(int(L/11)): trees+=[(a[0]+u[0]*(5+i*11)-u[1]*k*4.2,a[1]+u[1]*(5+i*11)+u[0]*k*4.2,13+((i*7+k)%5)*.6,3.2,0) for k in(-1,1)]
    trees+=[(-2845.5,-1769.5,11,3.5,0),(-2840.5,-1775.5,15,4.6,0),(-2834.6,-1767.4,7,2.2,0),(-2796,-1412,13,4.2,0),(-2774,-1410,12,4.0,0),(-2797,-1440,14,4.4,0),(-2773,-1445,12,3.8,0)]+[(-1764.6,-1790.5,14,3.5,0),(-1749.5,-1800,15,3.6,0),(-1763,-1803,14,3.4,0)]
    clears=[P(F,s,t,r_) for F,s,t,r_ in((PEG,17.5,8,7),(BRW,10,-3,5),(ELG,5,-3,5),(ELG,16,-3,5),(NDO,5,-3,4),(HEN,5,-3,4),(D89,5,-3,4),(DUP,6,-3,5),(DCH,4,-3,4),(DCH,13,-3,4),(AXA,4,-3,3.5),(BRD,6,-2.5,4),(CHF,4,-3.5,6),(VER,6,-3,5),(PEE,8,-3,6),(HUY,3,-6,5.5),(HUY,10,-6,5.5),(PET,3,-4,5),(PET,14,8,6),(PET,22,2,5),(STA,6,-10,8),(STA,18,-10,8),(STA,30,-7,8),(HOB,3,-4,4),(HOB,10,-4,4),(HUI,3,-3,4),(HUI,14,-5,5),(DGF,0,-3,4),(DGF,9,-3,5),(EXE,12,-4,5),(MEY,5,-4,5),(SPR,10,-4,6),(GOY,6,-4,5),(MON,6,-3,4),(MON,-3,6,3),(HER,8,-6,5),(ABR,4,-3,5),(HEI,11,-4,5),(FRE,6,-5,7),(FRE,16,-5,7),(JPT,6,-4,7),(WSC,6,-3,6),(STH,2,-4,5),(NEO,7,-2,4))]
    clears+=[P(SCO,s,-3,5) for s in range(-24,70,8)]+[P(SCO,s,6,8) for s in(4,14)]+[P(CEM,s,t,6.5) for s in range(3,58,9) for t in range(17,106,9)]+[P(CEM,28,6,6)]
    B=fr(-1900,-1330,-1780,-1330); clears+=[P(B,s,t,7) for s in range(6,108,10) for t in range(24,92,10)]+[P(B,s,t,7) for s in range(28,122,10) for t in range(112,176,10)]
    clears+=[(*W_(156.5+73*i/7+x,77-58*i/7+y),9) for i in range(8) for x,y in((0,0),(22,28),(-22,-28),(11,14),(-11,-14))]+[(*W_(156.5+34*math.cos(q),77+34*math.sin(q)),8) for q in np.linspace(.9,4.0,7)]+[(*W_(229.5+34*math.cos(q),19+34*math.sin(q)),8) for q in np.linspace(-2.2,.9,7)]+[(*W_(s,t),9) for s in range(165,230,12) for t in range(170,240,12)]+[(*W_(s,t),7) for s,t in((108,146),(116,157),(125,170),(121,136),(130,147),(141,162))]
    clears+=[(-2840,-1762,3.0),(-2840,-1767.5,2.6),(-1757,-1794.5,4.5),(-1760,-1788,3),(-2786,-1425,6),(-2786,-1418,4),(-2418.5,-1541,2),(-2095,-1238,9),(-2085,-1235,8),(-2005,-1331,10),(-1838,-1902,11),(-1838,-1960,14),(-1838,-1921,20),(-1820,-1921,10),(-1856,-1921,10),(-2178,-1438,5)]+[(-1748+i*8,-1950+j*9,6) for i in range(5) for j in range(2)]
    for pts,_,k in PATHS:                                                # nothing grows on the paths
        if k!='verge': clears+=[(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,2.7) for p,q in zip(pts,pts[1:]) for n in(max(1,round(math.dist(p,q)/3)),) for i in range(n+1)]
    return hedges,[t for t in trees if t[2]],[tuple(map(float,q)) for q in clears]
NOPITCH=[(-2444,-988),(-2441,-1006)]                                     # archery targets behind the café, not playing fields
PATHS=[([(-2850.5,-1763.2),(-2832.5,-1760.8)],4.4,'verge'),([(-2846.5,-1768.2),(-2835.2,-1766.0)],5.2,'verge'),([(-2846,-1772.5),(-2836,-1771.2)],4.6,'verge'),([(-2842.5,-1776.4),(-2836.6,-1776.6)],4.4,'verge'),([(-2178,-1437),(-2161,-1461),(-2078,-1623),(-2050,-1678),(-1965,-1844),(-1934,-1905),(-1903,-1971),(-1884,-1976),(-1852,-1964),(-1841,-1942),(-1802,-1943),(-1766,-1947)],3.2,'track'),([(-1965,-1844),(-1809,-1794),(-1770,-1790),(-1714,-1769)],2.4,'track'),([(-1757,-1791.5),(-1758,-1785.5)],1.8,'track'),([(-1841,-1942),(-1829,-1934)],2.6,'track'),([pos(CEM,28,-3),pos(CEM,28,74)],3.6,'road'),([pos(CEM,28,29.5),pos(CEM,2,29.5)],2.2,'track'),([pos(CEM,28,80),pos(CEM,54,80)],2.4,'track')]
GREEN=_green()
SLABS=['Ter Laken']                                                      # concrete over (nearly) the whole length
WIRED=['Ter Laken','Groenstraat','Heivelden','Hoekstraat','Ijzerenweg','Kleine steenweg','Kloosterveldstraat','Lichtelei','Mechelbaan','Pleinstraat','Oude Aarschotsebaan','Abeelstraat']
CENTRE=['Dorpsstraat','Heistseweg','Ijzerenweg','Mechelbaan','Kleine steenweg','Westmeerbeeksteenweg']
SECOND=['Heistseweg','Westmeerbeeksteenweg']
_p=lambda name,F,s,kind,t=2.0:dict(name=name,**dict(zip('xz',(round(v,1) for v in pos(F,s,t)))),kind=kind)
PLACES=[_p('Apotheek Hendriks',HEN,5,'pharmacy'),_p('Apotheek Peeters',PEE,7,'pharmacy'),_p('Beenhouwerij Meys',MEY,5,'shop'),_p('Exellent',EXE,12,'shop'),_p('Jims',JIM,3,'sports_centre',25),_p('Goyvaerts',GOY,7,'shop'),_p('Brasserie Hof Ter Laken',FAR,24,'restaurant',10),_p('Abracadabra',ABR,3,'shop'),_p('Het Sterren Huis',STH,2,'shop'),_p('De Parlé',PAR,8,'restaurant') ,_p('Huys10',HUY,7,'restaurant'),_p('Station St. Salvador',STA,20,'fuel',-2),_p('Oud Gemeentehuis',OGH,9,'townhall'),dict(name='KVC Booischot',x=-1833.0,z=-1424.0,kind='sports_centre'),dict(name='Begraafplaats Booischot',**dict(zip('xz',pos(CEM,28,14))),kind='cemetery'),_p('NEO',NEO,8,'shop'),_p('Frituur Monty',MON,10,'fast_food',0),_p('Broodhuisje',BRD,3,'shop'),_p('Elganto',ELG,7,'shop'),_p('New Doaba',NDO,5,'shop'),dict(name='Chiro Booischot',x=-2005.0,z=-1331.0,kind='place'),_p('Heritage',HER,6,'shop'),dict(name="Café 't Vermaak",**dict(zip('xz',pos(VER,10,1))),kind='pub'),dict(name='Oogartsenpraktijk HOB',**dict(zip('xz',pos(HOB,6,1))),kind='doctors'),dict(name='J Peeters Transport',**dict(zip('xz',pos(JPT,8,1))),kind='shop')]
PLACES=[p for p in PLACES if p]
_m=lambda F,s,t=2.0,**k:dict(x=round(pos(F,s,t)[0],1),z=round(pos(F,s,t)[1],1),**k)
MOVED={'Brouwershuis':_m(BRW,8),'De Chef':_m(CHF,3.7),'Huisarts & Co':_m(HUI,5.6,1),'Dageraad':_m(DGF,8),'Petcomfort':_m(PET,14,13),'Sporthal De Lichten':_m(SPH,2.3,-7),"Kinderdagverblijf 't Heiveldje":_m(HEI,11),'Spar':_m(SPR,10.8),'Hof Ter Laken':_m(CAS,10.8,15),'GO! Freinetschool Triangel Booischot':_m(FRE,11.5),'Wijkschool Booischot':_m(WSC,6),'Vrije Basisschool Booischot':_m(SCO,8.7,1),'Eetcafe Victoria':_m(VIC,10.8,1),'Parochiezaal Booischot':_m(PZ,4),'Feestzaal De Kasteelhoeve':_m(KAS,20.5,0)}
MOVED={k:v for k,v in MOVED.items() if v}
GONE=('Ons Genoegen','Fruitmarkt Cools','ING','Belfius','Sint Salvator')    # closed, moved or listed above under the name of today

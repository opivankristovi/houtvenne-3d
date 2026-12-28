"""Westmeerbeek: everything set by hand. Names and coordinates (x east, z south of the church of Houtvenne, in metres) as in hand/README.md."""
START=(1826,-2111)                                                      # Netestraat at the church square
GONE=('Fietscenter Luc',)                                               # the vending machine of the bicycle shop, already on the map as the shop itself
# waypoints; the shortest way over the streets is filled in
RIDES=[('dorp','Round the village',[(1826,-2111),(1834,-2092),(1846,-2085),(1945,-2140),(2062,-2220),(2025,-2312),(1800,-2285),(1806,-2208),(1650,-2170),(1505,-2130),(1505,-1962),(1664,-1995),(1800,-2064),(1826,-2111)]),
 ('heide','Heath and cemetery',[(1826,-2111),(1834,-2092),(1846,-2085),(1945,-2140),(2062,-2220),(2292,-2347),(2355,-2225),(2390,-2137),(2133,-2052),(2045,-2208),(1945,-2140),(1846,-2085),(1834,-2092),(1826,-2111)]),
 ('spoor','The old railway',[(1067,-1628),(1092,-1962),(1160,-1962),(1158,-2168),(1144,-2400),(1146,-2524)]),
 ('zuid','Lanes of the south',[(1826,-2111),(1800,-2064),(1864,-1850),(1868,-1746),(2000,-1613),(2240,-1362),(2570,-1386),(2500,-1500),(2330,-1650),(2295,-1822),(2133,-2052),(2045,-2208),(1945,-2140),(1846,-2085),(1834,-2092),(1826,-2111)])]
PIGEONS=16
# hidden places: id: (x, z, radius or 0, name, sentence, clue)
SECRET={
 'ruin':(1860,-2158,0,'The ruin of the old church','Walls of the fifteenth-century church, open to the sky.','Behind the tower stands a church without a roof.'),
 'motte':(1996,-2465,60,'The castle mound','A hill that people raised long ago for a wooden castle.','Follow the Dreef to its end. Someone built a hill in the wood.'),
 'antonius':(2281.3,-1828.5,0,'The chapel of Saint Anthony','A tiny chapel where three roads meet.','Look where Groenstraat, Goorstraat and Jozef Michielsstraat meet.'),
 'grotto':(1049.7,-1622.1,0,'The Lourdes grotto','Candles and flowers between rough stones.','Ride past the last house of the Plantsoenenstraat and look under the trees.'),
 'bridge':(1134.4,-2543.5,0,'The iron bridge','Here the cycle route crosses the Grote Nete.','North of the fishing pond, iron carries you over the river.'),
 'manneke':(1978.1,-2177.6,0,'The little bronze boy','Westmeerbeek has a Manneke Pis of its own.','Brussels has a famous one. Look for his little brother on the Hoogzand.'),
 'gate':(2438,-2442,0,'The gate of the castle','Behind the trees lies the white castle Ter Borght.','Stone posts on the Heide mark the way to white walls.')}
TEXT={
 'Sint-Michielskerk':('The parish church from 1939, with the ruin of its predecessor behind it.',),
 'Kasteel Ter Borght of Nieuw Hof':('A white castle in its own wood, only half visible from the road.','Castle Ter Borght'),
 'Motte':('A mound that once carried a castle.','The castle mound'),
 'GC IJzermael':('The community centre, for parties, plays and meetings.','Community centre IJzermael'),
 'De Schatkist':('The village school, with round openings in an ochre wall.','School De Schatkist'),
 'Gemeentelijk skatepark Kangieter':('Ramps and rails beside the old railway.','Skatepark Kangieter'),
 'Visclub De Poër':('A long quiet pond for anglers.','Fishing club De Poër'),
 'Zwarte Duivels Westmeerbeek':('The football club in the Beekstraat.',),
 'Politie Zuiderkempen':('The police station on the Hoogzand.','Police station'),
 'dr.Spaepen':('The doctor, in a long white farmhouse.','The doctor’s practice'),
 'Apotheek Vermunicht':('The pharmacy at the crossroads.',),
 'Bakkerij Destabelle':('The bakery on the Hoogzand.',),
 'Vanalles en Nogwat':('A little of everything, right opposite the church square.',),
 'Den Hopperd':('A pub on the way to the river.',),
 'Verdi\'s Café':('A café with a terrace at the crossroads.',),
 'Koffiebranderij Van Goeden Huize':('Coffee, roasted in the village.',),
 'CADO':('Day care, set back from the street.','Day care centre'),
 'Dierenkliniek De Ark':('The vet on the business park.','Animal clinic De Ark')}

# ================= buildings. Frames as in streetfronts.py: s from left to right along the street front, t into the building, z above the ground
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
CHU=fr(1822.4,-2132.95,1844.2,-2134.2)                      # s eastwards along the south front, t northwards
def church(g,M0,DT,g0,zb,col):
    """Sint-Michielskerk, 1939: brown brick, steep nave with aisles, portal block to the square, square tower with a needle spire, five-sided choir"""
    M=Fine(M0,1.0,1.5); at=frame(*CHU); BR=hb('8A6A53'); PL=hb('5C4A40'); CP=(STONE,(.36,.37,.35)); SL=(SLATE,(.225,.225,.215)); SD=(SLATE,(.090,.095,.105)); GUT=(PAINT,(.20,.21,.22)); P=lambda s,t,z:P3(*at(s,t),g0+z)
    walls,fin,low=mason(M,DT,at,g0,zb,BR,PL,CP); sl=lambda *p,m=SL:fan(M,[P(*q) for q in p],*m,g0,True); sm=lambda us,z=2.65,h=.9,wd=.55:[(u,wd,z,z+h,{}) for u in us]; tri3=lambda c,d=.8:(c-d,c,c+d)
    cx=10.6; hw=6.9; ez=8.8; rz=15.9; T=30.5; k=(rz-ez)/hw
    # aisles
    walls([(0,0),(3.7,0),(3.7,28),(0,28)],{None:3.9,0:[(0,3.9),(1,6.55)],2:[(0,6.55),(1,3.9)]},{0:[(1.5,1.4,.5,3.0,dict(kind='door',color=(.018,.018,.02),rise=1.0))],3:[x for i in range(4) for x in sm(tri3(28-(2.25+4.5*i)),2.55)]},skip=(1,))
    walls([(17.5,0),(21.8,0),(21.8,25.2),(17.5,25.2)],{None:3.9,0:[(0,6.55),(1,3.9)]},{1:[x for i in range(5) for x in sm(tri3(2.25+4.5*i),2.55)]},skip=(2,3))
    sl((-.35,-.1,3.68),(-.35,28,3.68),(3.72,28,6.6),(3.72,-.1,6.6)); sl((22.15,-.1,3.68),(22.15,25.3,3.68),(17.48,25.3,6.6),(17.48,-.1,6.6))
    for s,a,b in((-.40,-.1,22.4),(22.2,-.1,25.2)): bar(M,at(s,a),at(s,b),g0+3.50,g0+3.50,.16,.18,*GUT,g0)
    for i in range(6): fin(.3+4.45*i,-.55,3.72,3.3 if i else 3.6,8.0); i<6 and fin(.3+4.45*i,22.35,17.48,3.3 if i else 3.6,8.0)
    for i in range(3): prism(M,DT,rect(at,.4-.12*(2-i),2.6+.12*(2-i),-1.35+.32*i,.02),zb,g0+.16*(i+1),*CP,g0)
    # nave
    gb=[(0,ez),(.5,rz),(1,ez)]; clw=[(2.25+4.5*i+d,.75,6.95,8.62,{}) for i in range(5) for d in(-1.05,0,1.05)]+[(24.4,.75,6.95,8.62,{}),(26.4,.75,6.95,8.62,{})]
    walls([(3.7,0),(17.5,0),(17.5,T),(3.7,T)],{None:ez,0:gb,2:gb},{0:[(hw+d,.85,8.3,10.9+(.5 if d==0 else 0),{}) for d in(-1.5,0,1.5)],1:clw[:15],3:[(T-u,wd,a,b,o) for u,wd,a,b,o in clw]},base=-.3)
    for s,o in((3.7,-1),(17.5,1)): sl((s+o*.38,.25,ez-.38*k),(s+o*.38,T+.2,ez-.38*k),(cx,T+.2,rz),(cx,.25,rz)); bar(M,at(s+o*.42,.2),at(s+o*.42,T),g0+ez-.62,g0+ez-.62,.16,.18,*GUT,g0)
    bar(M,at(cx,.25),at(cx,T+.2),g0+rz-.03,g0+rz-.03,.26,.12,PAINT,(.16,.165,.17),g0)
    for t in(.05,): [bar(M,at(s,t),at(cx,t),g0+ez+.05,g0+rz+.28,.52,.16,*CP,g0) for s in(3.45,17.75)]; [prism(M,DT,rect(at,s-.35,s+.35,-.25,.35),g0+ez-.6,g0+ez+.35,*CP,g0) for s in(3.6,17.6)]
    post(M,at(cx,.05),g0+rz+.2,g0+rz+1.7,.13,*CP,g0); bar(M,at(cx-.42,.05),at(cx+.42,.05),g0+rz+1.15,g0+rz+1.15,.13,.13,*CP,g0); R,Q,N=face(M,at(3.7,0),at(17.5,0),g0); R(1.2,12.6,7.75,7.92,*CP,.05)
    # portal block with the main door
    b0=-3.55; walls([(5,b0),(17,b0),(17,0),(5,0)],{None:5.65,1:[(0,5.65),(1,6.9)],3:[(0,6.9),(1,5.65)]},{0:sm((1.1,1.9,2.7,9.3,10.1,10.9),2.5,.85)+[(6,3.0,.62,5.05,dict(kind='door',color=(.045,.032,.026),rise=2.0,depth=.75))],3:sm((1.0,1.8,2.6),2.5,.85),1:sm((1.0,1.8,2.6),2.5,.85)},skip=(2,))
    sl((4.8,b0-.25,5.60),(17.2,b0-.25,5.60),(17.2,.02,7.0),(4.8,.02,7.0)); bar(M,at(4.8,b0-.28),at(17.2,b0-.28),g0+5.42,g0+5.42,.14,.2,*CP,g0); R,Q,N=face(M,at(5,b0),at(17,b0),g0)
    for i in range(10):                                                              # stone round the door
        f=lambda i,q:(6+(1.5+q)*(i/5-1),3.05+(2.0+q)*(1-abs(i/5-1)**1.6)); fan(M,[Q(*p,.05) for p in(f(i,0),f(i+1,0),f(i+1,.28),f(i,.28))][::-1],*CP,g0,True)
    for u in(4.36,7.64): R(u-.14,u+.14,.62,3.05,*CP,.05)
    R(5.985,6.015,.62,2.75,PAINT,(.01,.01,.01),-.70); R(4.6,7.4,2.75,2.86,PAINT,(.02,.018,.016),-.70); fan(M,[Q(6+1.32*(i/6-1),2.95+1.75*(1-abs(i/6-1)**1.6),-.71) for i in range(12,-1,-1)],LEADED,(.3,.4,.05),g0)
    for i in range(4): prism(M,DT,rect(at,8.6-.34*(3-i),13.4+.34*(3-i),b0-1.75+.36*i,b0+.02),zb,g0+.155*(i+1),*CP,g0)
    a=at(4.96,-.5); R3=face(M,at(5,0),at(5,b0),g0)[0]; R3(1.9-.95,1.9+.95,1.15,2.2,PAINT,(.05,.05,.055),.04); R3(1.9-.88,1.9+.88,1.22,2.13,PAINT,(.70,.70,.68),.05)
    [(stone(M,at,s-.45,s+.45,b0-2.6,b0-2.0,.5,g0,WOOD,(.20,.19,.17)),bush(DT,at,s,b0-2.3,.4,.42,.55,(.06,.12,.03),g0,int(s))) for s in(7.2,14.8)]
    # choir with five sides
    ch=[(5.7,T),(15.9,T),(15.9,33.4),(13.0,36.4),(8.6,36.4),(5.7,33.5)]; L=lambda i:math.dist(ch[i],ch[(i+1)%6]); walls(ch,8.6,{i:[(L(i)/2+d,.62,6.3,7.9,{}) for d in(-1.05,0,1.05)] for i in(2,3,4)},skip=(0,)); e=[(5.4,T),(16.2,T),(16.2,33.5),(13.15,36.75),(8.45,36.75),(5.4,33.6)]; roofto(M,at,e,8.55,[(10.8,T,13.7),(10.8,32.3,13.7)],*SL,g0)
    for a,b in zip(e[1:],e[2:]+e[:1]): bar(M,at(*a),at(*b),g0+8.3,g0+8.3,.14,.24,*GUT,g0)
    # low annexes
    low((-3.1,.05,22.5,28),3.95,[(-1.5,24.2,5.1),(-1.5,26.3,5.1)],{})
    low((-.7,5.7,28,33.5),3.95,[(1.6,30.75,5.3),(3.4,30.75,5.3)],{3:[(2.75,1.2,.3,2.5,dict(kind='door',color=(.02,.02,.022),rise=.8))]+sm((.55,1.3,4.2,4.95),2.75,.8,.5),2:sm((2.4,3.2,4.0),2.6,.8,.5)}); prism(M,DT,rect(at,-1.9,-.7,29.7,31.9),zb,g0+.28,*CP,g0)
    low((15.9,22.0,30.1,34.0),4.0,[(18.2,32.05,5.3),(19.8,32.05,5.3)],{0:sm((1.1,2.0,2.9,3.8,4.7),2.65,.85),2:sm((1.1,2.0,2.9,3.8,4.7),2.65,.85)})
    # tower
    a0,a1,b0,b1=17.5,22.4,25.2,30.1; TW=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]; H=18.2; lv=[(2.45+d,1.1,14.4,17.0,dict(kind='louv',color=(.10,.10,.10),rise=.95,depth=.3)) for d in(-.85,.85)]
    walls(TW,H,{0:lv+[(2.45,.28,9.6,11.0,{})],1:lv,2:lv,3:lv})
    for i in range(4):
        f=face(M,at(*TW[i]),at(*TW[(i+1)%4]),g0)[0]; [f(-o,4.9+o,z,z+h,*CP,o) for z,h,o in((13.9,.14,.05),(17.75,.45,.16),(18.2,.18,.28))]
    prism(M,DT,rect(at,a0-.28,a1+.28,b0-.28,b1+.28),g0+18.2,g0+18.38,*CP,g0,under=True); cs,ct=(a0+a1)/2,(b0+b1)/2
    def ring(h,z,sq):
        o=[]
        for i in range(8):
            a=math.pi/8+i*math.pi/4; c_,s_=math.cos(a),math.sin(a); r8=h/math.cos(math.pi/8); S=(np.sign(c_)*h*(1 if abs(c_)>.5 else .5),np.sign(s_)*h*(1 if abs(s_)>.5 else .5)); o.append(P(cs+S[0]*sq+r8*c_*(1-sq),ct+S[1]*sq+r8*s_*(1-sq),z))
        return o
    lv=[ring(2.62,18.36,1),ring(1.95,19.6,.6),ring(1.45,21.6,.12),ring(1.0,24.8,0),ring(.06,31.5,0)]
    for A,B in zip(lv,lv[1:]): [fan(M,[A[i],A[(i+1)%8],B[(i+1)%8],B[i]],*SD,g0,True) for i in range(8)]
    IRN=(PAINT,(.035,.035,.04)); post(M,at(cs,ct),g0+31.2,g0+33.7,.09,*IRN,g0); bar(M,at(cs-.5,ct),at(cs+.5,ct),g0+32.5,g0+32.5,.07,.08,*IRN,g0); bar(M,at(cs-.3,ct),at(cs+.3,ct),g0+33.7,g0+33.7,.05,.32,PAINT,(.40,.29,.08),g0)
    solid(col,g); return 1
def ruin(M0,DT,col):
    """what is left of the fifteenth-century church: roofless walls of brick on dark ironstone, pale corner stones, one tall window"""
    M=Fine(M0,1.0,1.4); g0=ground(*W2(1858,-2159)); BR=hb('8F6A56'); IR=(STONE,(.115,.080,.058)); PS=(STONE,(.50,.44,.34)); lot=lambda s,t:W2(s,-t)
    def ww(a,b,za,zb_,wins=(),th=.85,top=None,quo=1):
        """wall from a to b (seen from outside, left to right), thickness inwards"""
        A,B=W2(*a),W2(*b); L=math.dist(A,B); e=((B[0]-A[0])/L,(B[1]-A[1])/L); n=(-e[1],e[0]); q=lambda s,t:(A[0]+e[0]*s+n[0]*t,A[1]+e[1]*s+n[1]*t); T=top or [(0,za),(L,zb_)]
        o=[dict(s0=c-wd/2,s1=c+wd/2,z0=g0+z0,z1=g0+z1,kind='win',glass=LEADED,arch=2,rise=wd*.95,frame=(.05,.05,.055),depth=.35,bars=0) for c,wd,z0,z1 in wins]; y=g0-.5
        wall(M,DT,q(0,0),q(L,0),y,[(s,g0+z) for s,z in T],*BR,o,g0); wall(M,DT,q(L,th),q(0,th),y,[(L-s,g0+z) for s,z in T[::-1]],*BR,[dict(d,s0=L-d['s1'],s1=L-d['s0']) for d in o],g0)
        for s,t0,t1 in((0,th,0),(L,0,th)): z=g0+(T[0] if s==0 else T[-1])[1]; wall(M,DT,q(s,t0),q(s,t1),y,[(0,z),(th,z)],*BR,[],g0)
        for (s0,z0),(s1,z1) in zip(T,T[1:]): bar(M,q(s0,th/2),q(s1,th/2),g0+z0-.03,g0+z1-.03,th+.16,.13,*PS,g0)
        for s0,s1,sg in((0,L,0),(L,0,1)):
            R=face(M,q(s0,th*sg),q(s1,th*sg),g0)[0]; R(-.05,L+.05,-.5,1.25,*IR,.08); R(-.05,L+.05,1.25,1.40,*PS,.10)
            for k in range(int(min(T[0][1],T[-1][1])/.42)-3 if quo else 0): d=.5 if k%2 else .3; R(-.02,d,1.4+k*.42,1.8+k*.42,*PS,.03); R(L-d,L+.02,1.4+k*.42,1.8+k*.42,*PS,.03)
            for c,wd,a_,b_ in wins:
                c=L-c if sg else c
                for k in range(int((b_-a_-wd*.95)/.42)): d=.34 if k%2 else .2; R(c-wd/2-d,c-wd/2,a_+k*.42,a_+k*.42+.4,*PS,.04); R(c+wd/2,c+wd/2+d,a_+k*.42,a_+k*.42+.4,*PS,.04)
        solid(col,[q(0,0),q(L,0),q(L,th),q(0,th),q(0,0)])
    ww((1856,-2163.4),(1845.4,-2164.2),5.2,3.4,[(3.4,1.3,2.2,4.5)]); ww((1845.4,-2156.6),(1855.2,-2156.2),2.2,2.6,quo=0)                   # nave
    ww((1855.0,-2169.0),(1855.0,-2163.2),6.0,6.0,[(2.9,2.0,1.7,7.3)],top=[(0,5.6),(2.9,8.8),(5.8,5.6)]); ww((1861.4,-2169.0),(1855.0,-2169.0),5.6,5.6); ww((1861.4,-2163.4),(1861.4,-2169.0),5.0,5.6)     # north arm: gable with the tall window
    ww((1866.4,-2168.4),(1861.4,-2168.6),3.6,4.0); ww((1866.4,-2163.6),(1866.4,-2168.4),4.4,3.6)
    ww((1855.4,-2156.2),(1855.4,-2151.2),4.6,4.2); ww((1855.4,-2151.2),(1861.6,-2151.2),4.2,4.6,[(3.1,1.5,1.7,3.9)]); ww((1861.6,-2151.2),(1861.6,-2156.0),4.6,5.4)
    ww((1861.6,-2156.0),(1867.6,-2156.0),6.2,6.4,[(3,1.35,2.0,5.6)]); ww((1867.6,-2156.0),(1870.9,-2158.3),6.4,6.4,[(2,1.35,2.0,5.6)]); ww((1870.9,-2158.3),(1870.9,-2161.4),6.4,6.4,[(1.55,1.35,2.0,5.6)]); ww((1870.9,-2161.4),(1867.6,-2163.6),6.4,6.4,[(2,1.35,2.0,5.6)]); ww((1867.6,-2163.6),(1861.4,-2163.4),6.4,6.2,[(3,1.35,2.0,5.6)])
    for x,z,dx,dz in((1867.6,-2156,.25,1),(1870.9,-2158.3,1,.5),(1870.9,-2161.4,1,-.5),(1867.6,-2163.6,.25,-1),(1855,-2169,-.7,-.7),(1861.4,-2169,.7,-.7),(1855.4,-2151.2,-.7,.7),(1861.6,-2151.2,.7,.7)):
        l=math.hypot(dx,dz); dx,dz=dx/l,dz/l; f=lambda u,v:W2(x+dx*u-dz*v,z+dz*u+dx*v)
        for a,z0,z1,mt in((1.25,-.5,1.35,IR),(1.1,1.35,3.0,BR),(.7,3.0,4.6,BR)): q=orient(Polygon([f(-.2,-.36),f(a,-.36),f(a,.36),f(-.2,.36)])); prism(M,DT,q,g0+z0,g0+z1,*mt,g0,PS); z1>1.4 and prism(M,DT,q.buffer(.05,join_style=2),g0+z1,g0+z1+.12,*PS,g0,under=True); solid(col,q)
    at=frame(*fr(1846.4,-2154.6,1854.6,-2154.4)); RB=hb('8B4F3E'); prism(M,DT,rect(at,0,8.2,0,.35),g0-.4,g0+.85,*RB,g0,PS); solid(col,rect(at,0,8.2,0,.35)); [prism(M,DT,rect(at,-2.2,0,-.25*i,1.6),g0-.4,g0+.8-.13*i,*PS,g0) for i in range(6)]; rail(M,[(0,.18),(8.2,.18)],at,1.9,g0,tint=(.05,.05,.055),mids=(.6,.8))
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
CEU=fr(1845.47,-2132.61,1846.94,-2127.95)
def _ceu(M,DT,at,g0,R,Q,col):
    BR=hb('7D4B3B'); CP=(STONE,(.21,.225,.23)); sgable(M,DT,at,g0,4.89,4.05,7.0,5,BR,CP); R(0,4.89,3.9,4.05,*PLS,.10); p=at(2.445,.12); post(M,p,g0+7.1,g0+7.42,.28,*PLS,g0); post(M,p,g0+7.42,g0+7.72,.24,*PLS,g0); R(2.05,2.84,5.0,5.6,*PLS,.09)
    for a,z in((1.1,4.6),(3.8,4.6),(1.75,5.8),(3.15,5.8)): R(a-.025,a+.025,z-.28,z+.28,PAINT,(.035,.03,.03),.09)
    for c in(.82,4.10): R(c-.42,c+.42,.85,1.0,*BSN,.05); R(c-.42,c+.42,2.03,2.2,*BSN,.05); [R(a,a+.1,1.0,2.03,*BSN,.04) for a in(c-.42,c+.32)]
    R(1.75,1.92,0,2.45,*BSN,.05); R(3.0,3.17,0,2.45,*BSN,.05); R(1.75,3.17,2.45,2.65,*BSN,.05)
    for i in(0,1): prism(M,DT,rect(at,1.55,3.35,-.75+.35*i,0),g0-.2,g0+.17*(i+1),*BSN,g0)
    for s in(1.5,3.4): rail(M,[(s,-.7),(s,-.05)],at,.95,g0,tint=(.03,.033,.036))
    R(4.4,4.8,1.3,1.75,*pt('2F4A36'),.06)
ceu=plain(CEU,4.89,[('m',(-1,6,-1,18),('s',(0,4.05),(2.44,6.3),(4.89,4.05)),hb('7D4B3B'),[op(.5,1.14,1.0,2.03,bars=0,rails=(.5,),frame=(.025,.02,.018),lit=.2),op(3.78,4.42,1.0,2.03,bars=0,rails=(.5,),frame=(.025,.02,.018),lit=.2),op(1.92,3.0,.34,2.45,'door',color=(.07,.035,.018)),w(6,.9,1.2,1.4,side='s-',**WTF),w(11,.9,1.2,1.4,side='s-',**WTF),w(6,.9,1.2,1.4,side='s+',**WTF)],dict(roof=(TILE,(.17,.085,.058)),ov=.08,edge=(.12,.12,.12)))],_ceu)
VAN=fr(1801.74,-2145.14,1800.76,-2152.12)
def _van(M,DT,at,g0,R,Q,col):
    DC=pt('2D3033'); WB=hb('EAE7E0'); R(0,.4,-.2,2.62,*DC,.04); R(6.64,7.04,-.2,2.62,*DC,.04); block(M,at,.1,6.94,-.36,0,2.62,3.04,PAINT,li('3B2820'),g0); R(0,7.04,3.04,3.2,*DC,.04)
    for i in range(6): d=.42 if i%2 else .26; R(0,d,3.2+i*.44,3.64+i*.44,*pt('3B3E42'),.03); R(7.04-d,7.04,3.2+i*.44,3.64+i*.44,*pt('3B3E42'),.03)
    for i in range(17): R(4.27+i*.135,4.36+i*.135,3.5,4.5,WOOD,li('A68967'),.02)
    R(4.2,6.52,4.5,4.56,WOOD,li('A68967'),.04); [bush(DT,at,4.5+i*.58,.15,4.35,.16,.3,(.35,.05,.10) if i%2 else (.06,.15,.04),g0,i+3) for i in range(4)]
    p=at(5.5,.9); c=lambda k:P3(p[0]+1.05*math.cos(k*math.pi/4),p[1]+1.05*math.sin(k*math.pi/4),g0+5.25); [fan(M,[c(k),c(k+1),P3(*p,g0+5.62)],PAINT,li('D65A28'),g0,True) for k in range(8)]
    pot(M,at,1.0,-1.2,.33,.45,(.16,.085,.045),g0); bush(DT,at,1.0,-1.2,.4,.35,.45,(.07,.16,.04),g0,5); pot(M,at,2.0,-1.4,.30,.85,(.16,.085,.045),g0); chim(M,DT,at,g0,.4,5.0,7.4,9.1,hb('7A5B4F'))
van=plain(VAN,7.04,[('m',(-1,8,-1,11),('t',(0,5.9),(5,8.4),(11,5.9)),hb('EAE7E0'),[op(.42,2.2,.05,2.45,rails=(1.9,),**GLZ),op(2.25,4.0,.05,2.45,rails=(1.9,),**GLZ),op(4.05,5.2,.05,2.45,rails=(1.9,),**GLZ),op(5.25,6.6,.05,2.45,rails=(1.9,),sill=0,bars=0,lit=.3,frame=(.03,.03,.034)),op(.5,3.7,3.95,5.2,bars=2,frame=li('9C8B63'),lit=.25),op(4.2,6.52,3.45,5.55,sill=0,depth=1.3,frame=(.12,.12,.11),lit=.3),w(2,1.1,3.6,1.3,side='t+',**WTF),w(5,1.1,3.6,1.3,side='t+',**WTF)],dict(roof=(TILE,(.053,.056,.062)),edge=(.80,.79,.76),mats={'s-':hb('8E5A4A')})),('m',(-3,10,11,20),('flat',5.8),hb('EAE7E0'),[],{}),('m',(-3,10,20,30),('flat',3.0),hb('EAE7E0'),[],{})],_van)
STR_=fr(1847.35,-2118.60,1849.03,-2103.94)
def _ster(M,DT,at,g0,R,Q,col):
    BS=(STONE,(.44,.43,.39)); bands(R,14.76,(2.62,4.02,5.86),BS,.17); R(0,14.76,-.2,.36,*BS,.05); a,b=at(14.76,0),at(15.8,1.04); L=math.dist(a,b); f=face(M,a,b,g0)[0]; [f(0,L,z,z+.17,*BS,.04) for z in(2.62,4.02,5.86)]; f(L/2-.5,L/2+.5,.05,2.45,PAINT,(.03,.03,.034),.03); f(L/2-.43,L/2+.43,.12,1.95,GLASS,(.3,.4,.3),.05); f(L/2-.43,L/2+.43,2.02,2.38,GLASS,(.3,.4,.3),.05); f(L/2-.5,L/2+.5,4.22,5.78,PAINT,WHT,.03); [f(L/2+x,L/2+x+.42,4.29,5.71,GLASS,(.2,.3,.1),.05) for x in(-.44,.02)]
    f=face(M,at(15.8,1),at(15.8,8.5),g0)[0]; [f(0,7.5,z,z+.17,*BS,.04) for z in(2.62,4.02,5.86)]; [pv(M,at,g0,1.6+i*2.4,3.8+i*2.4,(1.1,7.53),(2.7,8.60)) for i in range(5)]; chim(M,DT,at,g0,.4,4.2,9.0,10.4,hb('8C4A39')); bar(M,at(0,-.22),at(14.8,-.22),g0+6.62,g0+6.62,.14,.16,PAINT,WHT,g0)
    for s in(.1,14.4): post(DT,at(s,-.08),g0,g0+6.6,.09,PAINT,WHT,g0)
ster=plain(STR_,14.76,[('m',(-1,17,-1,8.5),('t',(0,6.8),(4.2,9.6),(8.5,5.6)),hb('8C4A39'),[w(1.4+i*2.35,1.05,4.2,1.6,bars=1,rails=(1.15,),frame=WHT,lit=.2) for i in range(6)]+[w(c,q,1.0,1.6,bars=1,**DKF) for c,q in((1.5,1.4),(3.8,1.4),(8.0,1.8),(10.6,1.8),(13.1,1.4))]+[w(5.75,.95,.05,2.35,'door',color=(.05,.035,.03),light=1)]+[w(c,1.15,4.2,1.6,side='s+',bars=1,**WTF) for c in(2.9,5.9)]+[w(c,1.7,1.2,1.3,side='s+',**DKF) for c in(2.9,5.9)]+[w(c,1.0,4.2,1.4,side='t+',**WTF) for c in(3,7,11)],dict(roof=ORT,edge=WHT,ov=.25)),('m',(-4,17,8.5,15.5),('flat',3.3),hb('8C4A39'),[w(10.5,1.1,1.0,1.4,side='s+',**WTF)],{})],_ster)
APO=fr(1838.63,-2068.28,1833.91,-2066.23)
def _apo(M,DT,at,g0,R,Q,col):
    [R(-3.2,5.2,z,z+.02,PAINT,(.03,.032,.035),.375) for z in(3.05,3.32,3.6,4.65,4.93,5.2,5.5,5.8,6.05)]; ZN=(METAL,(.27,.285,.295)); [slope(M,at,g0,-3.1+i*.62,-3.06+i*.62,(-.35,6.34),(4.4,11.5),PAINT,(.20,.21,.22),.10) for i in range(14)]
    block(M,at,1.3,4.5,1.0,4.0,7.7,8.75,PAINT,(.05,.055,.06),g0); f=face(M,at(1.3,1.0),at(4.5,1.0),g0)[0]; [f(.1+i*1.55,1.5+i*1.55,7.86,8.6,GLASS,(.3,.4,.1),.03) for i in(0,1)]
    bar(M,at(-3.2,-.37),at(5.2,-.37),g0+2.70,g0+2.70,.06,.10,PAINT,li('9A9D9E'),g0); bar(M,at(-3.2,-.37),at(5.2,-.37),g0+6.28,g0+6.28,.08,.14,PAINT,li('9A9D9E'),g0)
    R(-1.1,2.75,.25,.95,PAINT,(.55,.56,.55),-.09); R(4.75,5.0,1.5,1.75,PAINT,WHT,.03); [hoop(M,at,-.6+i*.6,-1.5,-.6+i*.6,-2.0,.5,g0,STEEL) for i in range(5)]; solid(col,rect(at,-.6,1.8,-2.0,-1.5))
apo=plain(APO,5.15,[('b',(-1.2,5.2,0,9),('flat',2.75),pt('9B9EA1',PLASTER),[op(-1.1,2.75,.05,2.62,sill=0,bars=1,**DKF),op(2.85,4.6,.05,2.62,sill=0,bars=1,**DKF)],{}),('b',(-3.2,-2.8,0,9),('flat',2.75),pt('9B9EA1',PLASTER),[],{}),('b',(-2.8,-1.2,1.1,9),('flat',2.75),pt('2B2D30'),[op(-2.5,-1.5,.05,2.3,'door',color=(.04,.042,.046))],{}),('b',(-3.2,5.2,-.35,9),('t',(-.35,6.3),(4.5,11.6),(9,7.6)),pt('414446'),[op(-1.4,3.4,4.0,4.6,bars=1,frame=li('9A9D9E'),lit=.2)],dict(low=2.75,roof=(METAL,(.27,.285,.295)),ov=.02,edge=(.32,.33,.34))),('m',(-4,6,9,13),('flat',5.9),hb('8A7A6C'),[],{}),('m',(-4,6,13,18),('flat',3.2),hb('8A7A6C'),[],{})],_apo)
MRJ=fr(1845.41,-2073.45,1839.78,-2070.79)
def _mrj(M,DT,at,g0,R,Q,col):
    J=(PAINT,(.11,.12,.13)); [R(a-.008,a+.008,2.7,6.1,*J,.012) for a in(1.05,2.1,3.15,4.2,5.25)]; [R(0,6.23,z,z+.016,*J,.012) for z in(2.72,3.5,5.35)]; rooflight(M,at,g0,4.0,5.0,(2.2,7.96),(3.4,8.92)); MG=li('A83279'); blade(M,at,5.9,3.6,5.4,.45,MG,g0); R(.38,1.17,.1,1.15,PAINT,(.20,.21,.22),-.09)
    feather(M,at,.1,-1.3,2.5,MG,g0); feather(M,at,6.0,-1.3,2.5,MG,g0); feather(M,at,4.6,-.8,2.5,(.03,.03,.034),g0); [potted(M,DT,at,s,-.6,.9,.3,g0,(.30,.31,.32),(.05,.13,.035),False,i) for i,s in enumerate((.75,1.15))]; [hoop(M,at,s,-2.4,s,-1.7,.9,g0,STEEL) for s in(2.4,3.2)]
mrj=plain(MRJ,6.23,[('m',(-1.5,7,-1,10),('t',(0,6.2),(6,11),(10,7.8)),pt('80868B'),[op(.3,1.25,.05,2.25,sill=0,bars=0,**DKF),op(1.3,2.25,.05,2.45,sill=0,bars=0,depth=.9,**DKF),op(2.35,5.75,.12,2.62,sill=0,bars=0,frame=(.03,.03,.034),lit=.4),op(.8,5.4,3.75,5.2,bars=3,frame=li('6B604C'),lit=.2)],dict(roof=DKT,edge=(.07,.072,.076),ov=.1)),('m',(-1.5,7,10,13),('flat',6.2),hb('8A7A6C'),[],{}),('m',(-1.5,7,13,30),('flat',3.3),hb('8A7A6C'),[],{})],_mrj)
VRD=fr(1854.64,-2078.57,1845.41,-2073.45)
def _vrd(M,DT,at,g0,R,Q,col):
    SG=li('A2AB98'); R(0,10.56,2.62,3.3,PAINT,SG,.05); SD=(PAINT,li('606467')); R(0,.85,-.2,2.62,*SD,.03); R(9.45,10.56,-.2,2.62,*SD,.03); R(5.55,9.45,-.2,1.0,*SD,.03); R(3.3,4.35,-.2,.05,*SD,.03)
    R(0,10.56,6.25,6.55,PLASTER,li('B8B6AE'),.20); R(.7,2.9,2.05,2.5,PAINT,(.50,.05,.05),.07); R(6.0,8.8,2.45,2.9,PAINT,(.03,.13,.42),.08); blade(M,at,4.0,3.3,3.95,.45,(.04,.045,.05),g0); blade(M,at,2.6,4.9,5.45,.55,(.04,.045,.05),g0); blade(M,at,.4,4.7,5.4,.7,(.62,.60,.52),g0)
    for s,t,c in((1.4,-3.2,(.78,.78,.75)),(4.6,-3.4,(.035,.035,.04)),(7.6,-3.2,(.035,.035,.04))): parasol(M,at,s,t,1.75,2.75,c,g0)
    for s in(.6,2.6,4.6,6.6,8.8): [seats(M,at,s,t,g0,(.30,.20,.12) if t<-3 else (.05,.05,.055)) for t in(-1.5,-3.9)]
    y=ground(*at(1.6,-5.2)); bar(M,at(0,-5.2),at(3.2,-5.2),y+.1,y+.1,.05,1.6,PAINT,(.72,.72,.69),g0); solid(col,[at(0,-5.2),at(3.2,-5.2)]); solid(col,rect(at,-.2,9.7,-4.4,-1.0))
vrd=plain(VRD,10.56,[('m',(-1,12,-1,11.5),('t',(0,6.5),(6,11),(11.5,6.5)),hb('C9C2B3'),[op(.9,3.2,.35,2.5,sill=0,bars=1,frame=(.35,.33,.28),lit=.4),op(3.35,4.4,.05,2.5,sill=0,bars=0,rails=(2.0,),frame=(.42,.39,.32),lit=.4),op(5.8,9.2,1.05,2.4,bars=2,frame=(.04,.04,.045),lit=.4),op(.7,3.1,3.95,5.5,bars=2,frame=li('D1CCC0'),lit=.2),op(4.3,6.1,3.95,5.5,bars=1,frame=li('D1CCC0'),lit=.2),op(7.4,9.8,3.95,5.5,bars=2,frame=li('D1CCC0'),lit=.2)],dict(roof=DKT,ov=.05,edge=(.40,.39,.35))),('m',(-1,12,11.5,30),('flat',3.1),hb('8A7A6C'),[],{})],_vrd)
POL=fr(1883.82,-2096.93,1871.55,-2089.55)
def skin(R,s0,s1,z0,z1,holes,mat,d=.03):
    """render over the brick, open at the windows: holes (left, right, foot, head)"""
    x=s0
    for a,c,f,h in sorted(holes): R(x,a,z0,z1,*mat,d); f>z0+.02 and R(a,c,z0,f,*mat,d); h<z1-.02 and R(a,c,h,z1,*mat,d); x=c
    R(x,s1,z0,z1,*mat,d)
def _pol(M,DT,at,g0,R,Q,col):
    skin(R,5.05,14.32,.5,3.7,[(5.825,6.775,.9,2.35),(8.125,9.075,.9,2.35),(10.225,11.575,.05,2.55),(12.625,13.775,.9,2.5)],pt('B4AFA7',PLASTER))
    CR=(STONE,(.60,.55,.45)); [R(5.05,14.32,z,z+.18,*CR,.04) for z in(3.7,4.75,6.05)]; R(5.05,14.32,7.75,8.3,*hb('8E5746'),.12); R(5.05,14.32,8.1,8.25,*CR,.16); R(5.05,14.32,-.2,.5,PLASTER,(.36,.34,.31),.05)
    for c in(6.3,8.6,10.9,13.2): R(c-.10,c+.10,6.02,6.45,*CR,.06)
    blade(M,at,8.4,2.3,3.15,.6,li('23396B'),g0); prism(M,DT,rect(at,0,5,.02,3.4),g0+2.7,g0+2.76,PLASTER,(.55,.55,.52),g0,under=True); [post(M,at(s,.25),g0-.1,g0+2.75,.28,*hb('B8A389'),g0) for s in(.2,)]; f=face(M,at(5,3.5),at(5,0),g0)[0]; f(.7,2.9,1.1,2.2,PAINT,(.30,.31,.32),.03); f(.78,2.82,1.18,2.12,GLASS,(.3,.4,.3),.05)
    hoop(M,at,12.6,-.7,13.8,-.7,.8,g0,STEEL)
pol=plain(POL,14.32,[('b',(0,5,0,9),('t',(0,6.8),(4.5,10.2),(9,6.6)),hb('B8A389'),[op(.6,4.4,4.0,5.4,bars=3,frame=(.32,.33,.34),lit=.25),w(2.5,2.0,3.9,1.3,side='t+',**DKF)],dict(low=2.75,roof=DKT,ov=.05,edge=(.09,.095,.1))),('b',(0,5,3.4,9),('flat',2.75),pt('BDB8B0',PLASTER),[op(.6,1.6,.05,2.3,sill=0,bars=0,**DKF),op(2.2,4.4,.9,2.2,bars=1,**DKF)],{}),('m',(5,16,-1,10),('t',(0,8.5),(4.7,11.8),(10,7.5)),hb('9D6551'),[w(c,1.0,4.35,1.65,bars=1,rails=(1.15,),arch=1,rise=.18,frame=(.38,.39,.40),lit=.2) for c in(6.3,8.6,10.9,13.2)]+[w(c,q,.9,h,bars=1,rails=(1.05,),frame=(.38,.39,.40),lit=.35) for c,q,h in((6.3,.95,1.45),(8.6,.95,1.45),(13.2,1.15,1.6))]+[w(10.9,1.35,.05,2.5,sill=0,bars=1,rails=(2.1,),depth=.8,frame=(.30,.31,.32),lit=.4)],dict(roof=DKT,ov=.05,edge=(.09,.095,.1))),('m',(-1,16,9,12.5),('flat',5.9),hb('8A7A6C'),[],{}),('m',(-1,16,12.5,22),('flat',3.3),hb('8A7A6C'),[],{})],_pol)
FRU=fr(1801.32,-2051.22,1797.29,-2049.53)
def fru(g,M0,DT,g0,zb,col):
    """corner shop: beige render on a stone foot, blunt corner, shop windows along the Ramselsesteenweg"""
    # the corner lies at s -1..0; the long side looks east (s-)
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,FRU,4.37); RD=pt('C7C2B6',PLASTER); SF=(STONE,(.33,.325,.30)); W_=lambda c,wd,z,h,**k:w(c,wd,z,h,side='s-',**{**DKF,**k})
    m((-2,9,-1,9.5),('hip',((0,6.5),(4.6,10.2),(9.5,6.4)),((-1,6.5),(2.6,9.8),(6.5,6.5))),RD,[op(.45,1.5,.05,2.4,sill=0,bars=0,**DKF),op(2.9,3.8,.05,2.3,sill=0,bars=0,frame=(.03,.032,.036),lit=.1),w(1.0,1.05,3.9,1.4,bars=1,**DKF),w(3.3,1.05,3.9,1.4,bars=1,**DKF),W_(2.6,2.4,.85,1.5,bars=1,lit=.4),W_(5.8,2.4,.85,1.5,bars=1,lit=.4),W_(2.4,1.0,3.9,1.4),W_(4.4,1.0,3.9,1.4),W_(6.4,1.0,3.9,1.4),W_(8.3,1.0,3.9,1.4)],roof=DKT,ov=.28,edge=(.09,.09,.095))
    m((-2,9,9.5,17),('t',(9.5,6.0),(12.4,7.9),(15.7,5.2)),RD,[W_(10.7,1.2,1.1,1.2),W_(12.9,1.2,1.1,1.2)],roof=DKT)
    R(0,4.37,-.2,.45,*SF,.05); f=face(M,at(-.6,15.7),at(-1,1),g0)[0]; f(0,14.7,-.2,.45,*SF,.05); f=face(M,at(-1,1),at(0,0),g0)[0]; f(0,1.41,-.2,.45,*SF,.05); f(.25,1.16,3.9,5.3,PAINT,(.03,.032,.036),.03); f(.32,1.09,3.97,5.23,GLASS,(.3,.4,.2),.05)
    GN=li('63B22F'); blade(M,at,2.2,2.9,5.3,.5,GN,g0,.14); blade(M,at,.1,4.6,5.25,.65,GN,g0,.2); chim(M,DT,at,g0,4.9,5,9.0,11.0,hb('8B5A48')); R(2.0,2.3,1.2,1.6,PAINT,(.35,.36,.37),.08)
    [table(M,DT,at,s,-3.0,g0) for s in(.2,3.0)]; parasol(M,at,1.6,-3.0,1.6,2.6,GN,g0); solid(col,rect(at,-.8,4.0,-3.7,-2.3)); solid(col,g); return 1
BIJ=fr(1775.29,-2041.98,1761.94,-2034.72)
def _bij(M,DT,at,g0,R,Q,col):
    ZN=li('7A7F84'); y=6.5; block(M,at,4.9,8.3,-.02,2.6,6.45,8.05,PAINT,ZN,g0); f=face(M,at(4.9,-.02),at(8.3,-.02),g0)[0]; [f(.15+i*1.05,1.1+i*1.05,6.6,7.9,GLASS,(.3,.4,.2),.03) for i in range(3)]; [rooflight(M,at,g0,s,s+.8,(1.6,7.9),(2.8,8.95)) for s in(1.0,3.2,9.4,11.4,13.4)]
    R(8.1,8.6,1.35,1.75,PAINT,WHT,.04); R(14.5,15.05,.1,1.0,PAINT,li('B4B6B8'),.25); prism(M,DT,rect(at,15.14,15.24,-.12,9.3),g0+6.4,g0+6.42,PAINT,ZN,g0); [pot(M,at,7.7-i*.6,-.7,.24,.8,(.05,.06,.055) if i%2 else (.03,.10,.30),g0) for i in range(3)]
bij=plain(BIJ,15.20,[('m',(-1,17,-1,9.3),('t',(0,6.5),(4.7,10.6),(9.3,5.9)),hb('5D423A'),[op(.25,1.25,.05,2.35,'door',color=(.04,.04,.045),depth=.6),w(2.4,.9,1.1,.95,**DKF),w(4.0,.9,1.1,.95,**DKF),w(2.4,.9,4.0,.95,**DKF),w(4.0,.9,4.0,.95,**DKF),op(5.35,6.0,.9,6.2,sill=0,bars=0,rails=(1.8,3.6),**DKF),op(6.9,7.55,.9,6.2,sill=0,bars=0,rails=(1.8,3.6),**DKF),op(8.75,11.2,.05,2.65,sill=0,bars=2,depth=1.6,**DKF),w(12.3,1.35,1.0,1.35,bars=1,**DKF),w(14.1,.8,1.0,1.35,bars=0,**DKF),w(10.6,1.35,3.8,1.35,bars=1,**DKF),w(13.3,1.35,3.8,1.35,bars=1,**DKF)]+[w(c,1.3,3.8,1.4,side='t+',**DKF) for c in(3,7,11)],dict(roof=DKT,ov=.08,edge=(.16,.17,.18))),('m',(-1,17,9.3,13),('flat',5.9),hb('5D423A'),[],{}),('m',(-1,17,13,18),('flat',3.2),hb('5D423A'),[],{})],_bij)
BKR=fr(1919.20,-2137.16,1929.46,-2144.42)
def _bkr(M,DT,at,g0,R,Q,col):
    SC=(PAINT,(.052,.056,.063)); block(M,at,0,12.5,-.36,0,2.95,3.05,PAINT,(.022,.025,.028),g0); block(M,at,0,12.5,-.36,0,5.78,5.88,PAINT,(.022,.025,.028),g0); f=face(M,at(0,-.34),at(12.5,-.34),g0)[0]
    for i in range(6):
        a,c=.08+i*2.08,2.0+i*2.08; win=i in(1,4,5)
        f(a,c,3.05,5.78,*SC,.0); [f(a+.04,c-.04,3.1+k*.155,3.14+k*.155,PAINT,(.085,.09,.10),.012) for k in range(17)]
        if win: f(a+.2,c-.2,3.75,5.1,GLASS,(.3,.4,.15),.02); [f(a+.2+k*(c-a-.4)/2,a+.23+k*(c-a-.4)/2,3.75,5.1,PAINT,(.03,.03,.034),.03) for k in(1,)]
        post(M,at(.02+i*2.08,-.36),g0+3.0,g0+5.85,.09,PAINT,(.018,.019,.022),g0)
    post(M,at(12.46,-.36),g0+3.0,g0+5.85,.09,PAINT,(.018,.019,.022),g0); f(4.3,8.5,4.35,5.35,PAINT,(.80,.80,.78),.05); blade(M,at,12.0,3.3,5.5,.30,(.03,.032,.036),g0); R(0,12.57,2.62,2.95,*pt('2B2D30'),.10); bar(M,at(0,-.42),at(12.57,-.42),g0+5.9,g0+5.9,.12,.2,PAINT,WHT,g0)
    R(1.35,4.2,.35,.42,PAINT,(.75,.75,.73),-.09); R(5.0,8.45,.5,.57,PAINT,(.75,.75,.73),-.09); [R(1.7+i*.75,2.2+i*.75,.75,1.15,PAINT,(.45,.27,.11),-.10) for i in range(3)]; chim(M,DT,at,g0,5.4,4.5,8.0,9.4,hb('8C4A3A')); potted(M,DT,at,4.65,-.7,.9,.35,g0,(.05,.053,.058),(.05,.13,.035),False,4); aboard(M,at,1.0,-1.9,.7,1.05,(.55,.45,.32),g0)
bkr=plain(BKR,12.57,[('m',(-1,12.57,-1,9.5),('t',(0,6.0),(4.7,8.5),(9.5,5.5)),pt('3B3E42',PLASTER),[op(.25,1.2,.05,2.3,'door',color=(.72,.72,.70),light=1),op(1.35,4.2,.25,2.5,sill=0,bars=0,frame=(.03,.03,.034),lit=.6),op(5.0,8.5,.05,2.45,sill=0,bars=2,frame=(.60,.61,.62),lit=.6),op(9.1,11.4,.05,2.45,sill=0,bars=1,depth=1.1,frame=(.80,.80,.78),lit=.3)],dict(roof=(TILE,(.090,.082,.074)),edge=WHT,ov=.3)),('m',(12.57,16,-1,9.5),('t',(0,6.6),(4.7,9.8),(9.5,6.4)),hb('A0523C'),[w(13.6,1.0,1.0,1.5,**WTF),w(13.6,1.0,4.0,1.5,**WTF)],dict(roof=DKT)),('m',(-1,16,9.5,14),('flat',3.0),hb('8A7A6C'),[],{})],_bkr)
SUL=fr(1944.84,-2135.69,1935.48,-2129.85)
def _sul(M,DT,at,g0,R,Q,col):
    ST=(STONE,li('9D988F')); R(0,11.03,2.6,3.05,*ST,.05); [R(a,c,-.2,2.6,*ST,.04) for a,c in((0,.3),(4.0,5.35),(9.85,11.03))]; SH=(LOUVRE,(.80,.81,.80)); R(2.75,3.95,.05,2.45,*SH,-.02); R(5.4,9.8,.05,2.5,*SH,-.02); R(0,11.03,6.35,6.75,*pt('484B4F'),.10)
    R(3.2,6.1,2.62,3.03,PAINT,(.33,.34,.35),.09); R(1.6,2.9,2.72,2.95,PAINT,(.55,.05,.05),.09); R(6.5,7.8,2.72,2.95,PAINT,(.55,.05,.05),.09); blade(M,at,4.7,3.4,4.55,.55,(.68,.60,.58),g0,.16); rooflight(M,at,g0,2.0,2.9,(1.8,8.24),(3.0,9.07)); [R(a,c,3.92,4.02,*ST,.12) for a,c in((.8,3.9),(6.1,10.1))]
sul=plain(SUL,11.03,[('m',(-1,5.8,-1,9),('t',(0,6.75),(4.5,10.1),(9,6.2)),hb('6A5F55'),[op(.35,1.3,.05,2.45,'door',color=(.035,.038,.042)),op(1.5,3.95,.05,2.45,sill=0,bars=1,**DKF),op(.9,3.8,4.05,5.3,bars=2,**DKF)],dict(roof=DKT,ov=.02)),('m',(5.8,13,-1,9),('flat',6.6),hb('6A5F55'),[op(5.4,9.8,.05,2.5,sill=0,bars=1,**DKF),op(6.2,10.0,4.05,5.35,bars=2,**DKF)],dict(par=.12)),('m',(-2,13,9,24),('flat',3.2),hb('6A5F55'),[],{})],_sul)
KRE=fr(2038.62,-2213.78,2048.17,-2218.93)
def kre(g,M0,DT,g0,zb,col):
    """hairdresser on the corner: mottled brick, three-storey gate bay, red band round the corner, glass corner with round columns"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,KRE,10.85); BR=hb('8F8375'); CR=dict(frame=li('DFDDD4'),lit=.35); RDB=(PAINT,li('D9382C')); F2=face(M,at(18.3,2.8),at(18.3,14.4),g0)[0]
    m((-1,4.6,-1,9),('t',(0,8.7),(4.5,10.6),(9,6.3)),BR,[op(1.0,3.2,.05,2.65,'door',color=(.46,.46,.48)),op(3.6,4.05,1.2,1.9,arch=1,rise=.34,**DKF),op(1.9,2.35,4.0,4.7,arch=1,rise=.34,**DKF)]+[w(c,.9,6.6,1.1,**DKF) for c in(.9,2.3,3.7)],roof=DKT,edge=(.09,.095,.1))
    m((4.6,12.2,-1,9),('t',(0,6.8),(4.5,10.4),(9,6.3)),BR,[op(5.0,6.8,.25,2.55,sill=0,bars=0,**CR),op(6.85,8.65,.25,2.55,sill=0,bars=0,**CR),op(8.7,10.5,.25,2.55,sill=0,bars=0,**CR),w(6.4,1.3,3.9,1.3,bars=1,rails=(.65,),**CR),w(9.2,1.3,3.9,1.3,bars=1,rails=(.65,),**CR)],roof=DKT,edge=(.09,.095,.1))
    m((12.2,20,-1,15),('s',(12.2,6.9),(14.6,10.3),(18.6,6.6)),BR,[op(11.2,13.0,.25,2.55,sill=0,bars=0,**CR),op(13.2,16.0,.25,2.55,sill=0,bars=1,**CR),w(14.3,1.3,3.9,1.3,bars=1,rails=(.65,),**CR),w(4.4,2.4,.25,2.35,side='s+',sill=0,bars=1,**CR),w(7.0,2.2,.25,2.35,side='s+',sill=0,bars=1,**CR),w(9.8,2.3,.25,2.35,side='s+',sill=0,bars=1,**CR),w(4.8,2.3,3.9,1.25,side='s+',bars=3,**CR),w(7.6,1.05,3.9,1.15,side='s+',bars=1,**CR),w(11.6,1.0,.05,2.2,'door',side='s+',color=(.60,.59,.56))],roof=DKT,edge=(.09,.095,.1))
    m((-1,20,9,16),('flat',6.1),BR,roof=FLAT_D)
    for a,b_ in(((4.6,-.45),(16.6,-.45)),((16.6,-.45),(18.85,2.0)),((18.85,2.0),(18.85,10.8))): A,B=at(*a),at(*b_); bar(M,A,B,g0+2.62,g0+2.62,.12,.66,*RDB,g0)
    [fan(M,[P3(*at(s,t),g0+2.68) for s,t in q],PAINT,(.62,.60,.57),g0,True) for q in(((4.6,-.45),(16.6,-.45),(16.4,.8),(4.6,.8)),((16.6,-.45),(18.85,2.0),(18.3,2.8),(16.4,.8)),((18.85,2.0),(18.85,10.8),(18.3,10.8),(18.3,2.8)))]
    for s,t in((16.45,-.25),(18.65,2.1)): post(M,at(s,t),g0-.1,g0+2.65,.18,PAINT,(.018,.02,.023),g0)
    R3=face(M,at(16.4,.8),at(18.3,2.8),g0)[0]; R3(.35,2.4,.05,2.55,PAINT,li('DFDDD4'),.03); [R3(a,c,.12,2.4,GLASS,(.3,.4,.4),.05) for a,c in((.42,.82),(.95,1.8),(1.93,2.33))]; F2(0,11.4,-.2,.3,*PLS,.03); R(4.6,16.4,-.2,.28,*PLS,.03)
    signpost(M,at(-1.5,-3.0),2.6,(.4,.4,.42),[(1.2,.3,2.1,li('2A5699'),KRE[1]),(1.2,.3,1.75,li('2A5699'),KRE[1])],g0); solid(col,g); return 1
DIL=fr(2016.06,-2182.96,2007.87,-2178.22)
def dil(g,M0,DT,g0,zb,col):
    """corner building of tan brick with a dark foot, glass strip of the staircase under a half-round metal hood"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,DIL,9.46); BR=hb('C2B596'); DP=hb('43464A',BRICK_D); GD=(PAINT,li('3E4145'))
    m((-1,9.0,-1,8.8),('t',(0,6.6),(4.5,11.2),(8.8,6.4)),BR,[op(.35,3.6,.25,2.45,sill=0,bars=2,**DKF)]+[w(c,.8,1.0,1.4,**DKF) for c in(4.7,6.0,7.3)]+[w(1.6,1.0,3.9,1.7,**DKF),w(4.3,.65,3.9,1.0,arch=1,rise=.33,**DKF),w(6.4,1.0,3.9,1.7,**DKF),w(1.9,2.6,.25,2.2,side='s-',sill=0,bars=1,**DKF),w(5.4,2.6,.05,2.25,'garage',side='s-',color=(.07,.073,.078)),w(7.7,.7,1.2,.7,side='s-',**DKF),w(2.2,1.1,3.9,1.5,side='s-',**DKF),w(5.2,.8,3.9,1.2,side='s-',arch=1,rise=.4,**DKF),w(7.3,1.0,3.9,1.4,side='s-',**DKF)],roof=DKT,edge=(.09,.095,.1)); m((-1,12,8.8,18),('flat',3.6),BR,roof=FLAT_D)
    b((8.7,10.9,-.3,3.0),('flat',7.3),BR,[],roof=FLAT_D,low=None); f=face(M,at(8.7,-.3),at(10.9,-.3),g0)[0]; f(.42,1.78,.05,7.0,PAINT,(.02,.021,.024),.02); [f(.5,1.7,.15+i*1.14,1.2+i*1.14,GLASS,(.3,.4,.4),.04) for i in range(6)]; n=10; X=lambda i,r,t:P3(*at(9.8-r*math.cos(math.pi*i/n),t),g0+7.3+r*math.sin(math.pi*i/n))
    for i in range(n): fan(M,[X(i,1.2,-.45),X(i+1,1.2,-.45),X(i+1,1.2,4.2),X(i,1.2,4.2)],METAL,(.30,.315,.33),g0,True)
    fan(M,[X(i,1.12,-.31) for i in range(n+1)][::-1],*BR,g0,True); fan(M,[X(i,.75,-.33) for i in range(n+1)][::-1],GLASS,(.3,.4,.3),g0,True); R(3.8,8.7,-.2,.9,*DP,.03); [bar(M,at(c-.45,-.18),at(c+.45,-.18),g0+.80,g0+.80,.22,.2,PAINT,(.03,.03,.033),g0) for c in(4.7,6.0,7.3)]; R(0,8.7,3.0,3.25,*hb('AFA283'),.05); [chim(M,DT,at,g0,s,4.5,10.6,12.6,hb('B8AD92')) for s in(1.0,7.6)]; solid(col,g); return 1
def dil_r(g,M0,DT,g0,zb,col):
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,DIL,9.46); BR=hb('C2B596'); DP=hb('43464A',BRICK_D)
    b((10.9,16.7,0,9.0),('t',(0,6.6),(4.5,11.2),(9.0,6.4)),BR,[w(c,.85,1.0,1.4,**DKF) for c in(12.0,13.8,15.6)]+[w(c,.85,3.5,2.0,sill=0,**DKF) for c in(12.0,13.8,15.6)],roof=DKT,edge=(.09,.095,.1)); m((5,18,9.0,18),('flat',3.4),BR,roof=FLAT_D)
    R(10.9,16.7,-.2,.9,*DP,.03); R(10.9,16.7,3.0,3.25,*hb('AFA283'),.05); [R(11.5,12.5,3.55+i*.25,3.6+i*.25,PAINT,(.06,.065,.07),.10) for i in range(4)]
    n=10; X=lambda i,r,t:P3(*at(13.8-r*math.cos(math.pi*i/n),t),g0+7.0+r*.95*math.sin(math.pi*i/n)); [fan(M,[X(i,1.3,.2),X(i+1,1.3,.2),X(i+1,1.3,2.6),X(i,1.3,2.6)],METAL,(.30,.315,.33),g0,True) for i in range(n)]; fan(M,[X(i,1.28,.25) for i in range(n+1)][::-1],PAINT,(.05,.05,.055),g0,True); fan(M,[X(i,1.1,.23) for i in range(n+1)][::-1],GLASS,(.3,.4,.3),g0,True)
    solid(col,g); solid(col,rect(at,10.9,16.7,0,9)); return 1
MEE=fr(1813.47,-2226.91,1814.32,-2218.81); MBR=hb('8C7F72'); MTL=(TILE,(.265,.120,.066)); BKE=(.03,.032,.036)
def _mee(M,DT,at,g0,R,Q,col):
    block(M,at,-11.6,-8.4,-.6,1.2,4.6,5.7,PAINT,(.03,.032,.036),g0); f=face(M,at(-11.6,-.6),at(-8.4,-.6),g0)[0]; [f(a,a+1.4,4.75,5.55,GLASS,(.3,.4,.2),.03) for a in(.15,1.65)]; [rooflight(M,at,g0,s,s+.85,(2.6,6.05),(3.6,7.0)) for s in(-3.2,-.2,4.6)]; prism(M,DT,rect(at,-1.6,-.8,4.6,5.4),g0+7.8,g0+9.6,*hb('7C6E63'),g0)
    p=rect(at,-13.0,-12.35,-9.0,-8.35); y=ground(*at(-12.7,-8.7)); prism(M,DT,p,y-.2,y+1.05,*MBR,g0); prism(M,DT,p.buffer(.05,join_style=2),y+1.05,y+1.14,*PLS,g0,under=True); solid(col,p); R(1.0,1.25,1.4,1.65,PAINT,WHT,.04); hedgebox(M,DT,at,2.5,9.3,-3.8,-1.0,.55,(.06,.13,.03),g0,8); solid(col,rect(at,2.5,9.3,-3.8,-1.0))
mee=plain(MEE,8.15,[('m',(-14.5,-6.1,-3,9.4),('t',(-2.2,3.3),(5,8.8),(9.4,5)),MBR,[op(-13.6,-11.9,1.9,2.4,bars=0,**DKF),op(-10.6,-9.45,.05,2.3,sill=0,bars=0,**DKF),op(-8.6,-7.5,.05,2.3,sill=0,bars=0,**DKF),w(.0,1.2,1.9,.5,side='s-',**DKF),w(5,1.4,5.6,1.2,side='s-',**DKF)],dict(roof=MTL,edge=BKE,ov=.35)),('m',(-6.1,9.8,-1,9.6),('t',(0,3.4),(5,8.4),(9.6,4.6)),MBR,[op(-5.6,-4.65,.05,2.25,sill=0,bars=0,**DKF),op(-4.0,-2.55,.75,2.2,bars=0,**DKF),op(-1.9,-.55,.05,2.25,sill=0,bars=1,frame=BKE,lit=.1),op(1.4,2.55,1.0,2.15,**DKF),op(4.2,5.15,.8,2.35,**DKF),op(5.75,6.7,.8,2.35,**DKF)]+[w(c,1.4,1.0,1.3,side='t+',**DKF) for c in(-3,1,5)],dict(roof=MTL,edge=BKE,ov=.35)),('m',(-15,12,9.4,24),('flat',3.0),MBR,[],{})],_mee)
HOP=fr(1777.00,-2381.86,1776.57,-2392.91)
def _hop(M,DT,at,g0,R,Q,col):
    ST=pt('E3CBAB',PLASTER); PL=(PLASTER,(.40,.37,.29)); R(0,11.06,-.2,.65,*PL,.05); [R(i*.92,i*.92+.015,.0,.62,PAINT,(.2,.19,.15),.06) for i in range(1,12)]; R(0,11.06,.31,.325,PAINT,(.2,.19,.15),.06)
    for a,c,z0,z1 in((.85,2.7,.85,2.5),(4.1,5.05,.05,2.3),(6.4,7.35,.85,2.5),(8.9,9.85,.85,2.5),(1.1,2.45,3.7,5.1),(4.1,5.15,3.7,5.05),(6.4,7.35,3.7,5.05),(8.9,9.85,3.7,5.05)): R(a-.2,a,z0,z1+.2,*ST,.05); R(c,c+.2,z0,z1+.2,*ST,.05); R(a,c,z1,z1+.24,*ST,.05); R(a-.3,a,z1,z1+.3,*ST,.07); R(c,c+.3,z1,z1+.3,*ST,.07)
    IR=(.03,.03,.033); bar(M,at(3.35,-.05),at(3.35,-1.0),g0+3.75,g0+3.75,.05,.05,PAINT,IR,g0); bar(M,at(3.35,-.05),at(3.35,-.6),g0+3.2,g0+3.75,.03,.03,PAINT,IR,g0); y=3.25
    for k in(-1,1): n=14; fan(M,[P3(*at(3.35+k*.03,-.62+.29*math.cos(j*2*math.pi/n)),g0+3.25+.44*math.sin(j*2*math.pi/n)) for j in range(n)],PAINT,(.42,.33,.12),g0,True); fan(M,[P3(*at(3.35+k*.04,-.62+.25*math.cos(j*2*math.pi/n)),g0+3.25+.40*math.sin(j*2*math.pi/n)) for j in range(n)],PAINT,li('243A2C'),g0,True)
    chim(M,DT,at,g0,10.6,3.6,7.6,9.2,hb('4A3A33')); chim(M,DT,at,g0,5.6,3.6,7.6,9.0,hb('4A3A33')); y=ground(*at(13,-.3)); prism(M,DT,rect(at,12.0,14.2,-1.0,1.1),y,y+2.35,WOOD,(.20,.13,.08),g0,(PAINT,(.07,.07,.075)),True); f=face(M,at(12.0,-1.0),at(14.2,-1.0),y)[0]; f(.2,2.0,.7,2.0,GLASS,(.3,.4,.7),.03); f(.2,2.0,2.05,2.3,PAINT,(.75,.75,.70),.03); solid(col,rect(at,12.0,14.2,-1.0,1.1)); y=ground(*at(16,.4)); bar(M,at(14.2,.4),at(19.5,.4),y,y,.06,1.7,WOOD,(.24,.17,.11),g0); solid(col,[at(14.2,.4),at(19.5,.4)])
_dk=dict(frame=li('3B2B22'),lit=.25)
hop=plain(HOP,11.06,[('m',(-1,12,-1,7.5),('t',(0,6.1),(3.5,8.2),(7.5,5.4)),pt('DBBE9C',PLASTER),[op(.85,2.7,.85,2.5,bars=0,**DKF),op(4.1,5.05,.05,2.3,'door',color=(.20,.095,.035),light=1),op(6.4,7.35,.85,2.5,**DKF),op(8.9,9.85,.85,2.5,**DKF),op(1.1,2.45,3.7,5.1,bars=1,**_dk),op(4.1,5.15,3.7,5.05,bars=1,**_dk),op(6.4,7.35,3.7,5.05,**_dk),op(8.9,9.85,3.7,5.05,**_dk),w(1.6,1.0,.9,1.3,side='s+',**DKF)],dict(roof=ORT,edge=(.12,.125,.13),ov=.2)),('m',(-1,12,7.5,20),('s',(-.3,3.4),(4.4,5.6),(8.8,3.4)),pt('DBBE9C',PLASTER),[],dict(roof=ORT))],_hop)
HIL=fr(1773.92,-2412.41,1773.98,-2430.58); ORS=pt('B25732',PLASTER); HTL=(TILE,(.155,.143,.128))
def _hil(M,DT,at,g0,R,Q,col):
    AN=(.032,.037,.042); R(0,18.17,-.2,.3,PAINT,(.10,.103,.11),.03)
    for a,c in((2.3,3.05),(6.9,7.65),(12.7,15.9)): R(a,c,.05,2.35,PAINT,AN,.03)
    aboard(M,at,10.6,-1.6,.6,.85,(.7,.7,.68),g0); [potted(M,DT,at,s,-.7,.8,.35,g0,(.06,.063,.07),(.05,.13,.035),False,int(s)) for s in(7.4,10.2)]; signpanel(M,at,19.4,-10.5,2.6,.9,2.2,(.60,.60,.57),g0); [feather(M,at,20.2,t,3.2,(.55,.03,.035),g0,0,1) for t in(-11,-6)]; grate(M,at,9,-6.5,g0,.5)
    y=0; [bar(M,at(18.6,5+i*.32),at(19.6,5+i*.32),g0+3.5-i*.0+(-i*.24),g0+3.5-i*.24,.28,.05,PAINT,(.12,.125,.13),g0) for i in range(14)]; bar(M,at(19.6,5),at(19.6,9.5),g0+4.5,g0+1.1,.05,.05,PAINT,(.12,.125,.13),g0)
hil=plain(HIL,18.17,[('m',(-1,19,-1,4.2),('hip',((0,2.75),(4.2,6.3)),((0,2.75),(4.2,6.3),(14,6.3),(18.2,2.75))),ORS,[op(3.05,4.3,.1,2.35,sill=0,bars=0,**DKF),op(4.35,5.6,.1,2.35,sill=0,bars=0,**DKF),op(5.65,6.85,.1,2.35,sill=0,bars=0,**DKF),op(7.75,9.75,.05,2.35,sill=0,bars=1,**DKF),op(9.85,11.2,.1,2.35,sill=0,bars=0,**DKF),op(11.25,12.6,.1,2.35,sill=0,bars=0,**DKF)],dict(roof=HTL,edge=(.04,.042,.046),ov=.3)),('m',(-1,7.5,4.2,11),('hip',((4.2,6.3),(10.6,2.6)),((0,2.75),(4.2,6.3))),ORS,[],dict(roof=HTL,edge=(.04,.042,.046),ov=.3)),('m',(7.5,22,4.2,15.4),('flat',6.2),pt('363B40'),[w(9.5,.95,3.9,2.0,side='s+',**WTF)],{}),('m',(-1,22,10.6,27),('flat',2.7),ORS,[],{})],_hil)
SCK=fr(1729.51,-2187.31,1709.39,-2181.36)
def _sck(M,DT,at,g0,R,Q,col):
    OC=pt('CFA130',PLASTER); R(0,6.0,-.2,3.95,*OC,.03); R(6.0,20.98,-.2,2.55,*OC,.05); R(6.0,20.98,2.55,2.68,STONE,(.35,.34,.32),.09); R(1.6,4.0,1.35,3.15,PAINT,(.62,.25,.09),.06); C=lambda c,z,r,d,mt:fan(M,[Q(c+r*math.cos(j*math.pi/9),z+r*math.sin(j*math.pi/9),d) for j in range(18)],*mt,g0)
    [C(c,2.35,.42,.08,pt('EDEAE2')) for c in(2.2,3.4)]
    for i in range(6): c=7.2+i*2.35; C(c,1.35,.36,.065,(PAINT,(.05,.04,.03))); C(c,1.35,.30,.075,(GLASS,(.3,.4,.1))); [fan(M,[Q(c+.3*math.cos(a)-.015,1.35+.3*math.sin(a),.085),Q(c+.3*math.cos(a)+.015,1.35+.3*math.sin(a),.085),Q(c-.3*math.cos(a)+.015,1.35-.3*math.sin(a),.085),Q(c-.3*math.cos(a)-.015,1.35-.3*math.sin(a),.085)],PAINT,(.05,.04,.03),g0,True) for a in(.5,1.57,2.6)]; i<5 and i%2==0 and C(c+1.17,1.55,.27,.07,(PAINT,(.75,.74,.70)))
sck=plain(SCK,20.98,[('m',(-1,6,-1,9),('flat',3.95),hb('93503F'),[],dict(edge=(.10,.09,.085))),('m',(-1,29,-1,23),('flat',3.05),hb('93503F'),[],dict(edge=(.10,.09,.085)))],_sck)
SCH=fr(1702.91,-2166.36,1690.76,-2165.14)
def _sch(M,DT,at,g0,R,Q,col):
    CR=(STONE,(.60,.55,.44)); bands(R,12.2,(.5,3.5,6.5),CR,.14,.04); chim(M,DT,at,g0,.7,4.2,10.8,12.8,hb('6F4336'))
sch=plain(SCH,12.21,[('m',(-1,7.6,-1,8.3),('t',(0,7.5),(4,11.7),(8.2,7.3)),hb('8B4B3C'),[w(c,1.15,z,h,bars=1,rails=(1.4,),arch=1,rise=.25,**WTF) for c in(1.5,3.8,6.1) for z,h in((.95,2.0),(4.2,1.9))]+[w(c,1.1,4.2,1.8,side='t+',**WTF) for c in(2,5)],dict(roof=DKT)),('m',(7.6,13,-1,8.4),('flat',8.4),hb('8B4B3C'),[w(c,1.15,z,h,bars=1,rails=(1.4,),arch=1,rise=.25,**WTF) for c in(8.8,11.1) for z,h in((.95,2.0),(4.2,1.9))],{}),('m',(-1,13,8.2,19),('flat',3.3),hb('8B4B3C'),[],{})],_sch)
SCW=fr(1692.92,-2147.02,1699.35,-2092.77); SCO=fr(1717.50,-2160.61,1708.88,-2159.68)
scw=plain(SCW,54.63,[('m',(-1,56,-1,10),('t',(0,4.6),(4.0,7.6),(8.5,4.3)),hb('8B4739'),[w(3.2+i*3.4,2.2,.95,1.8,side='t+',bars=3,rails=(1.2,),**WTF) for i in range(15)],dict(roof=ORT,edge=WHT))])
sco=plain(SCO,8.67,[('m',(-1,10,-1,15),('flat',4.6),hb('8B4739'),[w(1.7,2.2,.95,1.8,bars=3,rails=(1.2,),**WTF),w(6.6,2.2,.95,1.8,bars=3,rails=(1.2,),**WTF)]+[w(3+i*3.6,2.2,.95,1.8,side='s+',bars=3,rails=(1.2,),**WTF) for i in range(3)],{}),('m',(-4,10,15,62),('s',(-3.4,4.2),(2.3,7.0),(7.7,4.4)),hb('8B4739'),[w(18+i*3.6,2.2,.95,1.8,side=sd,bars=3,rails=(1.2,),**WTF) for i in range(12) for sd in('s+','s-')],dict(roof=ORT,edge=WHT))])
PAS=fr(1684.37,-2152.50,1672.88,-2151.10); PBR=hb('7D463B')
def _pas(M,DT,at,g0,R,Q,col):
    CR=(PLASTER,li('D9D2C5')); R(0,11.58,-.2,.5,PAINT,(.045,.043,.04),.05); [R(0,11.58,z,z+.13,*CR,.04) for z in(3.95,4.75,7.75)]
    for i in range(5):
        c=1.35+i*2.22
        for zt in(3.05,6.95):
            f=lambda k,q:(c-(.60+q)*math.cos(math.pi*k/6),zt-.42+(.42+q)*math.sin(math.pi*k/6)); [fan(M,[Q(*p,.05) for p in(f(k,0),f(k+1,0),f(k+1,.24),f(k,.24))][::-1],*CR,g0,True) for k in range(6)]
    for i in(0,1): prism(M,DT,rect(at,4.7,6.9,-.9+.4*i,0),g0-.3,g0+.17*(i+1),*BSN,g0)
    BR=PBR; P=lambda s,z,t:P3(*at(s,t),g0+z); st=[(3.9,8.6),(3.9,9.6),(4.35,9.6),(4.35,10.4),(4.8,10.4),(4.8,11.2),(5.25,11.2),(5.25,11.9),(6.33,11.9),(6.33,11.2),(6.78,11.2),(6.78,10.4),(7.23,10.4),(7.23,9.6),(7.68,9.6),(7.68,8.6)]           # stepped brick dormer in the middle
    [fan_poly(M,[P(s,z,t) for s,z in st[::-1]],BR,g0,r) for t,r in((-.05,0),(.3,1))]; [prism(M,DT,rect(at,a[0]-.04,c[0]+.04,-.10,.35),g0+a[1],g0+a[1]+.09,*CR,g0,under=True) if a[1]==c[1] else fan(M,[P(a[0],a[1],-.05),P(a[0],a[1],.3),P(a[0],c[1],.3),P(a[0],c[1],-.05)],*BR,g0,True) for a,c in zip(st,st[1:])]
    for c in(5.35,6.23): R(c-.27,c+.27,9.2,10.25,PAINT,WHT,.07); R(c-.21,c+.21,9.26,10.19,GLASS,(.3,.4,.2),.09)
    [fan(M,[P(5.79+k*1.75,9.6,.2),P(5.79,11.5,.2),P(5.79,11.5,3.0),P(5.79+k*1.75,9.6,1.0)],*ORT,g0,True) for k in(-1,1)]; [rooflight(M,at,g0,s,s+.7,(1.6,10.9),(2.6,11.85)) for s in(1.6,9.0)]; [chim(M,DT,at,g0,s,5.3,13.6,15.6,PBR) for s in(.5,11.1)]; R(5.5,6.0,3.25,3.65,*CR,.06)
_aw=dict(arch=1,rise=.42,bars=1,rails=(1.25,),lit=.2,frame=WHT)
pas=plain(PAS,11.58,[('m',(-1,11.6,-1,12),('t',(0,8.6),(5.3,14.2),(10.6,8.6)),PBR,[w(1.35+i*2.22,1.2,.85 if i!=2 else .35,2.2 if i!=2 else 2.7,**(_aw if i!=2 else dict(kind='door',color=(.72,.72,.70),arch=1,rise=.42,light=1))) for i in range(5)]+[w(1.35+i*2.22,1.2,4.85,2.1,**_aw) for i in range(5)]+[w(c,1.05,z,2.0,side='s-',**_aw) for c in(3.2,7.4) for z in(.9,4.9)]+[w(5.3,1.0,9.2,1.7,side='s-',**_aw),w(5.3,1.0,4.9,1.9,side='s+',**_aw),w(5.3,1.0,9.2,1.7,side='s+',**_aw)]+[w(1.35+i*2.22,1.1,z,2.0,side='t+',**_aw) for i in(0,1,3,4) for z in(.9,4.9)],dict(roof=ORT,edge=(.04,.04,.045),ov=.25)),('m',(11.6,17,3,18),('s',(11.6,4.6),(13.7,6.8),(15.9,4.2)),PBR,[w(13.0,1.0,.05,2.3,'door',color=(.72,.72,.70),arch=1,rise=.35),w(14.2,.5,1.5,.8,**WTF),w(15.0,.5,1.5,.8,**WTF),w(8,1.1,.9,1.9,side='s+',**_aw)],dict(roof=ORT,edge=(.04,.04,.045),ov=.25)),('m',(-1,17,12,18),('flat',3.2),PBR,[],{})],_pas)
GCF=fr(1704.47,-2269.01,1694.68,-2267.81); GBR=hb('A3492D',BRICK_R)
def _gci(M,DT,at,g0,R,Q,col): R(6.0,6.45,1.7,2.15,LOUVRE,(.08,.085,.09),.03); R(8.55,8.75,2.1,2.35,PAINT,(.8,.8,.78),.08)
gci=plain(GCF,9.86,[('m',(4.6,11,-1,38),('flat',3.3),GBR,[op(7.4,8.4,.05,2.3,sill=0,bars=0,**DKF)],dict(edge=(.05,.052,.058))),('m',(-14,-8.6,-1,38),('flat',3.1),GBR,[w(34,1.1,1.6,.9,side='t+',**DKF)],dict(edge=(.05,.052,.058))),('m',(-8.6,4.6,-1,38),('s',(-8.6,5.7),(-2.5,7.4),(4.6,5.7)),GBR,[op(-6.2,-3.8,.05,2.75,sill=0,bars=0,depth=.9,**DKF),op(-3.6,-1.2,.05,2.75,sill=0,bars=0,depth=.9,**DKF),op(-1.0,1.3,.05,2.75,sill=0,bars=0,depth=.9,**DKF),op(-5,0,.05,2.5,side='t+',sill=0,bars=3,depth=.8,**DKF)],dict(roof=(METAL,(.10,.105,.112)),edge=(.05,.052,.058)))],_gci)
LUC=fr(1670.85,-1986.31,1661.46,-1982.89); LBR=hb('6E6A5C')
def _luc(M,DT,at,g0,R,Q,col):
    R(0,10,6.15,6.4,PAINT,(.075,.08,.076),.08); blade(M,at,5.55,3.5,5.6,.75,(.045,.042,.038),g0); [bar(M,at(5.55+k,-.05),at(5.55+k,-.7),g0+5.9,g0+5.8,.04,.04,PAINT,BKE,g0) for k in(-.25,.25)]; [hoop(M,at,a,-1.1,a+2.4,-1.1,.85,g0,STEEL) for a in(1.8,6.8)]; aboard(M,at,2.6,-2.0,.6,.85,(.55,.55,.53),g0); solid(col,rect(at,1.8,4.2,-1.2,-1.0)); solid(col,rect(at,6.8,9.2,-1.2,-1.0)); [R(a,a+.55,.4,1.5,PAINT,c,-.09) for a,c in((2.0,(.30,.05,.05)),(3.2,(.05,.12,.30)),(6.8,(.10,.10,.11)),(8.2,(.35,.35,.33)))]
_lf=dict(frame=(.075,.08,.076),lit=.4)
luc=plain(LUC,10,[('m',(-1,2,-1,9),('flat',6.3),LBR,[op(.25,1.35,.05,2.5,sill=0,bars=0,depth=.7,**_lf),op(.3,1.9,3.6,5.8,bars=0,**_lf),w(2.5,1.0,.9,1.6,side='s-',**_lf),w(2.5,1.0,3.8,1.5,side='s-',**_lf)],dict(edge=(.075,.08,.076))),('m',(2,10.2,-1,9),('t',(0,6.25),(4.5,8.1),(9,5.9)),LBR,[op(1.6,5.05,.25,2.6,sill=0,bars=2,**_lf),op(2.05,5.05,3.6,5.8,bars=2,**_lf),op(6.0,9.7,.25,2.6,sill=0,bars=2,**_lf),op(6.0,9.7,3.6,5.8,bars=2,**_lf)],dict(roof=GRT,ov=.02,edge=(.075,.08,.076))),('m',(10.2,15,-1,9),('t',(0,6.6),(4.5,10.2),(9,6.4)),hb('8A6A58'),[w(12.2,1.3,1.0,1.4,**WTF),w(12.2,1.3,4.0,1.4,**WTF)],dict(roof=DKT)),('m',(-3,15,9,26),('flat',3.2),LBR,[],{})],_luc)
YSE=fr(1601.31,-1983.14,1612.55,-1985.91)
def _yse(M,DT,at,g0,R,Q,col):
    WB=hb('EFEFEF'); R(0,11.58,-.2,.55,CONCRETE,(.27,.28,.285),.03); block(M,at,-.02,11.6,-.35,0,2.72,3.6,PAINT,(.037,.04,.044),g0); awn(M,at,(3.2,-.35),(9.0,-.35),2.75,.5,.12,(.03,.032,.036),g0); [bar(M,at(s,-.35),at(s,-.85),g0+3.65,g0+3.85,.04,.04,PAINT,BKE,g0) for s in(3.4,5.8,8.6)]; R(1.0,2.8,.85,2.35,PAINT,(.30,.22,.17),.04); R(1.1,2.7,.95,2.25,PAINT,(.45,.28,.22),.05); R(7.55,7.8,4.4,5.1,PAINT,(.05,.05,.055),.12); [R(11.05,11.3,z,z+.34,PAINT,c,.05) for z,c in((1.5,(.7,.7,.7)),(1.9,(.05,.15,.42)))]; [hoop(M,at,.8+i*.6,-1.5,.8+i*.6,-2.0,.5,g0,STEEL) for i in range(3)]; bar(M,at(0,-.2),at(11.58,-.2),g0+7.75,g0+7.75,.12,.18,PAINT,(.02,.022,.024),g0)
yse=plain(YSE,11.58,[('m',(-1,13,-1,9.5),('t',(0,8.0),(4.5,11.5),(9.5,7.5)),hb('9E5B48'),[op(3.95,6.35,.12,2.62,sill=0,bars=2,frame=BKE,lit=.6),op(7.15,9.55,.12,2.62,sill=0,bars=2,frame=BKE,lit=.6),w(1.5,1.1,4.5,1.65,bars=1,**WTF),w(4.4,1.1,4.5,1.7,bars=1,rails=(1.25,),**WTF),w(6.6,1.1,4.5,1.7,bars=1,rails=(1.25,),**WTF),w(9.8,1.1,4.5,1.7,**WSH),w(4.5,.6,9.0,.9,side='s+',arch=1,rise=.3,**WTF)],dict(roof=DKT,edge=(.022,.024,.026),ov=.2)),('m',(-1,13,9.5,20),('flat',3.3),hb('9E5B48'),[],{}),('m',(-1,13,20,36),('flat',3.0),hb('9E5B48'),[],{})],_yse)
D04=fr(1162.99,-1975.94,1171.02,-1975.92)
def _d04(M,DT,at,g0,R,Q,col):
    C=lambda c,z,r,d,mt:fan(M,[Q(c+r*math.cos(j*math.pi/9),z+r*math.sin(j*math.pi/9),d) for j in range(18)],*mt,g0); C(4.0,7.3,.40,.03,(PAINT,BKE)); C(4.0,7.3,.31,.05,(GLASS,(.3,.4,.2)))
    for s in(1.2,6.8): parasol(M,at,s,-3.2,2.0,2.9,(.03,.03,.034),g0,4,(.05,.05,.055)); [seats(M,at,s+k,-3.2+k*.9,g0,(.06,.06,.065)) for k in(-.9,.9)]
    solid(col,rect(at,-.4,8.4,-4.4,-2.0)); [pot(M,at,s,-.65,.32,.85,(.16,.085,.045),g0) for s in(3.0,5.0)]; aboard(M,at,-1.0,-3.8,.6,1.0,(.04,.04,.045),g0); disc(M,at,g0,.05,-.45,3.5,.30,(PAINT,(.03,.03,.034))); R(7.4,7.8,1.3,2.1,PAINT,(.50,.05,.05),.04); y=ground(*at(9.6,-.2)); [bar(M,at(8.2,-.2),at(11.2,-.2),y+.1+i*.2,y+.1+i*.2,.04,.14,PAINT,(.03,.03,.034),g0) for i in range(9)]; solid(col,[at(8.2,-.2),at(11.2,-.2)])
    f=face(M,at(0,17),at(0,0),g0)[0]; f(15.6,16.3,1.2,2.2,PAINT,WHT,.04)
_db=dict(arch=1,rise=.14,frame=BKE,lit=.3)
d04=plain(D04,8.03,[('m',(-1,8.6,-1,14),('s',(0,6.2),(4.0,9.1),(8.03,6.2)),hb('8B5449'),[op(.95,2.45,.95,2.35,bars=1,**_db),op(3.45,4.6,.05,2.4,sill=0,bars=0,**_db),op(5.6,7.1,.95,2.35,bars=1,**_db)]+[w(c,.95,3.75,1.6,**_db) for c in(1.75,4.0,6.25)]+[w(c,.95,.8,1.8,side='s-',**_db) for c in(5.5,8.0,10.5)]+[w(2.4,1.8,.95,1.3,side='s-',**_db)]+[w(c,.95,3.75,1.6,side='s-',**_db) for c in(4,8)],dict(roof=DKT,edge=(.86,.86,.84),ov=.22,mats={'s+':(PAINT,li('D3D5D4'))})),('m',(8,12,7,15),('t',(7.5,4.6),(11,6.7),(14.5,4.6)),(PAINT,li('ECECE8')),[w(9.8,.6,3.4,.6,**DKF)],dict(roof=DKT,edge=WHT)),('m',(-2,12,14,19),('flat',3.0),(PAINT,li('ECECE8')),[],{})],_d04)
RTH=fr(1026.64,-1923.84,1020.87,-1923.50)
def _rth(M,DT,at,g0,R,Q,col):
    TB=(WOOD,li('2B221D')); CR=hb('D5CFC2'); block(M,at,2.6,5.1,-.75,.05,2.75,5.1,*TB,g0); f=face(M,at(2.6,-.75),at(5.1,-.75),g0)[0]; [(f(a,a+.95,3.25,4.65,PAINT,WHT,.02),f(a+.06,a+.89,3.31,4.59,GLASS,(.3,.4,.25),.04)) for a in(.2,1.35)]; R(0,5.78,-.2,.6,PAINT,(.018,.018,.021),.04); sgable(M,DT,at,g0,5.78,5.6,8.7,4,CR,(STONE,(.4,.39,.35)),-.06,.3)
    f=face(M,at(5.8,-2.4),at(10.1,-2.4),g0)[0]; f(0,4.3,-.2,.7,PAINT,(.018,.018,.021),.03); [R(c-.12,c+.12,1.7,2.0,PAINT,(.03,.03,.033),.12) for c in(.35,2.15)]
    signpanel(M,at,12.5,-15,1.1,.4,2.6,(.68,.67,.63),g0); [hedgebox(M,DT,at,a,c,-6.4,-5.7,.6,(.05,.11,.03),g0,int(a)+5) for a,c in((-.5,4.2),(6.2,9.8))]
    for s in(5.0,10.6): p=rect(at,s-.25,s+.25,-6.3,-5.8); y=ground(*at(s,-6)); prism(M,DT,p,y-.2,y+1.3,*hb('7D4B3B'),g0,PLS); post(M,at(s,-6.05),y+1.3,y+1.62,.28,*PLS,g0); solid(col,p)
rth=plain(RTH,5.78,[('m',(-1,5.8,-1,15),('s',(0,5.7),(2.9,8.3),(5.8,5.7)),hb('D5CFC2'),[op(.5,1.6,.05,2.35,'door',color=(.70,.69,.66),arch=1,rise=.5),op(2.9,4.8,.75,2.5,bars=1,arch=1,rise=.5,**WTF)]+[w(c,1.0,.9,1.4,side='s-',**WTF) for c in(3,7,11)],dict(roof=(TILE,(.13,.105,.085)),edge=(.09,.09,.09),ov=.02)),('m',(5.8,12,-4,15.5),('flat',5.2),pt('B8B0A0',PLASTER),[w(8,1.15,1.0,1.25,bars=1,**WTF)]+[w(c,.9,3.2,1.4,side='s+',**WTF) for c in(1,5,9,12.5)]+[w(6,1.8,.05,2.2,side='s+',sill=0,bars=1,**WTF)],{}),('m',(-1,12,14.8,34),('flat',2.7),pt('B8B0A0',PLASTER),[],{})],_rth)
# ---------- filling station and business park, all built after the height scan
LUK=fr(1075.94,-2012.45,1071.57,-2045.18)
def luk(g,M0,DT,g0,zb,col):
    """filling-station shop: a long barrel of dark ribbed metal with pale ends, glazed in the middle"""
    M=M0; at=frame(*LUK); L=33.0; D=6.2; r=D/2; RB=(PAINT,li('3B3E40')); LG_=(PAINT,li('C7C9CA')); n=12; pr=[(0,-.4),(0,2.75)]+[(r-r*math.cos(math.pi*i/n),2.75+r*math.sin(math.pi*i/n)) for i in range(1,n)]+[(D,2.75),(D,-.4)]; X=lambda s,p:P3(*at(s,p[0]),g0+p[1])
    for p,q in zip(pr,pr[1:]): fan(M,[X(0,p),X(L,p),X(L,q),X(0,q)],*RB,g0,True)
    for k in range(int(L/.55)):
        s=.2+k*.55
        for p,q in zip(pr,pr[1:]): fan(DT,[P3(*at(s+a,(u[0]-r)*1.012+r),g0+(u[1]*1.006)) for a,u in((0,p),(.13,p),(.13,q),(0,q))],PAINT,(.075,.08,.085),g0,True)
    for s,o in((-.02,0),(L+.02,1)): fan(M,[X(s,p) for p in pr],*LG_,g0,True); fan(M,[P3(*at(s+(.03 if o else -.03),(p[0]-r)*.0+p[0]),g0+p[1]) for p in pr[1:-1]],PAINT,li('D8DADB'),g0,True)
    R=face(M,at(0,0),at(L,0),g0)[0]; block(M,at,9.4,23.6,-.35,.9,0,5.0,PAINT,(.018,.02,.023),g0); f=face(M,at(9.4,-.35),at(23.6,-.35),g0)[0]
    [f(.12+i*2.33,2.33+i*2.33,2.9,4.85,GLASS,(.3,.4,.45),.03) for i in range(6)]; [f(.12+i*2.33,2.33+i*2.33,.1,2.7,GLASS,(.3,.4,.6),.03) for i in range(6)]; f(7.07,7.13,.1,2.4,PAINT,(.25,.26,.27),.06); f(5.95,8.25,2.4,2.5,PAINT,(.25,.26,.27),.06)
    R(3.0,7.2,1.2,2.3,PAINT,(.02,.021,.024),.05); R(3.1,7.1,1.3,2.2,GLASS,(.3,.4,.3),.07); R(3.4,5.2,3.0,3.95,PAINT,(.02,.021,.024),.55-.45); R(28.4,29.4,.05,2.25,DOOR,(.02,.021,.024),.05); solid(col,g); return 1
def canopy(g,M,DT,g0,zb,col):
    """pump canopy with round ends on black columns, three pumps"""
    at=frame(*fr(1080.9+1.19,-2035.6+8.92,1080.9-1.19,-2035.6-8.92)); r=4.0; L=18.0; n=10; ring=[(r+r*math.cos(math.pi/2+math.pi*i/n),r*math.sin(math.pi/2+math.pi*i/n)) for i in range(n+1)]+[(L-r+r*math.cos(-math.pi/2+math.pi*i/n),r*math.sin(-math.pi/2+math.pi*i/n)) for i in range(n+1)]; q=orient(Polygon([at(*p) for p in ring])); prism(M,DT,q,g0+4.5,g0+5.6,PAINT,li('36393B'),g0,(PAINT,(.10,.105,.11)),True)
    co=[at(*p) for p in ring]; P_=co+co[:1]
    for a,b in zip(P_,P_[1:]):
        m_=max(1,round(math.dist(a,b)/.5)); [post(DT,(a[0]+(b[0]-a[0])*i/m_,a[1]+(b[1]-a[1])*i/m_),g0+4.52,g0+5.58,.09,PAINT,(.075,.08,.085),g0) for i in range(m_)]
    for s in(4.2,13.8):
        for t in(-1.9,1.9): p=at(s,t); post(M,p,g0-.2,g0+4.5,.36,PAINT,(.016,.017,.02),g0); solid(col,[p,(p[0]+.3,p[1]),(p[0]+.3,p[1]+.3)])
    for s in(5.6,9.0,12.4): k=rect(at,s-.75,s+.75,-.35,.35); prism(M,DT,k,g0-.1,g0+1.95,PAINT,(.05,.052,.058),g0,under=False); f=face(M,at(s-.75,-.35),at(s+.75,-.35),g0)[0]; f(.12,.72,.9,1.7,PAINT,(.45,.46,.47),.02); f(.8,1.4,1.1,1.6,GLASS,(.3,.4,.6),.02); prism(M,DT,k.buffer(.35,join_style=2),g0-.1,g0+.14,CONCRETE,(.45,.45,.43),g0); solid(col,k)
    return 1
CHC=(CONCRETE,(.075,.080,.085)); CWH=(CONCRETE,(.66,.67,.66)); CGR=(CONCRETE,(.115,.118,.122)); CBR=(CONCRETE,(.165,.150,.135)); GDK=dict(color=(.022,.024,.027))
def stair(M,at,g0,s0,s1,t,h):
    """steel stair along a wall"""
    G=(.42,.44,.45); n=int(h/.2); [bar(M,at(s0+(s1-s0)*i/n,t-1.0),at(s0+(s1-s0)*i/n,t-.05),g0+h*i/n,g0+h*i/n,.27,.04,PAINT,G,g0) for i in range(n)]; [bar(M,at(s0,t-k),at(s1,t-k),g0+z,g0+h+z,.05,.05 if z else .22,PAINT,G,g0) for k in(.05,1.0) for z in(0,1.0)]; prism(M,M,rect(at,s1,s1+1.3,t-1.05,t),g0+h-.05,g0+h+.02,PAINT,G,g0,under=True); [post(M,at(s1+a,t-1.0),g0,g0+h+1.0,.07,PAINT,G,g0) for a in(.05,1.25)]
def units(side,c0,step,n,dark=GDK,up=True,lit=.25):
    """business units: roll-up door, glazed door and a ribbon window above each"""
    o=[]
    for i in range(n): c=c0+i*step; o+=[w(c-1.6,3.6,.05,3.4,'garage',side=side,**dark),w(c+2.2,1.9,.05,2.5,side=side,sill=0,bars=1,frame=BKE,lit=lit)]+([w(c+.4,5.2,4.4,1.1,side=side,bars=3,frame=BKE,lit=lit)] if up else [])
    return o
JYS=fr(1092.14,-2081.14,1085.45,-2093.98)
def _jys(M,DT,at,g0,R,Q,col):
    stair(M,at,g0,3.0,8.6,0,3.6); f=face(M,at(-5,30),at(-5,2),g0)[0]; [f(5+i*4,9+i*4,3.8,8.2,PAINT,c,.05) for i,c in enumerate(((.05,.13,.36),(.68,.67,.64),(.35,.36,.35),(.55,.42,.12)))]; [bar(M,at(s,-1.6),at(s+2.2,-1.6),g0+.2,g0+.2,.05,2.0,PAINT,c,g0) for s,c in((-3.5,(.05,.15,.42)),(-1.0,(.70,.70,.68)))]; rail(M,[(-5,-1.7),(13,-1.7)],at,2.0,g0,tint=(.03,.03,.034),mids=(.12,.25,.38,.5,.62,.75,.88),col=col)
jys=plain(JYS,14.48,[('m',(14.5,31,-24,0),('flat',7.5),CWH,[w(-20,.9,.5,2.2,side='s-',**DKF)]+[w(c,.9,z,2.2,**DKF) for c in(24.6,27.4) for z in(.4,4.0)]+[w(-20,2.2,.05,2.5,side='s+',sill=0,**DKF),w(-20,2.2,4.0,2.6,side='s+',**DKF),w(-14,3.5,4.0,2.0,side='s+',bars=2,**DKF),w(-6,5.0,.05,3.0,side='s+',sill=0,bars=3,**DKF)],dict(edge=(.05,.052,.058))),('m',(30.0,35,8,23),('flat',9.6),CHC,[w(12,.5,3.0,2.4,**DKF)],dict(edge=(.05,.052,.058))),('m',(-6,30.4,-1,42),('flat',9.2),CHC,[w(1.4,1.0,.05,2.2,'door',**GDK),w(10,1.0,3.65,2.1,'door',**GDK),w(34,3.6,.05,3.4,'garage',side='s-',**GDK),w(24,1.0,.05,2.2,'door',side='s-',**GDK),w(27,7.0,.05,3.2,side='s+',sill=0,bars=4,**DKF),w(35,5.0,.05,3.2,side='s+',sill=0,bars=3,**DKF)],dict(edge=(.05,.052,.058),mats={'s-':CWH,'s+':CWH}))],_jys)
AHH=fr(1040.58,-2123.19,1099.15,-2153.03)
def _ahh(M,DT,at,g0,R,Q,col):
    LB=(PAINT,li('3E8ED0')); R(20.5,65.7,7.2,7.65,*LB,.05); R(44,54,8.2,9.3,PAINT,li('3E8ED0'),.06) ; R(1.5,4.3,8.0,9.0,PAINT,(.05,.052,.058),.05); prism(M,DT,rect(at,-2.0,8.6,-2.0,.05),g0+3.05,g0+3.6,PAINT,li('F2F2EE'),g0,under=True); prism(M,DT,rect(at,-2.0,.05,.05,7),g0+3.05,g0+3.6,PAINT,li('F2F2EE'),g0,under=True); G=(.42,.44,.45)
    for s in(33.5,38,42.5,47): [post(M,at(s,-1.4-k),g0-.1,g0+8.5,.10,PAINT,G,g0) for k in(0,1.1)]
    [bar(M,at(33.5,-1.4),at(47,-1.4),g0+z,g0+z,.07,.07,PAINT,G,g0) for z in(4.0,6.2,8.4)]; f=face(M,at(33.5,-1.45),at(47,-1.45),g0)[0]; f(.3,11.0,4.1,7.2,PAINT,(.52,.55,.52),.02); f(11.1,13.4,4.1,7.4,PAINT,(.05,.12,.34),.02); solid(col,rect(at,33.4,33.7,-2.6,-1.3)); solid(col,rect(at,46.9,47.2,-2.6,-1.3)); stair(M,at,g0,56.0,61.0,0,3.9)
ahh=plain(AHH,65.74,[('m',(65.7,79,20,38),('flat',8.2),CWH,[w(71,3.6,.05,3.6,'garage',**GDK),w(75.5,1.0,.05,2.2,'door',**GDK)],dict(edge=(.05,.052,.058))),('m',(-9,65.8,-1,38),('flat',9.7),CWH,[op(.4,7.8,.05,3.0,sill=0,bars=4,**DKF),op(.4,7.8,3.65,6.4,sill=0,bars=4,**DKF),w(3,5.0,.05,3.0,side='s-',sill=0,bars=2,**DKF),w(3,5.0,3.65,2.75,side='s-',sill=0,bars=2,**DKF),op(9.6,11.4,2.0,3.1,**DKF),op(12.6,13.6,.05,2.25,'door',**GDK),op(18.0,19.0,.05,2.25,'door',**GDK),op(19.6,25.6,.05,3.05,sill=0,bars=4,**DKF),op(27.5,33.0,.05,3.25,sill=0,bars=3,**DKF),op(36.5,44.5,.05,3.25,sill=0,bars=5,**DKF),op(61.0,62.0,3.95,6.0,'door',**GDK)]+[w(c,1.0,.05,2.2,'door',side='t+',**GDK) for c in(10,35,58)],dict(edge=(.05,.052,.058)))],_ahh)
SPE=fr(1091.61,-2207.04,1037.99,-2311.59); ARK=fr(1086.36,-2258.68,1099.77,-2265.35)
spe=plain(SPE,117.49,[('m',(-1,119,-1,37),('flat',7.0),CGR,units('t-',6,11.6,10)+units('t+',6,11.6,10)+[w(c,5,1.0,1.4,side='s-',bars=3,**DKF) for c in(6,16,27)],dict(edge=(.05,.052,.058)))])
ark=plain(ARK,14.97,[('m',(-3,36,-1,21),('flat',5.8),CBR,[op(1.0,5.6,.9,2.4,bars=2,**DKF),op(7.0,9.2,.05,2.6,sill=0,bars=1,**DKF),op(10.0,14.0,.9,2.4,bars=2,**DKF),w(6,1.9,.05,2.5,side='s+',sill=0,**DKF),w(12,4.5,.9,1.5,side='s+',bars=2,**DKF),w(7,4.5,.9,1.5,side='s-',bars=2,**DKF),w(15,1.9,.05,2.5,side='s-',sill=0,**DKF)],dict(edge=(.05,.052,.058))),('m',(-3,36,21,149),('flat',7.0),CGR,units('s-',28,11.6,11)+units('s+',28,11.6,11),dict(edge=(.05,.052,.058)))],lambda M,DT,at,g0,R,Q,col:(R(1.0,8.0,4.4,5.3,PAINT,(.022,.024,.027),.06),))
# ---------- south and east: farmhouse, youth club, chapel, farm shop, castle
SPA=fr(1851.21,-1710.42,1850.34,-1733.13)
def _spa(M,DT,at,g0,R,Q,col):
    FR=hb('7B5445'); PLN=(PAINT,li('3B3E40')); [R(a,c,-.2,.45,*PLN,.03) for a,c in((0,3.2),(4.4,8.6),(11.8,13.2),(14.4,22.72))]; R(0,22.72,4.0,4.45,*FR,.03); bar(M,at(-.2,-.3),at(22.9,-.3),g0+4.5,g0+4.5,.14,.18,PAINT,WHT,g0); [R(.1+i*.35,.27+i*.35,4.2,4.4,*FR,.07) for i in range(64)]
    for c in(3.8,13.8):
        for k in range(8): a0,a1=[math.pi*i/8 for i in(k,k+1)]; q=lambda a,r:Q(c-r*math.cos(a),1.9+r*math.sin(a),.05); fan(M,[q(a1,.55),q(a0,.55),q(a0,.80),q(a1,.80)],*FR,g0,True)
    for k in range(8): a0,a1=[math.pi*i/8 for i in(k,k+1)]; q=lambda a,r:Q(10.2-r*math.cos(a),2.45+.42*r*math.sin(a),.05); fan(M,[q(a1,1.55),q(a0,1.55),q(a0,1.85),q(a1,1.85)],*FR,g0,True)
    for c in(3.6,8.6,14.4,19.4):                                           # white dormers on the wall
        P=lambda s,t,z:P3(*at(c+s,t),g0+z); block(M,at,c-1.0,c+1.0,.0,2.6,4.45,6.15,PAINT,li('EBEAE2'),g0); fan(M,[P(1.0,0,6.15),P(-1.0,0,6.15),P(0,0,7.35)],PAINT,li('EBEAE2'),g0,True); [fan(M,[P(k*1.2,-.2,5.95),P(k*1.2,2.9,5.95),P(0,3.7,7.42),P(0,-.2,7.42)],*ORT,g0,True) for k in(-1,1)]; R(c-.62,c+.62,4.75,6.05,PAINT,(.03,.03,.034),.03); [R(c+x,c+x+.52,4.83,5.97,GLASS,(.3,.4,.2),.05) for x in(-.56,.04)]; post(M,at(c,-.15),g0+7.4,g0+7.8,.06,PAINT,(.05,.05,.055),g0)
    prism(M,DT,rect(at,10.6,11.4,3.6,4.4),g0+7.5,g0+8.5,PAINT,li('2E3032'),g0); [R(s-.1,s+.1,2.0,2.35,PAINT,(.03,.03,.033),.14) for s in(2.95,4.6,13.0,14.6)]
    # brick arch and low walls by the road
    for s in(-2.6,.2): p=rect(at,s-.35,s+.35,-9.3,-8.6); y=ground(*at(s,-9)); prism(M,DT,p,y-.2,y+2.6,*hb('8D5544'),g0); solid(col,p)
    y=ground(*at(-1.2,-9)); prism(M,DT,rect(at,-2.95,.55,-9.3,-8.6),y+2.1,y+2.7,*hb('8D5544'),g0,under=True); [fan(M,[P3(*at(a,t),y+2.68),P3(*at(b,t),y+2.68),P3(*at(b,-8.95),y+3.25),P3(*at(a,-8.95),y+3.25)],*ORT,g0,True) for a,b in((-3.2,.8),) for t in(-9.6,-8.3)]
    for s in(8.0,12.4): p=rect(at,s-.18,s+.18,-7.5,-1.0); y=ground(*at(s,-4)); prism(M,DT,p,y-.2,y+.8,*hb('8D5544'),g0,PLS); solid(col,p); [pot(M,at,s,t,.2,1.25,(.55,.53,.48),g0) for t in(-7.2,-1.3)]
_sf=dict(frame=(.05,.045,.04),lit=.2)
spa=plain(SPA,22.72,[('m',(-1,24,-1,8.0),('hip',((0,4.55),(4,8.3),(8.0,5.4)),((0,4.55),(3.6,8.3),(19.1,8.3),(22.72,4.55))),(PAINT,li('EBEAE2')),[w(2.7-1.1,.6,1.5,.6,**_sf),w(3.8,1.0,.05,2.35,'door',color=li('5A3B28'),arch=1,rise=.5),w(6.4,1.9,1.0,1.5,bars=2,**_sf),w(10.2,3.0,.05,2.95,sill=0,bars=0,arch=1,rise=.55,depth=2.4,frame=(.06,.05,.045),lit=0),w(13.8,1.0,.05,2.35,'door',color=li('5A3B28'),arch=1,rise=.5),w(15.5,.55,1.4,.75,**_sf),w(17.6,1.9,1.0,1.5,bars=2,**_sf),w(20.4,1.9,1.0,1.5,bars=2,**_sf),w(3,1.6,1.0,1.4,side='s-',bars=2,**_sf),w(5.6,1.6,1.0,1.4,side='s-',bars=2,**_sf)],dict(roof=ORT,edge=WHT,ov=.35)),('m',(-1,7.6,8.0,20),('s',(0,4.0),(3.8,6.6),(7.6,4.0)),(PAINT,li('EBEAE2')),[w(11,1.6,1.0,1.4,side='s-',bars=2,**_sf),w(15,1.6,1.0,1.4,side='s-',bars=2,**_sf)],dict(roof=ORT,edge=WHT)),('m',(16,24,8.0,21),('s',(16,4.0),(19.4,6.6),(22.8,4.0)),(PAINT,li('EBEAE2')),[],dict(roof=ORT,edge=WHT)),('m',(-1,24,8.0,22),('flat',2.9),(PAINT,li('EBEAE2')),[],{})],_spa)
CHI=fr(2172.02,-1457.37,2182.76,-1439.29); CWD=(WOOD,(.085,.065,.050))
def _chi(M,DT,at,g0,R,Q,col):
    R(17.6,20.4,3.9,5.4,PAINT,(.80,.81,.80),.05); R(17.7,20.3,4.0,5.3,PAINT,(.62,.72,.60),.06); R(2.4,4.0,1.1,2.1,PAINT,WHT,.08); R(2.5,3.9,1.2,2.0,GLASS,(.5,.55,.5),.10); f=face(M,at(-10.7,-4.9),at(0,-4.9),g0)[0]; [f(.05,10.65,.15+i*.2,.17+i*.2,PAINT,(.03,.025,.02),.01) for i in range(16)]
    G=(PAINT,(.42,.44,.45)); prism(M,DT,rect(at,21.0,22.6,.6,2.4),g0+3.35,g0+3.43,*G,g0,under=True); [post(M,at(22.5,t),g0-.1,g0+4.4,.08,*G,g0) for t in(.7,2.3)]; [bar(M,at(21.05,2.4+i*.27),at(22.5,2.4+i*.27),g0+3.3-i*.2,g0+3.3-i*.2,.26,.05,*G,g0) for i in range(17)]; [bar(M,at(s,2.4),at(s,7.0),g0+z,g0+z-3.4,.05,.05,*G,g0) for s in(21.05,22.55) for z in(3.4,4.4)]
    hedgebox(M,DT,at,-10.5,-1.0,-6.6,-5.7,.7,(.05,.12,.03),g0,7); rail(M,[(21.4,-.2),(31,-.2)],at,1.8,g0,tint=(.40,.42,.43),mids=(.12,.3,.5,.7,.88),col=col); bar(M,at(25,-.3),at(26.4,-.3),ground(*at(25,0))+.6,ground(*at(26,0))+.6,.03,.9,PAINT,(.05,.15,.42),g0)
    rooflight(M,at,g0,-7.5,-6.6,(1.2,7.75),(2.3,8.9))
_cs=[w(c,.55,.5,1.8,**DKF) for c in(17.5-10.7,24.5-10.7,26-10.7,29.4-10.7)]+[w(c-10.7,.55,3.8,1.6,**DKF) for c in(5.2,8.2,9.5,18.2,21.5,23.0,27.4)]
chi=plain(CHI,21.03,[('m',(-11,21.1,0,7.4),('t',(0,6.2),(3.7,9.9),(7.4,6.2)),pt('484B4D',CONCRETE),[w(1.1,1.8,.05,2.3,sill=0,bars=1,depth=.7,**DKF),w(3.9-.4+1.2,.9,.05,2.2,sill=0,**DKF)]+_cs+[w(2.2,1.0,3.9,2.1,side='s-',**DKF),w(1.5,1.0,3.45,2.1,'door',side='s+',color=(.05,.052,.058)),w(1.5,1.0,.05,2.1,'door',side='s+',color=(.05,.052,.058))],dict(roof=(METAL,(.15,.155,.165)),edge=(.05,.052,.058),mats={'s+':pt('8F9290',CONCRETE)})),('m',(-11,.1,-6,0),('flat',3.25),CWD,[op(-9.6,-1.4,2.35,2.95,bars=5,**DKF)],dict(edge=(.04,.042,.046))),('m',(-11,.3,7.4,21),('flat',3.2),CWD,[w(12,3.0,.9,1.4,side='s-',bars=2,**DKF)],dict(edge=(.04,.042,.046)))],_chi)
KAP=fr(2282.24,-1828.66,2281.26,-1831.16)
def kap(g,M0,DT,g0,zb,col):
    """chapel of Saint Anthony: pale rendered walls, slate roof with a round-off at the back, white pediment"""
    M=Fine(M0,1.0,1.4); at=frame(*KAP); L=2.68; WL=(PLASTER,li('CDD2D2')); FT=(PLASTER,li('8E969C')); TR=(PAINT,(.78,.79,.78)); SL=(SLATE,(.095,.105,.12)); P=lambda s,t,z:P3(*at(s,t),g0+z); ez,rz=3.0,4.55
    pts=[(0,0),(L,0),(L,3.0),(1.9,3.75),(.8,3.75),(0,3.0)]; prism(M,DT,orient(Polygon([at(*p) for p in pts])),g0-.3,g0+ez,*WL,g0); solid(col,g); R,Q,N=face(M,at(0,0),at(L,0),g0)
    prism(M,DT,orient(Polygon([at(L/2+(s-L/2)*1.04,t+(.05 if t>1 else -.05)) for s,t in pts])),g0-.3,g0+.45,*FT,g0); fan(M,[P(0,-.01,ez),P(L,-.01,ez),P(L/2,-.01,rz-.1)][::1],*WL,g0,True)
    R(.80,1.88,0,2.25,*TR,.10); R(.87,1.81,.05,2.15,DOOR,li('4A3324'),.12); [fan(M,[Q(c,1.45,.14),Q(c+.12,1.62,.14),Q(c,1.79,.14),Q(c-.12,1.62,.14)],GLASS,(.3,.4,.5),g0,True) for c in(1.1,1.58)]; R(.78,1.90,2.42,2.80,PAINT,(.30,.31,.32),.03); R(.83,1.85,2.47,2.75,*PLS,.05); R(-.1,L+.1,ez-.08,ez+.08,*TR,.12); fan(M,[Q(L/2-.24,3.5,.05),Q(L/2+.24,3.5,.05),Q(L/2,3.85,.05)],*TR,g0,True)
    for k in(-1,1): x=L/2+k*(L/2+.22); fan(M,[P(x,-.22,ez-.05),P(x,3.05,ez-.05),P(L/2,2.6,rz),P(L/2,-.22,rz)],*SL,g0,True); bar(M,at(x,-.24),at(L/2,-.24),g0+ez-.12,g0+rz-.08,.08,.18,*TR,g0)
    e=[(L+.22,3.05),(2.05,3.97),(.63,3.97),(-.22,3.05)]; [fan(M,[P(*a,ez-.05),P(*b,ez-.05),P(L/2,2.6,rz)],*SL,g0,True) for a,b in zip(e,e[1:])]; bar(M,at(L/2,-.22),at(L/2,2.6),g0+rz-.02,g0+rz-.02,.18,.08,PAINT,(.45,.47,.48),g0)
    for a,b in((at(L,0),at(L,3)),(at(0,3),at(0,0))): f=face(M,a,b,g0)[0]; f(1.1,1.95,1.75,2.4,*TR,.03); f(1.17,1.88,1.82,2.33,GLASS,(.3,.4,.3),.05)
    post(M,at(L/2,-.1),g0+rz,g0+rz+.55,.05,PAINT,(.05,.05,.055),g0); bar(M,at(L/2-.16,-.1),at(L/2+.16,-.1),g0+rz+.33,g0+rz+.33,.05,.05,PAINT,(.05,.05,.055),g0); hedgebox(M,DT,at,-1.4,4.1,4.6,5.6,1.3,(.07,.12,.03),g0,4); return 1
DOU=fr(2326.90,-1818.15,2303.46,-1810.72); DBR=hb('785245')
def _dou(M,DT,at,g0,R,Q,col):
    CO=(PAINT,li('26282A')); TB=(WOOD,li('7B5D45')); R(11.0,11.4,.05,2.65,PAINT,li('5A4335'),.05); chim(M,DT,at,g0,24.0,3.7,6.0,7.9,hb('7D4B3B')); C=lambda c,z,r,d,mt:fan(M,[Q(c+r*math.cos(j*math.pi/9),z+r*math.sin(j*math.pi/9),d) for j in range(18)],*mt,g0); C(9.2,2.78,.30,.04,(PAINT,WHT)); C(9.2,2.78,.22,.06,(GLASS,(.3,.4,.3)))
    for s in(13.8,15.7,17.6,19.5): block(M,at,s-.06,s+.06,-1.0,0,0,2.45,WOOD,li('6B4E38'),g0)
    prism(M,DT,rect(at,13.6,19.75,-1.25,0),g0+2.45,g0+2.62,*CO,g0,under=True); [vends(R,a,1.55,2.05,c,.75) for a,c in((13.95,(.45,.46,.46)),(15.85,(.10,.105,.11)),(17.75,(.45,.46,.46)))]; [block(M,at,a,a+1.55,-.75,0,0,2.05,PAINT,(.12,.125,.13),g0) for a in(13.95,15.85,17.75)]
    prism(M,DT,rect(at,20.1,22.5,-2.2,0),g0+2.5,g0+2.65,*DKT,g0,(PAINT,(.2,.15,.1)),True); [post(M,at(s,-2.1),g0-.1,g0+2.5,.13,*TB,g0) for s in(20.2,22.4)]; [bar(M,at(22.4,-2.0),at(22.4,-.1),g0+.3+i*.35,g0+.3+i*.35,.05,.12,*TB,g0) for i in range(6)]; R(20.2,22.4,2.75,3.35,*CO,.05); [R(s-.03,s+.03,2.3,2.9,PAINT,(.03,.03,.033),.04) for s in(2.0,6.5,12.0)]
    table(M,DT,at,17.0,-4.6,g0); solid(col,rect(at,16.1,17.9,-5.4,-3.8)); solid(col,rect(at,13.8,19.6,-1.1,0)); p=rect(at,8.6,9.8,-.95,-.75); prism(M,DT,p,g0-.1,g0+.7,*DBR,g0)
    for a,c,t in((1.0,3.6,(.80,.81,.81)),(4.2,7.0,(.05,.12,.26))): bar(M,at(-a-1.5,3.0+a*.0),at(-c-1.5,3.0),g0+.4,g0+.4,.05,1.3,PAINT,t,g0); [post(M,at(-x-1.5,3.0),g0-.1,g0+1.8,.09,*TB,g0) for x in(a,c)]
    solid(col,[at(-2.5,3),at(-8.5,3)]); [stone(M,at,s,s+2.4,-10.5,-10.2,.18,g0,WOOD,(.16,.11,.08)) for s in(1,4.5,16,19.5)]
_dw=dict(arch=1,rise=.16)
dou=plain(DOU,24.59,[('m',(-1,26,-1,7.6),('t',(0,3.6),(3.75,6.9),(7.5,3.5)),DBR,[w(4.0,1.0,.05,2.15,sill=0,bars=0,**_dw,**DKF),w(9.2,1.0,.05,2.15,'door',color=(.58,.59,.58),**_dw),w(12.4,.75,1.2,.75,**DKF),w(21.3,1.3,.05,2.1,'garage',color=(.05,.052,.058)),w(3.75,1.5,4.2,.8,side='s-',**DKF),w(3.75,1.1,4.1,1.0,side='s+',**WTF)],dict(roof=(TILE,(.032,.034,.038)),edge=(.05,.05,.055),mats={'s-':(WOOD,li('7B5D45'))})),('m',(-1,26,7.5,17),('flat',2.9),(PAINT,li('2E3033')),[w(3,3.0,.05,2.3,side='t+',sill=0,bars=2,**DKF),w(10.5,1.2,.05,2.2,side='t+',sill=0,**DKF)],{})],_dou)
KAS=fr(2459.25,-2491.28,2476.61,-2500.91); KW=(PLASTER,li('EDEBE1')); KS=(SLATE,(.115,.12,.13))
def kas(g,M0,DT,g0,zb,col):
    """castle Ter Borght: white stuccoed block with nine bays, portico and dormers, two arms round the court"""
    M,at,m,b,R_,Q_=kit(g,M0,DT,g0,zb,KAS,19.86,1.0,1.2); CR=(PLASTER,li('D8D4C4')); O=lambda c,q,z,h,side='t-',**k:w(c,q,z,h,side=side,bars=1,rails=(h*.36,h*.68),frame=WHT,lit=.12,**k); E=dict(edge=(.80,.80,.76))
    a,c=-44.3,-18.9; T=17.2; st=(c-a)/9; X=[a+st*(i+.5) for i in range(9)]
    m((a,c,T,30.9),('hip',((T,9.1),(24.0,13.5),(30.9,9.1)),((a,9.1),(a+5.6,13.5),(c-5.6,13.5),(c,9.1))),KW,[O(x,1.2,.9,2.5) for i,x in enumerate(X) if i not in(3,4,5)]+[O(x,1.15,5.2,2.3) for i,x in enumerate(X) if i not in(3,4,5)]+[O(x,1.15,z,2.3,'t+') for x in X[::2] for z in(1.0,5.2)],roof=KS,ov=.45,**E); m((a,c,30.9,38),('flat',4.4),KW)
    p0,p1=X[3]-st/2,X[5]+st/2; b((p0,p1,T-2.0,T+.1),('flat',9.1),KW,[O(X[3],1.05,.9,2.5),w(X[4],1.5,.15,2.9,'door',color=(.80,.80,.77),light=1),O(X[5],1.05,.9,2.5)]+[O(x,1.1,5.2,2.3) for x in X[3:6]],roof=FLAT_D,**E)
    f=face(M,at(p0,T-2.0),at(p1,T-2.0),g0)[0]; W_=p1-p0; [f(u-.2,u+.2,.5,8.7,*CR,.10) for u in(.22,W_/3,2*W_/3,W_-.22)]; [f(0,W_,z,z+q,*CR,.14) for z,q in((4.35,.25),(8.7,.4))]; prism(M,DT,rect(at,X[4]-1.6,X[4]+1.6,T-3.2,T-2.0),g0-.2,g0+.15,*PLS,g0)
    for u0,u1 in((a,p0),(p1,c)): f=face(M,at(u0,T),at(u1,T),g0)[0]; [f(0,u1-u0,z,z+q,*CR,.07) for z,q in((0,.5),(4.35,.22),(8.75,.32))]
    def dorm(s,wd):
        P=lambda x,t,z:P3(*at(s+x,t),g0+z); block(M,at,s-wd/2-.2,s+wd/2+.2,T+.9,T+4.0,9.4,11.2,*KW,g0); f=face(M,at(s-wd/2-.2,T+.9),at(s+wd/2+.2,T+.9),g0)[0]; n=2 if wd>2 else 1; [f(.2+i*(wd/n)+.04,.2+(i+1)*(wd/n)-.04,9.75,11.0,GLASS,(.2,.3,.15),.03) for i in range(n)]; e=[(-wd/2-.4,T+.7),(wd/2+.4,T+.7),(wd/2+.4,T+4.6),(-wd/2-.4,T+4.6)]; [fan(M,[P(*q,11.2),P(*r,11.2),P(0,T+2.4,12.2)],*KS,g0,True) for q,r in zip(e,e[1:]+e[:1])]
    for i,wd in((.5,1.1),(2,1.1),(4,2.6),(6,1.1),(7.5,1.1)): dorm(a+st*(i+.5),wd)
    [chim(M,DT,at,g0,s,24,13.0,15.2,hb('8B5A48'),.5) for s in(a+6.2,c-6.2)]
    m((-51,a,T,34),('hip',((T,8.2),(20.4,10.2),(30.2,10.2),(33.6,8.2)),((-50.4,8.2),(-47.4,10.2),(a,8.2))),KW,[O(-47.4,1.1,z,2.1) for z in(5.2,)]+[O(t,1.1,z,2.1,'s-') for t in(20,24,28,32) for z in(1.0,5.0)],roof=KS,**E); m((-51,a,1,T),('hip',((1.4,4.3),(4.4,5.9),(T,5.9)),((-50.4,4.3),(-47.4,5.9),(a,4.3))),KW,[O(-48.6,1.0,1.0,2.0),O(-46.2,1.0,1.0,2.0)]+[O(t,1.1,1.0,2.0,sd) for t in(4,8,12) for sd in('s+','s-')],roof=KS,**E)
    m((c,-10.5,T,34),('hip',((T,8.2),(20.4,10.2),(30.2,10.2),(33.6,8.2)),((c,8.2),(-14.8,10.2),(-10.7,8.2))),KW,[O(-14.8,1.1,5.2,2.1)]+[O(t,1.1,z,2.1,'s+') for t in(20,24,28,32) for z in(1.0,5.0)],roof=KS,**E); m((c-.3,-10.5,0,T),('hip',((.7,4.4),(4.4,6.6),(T,6.6)),((c,4.4),(-14.8,6.6),(-10.7,4.4))),KW,[O(-16.9,1.0,1.0,2.0),O(-12.8,1.0,1.0,2.0)]+[O(t,1.1,1.0,2.0,'s-') for t in(4,8,12)],roof=KS,**E)
    m((-10.7,0,-1,14),('flat',3.8),KW,[O(x,1.1,.9,2.0) for x in(-9,-6.4,-3.8,-1.4)],roof=FLAT_D,**E); m((0,21,-1,14),('hip',((0,6.4),(6.2,8.5),(12.5,6.4)),((0,6.4),(6,8.5),(14,8.5),(20,6.4))),KW,[O(x,1.1,z,1.9) for x in(2.2,6,10,14,17.8) for z in(1.0,3.95)]+[O(t,1.1,z,1.9,'s+') for t in(3,8) for z in(1.0,3.95)],roof=KS,**E); solid(col,g); return 1
AAL=fr(2517.42,-2451.06,2512.70,-2448.57)
def aal(g,M0,DT,g0,zb,col):
    """chaplain's house: red-brown brick with pale bands, slate roofs, two wings and a porch in the corner"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,AAL,5.34); BR=hb('78483A'); CR=(STONE,li('C9BEAA')); SS=dict(arch=1,rise=.18,bars=1,rails=(1.2,),frame=WHT,lit=.2); LV=dict(shutter=1.0,shc=li('CFD2D0'))
    m((-6,.05,-2,12),('s',(-4.9,5.3),(-2.4,8.6),(0,5.3)),BR,[w(-2.4,1.2,.9,1.8,**SS,**LV),w(-2.4,1.1,4.6,1.5,**SS),w(3,1.0,.9,1.6,side='s-',**SS),w(7,1.0,.9,1.6,side='s-',**SS)],roof=SLR,edge=WHT,ov=.35); m((0,9,-1,12),('s',(0,7.0),(4,11.2),(8,7.0)),BR,[w(3.9,1.5,.9,1.9,**SS,**LV),w(3.9,1.2,4.6,1.7,**SS),w(1.0,.95,.1,2.1,'door',color=(.04,.042,.046)),w(1.0,.55,4.4,.9,arch=1,rise=.27,**WTF),w(3.9,.8,7.7,1.0,**SS),w(7,1.1,.9,1.7,side='s+',**SS),w(7,1.1,4.6,1.6,side='s+',**SS)],roof=SLR,edge=WHT,ov=.35)
    bands(R,5.3,(.6,3.1,4.2,6.4),CR,.12); f=face(M,at(-4.75,-1.05),at(0,-1.05),g0)[0]; [f(0,4.75,z,z+.12,*CR,.04) for z in(.6,3.1,4.2)]; prism(M,DT,rect(at,0,1.9,-1.4,0),g0+2.6,g0+2.8,PAINT,WHT,g0,under=True); post(M,at(1.8,-1.3),g0,g0+2.6,.2,PAINT,li('E6E5DE'),g0); [post(M,at(s,-.1),g0+z,g0+z+.7,.07,PAINT,(.05,.05,.055),g0) for s,z in((-2.4,8.6),(4,11.2))]; solid(col,g); return 1
REM=fr(837.00,-1837.47,831.89,-1837.08); RMB=(PAINT,li('DCDAD2'))
rem=plain(REM,5.12,[('m',(-4.8,10.2,7.9,50),('flat',6.0),RMB,[w(t,5.0,z,1.3,side=sd,bars=3,frame=li('3D4145'),lit=.25) for t in(12,18,24,31,37,43) for z in(1.0,4.0) for sd in('s+','s-')],dict(edge=li('3D4145'))),('m',(-1,6,-1,8.2),('flat',4.8),RMB,[op(1.4,3.6,.05,2.5,sill=0,bars=1,**DKF)],dict(edge=li('3D4145'))),('m',(-28,-4.6,27,43),('flat',4.6),RMB,[w(c,3.2,.9,1.4,bars=2,**DKF) for c in(-22,-17,-12)],dict(edge=li('3D4145')))],lambda M,DT,at,g0,R,Q,col:[bar(M,at(s,12),at(s,46),g0+6.0,g0+6.0,.5,1.0,METAL,(.30,.31,.32),g0) for s in(0,1.4,2.8,4.2)])
VIS=fr(1165.29,-2522.89,1155.06,-2522.40)
vis=plain(VIS,10.24,[('m',(-1,12,-1,6.3),('t',(0,2.4),(3.2,3.4),(6.3,2.4)),(WOOD,(.16,.12,.085)),[w(2,1.4,1.0,.9,**DKF),w(5,.95,.05,2.0,'door',color=(.05,.10,.06)),w(8,1.4,1.0,.9,**DKF)],dict(roof=(METAL,(.06,.13,.07)),edge=(.05,.09,.055))),('m',(-1,18,-1,18),('flat',2.2),(WOOD,(.16,.12,.085)),[],{})])
ZDC=fr(2184.47,-1499.58,2190.59,-1489.28); BLKC=(PAINT,li('26282B'))
def _zdc(M,DT,at,g0,R,Q,col):
    C=lambda c,z,r,d,mt:fan(M,[Q(c+r*math.cos(j*math.pi/9),z+r*math.sin(j*math.pi/9),d) for j in range(18)],*mt,g0); C(6,3.6,1.1,.04,(PAINT,(.70,.55,.05))); C(6,3.6,.8,.06,(PAINT,(.03,.03,.034))); f=face(M,at(0,35.2),at(0,0),g0)[0]; [f(0,35.2,z,z+.07,PAINT,WHT,.03) for z in(2.75,3.6)]
zdc=plain(ZDC,11.98,[('m',(-1,14,-1,36),('s',(0,4.3),(6,5.7),(12,4.3)),BLKC,[w(34-i*5.6-2.0,3.2,1.2,1.1,side='s-',bars=2,**DKF) for i in range(1,6)]+[w(2.0,1.0,.05,2.1,'door',side='s-',**GDK),w(4.2,1.0,.05,2.1,'door',side='s-',**GDK),op(1.0,2.0,.05,2.1,'door',**GDK),op(9.8,10.8,.05,2.1,'door',**GDK)],dict(roof=(METAL,(.055,.058,.063)),edge=WHT)),('m',(-1,14,35,41),('flat',2.6),BLKC,[],{})],_zdc)
BEG=fr(2203.60,-2085.47,2211.52,-2087.64)
beg=plain(BEG,8.22,[('m',(-1,9,-1,6),('t',(0,3.2),(2.7,4.3),(5.4,3.2)),(BRICK_B,(.70,.95,.97)),[w(2.6,.9,1.0,1.4,**DKF),w(4.6,.9,1.0,1.4,**DKF)],dict(roof=(METAL,(.42,.44,.45)),edge=(.45,.46,.47)))])
def luifel(g,M,DT,g0,zb,col):
    """white canopy on slanting columns beside the entrance building"""
    F=fr(2193.98,-2088.41,2195.41,-2083.21); q=[tuple(p) for p in np.array(g.exterior.coords)[:-1]]; c=np.mean(q,0); WS=(PAINT,li('EAECEB')); prism(M,DT,orient(Polygon(q)),g0+3.8,g0+4.05,*WS,g0,under=True)
    for p in q[::max(1,len(q)//5)]: d=np.array(p)-c; a=tuple(c+d*.62); e=tuple(c+d*.92); bar(M,a,e,g0-.1,g0+3.7,.14,.14,*WS,g0); solid(col,[a,(a[0]+.2,a[1])])
    return 1
# ---------- La Corbeille: halls behind the shops
HAL=fr(1017.28,-2165.82,979.73,-2239.10); SCB=fr(908.27,-2148.74,859.22,-2245.00); HMT=(METAL,li('42464A'))
hal=plain(HAL,82.34,[('m',(-1,30,-1,87),('flat',8.4),CHC,units('t-',5,9.6,3)+units('s-',8,11,7),dict(edge=(.05,.052,.058))),('m',(134,192,-86,67),('flat',7.8),CWH,units('t-',141,11,5)+units('s+',-78,12,12),dict(edge=(.05,.052,.058))),('m',(-1,192,-31,87),('flat',7.6),HMT,units('t-',36,11.5,5)+units('t+',50,11.5,7),dict(edge=(.05,.052,.058)))])
scb=plain(SCB,108.04,[('m',(-56,110,-1,66),('flat',7.3),CHC,units('t-',5,12,9)+units('t+',8,14,7)+[w(-10,3.6,.05,3.4,'garage',**GDK),w(-30,3.6,.05,3.4,'garage',**GDK),w(12,4,1,1.4,side='s-',bars=2,**DKF)],dict(edge=(.05,.052,.058)))],lambda M,DT,at,g0,R,Q,col:[feather(M,at,100,-2.5,3.6,(.05,.16,.45),g0),feather(M,at,104,-2.5,3.6,(.78,.78,.76),g0)])
KA1=fr(1098.18,-2346.70,1110.16,-2346.73); KA2=fr(1079.98,-2376.63,1110.17,-2376.68)
ka1=plain(KA1,11.98,[('m',(-1,14,-1,40),('flat',7.0),CGR,units('s-',5,9.5,3)+units('s+',5,9.5,3),dict(edge=(.05,.052,.058)))]); ka2=plain(KA2,30.2,[('m',(-11,32,-1,38),('flat',7.0),CGR,units('t-',4,9.6,3)+units('s-',5,11,3),dict(edge=(.05,.052,.058)))])
# ---------- ordinary houses: Hoogzand and Bundersstraat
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
RB=hb('9A5844'); RO=hb('A85A40'); BF=hb('C2B08F'); WPB=(PAINT,(.80,.80,.77)); GBB=hb('B5AA96'); HOUSES_={
 7805650:hz(H(1859.76,-2082.01,1854.64,-2078.57),6.5,(4.5,9.5),(9,5.5),3.6,RB,'1.6:2.0:s 4.6:2.0:s 1.6:1.3:u 4.4:1.3:u',DKF),
 4152871:hz(H(1866.26,-2086.37,1859.76,-2082.01),6.5,(4.5,9.5),(9,5.5),3.0,RB,'1.4:1.7:g 3.1:.95:d 5.6:2.8:r 2.0:2.0:u 5.6:2.0:u',door=(.75,.75,.72)),
 7434593:hz(H(1871.55,-2089.55,1866.26,-2086.37),8.2,(5,11.8),(10,8),4.7,RB,'1.0:1.0:d 2.8:1.0:g 4.8:1.0:g 1.0:1.0:u 2.9:1.0:u 4.8:1.0:u',dict(frame=li('A58F6E'),lit=.2),door=(.30,.03,.03),deco=lambda M,DT,at,g0,R,Q,col:(bands(R,6.17,(2.75,3.7,5.6),PLS,.14),R(0,.45,-.2,.6,*PLS,.05),R(1.55,6.17,-.2,.6,*PLS,.05))),
 4152922:hz(H(1910.36,-2131.17,1919.20,-2137.16),6.3,(4.7,10.1),(9.5,7),5.0,GBB,'1.6:2.0:s 3.8:.95:d 5.8:1.6:o 8.6:2.2:s 1.2:.6:u 3.6:.35:u 6.0:1.6:u 8.8:.35:u',DKF,door=(.30,.32,.33),deco=lambda M,DT,at,g0,R,Q,col:[pv(M,at,g0,1.5+i*2.2,3.5+i*2.2,(.8,6.95),(3.9,9.45)) for i in range(4)]),
 4152874:hz(H(1890.09,-2100.70,1883.82,-2096.93),6.8,(4.5,10.1),(9.5,7.5),4.8,hb('5E5048'),'.9:.7:g 2.1:.7:g 3.3:.7:g 5.6:1.9:s 1.8:1.7:u 5.2:1.7:u',DKF,deco=lambda M,DT,at,g0,R,Q,col:[R(a,c,3.0,3.75,PLASTER,(.72,.71,.66),.03) for a,c in((0,7.3),)]),
 4152866:hz(H(1833.91,-2066.23,1813.46,-2056.65),7,(4.6,11.7),(9.5,6.2),4.4,hb('A5725C'),'2.0:1.5:g 5.2:1.5:g 9.6:1.0:d 14.5:1.5:g 18.8:1.5:g 2.0:1.5:u 5.2:1.5:u 11.2:1.6:u 14.5:1.5:u 18.8:1.5:u',door=(.07,.075,.08),deco=lambda M,DT,at,g0,R,Q,col:(skin(R,9.0,13.0,0,6.9,[(9.1,10.1,.05,2.35),(10.4,12.0,3.85,5.35)],pt('D9CDB4',PLASTER)),[(block(M,at,s-.9,s+.9,.02,4.0,6.6,8.6,*hb('A5725C'),g0),fan(M,[P3(*at(s+.9,.02),g0+8.6),P3(*at(s-.9,.02),g0+8.6),P3(*at(s,.02),g0+9.7)],*hb('A5725C'),g0,True),[fan(M,[P3(*at(s+k*1.1,-.12),g0+8.4),P3(*at(s+k*1.1,2.6),g0+8.4),P3(*at(s,3.4),g0+9.8),P3(*at(s,-.12),g0+9.8)],*DKT,g0,True) for k in(-1,1)],face(M,at(s-.9,.02),at(s+.9,.02),g0)[0](.35,1.45,7.1,8.4,PAINT,WHT,.03),face(M,at(s-.9,.02),at(s+.9,.02),g0)[0](.43,1.37,7.18,8.32,GLASS,(.3,.4,.2),.05)) for s in(5.2,16.8)],[rooflight(M,at,g0,s,s+.7,(1.5,8.5),(2.5,9.55)) for s in(1.6,8.6,13.2,20.4)])),
 4152875:hz(H(1900.34,-2106.89,1890.09,-2100.70),8.6,(4.5,9.6),(9,8.6),3.2,hb('6B5C50'),'2.0:2.8:o 8.0:2.4:g 3.0:2.4:u 8.6:2.4:u 3.0:2.4:x 8.6:2.4:x'),
 4152919:hz(H(1933.48,-2147.34,1937.50,-2150.26),6.2,(4.5,9.9),(8.9,6.4),6.4,RO,'.55:.8:d 1.9:1.2:g 3.2:.7:d 4.3:.8:g .8:.8:u 1.9:.8:u 3.1:.8:u 4.3:.8:u',door=(.75,.75,.72),deco=lambda M,DT,at,g0,R,Q,col:(bands(R,4.97,(2.6,3.6,5.6),(PLASTER,(.70,.69,.65)),.13),rooflight(M,at,g0,1.6,2.3,(1.5,7.45),(2.5,8.25)))),
 4152876:hz(H(1907.11,-2111.27,1900.34,-2106.89),5.5,None,None,3,RB,'2.0:1.0:g 5.6:2.4:g 2.6:.7:u 5.4:.7:u',DKF,rf=('s',(0,5.0),(4.03,7.9),(8.06,5.0)),deco=lambda M,DT,at,g0,R,Q,col:(R(3.5,4.55,4.1,5.1,PLASTER,(.72,.71,.66),.05),R(0,8.06,-.2,.55,*PLS,.03))),
 4152918:hz(H(1937.50,-2150.26,1942.49,-2153.76),5.9,(4.7,10.1),(10,6.8),5.6,hb('5F463C'),'1.7:1.8:g 4.7:1.7:o 1.7:1.8:u 4.7:1.6:v',DKF,deco=lambda M,DT,at,g0,R,Q,col:[rooflight(M,at,g0,s,s+.7,(1.6,7.35),(2.6,8.25)) for s in(1.2,4.0)]),
 7434597:hz(H(1918.81,-2119.50,1908.60,-2112.34),5.3,(4,9.3),(8.5,5),3.4,RB,'1.9:2.6:r 5.0:1.3:g 7.6:1.0:d 10.4:1.3:g 2.4:1.2:u 6.2:1.2:u 10.2:1.2:u',gar=(.05,.045,.04),deco=lambda M,DT,at,g0,R,Q,col:[R(a,c,-.2,.8,*PLS,.05) for a,c in((3.3,7.0),(8.2,12.5))]),
 5602776:hz(H(1942.49,-2153.76,1951.57,-2159.76),6.2,(4.7,10.1),(9,7.8),6.6,RO,'1.2:1.1:g 3.2:1.1:g 5.2:1.0:d 7.4:1.1:g 9.4:1.1:g 1.2:1.1:u 3.2:1.1:u 5.6:1.0:u 7.5:1.0:u 9.4:1.0:u',roof=BRT,door=(.75,.75,.72)),
 4152854:hz(H(1923.55,-2122.44,1918.81,-2119.50),6,(4,9.3),(8.5,5.6),3.4,RB,'1.2:.95:d 3.8:1.5:g 1.4:1.0:u 4.0:1.0:u',DKF,roof=GRT,deco=lambda M,DT,at,g0,R,Q,col:([R(c-.12,c+.12,z,z+.3,PLASTER,(.72,.71,.66),.05) for c,z in((3.8,2.42),(1.4,5.4),(4.0,5.4))],[rooflight(M,at,g0,s,s+.6,(1.4,7.2),(2.3,7.95)) for s in(1.0,3.6)])),
 4152916:hz(H(1951.39,-2160.61,1958.78,-2165.38),6.6,(4,10.6),(8,7.0),6.0,BF,'2.0:2.8:r 4.6:1.0:d 6.4:.8:g 2.2:2.0:u 6.2:2.2:v',gar=(.48,.49,.50),deco=lambda M,DT,at,g0,R,Q,col:[bar(M,at(5.1,-.05),at(7.3,-.05),g0+3.2+i*.2,g0+3.2+i*.2,.04,.05,PAINT,(.05,.05,.055),g0) for i in range(6)]),
 4152853:hz(H(1935.48,-2129.85,1923.55,-2122.44),4.2,(4.5,7.2),(8.5,5.8),3.6,pt('C2B8A8',PLASTER),'3.6:4.2:r 9.8:2.6:s',dict(frame=(.10,.12,.06),lit=.2),roof=GRT,gar=(.13,.15,.08),deco=lambda M,DT,at,g0,R,Q,col:[rooflight(M,at,g0,s,s+.8,(1.4,5.13),(2.5,5.87)) for s in(4,10)]),
 4152777:hz(H(1963.28,-2180.89,1983.49,-2187.94),6.5,(4.5,10.6),(9.5,6.4),4.6,BF,'2.0:2.4:s 5.4:1.0:g 10.7:2.6:s 16.0:1.0:g 19.4:2.4:s 2.0:2.2:v 5.4:.9:v 9.8:.7:u 11.6:.7:u 16.0:.9:v 19.4:2.2:v',roof=GRT,deco=lambda M,DT,at,g0,R,Q,col:([bar(M,at(c-1.2,-.08),at(c+1.2,-.08),g0+3.25+i*.18,g0+3.25+i*.18,.04,.05,PAINT,(.05,.05,.055),g0) for c in(2.0,19.4) for i in range(6)],[chim(M,DT,at,g0,s,4.5,10.0,11.6,BF) for s in(1.0,20.4)],[rooflight(M,at,g0,s,s+.8,(1.5,7.87),(2.6,8.87)) for s in(3,6.5,14,17.5)],block(M,at,8.9,12.5,-.5,0,3.0,6.4,*BF,g0),[(face(M,at(8.9,-.5),at(12.5,-.5),g0)[0](a,a+.8,4.0,5.3,PAINT,WHT,.03),face(M,at(8.9,-.5),at(12.5,-.5),g0)[0](a+.07,a+.73,4.07,5.23,GLASS,(.3,.4,.2),.05)) for a in(.6,2.2)])),
 4152928:hz(H(1865.10,-2106.75,1871.97,-2109.12),6,(4.5,9.6),(9,6),2.5,RO,'1.9:2.0:g 5.4:2.4:r 1.9:2.0:u 5.4:1.6:u',roof=(SLATE,(.20,.205,.215))),
 4152778:hz(H(1983.49,-2187.94,1989.94,-2190.21),5.3,(4.3,9),(8.5,4.8),3,RO,'1.3:2.0:o 3.9:2.3:r 5.9:.9:d 1.6:1.4:u 5.0:1.4:u',roof=GRT,door=(.75,.75,.72))}
CHB=hb('4B4A4A',BRICK_D); BU=dict(
 b1=(4153712,H(2248.06,-2103.50,2258.26,-2106.68),WPB,'2.0:1.0:d 4.2:.8:g 7.8:1.4:g',WTF,DKT,('s',(0,3.8),(5.3,8.7),(10.7,3.8))),
 b10=(4153756,H(2283.24,-2086.45,2276.17,-2084.24),BF,'1.4:2.3:r 3.2:.5:g 4.5:1.0:d 6.2:1.1:g',dict(frame=(.08,.05,.03),lit=.2),GRT,('t',(0,3.4),(4.3,8.1),(9,2.6))),
 b12=(4153757,H(2304.56,-2095.14,2293.14,-2091.41),WPB,'2.4:3.2:s 5.4:1.0:d 9.6:1.0:g',DKF,GRT,('t',(0,2.9),(4.5,4.6),(9,2.9))),
 b15=(4153701,H(2360.28,-2183.80,2357.23,-2193.09),GBB,'2.4:2.4:r 6.4:1.2:g',DKF,DKT,('t',(0,3.3),(5.3,6.9),(11,3.5))),
 b16=(4153759,H(2341.83,-2106.65,2332.61,-2103.59),RB,'1.6:2.4:r 3.7:.6:g 5.4:1.0:d 7.2:1.1:g 8.9:1.1:g',WTF,DKT,('t',(0,3.4),(6,7.5),(11,3))),
 b17=(4153700,H(2354.59,-2207.96,2352.07,-2215.78),BF,'2.2:1.1:g 5.6:1.1:g 5.8:1.0:u',DKF,BRT,('s',(0,3.2),(4.1,8.3),(8.2,3.2))),
 b18=(7805646,H(2360.36,-2112.22,2352.75,-2109.73),hb('5E5048'),'1.5:2.4:r 3.9:1.0:d 5.2:.6:g 6.9:1.1:g',WTF,DKT,('t',(0,3.3),(5,7.3),(10,3.8))),
 b19=(4153699,H(2326.04,-2233.28,2324.85,-2238.54),BF,'.9:.9:g 2.4:.9:g 4.0:1.0:d',WTF,BRT,('t',(0,3.7),(3.8,7.1),(8,2.8))),
 b21=(4153694,H(2321.42,-2253.79,2319.78,-2260.82),BF,'1.2:1.1:g 3.0:1.1:g 4.8:1.0:d 6.4:.8:g',WTF,BRT,('t',(0,3),(4.2,7.1),(9,2.8))),
 b23=(5250277,H(2316.56,-2279.06,2313.88,-2285.99),RB,'1.8:1.3:g 5.4:1.3:g',WTF,GRT,('t',(0,2.9),(7,7.6),(14,4.6))),
 b28=(4153807,H(2392.89,-2171.37,2394.81,-2165.21),GBB,'1.7:2.4:r 4.0:1.0:d 5.6:.8:g 1.9:2.2:u',DKF,DKT,('s',(0,5.7),(3.3,7.9),(6.5,5.7))),
 b3=(4153711,H(2270.83,-2104.60,2280.16,-2107.45),RB,'1.2:1.0:d 3.8:2.2:g 8.1:2.4:r 1.4:.9:u 3.9:1.8:u',WTF,BRT,('s',(0,5.4),(3.4,8.4),(9.8,3.4))))
BUN={o:hz(F,max(5.4,rf[1][1]),None,None,3,BR,t,st,roof,rf=rf,gar=(.70,.70,.68) if st is WTF else (.09,.06,.04)) for o,F,BR,t,st,roof,rf in BU.values()}
OV={}
# ================= places without a building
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
def square(M,DT,col):
    """church square: war memorial in its low wall, bus shelter, cash kiosk, information board, lamps"""
    g0=ground(*W2(1838.2,-2095.4)); F=fr(1836.2,-2094.6,1840.0,-2096.4); at=frame(*F); D=lambda s0,s1,t0,t1,z0,z1,m,**k:prism(M,DT,rect(at,s0,s1,t0,t1),g0+z0,g0+z1,*m,g0,**k); c=2.1; ST=(STONE,li('A5A59F')); PB=(STONE,li('9E9E99')); RU=(STONE,li('7A776E'))
    for b in((-.2,4.4,-.2,.1),(-.2,4.4,2.9,3.2),(-.2,.1,.1,2.9),(4.1,4.4,.1,2.9)): D(*b,-.2,.36,RU)
    paving(M,at,.1,4.1,.1,2.9,GRAVEL,(.10,.085,.06),g0,.10); D(1.05,3.15,.45,2.55,-.1,.30,PB); D(1.25,2.95,.65,2.35,.30,.50,PB); D(1.45,2.75,.9,2.1,.50,.95,ST); D(1.62,2.58,1.17,1.83,.95,3.45,ST); D(1.52,2.68,1.07,1.93,3.45,3.62,ST); D(1.7,2.5,1.25,1.75,3.62,3.74,ST)
    f=face(M,at(1.62,1.17),at(2.58,1.17),g0)[0]; f(.06,.90,3.18,3.36,PAINT,li('BFA254'),.02); f(.16,.80,1.1,2.95,STONE,(.22,.22,.205),.01); f(.30,.66,1.2,2.3,STONE,(.42,.41,.38),.06); f(.38,.58,2.3,2.62,STONE,(.42,.41,.38),.07); f=face(M,at(2.58,1.83),at(1.62,1.83),g0)[0]; f(.10,.86,1.1,2.9,PAINT,li('333534'),.02); [f(.16,.80,1.25+i*.16,1.29+i*.16,PAINT,li('BFA254'),.03) for i in range(10)]
    for s in(-.05,4.25):
        for t in(-.05,3.05): post(M,at(s,t),g0-.1,g0+.72,.22,*PB,g0)
    for a,b in(((-.05,-.05),(4.25,-.05)),((4.25,-.05),(4.25,3.05)),((4.25,3.05),(-.05,3.05)),((-.05,3.05),(-.05,-.05))): bar(M,at(*a),at(*b),g0+.52,g0+.52,.05,.05,PAINT,(.05,.035,.03),g0)
    hedgebox(M,DT,at,.2,4.0,2.55,2.88,.8,(.05,.12,.03),g0,3); [bush(DT,at,.35+i*.42,.32,.1,.2,.32,(.16,.12,.26),g0,i) for i in range(9)]; solid(col,rect(at,-.2,4.4,-.2,3.2))
    p=W2(1835.0,-2099.0); y=ground(*p); q=lambda s,t:(p[0]+s,p[1]+t); pot(M,q,0,0,.2,.9,li('9E9E99'),g0); prism(M,DT,rect(q,-.3,.3,-.3,.3),y+.85,y+1.05,*PB,g0,under=True)
    at=frame(*fr(1833.6,-2108.6,1832.6,-2112.6)); y=ground(*at(2,.6)); GL=(GLASS,(.30,.38,.45)); DK=(PAINT,(.40,.39,.28))                # bus shelter, open to the Netestraat
    for s in(0,4.1): [post(M,at(s,t),y-.1,y+2.35,.08,*DK,g0) for t in(0,1.4)]; fan(M,[P3(*at(s,.08),y+.3),P3(*at(s,1.35),y+.3),P3(*at(s,1.35),y+2.1),P3(*at(s,.08),y+2.1)],*GL,g0,True)
    [fan(M,[P3(*at(s,1.4),y+.3),P3(*at(s+1.9,1.4),y+.3),P3(*at(s+1.9,1.4),y+2.1),P3(*at(s,1.4),y+2.1)],*GL,g0,True) for s in(.08,2.1)]; prism(M,DT,rect(at,-.25,4.35,-.35,1.65),y+2.35,y+2.47,PAINT,(.80,.80,.78),g0,under=True); bar(M,at(.6,1.05),at(3.4,1.05),y+.42,y+.42,.35,.05,WOOD,(.30,.20,.12),g0); solid(col,[at(0,1.4),at(4.1,1.4)]); solid(col,[at(0,.1),at(0,1.4)]); solid(col,[at(4.1,.1),at(4.1,1.4)])
    p=W2(1843.2,-2103.0); at=frame(*fr(1842.4,-2102.0,1843.6,-2101.6)); y=ground(*p); k=rect(at,0,1.3,0,1.1); prism(M,DT,k,y-.05,y+2.35,PAINT,(.018,.019,.022),g0); f=face(M,at(0,0),at(1.3,0),y)[0]; f(.25,1.05,1.0,1.75,PAINT,(.25,.26,.27),.02); f(.35,.85,1.3,1.65,GLASS,(.3,.45,.7),.03); f(.0,1.3,2.0,2.3,PAINT,(.05,.28,.30),.02); solid(col,k); [pillar(M,at(s,-.9),.85,g0,.07,(.03,.03,.033)) for s in(-.3,.65,1.6)]
    at=frame(*fr(1848.0,-2099.4,1850.0,-2100.3)); y=ground(*at(1,0)); [post(M,at(s,0),y-.1,y+2.6,.10,*DK,g0) for s in(.15,2.05)]; bar(M,at(0,0),at(2.2,0),y+1.25,y+1.25,.14,1.3,*DK,g0); f=face(M,at(.0,-.07),at(2.2,-.07),y)[0]; f(.08,2.12,1.33,2.47,GLASS,(.25,.35,.55),.01); solid(col,[at(0,0),at(2.2,0)])
    for x,z,d in((1825.0,-2096.0,(1,0)),(1847.6,-2110.5,(1,0)),(1829.8,-2121.6,(.2,.98)),(1851.0,-2101.0,(.8,.5))): lamp(M,W2(x,z),g0,5.4,d); solid(col,[W2(x,z),W2(x+.15,z)])
    for i in range(6): pillar(M,W2(1829.9+i*.28*2,-2105.5+i*1.9),.85,g0)
    for x,z,d in((1840.5,-2113.0,(.95,-.31)),(1844.6,-2108.0,(.3,.95))): solid(col,bench(M,(x,z),d))
def manneke(M,DT,col):
    """little bronze figure on a brick pillar, round floor of pale setts, three violet bollards"""
    F=fr(1976.9,-2177.2,1979.0,-2176.4); u=F[1]; o=W2(1978.1,-2177.6); at=lambda s,t:(o[0]+u[0]*s-u[1]*t,o[1]+u[1]*s+u[0]*t); g0=ground(*o); B=lambda r,z0,z1,m,**k:prism(M,DT,rect(at,-r,r,-r,r),g0+z0,g0+z1,*m,g0,**k); BR=hb('8B5E4B'); BZ=(PAINT,(.022,.024,.026))
    for j in range(5):
        for k in range(24): a,b=[i*math.pi/12 for i in(k,k+1)]; G=lambda r,q:(lambda p:P3(*p,ground(*p)+.04))((o[0]+r*math.cos(q),o[1]+r*math.sin(q))); r0,r1=j*.48,(j+1)*.48; c=.36+.05*((j+k)%2); fan(M,([G(r0,a)] if j else [G(0,0)])+[G(r1,a),G(r1,b)]+([G(r0,b)] if j else []),STONE,(c,c*.96,c*.88),g0,True)
    B(.425,-.1,.65,BR); B(.46,.65,.73,(STONE,(.33,.32,.29)),under=True); B(.29,.73,1.73,BR); B(.34,1.73,1.82,BSN,under=True); f=face(M,at(-.29,-.29),at(.29,-.29),g0)[0]; f(.12,.46,1.1,1.38,*PLS,.02)
    [prism(M,M,rect(at,s-.045,s+.045,-.05,.05),g0+1.86,g0+2.08,*BZ,g0) for s in(-.055,.055)]; prism(M,M,rect(at,-.13,.13,-.12,.12),g0+1.82,g0+1.87,*BZ,g0); prism(M,M,rect(at,-.10,.10,-.07,.06),g0+2.08,g0+2.28,*BZ,g0); prism(M,M,rect(at,-.065,.065,-.07,.06),g0+2.29,g0+2.43,*BZ,g0)
    [bar(M,at(k*.11,.0),at(k*.03,-.13),g0+2.22,g0+2.10,.05,.05,*BZ,g0) for k in(-1,1)]; solid(col,rect(at,-.46,.46,-.46,.46)); [pillar(M,at(s,t),.8,g0) for s,t in((-1.7,-2.0),(0,-2.5),(1.7,-2.0))]
def bookbox(M,DT,col):
    """red book house on a post in front of the hedge"""
    at=frame(*fr(1700.2,-2197.3,1700.8,-2197.7)); y=ground(*at(.3,0)); RD=(PAINT,(.42,.03,.03)); post(M,at(.3,.2),y-.2,y+.95,.11,WOOD,(.14,.09,.06),y); prism(M,DT,rect(at,.0,.6,0,.4),y+.95,y+1.55,*RD,y,under=True); f=face(M,at(0,0),at(.6,0),y)[0]; f(.05,.55,1.0,1.5,GLASS,(.3,.35,.4),.01); [f(.08+i*.075,.13+i*.075,1.05,1.32,PAINT,c,.02) for i,c in enumerate(((.5,.1,.05),(.05,.2,.4),(.6,.5,.2),(.1,.3,.1),(.5,.5,.5),(.3,.05,.2)))]
    fan(M,[P3(*at(0,0),y+1.55),P3(*at(.6,0),y+1.55),P3(*at(.3,0),y+1.85)],*RD,y,True); [fan(M,[P3(*at(.3+k*.4,-.08),y+1.49),P3(*at(.3+k*.4,.48),y+1.49),P3(*at(.3,.48),y+1.9),P3(*at(.3,-.08),y+1.9)],PAINT,(.05,.05,.055),y,True) for k in(-1,1)]; solid(col,[at(.2,.2),at(.4,.2)])
def park(M,DT,col):
    """lawn between the houses: round floor, path to a small terrace with bench and bin, green electricity hut, pole"""
    o=W2(1500.2,-2147.3); at=lambda s,t:(o[0]+s,o[1]+t); g0=ground(*o); CN=(CONCRETE,(.46,.45,.42)); G=lambda s,t:(lambda p:P3(*p,ground(*p)+.05))(at(s,t)); [fan(M,[G(1,6),G(1+1.5*math.cos(k*math.pi/10),6+1.5*math.sin(k*math.pi/10)),G(1+1.5*math.cos((k+1)*math.pi/10),6+1.5*math.sin((k+1)*math.pi/10))],*CN,g0,True) for k in range(20)]
    paving(M,at,-17,-12,-.65,.65,CONCRETE,(.31,.30,.28),g0,.05); paving(M,at,-12,-8,-1.5,1.5,CONCRETE,(.31,.30,.28),g0,.05); solid(col,bench(M,(1489.4,-2148.0),(0,1),back=False)); p=at(-11.2,-1.0); pot(M,lambda s,t:(p[0]+s,p[1]+t),0,0,.2,.85,(.42,.43,.43),g0); solid(col,rect(lambda s,t:(p[0]+s,p[1]+t),-.2,.2,-.2,.2))
    at2=frame(*fr(1484.0,-2134.5,1487.5,-2134.5)); y=ground(*at2(1.7,1.2)); q=rect(at2,0,3.5,0,2.5); prism(M,DT,q,y-.1,y+2.3,PAINT,li('2D4032'),g0,(PAINT,(.05,.07,.055))); f=face(M,at2(0,0),at2(3.5,0),y)[0]; [f(a,a+1.0,.9,1.6,LOUVRE,(.70,.70,.68),.02) for a in(.4,2.1)]; f=face(M,at2(0,2.5),at2(0,0),y)[0]; f(.7,1.8,.05,2.05,PAINT,(.35,.36,.36),.03); solid(col,q)
    p=W2(1516,-2133.6); y=ground(*p); post(M,p,y-.2,y+9,.24,*CN,g0); solid(col,[p,(p[0]+.2,p[1])])
def playgarden(M,DT,col):
    """village playground: ball court with circle, sand with a climbing tower, round sand with a wooden ship frame, swings"""
    g0=ground(*W2(1895,-2212)); G=lambda x,z,h=.05:(lambda p:P3(*p,ground(*p)+h))(W2(x,z)); SA=(GRAVEL,(.70,.61,.45)); WD=(WOOD,(.24,.16,.10)); LN=(PAINT,(.70,.70,.68))
    A=frame(*fr(1907.0,-2189.0,1930.8,-2184.6)); F=fr(1907.0,-2189.0,1930.8,-2184.6); paving(M,A,0,24.2,0,14,GRAVEL,(.080,.083,.087),g0,.04); g=lambda s,t:ground(*A(s,t))+.045
    def ln(a,b):
        n=max(1,round(math.dist(a,b)/3)); P=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]; [bar(DT,A(*p),A(*q),g(*p),g(*q),.07,.02,*LN,g0) for p,q in zip(P,P[1:])]
    [ln(a,b) for a,b in(((.6,.6),(23.6,.6)),((23.6,.6),(23.6,13.4)),((23.6,13.4),(.6,13.4)),((.6,13.4),(.6,.6)),((12.1,.6),(12.1,13.4)),((.6,4.8),(5.8,4.8)),((.6,9.2),(5.8,9.2)),((5.8,4.8),(5.8,9.2)),((23.6,4.8),(18.4,4.8)),((23.6,9.2),(18.4,9.2)),((18.4,4.8),(18.4,9.2)))]
    [ln((12.1+1.8*math.cos(i*math.pi/8),7+1.8*math.sin(i*math.pi/8)),(12.1+1.8*math.cos((i+1)*math.pi/8),7+1.8*math.sin((i+1)*math.pi/8))) for i in range(16)]
    for s,k in((.2,1),(24.0,-1)):
        p=A(s,7); y=ground(*p); post(M,p,y-.2,y+3.4,.13,PAINT,(.35,.36,.37),g0); bar(M,p,A(s+k*.9,7),y+3.3,y+3.3,.08,.08,PAINT,(.35,.36,.37),g0); bar(M,A(s+k*.9,6.1),A(s+k*.9,7.9),y+2.9,y+2.9,.05,1.05,PAINT,(.80,.80,.78),g0); [bar(M,A(s+k*(1.2+.22*math.cos(i*math.pi/4)),7+.22*math.sin(i*math.pi/4)),A(s+k*(1.2+.22*math.cos((i+1)*math.pi/4)),7+.22*math.sin((i+1)*math.pi/4)),y+3.05,y+3.05,.03,.03,PAINT,(.60,.15,.04),g0) for i in range(8)]; solid(col,[p,(p[0]+.15,p[1])])
    fan(M,[G(1892,-2226.6),G(1893.4,-2222.2),G(1902.0,-2223.8),G(1901.4,-2229.0)],*SA,g0,True); fan(M,[G(1901.4,-2229.0),G(1902.8,-2217.2),G(1913.8,-2220.4),G(1910.4,-2232.0)],*SA,g0,True)
    c=(1887.0,-2211.6); [fan(M,[G(*c),G(c[0]+4.6*math.cos(k*math.pi/12),c[1]+6.6*math.sin(k*math.pi/12)),G(c[0]+4.6*math.cos((k+1)*math.pi/12),c[1]+6.6*math.sin((k+1)*math.pi/12))],*SA,g0,True) for k in range(24)]
    def tower(x,z,a,cl):
        at=frame(*fr(x,z,x+1.6*math.cos(a),z+1.6*math.sin(a))); y=ground(*at(.8,.8)); [post(M,at(s,t),y-.1,y+2.7,.13,*WD,g0) for s in(0,1.6) for t in(0,1.6)]; prism(M,DT,rect(at,-.05,1.65,-.05,1.65),y+1.35,y+1.43,*WD,g0,under=True); [bar(M,at(*p),at(*q),y+k,y+k,.05,.12,*WD,g0) for p,q in(((0,1.6),(1.6,1.6)),((1.6,0),(1.6,1.6))) for k in(1.7,2.0)]
        [fan(M,[P3(*at(-.2,.8+k*1.05),y+2.6),P3(*at(1.8,.8+k*1.05),y+2.6),P3(*at(1.8,.8),y+3.3),P3(*at(-.2,.8),y+3.3)],PAINT,cl,g0,True) for k in(-1,1)]; fan(M,[P3(*at(-3.0,.5),y+.25),P3(*at(0,.5),y+1.42),P3(*at(0,1.1),y+1.42),P3(*at(-3.0,1.1),y+.25)],PAINT,(.55,.56,.57),g0,True); [bar(M,at(-3.0,t),at(0,t),y+.25,y+1.42,.05,.2,PAINT,cl,g0) for t in(.5,1.1)]; [bar(M,at(1.75+i*.12,.4),at(1.75+i*.12,1.2),y+1.2-i*.28,y+1.2-i*.28,.07,.05,*WD,g0) for i in range(5)]; solid(col,rect(at,-3,2.3,0,1.6))
    tower(1904.0,-2222.5,-.25,(.55,.05,.04)); tower(1886.4,-2213.0,1.2,(.05,.18,.45))
    for x,z in((1888.5,-2233.5),(1908.0,-2227.5)):
        at=frame(*fr(x,z,x+3.4,z+.8)); y=ground(*at(1.7,0)); [bar(M,at(s,t),at(s,0),y,y+2.3,.09,.09,*WD,g0) for s in(0,3.5) for t in(-.9,.9)]; bar(M,at(0,0),at(3.5,0),y+2.3,y+2.3,.1,.1,*WD,g0); [(bar(M,at(s-.22,0),at(s+.22,0),y+.5,y+.5,.16,.04,PAINT,(.05,.05,.055),g0),[bar(M,at(s+k,0),at(s+k,.01),y+.5,y+.5,.015,1.8,PAINT,(.4,.4,.4),g0) for k in(-.2,.2)]) for s in(1.0,2.5)]; solid(col,[at(0,0),at(3.5,0)])
    [solid(col,bench(M,p,d)) for p,d in(((1880.5,-2205),(.3,.95)),((1897.5,-2214.6),(1,.1)),((1915.6,-2214),(.2,.98)))]; at=frame(*fr(1896,-2208,1898,-2208)); table(M,DT,at,1,1,g0); solid(col,rect(at,0,2,.2,1.8))
def cemetery(M,DT,col):
    """churchyard: axial path, rows of dark headstones, hexagonal urn wall, tall cross, telephone mast"""
    import random
    r=random.Random(7); F=fr(2214,-2099,2223.71,-2101.385); at=frame(*F); g0=ground(*at(0,25)); STN=((.10,.10,.105),(.16,.16,.165),(.24,.23,.22),(.30,.29,.27),(.07,.07,.075))
    def low(a,b,t):                                                    # clipped box between the rows
        for i in range(4): u,v=a+(b-a)*i/4,a+(b-a)*(i+1)/4; y=ground(*at((u+v)/2,t)); prism(M,DT,rect(at,u,v,t-.32,t+.32),y-.1,y+.45,GRAVEL,(.060,.115,.035),g0)
    def grave(s,t,k):
        y=ground(*at(s,t)); c=STN[r.randrange(5)]; prism(DT,DT,rect(at,s-.42,s+.42,t-.95*(1 if k>0 else 1),t+.95),y-.05,y+.22+.1*r.random(),STONE,c,g0); h=.75+.45*r.random(); e=.86*k; prism(M,DT,rect(at,s-.40,s+.40,t+e-.07,t+e+.07),y,y+h,STONE,c,g0); r.random()<.45 and bush(DT,at,s+.1,t-.3*k,.25,.16,.22,((.35,.05,.12),(.5,.4,.08),(.25,.08,.3),(.5,.5,.48))[r.randrange(4)],g0,r.randrange(99))
    for t in(4,7.6,11.2,14.8,18.4,22): [grave(3.0+i*1.25,t,1 if int(t*10)%2 else -1) for i in range(17) if r.random()<.9 and 3+i*1.25<25-t*.15]
    for t in(45,49): [grave(4.0+i*1.3,t,1) for i in range(9) if r.random()<.85]
    for t in(17.5,21.5,25.5,29.5): [grave(-6-i*1.35,t,1) for i in range(14) if r.random()<.72]
    [grave(-5-i*1.35,38.6,1) for i in range(15) if r.random()<.92]
    for t in(27,31.5,36,40.5): low(3,22,t)
    for t in(19.5,23.5,27.5,33.8): low(-24,-5,t)
    for a,b,t in((4,9,.2),(9.6,14.6,1.0)):                              # urn wall of hexagonal cells
        y=ground(*at(a,t)); R=face(M,at(a,t),at(b,t),y); q=rect(at,a,b,t,t+.55); prism(M,DT,q,y-.1,y+1.65,CONCRETE,(.34,.36,.34),g0); solid(col,q)
        for j in range(3):
            for i in range(9):
                u=.38+i*.53+(.26 if j%2 else 0)
                if u<4.75: [fan(M,[R[1](u+d*math.cos(k*math.pi/3+math.pi/6),.33+j*.47+d*math.sin(k*math.pi/3+math.pi/6),e) for k in range(6)],STONE,c,g0) for d,e,c in((.29,.02,(.46,.47,.45)),(.21,.03,(.13,.13,.135)))]
    p=at(-.2,58.5); y=ground(*p); BZ=(PAINT,li('5A4A38')); prism(M,DT,rect(lambda s,t:(p[0]+s,p[1]+t),-.6,.6,-.6,.6),y-.1,y+.4,*PLS,g0); post(M,p,y+.4,y+3.6,.16,*BZ,g0); u=F[1]; bar(M,(p[0]-u[0]*.62,p[1]-u[1]*.62),(p[0]+u[0]*.62,p[1]+u[1]*.62),y+2.65,y+2.65,.15,.16,*BZ,g0); solid(col,rect(lambda s,t:(p[0]+s,p[1]+t),-.6,.6,-.6,.6))
    p=at(2.4,6); y=ground(*p); prism(M,DT,rect(lambda s,t:(p[0]+s,p[1]+t),-.3,.3,-.09,.09),y-.1,y+1.9,CONCRETE,(.52,.52,.50),g0)
    p=W2(2240,-2137); y=ground(*p); S=(METAL,(.40,.42,.43)); [post(M,p,y+i*4.5-.1,y+(i+1)*4.5,.62-.07*i,*S,g0) for i in range(6)]; [post(M,(p[0]+.55*math.cos(a),p[1]+.55*math.sin(a)),y+z,y+z+2.0,.26,PAINT,(.62,.63,.62),g0) for z in(24.8,) for a in(0,2.1,4.2)]; solid(col,rect(lambda s,t:(p[0]+s,p[1]+t),-.4,.4,-.4,.4))
    rail(M,[(-28.5,2),(-28.5,42)],at,1.5,g0,tint=(.04,.13,.06),mids=(.15,.3,.45,.6,.75,.9),col=col,step=2.5)
ZDU=(.864,-.503); ZDV=(.503,.864)
def zp(u,v): return 2180.5+ZDU[0]*u+ZDV[0]*v,-1540.5+ZDU[1]*u+ZDV[1]*v
ZDQ=[zp(-54,-34),zp(54,-34),zp(54,34),zp(-54,34)]
def football(M,DT,col,part):
    """Zwarte Duivels: field with goals, dugouts, lights, rail, green fence along the Beekstraat with nets on wooden poles, ticket box"""
    g0=ground(*W2(2180,-1540)); n=lambda q:(q[0],-q[1]); K=(lambda x:x>=2212) if part else (lambda x:x<2212); chalk(DT,ZDQ,g0,K); WR=(.72,.73,.72)
    for v in(-36.5,36.5):
        P=[zp(-54+i*4.5,v) for i in range(25)]
        for a,b in zip(P,P[1:]):
            if K((a[0]+b[0])/2) and not(v>0 and 22<a[0]*0+b[0]-2200<24): wires(M,DT,col,[a,b],(1.0,),1.05,4.5,PAINT,WR,g0,.06,.06,near=DT)
    for u in(-32,32):
        for v in(-39,39):
            p=zp(u,v); K(p[0]) and (mast(M,DT,n(p),n(zp(0,0)),g0,16),solid(col,[W2(*p),W2(p[0]+.2,p[1])]))
    if part: return
    goals(M,DT,[n(ZDQ[3]),n(ZDQ[0]),n(ZDQ[1]),n(ZDQ[2])],2.0,g0); GR=li('334836'); fe=[(2114.2,-1543.0),(2127.4,-1520.0),(2149.6,-1481.2)]; wires(M,DT,col,fe,(.1,.45,.8,1.15,1.5,1.75),1.8,2.6,PAINT,GR,g0,.07,.03)
    a,b=np.array((2119.6,-1530.6)),np.array((2137.4,-1499.6)); wires(M,DT,col,[tuple(a),tuple(b)],tuple(.6+i*.9 for i in range(9)),8.4,7.2,WOOD,(.16,.12,.09),g0,.2,.015)
    at=frame(*fr(2159.4,-1473.9,2155.3,-1471.4)); y=ground(*at(2.4,1.4)); q=rect(at,0,4.8,0,2.8); prism(M,DT,q,y-.1,y+2.45,PLASTER,li('D8D6CC'),g0); prism(M,DT,q.buffer(.03,join_style=2),y-.1,y+.45,PLASTER,li('4A4E48'),g0); prism(M,DT,q.buffer(.35,join_style=2),y+2.45,y+2.6,PAINT,li('2C2E30'),g0,under=True); f=face(M,at(0,0),at(4.8,0),y)[0]; [(f(a_-.06,b_+.06,z0-.06,z1+.06,PAINT,WHT,.02),f(a_,b_,z0,z1,PAINT,(.06,.065,.07),.04)) for a_,b_,z0,z1 in((.5,1.1,1.1,1.7),(1.9,2.8,1.05,1.85),(3.7,4.15,1.2,1.65))]; solid(col,q)
    for i in range(4): f(1.9+i*.225,2.1+i*.225,2.0,2.3,PAINT,(.45,.05,.05) if i%2 else WHT,.03)
def dugout(M,DT,col):
    """covered stand of dark sheet along the long side, open to the field"""
    a,b=np.array(W2(2150.6,-1565.8)),np.array(W2(2172.2,-1578.2)); u=(b-a)/np.linalg.norm(b-a); at=lambda s,t:(a[0]+u[0]*s-u[1]*t,a[1]+u[1]*s+u[0]*t); L=float(np.linalg.norm(b-a)); g0=ground(*at(L/2,1)); n=6
    [post(M,at(L*i/n,t),g0-.2,g0+2.35,.1,PAINT,(.4,.42,.43),g0) for i in range(n+1) for t in(0,2.0)]; prism(M,DT,rect(at,-.3,L+.3,-.3,2.3),g0+2.35,g0+2.48,METAL,(.10,.105,.11),g0,under=True); bar(M,at(0,2.0),at(L,2.0),g0-.1,g0-.1,.06,2.45,METAL,(.10,.12,.11),g0); bar(M,at(.3,1.5),at(L-.3,1.5),g0+.45,g0+.45,.35,.05,WOOD,(.26,.18,.12),g0); solid(col,[at(0,2),at(L,2)])
def skate(M,DT,col):
    """skate corner on asphalt: quarter pipe with railing, second ramp, ledges, rail"""
    g0=ground(*W2(1148.6,-2041)); at=frame(*fr(1140,-2025,1157,-2025)); paving(M,at,0,17,0,38,GRAVEL,(.115,.117,.12),g0,.05); CO=(PAINT,(.35,.36,.36)); GA=[(.05,.30,.45),(.55,.08,.25),(.60,.42,.05),(.10,.35,.12),(.30,.10,.40)]
    def ramp(s0,s1,t0,k,h):
        y=ground(*at((s0+s1)/2,t0))
        pr=[(t0-k*h*1.5*(1-i/6),h*(i/6)**1.9) for i in range(7)]+[(t0+k*1.2,h),(t0+k*1.2,0)]
        for (a,z),(b,w_) in zip(pr,pr[1:]): fan(M,[P3(*at(s0,a),y+z+.05),P3(*at(s1,a),y+z+.05),P3(*at(s1,b),y+w_+.05),P3(*at(s0,b),y+w_+.05)],*CO,g0,True)
        for s in(s0,s1): fan_poly(M,[P3(*at(s,a),y+z+.05) for a,z in pr],(PAINT,(.22,.23,.23)),g0,0); fan_poly(M,[P3(*at(s,a),y+z+.05) for a,z in pr][::-1],(PAINT,(.22,.23,.23)),g0,0)
        n=int((s1-s0)/1.6); a,b=(at(s1,t0+k*1.22),at(s0,t0+k*1.22)) if k>0 else (at(s0,t0+k*1.22),at(s1,t0+k*1.22)); f=face(M,a,b,y)[0]; [f(.15+i*1.6,1.6+i*1.6,.2,h-.15,PAINT,GA[i%5],.02) for i in range(n)]; [post(M,at(s0+(s1-s0)*i/n,t0+k*1.15),y+h,y+h+1.05,.05,*(PAINT,(.45,.46,.47)),g0) for i in range(n+1)]; [bar(M,at(s0,t0+k*1.15),at(s1,t0+k*1.15),y+h+z,y+h+z,.05,.05,PAINT,(.45,.46,.47),g0) for z in(.5,1.05)]; solid(col,rect(at,s0,s1,*sorted((t0-k*h*.6,t0+k*1.2))))
    ramp(.6,16.4,33.4,1,1.5); ramp(6,16,3.0,-1,1.1)
    for b in((4.5,7.5,20.5,21.5),(4.5,5.5,21.5,23.5),(1.0,1.8,10,14),(14.6,15.4,14,18)): y=ground(*at(b[0],b[2])); q=rect(at,*b); prism(M,DT,q,y,y+.45,PAINT,(.30,.31,.31),g0); solid(col,q)
    y=ground(*at(11.5,22)); bar(M,at(11.5,19.5),at(11.5,24.5),y+.45,y+.45,.06,.06,PAINT,(.5,.51,.52),g0); [post(M,at(11.5,t),y,y+.45,.06,PAINT,(.5,.51,.52),g0) for t in(19.6,24.4)]; solid(col,[at(11.5,19.5),at(11.5,24.5)])
def pondside(M,DT,col):
    """fishing pond: wooden stages and benches, picnic table near the hut; lattice sides of the iron foot bridge over the Nete"""
    g0=ground(*W2(1160,-2505)); WD=(WOOD,(.22,.16,.11))
    for x,z in((1151.0,-2496),(1168.5,-2436),(1156.5,-2400),(1158.0,-2360)): solid(col,bench(M,(x,z),(0,-1),back=False))
    at=frame(*fr(1164,-2533,1166,-2533)); table(M,DT,at,1,0,g0); solid(col,rect(at,0,2,-.8,.8)); IR=(PAINT,li('4F5A55')); A,B=(1134.4,-2535.5),(1134.0,-2551.5); u=np.array((B[0]-A[0],B[1]-A[1])); L=np.linalg.norm(u); u=u/L; v=np.array((-u[1],u[0])); y=max(ground(*W2(*A)),ground(*W2(*B)))
    for k in(-2.6,2.6):
        P=[W2(*(np.array(A)+u*(L*i/8)+v*k)) for i in range(9)]; Y=[ground(*p) for p in P]; y0=max(Y[0],Y[-1])
        [post(M,p,y0-.6,y0+1.35,.09,*IR,g0) for p in P]; [bar(M,p,q,y0+z,y0+z,.08,.09,*IR,g0) for p,q in zip(P,P[1:]) for z in(-.15,1.3)]; [bar(DT,p,q,y0+a,y0+b,.05,.05,*IR,g0) for p,q in zip(P,P[1:]) for a,b in((-.1,1.3),(1.3,-.1))]; solid(col,[P[0],P[-1]])
def grotto(M,DT,col):
    """Lourdes grotto of rough stones at the end of a hedged track"""
    F=fr(1052.0,-1620.6,1048.0,-1622.8); at=frame(*F); g0=ground(*at(2.3,0)); RK=[]; import random; r=random.Random(5)
    for j in range(9):
        z=.2+j*.42; hw=2.5-.07*j-.02*j*j
        for i in range(12):
            s=2.28-hw+2*hw*i/11; inside=abs(s-2.28)<1.15 and z<1.55+.95*math.sqrt(max(0,1-((s-2.28)/1.15)**2)); inside or RK.append((s,.1+.10*j+.2*r.random(),z,.62)); RK.append((s,1.9-.05*j,z,.7)) if i%2==0 else None
        [RK.append((2.28+k*(hw),t,z,.7)) for k in(-1,1) for t in(.7,1.3)]
    crumbs(M,at,RK+[(2.28+a,t,3.75+.1*b,.8) for a,b in((-1.1,0),(-.4,1),(.4,1),(1.1,0)) for t in(.8,1.5)],STONE,g0,9); prism(M,DT,rect(at,.9,3.6,1.45,2.3),g0-.1,g0+3.3,STONE,(.035,.035,.03),g0)
    prism(M,DT,rect(at,.7,3.9,-1.1,.9),g0-.1,g0+.16,*PLS,g0); prism(M,DT,rect(at,1.0,3.6,-.6,.9),g0+.16,g0+.32,*PLS,g0); prism(M,DT,rect(at,1.65,2.95,-.1,.5),g0+.32,g0+1.37,STONE,li('D6D4C9'),g0); [post(M,at(s,.1),g0+1.37,g0+1.5,.07,PAINT,(.55,.03,.03),g0) for s in(1.8,2.0,2.6,2.8)]; [prism(M,M,rect(at,2.3-a,2.3+a,1.05-a,1.05+a),g0+z0,g0+z1,PAINT,c,g0) for a,z0,z1,c in((.2,1.37,1.5,(.5,.49,.45)),(.13,1.5,2.05,(.74,.75,.74)),(.15,2.05,2.2,(.10,.22,.48)),(.08,2.2,2.4,(.70,.62,.55)))]
    p=rect(at,.4,1.1,-.6,-.15); prism(M,DT,p,g0,g0+.35,*PLS,g0); [bush(DT,at,.55+i*.2,-.38,.3,.14,.22,((.5,.05,.08),(.55,.5,.1),(.5,.5,.5))[i],g0,i) for i in range(3)]; solid(col,rect(at,-.3,4.9,0,2.3)); x,z=pos(F,.2,-3.0); solid(col,bench(M,(x,z),(-.3,-.95),(.20,.14,.10),(.12,.09,.07)))
def gate(M,DT,col):
    """entrance of the castle on the Heide: stone posts, black bollard, white banner poles, temporary fence"""
    g0=ground(*W2(2438,-2442)); at=frame(*fr(2435.1,-2440.35,2443.8,-2445.35)); PS=(STONE,li('B8B3A4'))
    for s in(.4,6.2): q=rect(at,s-.3,s+.3,-.3,.3); y=ground(*at(s,0)); prism(M,DT,q,y-.2,y+1.75,*PS,g0); prism(M,DT,q.buffer(.08,join_style=2),y+1.75,y+1.92,*PS,g0,under=True); prism(M,DT,q.buffer(-.1,join_style=2),y+1.92,y+2.15,*PS,g0); solid(col,q)
    pillar(M,at(3.3,0),.95,g0,.07,(.03,.03,.033)); [flagpole(M,at,s,.8,6.0,[(.80,.80,.77)],g0,.9,2.6) for s in(-1.6,8.4)]; p=rect(at,9.2,10.2,-.3,.2); y=ground(*at(9.7,0)); prism(M,DT,p,y-.1,y+1.3,PAINT,(.30,.32,.32),g0); solid(col,p)
    for s in(-6.2,-2.7,9.0,12.5):
        if s!=9.0: y=ground(*at(s,1.2)); G=(PAINT,(.45,.46,.47)); [post(M,at(a,1.2),y,y+2.0,.045,*G,g0) for a in(s,s+3.4)]; [bar(DT,at(s,1.2),at(s+3.4,1.2),y+z,y+z,.025,.025,*G,g0) for z in(.1,.45,.8,1.15,1.5,1.98)]; [post(DT,at(s+i*.34,1.2),y+.1,y+2.0,.02,*G,g0) for i in range(1,10)]; solid(col,[at(s,1.2),at(s+3.4,1.2)])
def motte(M,DT,col):
    """castle mound in the wood: a small sign on two posts and a fallen trunk to sit on"""
    at=frame(*fr(2009,-2446,2010.2,-2446.4)); y=ground(*at(.5,0)); WD=(WOOD,(.24,.16,.10)); [post(M,at(s,0),y-.2,y+1.15,.09,*WD,y) for s in(0,.9)]; bar(M,at(-.05,0),at(.95,0),y+.85,y+.85,.04,.30,PAINT,(.80,.80,.77),y); solid(col,[at(0,0),at(.9,0)]); solid(col,bench(M,(1999.5,-2452.5),(.9,.4),back=False))
def nets(M,DT,col):
    """rails of the bridge over the Grote Nete in the Netestraat"""
    g0=ground(*W2(1834,-2500)); G=(.40,.42,.43)
    for (x0,z0),(x1,z1) in(((1828.6,-2498.5),(1822.9,-2519)),((1839.4,-2498.5),(1835.4,-2521))): P=[W2(x0+(x1-x0)*i/9,z0+(z1-z0)*i/9) for i in range(10)]; y=max(ground(*P[0]),ground(*P[-1])); [post(M,p,y-.3,y+1.05,.07,PAINT,G,g0) for p in P]; [bar(M,p,q,y+z,y+z,.05,.05,PAINT,G,g0) for p,q in zip(P,P[1:]) for z in(.35,.7,1.02)]; [bar(M,p,q,y-.35,y-.35,.35,.45,CONCRETE,(.33,.32,.30),g0) for p,q in zip(P,P[1:])]; solid(col,[P[0],P[-1]])
def churchlamps(M,DT,col):
    g0=ground(*W2(1960,-2160))
    for x,z,d in((1888.2,-2113.9,(.54,.84)),(1913.1,-2130.5,(.54,.84)),(1938.1,-2148.0,(.54,.84)),(1970.8,-2157.1,(-.54,-.84)),(1993.1,-2184.5,(.54,.84)),(2027.1,-2203.5,(.54,.84))): lamp(M,W2(x,z),g0,5.4,d); solid(col,[W2(x,z),W2(x+.15,z)])
def signs(M,DT,col):
    """sign and driveway hedge posts of the company south of the Stationsstraat, bin stand; signs blank"""
    at=frame(*fr(884,-1935,885.5,-1935)); y=ground(*at(.7,0)); prism(M,DT,rect(at,0,1.5,0,.14),y-.1,y+1.8,PAINT,WHT,y); face(M,at(0,0),at(1.5,0),y)[0](0,1.5,1.45,1.8,PAINT,(.05,.30,.12),.01); solid(col,[at(0,.07),at(1.5,.07)])
BUILD={4152923:church,4152915:ceu,6013029:van,4152929:ster,4152930:plain(fr(1846.43,-2126.72,1847.35,-2118.60),8.17,[('m',(-1,9,-1,8),('t',(0,5.4),(4,9.5),(8,6.5)),pt('E3DCC8',PLASTER),ops('1.3:1.1:g 3.2:1.0:d 5.2:1.2:g 7.1:1.0:g 1.3:1.1:u 3.7:1.1:u 6.4:1.1:u',5.6,**WTF),dict(roof=DKT,ov=.2)),('m',(-1,9,8,20),('flat',3.1),pt('E3DCC8',PLASTER),[],{})]),
 4152867:apo,4152868:mrj,4152869:vrd,4152873:pol,6769813:fru,4152813:bij,6013046:bkr,4152852:sul,4152839:dil,4152840:dil_r,4157128:kre,4152749:mee,4152668:hop,4152665:hil,7386202:sck,5602930:sch,5602793:scw,4152944:sco,4153456:pas,5250312:gci,4153437:luc,4153445:yse,5602786:d04,4153573:rth,6694043:luk,673869:canopy,7278281:jys,6012912:spe,6166931:ark,
 4154551:spa,5250434:chi,4157105:kap,7805652:dou,6827839:kas,4153802:aal,5602819:rem,4153251:vis,4154740:zdc,673885:beg,6694029:luifel,7434233:hal,7306345:ka1,7070289:ka2,**HOUSES_,**BUN}
_at=lambda f,*k:lambda *a:f(*a,*k)
BUILD.update({k:lambda g,M,DT,g0,zb,col:1 for k in(4154798,760820)})                       # ticket box: built with the football field
SITES={-2:((1858,-2159),ruin),-3:((1838,-2104),square),-4:((1978.1,-2177.6),manneke),-5:((1700.5,-2197.5),bookbox),-6:((1500,-2147),park),-7:((1895,-2208),playgarden),-8:((2205,-2125),cemetery),-9:((2150,-1540),_at(football,0)),-18:((2161,-1572),dugout),-10:((2215,-1540),_at(football,1)),-11:((1148.6,-2041),skate),-12:((1150,-2480),pondside),-13:((1049.7,-1622),grotto),-14:((2438,-2442),gate),-15:((2005,-2450),motte),-16:((1834,-2505),nets),-17:((1960,-2160),churchlamps)}
# ================= ground, green, parked cars around the pinned places
PAVED=[(VAN,-1,8,-4,0),(STR_,-1,15.5,-3,0),(LUC,-1,11,-5,0),(YSE,-1,13,-4,0),(D04,-1,9,-6,0),(DOU,-2,26,-10,0),(HIL,-1,21,-9,0),(HOP,11,20,-1.5,3),(FRU,-2,6,-5,0),(BIJ,-1,16,-4,0),(DIL,-1,17,-4,0),(KRE,-2,19,-3,0),(SPA,7.5,13,-9.5,0)]
NOCAR=[(fr(1702,-2193,1704,-2193),0,0,10),(VAN,3,-5,8),(VRD,5,-6,10),(FRU,2,-5,8),(BIJ,8,-6,11),(BKR,6,-6,10),(SUL,5,-6,9),(DIL,5,-6,10),(KRE,6,-6,11),(MEE,2,-7,11),(HOP,6,-6,10),(HIL,9,-8,13),(LUC,5,-6,10),(YSE,6,-6,10),(D04,4,-6,9),(SPA,11,-7,13),(DOU,12,-6,14),(APO,2,-5,8),(MRJ,3,-5,8),(POL,7,-5,9),(CEU,2,-5,8),(STR_,7,-5,10),(PAS,6,-7,12),(SCH,6,-6,9),(SCK,10,-6,12),(KAP,1.3,-3,7),(fr(1834,-2104,1840,-2104),0,0,16)]
def _green():
    P=lambda F,s,t,r_:(*pos(F,s,t),r_)
    hedges=[(1701.5,-2172.6,1693.5,-2171.6,1.3,1.0),(1688.0,-2171.0,1676.0,-2168.0,.9,.9),(1698.0,-2198.8,1696.0,-2212.0,1.5,.8),(2216.5,-2098.0,2232.0,-2093.5,1.1,.6),(1048.0,-1625.5,1036.0,-1643.0,1.8,.8),(1140,-2023.5,1157,-2023.5,.7,.7)]
    trees=[(*pos(VRD,1.0,-5.6),4.2,1.35,0),(*pos(VRD,7.6,-5.4),4.2,1.35,0),(*pos(APO,-2.6,-4.6),4.2,1.35,0),(*pos(APO,5.6,-4.4),4.2,1.35,0),(1832,-2116.0,7,2.0,0),(1836.5,-2106.5,7,2.0,0),(1845.5,-2093,6.5,1.9,0),(1852.5,-2096.5,6.5,1.9,0),(1972.0,-2174.6,6,1.7,0),(1968.8,-2172.4,6,1.7,0),(1965.6,-2170.2,6,1.7,0)]+[(1484+i*6.4,-2161.5,9,2.7,0) for i in range(1,6)]+[(1483.6,-2155+i*6,8.5,2.5,0) for i in range(3)]
    clears=[P(VAN,3,-3,4),P(LUC,5,-3,5),P(YSE,6,-3,6),P(D04,4,-4,5),P(DOU,3,-5,6),P(DOU,12,-5,7),P(DOU,21,-5,6),P(HIL,4,-5,6),P(HIL,14,-5,6),P(HOP,14,0,4),P(FRU,2,-3,4),P(JYS,6,-4,8),P(PAS,6,-4,6),P(LUK,8,-6,8),P(LUK,24,-6,8),P(KAP,1.3,2,5),P(SPA,10,-5,6),P(SPA,2,-5,5),P(SPA,19,-5,5),P(GCF,2,-3,6),
     (1838.2,-2095.4,5),(1834,-2110.5,3.5),(1843,-2102,3),(1849,-2100,2),(1978.1,-2177.6,5),(1700.5,-2197.0,1.6),(1910,-2195,6),(1919,-2195,7),(1928,-2195,6),(1897,-2225,5),(1907,-2225,7),(1887,-2212,7),(1890,-2233,4),(1148,-2060,9),(1148,-2045,9),(1148,-2030,9),(1050,-1621.5,4.5),(1046,-1628,4.5),(2438,-2442,4.5),(2434,-2450,2.5),(1858,-2159,16),(1136,-2545,4),(1155,-2512,9),(1487.5,-2147.5,5),(1486,-2135.5,3),(1500,-2147,8)]
    clears+=[(*zp(u,v),7.5) for u in range(-54,60,9) for v in range(-36,40,9)]+[(2214-14*i/6-6+j*7.5,-2099-57*i/6+(2 if j<2 else 0),5.5) for i in range(7) for j in range(-2,4)]
    return hedges,trees,[tuple(map(float,q)) for q in clears]
GREEN=_green()
NOPROP=[(1661.8,-2095.8)]                                                # the book house stands across the street in reality
FLAT=[([(1840.5,-2478),(1841.5,-2499),(1836.5,-2521),(1834,-2536),(1822,-2536),(1822.5,-2519),(1828.5,-2499),(1829,-2478)],2.5),([(1126,-2510),(1144,-2510),(1144,-2528),(1137.4,-2529),(1137.0,-2564),(1131.6,-2564),(1131.8,-2529),(1126,-2528)],2.5)]          # road and cycle bridge over the Nete: the height scan shows the river below them
PATHS=[([(1834.4,-2495),(1829.0,-2522)],9.4,'road'),([(1134.6,-2526),(1134.2,-2556)],4.4,'road'),([(2442.5,-2435),(2438,-2442.5),(2433,-2452),(2427,-2461),(2424,-2469),(2434,-2474.5),(2448,-2482)],2.6,'track'),([(2214,-2098),(2207,-2126),(2200,-2155.5)],2.8,'road')]
SLABS=['Netestraat','Ramselsesteenweg','Dreef']                          # concrete over their whole length
WIRED=['Netestraat','Dreef','Jozef Michielsstraat','Beekstraat']
CENTRE=['Stationsstraat','Heide','Corbeillestraat']

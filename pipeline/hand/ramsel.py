"""Ramsel: everything set by hand. Names and coordinates (x east, z south of the church of Houtvenne, in metres) as in hand/README.md."""
START=(1685,1023)                                                       # crossroads below the church
GONE=('A-terrein (2024) K Ramsel FC','Klein veld K Ramsel FC','U9-U8 terrein K R FC','Harmonie 6')     # one entry for the club; Harmonie 6 is Westmeerbeek
PLACES=[dict(name='K Ramsel FC',x=1402.0,z=1537.0,kind='pitch')]
# waypoints; the shortest way over the streets is filled in
RIDES=[('dorp','Round the village',[(1685,1023),(1483,1067),(1360,1082),(1432,1377),(1769,1306),(1762,1243),(1699,1063),(1685,1023)]),
 ('spoor','The old railway',[(1307,1650),(1254,1285),(1200,1002),(1143,610),(1138,152)]),
 ('noord','Hooilaar and back',[(1685,1023),(1551,520),(1369,-158),(1745,-26),(1987,58),(2463,226),(2252,637),(2037,789),(1752,988),(1685,1023)]),
 ('heuvels','Over the hills',[(1685,1023),(1360,1082),(1290,1414),(1360,1721),(1508,1663),(1834,1523),(1938,1742),(2026,1830),(2092,1914),(2303,1839),(2462,1775),(2506,1644),(2616,1640),(2641,1545),(2252,1292),(1899,1214),(1755,1206),(1685,1023)])]
PIGEONS=16
# hidden places: id: (x, z, radius or 0, name, sentence, clue)
SECRET={
 'claypit':(1563,1489,75,'The clay pit pond','A pond left where clay used to be dug.','South of the village, water fills a hole that people dug.'),
 'lake':(1824,420,95,'The long pond','The largest water on this side of the border.','North of the church, between two roads, lies more water than you would expect.'),
 'summit':(2204,1722,45,'The hills of Ramsel','Above 25 metres: higher than anything in Houtvenne.','Houtvenne has nothing this high. Climb in the south-east.'),
 'railway':(1200,1002,0,'The old railway','Trains used to run here. Now it is a cycle route.','A very straight path west of the village has no bends for a reason.'),
 'chapel':(1125,714,0,'The chapel on the Kapelleweg','A roadside chapel on the heritage list.','A street in the west is named after it.'),
 'shrine':(1866,1215,0,'The shrine with two benches','A small roadside shrine. Take a seat.','East of the village someone put two benches beside a shrine.'),
 'horses':(1632,1670,55,'The riding ground','An outdoor ring for horses.','Near the southern edge of the woods, horses go round and round.')}
TEXT={
 'Sint-Hubertuskerk':('The parish church, named after the patron saint of hunters.',),
 'S/Sgt Thomas J. Morrow':('A memorial beside the church.','Memorial to S/Sgt Thomas J. Morrow'),
 'Oud Gemeentehuis Ramsel':('The town hall from the days when Ramsel was a municipality of its own.','The old town hall'),
 'Kleiputsite':('A park around the old clay pits.','The clay pits'),
 'Vrije Basisschool De Bolster':('The primary school in the Schoolstraat.',),
 'Kleuterschool De Bolster':('Where the youngest of Ramsel start.','Nursery school De Bolster'),
 'KFC Ramsel':('The old field next to the school. Nobody has played here for years: grass and wild flowers took over.','The old football field'),
 'K Ramsel FC':('Football beside the clay pits.',),
 'Dr. Van der Mieren Kris':('The doctor on the Ramselsesteenweg.','The doctor’s practice'),
 'Apotheek Peeters':('The pharmacy near the church.',),
 'Bakkerij Gezel - Peeters':('The bakery on the way out of the village to the north-east.',),
 'Ramselse Boekhandel':('Newspapers, books and a chat in the Stationsstraat.',),
 'Oud Ramsel':('The old pub at the crossroads, right behind the church.',),
 'Dancing Heuvelhof':('A dance hall at the edge of the village.',),
 'Bosuil':('Information board of a walking route.','Walking route Bosuil'),
 'roteinde speeltuin':('A playground in the Roteinde.','Playground Roteinde'),
 'Hotel Amethist':('The hotel, south of the centre.',),
 'Ramsel Nachtwinkel':('The night shop.',)}

# ================= buildings. Frames as in streetfronts.py: s from left to right along the street front, t into the building, z above the ground
import math
import numpy as np
BRICK_R,BRICK_O,BRICK_B,BRICK_D,PLASTER,CONCRETE,WOOD,TILE,SLATE,GRAVEL,METAL,PAINT,GLASS,DOOR,STONE,SOLAR,LOUVRE,LEADED=range(18)      # as in buildings.py
def fr(xl,zl,xr,zr): L=math.hypot(xr-xl,zr-zl); return ((xl,-zl),((xr-xl)/L,-(zr-zl)/L))        # from the left and right end of a front, in map coordinates
def bk(r,g,b,lay=BRICK_B):
    """brick in the colour measured from the street (sRGB): tint = linear colour / twice the mean of the texture"""
    m={BRICK_R:(.33,.147,.107),BRICK_O:(.42,.214,.126),BRICK_B:(.223,.147,.113),BRICK_D:(.078,.078,.074)}[lay]; return lay,tuple(round(min(.97,c**2.2/2/q),3) for c,q in zip((r,g,b),m))
CHF=((1694.86,-1039.43),(.9936,.1128))                      # church: s eastwards from the west front, t northwards, tower on s -.8..5.95, t 0..6.76
def church_hub(g,M0,DT,g0,zb,col):
    """Sint-Hubertuskerk: brick with dark ironstone, west tower with clocks in the foot of the spire, transept, three-sided choir, porch and two sacristies"""
    M=Fine(M0,1.0,1.5); at=frame(*CHF); BR=bk(.64,.48,.41); IR=(STONE,(.27,.175,.115)); BS=(STONE,(.29,.255,.22)); PALE=(STONE,(.60,.58,.52)); SL=(SLATE,(.115,.118,.128)); GUT=(PAINT,(.80,.79,.76)); P=lambda s,t,z:P3(*at(s,t),g0+z)
    LG=dict(kind='win',glass=LEADED,arch=1,frame=(.36,.36,.33),depth=.24,bars=0)
    def arch(R,Q,c,w,z0,z1,mat,k=.30,o=.05,rise=None,tooth=.16,step=.44):
        """jambs of long and short blocks and an arch of stones round an opening"""
        rise=w/2 if rise is None else rise; n=0; z=z0
        solid_=mat is not IR
        while z<z1-rise-.05:
            h=min(step if solid_ else .28,z1-rise-z); x=k+(tooth if n%2 else 0)
            if solid_ or n%2: R(c-w/2-x,c-w/2,z,z+h,*mat,o); R(c+w/2,c+w/2+x,z,z+h,*mat,o)
            z+=h; n+=1
        f=lambda i,q:(c+(w/2+q)*(i/4-1),z1-rise+(rise+q)*max(0,math.sin(math.pi*i/8))**.62)                # same curve as the opening in wall()
        for i in range(8):
            if not solid_ and i%2: continue
            q=k+(tooth if i%2 else 0); a,b,c_,d=f(i,0),f(i+1,0),f(i+1,q),f(i,q); fan(M,[Q(*a,o),Q(*b,o),Q(*c_,o),Q(*d,o)][::-1],*mat,g0,True)
    def walls(pts,top,wins={},skip=(),base=None,mat=BR,plinth=1.15,frieze=None):
        """pts counter-clockwise; wins {edge:[(middle,width,bottom,top,options)]}, top a height or {edge:[(share,z)..]}"""
        for i,(a_,b_) in enumerate(zip(pts,pts[1:]+pts[:1])):
            if i in skip: continue
            a,b=at(*a_),at(*b_); L=math.dist(a,b); T=top.get(i,[(0,top[None]),(1,top[None])]) if isinstance(top,dict) else [(0,top),(1,top)]; ops=[]; R,Q,N=face(M,a,b,g0)
            for c,w,z0,z1,o in wins.get(i,()):
                o={**LG,'rise':w/2,**o}; sur=o.pop('sur',IR); th=o.pop('tooth',.16); ops.append(dict(s0=c-w/2,s1=c+w/2,z0=g0+z0,z1=g0+z1,**o))
                if sur: arch(R,Q,c,w,z0,z1,sur,rise=o['rise'],tooth=th)
            wall(M,DT,a,b,zb if base is None else g0+base,[(L*u,g0+z) for u,z in T],*mat,ops,g0)
            if plinth:
                free=[(0,L)]
                for c,w,z0,z1,o in wins.get(i,()):
                    if z0<plinth: free=[(0,c-w/2),(c+w/2,L)]
                for u0,u1 in free: R(u0-.02,u1+.02,-.4,plinth,*IR,.07); R(u0-.02,u1+.02,plinth,plinth+.10,*BS,.09)
            if frieze:
                z=frieze; R(0,L,z,z+.42,*BR,.10); n=max(1,int(L/.52))
                for k in range(n): u=(k+.5)*L/n; R(u-.11,u+.11,z-.24,z,*BR,.10)
    def gutter(a,b,z): bar(M,at(*a),at(*b),g0+z,g0+z,.20,.17,*GUT,g0)
    def butt(s0,s1,t0,t1,z,step=None):
        r=rect(at,s0,s1,t0,t1); prism(M,DT,r,zb,g0+z,*BR,g0,BS); prism(M,DT,r.buffer(.06,join_style=2),zb,g0+1.35,*IR,g0,BS); prism(M,DT,r.buffer(.05,join_style=2),g0+z,g0+z+.14,*BS,g0,under=True)
        if step: c=r.centroid; prism(M,DT,r.buffer(-.13,join_style=2),g0+z+.1,g0+step,*BR,g0,BS); prism(M,DT,r.buffer(-.08,join_style=2),g0+step,g0+step+.12,*BS,g0,under=True)
    ax=3.42; k=1.016; Z=lambda t:8.7+k*(t+3.52)                                              # one roof slope from the west flanks to the choir
    small=dict(rise=.18,frame=(.72,.71,.68))
    # ---- nave with the flanks beside the tower; one bay hides behind the porch
    body=[(-.06,-2.78),(5.23,-2.78),(5.23,-3.52),(23.3,-3.52),(23.3,10.37),(5.23,10.37),(5.23,9.63),(-.06,9.63)]
    n=lambda c,lo=3.0:(c-5.23,1.9,lo,7.0,{}); nn=lambda c:(23.3-c,1.9,3.0,7.0,{})
    walls(body,{None:8.7,0:[(0,9.3),(1,9.3)],6:[(0,9.3),(1,9.3)],7:[(0,9.3),(1,9.3)]},{0:[(3.0,.95,1.85,3.75,dict(small,sur=PALE))],2:[n(9.25,5.2),n(13.3),n(17.37),n(21.4)],4:[nn(9.25),nn(13.3),nn(17.37),nn(21.4)],6:[(2.29,.95,1.85,3.75,dict(small,sur=PALE))]},skip=(3,),frieze=8.05)
    for e,c in((0,3.0),(6,2.29)):                                                              # round window high in both flanks
        a_,b_=body[e],body[e+1]; R,Q,N=face(M,at(*a_),at(*b_),g0); C=lambda r,d,m=18:[Q(c+r*math.cos(j*2*math.pi/m),6.1+r*math.sin(j*2*math.pi/m),d) for j in range(m)]; fan(M,C(.62,.03),*IR,g0); fan(M,C(.44,.045),LEADED,(.3,.4,.05),g0)
    for t0,t1,s in((-4.13,-3.5,1),(10.35,10.98,1)):
        for s0 in(11.0,15.02,19.08): butt(s0,s0+.62,t0,t1,6.0,7.5)
    butt(6.9,7.5,10.35,10.98,6.0,7.5)
    sl=lambda *p:fan(M,[P(s,t,z) for s,t,z in p],*SL,g0,True); E=lambda s,t:(s,t,Z(t)); m=lambda s,t:(s,2*ax-t)
    for q in(lambda s,t:(s,t,Z(t)),lambda s,t:(s,2*ax-t,Z(t))):
        sl(q(-.35,-3.1),q(6.17,-3.1),q(6.17,ax)); sl(q(5.0,-3.87),q(6.17,-3.87),q(6.17,-3.1),q(5.0,-3.1)); sl(q(6.17,-3.87),q(32.6,-3.87),q(32.6,ax),q(6.17,ax)); sl(q(32.6,-1.5),q(40.62,-1.5),q(39.4,ax),q(32.6,ax))
    sl((-.35,-3.1,Z(-3.1)),(6.17,ax,Z(ax)),(-.35,2*ax+3.1,Z(-3.1)))
    bar(M,at(6,ax),at(39.4,ax),g0+Z(ax)-.03,g0+Z(ax)-.03,.24,.13,PAINT,(.20,.205,.215),g0)
    for t in(-3.95,2*ax+3.95): gutter((5.1,t),(23.4,t),8.28)
    for t in(-3.18,2*ax+3.18): gutter((-.4,t),(5.1,t),8.98)
    gutter((-.43,-3.2),(-.43,0),8.98); gutter((-.43,6.8),(-.43,2*ax+3.2),8.98)
    for s,t in((5.35,-3.0),(-.15,-2.95),(22.95,-3.66),(5.35,9.85),(22.95,10.51)): post(DT,at(s,t),g0+.1,g0+8.4,.10,PAINT,(.30,.24,.20),g0)
    def lucarne(s,t,w=.62,out=-1):
        z=8.7+k*((t if out<0 else 2*ax-t)+3.52); q=lambda a,b,c:P(s+a,t+out*b,z+c); W_=GUT
        for a in(-w/2,w/2): fan(M,[q(a,0,0),q(a,0,.85),q(a,-.8,.85)],*W_,g0,True)
        fan(M,[q(-w/2,0,-.05),q(w/2,0,-.05),q(w/2,0,.85),q(0,0,1.35),q(-w/2,0,.85)],*W_,g0,True); fan(M,[q(-w/2+.12,.02,.10),q(w/2-.12,.02,.10),q(w/2-.12,.02,.75),q(-w/2+.12,.02,.75)],LOUVRE,(.10,.10,.10),g0,True)
        for a in(-1,1): fan(M,[q(a*(w/2+.1),.12,.78),q(0,.12,1.45),q(0,-1.35,1.45),q(a*(w/2+.1),-.75,.78)],*SL,g0,True)
    lucarne(13.6,-.3); lucarne(13.6,2*ax+.3,out=1); lucarne(36.0,1.0); lucarne(36.0,2*ax-1.0,out=1)
    # ---- transept
    s0,s1,t0,t1=23.3,32.5,-7.78,14.62; c=(s0+s1)/2; ez,rz=8.6,13.45; tr=[(s0,t0),(s1,t0),(s1,t1),(s0,t1)]; gb=[(0,ez+.12),(.03,ez+.12),(.5,rz+.22),(.97,ez+.12),(1,ez+.12)]; big=[(4.6,2.9,4.2,10.2,{}),(4.6,.62,11.3,12.35,{})]
    walls(tr,{None:ez,0:gb,2:gb},{0:big,2:big})
    for t,o in((t0,1),(t1,-1)):                                                                 # gables stand above the roof, stone on top
        for (u0,z0),(u1,z1) in zip(gb,gb[1:]): bar(M,at(s0+u0*9.2,t+o*.17),at(s0+u1*9.2,t+o*.17),g0+z0,g0+z1,.46,.09,PAINT,(.13,.135,.145),g0)
        w=o*.34; e=[(s0+u*9.2,z) for u,z in gb]; fan_poly(M,[P(s,t+w,z) for s,z in [(s1,ez-.3)]+e[::-1]+[(s0,ez-.3)]],BR,g0,0 if o>0 else 1); fan_poly(M,[P(s,t+w,z) for s,z in [(s1,ez-.3)]+e[::-1]+[(s0,ez-.3)]],BR,g0,1 if o>0 else 0)
        post(M,at(c,t+o*.17),g0+rz+.2,g0+rz+1.35,.09,*BS,g0); bar(M,at(c-.28,t+o*.17),at(c+.28,t+o*.17),g0+rz+1.0,g0+rz+1.0,.09,.09,*BS,g0)
        for a,b in((s0-.42,s0+.55),(s1-.55,s1+.42)): butt(a,b,*((t-.75,t+.02) if o>0 else (t-.02,t+.75)),5.4,7.9)
        for a,b in((s0-.42,s0+.02),(s1-.02,s1+.42)): butt(a,b,*((t+.05,t+.8) if o>0 else (t-.8,t-.05)),5.4,7.9)
    for a,o in((s0-.32,1),(s1+.32,-1)): fan(M,[P(a,t0+.3,ez-.33),P(a,t1-.3,ez-.33),P(c,t1-.3,rz),P(c,t0+.3,rz)],*SL,g0,True)
    bar(M,at(c,t0+.3),at(c,t1-.3),g0+rz-.03,g0+rz-.03,.22,.12,PAINT,(.20,.205,.215),g0)
    for a in(s0-.38,s1+.38):
        for q in((t0+.3,-3.9 if a<c else -1.5),(10.75 if a<c else 8.35,t1-.3)): gutter((a,q[0]),(a,q[1]),ez-.42)
    # ---- choir with three-sided end
    ch=[(32.5,-1.2),(40.5,-1.2),(43.24,1.5),(43.24,5.35),(40.5,8.04),(32.5,8.04)]; cw=lambda L,z0=4.6:[(L/2,1.35,z0,9.7,{})]
    walls(ch,11.0,{0:[(2.4,1.35,7.0,9.9,{}),(5.4,1.35,7.0,9.9,{})],1:cw(3.85),2:cw(3.85),3:cw(3.85),4:[(2.6,1.35,7.0,9.9,{}),(5.6,1.35,7.0,9.9,{})]},skip=(5,),frieze=10.3)
    A=[(40.62,-1.5),(43.54,1.38),(43.54,2*ax-1.38),(40.62,2*ax+1.5)]
    for a,b in zip(A,A[1:]): sl((*a,Z(-1.5)),(*b,Z(-1.5)),(39.4,ax,Z(ax))); gutter(a,b,Z(-1.5)-.12)
    for t in(-1.55,2*ax+1.55): gutter((32.9,t),(40.62,t),Z(-1.5)-.12)
    for (s,t),(ds,dt) in(((40.5,-1.2),(.38,-.92)),((43.24,1.5),(.92,-.38)),((43.24,5.35),(.92,.38)),((40.5,8.04),(.38,.92))):
        f=lambda u,v,s=s,t=t,ds=ds,dt=dt:at(s+ds*u-dt*v,t+dt*u+ds*v)
        for a,z0,z1,mt in((.82,-.4,1.4,IR),(.72,1.4,5.6,BR),(.42,5.6,8.4,BR)): q=orient(Polygon([f(-.2,-.33),f(a,-.33),f(a,.33),f(-.2,.33)])); prism(M,DT,q,g0+z0,g0+z1,*mt,g0,BS); prism(M,DT,q.buffer(.05,join_style=2),g0+z1,g0+z1+.13,*BS,g0,under=True)
    p=at(39.4,ax); post(M,p,g0+15.8,g0+17.5,.08,PAINT,(.05,.05,.05),g0); bar(M,at(39.4,ax-.4),at(39.4,ax+.4),g0+16.9,g0+16.9,.07,.07,PAINT,(.05,.05,.05),g0)
    # ---- sacristies and porch: low, hipped, with a white eaves board
    rw=dict(frame=(.80,.79,.76),glass=GLASS,arch=0,rise=0,rails=(.35,.75,1.15),bars=2,lit=.1,sur=None)
    def low(b,eave,ridge,wins,doors={},ov=.32,plinth=1.35):
        s0,s1,t0,t1=b; q=[(s0,t0),(s1,t0),(s1,t1),(s0,t1)]; walls(q,eave,{**wins,**doors},plinth=plinth); e=[(s0-ov,t0-ov),(s1+ov,t0-ov),(s1+ov,t1+ov),(s0-ov,t1+ov)]; roofto(M,at,e,eave+.02,ridge,*SL,g0)
        for a,b_ in zip(e,e[1:]+e[:1]): bar(M,at(*a),at(*b_),g0+eave-.20,g0+eave-.20,.10,.24,*GUT,g0)
    low((32.5,38.55,-6.1,-1.2),4.35,[(34.6,-3.65,6.15),(36.5,-3.65,6.15)],{0:[(1.7,.95,1.7,3.3,rw),(4.2,.95,1.7,3.3,rw)],1:[(1.6,.95,1.7,3.3,rw)]},{1:[(1.5,.95,1.7,3.3,rw),(3.6,1.05,.05,2.3,dict(kind='door',color=(.11,.07,.045),arch=0,sur=None))]})
    low((32.5,38.5,8.04,12.9),4.35,[(34.6,10.47,6.15),(36.5,10.47,6.15)],{2:[(1.7,.95,1.7,3.3,rw),(4.3,.95,1.7,3.3,rw)],1:[(2.4,.95,1.7,3.3,rw)]})
    slit=dict(rise=.17,frame=(.72,.71,.68)); low((7.0,11.5,-7.9,-3.52),3.0,[(9.25,-5.7,4.75)],{1:[(2.2,.34,1.55,2.45,slit)],3:[(2.2,.34,1.55,2.45,slit)]},{0:[(2.55,1.75,.05,2.45,dict(kind='door',color=(.10,.06,.04),arch=0,sur=None))]},.38,1.0)
    R,Q,N=face(M,at(7,-7.9),at(11.5,-7.9),g0); R(2.535,2.565,.05,2.45,PAINT,(.03,.02,.015),-.10); R(1.5,3.6,2.45,2.68,*BS,.05); R(.45,1.05,1.3,2.05,PAINT,(.62,.60,.55),.06); R(.50,1.0,1.35,2.0,GLASS,(.3,.4,.1),.07)
    prism(M,DT,rect(at,8.4,10.7,-8.35,-7.9),zb,g0+.12,*BS,g0)
    # ---- tower
    a0,a1,b0,b1=-.79,5.95,.04,6.76; TW=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]; H=21.7; L=6.73; lv=(L/2,1.45,18.1,20.5,dict(kind='louv',color=(.13,.12,.11),rise=.42,depth=.3,sur=BR))
    pw=dict(kind='win',glass=LEADED,frame=(.02,.075,.055),depth=.45,bars=1,sill=0,sur=(STONE,(.17,.13,.105)),tooth=0,rise=1.05)
    walls(TW,H,{0:[lv],1:[lv],2:[lv],3:[lv,(L/2,2.1,.05,3.75,pw),(L/2,1.7,5.95,9.5,dict(sur=PALE,tooth=0))]},plinth=0)
    wf=face(M,at(a0,b1),at(a0,b0),g0); R,Q,N=wf
    for i in range(4):                                                                          # base: layers of ironstone between the brick, plinth of blocks, string course
        a_,b_=at(*TW[i]),at(*TW[(i+1)%4]); f=face(M,a_,b_,g0)[0]
        for j in range(16):
            z=1.62+j*.555
            if i==3:
                hw=(1.05+.5 if z<3.75 else 0) or (.85+.5 if 5.6<z<9.7 else 0)
                for u0,u1 in(((-.03,L/2-hw),(L/2+hw,L+.03)) if hw else ((-.03,L+.03),)): f(u0,u1,z,z+.17,*IR,.035)
            elif z>8.8 or i in(0,2): f(-.03,.8 if i==0 and z<8.8 else L+.03,z,z+.17,*IR,.035) if i==0 else f(L-.8 if z<8.8 else -.03,L+.03,z,z+.17,*IR,.035)
        for z,h,o,mt in((10.55,.22,.10,PALE),(17.3,.14,.06,BR),(20.75,.55,.13,BR),(21.3,.20,.20,PALE),(21.5,.2,.27,SL)): f(-o,L+o,z,z+h,*mt,o); M.quad(*[f_ for f_ in(face(M,a_,b_,g0)[1](-o,z+h,o),face(M,a_,b_,g0)[1](L+o,z+h,o),face(M,a_,b_,g0)[1](L+o,z+h,0),face(M,a_,b_,g0)[1](-o,z+h,0))],*mt,g0)
        for j in range(11): u=(j+.5)*L/11; f(u-.13,u+.13,20.42,20.75,*BR,.13); f(u-.16,u+.16,20.30,20.42,*PALE,.15)
    for u0,u1 in((-.05,L/2-1.05-.42),(L/2+1.05+.42,L+.05)): R(u0,u1,-.4,1.55,*IR,.12); R(u0,u1,1.55,1.68,*BS,.14)
    for u in(L/2-1.27,L/2+1.27): R(u-.22,u+.22,-.4,1.15,*IR,.30); R(u-.25,u+.25,1.15,1.27,*BS,.33)
    R(L/2-.03,L/2+.03,.05,2.7,PAINT,(.015,.05,.038),-.38); R(L/2-1.05,L/2+1.05,2.66,2.76,PAINT,(.02,.075,.055),-.38); R(L/2-1.05,L/2+1.05,.05,.75,WOOD,(.02,.075,.055),-.39)
    for j in range(1,12): u=L/2-1.05+j*.175; R(u-.012,u+.012,.75,2.66,PAINT,(.02,.085,.06),-.375)          # green lattice of the gate
    for j in range(1,10): R(L/2-1.05,L/2+1.05,.75+j*.19,.775+j*.19,PAINT,(.02,.085,.06),-.374)
    for q in(0,1): prism(M,DT,rect(at,a0-.9+.35*q,a0,3.4-1.7+.2*q,3.4+1.7-.2*q),zb,g0+.02+.13*q,STONE,(.42,.42,.40),g0)
    R(L/2-1.15,L/2+1.15,5.55,5.95,*PALE,.16); R(L/2-1.3,L/2+1.3,5.86,5.98,*PALE,.26); R(L/2-1.25,L/2+1.25,5.50,5.58,*PALE,.20)
    for j in range(8): u=L/2-1.0+j*2/7; R(u-.06,u+.06,5.62,5.88,*IR,.17)
    C=lambda r,d,z,m=20:[Q(L/2+r*math.cos(j*2*math.pi/m),z+r*math.sin(j*2*math.pi/m),d) for j in range(m)]
    fan(M,C(.78,.05,13.1),*PALE,g0); fan(M,C(.50,.06,13.1),LEADED,(.3,.4,.05),g0)
    # clock faces: black with gold, through the eaves, under a white round hood; above each a small white lucarne in the spire
    W_=GUT; GOLD=(PAINT,(.50,.34,.09)); BLK=(PAINT,(.018,.018,.022))
    for i in range(4):
        R,Q,N=face(M,at(*TW[i]),at(*TW[(i+1)%4]),g0); cz=21.95; u=L/2; X=lambda r,a,d:Q(u+r*math.cos(a),cz+r*math.sin(a),d); D=lambda r,d,m=24:[X(r,j*2*math.pi/m,d) for j in range(m)]
        fan(M,D(1.10,.36),*BLK,g0); fan(M,D(1.06,.38),*GOLD,g0); fan(M,D(1.02,.40),*BLK,g0)
        for j in range(24): A,B=j*math.pi/12,(j+1)*math.pi/12; fan(M,[X(1.10,A,.36),X(1.10,A,-1.4 if j<12 else 0),X(1.10,B,-1.4 if j<12 else 0),X(1.10,B,.36)],*BLK,g0,True)
        for j in range(-1,13):                                                                    # the hood, straight feet at both ends
            A,B=j*math.pi/12,(j+1)*math.pi/12
            fan(M,[X(1.12,A,.58),X(1.38,A,.58),X(1.38,B,.58),X(1.12,B,.58)],*W_,g0,True); fan(M,[X(1.12,A,.58),X(1.12,A,-.2),X(1.12,B,-.2),X(1.12,B,.58)],*W_,g0,True); fan(M,[X(1.38,A,.58),X(1.38,A,-1.6),X(1.38,B,-1.6),X(1.38,B,.58)],*SL,g0,True)
        for j in range(12):
            A=math.pi*j/6; c_,s_=math.cos(A),math.sin(A); fan(M,[Q(u+c_*r-s_*w,cz+s_*r+c_*w,.415) for r,w in((.72,-.03),(.94,-.045),(.94,.045),(.72,.03))],*GOLD,g0)
        for A,l,w in((math.radians(60),.50,.05),(math.radians(-30),.78,.035)): c_,s_=math.cos(A),math.sin(A); fan(M,[Q(u+c_*r-s_*q,cz+s_*r+c_*q,.425) for r,q in((-.1,-w),(l,-w*.5),(l,w*.5),(-.1,w))],*GOLD,g0)
        fan(M,[Q(u-.42,23.5,-.42),Q(u+.42,23.5,-.42),Q(u+.42,24.55,-.42),Q(u,25.1,-.42),Q(u-.42,24.55,-.42)],*W_,g0); R(u-.27,u+.27,23.75,24.5,LOUVRE,(.10,.10,.10),-.40)
        for k in(-1,1): fan(M,[Q(u+k*.42,23.5,-.42),Q(u+k*.42,24.55,-.42),Q(u+k*.42,24.55,-1.3)],*W_,g0,True); fan(M,[Q(u+k*.52,24.42,-.30),Q(u,25.2,-.30),Q(u,25.2,-1.6),Q(u+k*.52,24.42,-1.4)],*SL,g0,True)
    cs,ct=(a0+a1)/2,(b0+b1)/2
    def ring(h,z,sq):
        o=[]
        for i in range(8):
            a=math.pi/8+i*math.pi/4; c_,s_=math.cos(a),math.sin(a); r8=h/math.cos(math.pi/8); S=(h if abs(c_)>.5 else h*.414)*np.sign(c_),(h if abs(s_)>.5 else h*.414)*np.sign(s_); O=(r8*c_,r8*s_)
            if sq: S=(np.sign(c_)*h*(1 if abs(c_)>.5 else .5),np.sign(s_)*h*(1 if abs(s_)>.5 else .5))
            o.append(P(cs+S[0]*sq+O[0]*(1-sq),ct+S[1]*sq+O[1]*(1-sq),z))
        return o
    lv=[ring(3.72,21.68,1),ring(3.0,23.1,.75),ring(2.2,25.6,.25),ring(1.5,28.2,0),ring(.07,35.0,0)]
    M.add(lv[0]+[P(cs,ct,21.68)],(0,-1,0),[(0,0)]*9,PAINT,(.5,.5,.48),[q for i in range(8) for q in(8,(i+1)%8,i)],g0)
    for A,B in zip(lv,lv[1:]):
        for i in range(8): fan(M,[A[i],A[(i+1)%8],B[(i+1)%8],B[i]],*SL,g0,True)
    p=at(cs,ct); IRN=(PAINT,(.04,.04,.045)); post(M,p,g0+34.7,g0+38.0,.10,*IRN,g0); bar(M,at(cs,ct-.65),at(cs,ct+.65),g0+36.4,g0+36.4,.08,.09,*IRN,g0); bar(M,at(cs-.3,ct-.02),at(cs+.35,ct+.02),g0+38.0,g0+38.0,.05,.34,PAINT,(.45,.32,.08),g0)
    solid(col,g); return 1
# ---------- short forms for the fronts below. Everything measured from the street view laid flat on the front; heights of roofs from the height scan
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
BNP=fr(1653.93,1051.89,1644.05,1053.37)
def bnp(g,M0,DT,g0,zb,col):
    """bank: dark brick, five square windows upstairs, a glazed door, a wide shop window and a bare grey panel below"""
    L=9.99; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,BNP,L); BR=bk(.36,.25,.23); GF=dict(frame=(.50,.51,.51),lit=.1); GS=(STONE,(.40,.40,.39))
    b((0,L,0,10),('t',(0,7.4),(4.7,12.0),(10,6.9)),BR,[op(s,e,4.95,6.55,**GF) for s,e in((.35,1.6),(2.35,3.6),(4.35,5.55),(6.4,7.55),(8.35,9.55))]+[op(.38,1.35,.05,2.95,sill=0,rails=(2.2,),**GF),op(1.55,3.9,.35,2.95,sill=0,bars=0,rails=(1.9,),**GF),op(6.1,9.6,.35,2.95,sill=0,bars=1,rails=(.75,),**GF),op(2,3.4,4.9,6.4,side='t+'),op(6,7.4,4.9,6.4,side='t+')],roof=(SLATE,SLT),edge=(.06,.062,.068),ov=.08); bar(M,at(-.05,-.14),at(L+.05,-.14),g0+7.28,g0+7.28,.22,.2,PAINT,(.06,.062,.068),g0)
    m((-3,12,10,21),('flat',3.75),BR,roof=FLAT_D)
    R(3.92,6.08,-.2,2.95,*GS,.04); R(1.37,1.53,-.2,2.95,*GS,.03); R(1.55,3.9,-.2,.35,*GS,.03); R(6.1,9.62,-.2,.35,*GS,.03); R(5.0,5.01,-.2,2.95,PAINT,(.2,.2,.2),.05); R(4.35,4.62,1.15,1.24,PAINT,(.04,.04,.045),.05); R(4.3,4.67,1.10,1.30,PAINT,(.50,.51,.51),.045)
    R(1.0,1.04,1.0,1.4,PAINT,STEEL,-.08); chim(M,DT,at,g0,1.2,5.6,10.5,12.6,BR)
    hedgebox(M,DT,at,-2.6,-.45,.5,1.3,.55,(.05,.11,.03),g0,5); y=ground(*at(-1.4,.2)); post(M,at(-1.4,.2),y-.1,y+1.0,.08,PAINT,(.05,.05,.055),g0); prism(M,M,rect(at,-1.62,-1.18,-.02,.42),y+1.0,y+1.12,PAINT,(.05,.05,.055),g0,under=True)
    solid(col,g); return 1
BOEK=fr(1666.08,1049.73,1658.85,1051.18)
def boek(g,M0,DT,g0,zb,col):
    """bookshop: three storeys, pale long bricks between dark brick piers, wide brown windows"""
    L=7.37; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,BOEK,L,.8,1.7); PL=bk(.56,.54,.51); DB=bk(.38,.31,.27); BN=dict(frame=(.13,.075,.05),lit=.12); up=lambda z0,z1:[op(.48,3.72,z0,z1,bars=3,**BN),op(4.62,6.85,z0,z1,bars=2,**BN)]
    b((0,L,0,13.9),('flat',8.45),PL,up(6.4,7.85)+up(3.7,5.15)+[op(.42,3.75,.25,2.5,bars=0,sill=0,**BN),op(4.5,6.92,.02,2.5,bars=0,sill=0,frame=(.13,.075,.05),lit=.35,depth=1.5),op(2,4,3.8,5.2,side='t+')],roof=FLAT_D,mats={'s-':DB,'s+':DB},edge=(.20,.16,.14),par=.18)
    m((-2,9,13.9,24),('flat',2.7),DB,roof=FLAT_D)
    for a,c in((-.0,.42),(6.94,L)): R(a,c,-.2,8.4,*DB,.06); 
    R(0,L,6.05,6.22,CONCRETE,(.62,.61,.58),.10); R(0,L,8.42,8.66,CONCRETE,(.50,.48,.45),.12); R(3.77,4.48,-.2,2.5,*PL,.05)
    block(M,at,0,L,-.25,0,2.52,3.5,*PL,g0); f=face(M,at(0,-.25),at(L,-.25),g0)[0]; f(2.9,6.9,3.02,3.36,PAINT,(.05,.12,.42),.03); f(2.9,6.9,2.84,3.02,PAINT,(.50,.05,.05),.03); f(2.9,6.9,2.66,2.84,PAINT,(.72,.72,.70),.03)
    R(5.15,5.95,.05,2.25,DOOR,(.10,.06,.045),-1.46); R(.6,3.6,.35,.75,PAINT,(.55,.53,.49),-.09)
    for z0,z1,c in((2.45,3.15,(.55,.56,.60)),(3.3,4.0,(.62,.62,.60)),(4.15,5.1,(.55,.06,.05))): block(M,at,7.02,7.2,-.95,-.05,z0,z1,PAINT,c,g0)
    b((.1,L-.1,2.7,5.7),('t',(2.7,8.5),(4.2,9.4),(5.7,8.5)),DB,low=8.4,ov=.05,roof=(SLATE,SLT)); solid(col,g); return 1
def gate_house(g,M0,DT,g0,zb,col):
    """beside the bookshop: dark brick house with white lintels, arched white stone doorway, stepped gable with a gateway"""
    F=BOEK; L=8; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,F,7.37); BR=bk(.40,.30,.25); WL=(STONE,(.66,.64,.58)); w=dict(lint=WL,lit=.2,frame=(.10,.06,.045)); S=((-7.05,-5.8),(-4.85,-3.6),(-2.64,-1.39))
    m((-7.9,1,-1,8.2),('t',(0,6.0),(4.0,9.5),(8.2,6.4)),BR,[op(a,c,3.6,4.95,**w) for a,c in S]+[op(a,c,.9,2.35,**w) for a,c in S[:2]]+[op(-2.6,-1.42,.05,2.5,'door',color=(.09,.05,.04),arch=1,rise=.5,light=1)],roof=(SLATE,SLT),edge=(.72,.71,.68)); m((-7.9,1,8.2,31),('flat',2.8),BR,roof=FLAT_D)
    g2=[(-11.7,6.4),(-11.0,6.4),(-11.0,7.3),(-10.4,7.3),(-10.4,8.2),(-9.3,8.2),(-9.3,7.3),(-8.7,7.3),(-8.7,6.4),(-7.9,6.4)]
    m((-13,-7.9,-1,8),('s',(-11.8,5.9),(-9.85,7.9),(-7.9,5.9)),BR,[op(-10.45,-9.25,3.7,5.2,**w),op(-11.0,-8.7,.05,2.95,'door',color=(.07,.045,.035),arch=1,rise=.9,depth=.4)],roof=(SLATE,SLT),ov=.02)
    P=lambda s,z,t:P3(*at(s,t),g0+z); pts=[(-7.9,5.85)]+g2[::-1]+[(-11.7,5.85)]
    for t,r in((-.06,0),(.3,1)): fan_poly(M,[P(s,z,t) for s,z in pts],BR,g0,r)
    for (s0,z0),(s1,z1) in zip(g2,g2[1:]):
        if z0==z1: prism(M,DT,rect(at,s0-.05,s1+.05,-.12,.36),g0+z0,g0+z0+.10,*WL,g0,under=True)
        else: fan(M,[P(s0,z0,-.06),P(s0,z0,.3),P(s0,z1,.3),P(s0,z1,-.06)],*BR,g0,True)
    for a,c,z in((-2.85,-2.6,2.0),(-1.42,-1.17,2.0)): R(a,c,-.1,z,*WL,.05)
    for i in range(9):
        f=lambda i,q:(-2.01-(.59+q)*math.cos(math.pi*i/9),2.0+(.5+q)*math.sin(math.pi*i/9)**.62); fan(M,[Q(*p,.05) for p in(f(i,0),f(i+1,0),f(i+1,.26),f(i,.26))][::-1],*WL,g0,True)
    R(-7.9,0,-.2,.5,STONE,(.30,.30,.30),.04); solid(col,g); return 1
OUD=fr(1676.57,1009.79,1674.70,1000.33)
def oud(g,M0,DT,g0,zb,col):
    """the old pub: four windows upstairs, two brick dormers, red sign band, grey-cream double doors between dark slats in a wide brick arch"""
    L=9.64; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,OUD,L); BR=bk(.50,.36,.29); DW=(.085,.055,.04); DT_=(TILE,(.080,.068,.062)); w=dict(bars=1,lit=.2); g_=dict(bars=1,rails=(.42,.84,1.26),lit=.35); S=((.95,2.3),(3.25,4.65),(5.62,7.0),(7.95,9.3))
    b((0,L,0,9.6),('t',(0,6.15),(4.9,10.9),(9.6,6.1)),BR,[op(a,c,3.7,5.2,**w) for a,c in S[:3]]+[op(*S[3],3.7,5.2,bars=1,rails=(.4,.8,1.15),lit=.2)]+[op(a,c,.7,2.35,**g_) for a,c in S[:3]]+[op(7.5,9.46,.03,2.55,arch=1,rise=.42,depth=.35,sill=0,bars=0,frame=(.07,.05,.04),lit=.15)],roof=DT_,edge=DW,ov=.07); bar(M,at(0,-.13),at(L,-.13),g0+6.03,g0+6.03,.18,.16,PAINT,DW,g0)
    m((-1,12,9.6,13.5),('flat',6.0),BR,roof=FLAT_D); m((-1,12,13.5,19),('flat',3.2),BR,roof=FLAT_D)
    for a,c in((1.75,3.35),(6.2,7.95)): b((a,c,.02,4.2),('s',(a,8.05),((a+c)/2,9.15),(c,8.05)),BR,[op(a+.3,c-.3,6.75,7.95,bars=1,lit=.15)],low=6.1,roof=DT_,ov=.03,edge=DW)
    R(.2,L-.1,2.68,3.05,PAINT,(.74,.70,.56),.06); block(M,at,.15,L-.05,-.24,0,3.05,3.32,PAINT,(.50,.035,.04),g0); R(.15,L-.05,2.98,3.05,PAINT,(.50,.035,.04),.25)
    R(7.52,9.44,.03,2.08,WOOD,(.045,.03,.022),-.33)
    for a in(7.55,9.02): [R(a+i*.095,a+i*.095+.05,.05,2.05,WOOD,(.12,.08,.055),-.30) for i in range(5)]
    for a in(8.0,8.505): R(a,a+.485,.05,2.05,WOOD,(.50,.47,.40),-.29); R(a+.07,a+.415,1.05,1.9,WOOD,(.43,.40,.34),-.28); R(a+.07,a+.415,.2,.9,WOOD,(.43,.40,.34),-.28)
    A_=lambda i,q:(8.48-(.98+q)*math.cos(math.pi*i/14),2.13+(.42+q)*math.sin(math.pi*i/14)**.62)
    for i in range(14): fan(M,[Q(*p,.03) for p in(A_(i,0),A_(i+1,0),A_(i+1,.24),A_(i,.24))][::-1],*bk(*((.44,.29,.22) if i%2 else (.52,.38,.30))),g0,True)
    R(7.08,7.36,1.0,1.45,PAINT,(.74,.74,.72),.10); R(9.48,9.62,1.0,1.4,PAINT,(.40,.41,.42),.10)
    bar(M,at(9.25,-.02),at(9.25,-1.15),g0+5.35,g0+5.35,.04,.05,PAINT,(.03,.03,.032),g0); bar(M,at(9.25,-.02),at(9.25,-.7),g0+4.75,g0+5.33,.035,.04,PAINT,(.03,.03,.032),g0); disc(M,at,g0,9.25,-.78,4.88,.40,(PAINT,(.62,.58,.46))); disc(M,at,g0,9.25,-.78,4.88,.33,(PAINT,(.45,.06,.05)),.05)
    block(M,at,.02,.14,-.8,-.05,3.75,5.9,PAINT,(.03,.03,.032),g0); R(0,7.5,-.2,.35,STONE,(.33,.32,.31),.03); R(9.46,L,-.2,.35,STONE,(.33,.32,.31),.03)
    chim(M,DT,at,g0,.9,5.2,10,11.9,BR); solid(col,g); return 1
IST=fr(1697.80,1073.23,1691.17,1058.96)
def istanbul(g,M0,DT,g0,zb,col):
    """pale grey long bricks under a wide flat eave; shop on the left, white boarded double door on the right"""
    L=15.73; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,IST,L,.8,1.7); PL=(BRICK_B,(1.0,1.0,1.0)); CR=dict(frame=(.80,.78,.70),lit=.15,bars=0)
    b((0,L,0,7.3),('flat',6.3),PL,[op(1.0,4.3,4.1,5.6,**CR),op(8.0,11.45,4.1,5.6,**CR),op(12.75,15.35,4.1,5.6,**CR),op(7.0,11.5,.45,2.75,sill=0,bars=2,rails=(1.3,),lit=.4),op(12.9,15.5,.03,2.4,'door',color=(.84,.84,.82)),op(1.0,3.6,.05,2.5,sill=0,shutter=1.0,shc=(.84,.84,.82)),op(4.55,5.5,.03,2.3,'door',color=(.55,.55,.53),light=1)],roof=FLAT_D,par=.02,edge=(.24,.20,.17))
    m((4.8,12,7.3,20),('flat',5.9),PL,roof=FLAT_D); m((-1,4.8,7.3,12),('flat',3.4),PL,roof=FLAT_D); m((12,20,6,16),('t',(7,5.1),(16,3.5)),PL,roof=FLAT_D,ov=.05)
    block(M,at,-.02,L+.02,-.75,.1,6.05,6.42,PAINT,(.25,.21,.175),g0)
    for s in(2.1,3.2,9.15,10.3,13.6,14.5): R(s-.035,s+.035,4.15,5.55,PAINT,(.80,.78,.70),-.08) if s in(3.2,10.3,14.5) else None
    for s in(8.5,10.0): R(s-.05,s+.05,.45,2.75,PAINT,WHITE,-.06)
    for s in(7.75,10.75): R(s-.03,s+.03,.45,2.75,PAINT,WHITE,-.06)
    R(8.55,9.95,2.45,2.75,PAINT,(.70,.70,.69),-.02); R(8.55,9.95,.05,.5,PAINT,(.06,.065,.075),.02); R(9.22,9.28,.05,2.45,PAINT,WHITE,-.05)
    for a in(7.05,10.05): R(a,a+1.4,.05,.45,PAINT,(.05,.09,.17),.03); [R(a+.12+k*.42,a+.42+k*.42,.12,.38,PAINT,c,.04) for k,c in enumerate(((.42,.22,.10),(.46,.34,.14),(.24,.28,.12)))]
    for a in(.62,3.62): R(a,a+.36,.05,2.62,PAINT,(.50,.38,.45),.07); [R(a+.05+k*.08,a+.08+k*.08,.08,2.55,PAINT,(.36,.27,.33),.075) for k in range(4)]
    R(5.4,9.7,2.9,3.45,PAINT,(.56,.57,.59),.22); block(M,at,5.4,9.7,-.21,0,2.9,3.45,PAINT,(.45,.46,.48),g0)
    for s in(6.1,9.0): block(M,at,s-.12,s+.12,-.5,-.38,3.55,3.72,PAINT,(.08,.08,.085),g0); bar(M,at(s,0),at(s,-.4),g0+3.62,g0+3.62,.03,.03,PAINT,(.08,.08,.085),g0)
    R(12.42,12.72,1.15,1.55,PAINT,(.06,.06,.065),.10); R(12.52,12.62,1.7,1.82,PAINT,(.70,.70,.69),.03)
    block(M,at,12.02,12.12,-.95,-.05,3.7,5.7,PAINT,(.05,.05,.055),g0); block(M,at,12.0,12.14,-.9,-.1,4.0,4.35,PAINT,(.48,.04,.04),g0); block(M,at,12.0,12.14,-.9,-.1,4.35,4.6,PAINT,(.72,.72,.70),g0); block(M,at,12.0,12.14,-.9,-.1,4.6,4.9,PAINT,(.05,.30,.12),g0)
    R(14.185,14.215,.05,2.4,PAINT,(.40,.40,.39),-.10)
    for o,sg in((12.95,1),(15.45,-1)):
        for k in range(7): R(o+sg*(.08+k*.16),o+sg*(.08+k*.16)+.012,.1,2.3,PAINT,(.58,.58,.56),-.11)
    for s in(13.35,14.62): R(s,s+.42,1.5,1.95,GLASS,(.2,.3,.1),-.10); R(s+.2,s+.22,1.5,1.95,PAINT,(.2,.2,.2),-.09)
    solid(col,g); return 1
CROQ=fr(1443.91,1061.79,1453.99,1060.58)
def croque(g,M0,DT,g0,zb,col):
    """chip shop: white brick, steep brown mansard with three upright windows, sign band over roller shutters and doors, tables on the forecourt"""
    L=10.15; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,CROQ,L); PW=(PLASTER,(.80,.80,.78)); BN=(.115,.075,.055); SH=(TILE,(.10,.07,.055)); sh=dict(shutter=1.0,shc=(.80,.80,.78),sill=0)
    b((0,L,0,8.8),('t',(0,6.6),(.62,8.9),(4.2,10.9),(8.1,8.9),(8.8,6.6)),PW,[op(1.05,5.5,3.75,5.05,bars=3,lit=.2),op(7.3,8.8,3.75,5.05,bars=1,lit=.2),op(1.05,3.5,.05,2.2,**sh),op(3.68,5.7,.05,2.2,bars=1,sill=0,lit=.5),op(5.9,7.25,.05,2.2,**sh),op(7.45,8.5,.05,2.15,'door',color=(.80,.80,.78))],roof=SH,edge=BN,ov=.35)
    m((-30,30,8.8,90),('flat',3.1),PW,roof=FLAT_D)
    for a,c in((1.1,2.3),(4.3,5.5),(7.3,8.5)): b((a,c,.05,2.2),('flat',8.55),(PAINT,BN),[op(a+.10,c-.10,7.05,8.42,bars=1,sill=0,lit=.1,depth=.08)],low=6.75,par=.02,edge=BN)
    block(M,at,-.12,L+.12,.28,.85,8.72,8.98,PAINT,BN,g0)
    block(M,at,.05,L-.05,-.42,0,2.28,3.35,PAINT,(.82,.82,.80),g0); f=face(M,at(.05,-.42),at(L-.05,-.42),g0)[0]; f(.0,L-.1,2.28,2.34,PAINT,BN,.01); f(0,L-.1,3.29,3.35,PAINT,BN,.01); f(9.35,9.95,2.55,3.05,PAINT,(.05,.30,.12),.05)
    for s in(.98,3.6,5.82,7.36,8.6): R(s-.06,s+.06,-.1,2.28,PAINT,(.82,.82,.80),.05)
    for s in(6.4,.55): R(s-.035,s+.035,5.2,5.75,PAINT,(.16,.09,.06),.04)
    block(M,at,9.8,9.92,-1.0,-.05,3.5,5.0,PAINT,(.22,.12,.07),g0)
    for s in(2.4,6.6): table(M,DT,at,s,-3.2,g0)
    for s in(2.4,6.6): p=at(s,-3.2); yy=ground(*p); post(M,p,yy,yy+2.75,.05,WOOD,(.40,.28,.16),g0); post(M,p,yy+1.15,yy+2.0,.30,PAINT,(.025,.14,.05),g0); post(M,p,yy+2.0,yy+2.6,.18,PAINT,(.025,.14,.05),g0)          # closed parasols
    R(0,L,-.2,.2,STONE,(.40,.40,.39),.03); chim(M,DT,at,g0,9.2,4.3,10,11.8,(BRICK_R,(.45,.30,.25))); solid(col,g); return 1
def croque_l(g,M0,DT,g0,zb,col):
    """left half of the chip shop: grey canopy, brown roller shutters, anthracite windows"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,CROQ,10.15); PW=(PLASTER,(.76,.76,.73)); A=dict(frame=ANT,lit=.15); sh=dict(shutter=1.0,shc=(.16,.105,.08),frame=ANT,sill=0)
    m((-9,.5,-1,10.4),('t',(0,5.9),(4.5,9.8),(10.4,5.5)),PW,[op(-6.95,-4.6,3.5,4.6,bars=2,**A),op(-3.95,-1.65,3.5,4.6,bars=2,**A),op(-1.25,-.4,3.5,4.6,**A),op(-6.5,-4.6,.1,2.2,**sh),op(-4.2,-3.1,.1,2.2,**sh),op(-2.8,-.45,.1,2.2,**sh)],roof=(TILE,(.085,.083,.082)),edge=ANT)
    m((-9,.5,10.4,17),('flat',4.2),PW,roof=FLAT_D); block(M,at,-8.0,-.05,-.95,0,2.35,2.92,PAINT,(.17,.20,.235),g0); rooflight(M,at,g0,-4.6,-3.8,(1.2,6.94),(2.1,7.72)); R(-8.0,-.02,-.2,.12,STONE,(.35,.35,.35),.03); solid(col,g); return 1
CRE=fr(1734.62,1127.94,1736.61,1133.23); CREW=(PLASTER,(.84,.84,.82))
def crelan(g,M0,DT,g0,zb,col):
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,CRE,5.65); GN=(.22,.46,.05); RF=('t',(0,6.25),(2.2,8.6),(4.8,9.9),(9.2,6.6))
    b((0,5.68,0,9.2),RF,CREW,[op(.5,3.8,3.7,5.15,bars=0,frame=(.62,.56,.45),lit=.15),op(.5,3.8,.25,2.3,bars=2,lit=.35)],roof=(SLATE,SLT),edge=(.85,.85,.83)); m((-1,7,9.2,30),('flat',5.8),CREW,roof=FLAT_D)
    R(.42,3.88,2.38,2.95,PAINT,GN,.10); R(.42,1.5,2.38,2.95,PAINT,(.04,.27,.10),.11); R(2.62,2.72,3.72,5.13,PAINT,(.62,.56,.45),-.08); grate(M,at,.6,-1.9,g0); hoop(M,at,-.1,-2.5,1.3,-2.5,.55,g0); R(.5,3.8,.27,.75,PAINT,(.70,.78,.70),-.08); posters(R,[(.7,1.4,.95,1.9,GN),(3.05,3.65,.95,1.9,(.72,.74,.70))]); block(M,at,-.02,5.7,-.32,0,5.95,6.3,PAINT,(.84,.84,.82),g0)
    for z in(1.0,2.0,3.05,4.0,5.0): R(.0,.42,z,z+.012,PAINT,(.58,.58,.56),.01); R(3.9,5.65,z,z+.012,PAINT,(.58,.58,.56),.01)
    rooflight(M,at,g0,1.2,1.9,(1.0,7.32),(1.8,8.17)); R(4.5,4.6,.1,6.0,PAINT,(.62,.62,.60),.08); solid(col,g); return 1
def crelan_r(g,M0,DT,g0,zb,col):
    """right half with the bay of rough white brick that stands out over the entrance"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,CRE,5.65); WB=(BRICK_B,(1.12,1.10,1.05)); RF=('t',(0,6.25),(2.2,8.6),(4.8,9.9),(9.2,6.6)); L0,L1=5.72,12.45; W_=dict(lit=.2)
    b((L0,L1,0,9.2),RF,CREW,[op(6.05,8.5,.12,2.35,bars=1,sill=0,lit=.4,depth=1.0),op(9.75,10.75,.05,2.35,'door',color=(.45,.46,.46),depth=.8,light=1)],roof=(SLATE,SLT),edge=(.85,.85,.83)); m((5,14,9.2,30),('flat',5.8),CREW,roof=FLAT_D)
    mass(None,M0,DT,g0,zb,CRE,(5.9,10.85,-.55,4.5),('s',(5.9,8.25),(7.1,9.75),(9.65,9.75),(10.85,8.25)),WB,[op(6.2,7.9,3.6,5.15,bars=1,**W_),op(8.85,10.5,3.6,5.15,bars=1,**W_),op(6.9,7.85,6.55,7.85,**W_),op(8.85,9.8,6.55,7.85,**W_)],low=2.8,ov=.06,edge=(.10,.10,.105),roof=(SLATE,SLT)); cap(M,rect(at,5.9,10.85,-.55,0),g0+2.8,*CREW,g0,False)
    for a,c in((5.95,6.25),(10.5,10.8)): block(M,at,a,c,-.35,0,2.45,2.8,*CREW,g0)
    prism(M,DT,rect(at,5.95,8.6,-.02,1.0),zb,g0+.12,STONE,(.4,.4,.39),g0); chim(M,DT,at,g0,5.9,3.4,8.6,10.6,(BRICK_B,(1.0,.98,.93)),.3); block(M,at,10.85,12.45,-.32,0,5.95,6.3,PAINT,(.84,.84,.82),g0); solid(col,g); return 1
OPT=fr(1567.33,1049.36,1587.75,1045.78)
def optiek(g,M0,DT,g0,zb,col):
    """optician: beige-grey brick, black fascia, two shop windows with a white panel between them"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,OPT,20.7); BR=bk(.60,.57,.52); BK=(.03,.032,.035); K=dict(frame=BK,lit=.35,sill=0,bars=0)
    b((-6.4,-.02,.02,9.4),('t',(0,8.2),(4.4,11.9),(9.4,7.8)),BR,[op(-1.85,-.8,3.25,5.15,depth=.55,frame=BK,lit=.1),op(-4.0,-3.0,3.9,5.1,frame=BK,lit=.1),op(-5.85,-4.9,3.9,5.1,frame=BK,lit=.1),op(-5.0,-3.35,.05,2.2,**K),op(-2.25,-.45,.05,2.2,**K)],roof=(TILE,(.09,.085,.08)),edge=(.20,.16,.13),ov=.45)
    m((-7,2,9.4,14.5),('flat',8.0),BR,roof=FLAT_D); m((-7,2,14.5,29),('flat',4.2),BR,roof=FLAT_D)
    block(M,at,-6.4,-.03,-.28,.02,2.28,3.2,PAINT,BK,g0); R(-3.3,-2.3,.05,2.25,PAINT,WHITE,.03)
    for s in(-6.4,-5.08,-3.36,-2.33,-.46): R(s,s+.12,-.1,2.28,PAINT,BK,.10)
    R(-6.3,-5.06,-.1,2.28,GLASS,(.3,.4,.4),.04)
    for i in range(3): p=[Q(-4.55+i*.35+.12*math.cos(k*math.pi/6),2.75+.12*math.sin(k*math.pi/6),.33) for k in range(12)]; fan(M,p,PAINT,WHITE,g0)
    posters(R,[(-2.1,-1.2,.3,1.0,(.12,.25,.10)),(-1.1,-.6,1.2,2.0,(.62,.60,.55)),(-4.8,-3.5,.3,.6,(.55,.55,.52))]); feather(M,at,-3.0,-1.3,2.7,(.55,.10,.14),g0); solid(col,g); return 1
def juwelier(g,M0,DT,g0,zb,col):
    """jeweller: closed charcoal panels left, high white middle part, lower slate-roofed part right, one long glass shopfront"""
    L=20.73; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,OPT,L); PW=(PLASTER,(.80,.79,.76)); CH=(WOOD,(.085,.088,.095)); BNE=(.20,.155,.125); sm=dict(bars=1,rails=(.45,.95,1.4),lit=.1); big=dict(bars=3,rails=(.5,),lit=.12); rs=dict(shutter=.82,shc=BLINDS,lit=.1,bars=2)
    b((0,11.72,0,9.5),('t',(0,8.35),(4.4,12.1),(9.5,7.7)),PW,[op(.8,1.8,3.85,5.75,arch=1,rise=.12,**sm),op(3.7,4.75,3.85,5.75,arch=1,rise=.12,**sm),op(7.95,10.5,6.0,7.2,**big),op(7.95,10.5,3.45,4.85,**big),op(8.2,11.6,.1,2.2,bars=1,sill=0,lit=.75,frame=ANT,depth=.6)],roof=(TILE,(.085,.08,.077)),edge=BNE,ov=.55)
    b((11.72,L-.02,0,9.3),('t',(0,5.9),(4.5,10.6),(9.3,5.7)),PW,[op(13.2,15.9,3.45,4.75,**rs),op(16.7,19.45,3.45,4.75,**rs),op(12.85,15.6,.1,2.2,bars=1,sill=0,lit=.75,frame=ANT,depth=.6),op(15.65,16.6,.05,2.2,'door',color=(.03,.03,.033),depth=.6),op(16.65,19.1,.1,2.2,bars=1,sill=0,lit=.75,frame=ANT,depth=.6)],roof=(SLATE,(.30,.31,.30)),edge=BNE,ov=.55)
    m((-1,5.8,9.4,24),('flat',3.0),PW,roof=FLAT_D); m((5.8,22,9.3,22),('flat',5.5),PW,roof=FLAT_D); m((5.8,11.9,22,33),('flat',3.1),PW,roof=FLAT_D); m((11.9,22,22,38),('flat',4.5),PW,roof=FLAT_D); m((-1,5.8,24,39),('flat',3.0),PW,roof=FLAT_D)
    block(M,at,.12,7.05,-.5,0,-.2,2.88,*CH,g0); block(M,at,19.25,L-.05,-.5,0,-.2,2.88,*CH,g0); block(M,at,7.05,19.25,-.42,0,2.24,2.86,PAINT,(.84,.84,.82),g0); f=face(M,at(0,-.5),at(L,-.5),g0)[0]
    for i in range(1,7): f(.12+i*.99,.135+i*.99,-.2,2.88,PAINT,(.03,.03,.033),.01)
    R(11.8,12.72,.05,2.2,PAINT,(.70,.62,.55),-.02); R(7.1,8.15,-.1,2.24,PAINT,(.10,.105,.11),.02)
    for a,c in((8.25,11.55),(12.9,15.55),(16.7,19.05)):                      # display shelves behind the glass
        for z in(.55,1.05,1.5): R(a+.1,c-.1,z,z+.05,PAINT,(.82,.80,.74),-.57); [R(a+.25+i*.42,a+.45+i*.42,z+.05,z+.2,PAINT,((.50,.38,.12),(.6,.6,.6),(.12,.12,.14))[i%3],-.565) for i in range(int((c-a-.3)/.42))]
    for z in(6.0+1.55,): R(.1,7.0,z,z+.10,BRICK_B,(1.0,.98,.93),.05); [R(.2+i*.36,.34+i*.36,z-.16,z,PLASTER,(.80,.79,.76),.05) for i in range(19)]
    block(M,at,2.6,2.75,-1.0,-.05,5.0,6.6,PAINT,(.10,.105,.11),g0); R(7.02,7.1,2.9,8.1,PAINT,(.30,.27,.24),.08)
    for a,c in((7.9,10.2),(13.6,15.0),(17.8,19.9)): stone(M,at,a,c,-1.15,-.7,.45,g0,tint=(.46,.45,.43)); solid(col,rect(at,a,c,-1.15,-.7))
    chim(M,DT,at,g0,18.0,5.0,9.6,11.2,(BRICK_R,(.35,.27,.24))); solid(col,g); return 1
BAG=fr(1733.08,1162.65,1729.85,1153.28)
def baguetje(g,M0,DT,g0,zb,col):
    """sandwich shop: mid-grey painted brick, gable left and eave right, a band of windows upstairs, deep red awning, vending machines"""
    L=9.91; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,BAG,L); BR=bk(.43,.43,.43,BRICK_D); RD=(.33,.03,.045); AN=dict(frame=(.10,.105,.11),lit=.12); SL=(TILE,(.075,.078,.082))
    m((-.6,4.75,-1,10.6),('s',(-.1,6.05),(2.35,9.05),(4.75,6.1)),BR,[op(.2,4.6,3.45,5.0,bars=3,**AN),op(1.95,2.75,6.6,7.9,**AN)],roof=SL,edge=(.06,.065,.07),ov=.28)
    m((4.75,12,-1,6.6),('t',(0,5.95),(3.1,8.7),(6.6,5.9)),BR,[op(4.85,9.7,3.45,5.0,bars=2,**AN)],roof=SL,edge=(.06,.065,.07)); m((4.75,12,6.6,12),('flat',5.85),BR,roof=FLAT_D); m((4.75,12,12,25),('flat',3.8),BR,roof=FLAT_D); m((-1,4.75,10.6,25),('flat',3.2),BR,roof=FLAT_D)
    for s in(0,L-.42): R(s,s+.42,-.2,2.5,STONE,(.13,.135,.14),.10)
    R(.42,L-.42,-.2,.14,STONE,(.25,.25,.25),.03); R(.42,L-.42,.14,2.6,PAINT,(.05,.052,.055),.02)
    R(.5,1.45,.1,2.35,DOOR,(.07,.072,.08),.05); vends(R,1.75,1.05,2.0,(.80,.80,.78)); vends(R,2.9,.85,2.0,(.05,.05,.055)); R(4.05,4.95,.1,2.35,GLASS,(.3,.4,.5),.05); R(4.48,4.51,.1,2.35,PAINT,ANT,.06)
    R(5.1,9.4,.45,2.35,GLASS,(.3,.4,.5),.05); [R(s-.04,s+.04,.45,2.35,PAINT,ANT,.06) for s in(5.14,7.25,9.36)]; posters(R,[]); R(5.2,5.8,.75,1.35,PAINT,(.70,.55,.62),.065); R(6.9,7.7,.6,1.3,PAINT,(.40,.24,.12),.065); R(4.12,4.4,1.2,1.7,PAINT,(.62,.6,.55),.06)
    awn(M,at,(-.05,-.06),(L+.05,-.06),3.3,1.35,.55,RD,g0); R(-.05,L+.05,3.2,3.42,PAINT,ANT,.10)
    for s in(.02,L-.12): block(M,at,s,s+.1,-.75,-.05,3.55,5.3,PAINT,RD,g0)
    feather(M,at,8.4,-1.5,2.7,(.55,.03,.035),g0); [board(M,at,7.4+i*.3,-1.0-.1*i,.05,1.3,c,g0,ds=.3,dt=1) for i,c in enumerate(((.62,.60,.56),(.10,.20,.40)))]
    for q in(.06,.36): y=ground(*at(8.3,-1.9)); bar(M,at(7.3,-1.9),at(9.3,-1.9),y+q,y+q,.04,.04,PAINT,STEEL,g0)          # slotted cycle rack
    for i in range(11): s=7.3+i*.2; y=ground(*at(s,-1.9)); post(M,at(s,-1.9),y,y+.40,.025,PAINT,STEEL,g0)
    grate(M,at,10.9,-1.9,g0); y=ground(*at(10.35,-.3)); prism(M,M,rect(at,10.05,10.7,-.42,-.08),y-.1,y+1.05,PAINT,(.40,.41,.41),g0)
    rooflight(M,at,g0,7.0,7.7,(1.2,7.0),(1.9,7.62)); solid(col,g); return 1
JW=fr(1765.15,1161.92,1775.89,1190.00)
def jwk(g,M0,DT,g0,zb,col):
    """long low hall of grey brick: small white windows, two arched doorways and a wide white gate between, pale sign board"""
    L=30.06; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,JW,L,.9,1.5); BR=bk(.50,.49,.48); WS=(PLASTER,(.80,.80,.77)); w=dict(frame=WHITE,lit=.08)
    m((-1,32,-1,16),('flat',4.75),BR,[op(a,c,.85,2.3,**w) for a,c in((2.2,4.0),(6.0,7.8))]+[op(21.0,22.9,.8,2.35,**w),op(24.95,26.95,.8,2.35,**w),op(9.75,10.85,.05,2.4,arch=1,rise=.55,frame=WHITE,sill=0,lit=.2),op(17.75,18.95,.05,2.4,'door',color=(.62,.62,.60),arch=1,rise=.6,depth=.25),op(13.0,15.85,.08,2.6,'door',color=(.83,.83,.81))],mats={'s+':WS},edge=(.24,.24,.24))
    for a,c in((2.0,4.2),(5.8,8.0),(20.8,23.1),(24.75,27.15)): R(a,c,2.32,2.52,*WS,.06)
    R(12.6,16.25,2.62,2.9,*WS,.10); R(12.7,12.98,.0,2.62,*WS,.06); R(15.87,16.15,.0,2.62,*WS,.06); R(14.41,14.44,.1,2.6,PAINT,(.5,.5,.48),-.10)
    for c,w_ in((10.3,1.1),(18.35,1.2)):
        for s in(-1,1): R(c+s*(w_/2+.11)-.11,c+s*(w_/2+.11)+.11,.0,1.85,*WS,.05)
        f=lambda i,q:(c-(w_/2+q)*math.cos(math.pi*i/10),1.85+(w_/2+q)*math.sin(math.pi*i/10)); [fan(M,[Q(*p,.05) for p in(f(i,0),f(i+1,0),f(i+1,.22),f(i,.22))][::-1],*WS,g0,True) for i in range(10)]
    R(20.9,27.1,3.95,4.45,PAINT,(.66,.64,.60),.06); R(21.1,22.8,.9,1.8,PAINT,(.04,.04,.045),-.10); block(M,at,.45,.75,-.25,0,4.05,4.4,PAINT,(.6,.6,.58),g0)
    solid(col,g); return 1
HEU=fr(1883.49,1602.52,1890.34,1617.98)
def heuvelhof(g,M0,DT,g0,zb,col):
    """dance hall: white painted brick box, cream window frames, frosted glass downstairs, rails beside the entrance"""
    L=16.91; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,HEU,L); PW=(PLASTER,(.76,.75,.68)); CR=(.70,.66,.55); w=dict(frame=CR,lit=.12); FROST=(.42,.46,.45)
    m((-1,27,-1,12.4),('flat',6.3),PW,[op(.95,4.25,4.3,5.75,bars=2,**w),op(6.05,9.2,4.3,5.75,bars=2,**w),op(10.4,12.65,4.3,5.75,bars=1,**w),op(13.9,16.1,4.3,5.75,bars=1,**w),op(.95,4.5,.15,2.25,bars=2,sill=0,**w),op(6.1,9.2,.05,2.3,bars=3,sill=0,transom=1,**w),op(10.4,14.4,.15,2.25,bars=1,sill=0,**w),op(4,6,.9,2.2,side='s+',**w)],roof=FLAT_D,edge=(.55,.55,.53),par=.35)
    m((-1,27,12.4,27),('flat',3.8),PW,roof=FLAT_D)
    for a,c in((2.15,3.15),(3.35,4.4),(10.5,12.3),(12.5,14.3)): R(a,c,.25,1.2,PAINT,FROST,-.08)
    R(6.0,9.3,2.55,3.05,PAINT,(.03,.03,.033),.06); [R(a,a+.75,2.72,2.9,PAINT,(.10,.03,.03),.12) for a in(4.75,9.7)]; [R(a,c,-.2,.9,PLASTER,(.33,.33,.33),.03) for a,c in((0,.9),(4.55,5.95),(9.35,10.3),(14.5,L))]
    R(2.08,2.12,.15,2.25,PAINT,CR,-.05); R(1.9,1.95,1.0,1.3,PAINT,STEEL,-.05); R(10.5,11.46,4.4,5.66,WOOD,(.47,.33,.19),-.07); R(16.35,16.6,5.35,5.65,PAINT,(.07,.07,.075),.16)
    rail(M,[(L+.25,-.2),(L+4.6,-.2)],at,1.8,g0,tint=(.04,.17,.07),mids=(.08,.2,.32,.44,.56,.68,.8,.92),col=col); y=ground(*at(L+1.4,-.3)); bar(M,at(L+.6,-.28),at(L+2.2,-.28),y+.5,y+.5,.03,1.0,PAINT,(.78,.78,.76),g0)
    for s in(5.75,9.45): rail(M,[(s,-.1),(s,-1.6)],at,1.05,g0,mids=(.5,),col=col)
    rail(M,[(-5.5,-1.5),(-.3,-.4)],at,1.0,g0,mids=(.5,.2),col=col); pot(M,at,-.9,-.6,.32,1.0,(.03,.03,.033),g0); solid(col,g); return 1
TRO=fr(1689.92,1108.07,1686.20,1093.91)
def beertjes(g,M0,DT,g0,zb,col):
    """day nursery: low front of cream brick on a dark foot, with a brick-red gable board and a white ring above the entrance"""
    L=14.64; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,TRO,L); BG=(BRICK_B,(1.0,.93,.74)); RD=(PLASTER,(.36,.085,.065)); A=dict(frame=(.025,.085,.05),lit=.2,sill=0)
    m((-2,16,-1,28),('flat',3.65),BG,[op(1.1,3.75,.55,3.25,bars=0,**A),op(5.0,7.35,.05,2.5,bars=1,depth=.7,**A),op(7.45,11.0,.05,2.5,bars=2,depth=.7,**A),op(11.1,13.4,.35,2.5,bars=1,depth=.7,**A)],roof=FLAT_D,edge=(.16,.08,.07),par=.12)
    pts=[(7.5,2.55),(11.05,2.55),(11.05,3.78),(13.2,3.78),(9.3,5.1),(5.4,3.78),(7.5,3.78)]
    for d,r in((.16,0),(-.14,1)): fan_poly(M,[Q(*p,d) for p in pts],RD,g0,r)
    for (a,z0),(c,z1) in zip(pts,pts[1:]+pts[:1]): fan(M,[Q(a,z0,.16),Q(a,z0,-.14),Q(c,z1,-.14),Q(c,z1,.16)],*RD,g0,True)
    for a,c in(((5.3,3.76),(9.3,5.11)),((9.3,5.11),(13.3,3.76))): fan(M,[Q(*a,.24),Q(*c,.24),Q(*c,-.2),Q(*a,-.2)],PAINT,(.14,.07,.06),g0,True); fan(M,[Q(*a,.24),Q(*c,.24),Q(c[0],c[1]+.10,.24),Q(a[0],a[1]+.10,.24)],PAINT,(.14,.07,.06),g0,True)
    for r,c,d in((.52,WHITE,.18),(.34,(.30,.42,.48),.19)): fan(M,[Q(9.3+r*math.cos(k*math.pi/9),4.15+r*math.sin(k*math.pi/9),d) for k in range(18)],PAINT,c,g0)
    R(1.4,3.45,.9,2.9,PAINT,(.055,.06,.07),-.09); R(4.85,13.5,2.5,2.56,PAINT,ANT,.02)
    for a,c in((0,1.05),(3.8,4.95),(13.45,L)): R(a,c,-.2,.5,PAINT,(.07,.065,.062),.03)
    R(.25,.8,.75,2.9,PAINT,(.03,.03,.034),.06); y=ground(*at(13.9,-2.4)); prism(M,M,rect(at,13.45,14.35,-2.55,-2.25),y+.45,y+1.45,PAINT,(.06,.062,.068),g0,under=True); [post(M,at(s,-2.4),y-.1,y+.45,.07,PAINT,(.06,.062,.068),g0) for s in(13.55,14.25)]; bar(M,at(13.5,-2.56),at(14.3,-2.56),y+.95,y+.95,.02,.03,PAINT,(.45,.45,.44),g0); solid(col,[at(13.45,-2.4),at(14.35,-2.4)])
    solid(col,g); return 1
MAR=fr(1775.98,1288.99,1776.72,1297.82); MARW=dict(frame=(.86,.86,.84),lit=.15,rails=(.45,))
def marleen(g,M0,DT,g0,zb,col):
    """old red-brick house under orange tiles, narrow white windows with arched heads, ivy at the right end"""
    L=8.86; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,MAR,L); BR=bk(.58,.38,.30); w=MARW; s_=dict(arch=1,rise=.10)
    m((-1,10,-1,8.6),('t',(0,4.8),(4.0,8.6),(8.6,4.3)),BR,[op(1.05,1.75,3.2,4.15,**w),op(2.85,3.5,3.2,4.15,**w),op(4.45,5.1,3.2,4.15,**w),op(6.4,7.1,3.2,4.15,**w),op(1.0,1.75,.8,2.45,**w,**s_),op(2.8,3.5,.8,2.45,**w,**s_),op(4.4,5.25,.05,2.45,'door',color=(.62,.62,.58),arch=1,rise=.35,light=1),op(6.4,7.1,.8,2.45,**w,**s_),
        op(1.15,2.35,.98,2.85,side='s-',arch=1,rise=.15,frame=WHITE,lit=.15,bars=1,rails=(.62,1.24)),op(4.5,5.15,3.75,4.65,side='s-',**w),op(7.2,7.65,1.35,1.75,side='s-',frame=WHITE,lit=.05)],roof=(TILE,(.29,.12,.075)),edge=(.075,.07,.068),ov=.07)
    m((-1,10,8.6,17),('flat',2.75),BR,[op(11.2,13.7,.05,2.15,'garage',side='s-',color=(.40,.41,.42))],roof=FLAT_D,mats={'s-':(CONCRETE,(.44,.44,.42))}); R(0,L,-.2,.76,PLASTER,(.30,.345,.41),.02); W=face(M,at(0,8.6),at(0,0),g0)[0]; W(0,8.6,-.2,.94,PLASTER,(.30,.345,.41),.02)
    for u in(1.6,3.3,7.2): W(u-.03,u+.03,3.3,3.85,PAINT,(.05,.05,.05),.04)
    for s in(2.3,4.0,5.8): R(s-.03,s+.03,4.2,4.75,PAINT,(.05,.05,.05),.04); R(s-.03,s+.03,2.55,2.95,PAINT,(.05,.05,.05),.04)
    bar(M,at(-.0,-.05),at(-.0,-1.0),g0+3.23,g0+3.23,.05,.05,PAINT,(.04,.04,.04),g0); P=lambda u,z,d:P3(*at(d,-u),g0+z); [fan(M,[P(.6+.36*math.cos(k*math.pi/8),2.95+.26*math.sin(k*math.pi/8),d) for k in range(16)],PAINT,(.62,.58,.48),g0,True) for d in(.02,-.02)]
    for i in range(9): bush(DT,at,7.35+.2*(i%7)+.05,-.12,.45*i,.42,1.0,(.07,.13,.035),g0,i)
    chim(M,DT,at,g0,7.0,4.0,7.9,9.4,BR); solid(col,g); return 1
def zinc_house(g,M0,DT,g0,zb,col):
    """house number 106 next door: dark brick, a zinc window box and a gateway one looks through"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,MAR,8.86); DB=bk(.36,.28,.25); Z=(PAINT,(.24,.25,.27))
    m((8,14,-1,8.6),('t',(0,4.8),(3.9,8.45),(8.6,8.4)),DB,[op(9.15,12.3,.03,2.3,'win',sill=0,bars=0,lit=.6,depth=.5,frame=ANT)],roof=(TILE,(.07,.072,.08)),edge=ANT,ov=.1); m((8,14,8.6,14),('flat',5.7),DB,roof=FLAT_D); m((8,14,14,19),('flat',3.7),DB,roof=FLAT_D)
    b((10.45,11.9,-.35,1.6),('flat',5.35),Z,[op(10.62,11.73,2.95,5.15,frame=ANT,sill=0,lit=.1,depth=.08)],low=2.65,par=.02,edge=(.24,.25,.27)); cap(M,rect(at,10.45,11.9,-.35,0),g0+2.65,*Z,g0,False); solid(col,g); return 1
NAC=fr(1771.45,1239.92,1790.00,1239.60)
def nacht(g,M0,DT,g0,zb,col):
    """night shop: grey rendered corner house, gable to the lane, dark glass door across the corner, black roller shutters"""
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,NAC,18.55); GR=(PLASTER,(.33,.333,.338)); A=dict(frame=ANT,lit=.12); sh=dict(frame=ANT,shutter=1.0,shc=(.045,.047,.05)); DR=dict(roof=(TILE,(.06,.062,.066)),edge=ANT)
    m((-2,7.1,-1,5.5),('s',(-1.2,6.2),(4.0,10.15),(7.1,7.75)),GR,[op(1.85,3.0,6.45,7.5,**A),op(3.95,5.05,6.45,7.5,**A),op(.5,1.5,3.85,5.1,**A),op(2.0,3.1,3.85,5.1,**A),op(3.95,5.05,3.85,5.1,**A),op(5.45,5.92,3.85,5.1,**A),op(.62,3.1,.5,2.25,**sh),op(3.9,5.9,.5,2.25,**sh),op(2.3,3.3,3.7,5.3,side='s-',**A),op(4.0,5.0,3.7,5.3,side='s-',**A),op(2.6,4.9,.3,2.3,side='s-',**sh)],ov=.06,**DR)
    m((7.1,12.75,-1,5.5),('t',(0,6.6),(2.4,8.45),(5.5,6.6)),GR,[op(8.3,10.95,1.6,2.25,bars=1,**A)]+[op(a,a+.38,4.6,5.3,**A) for a in(8.8,9.5,10.25)],ov=.06,**DR)
    m((12.75,20,-1,6),('t',(2.7,3.0),(5.5,4.0)),bk(.33,.25,.24),[op(13.4,15.8,.03,2.2,'garage',color=(.12,.12,.125))],ov=.1,**DR)
    a_,b_=at(-.95,.92),at(0,0); f=face(M,a_,b_,g0)[0]; f(.02,1.28,-.1,2.55,PAINT,ANT,.03); f(.12,1.18,.1,2.4,GLASS,(.3,.4,.5),.05); f(.02,1.28,2.6,3.0,PAINT,(.05,.052,.056),.16); f(.62,.66,.1,2.4,PAINT,ANT,.06)
    R(0,12.3,-.2,.42,PLASTER,(.10,.105,.11),.02); S=face(M,at(-1.28,5.2),at(-1.0,1.8),g0)[0]; S(0,3.4,-.2,.42,PLASTER,(.10,.105,.11),.03); block(M,at,-1.95,-1.1,2.0,2.1,3.0,3.6,PAINT,(.75,.75,.73),g0); S(2.55,2.85,1.15,1.5,PAINT,(.42,.43,.44),.12)
    p=at(-1.7,-.5); y=ground(*p); post(M,p,y-.1,y+2.7,.06,PAINT,(.45,.46,.47),g0); [fan(M,[P3(*at(-1.7-r,-.56-d),y+2.15-r*.1),P3(*at(-1.7+r,-.56-d),y+2.15-r*.1),P3(*at(-1.7,-.56-d),y+2.15+r*1.6)],PAINT,c,g0,True) for r,d,c in((.38,0,(.50,.03,.03)),(.25,.02,(.78,.78,.76)))]
    solid(col,g); return 1
GEZ=fr(1781.09,955.57,1792.06,946.59)
def gezel(g,M0,DT,g0,zb,col):
    """bakery: two-storey brown brick box, low wing with a big covered window and a boarded edge, blue doorway in a box, low boarded annex set back on the left"""
    L=14.18; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,GEZ,L); BR=bk(.47,.36,.30); CO=(STONE,(.42,.40,.36)); BD=(WOOD,(.36,.29,.22)); YW=(WOOD,(.52,.36,.17)); BLU=(.05,.15,.36)
    b((1.1,7.05,-.45,7.8),('flat',5.7),BR,[op(1.65,4.2,3.5,4.75,shutter=.8,shc=BLINDS,lit=.1,bars=1),op(5.35,6.15,4.35,4.7,frame=ANT,lit=.05),op(2.75,6.75,.45,2.75,bars=2,sill=0,frame=(.45,.45,.45),lit=.2),op(1.25,2.3,.05,2.7,'door',color=BLU)],roof=FLAT_D,edge=(.30,.20,.13),par=.30); m((1.1,8.4,7.8,10.8),('flat',5.7),BR,roof=FLAT_D)
    m((6.9,16,-1,10.8),('flat',4.05),BR,[],roof=FLAT_D,par=.05)
    m((-3,1.1,6,32),('flat',3.0),BR,roof=FLAT_D); m((1.1,8.4,10.8,32),('flat',3.2),BR,roof=FLAT_D); m((8.4,23,10.8,32),('flat',2.6),BR,roof=FLAT_D)
    A,B_=at(6.95,1.25),at(14.2,0); f,q,_=face(M,A,B_,g0); LL=math.dist(A,B_)                                        # the wing stands a little askew
    f(2.75,7.05,.95,3.1,PAINT,(.34,.34,.33),.03); f(2.85,6.95,1.05,3.0,PAINT,(.80,.80,.78),.05); [f(2.85+i*.58,2.87+i*.58,1.05,3.0,PAINT,(.66,.66,.65),.055) for i in range(1,7)]
    fan(M,[q(0,3.75,.22),q(LL,3.75,.22),q(LL,4.3,.22),q(0,4.55,.22)],*BD,g0,True); fan(M,[q(0,4.55,.22),q(LL,4.3,.22),q(LL,4.3,-.3),q(0,4.55,-.3)],*BD,g0,True); fan(M,[q(0,3.75,.22),q(LL,3.75,.22),q(LL,3.75,0),q(0,3.75,0)],*BD,g0,True)
    for i in range(1,24): f(i*LL/24,i*LL/24+.012,3.75,4.3,PAINT,(.16,.12,.09),.225)
    P=[q(2.4,0,.75),q(LL+.3,0,.75)]; bar(M,at(9.2,-.0),at(14.4,-.85),g0-.2,g0-.2,.55,1.05,*BR,g0); solid(col,[at(9.2,0),at(14.4,-.85)])
    [bush(DT,at,9.6+i*.62,-.08-i*.10,.8,.28,.4,(.10,.15,.05),g0,i) for i in range(8)]
    block(M,at,1.0,7.15,-.62,-.45,5.55,5.98,*CO,g0); R(1.65,4.2,3.35,3.45,PAINT,(.05,.05,.05),.62); [R(1.68+i*.13,1.70+i*.13,3.35,3.75,PAINT,(.05,.05,.05),.61) for i in range(20)]; R(1.65,4.2,3.75,3.80,PAINT,(.05,.05,.05),.61)
    block(M,at,1.08,1.22,-.95,-.45,.04,2.7,PAINT,BLU,g0); block(M,at,2.36,2.50,-.95,-.45,.04,2.7,PAINT,BLU,g0); block(M,at,1.08,2.50,-.95,-.45,2.7,2.98,PAINT,BLU,g0); R(1.22,2.36,1.75,2.7,LOUVRE,(.60,.61,.62),.56)
    a_,b_=at(-1.7,7.4),at(1.1,6.9); f2=face(M,a_,b_,g0)[0]; f2(0,1.7,-.1,2.8,*YW,.05); f2(1.9,2.7,.05,2.1,DOOR,(.75,.75,.73),.05);
    chim(M,DT,at,g0,11.9,3.0,4.0,5.2,BR,.42)
    for i in range(6): s=.4+i*2.15; stone(M,at,s,s+1.5,-7.0,-6.75,.30,g0,PAINT,(.84,.84,.82))
    y=ground(*at(16.4,.6)); bar(M,at(15.0,.6),at(17.8,.6),y-.05,y-.05,.06,1.85,LOUVRE,(.34,.35,.36),g0); solid(col,[at(15.0,.6),at(17.8,.6)])
    for i in range(3): s=15.4+i*1.2; post(M,at(s,1.3),y,y+2.0,.10,WOOD,(.14,.10,.07),g0); bush(DT,at,s,1.3,2.0,.62,1.1,(.06,.13,.03),g0,40+i)
    solid(col,g); return 1
APO=fr(1731.55,979.99,1739.29,975.46)
def apotheek(g,M0,DT,g0,zb,col):
    """pharmacy: glass ground floor left, ribbed dark panel under a high window right, two shifted boxes of pale grey panels above, dark ribbed gate, green cross on a dark post"""
    L=8.97; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,APO,L); PN=(CONCRETE,(.60,.595,.575)); DK=(PAINT,(.10,.105,.11)); GL=dict(frame=ANT,sill=0,lit=.6)
    b((.9,L-.05,.9,8.8),('flat',3.0),DK,[op(1.3,2.6,.05,2.8,bars=0,**GL),op(2.7,5.5,.05,2.8,bars=1,**GL),op(5.65,8.75,2.0,2.85,bars=2,**GL),op(1.5,4.5,.05,2.8,bars=1,side='s+',**GL)],roof=FLAT_D,par=.01)
    b((.0,L+.05,-.75,7.4),('flat',6.35),PN,low=3.0,par=.06,edge=(.60,.60,.58),roof=FLAT_D); cap(M,rect(at,0,L+.05,-.75,7.4),g0+3.0,PAINT,(.40,.40,.39),g0,False)
    b((-1.0,6.6,.0,8.2),('flat',8.75),PN,[op(4.55,6.45,6.75,8.15,bars=0,sill=0,frame=ANT,lit=.2),op(.15,2.2,6.75,8.15,side='s+',bars=0,sill=0,frame=ANT,lit=.2)],low=4.7,par=.06,edge=(.60,.60,.58),roof=FLAT_D); cap(M,rect(at,-1.0,0,0,7.4),g0+4.7,PAINT,(.30,.30,.30),g0,False)
    m((-4,10,8.8,19),('flat',2.55),PN,roof=FLAT_D); m((5.6,10,10.4,18.5),('flat',6.4),PN,roof=FLAT_D)
    f=face(M,at(0,-.75),at(L,-.75),g0)[0]; J=(PAINT,(.33,.33,.33)); f2=face(M,at(0,.9),at(L,.9),g0)[0]; f2(5.6,8.85,.05,1.95,PAINT,(.085,.088,.095),.05); [f2(5.65+k*.14,5.70+k*.14,.05,1.95,PAINT,(.045,.047,.052),.06) for k in range(23)]; f2(1.93,1.97,.05,2.8,PAINT,ANT,-.05)
    for i,x in enumerate((1.05,2.25,3.45,4.65,5.85,7.05,8.1)): f(x,x+.014,3.0+(1.0 if i%3==1 else 0),6.35,*J,.008); f(x,min(L,x+1.2),(4.1,5.2,4.9)[i%3],(4.114,5.214,4.914)[i%3],*J,.008)
    f=face(M,at(-1,0),at(6.6,0),g0)[0]
    for i,x in enumerate((1.1,2.4,3.6,4.8)): f(x,x+.014,6.4,8.75,*J,.008); f(x-1.1,x,(7.4,8.0)[i%2],(7.414,8.014)[i%2],*J,.008)
    for a,c in((-3.6,-1.2),(-1.15,.85)): bar(M,at(a,1.2),at(c,1.2),g0,g0,.08,2.05,PAINT,(.085,.088,.095),g0); f3=face(M,at(a,1.15),at(c,1.15),g0)[0]; [f3(k*.16,k*.16+.05,.05,2.0,PAINT,(.045,.047,.052),.02) for k in range(int((c-a)/.16))]; solid(col,[at(a,1.2),at(c,1.2)])
    p=at(7.2,-3.4); y=ground(*p); post(M,p,y-.1,y+6.4,.30,PAINT,(.05,.055,.06),g0); GN=(.06,.45,.13)
    for w,h in((.95,.32),(.32,.95)): bar(M,at(7.2+.65-w/2,-3.4),at(7.2+.65+w/2,-3.4),y+5.6-h/2,y+5.6-h/2,.14,h,PAINT,GN,g0)
    for a,c,d,e in((5.9,6.9,-3.9,-2.9),(7.5,8.7,-3.9,-2.9)): hedgebox(M,DT,at,a,c,d,e,.38,(.05,.11,.03),g0,int(a))
    y=ground(*at(9.1,-3.4)); prism(M,M,rect(at,8.92,9.28,-3.6,-3.25),y-.1,y+1.1,PAINT,(.06,.062,.068),g0); y=ground(*at(10.8,.3)); bar(M,at(9.2,.3),at(12.2,.3),y-.05,y-.05,.06,1.85,LOUVRE,(.10,.10,.105),g0); solid(col,[at(9.2,.3),at(12.2,.3)])
    stone(M,at,-4.15,-3.95,-4.2,1.0,.16,g0,CONCRETE,(.74,.74,.72)); [stone(M,at,-4.75-(i%2)*.2,-4.4-(i%3)*.05,-3.9+i*.55,-3.5+i*.55,.18+.06*(i%3),g0,STONE,(.34,.33,.31)) for i in range(8)]
    stone(M,at,-4.7,-4.3,-4.75,-4.35,.35,g0,CONCRETE,(.78,.78,.76)); p=at(-4.5,-4.55); y=ground(*p); [post(M,p,y+.35+k*.28,y+.63+k*.28,.07,PAINT,(.04,.04,.045) if k%2 else (.78,.78,.76),g0) for k in range(5)]
    solid(col,[at(7.0,-3.4),at(7.4,-3.4)]); solid(col,g); return 1
MIE=fr(2154.77,740.22,2143.19,748.07)
def dokter(g,M0,DT,g0,zb,col):
    """doctor in a long-fronted farmhouse: mottled orange-red brick, great red-brown roof, taupe shutters, box hedges round the bed on the right and an arched cart door"""
    L=13.99; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,MIE,L,1.0,1.25); BR=bk(.64,.43,.34); RF=dict(roof=(TILE,(.165,.090,.066)),edge=(.30,.29,.27)); TP=(.185,.17,.16); w=dict(frame=WHITE,lit=.15)
    m((-1,15,-1,9.4),('t',(0,4.95),(5.9,11.1),(9.4,7.6)),BR,[op(1.2,2.15,4.0,4.65,**w),op(3.95,4.85,4.0,4.65,**w),op(7.25,8.45,4.0,4.65,**w),op(1.25,2.15,1.15,2.35,**w),op(3.95,4.8,1.15,2.35,**w),op(10.85,11.85,1.15,2.35,**w),op(6.95,9.0,.03,3.6,'door',color=TP,arch=1,rise=.95,depth=.2),op(2.5,3.6,1.1,2.4,side='s-',**w),op(5.5,6.6,1.1,2.4,side='s-',**w),op(5.3,6.4,5.4,6.6,side='s-',**w)],**RF)
    m((3.9,15,9.4,19),('s',(3.9,5.8),(9.0,10.2),(14,5.8)),BR,[op(11,12.4,1,2.3,side='s+',**w)],**RF); m((-1,3.9,9.4,19),('s',(0,3.4),(3.9,7.0)),BR,**RF)
    R(7.965,7.985,.05,3.55,PAINT,(.10,.09,.08),-.18); R(7.25,7.7,1.6,2.05,GLASS,(.2,.3,.2),-.17); R(7.46,7.49,1.6,2.05,PAINT,(.10,.09,.08),-.165); R(7.25,7.7,1.81,1.84,PAINT,(.10,.09,.08),-.165)
    for a,c,z0,z1 in((1.2,2.15,4.0,4.65),(3.95,4.85,4.0,4.65),(7.25,8.45,4.0,4.65),(1.25,2.15,1.1,2.4),(3.95,4.8,1.1,2.4),(10.85,11.85,1.1,2.4)):
        for s0 in(a-.50,c+.04): R(s0,s0+.46,z0,z1,LOUVRE,TP,.05)
    R(6.3,6.58,1.6,1.85,PAINT,(.46,.33,.10),.04); [R(s,s+.3,1.05,1.42,PAINT,(.35,.36,.37),.12) for s in(5.75,6.15)]; [R(s,s+.18,2.1,2.5,PAINT,(.05,.05,.052),.16) for s in(6.65,9.13)]; R(0,L,-.2,.34,STONE,(.33,.33,.32),.03)
    for a,c,d,e in((9.5,14.0,-3.5,-3.05),(9.5,9.95,-3.1,-.8),(13.55,14.0,-3.1,-.8)): hedgebox(M,DT,at,a,c,d,e,.55,(.045,.11,.03),g0,int(a*2))
    for i,s in enumerate((10.6,11.7,12.8)): bush(DT,at,s,-1.9,.1,.62,1.1,(.09,.16,.045),g0,60+i)
    solid(col,[at(9.5,-3.3),at(14.0,-3.3)]); solid(col,[at(9.6,-3.3),at(9.6,-.8)])
    y=ground(*at(-1.4,1.0)); bar(M,at(-2.2,1.0),at(-.1,1.0),y,y,.07,1.95,WOOD,(.27,.24,.21),g0); solid(col,[at(-8.2,1.0),at(-.1,1.0)])
    for i in range(3): bar(M,at(-8.2+i*2,1.0),at(-6.3+i*2,1.0),y,y,.05,1.8,WOOD,(.36,.36,.36),g0); post(M,at(-8.25+i*2,1.0),y,y+1.95,.13,CONCRETE,(.50,.50,.48),g0); bush(DT,at,-7.2+i*2,1.7,2.0,.75,1.1,(.07,.14,.035),g0,70+i)
    for s in(14.7,18.2): y=ground(*at(s,-.6)); prism(M,M,rect(at,s-.22,s+.22,-.82,-.38),y-.1,y+1.5,PAINT,(.45,.46,.47),g0); solid(col,[at(s-.22,-.6),at(s+.22,-.6)]); solid(col,g); return 1
KLE=fr(1484.67,1055.76,1495.01,1054.22); KLB=bk(.52,.38,.32)
def kleuter(g,M0,DT,g0,zb,col):
    """nursery school: the old head teacher's house on the street with arched white windows, long low sheds behind"""
    L=10.45; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,KLE,L); BR=KLB; ar=dict(arch=1,rise=.18,frame=WHITE,lit=.12,rails=(1.35,)); RT=dict(roof=(TILE,(.085,.075,.07)),edge=(.60,.60,.57)); WD=(PLASTER,(.80,.80,.78)); S=((1.05,2.25),(4.55,5.75),(7.95,9.15))
    b((0,L,0,9.6),('t',(0,7.95),(4.8,12.1),(9.6,7.9)),BR,[op(a,c,4.45,6.5,**ar) for a,c in S]+[op(1.05,2.25,1.0,3.0,arch=1,rise=.18,frame=WHITE,shutter=1.0,shc=(.80,.80,.78)),op(4.55,5.75,.05,3.0,'door',color=(.78,.78,.76),arch=1,rise=.18,light=1),op(7.95,9.15,1.0,3.0,**ar)]+[op(2.0,2.8,1.0,2.4,side='s-',frame=WHITE,shutter=1.0),op(5.4,6.2,1.0,2.4,side='s-',frame=WHITE,shutter=1.0),op(3.0,3.8,4.2,5.4,side='s-'),op(4.4,5.2,4.4,5.6,side='s-')],**RT)
    for a,c in S:
        for z in(6.32,2.82): R(a-.12,c+.12,z+.20,z+.44,BRICK_R,(.34,.20,.17),.03)
    R(0,L,3.95,4.10,*BR,.06); R(0,L,7.35,7.5,*BR,.07); [R(.1+i*.42,.25+i*.42,7.18,7.35,*BR,.07) for i in range(25)]; R(0,L,-.2,.55,STONE,(.33,.33,.33),.03)
    for s in(.5,9.95): chim(M,DT,at,g0,s,4.8,11.2,13.0,BR)
    w=dict(frame=WHITE,lit=.2); hall=(TILE,(.095,.08,.072))
    m((-1,11,9.6,17.3),('flat',3.15),BR,[op(11,13,.9,2.2,side='s-',**w)],roof=FLAT_D)
    m((-9,8,17.3,31),('s',(-.6,4.6),(3.1,8.3),(7,4.4)),BR,[op(a,a+1.4,.9,2.4,side='s-',**w) for a in(19,22,25,28)],roof=hall); m((-9,8,31,49),('s',(-4,5.2),(.7,8.5),(6,4.4)),BR,[op(a,a+1.4,.9,2.4,side='s-',**w) for a in(33.5,38.2,42,45)],roof=hall); m((-9,4.4,49,75.5),('s',(-8,3.6),(-2.2,7.1),(4.4,3.3)),BR,[op(a,a+1.6,.9,2.4,side='s-',**w) for a in(52,56,60,64,68,72)],roof=hall); m((4.4,11,49,75.5),('flat',3.1),BR,roof=FLAT_D); m((-9,11,75.5,85),('flat',3.0),BR,roof=FLAT_D)
    # entrance: pencil post, blank board, hedges
    p=at(-4.7,-2.6); y=ground(*p); [post(M,p,y+a,y+c,.40,PAINT,t,g0) for a,c,t in((-.1,1.0,(.30,.05,.22)),(1.0,1.45,(.52,.04,.05)),(1.45,2.55,(.72,.52,.05)))]; M.add([P3(p[0]+a*.2,p[1]+c*.2,y+2.55) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))]+[P3(*p,y+3.0)],(0,1,0),[(0,0)]*5,PAINT,(.20,.05,.22),[0,1,4,1,2,4,2,3,4,3,0,4,4,1,0,4,2,1,4,3,2,4,0,3],g0); solid(col,[at(-4.9,-2.6),at(-4.5,-2.6)])
    signpanel(M,at,5.3,-2.2,3.2,1.1,2.9,(.70,.70,.68),g0); solid(col,[at(3.7,-2.2),at(6.9,-2.2)]); hedgebox(M,DT,at,-9.6,-5.4,-2.3,-1.4,.95,(.075,.14,.035),g0,5); solid(col,[at(-9.6,-1.9),at(-5.4,-1.9)]); rail(M,[(2.6,-1.5),(3.6,-1.5)],at,.65,g0,tint=(.36,.28,.20),mids=(.5,)); rail(M,[(6.9,-1.5),(10.4,-1.5)],at,.65,g0,tint=(.36,.28,.20),mids=(.5,)); [bush(DT,at,s,-.9,.0,.38,.7,(.07,.14,.035),g0,int(s*3)) for s in(2.9,7.3,8.3,9.6)]
    p=at(11.0,-1.9); y=ground(*p); post(M,p,y-.1,y+2.6,.06,PAINT,(.45,.46,.47),g0); [fan(M,[P3(*at(11.0+r*math.cos(k*math.pi/9),-1.95-d),y+2.35+r*math.sin(k*math.pi/9)) for k in range(18)],PAINT,c,g0,True) for r,d,c in((.32,0,(.75,.75,.73)),(.28,.02,(.02,.12,.45)))]
    for s in(-1.0,.1): p=at(s,-1.2); y=ground(*p); post(M,p,y-.1,y+6.5,.07,PAINT,(.74,.74,.72),g0)
    p=at(-3.4,-1.0); y=ground(*p); post(M,p,y-.1,y+5.2,.13,PAINT,(.06,.062,.068),g0); y=ground(*at(-2.3,-.9)); prism(M,M,rect(at,-2.7,-1.9,-1.05,-.75),y+.5,y+1.3,PAINT,(.42,.43,.44),g0,under=True); [post(M,at(s,-.9),y-.1,y+.5,.05,PAINT,(.42,.43,.44),g0) for s in(-2.6,-2.0)]
    solid(col,g); return 1
def zaal(g,M0,DT,g0,zb,col):
    """gabled brick hall next to the nursery school: three small arched windows in the gable, blank sheets, white foot"""
    F=fr(1505,1052,1525,1049); M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,F,20.2); BR=bk(.55,.40,.33); w=dict(arch=1,frame=WHITE,lit=.1)
    m((-8,6,-2,20),('s',(-3.4,4.75),(.6,7.95),(4.5,4.75)),BR,[op(-.25,.3,4.7,5.55,rise=.27,**w),op(.45,1.05,4.7,5.85,rise=.3,**w),op(1.2,1.75,4.7,5.55,rise=.27,**w),op(1.55,2.45,.05,2.95,'door',color=(.50,.55,.54),light=1),op(-1.45,-.45,.75,2.9,frame=ANT,lit=.1)],roof=(TILE,(.085,.08,.075)),edge=(.12,.11,.11),ov=.35)
    m((-10,6,20,48),('s',(-7.2,5.0),(-2.2,7.3),(4,5.0)),BR,roof=(TILE,(.085,.08,.075)))
    f=face(M,at(-3.3,-.6),at(4.4,-.6),g0)[0]; f(0,7.7,-.2,.5,PLASTER,(.74,.74,.72),.03); f(3.15,4.6,.55,2.85,PAINT,(.34,.10,.09),.04); f(3.5,4.2,.8,2.6,PAINT,(.66,.62,.58),.05); f(6.0,7.2,.55,2.85,PAINT,(.55,.42,.46),.04); f(6.2,7.0,.9,2.5,PAINT,(.40,.52,.62),.05)
    for i in range(6): a=-3.3+i*.62; z=4.75+(i*.62)*.8-.35; f(a+3.3,a+3.3+.25,z-.1,z+.18,*BR,.07); f(7.7-(a+3.3)-.25,7.7-(a+3.3),z-.1,z+.18,*BR,.07)
    bar(M,at(-5.2,-.4),at(-3.4,-.5),g0-.1,g0-.1,.3,1.95,*BR,g0); bar(M,at(-9.3,-.4),at(-8.0,-.4),g0-.1,g0-.1,.3,1.95,*BR,g0); bar(M,at(-8.0,-.4),at(-5.2,-.4),g0+.1,g0+.1,.07,1.7,PAINT,(.30,.05,.05),g0); solid(col,[at(-9.3,-.4),at(-3.4,-.4)])
    solid(col,g); return 1
COT=fr(1682.96,1322.97,1692.16,1320.50)
def cote(g,M0,DT,g0,zb,col):
    """beauty salon: white brick over a dark foot, wide dark eave, round stone columns, recessed doorway"""
    L=9.53; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,COT,L,.9,1.6); WB=(BRICK_B,(1.10,1.09,1.05)); ST=(STONE,(.50,.47,.41)); A=dict(frame=ANT,lit=.15)
    b((3.02,L,0,8.9),('t',(0,6.15),(4.4,9.45),(8.9,5.9)),WB,[op(3.6,5.7,3.75,4.95,bars=0,shutter=.35,shc=BLINDS,**A),op(6.15,8.3,3.75,4.95,bars=0,shutter=.35,shc=BLINDS,**A),op(3.2,5.65,.1,2.45,'win',depth=1.2,bars=2,sill=0,**A),op(6.0,8.3,1.0,2.4,shutter=1.0,shc=(.82,.82,.80),**A),op(1.5,2.6,3.6,4.9,side='s-',**A)],roof=(TILE,(.075,.078,.082)),edge=ANT,ov=.35)
    m((-7,3.02,-1,9.1),('s',(1.2,4.8),(3.02,6.6)),WB,roof=(TILE,(.075,.078,.082)),edge=ANT); m((-7,11,8.9,12.5),('flat',3.3),WB,roof=FLAT_D); m((-7,3,12.5,20),('flat',3.0),WB,roof=FLAT_D)
    block(M,at,2.95,L,-.85,0,5.7,6.2,PAINT,ANT,g0)
    for a,c in((3.0,3.2),(5.65,L)): R(a,c,-.2,.75,PAINT,(.085,.09,.097),.03)
    R(3.55,5.75,3.62,3.74,*ST,.10); R(6.1,8.35,3.62,3.74,*ST,.10); R(5.95,8.35,.86,.98,*ST,.10)
    def colm(s,t,z0,z1,r=.13):
        p=at(s,t); f=lambda k,q,z:P3(p[0]+q*math.cos(k*math.pi/5),p[1]+q*math.sin(k*math.pi/5),g0+z); Z=[(z0,r*1.35),(z0+.12,r),(z0+(z1-z0)*.35,r*1.25),(z0+(z1-z0)*.7,r*.9),(z1-.1,r),(z1,r*1.35)]
        for (a,q),(c,w) in zip(Z,Z[1:]): [M.quad(f(k,q,a),f(k+1,q,a),f(k+1,w,c),f(k,w,c),*ST,g0) for k in range(10)]
    [R(s-.04,s+.04,3.78,4.92,PAINT,ANT,-.06) for s in(4.08,5.22,6.63,7.82)]; block(M,at,2.96,3.42,-.34,.12,.0,.86,BRICK_D,(.55,.5,.5),g0); block(M,at,2.92,3.46,-.38,.16,.86,.95,*ST,g0); colm(5.92,-.10,3.74,4.98); colm(3.19,-.11,.95,2.5,.15); colm(5.80,-.10,.98,2.45,.10)
    R(4.45,4.5,.1,2.45,PAINT,ANT,-1.1); R(4.52,5.2,.12,2.4,GLASS,(.3,.4,.5),-1.15); R(4.95,5.0,1.0,1.3,PAINT,STEEL,-1.1); prism(M,DT,orient(Polygon([at(3.0,1.2),at(3.0,-.35)]+[at(4.45-1.45*math.cos(k*math.pi/10),-.35-.65*math.sin(k*math.pi/10)) for k in range(1,10)]+[at(5.9,-.35),at(5.9,1.2)])),zb,g0+.12,STONE,(.15,.15,.155),g0); R(3.24,3.7,1.5,1.62,PAINT,ANT,.05); post(DT,at(L-.12,-.08),g0,g0+5.8,.09,PAINT,(.55,.56,.57),g0)
    solid(col,g); return 1
AME=fr(1844.71,1488.45,1844.92,1500.46)
def amethist(g,M0,DT,g0,zb,col):
    """hotel: long lavender-blue house, gable with a round window to the street, balcony over a porch of grey-brown boards"""
    L=12.01; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,AME,L); LV=(PLASTER,(.32,.37,.64)); w=dict(frame=(.10,.13,.20),lit=.2); S='s+'
    m((-1,13,0,29),('s',(0,5.95),(6.0,9.7),(12.02,5.95)),LV,[op(5.3,6.55,3.65,5.65,sill=0,**w),op(2.3,2.95,4.55,5.25,**w),op(9.0,9.65,4.55,5.25,**w),op(9.2,10.4,1.1,2.5,**w),op(1.6,2.8,1.1,2.5,**w)]+[op(a,c,3.95,5.2,side=S,**w) for a,c in((1.6,2.8),(5.4,6.7),(9.6,10.9),(13.6,14.8),(16.9,18.4),(21,22.3),(25,26.2))]+[op(a,c,.08,2.6,side=S,sill=0,bars=1,**w) for a,c in((1.0,3.35),(4.8,7.2),(16.5,18.2),(20.0,22.7),(24.3,26.6))]+[op(9.6,10.7,1.3,2.45,side=S,**w),op(13.7,14.9,1.3,2.45,side=S,**w)]+[op(a,a+1.2,1.0,2.4,side='s-',**w) for a in(4,9,14,19,24)],roof=(TILE,(.105,.088,.078)),edge=(.13,.12,.115),ov=.55,mats={'s+':(PLASTER,(.37,.42,.68))})
    mass(None,M0,DT,g0,zb,AME,(3.92,8.18,-1.5,.0),('flat',2.95),(WOOD,(.27,.235,.20)),[op(4.35,6.75,.08,2.45,bars=3,sill=0,**w)],par=.08,edge=(.25,.25,.25),roof=FLAT_D)
    BK=(PAINT,(.04,.04,.045))
    for a,c in(((3.98,-.02),(3.98,-1.42)),((3.98,-1.42),(8.12,-1.42)),((8.12,-1.42),(8.12,-.02))):
        A,B_=at(*a),at(*c); n=max(2,int(math.dist(A,B_)/.14)); bar(M,A,B_,g0+3.95,g0+3.95,.05,.05,*BK,g0); [post(DT,(A[0]+(B_[0]-A[0])*i/n,A[1]+(B_[1]-A[1])*i/n),g0+3.0,g0+3.95,.02,*BK,g0) for i in range(n+1)]
    cr=lambda r,d,n=20:[Q(6.0+r*math.cos(k*2*math.pi/n),7.75+r*math.sin(k*2*math.pi/n),d) for k in range(n)]; fan(M,cr(.78,.03),PLASTER,(.30,.34,.55),g0); fan(M,cr(.58,.045),GLASS,(.3,.4,.1),g0); R(5.98,6.02,7.2,8.3,PAINT,(.10,.13,.20),.05); R(5.45,6.55,7.73,7.77,PAINT,(.10,.13,.20),.05)
    R(1.9,10.1,6.38,6.46,PAINT,(.55,.42,.10),.10); R(3.4,8.6,6.22,6.66,PAINT,(.05,.07,.24),.12); R(3.4,8.6,6.22,6.26,PAINT,(.58,.44,.08),.13); R(3.4,8.6,6.62,6.66,PAINT,(.58,.44,.08),.13); [R(a,c,-.1,5.85,PLASTER,(.27,.315,.57),.012) for a,c in((0,1.3),(L-1.3,L))]
    T,TQ,_=face(M,at(L,0),at(L-.1,28.4),g0)
    for u in(.12,8.4,15.3,28.1): T(u,u+.1,.0,5.9,PAINT,(.06,.065,.075),.10)
    block(M,at,L-.02,L+1.15,15.4,21.7,2.78,2.92,PAINT,(.10,.11,.14),g0); q=[(L+1.1,15.45),(L+1.1,21.65)]
    for a,c in((q[0],q[1]),((L,15.45),q[0]),(q[1],(L,21.65))): A,B_=at(*a),at(*c); n=int(math.dist(A,B_)/.2); bar(M,A,B_,g0+3.85,g0+3.85,.05,.05,*BK,g0); [post(DT,(A[0]+(B_[0]-A[0])*i/n,A[1]+(B_[1]-A[1])*i/n),g0+2.92,g0+3.85,.02,*BK,g0) for i in range(n+1)]
    [post(M,at(L+2.4,t),g0-.1,g0+(1.9 if t<5 else 1.0),.16,WOOD,(.18,.12,.08),g0) for t in(4.2,7.0,9.8,12.6)]; solid(col,g); return 1
GEM=fr(1386.09,1065.29,1401.29,1062.24)
def gemeente(g,M0,DT,g0,zb,col):
    """the old town hall: white render, orange tiles, six tall windows with rounded corners, stone-framed door"""
    L=15.5; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,GEM,L); PW=(PLASTER,(.86,.85,.81)); ST=(STONE,(.36,.36,.35)); w=dict(frame=WHITE,lit=.12,bars=1); S=((1.45,2.5),(3.95,5.0),(6.45,7.5),(8.92,9.97),(11.08,12.13),(13.3,14.35))
    b((0,L,0,8.6),('t',(0,6.75),(4,9.15),(8.6,4.7)),PW,[op(a,c,4.15,6.2,arch=1,rise=.16,rails=(1.45,),**w) for a,c in S]+[op(a,c,1.0,3.05,rails=(1.45,),**w) for i,(a,c) in enumerate(S) if i!=3]+[op(8.95,9.95,.05,3.0,'door',color=(.45,.46,.44),depth=.22)],roof=(TILE,(.30,.125,.072)),edge=(.72,.71,.68),ov=.28)
    for i,(a,c) in enumerate(S):
        R(a-.12,c+.12,4.02,4.15,*ST,.10)
        if i!=3: R(a-.12,c+.12,.87,1.0,*ST,.10)
    for a,c in((8.72,8.95),(9.95,10.18)): R(a,c,-.1,3.15,*ST,.06)
    R(8.72,10.18,3.0,3.2,*ST,.08); R(9.02,9.88,2.35,2.92,GLASS,(.3,.4,.4),-.19); R(9.0,9.9,2.28,2.35,PAINT,(.45,.46,.44),-.16); R(9.2,9.75,3.3,3.75,PAINT,(.70,.70,.67),.06)
    R(0,L,-.2,.72,PLASTER,(.55,.55,.53),.02); R(8.1,8.55,.95,1.35,PAINT,(.50,.05,.05),.14); R(10.55,10.95,.85,1.4,PAINT,(.62,.62,.60),.12); R(12.8,13.1,.85,1.3,PAINT,(.62,.62,.60),.12)
    for s in(1.4,13.2): chim(M,DT,at,g0,s,4.0,8.6,10.0,PW,.3)
    for a,c in((.6,3.4),(4.6,7.6),(12.2,15.0)): rail(M,[(a,-1.6),(c,-1.6)],at,.85,g0,tint=STEEL,mids=(),col=col,step=3)
    m((-1,17,8.6,9),('flat',3.0),PW,roof=FLAT_D)
    p=at(10.9,-1.5); y=ground(*p); post(M,p,y-.1,y+2.5,.06,PAINT,(.62,.24,.03),g0); prism(M,M,rect(at,10.62,11.18,-1.56,-1.52),y+1.85,y+2.45,PAINT,(.02,.10,.42),g0,under=True)
    hedgebox(M,DT,at,L+.3,L+2.3,.2,2.2,2.0,(.04,.10,.03),g0,8)
    for s in(8.35,10.35): y=ground(*at(s,-.4)); prism(M,M,rect(at,s-.2,s+.2,-.6,-.2),y-.1,y+.45,PAINT,(.76,.76,.74),g0); bush(DT,at,s,-.4,.42,.22,.45,(.06,.13,.03),g0,int(s))
    solid(col,g); return 1
def gemeente_l(g,M0,DT,g0,zb,col):
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,GEM,15.5); PW=(PLASTER,(.86,.85,.81))
    b((-3.2,0,0,5.3),('s',(-3.2,3.05),(0,4.5)),PW,[op(-1.45,-.5,.05,2.05,'door',color=(.42,.52,.40))],roof=(TILE,(.30,.125,.072)),edge=(.72,.71,.68),ov=.12); block(M,at,-2.6,-1.75,-.45,-.05,0,1.1,PAINT,(.74,.74,.72),g0)
    block(M,at,-6.6,-3.25,.6,4.6,2.55,2.72,PAINT,(.10,.10,.105),g0); [post(M,at(s,t),g0-.1,g0+2.55,.12,PAINT,(.07,.07,.075),g0) for s in(-6.45,-3.45) for t in(.75,4.45)]          # open veranda
    R(-3.2,0,-.2,.35,PLASTER,(.55,.55,.53),.02); solid(col,g); return 1
SCH=fr(1424.5,1326.7,1429.6,1344.1)
def school(g,M0,DT,g0,zb,col):
    """primary school: long low wing on the street with white four-pane windows, two-storey classroom block at right angles behind"""
    L=18.13; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,SCH,L); BR=bk(.45,.34,.28); RT=dict(roof=(TILE,(.075,.063,.058)),edge=(.33,.33,.32)); w=dict(frame=WHITE,lit=.25,bars=1,rails=(.95,))
    m((-2.1,19.5,-1,10.7),('t',(0,4.85),(5.3,9.8),(10.6,4.9)),BR,[op(.35+i*1.98,1.85+i*1.98,1.0,2.55,**w) for i in range(9)]+[op(3,4.5,1,2.5,side='s+',**w),op(6.5,8,1,2.5,side='s+',**w)],**RT)
    m((-13,-2.1,2,10.8),('t',(3,3.7),(7,6.2),(10.8,5.4)),BR,[op(-4.6,-3.2,.9,2.4,**w),op(-2.9,-2.4,.9,2.4,frame=WHITE)],**RT)
    m((-23,-11.3,2,53),('s',(-21.8,7.3),(-16.5,11.4),(-11.3,7.6)),BR,[op(5+i*2.6,6.7+i*2.6,z,z+1.7,side=s,frame=WHITE,lit=.3,bars=1) for i in range(18) for z in(1.0,4.6) for s in('s-','s+')]+[op(-20.5,-18.6,1,2.7,**w),op(-20.5,-18.6,4.6,6.3,**w),op(-15,-13,4.6,6.3,**w)],**RT)
    R(-2.05,L,-.2,.18,CONCRETE,(.30,.29,.27),.03); [R(.25+i*1.98,1.95+i*1.98,.88,1.0,CONCRETE,(.55,.55,.53),.10) for i in range(9)]; [R(.4+i*1.98,1.8+i*1.98,1.05,1.75,PAINT,(.58,.62,.62),-.12) for i in range(9)]
    for s in(1.2,5.6): chim(M,DT,at,g0,s,5.3,9.0,10.7,BR)
    post(DT,at(-1.9,-.1),g0,g0+4.7,.1,PAINT,(.62,.63,.63),g0); post(DT,at(L-.15,-.1),g0,g0+4.7,.1,PAINT,(.62,.63,.63),g0); solid(col,g); return 1
def container(g,M0,DT,g0,zb,col):
    """two dark red classroom units"""
    F=fr(1430.76,1344.67,1433.46,1354.28); q=[((x-CX-F[0][0])*F[1][0]+(y-CY-F[0][1])*F[1][1],-(x-CX-F[0][0])*F[1][1]+(y-CY-F[0][1])*F[1][0]) for x,y in g.exterior.coords]; s0,s1=min(p[0] for p in q),max(p[0] for p in q); t0=min(p[1] for p in q)
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,F,10); RD=(METAL,(.30,.075,.085)); w=dict(frame=WHITE,lit=.1)
    m((-20,30,-20,30),('flat',2.85),RD,[op(s0+a,s0+a+.5,1.95,2.3,**w) for a in(.35,1.2,2.0)]+[op(s0+5.3,s0+6.9,.95,2.1,shutter=1.0,shc=(.84,.84,.82),**w)]+[op(t0+a,t0+a+1.6,.95,2.1,side='s-',**w) for a in(2,6)],roof=FLAT_D,edge=(.24,.06,.07),par=.1)
    f=face(M,at(s0,t0),at(s1,t0),g0)[0]
    for a in(0,2.75,s1-s0-.12): f(a,a+.12,0,2.9,PAINT,(.22,.05,.06),.04)
    f(s1-s0-2.1,s1-s0-2.0,0,2.85,PAINT,WHITE,.09); f(s0*0+3.9,4.2,2.3,2.5,PAINT,(.62,.60,.50),.03); block(M,at,s0+7,s0+7.9,t0+1,t0+1.5,2.95,3.6,PAINT,(.62,.63,.63),g0)
    solid(col,g); return 1
TUB=fr(2554.02,1604.65,2571.16,1612.64)
def tubbax(g,M0,DT,g0,zb,col):
    """low shop under a dark roof, white glazed front with a pale fascia at the right-hand end"""
    L=18.91; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,TUB,L); PC=(PLASTER,(.74,.71,.63)); w=dict(frame=WHITE,lit=.2)
    m((-5,20,-1,12),('t',(0,3.05),(5.7,5.95),(11.4,3.4)),PC,[op(1.4,3.4,.8,2.2,**w),op(5.2,7.2,.8,2.2,**w),op(8.6,9.6,.05,2.2,'door',color=(.72,.72,.70),light=1),op(10.8,12.8,.8,2.2,**w),op(13.9,18.6,.1,2.15,bars=4,sill=0,frame=WHITE,lit=.4)]+[op(a,a+1.5,.9,2.1,side='t+',**w) for a in(3,8,13)],roof=(TILE,(.055,.055,.065)),edge=(.75,.75,.73),ov=.35)
    block(M,at,13.7,18.9,-.55,0,2.2,2.85,PAINT,(.80,.81,.82),g0); face(M,at(13.7,-.55),at(18.9,-.55),g0)[0](.4,4.8,2.35,2.7,PAINT,(.45,.55,.68),.02); solid(col,g); return 1
LEK=fr(1372.53,1217.81,1369.99,1208.72); LKB=bk(.36,.32,.30)
def lekkerbek(g,M0,DT,g0,zb,col):
    """dark brown brick boxes in front of an older house with a tiled roof"""
    L=9.44; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,LEK,L,.9,1.6); A=dict(frame=(.16,.15,.145),lit=.2); OB=bk(.60,.42,.33); RT=dict(roof=(TILE,(.075,.075,.078)),edge=ANT)
    m((-1,5.9,-1,4.75),('flat',3.3),LKB,[op(1.6,3.35,.05,2.2,bars=1,sill=0,**A),op(4.35,5.75,1.75,2.4,**A)],roof=FLAT_D,edge=(.30,.30,.30)); m((5.9,10,-1,5.5),('flat',6.15),LKB,[op(7.65,8.9,.05,2.35,sill=0,**A),op(7.65,8.9,4.7,5.2,**A)],roof=FLAT_D,edge=(.30,.30,.30))
    m((.5,10,4.75,14.2),('s',(.6,5.2),(5.0,9.4),(9.5,5.7)),OB,[op(2.5,4.6,3.75,4.75,bars=2,frame=WHITE)],**RT); m((-1,.5,4.75,14.2),('flat',3.3),OB,roof=FLAT_D); m((-5,10,14.2,30),('flat',2.9),OB,roof=FLAT_D)
    R(1.75,3.2,.1,2.15,PAINT,(.55,.62,.58),-.08); R(7.3,7.45,1.6,1.85,PAINT,STEEL,.08); terrace(M,DT,at,g0,col); solid(col,g); return 1
def terrace(M,DT,at,g0,col):
    WL=bk(.46,.42,.39); BS=(STONE,(.10,.105,.11))
    for a,c,t in((-.5,5.6,-6.8),(8.9,17.5,-6.6)): p=rect(at,a,c,t,t+.32); y=ground(*at((a+c)/2,t)); prism(M,DT,p,y-.2,y+.88,*WL,g0); prism(M,DT,p.buffer(.05,join_style=2),y+.88,y+.96,*BS,g0,under=True); solid(col,p)
    p=rect(at,.4,2.5,-5.2,-3.6); y=ground(*at(1.4,-4.4)); prism(M,DT,p,y-.2,y+.5,*BS,g0,(PAINT,(.05,.05,.03))); solid(col,p)
    p=rect(at,14.6,16.6,-5.3,-3.7); y=ground(*at(15.6,-4.5)); prism(M,DT,p,y-.2,y+.5,*BS,g0,(PAINT,(.05,.05,.03))); solid(col,p)
    for t0,h in((-6.75,.14),(-6.35,.28)): y=ground(*at(7.2,t0)); prism(M,M,rect(at,5.65,8.85,t0,-5.95),y-.2,y+h,STONE,(.40,.40,.39),g0)
    for s in(10.6,12.4): table(M,DT,at,s,-4.2,g0,(.075,.065,.06))
    y=ground(*at(13.6,-5.7)); prism(M,M,rect(at,13.1,14.1,-6.1,-5.4),y-.1,y+.55,*WL,g0); y=ground(*at(17.9,-6.4)); prism(M,DT,rect(at,17.6,18.15,-6.65,-6.1),y-.2,y+1.45,*WL,g0,BS); solid(col,rect(at,17.6,18.15,-6.65,-6.1))
    for s in(18.5,19.15): y=ground(*at(s,-5.9)); prism(M,M,rect(at,s-.28,s+.28,-6.2,-5.6),y+.05,y+1.05,PAINT,(.05,.055,.06),g0); solid(col,[at(s-.28,-6.2),at(s+.28,-6.2)])
def lekkerbek_r(g,M0,DT,g0,zb,col):
    M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,LEK,9.44,.9,1.6); A=dict(frame=(.16,.15,.145),lit=.2)
    m((9,18.5,-1,17.5),('flat',6.15),LKB,[op(11.0,13.4,4.45,5.35,bars=1,**A),op(11.0,11.85,.05,2.4,sill=0,**A),op(12.45,12.75,.05,2.4,sill=0,**A),op(13.1,13.4,.05,2.4,sill=0,**A),op(17.35,17.85,.3,5.7,sill=0,frame=(.16,.15,.145),lit=.1,depth=.5),op(15,16.8,4.45,5.35,**A),op(15.2,16.8,.6,2.4,bars=1,sill=0,**A)],roof=FLAT_D,edge=(.30,.30,.30)); R(9.75,9.86,.0,6.1,PAINT,(.10,.10,.10),.03); solid(col,g); return 1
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
def gv19_x(M,DT,at,g0,R,Q,col):
    block(M,at,-6.9,-.25,-.75,0,2.75,3.35,TILE,(.13,.085,.065),g0); [R(-6.0+i*1.55,-4.6+i*1.55,.55,2.3,PAINT,(.52,.50,.45),-.05) for i in range(3)]
    for z in(3.6,4.0,4.4): R(-5.0,-2.2,z,z+.04,PAINT,(.04,.04,.045),.5)
    [R(-5.0+i*.2,-4.98+i*.2,3.5,4.4,PAINT,(.04,.04,.045),.5) for i in range(15)]
gv19=plain(BAG,9.91,[('m',(-9,1.3,-1,11),('s',(-7.2,5.9),(-3.6,9.0),(.1,5.9)),(PLASTER,(.80,.80,.77)),[op(-4.8,-2.4,3.45,5.4,bars=1,sill=0,**wf),op(-6.1,-1.4,.45,2.45,bars=2,sill=0,**wf),op(-1.25,-.35,.05,2.3,'door',color=(.70,.70,.68))],dict(roof=(TILE,(.13,.085,.065)),edge=(.70,.70,.68),ov=.25)),('m',(-9,1.3,11,24),('flat',5.95),(PLASTER,(.80,.80,.77)),[],{}),('m',(-9,3,24,50),('flat',2.95),(PLASTER,(.70,.70,.67)),[],{})],gv19_x)
def gv23_x(M,DT,at,g0,R,Q,col):
    for z in(2.62,3.35,5.45): R(9.92,17.88,z,z+.14,STONE,(.60,.57,.50),.03)
    R(9.92,17.88,-.2,.5,STONE,(.33,.32,.31),.03); chim(M,DT,at,g0,10.5,3.4,9.0,10.4,bk(.55,.36,.26))
gv23=plain(BAG,9.91,[('m',(9.8,18,-1,7.6),('t',(0,5.95),(3.5,9.3),(7.5,5.7)),bk(.60,.40,.28),[op(a,a+1.25,3.6,5.1,bars=1,rails=(.5,1.0),lint=(STONE,(.62,.59,.52)),**wf) for a in(10.6,13.2,15.8)]+[op(a,a+1.35,.85,2.4,bars=1,rails=(.5,1.0),lint=(STONE,(.62,.59,.52)),**wf) for a in(10.6,15.7)]+[op(13.3,14.3,.05,2.5,'door',color=(.70,.70,.67),light=1)],dict(roof=BLT,edge=WHT)),('m',(9.8,18,7.6,15),('flat',4.2),bk(.60,.40,.28),[],{}),('m',(9.8,18,15,21),('flat',3.0),bk(.60,.40,.28),[],{})],gv23_x)
VB=bk(.62,.53,.42)
def gv22_x(M,DT,at,g0,R,Q,col):
    A=[(17.0,6.45),(17.0,4.9),(22.3,4.9),(22.3,6.45)]; block(M,at,17.0,22.3,4.9,6.5,2.75,3.0,PLASTER,(.78,.77,.72),g0)
    for a,c in zip(A,A[1:]):
        p,q=at(*a),at(*c); n=round(math.dist(p,q)/.28); bar(M,p,q,g0+3.75,g0+3.75,.16,.12,PLASTER,(.80,.79,.74),g0); [post(M,(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n),g0+3.0,g0+3.78,.11,PLASTER,(.80,.79,.74),g0) for i in range(n+1)]
    for s in(17.15,22.15): post(M,at(s,5.05),g0-.2,g0+2.8,.24,PLASTER,(.80,.79,.74),g0)
    f=face(M,at(0,8.3),at(1,8.3),g0)[0]; blinds(f,[(24.7,26.7,3.7,5.0),(24.7,26.7,1.0,2.4)],WHT)
gv22=plain(CRE,5.65,[('m',(16.5,30,6,17.2),('t',(6.4,5.9),(12.4,10.2),(17.2,6.4)),VB,[op(18.2,19.3,3.2,5.2,sill=0,**wf),op(20.2,21.3,3.2,5.2,sill=0,**wf),op(18.6,20.8,.05,2.4,'door',color=(.72,.72,.70)),op(24.7,26.7,3.7,5.0,bars=1,**wf),op(24.7,26.7,1.0,2.4,bars=1,**wf)],dict(roof=BLT,edge=WHT)),('m',(11,16.5,6,23.9),('flat',5.9),VB,[op(12.9,15.3,.05,2.3,'garage',color=(.74,.74,.72)),op(13.2,15,3.7,5.0,bars=1,**wf)],{}),('m',(16.5,22.3,17.2,22),('flat',6.0),VB,[],{}),('m',(22.3,31,17.2,27),('flat',3.5),VB,[],{}),('m',(11,22.3,22,43),('flat',3.4),VB,[],{})],gv22_x)
gv18=plain(CRE,5.65,[('m',(-12,0,-2,8.6),('t',(0,6.2),(4.6,9.0),(8.6,5.9)),bk(.62,.38,.28),[op(a,a+1.2,3.6,5.0,bars=1,**wf) for a in(-8.6,-6.2,-3.4)]+[op(-8.6,-6.6,.8,2.35,bars=1,**wf),op(-5.4,-4.4,.05,2.4,'door',color=(.30,.16,.10),light=1),op(-3.5,-2.1,.8,2.35,**wf)],dict(roof=(TILE,(.10,.08,.07)),edge=WHT)),('m',(-12,0,8.6,30),('flat',3.0),bk(.62,.38,.28),[],{})])
nr108=plain(MAR,8.86,[('m',(13.3,18.4,-1,8.8),('t',(0,5.4),(4.1,8.9),(8.8,4.2)),bk(.48,.33,.27),[op(14.2,15.2,3.4,4.7,**WSH),op(16.4,17.4,3.4,4.7,**wf),op(14.0,15.9,.8,2.35,**WSH),op(16.7,17.6,.05,2.35,'door',color=(.62,.62,.60),light=1)],dict(roof=BLT,edge=WHT)),('m',(13.3,18.4,8.8,20),('flat',2.9),bk(.48,.33,.27),[],{})])
def nr110_x(M,DT,at,g0,R,Q,col):
    for z in(.72,2.75,3.3,5.75): R(18.45,24,z,z+.13,PLASTER,(.80,.79,.75),.03)
    for a,c,z in((19.0,20.1,2.45),(22.0,23.2,2.45),(19.0,20.1,5.1),(20.9,22.0,5.1),(22.6,23.6,5.1)):
        for u in(a-.2,c): R(u,u+.2,z-.35,z-.05,PLASTER,(.82,.81,.77),.05)
        R((a+c)/2-.12,(a+c)/2+.12,z+.02,z+.32,PLASTER,(.82,.81,.77),.05)
    blinds(R,[(19.0,20.1,.95,2.3),(22.0,23.2,.95,2.3)],WHT,.36)
bf=dict(frame=(.04,.04,.045),lit=.1,arch=1,rise=.16)
nr110=plain(MAR,8.86,[('m',(18.4,24.3,-1,8.4),('t',(0,6.4),(4.0,9.8),(8.4,6.1)),bk(.66,.42,.28),[op(19.0,20.1,.95,2.45,**bf),op(22.0,23.2,.95,2.45,**bf),op(20.6,21.5,.05,2.5,'door',color=(.035,.035,.04),light=1),op(19.0,20.1,3.65,5.1,**bf),op(20.9,22.0,3.65,5.1,**bf),op(22.6,23.6,3.65,5.1,**bf)],dict(roof=BLT,edge=(.05,.05,.055))),('m',(18.4,30,8.4,20),('flat',2.9),bk(.66,.42,.28),[],{}),('m',(24.3,30,-1,8.4),('flat',2.9),bk(.66,.42,.28),[],{})],nr110_x)
WR=(PLASTER,(.80,.80,.77))
def gvl_x(M,DT,at,g0,R,Q,col):
    f=face(M,at(-2.5,17.8),at(-1.35,5.4),g0)[0]; blinds(f,[(1.6,2.7,3.6,4.9),(5.4,6.5,3.6,4.9),(8.6,9.7,3.6,4.9),(1.6,2.7,.9,2.3),(8.6,9.7,.9,2.3)],(.10,.16,.12))
gvl=plain(NAC,18.55,[('m',(-4,4.9,5.3,14.6),('s',(-2.4,5.7),(2.0,7.6),(4.9,5.9)),WR,[op(z,z+1.1,h,h+1.35,side='s-',**wf) for z in(6.4,9.6,12.3) for h in(3.6,.95)],dict(roof=BLT,edge=WHT)),('m',(4.9,13,5.3,14.6),('flat',5.8),WR,[],{}),('m',(-4,13,14.6,19),('flat',3.2),WR,[],{})])
cot_r=plain(COT,9.53,[('m',(9.4,15.3,-1,9.2),('t',(0,6.2),(4.6,9.7),(9.2,6.2)),(PLASTER,(.55,.545,.52)),[op(10.2,11.4,3.6,4.95,**wf),op(13.0,14.3,3.6,4.95,**wf),op(10.1,11.2,.05,2.35,'door',color=(.60,.60,.58),light=1),op(12.2,14.5,.8,2.35,bars=1,**wf)],dict(roof=BLT,edge=(.10,.10,.105))),('m',(9.4,15.3,9.2,16),('flat',3.3),(PLASTER,(.55,.545,.52)),[],{})])
G14=fr(1722.6,1096.5,1727.0,1109.0); GB=bk(.52,.40,.32)
def gv14_x(M,DT,at,g0,R,Q,col): R(1.8,10.6,2.85,2.98,PAINT,WHT,.05); chim(M,DT,at,g0,3.0,4.6,9,10.4,GB)
gv14=plain(G14,13.25,[('m',(1,11,-1,8.8),('t',(0,5.95),(4.8,9.2),(8.8,5.4)),GB,[op(a,a+2.1,3.9,5.3,**WSH) for a in(2.5,5.3,8.1)]+[op(a,a+2.1,.1,2.5,bars=1,sill=0,frame=ANT,lit=.2) for a in(2.5,5.3,8.1)],dict(roof=(TILE,(.10,.105,.075)),edge=WHT)),('m',(0,11,8.8,13),('flat',3.8),GB,[],{}),('m',(0,11,13,30),('flat',2.9),GB,[],{})],gv14_x)
gv16=plain(G14,13.25,[('m',(-10,-1.3,-1,8.6),('t',(0,5.95),(4.4,9.6),(8.6,5.6)),GB,[op(a,c,3.9,5.2,**WSH) for a,c in((-8.3,-6.9),(-6.2,-5.3),(-4.6,-2.7))]+[op(-8.6,-6.7,.85,2.35,bars=1,**wf),op(-6.2,-5.4,.05,2.35,'door',color=(.16,.085,.05)),op(-5.0,-1.9,.05,2.35,'garage',color=(.14,.08,.05))],dict(roof=(TILE,(.30,.12,.075)),edge=WHT)),('m',(-11,-4.5,8.6,16),('flat',5.5),GB,[],{}),('m',(-4.5,0,8.6,30),('flat',2.9),GB,[],{}),('m',(-11,-4.5,16,30),('flat',2.9),GB,[],{})])
LAN=fr(1707.7,1095.0,1705.0,1089.0); GY=(PLASTER,(.33,.33,.33))
def lane_x(M,DT,at,g0,R,Q,col):
    block(M,at,-.25,6.4,-.7,.05,3.0,5.9,PLASTER,(.62,.62,.60),g0); f=face(M,at(-.25,-.7),at(6.4,-.7),g0)[0]; f(.35,6.2,4.0,5.6,PAINT,WHT,.02); f(.5,3.1,4.12,5.5,GLASS,(.3,.4,.2),.04); f(3.3,6.05,4.12,5.5,GLASS,(.3,.4,.6),.04)
    f=face(M,at(-.25,.05),at(-.25,-.7),g0)[0]; f(.08,.70,4.1,5.5,GLASS,(.3,.4,.2),.03)
lane_house=plain(LAN,6.58,[('m',(-3,8,-1,9),('t',(0,8.5),(5,9.9),(9,6.1)),(PLASTER,(.82,.82,.80)),[op(.5,6.0,.5,2.6,bars=3,sill=0,frame=ANT,lit=.3),op(1.2,3.0,6.6,7.9,frame=ANT,lit=.1),op(1.0,6.5,.6,2.4,side='s-',bars=2,sill=0,frame=ANT,lit=.2)],dict(roof=BLT,edge=ANT)),('m',(-3,8,9,16),('flat',3.2),(PLASTER,(.70,.70,.68)),[],{})],lane_x)
WHS=fr(1463.0,1059.9,1472.6,1057.3); RUB=(STONE,(.44,.39,.30))
def ware_x(M,DT,at,g0,R,Q,col):
    R(0,9.95,-.2,2.45,*RUB,.05); R(4.3,8.6,.05,3.1,PAINT,(.80,.80,.78),.09); [R(4.3,8.6,.3+i*.35,.32+i*.35,PAINT,(.62,.62,.60),.10) for i in range(8)]
    [R(.05+i*.33,.12+i*.33,2.5,3.45,PAINT,(.36,.37,.38),.02) for i in range(30)]
warehouse=plain(WHS,9.95,[('m',(-2,12,-1,47),('s',(0,3.6),(5.1,5.3),(10.6,3.6)),(METAL,(.46,.47,.48)),[],dict(roof=(METAL,(.38,.38,.38)),edge=(.70,.70,.69),mats={'s-':(CONCRETE,(.50,.49,.47)),'s+':(CONCRETE,(.50,.49,.47))}))],ware_x)
VIL=fr(1713.6,994.6,1728.1,986.0); TPS=(.27,.24,.21); vw=dict(frame=WHT,lit=.15,bars=1,rails=(.45,.9))
def villa_x(M,DT,at,g0,R,Q,col): blinds(R,[(1.6,2.8,3.4,4.6),(9.1,10.3,3.4,4.6),(5.2,6.6,.9,2.3),(8.4,9.8,.9,2.3)],TPS); R(0,16.8,-.2,.25,STONE,(.36,.35,.33),.03); chim(M,DT,at,g0,6.0,8.0,9.4,11,(BRICK_B,(1.1,1.08,1.02)))
villa=plain(VIL,16.86,[('m',(4.6,7.6,-1,18),('t',(0,4.9),(8.4,9.9),(17,4.9)),(BRICK_B,(1.1,1.08,1.02)),[op(5.2,6.6,.9,2.3,**vw)],dict(roof=BLT,edge=WHT)),('m',(-1,4.6,-1,18),('s',(0,4.6),(2.3,8.0),(4.6,4.6)),(BRICK_B,(1.1,1.08,1.02)),[op(1.6,2.8,3.4,4.6,**vw),op(1.7,2.7,.05,2.35,'door',color=TPS,light=1)],dict(roof=BLT,edge=WHT)),('m',(7.6,11.8,-1,18),('s',(7.6,4.6),(9.7,8.0),(11.8,4.6)),(BRICK_B,(1.1,1.08,1.02)),[op(9.1,10.3,3.4,4.6,**vw),op(8.4,9.8,.9,2.3,**vw)],dict(roof=BLT,edge=WHT)),('m',(11.8,18,-1,18),('t',(0,3.0),(8,6.6),(17,3.0)),(BRICK_B,(1.1,1.08,1.02)),[op(12.6,15.6,.05,2.45,'door',color=TPS,arch=1,rise=.5)],dict(roof=BLT,edge=WHT))],villa_x)
N49=fr(1405.8,1060.8,1418.2,1057.4); NB=bk(.54,.40,.32); PWS=(PLASTER,(.76,.74,.69))
def nr49_x(M,DT,at,g0,R,Q,col):
    for z in(.95,2.3,3.85,4.5,5.9,7.4): R(.15,12.75,z,z+.14,*PWS,.03)
    st=[(7.6,9.0),(7.6,10.1),(8.25,10.1),(8.25,11.1),(8.9,11.1),(8.9,12.1),(9.6,12.1),(9.6,13.1),(10.9,13.1),(10.9,12.1),(11.6,12.1),(11.6,11.1),(12.2,11.1),(12.2,10.1),(12.8,10.1),(12.8,9.0)]
    for d,r_ in((.12,0),(-.22,1)): fan_poly(M,[Q(*p,d) for p in st],NB,g0,r_)
    for (a,z0),(c,z1) in zip(st,st[1:]): fan(M,[Q(a,z0,.12),Q(a,z0,-.22),Q(c,z1,-.22),Q(c,z1,.12)],*NB,g0,True)
    for (a,z0),(c,z1) in zip(st,st[1:]):
        if z0==z1: R(a-.05,c+.05,z0,z0+.12,*PWS,.16); post(M,at(a+.1,-.05),g0+z0,g0+z0+.55,.12,*PWS,g0)
    R(9.7,10.8,10.2,11.6,GLASS,(.2,.4,.1),.13); R(9.55,10.95,11.6,11.8,*PWS,.15); R(9.55,10.95,10.05,10.2,*PWS,.15)
    for z in(9.6,11.0): R(7.7,12.7,z,z+.12,*PWS,.14) if z<10 else None
    prism(M,DT,rect(at,5.9,7.5,-1.1,0),g0-.2,g0+.5,STONE,(.36,.36,.36),g0); prism(M,DT,rect(at,5.9,7.5,-1.5,-1.1),g0-.2,g0+.25,STONE,(.36,.36,.36),g0)
nw=dict(frame=WHT,lit=.15,arch=1,rise=.2,bars=1,rails=(1.2,))
nr49=plain(N49,12.86,[('m',(.2,14,-2,10.6),('t',(-.6,9.2),(4.9,13.4),(10.4,9.4)),NB,[op(a,a+1.05,z,z+1.95,**nw) for a in(1.2,3.4,8.1,9.6,11.1) for z in(1.3,5.2)]+[op(6.2,7.2,.5,3.1,'door',color=(.10,.06,.04),arch=1,rise=.4,light=1),op(6.2,7.2,5.2,7.15,**nw)],dict(roof=(SLATE,SLT),edge=WHT)),('m',(-6,.2,-2,20),('flat',4.0),NB,[],{}),('m',(.2,3,10.6,20),('flat',4.0),NB,[],{})],nr49_x)
F64=fr(1771.7,1246.6,1773.1,1255.4); F66=fr(1773.1,1255.4,1773.2,1260.9); F68=fr(1777.4,1264.6,1778.1,1272.7); B64=bk(.52,.34,.28); B68=bk(.42,.27,.24)
def g64_x(M,DT,at,g0,R,Q,col):
    pt=[(.0,6.2),(.0,7.0),(.7,7.0),(1.1,8.0),(1.9,8.6),(2.7,8.0),(3.1,7.0),(3.8,7.0),(3.8,6.2)]
    for d,r_ in((.08,0),(-.2,1)): fan_poly(M,[Q(*p,d) for p in pt[::-1]],B64,g0,1-r_)
    for (a,z0),(c,z1) in zip(pt,pt[1:]): (lambda n:fan(M,[Q(a,z0,.12),Q(c,z1,.12),Q(c-n[0],z1+n[1],.12),Q(a-n[0],z0+n[1],.12)],PAINT,WHT,g0,True))((.14*(z1-z0)/math.hypot(c-a,z1-z0),.14*(c-a)/math.hypot(c-a,z1-z0)))
    R(4.3,8.5,3.1,3.35,PAINT,WHT,.05); R(4.3,8.5,5.4,5.6,PAINT,WHT,.05)
gv64=plain(F64,8.9,[('m',(-1,10,-3,8.5),('t',(0,6.3),(4,8.1),(8.5,6.3)),B64,[op(1.3,2.5,3.7,5.3,bars=1,**wf),op(4.6,8.2,3.6,5.2,bars=3,**wf),op(.8,3.0,.4,2.5,**WSH),op(4.6,5.6,.05,2.4,'door',color=WHT,light=1),op(6.0,8.2,.7,2.4,**WSH)],dict(roof=BLT,edge=WHT)),('m',(-1,12,8.5,30),('flat',4.6),B64,[],{})],g64_x)
gv66=plain(F66,5.5,[('m',(-1,6,-1,9),('t',(0,6.1),(4.4,9.6),(9,6.1)),(PLASTER,(.70,.67,.58)),[op(.6,1.9,3.7,5.2,bars=1,**wf),op(3.2,4.6,3.7,5.2,bars=1,**wf),op(.6,1.5,.05,2.35,'door',color=(.55,.53,.48),light=1),op(2.4,4.7,.8,2.3,bars=1,**wf)],dict(roof=BLT,edge=(.08,.08,.085))),('m',(-1,8,9,25),('flat',3.2),(PLASTER,(.70,.67,.58)),[],{})])
gv68=plain(F68,8.1,[('m',(-1,9.5,-2,9.5),('t',(0,6.1),(4.7,9.6),(9.5,6.1)),B68,[op(1.0,4.0,3.7,5.2,bars=2,frame=WHT,shutter=.45,shc=(.82,.82,.80)),op(5.6,7.3,3.6,5.3,bars=1,**wf),op(.7,4.6,.8,2.4,bars=3,**wf),op(6.0,6.9,.05,2.4,'door',color=(.55,.55,.53),light=1)],dict(roof=(SLATE,(.15,.15,.15)),edge=(.12,.12,.12))),('m',(-1,9.5,9.5,30),('flat',3.0),B68,[],{})])
# ---------- behind the church
SDR=fr(1707.9,1063.6,1713.6,1077.7)
def schilder(g,M0,DT,g0,zb,col):
    """painter's shop: painted blockwork, orange tiles, striped canopy, iron balconets, piers of rough stone"""
    L=15.21; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,SDR,L); BL=(CONCRETE,(.47,.45,.40)); RS=(STONE,(.40,.37,.32)); OT=(TILE,(.34,.135,.075)); A=dict(frame=(.86,.86,.84),lit=.1,bars=1); K=dict(frame=ANT,lit=.15,sill=0,bars=0)
    b((0,L,0,12.0),('t',(0,5.1),(5.4,8.0),(9.6,6.0),(12.0,5.4)),BL,[op(a,c,3.3,4.55,**A) for a,c in((1.5,3.2),(5.8,7.8),(8.8,10.3),(11.4,13.1))]+[op(1.1,4.25,.25,2.35,**K),op(5.6,8.2,.25,2.35,**K),op(9.0,9.85,.05,2.35,'door',color=(.35,.36,.36),light=1),op(10.5,13.15,.25,2.35,**K),op(13.95,14.9,.05,2.3,'door',color=(.30,.30,.29))],roof=OT,edge=(.80,.80,.78),ov=.32)
    m((-3,6,12,32),('flat',6.2),BL,roof=FLAT_D); m((6,18,12,20),('flat',2.7),BL,roof=FLAT_D); m((-3,20,32,50),('s',(-1,6.4),(3.2,7.6),(15,2.8)),BL,roof=(TILE,(.10,.085,.075)))
    for a,c in((0,1.0),(4.35,5.4),(8.3,8.9),(9.95,10.4),(13.25,13.85)):
        for j in range(5): R(a+.03*(j%2),c-.03*((j+1)%2),-.2+j*.52,.30+j*.52,*RS,.10+.03*(j%3))
    for i in range(38): u=i*L/38; R(u,u+L/38,2.42,2.78,PAINT,(.74,.73,.69) if i%2 else (.36,.38,.40),.62)
    fan(M,[Q(0,2.78,.62),Q(L,2.78,.62),Q(L,3.02,.02),Q(0,3.02,.02)],PAINT,(.62,.61,.58),g0,True); R(0,L,3.02,3.12,PAINT,(.80,.80,.78),.08)
    for a,c in((1.35,3.35),(5.6,8.0),(8.6,10.5),(11.2,13.3)):
        for z in(3.12,3.62): R(a,c,z,z+.04,PAINT,(.03,.03,.033),.24)
        [R(a+i*.12,a+i*.12+.02,3.12,3.62,PAINT,(.03,.03,.033),.24) for i in range(int((c-a)/.12)+1)]
    block(M,at,8.12,8.26,-.75,-.02,3.05,5.0,PAINT,(.70,.71,.72),g0); block(M,at,8.11,8.27,-.75,-.55,3.05,5.0,PAINT,(.05,.12,.36),g0); block(M,at,13.75,13.88,-.7,-.02,3.1,4.6,PAINT,(.70,.71,.72),g0)
    posters(R,[(1.25,4.1,.4,1.9,(.09,.10,.10)),(5.75,8.05,.4,2.2,(.70,.70,.67)),(10.65,13.0,.4,2.2,(.68,.68,.66))]); chim(M,DT,at,g0,12.5,5.4,7.6,9.0,(BRICK_R,(.45,.30,.25))); solid(col,g); return 1
# ---------- football club, dog school, stable
CLB=fr(1375.5,1502.9,1405.5,1494.4)
def clubhouse(g,M0,DT,g0,zb,col):
    L=31.2; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,CLB,L); BKP=(METAL,(.035,.037,.04)); w=dict(frame=(.03,.03,.033),sill=0,lit=.35)
    m((-3,L+3,-3,22),('flat',4.1),BKP,[op(3+i*3.2,5.8+i*3.2,.1,2.7,bars=1,**w) for i in range(6)]+[op(23.4,24.5,.05,2.4,'door',color=(.30,.03,.035)),op(26,28,1.2,2.3,**w)]+[op(5,7,1.2,2.3,side='s-',**w)],roof=FLAT_D,edge=(.03,.03,.033),par=.2)
    b((1.5,24,.4,9),('flat',6.7),BKP,[op(1.9+i*3.1,4.8+i*3.1,4.55,6.35,bars=1,**w) for i in range(7)]+[op(1.2+i*2.6,3.4+i*2.6,4.55,6.35,side='s-',**w) for i in range(3)],low=4.1,roof=FLAT_D,edge=(.03,.03,.033),par=.05); block(M,at,.7,24.8,-1.0,9.4,6.7,6.95,PAINT,(.04,.04,.045),g0)          # glazed upper room under a wide flat roof
    R(0,L,2.95,3.25,PAINT,(.50,.03,.04),.05); block(M,at,2.5,22.5,-3.2,0,2.95,3.2,PAINT,(.05,.05,.055),g0); [post(M,at(2.7+i*4.9,-3.05),g0-.2,g0+3.0,.12,PAINT,(.05,.05,.055),g0) for i in range(5)]; solid(col,g); return 1
CAB=fr(1319.4,1440.9,1325.7,1465.3)
def cabins(g,M0,DT,g0,zb,col):
    L=25.2; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,CAB,L); w=dict(frame=(.52,.04,.04),lit=.1,sill=0)
    m((-3,L+3,-3,14),('flat',2.85),(METAL,(.80,.80,.77)),[op(a,a+.9,1.35,2.05,**w) for a in(1.5,4.0,10.4,14.3,16.6,18.9)]+[op(21.7,22.7,.05,2.15,'door',color=(.50,.04,.04))]+[op(a,a+.9,1.35,2.05,side='t+',**w) for a in(3,8,13,18)],roof=FLAT_D,edge=(.70,.70,.68),par=.05); [(prism(M,M,rect(at,s,s+1.2,-1.5,-.6),ground(*at(s,-1))+.05,ground(*at(s,-1))+1.2,PAINT,(.05,.055,.06),g0),solid(col,rect(at,s,s+1.2,-1.5,-.6))) for s in(23.2,24.6)]
    [R(i*2.52-.02,i*2.52+.02,0,2.8,PAINT,(.62,.62,.60),.02) for i in range(1,10)]; solid(col,g); return 1
DOG=fr(1559.4,1656.8,1564.6,1667.6)
def dogs(g,M0,DT,g0,zb,col):
    L=11.99; M,at,m,b,R,Q=kit(g,M0,DT,g0,zb,DOG,L); w=dict(frame=WHT,sill=0,lit=.35)
    m((-3,L,-9,20),('t',(0,3.2),(13.6,2.65)),(METAL,(.80,.80,.78)),[op(.5+i*1.55,1.95+i*1.55,1.05,2.4,bars=0,**w) for i in range(5)]+[op(8.6,9.5,.05,2.15,'door',color=(.06,.062,.068)),op(10.4,11.3,.05,2.15,'door',color=(.06,.062,.068))]+[op(1+i*2,2.7+i*2,.95,2.3,side='s-',bars=0,**w) for i in range(4)],roof=(METAL,(.42,.43,.43)),edge=(.80,.80,.78),ov=.15)
    for i in range(int(L/.3)): R(i*.3,i*.3+.10,.1,1.0,PAINT,(.66,.66,.64),.012)
    VD=(WOOD,(.12,.085,.06)); s0,s1,t0,t1=L-.05,16.2,-4.55,9.15                         # veranda along the south side, open to the field
    fan(M,[P3(*at(s,t),g0+z) for s,t,z in((s0,t0-.2,2.85),(s1+.3,t0-.2,2.3),(s1+.3,t1+.2,2.3),(s0,t1+.2,2.85))],METAL,(.12,.12,.125),g0,True); bar(M,at(s1,t0),at(s1,t1),g0+2.12,g0+2.12,.10,.16,*VD,g0); [bar(M,at(s0,t),at(s1,t),g0+2.65,g0+2.12,.10,.16,*VD,g0) for t in(t0,t1)]
    for t in(t0,-1.8,1.0,3.7,6.4,t1): post(M,at(s1,t),g0-.2,g0+2.15,.13,*VD,g0)
    post(M,at(s0+.1,t0),g0-.2,g0+2.7,.13,*VD,g0); prism(M,M,rect(at,s0,s1,t0,t1),zb,g0+.06,WOOD,(.20,.15,.11),g0); bar(M,at(s1,1.0),at(s1,t1),g0+.0,g0+.0,.05,1.0,*VD,g0); W=face(M,at(L,0),at(L,t1),g0)[0]; W(1.0,2.0,.05,2.15,PAINT,(.05,.052,.058),.04); W(3.0,6.5,.95,2.2,GLASS,(.3,.4,.3),.04)
    post(M,at(3.0,3.0),g0+2.9,g0+4.3,.16,PAINT,(.62,.63,.64),g0); solid(col,g); return 1
STB=fr(1655.6,1647.9,1662.6,1645.1)
stable=plain(STB,7.54,[('m',(-3,10,-3,9),('t',(0,2.7),(6,2.2)),(WOOD,(.085,.06,.045)),[op(.6,2.6,.05,2.1,'door',color=(.05,.035,.03)),op(4.4,6.4,.05,2.1,'door',color=(.05,.035,.03))],dict(roof=(METAL,(.20,.20,.20)),edge=(.08,.06,.05)))])

BUILD={2250606:church_hub,2252612:bnp,2249327:boek,6201480:gate_house,2249132:oud,2249287:istanbul,2252520:croque,5736595:croque_l,2253735:crelan,2253739:crelan_r,2252593:optiek,2252597:juwelier,2253693:baguetje,2253769:jwk,
 5281700:heuvelhof,2253621:beertjes,2253790:marleen,5281998:zinc_house,2253778:nacht,2249211:gezel,6653817:apotheek,5281566:dokter,7196435:kleuter,2252550:zaal,5281687:cote,5280941:amethist,2252491:gemeente,2252489:gemeente_l,
 2253398:school,6199983:container,7805142:tubbax,7762594:lekkerbek,7762630:lekkerbek_r,
 2253666:gv19,2253694:gv23,2253747:gv22,2253730:gv18,2253795:nr108,2253798:nr110,2253776:gvl,2253661:cot_r,2253717:gv14,2253710:gv16,2253667:lane_house,5736549:warehouse,5854868:villa,2252500:nr49,2253782:gv64,2253784:gv66,5736345:gv68,
 2249368:schilder,7386828:clubhouse,2253304:cabins,2253513:dogs,5282190:stable}

# ================= standing free: M,DT mesh near and detail, col colliders; frames as above, y = height of the ground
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
CHP=fr(1124.7,713.1,1126.9,712.75)
def chapel(M,DT,col):
    """roadside chapel: red brick with dark side panels, white niche and arch, brown door with bars, black tiles and a cross"""
    M0,M=M,Fine(M,1.2,1.7); at=frame(*CHP); L=2.23; g0=ground(*at(1.1,0)); R,Q,N=face(M,at(0,0),at(L,0),g0); BR=bk(.58,.36,.28); WP=(PLASTER,(.80,.79,.75)); c=L/2
    mass(None,M,DT,g0,g0-.3,CHP,(0,L,0,2.3),('s',(0,2.62),(c,4.0),(L,2.62)),BR,[op(c-.48,c+.48,.12,2.25,'door',color=(.115,.06,.035),arch=1,rise=.48,depth=.22)],roof=(TILE,(.035,.036,.04)),ov=.16,edge=(.035,.036,.04))
    for a,b in((.02,.32),(L-.32,L-.02)): R(a,b,.5,2.35,BRICK_D,(.45,.45,.47),.03); R(a-.04,b+.05,-.2,.5,CONCRETE,(.42,.41,.39),.07)
    [fan(M,[Q(*p,.05) for p in(f(i,0),f(i+1,0),f(i+1,.13),f(i,.13))][::-1],*WP,g0,True) for f in [lambda i,q:(c-(.52+q)*math.cos(math.pi*i/12),1.77+(.50+q)*math.sin(math.pi*i/12))] for i in range(12)]
    ar=lambda w,z0,z1,d:[Q(c-w,z0,d),Q(c+w,z0,d)]+[Q(c+w*math.cos(math.pi*i/8),z1-w+w*math.sin(math.pi*i/8),d) for i in range(9)]
    fan(M,ar(.23,2.72,3.42,.04),*WP,g0); fan(M,ar(.15,2.80,3.34,.05),PLASTER,(.55,.55,.55),g0); fan(M,ar(.06,2.86,3.2,.06),PLASTER,(.85,.85,.83),g0); R(0,L,2.42,2.52,*WP,.04)
    R(c-.42,c+.42,1.18,1.78,PAINT,(.012,.012,.014),-.19); [R(c-.40+i*.1,c-.375+i*.1,1.18,1.80,PAINT,(.10,.10,.10),-.17) for i in range(9)]
    p=at(c,.0); post(M,p,g0+4.0,g0+4.75,.05,PAINT,(.03,.03,.033),g0); bar(M,at(c-.2,0),at(c+.2,0),g0+4.45,g0+4.45,.05,.05,PAINT,(.03,.03,.033),g0)
    paving(M0,at,-1.2,L+2.2,-2.6,0,GRAVEL,(.24,.24,.245),g0,.03); pot(M,at,c+.05,-.35,.16,.3,(.7,.7,.68),g0); bush(DT,at,c+.05,-.35,.28,.2,.3,(.06,.14,.04),g0,3); solid(col,rect(at,0,L,0,2.3))
SHR=fr(1865.2,1213.9,1867.4,1214.5)
def shrine(M,DT,col):
    """grotto of boulders with a white figure, pebbles round its foot, two benches on a round floor of clinkers"""
    at=lambda s,t:W2(1866.4+.5*s-.866*t,1214.3-(.866*s+.5*t))                       # the niche looks north-east, to the street
    g0=ground(*at(0,0)); it=[]
    for z in range(8):
        for v in(-.42,.42): it+=[(.05,v*(1.1-.02*z),.12+z*.2,.36),(-.32,v*.95,.12+z*.2,.36)]
        it+=[(-.5,0,.12+z*.2,.42),(-.45,.25,.12+z*.2,.36),(-.45,-.25,.12+z*.2,.36)]
    it+=[(.0,v,1.72+.16*(1-abs(v)/.5),.34) for v in(-.45,-.2,0,.2,.45)]+[(-.35,v,1.75+.2*(1-abs(v)/.5),.38) for v in(-.4,0,.4)]+[(-.15,0,2.0,.30)]
    crumbs(M,at,it,STONE,g0,4); y=g0; post(M,at(-.12,0),y+.55,y+1.25,.17,PLASTER,(.80,.80,.78),g0); post(M,at(-.12,0),y+1.25,y+1.42,.12,PLASTER,(.78,.70,.62),g0); prism(M,DT,rect(at,-.4,.1,-.3,.3),y,y+.55,STONE,(.33,.29,.24),g0)
    for i in range(16): a=i*math.pi/8; [M.quad(*[(lambda p:P3(*p,ground(*p)+z))(at(r*math.cos(b),r*math.sin(b))) for r,b in((r0,a),(r1,a),(r1,a+math.pi/8),(r0,a+math.pi/8))],GRAVEL,t,g0) for r0,r1,z,t in((.4,1.0,.05,(.55,.55,.53)),)]
    for v,h,c in((-.22,.16,(.55,.05,.04)),(.22,.20,(.80,.79,.74)),(.1,.13,(.55,.05,.04))): post(M,at(.03,v),y+.55,y+.55+h,.07,PAINT,c,g0)
    for v in(-.6,.6): pot(M,at,.62,v,.15,.26,(.35,.14,.08),g0); bush(DT,at,.62,v,.22,.18,.28,(.42,.08,.12) if v<0 else (.08,.16,.04),g0,int(v*10)+9)
    solid(col,rect(at,-.75,.35,-.65,.65))
    for a,b,lay in(((1864.6,1219.7),(1872.2,1219.7),LOUVRE),((1863.0,1212.6),(1863.0,1219.0),WOOD)):          # board fences behind the hedge
        A,B=W2(*a),W2(*b); y=ground(*A); bar(M,A,B,y-.05,ground(*B)-.05,.05,1.7,WOOD,(.25,.18,.125),g0); f=face(M,A,B,y)[0]; n=math.dist(A,B)
        for o in(.04,-.075): [f(i*.2,i*.2+.03,0,1.62,PAINT,(.07,.05,.035),o) for i in range(int(n/.2))] if lay==LOUVRE else [f(0,n,.18*i,.18*i+.02,PAINT,(.07,.05,.035),o) for i in range(1,9)]
        solid(col,[A,B])
MOR=fr(1714.7,1043.2,1716.2,1043.0)
def morrow(M,DT,col):
    """memorial: pale stone slab with a slightly peaked top on a low foot, white pebbles and flowers"""
    at=frame(*MOR); L=1.5; g0=ground(*at(.7,0)); prism(M,DT,rect(at,.25,1.25,-.1,.1),g0-.1,g0+1.95,STONE,(.58,.565,.53),g0); [fan(M,[P3(*at(s,t),g0+z) for s,z in((.25,1.95),(1.25,1.95),(.75,2.12))],STONE,(.58,.565,.53),g0,True) for t in(-.1,.1)]; [fan(M,[P3(*at(s,t),g0+z) for s,t,z in((a,-.1,1.95),(a,.1,1.95),(.75,.1,2.12),(.75,-.1,2.12))],STONE,(.58,.565,.53),g0,True) for a in(.25,1.25)]; prism(M,M,rect(at,.05,1.45,-.95,-.35),g0-.1,g0+.05,GRAVEL,(.74,.74,.72),g0); prism(M,DT,rect(at,.05,1.45,-.35,.3),g0-.1,g0+.16,STONE,(.40,.40,.39),g0); [pot(M,at,s,-.55,.14,.28,(.35,.14,.08),g0) for s in(.3,1.2)]; [bush(DT,at,s,-.55,.24,.17,.25,(.40,.05,.06),g0,int(s*9)) for s in(.3,1.2)]; solid(col,rect(at,.05,1.45,-.35,.3))
def signpost(M,p,h,pc,items,g0,w=.09):
    """post with blank coloured plates (width, height, z, tint, direction)"""
    y=ground(*p); post(M,p,y-.1,y+h,w,PAINT,pc,g0)
    for bw,bh,z,t,(a,b) in items: q=lambda k,o=0:(p[0]+a*k-b*o,p[1]+b*k+a*o); bar(M,q(-bw/2,.07),q(bw/2,.07),y+z,y+z,.03,bh,PAINT,t,g0)
def around_church(M,DT,col):
    """south side: planted beds with round palisade kerbs, violet lamp post, blue parking sign on an orange post"""
    g0=ground(*W2(1712,1050)); BLU=(.03,.16,.52)
    for F,L,D in((fr(1706.3,1053.0,1711.9,1052.3),5.6,3.4),(fr(1716.9,1050.9,1718.6,1050.6),1.7,4.6)):
        at=frame(*F)
        for a,b in(((0,0),(L,0)),((L,0),(L,D)),((L,D),(0,D)),((0,D),(0,0))):
            n=round(math.dist(a,b)/.2)
            for i in range(n): p=at(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n); y=ground(*p); post(M,p,y-.1,y+.22+.03*(i%2),.17,WOOD,(.30,.25,.19),g0)
        hedgebox(M,DT,at,.25,L-.25,.25,D-.25,.52 if L>3 else 1.25,(.105,.13,.085) if L>3 else (.07,.14,.04),g0,7); solid(col,rect(at,0,L,0,D))
    p=W2(1717.6,1050.7); y=ground(*p); VI=(.13,.085,.15)
    post(M,p,y-.1,y+6.2,.19,PAINT,VI,g0); bar(M,p,W2(1715.9,1052.6),y+6.1,y+6.5,.08,.08,PAINT,VI,g0); bar(M,W2(1716.2,1052.4),W2(1715.5,1052.9),y+6.36,y+6.5,.24,.12,PAINT,VI,g0); solid(col,[p,W2(1717.7,1050.7)])
    signpost(M,W2(1707.6,1048.4),2.75,(.62,.17,.04),[(.6,.6,2.1,BLU,(1,.1)),(.75,.22,1.8,BLU,(1,.1))],g0)
    # north side: clipped box, bench, two white cabinets, bicycle racks
    at=frame(*fr(1716.5,1021.6,1709.0,1020.8))
    WD=(WOOD,(.20,.12,.075)); y=ground(*at(2,0)); [bar(M,at(1.1,v),at(2.9,v),y+.42,y+.42,.13,.05,*WD,g0) for v in(-.18,0,.18)]; bar(M,at(1.1,.27),at(2.9,.27),y+.72,y+.72,.05,.2,*WD,g0); [post(M,at(s,.1),y,y+.8,.08,PAINT,ANT,g0) for s in(1.3,2.7)]; solid(col,[at(1.1,0),at(2.9,0)])
    at=frame(*CHF); GY=(.40,.41,.41)                                  # in the frame of the church: along the north wall
    for s in(20.35,21.45): p=rect(at,s,s+.95,10.62,11.05); y=ground(*at(s,10.8)); prism(M,M,p,y-.1,y+1.35,PAINT,(.76,.76,.74),g0); solid(col,p)
    hedgebox(M,DT,at,8.0,19.8,11.25,11.75,.40,(.05,.11,.03),g0,12); [bush(DT,at,s,11.5,.2,.36,1.15,(.05,.12,.035),g0,20+i,cone=bool(i%2)) for i,s in enumerate((8.7,11.6,14.4,17.2,19.3))]
    for s in(9.4,10.4,11.4,12.4): hoop(M,at,s,13.2,s,13.95,.78,g0,GY)
    solid(col,rect(at,9.35,12.45,13.2,13.95)); [grate(M,at,s,14.6,g0,.6) for s in(7.0,15.0)]
    P0,P1=W2(1691.7,1030.15),W2(1691.7,1031.45); y=ground(*P0)                                   # three blue signs and an orange plate on two posts before the west front
    for p in(P0,P1): post(M,p,y-.1,y+2.65,.07,PAINT,GY,g0)
    for z in(1.62,1.96,2.30): bar(M,W2(1691.64,1029.9),W2(1691.64,1031.7),y+z,y+z,.04,.30,PAINT,BLU,g0)
    bar(M,W2(1691.64,1030.3),W2(1691.64,1031.3),y+1.32,y+1.32,.04,.22,PAINT,(.62,.24,.03),g0); solid(col,[P0,P1])
def triangle(M,DT,col):
    """traffic island at the crossroads: green and white flags, low hedge, blue direction signs, round mirror on a violet post, chequered paving"""
    F=fr(1674.9,1032.1,1679.2,1024.2); at=frame(*F); L=9.0; g0=ground(*at(4,0)); GN=(.06,.30,.10)
    for a,c,t0,t1 in((0,8.2,.25,3.2),): hedgebox(M,DT,at,a+.3,c-.3,t0+.1,t1,.72,(.15,.105,.04),g0,9); hedgebox(M,DT,at,a+.2,c-.2,t0-.2,t0+.35,.6,(.10,.13,.035),g0,10); solid(col,rect(at,a,c,t0-.3,t1))
    n=26
    for i in range(n): prism(M,DT,rect(at,i*8.2/n,(i+.92)*8.2/n,-.2,-.02),g0-.2,g0+.17+.03*(i%2),CONCRETE,(.62,.58,.48),g0)
    for x,z in((1672.7,1032.2),(1673.2,1029.6),(1672.6,1027.5)):
        o=W2(x,z); p2=lambda s,t:(o[0]+s,o[1]+t); y=ground(*o); post(M,o,y-.1,y+7.6,.09,PAINT,(.70,.71,.70),g0)
        for i,c in enumerate((GN,WHT,WHT,GN)): a,b=.05+i*.36,.05+(i+1)*.36; fan(M,[P3(o[0]+u*.35,o[1]+u*.93,y+h) for u,h in((a,4.6-.15*a),(b,4.6-.15*b),(b,7.4-.25*b),(a,7.4-.25*a))],PAINT,c,g0,True)
        solid(col,[o,(o[0]+.1,o[1])])
    p=W2(1678.9,1029.4); y=ground(*p); VI=(.20,.07,.10); post(M,p,y-.1,y+4.6,.16,PAINT,VI,g0); solid(col,[p,(p[0]+.1,p[1])]); d=(.95,-.3); P=lambda u,z,o:P3(p[0]+d[0]*o-d[1]*u,p[1]+d[1]*o+d[0]*u,y+z)
    for r_,o,l,t in((.46,.14,PAINT,(.62,.60,.52)),(.38,.16,GLASS,(.3,.5,.2))): fan(M,[P(r_*math.cos(k*math.pi/10),2.75+r_*math.sin(k*math.pi/10),o) for k in range(20)],l,t,g0,True)
    BLU=(.03,.13,.45); signpost(M,W2(1677.6,1025.0),2.1,(.55,.56,.56),[(1.0,.26,1.55,BLU,(.35,-.94)),(1.0,.26,1.25,BLU,(.35,-.94))],g0); signpost(M,W2(1680.0,1024.3),2.5,(.55,.56,.56),[(1.25,.26,1.95,BLU,(.35,-.94)),(1.25,.26,1.66,BLU,(.35,-.94)),(1.25,.26,1.37,BLU,(.35,-.94))],g0)
    o=W2(1679.0,1025.6); q=rect(lambda s,t:(o[0]+s,o[1]+t),-.35,.35,-.25,.25); prism(M,DT,q,ground(*o)-.1,ground(*o)+.95,CONCRETE,(.55,.55,.53),g0); solid(col,q)
    for i in range(12):
        for j in range(5):
            if (i+j)%2: paving(M,at,-1.2+i*.5,-.7+i*.5,-2.9+j*.5,-2.4+j*.5,CONCRETE,(.66,.65,.61),g0,.03)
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
MAIN=[(1338.5,1519.1),(1448.7,1490.4),(1465.4,1554.6),(1355.2,1583.3)]; TRN=[(1327.3,1412.8),(1423.8,1386.0),(1439.2,1441.5),(1342.8,1468.3)]
def chalk(DT,Q,g0):
    """white lines of a football field; Q in map coordinates, first side is a long one"""
    a,b,c,d=map(np.array,Q); U=np.linalg.norm(b-a); V=np.linalg.norm(d-a); u,v=(b-a)/U,(d-a)/V; P=lambda s,t:W2(*(a+u*s+v*t)); m=2.0
    def ln(p,q):
        n=max(1,round(math.dist(p,q)/6))
        for i in range(n): x,y=[(p[0]+(q[0]-p[0])*k/n,p[1]+(q[1]-p[1])*k/n) for k in(i,i+1)]; X,Y=P(*x),P(*y); bar(DT,X,Y,ground(*X)+.02,ground(*Y)+.02,.11,.05,PAINT,(.80,.80,.78),g0)
    box=lambda s0,s1,t0,t1:[ln(*k) for k in(((s0,t0),(s1,t0)),((s1,t0),(s1,t1)),((s1,t1),(s0,t1)),((s0,t1),(s0,t0)))]
    box(m,U-m,m,V-m); ln((U/2,m),(U/2,V-m)); [box(*k) for k in((m,m+16.5,V/2-20,V/2+20),(U-m-16.5,U-m,V/2-20,V/2+20),(m,m+5.5,V/2-9.2,V/2+9.2),(U-m-5.5,U-m,V/2-9.2,V/2+9.2))]
    for i in range(24): f=lambda k:(U/2+9.15*math.cos(k*math.pi/12),V/2+9.15*math.sin(k*math.pi/12)); ln(f(i),f(i+1))
def football(M,DT,col,part):
    """K Ramsel FC: two fields with goals, black netting on tall posts, lights, boards, two containers, lattice mast; one part per map square, as a mesh reaches no further than 164 m from the middle of its square"""
    FS=[(TRN,1.6),(MAIN,3.0)][part:part+1]; g0=ground(*W2(*np.mean(FS[0][0],0))); n=lambda q:(q[0],-q[1]); BLK=(.035,.037,.04)
    for Q,ins in FS: chalk(DT,Q,g0); goals(M,DT,[n(Q[3]),n(Q[0]),n(Q[1]),n(Q[2])],ins,g0)
    hs=(.1,.8,1.5,2.2,2.9,3.6,4.3,4.95)
    if part: wires(M,DT,col,[(1332.5,1517.0),(1350.8,1588.5)],hs,5.0,5.0,PAINT,BLK,g0,.10)
    else: wires(M,DT,col,[(1428.8,1383.0),(1444.6,1440.5)],hs,5.0,5.0,PAINT,BLK,g0,.10); wires(M,DT,col,[(1321.6,1411.6),(1337.5,1469.0)],hs,5.0,5.0,PAINT,BLK,g0,.10)
    for Q,_ in FS:                                                        # rail along the long sides
        for a,b in((Q[0],Q[1]),(Q[3],Q[2])):
            c=np.mean(Q,0); o=lambda p,q=a,e=b:tuple(np.array(p)+(lambda k:k/np.linalg.norm(k)*2.2)((np.array(q)+np.array(e))/2-c)); a_,b_=o(a),o(b); wires(M,DT,col,[a_,tuple(np.array(a_)*.52+np.array(b_)*.48)],(1.0,),1.05,2.5,PAINT,(.72,.73,.72),g0,.06,.06,near=DT); wires(M,DT,col,[tuple(np.array(a_)*.48+np.array(b_)*.52),b_],(1.0,),1.05,2.5,PAINT,(.72,.73,.72),g0,.06,.06,near=DT)
    for Q,_ in FS:
        c=np.mean(Q,0)
        for i,j in((0,1),(1,0),(3,2),(2,3)): p=np.array(Q[i])*.86+np.array(Q[j])*.14; e=(np.array(Q[i])+np.array(Q[j]))/2-c; p=p+e/np.linalg.norm(e)*4.0; mast(M,DT,n(p),n(c),g0,15); q=W2(*p); solid(col,[q,(q[0]+.2,q[1])])
    if part:                                                              # white boards behind the west goal
        a,b=np.array((1340.1,1519.6)),np.array((1356.4,1581.6)); u=(b-a)/np.linalg.norm(b-a)
        for i in range(20): p,q=W2(*(a+u*(i*3.2))),W2(*(a+u*(i*3.2+3.0))); bar(M,p,q,ground(*p)+.05,ground(*q)+.05,.05,.75,PAINT,(.78,.78,.76),g0)
        solid(col,[W2(*a),W2(*b)]); return
    signpost(M,W2(1316.6,1440.0),2.5,(.62,.24,.03),[(.5,.5,1.9,(.02,.10,.42),(.25,-.97))],g0)
    F=fr(1439.6,1412.0,1435.6,1397.9); at=frame(*F)                             # blue and yellow boards at the way in from the Schoolstraat
    for i in range(7): c=(.03,.13,.50) if i%2==0 else (.68,.46,.04); bar(M,at(i*2.1,0),at(i*2.1+2.0,0),ground(*at(i*2.1,0))+.1,ground(*at(i*2.1+2,0))+.1,.05,.95,PAINT,c,g0); post(M,at(i*2.1,0),ground(*at(i*2.1,0)),ground(*at(i*2.1,0))+1.1,.08,PAINT,(.6,.6,.6),g0)
    solid(col,[at(0,0),at(14.6,0)])
    shed(M,DT,col,fr(1315.4,1424.0,1317.0,1429.9),6.05,2.44,2.6,(METAL,(.035,.12,.25)),(.025,.09,.20)); shed(M,DT,col,fr(1317.2,1430.7,1318.8,1436.6),6.05,2.44,2.6,(METAL,(.72,.72,.69)),(.62,.62,.60))
    p=W2(1392.4,1464.8); y=ground(*p); S=(.25,.33,.44); w=lambda z:1.15-.85*z/38                                                                                      # telephone mast
    C=lambda k,z:(p[0]+w(z)*math.cos(k*2*math.pi/3),p[1]+w(z)*math.sin(k*2*math.pi/3))
    for i in range(19):
        z=i*2
        for k in range(3): bar(M,C(k,z),C(k,z+2),y+z,y+z+2,.09,.09,PAINT,S,g0); bar(DT,C(k,z),C(k+1,z+2),y+z,y+z+2,.05,.05,PAINT,S,g0); bar(DT,C(k,z),C(k+1,z),y+z,y+z,.05,.05,PAINT,S,g0)
    for k in range(3):
        for z in(33.5,36.0): a=C(k+.5,z); q=(p[0]+(a[0]-p[0])*2.6,p[1]+(a[1]-p[1])*2.6); post(M,q,y+z-.9,y+z+1.0,.26,PAINT,(.70,.71,.70),g0)
    post(M,p,y+38,y+39,.06,PAINT,S,g0); solid(col,rect(lambda s,t:(p[0]+s,p[1]+t),-1.2,1.2,-1.2,1.2))
def dog_field(M,DT,col):
    """dog school: low grey wall of concrete slabs, lamps, blue barrels, black hoops, a climbing panel, a tunnel, post fence along the road"""
    g0=ground(*W2(1545,1665)); CN=(CONCRETE,(.42,.415,.40)); pts=[(1557.0,1659.6),(1538.0,1662.0)]
    n=10
    for i in range(n):
        a,b=[W2(pts[0][0]+(pts[1][0]-pts[0][0])*k/n,pts[0][1]+(pts[1][1]-pts[0][1])*k/n) for k in(i,i+1)]; y=ground(*a); y2=ground(*b); post(M,a,y-.2,y+1.12,.14,*CN,g0)
        for z in(0,.35,.70): bar(M,a,b,y+z,y2+z,.05,.33,*CN,g0)
    solid(col,[W2(*pts[0]),W2(*pts[1])])
    wires(M,DT,col,[(1556.0,1654.2),(1531.5,1657.2)],(.45,.95),1.15,3.4,CONCRETE,(.50,.49,.46),g0,.10)
    for x,z in((1553.5,1665.5),(1531.0,1668.0),(1545.0,1690.0)): p=W2(x,z); y=ground(*p); post(M,p,y-.1,y+4.6,.11,PAINT,(.05,.05,.055),g0); bar(M,(p[0]-.45,p[1]),(p[0]+.45,p[1]),y+4.55,y+4.55,.2,.14,PAINT,(.05,.05,.055),g0); solid(col,[p,(p[0]+.1,p[1])])
    for i,(x,z,c) in enumerate(((1536,1672,(.03,.15,.50)),(1541,1678,(.60,.05,.05)),(1548,1674,(.70,.70,.68)),(1552,1681,(.03,.15,.50)))):
        at=frame(*fr(x-.7,z,x+.7,z+.2*(i%3))); y=ground(*at(0,0)); [post(M,at(s,0),y,y+1.1,.07,PAINT,WHT,g0) for s in(0,1.4)]; [bar(M,at(0,0),at(1.4,0),y+h,y+h,.05,.06,PAINT,c if k%2 else WHT,g0) for k,h in enumerate((.25,.5))]
    at=frame(*fr(1543,1670.5,1547.5,1670.5)); y=ground(*at(2,0)); C=lambda s,k:(lambda a:P3(*at(s,.42*math.cos(a)),y+.42+.42*math.sin(a)))(k*math.pi/4)                                       # tunnel
    [M.quad(C(i*.5,k),C(i*.5+.5,k),C(i*.5+.5,k+1),C(i*.5,k+1),PAINT,(.03,.16,.50) if i%2 else (.04,.22,.60),g0) for i in range(9) for k in range(8)]
    W=lambda s,t:W2(1550.5+s,1663.9+.13*s-t)                              # barrels, hoops, panel, hedge with a blue gate
    for s,t in((0,0),(.8,.1),(-7.4,-1.0)): pot(M,W,s,t,.30,.9,(.02,.12,.42),g0)
    for i in range(3):
        p=W2(1541.2+i*2.0,1667.4); y=ground(*p); [bar(M,(p[0]+.45*math.cos(k*math.pi/6),p[1]),(p[0]+.45*math.cos((k+1)*math.pi/6),p[1]),y+.75+.45*math.sin(k*math.pi/6),y+.75+.45*math.sin((k+1)*math.pi/6),.05,.05,PAINT,(.03,.03,.034),g0) for k in range(12)]; post(M,p,y,y+.3,.06,PAINT,(.03,.03,.034),g0)
    at=frame(*fr(1546.6,1665.3,1548.8,1665.6)); y=ground(*at(1,0)); bar(M,at(0,0),at(2.2,0),y,y,.10,2.1,WOOD,(.11,.075,.05),g0); solid(col,[at(0,0),at(2.2,0)]); f=face(M,at(0,-.05),at(2.2,-.05),y)[0]; [f(a,c,z0,z1,PAINT,t,.03) for a,c,z0,z1,t in((0,.10,0,2.1,(.05,.32,.08)),(2.1,2.2,0,2.1,(.05,.32,.08)),(0,2.2,2.0,2.12,(.70,.55,.05)))]
    hedgebox(M,DT,W,-14.8,-13.4,-2.2,-.8,1.5,(.05,.12,.03),g0,3)
RID=[(1684.5,1692.4),(1597.5,1719.8),(1574.0,1648.0),(1660.5,1620.5)]
def horses(M,DT,col):
    g0=ground(*W2(1632,1670)); wires(M,DT,col,RID+RID[:1],(.55,1.05),1.3,4.6,WOOD,(.22,.17,.12),g0,.12,.018)
    c=np.mean(RID,0); I=lambda p,k:tuple(c+(np.array(p)-c)*k)            # grass with a sandy track along the fence, letters on the posts, a hay rack
    for a,b in zip(RID,RID[1:]+RID[:1]):
        n=max(4,round(math.dist(a,b)/3)); l=lambda p,q,i:tuple(p[k]+(q[k]-p[k])*i/n for k in(0,1)); G=lambda p:(lambda m_:P3(*m_,ground(*m_)+.05))(W2(*p))
        for i in range(n): fan(M,[G(l(I(a,.965),I(b,.965),i)),G(l(I(a,.965),I(b,.965),i+1)),G(l(I(a,.875),I(b,.875),i+1)),G(l(I(a,.875),I(b,.875),i))],GRAVEL,(.40,.30,.19),g0,True)
        for u in(.2,.5,.8): p=np.array(a)+(np.array(b)-np.array(a))*u; q=W2(*p); y=ground(*q); post(M,q,y+.85,y+1.25,.16,PAINT,(.80,.80,.78),g0)
    q=W2(c[0]+6,c[1]-8); y=ground(*q); at=lambda s,t:(q[0]+s,q[1]+t); WD=(WOOD,(.26,.18,.12))
    for s in(-1,1): [post(M,at(s,t),y-.1,y+1.9,.10,*WD,g0) for t in(-.8,.8)]
    for t in(-1,1): fan(M,[P3(*at(-1.25,t*1.1),y+1.75),P3(*at(1.25,t*1.1),y+1.75),P3(*at(1.25,0),y+2.45),P3(*at(-1.25,0),y+2.45)],*WD,g0,True); [bar(M,at(-1,t*.8),at(1,t*.8),y+h,y+h,.06,.10,*WD,g0) for h in(.45,.85,1.2)]
    prism(M,M,rect(at,-.9,.9,-.7,.7),y+.3,y+1.0,GRAVEL,(.40,.32,.15),g0,under=True); solid(col,rect(at,-1.1,1.1,-.9,.9)); p=W2(*I(RID[0],.93)); prism(M,M,rect(lambda s,t:(p[0]+s,p[1]+t),-.5,.5,-.4,.4),ground(*p)-.1,ground(*p)+.9,PAINT,(.04,.04,.045),g0)
def playground(M,DT,col):
    """playground: red slide on a wooden tower, fenced court with white lines, benches"""
    F=fr(2423.4,1791.4,2428.0,1797.1); L=7.3; at=frame(*F); g0=ground(*at(3,-8)); SA=(GRAVEL,(.60,.56,.50))      # s away from the street, court on t -24..0 = to the west
    paving(M,at,0,L,-24,0,*SA,g0,.04)
    for t in range(0,25,4): bar(DT,at(.2,-t),at(L-.2,-t),ground(*at(.2,-t))+.05,ground(*at(L-.2,-t))+.05,.08,.03,PAINT,(.80,.80,.78),g0)
    for s in(.2,L-.2): [bar(DT,at(s,-t),at(s,-t-4),ground(*at(s,-t))+.05,ground(*at(s,-t-4))+.05,.08,.03,PAINT,(.80,.80,.78),g0) for t in range(0,24,4)]
    for a,b in(((0,0),(0,-24)),((L,0),(L,-24)),((0,0),(L,0))): bar(M,at(*a),at(*b),ground(*at(*a)),ground(*at(*b)),.12,.18,WOOD,(.17,.13,.10),g0)
    for t in(-5,-12): p=[at(-.9,t-1),at(-.9,t+1)]; y=ground(*p[0]); [bar(M,at(-.9+v,t-1),at(-.9+v,t+1),y+.42,y+.42,.14,.05,WOOD,(.10,.07,.05),g0) for v in(-.17,.0,.17)]; [post(M,at(-.9,t+u),y,y+.42,.12,WOOD,(.10,.07,.05),g0) for u in(-.8,.8)]; solid(col,p)
    G=lambda s,t:(lambda p:P3(*p,ground(*p)+.045))(at(s,t))                # round gravel floor left of the court
    for j in range(3): r0,r1=j*1.8,(j+1)*1.8; [fan(M,[G(9+r*math.cos(a),7+1.25*r*math.sin(a)) for r,a in(((r1,k*math.pi/10),(r1,(k+1)*math.pi/10)) if j==0 else ((r0,k*math.pi/10),(r1,k*math.pi/10),(r1,(k+1)*math.pi/10),(r0,(k+1)*math.pi/10)))]+([G(9,7)] if j==0 else []),GRAVEL,(.33,.33,.33),g0,True) for k in range(20)]
    a3=frame(*fr(2416.0,1810.5,2419.0,1811.6)); [bar(M,a3(*p),a3(*q),ground(*a3(*p)),ground(*a3(*q)),.16,.22,WOOD,(.28,.19,.12),g0) for p,q in(((0,0),(3.2,0)),((3.2,0),(3.2,3)),((3.2,3),(0,3)),((0,3),(0,0)))]; paving(M,a3,.05,3.15,.05,2.95,GRAVEL,(.66,.58,.42),g0,.08)          # sand pit
    p=W2(2431.0,1804.5); y=ground(*p); bar(M,(p[0]-1.5,p[1]-.3),(p[0]+1.5,p[1]+.3),y+.25,y+.75,.18,.06,WOOD,(.45,.10,.06),g0); post(M,p,y,y+.5,.14,WOOD,(.22,.15,.10),g0); solid(col,[(p[0]-1.4,p[1]-.3),(p[0]+1.4,p[1]+.3)])          # seesaw
    a4=frame(*fr(2430.0,1809.0,2432.4,1810.0)); y=ground(*a4(1,0)); CL=(PAINT,(.05,.14,.45)); [post(M,a4(s,t),y-.1,y+2.0,.07,*CL,g0) for s in(0,1.2,2.4) for t in(0,1.2)]; [bar(M,a4(*p),a4(*q),y+h,y+h,.04,.04,PAINT,(.62,.45,.05),g0) for h in(.5,1.0,1.5,1.98) for p,q in(((0,0),(2.4,0)),((0,1.2),(2.4,1.2)),((0,0),(0,1.2)),((1.2,0),(1.2,1.2)),((2.4,0),(2.4,1.2)))]; solid(col,rect(a4,0,2.4,0,1.2))          # climbing frame
    o=(2425.6,1806.0); a2=frame(*fr(o[0],o[1],o[0]+1.5,o[1]+.4)); y=ground(*a2(0,0)); WD=(WOOD,(.30,.19,.11)); RED=(.58,.035,.03)
    for s in(0,1.4):
        for t in(0,1.4): post(M,a2(s,t),y-.1,y+2.5,.12,*WD,g0)
    prism(M,DT,rect(a2,-.05,1.45,-.05,1.45),y+1.4,y+1.48,*WD,g0,under=True); [bar(M,a2(*p),a2(*q),y+k,y+k,.05,.12,*WD,g0) for p,q in(((0,1.4),(1.4,1.4)),((1.4,0),(1.4,1.4)),((0,0),(1.4,0))) for k in(1.8,2.15)]
    for t in(-.15,1.55): fan(M,[P3(*a2(-.2,t),y+2.45),P3(*a2(1.6,t),y+2.45),P3(*a2(1.6,.7),y+3.05),P3(*a2(-.2,.7),y+3.05)],*WD,g0,True)
    for t in(.35,1.05): bar(M,a2(-3.1,t),a2(0,t),y+.25,y+1.42,.05,.24,PAINT,RED,g0)
    fan(M,[P3(*a2(-3.1,.35),y+.28),P3(*a2(0,.35),y+1.46),P3(*a2(0,1.05),y+1.46),P3(*a2(-3.1,1.05),y+.28)],PAINT,RED,g0,True); [bar(M,a2(1.5+.12*i,.45),a2(1.5+.12*i,.95),y+1.3-i*.3,y+1.3-i*.3,.08,.05,*WD,g0) for i in range(5)]; solid(col,rect(a2,-3.1,1.9,0,1.4))
def bosuil(M,DT,col):
    """information board of the walking route (not visible in any street view: plain wooden board)"""
    at=frame(*fr(2330.7,1629.6,2331.9,1629.6)); y=ground(*at(.6,0)); WD=(WOOD,(.24,.16,.10))
    for s in(0,1.2): post(M,at(s,0),y-.2,y+2.05,.12,*WD,y)
    bar(M,at(0,0),at(1.2,0),y+.95,y+.95,.06,.95,*WD,y); R=face(M,at(0,-.03),at(1.2,-.03),y)[0]; R(.12,1.08,1.03,1.82,PAINT,(.45,.52,.36),.01); R(.18,.62,1.1,1.75,PAINT,(.62,.62,.55),.02); prism(M,DT,rect(at,-.2,1.4,-.25,.25),y+2.05,y+2.13,*WD,y,under=True); solid(col,[at(0,0),at(1.2,0)])
def forecourts(k):
    """gravel and clinkers laid over the paved forecourts, fences"""
    def jw(M,DT,col):
        at=frame(*JW); g0=ground(*at(10,0)); paving(M,at,-.5,30.5,-16.4,0,GRAVEL,(.27,.26,.24),g0,.035); paving(M,at,12.2,15.8,-16.4,0,CONCRETE,(.36,.355,.345),g0,.05); K=(PAINT,(.03,.03,.033))
        for a,b in((-.5,11.9),(16.1,30.5)): rail(M,[(a,-16.5),(b,-16.5)],at,1.35,g0,tint=(.035,.15,.06),mids=(.12,.25,.38,.51,.64,.77,.9),col=col); bar(M,at(a,-16.5),at(b,-16.5),ground(*at(a,-16.5))-.05,ground(*at(b,-16.5))-.05,.14,.2,CONCRETE,(.45,.45,.43),g0)
        for s in(11.95,16.05): post(M,at(s,-16.5),ground(*at(s,-16.5))-.2,ground(*at(s,-16.5))+2.0,.12,*K,g0)
        y=ground(*at(14,-16.5)); [bar(M,at(12.05,-16.5),at(15.95,-16.5),y+h,y+h,.05,.06,*K,g0) for h in(.12,1.0,1.85)]; [post(DT,at(12.05+i*.3,-16.5),y+.1,y+1.9,.022 if i%13 else .06,*K,g0) for i in range(14)]; solid(col,[at(12.0,-16.5),at(16.0,-16.5)])
    def dk(M,DT,col):
        at=frame(*MIE); g0=ground(*at(5,0)); paving(M,at,-9,14.2,-11.5,0,GRAVEL,(.50,.42,.30),g0,.035); rail(M,[(-9,-12.0),(1.5,-12.0)],at,1.0,g0,col=col); rail(M,[(6.5,-12.0),(14.2,-12.0)],at,1.0,g0,col=col)
    def ap(M,DT,col):
        at=frame(*APO); g0=ground(*at(4,0)); paving(M,at,-3.9,9.2,-9.6,-.1,CONCRETE,(.52,.51,.48),g0,.035)
        for i in range(1,27): bar(DT,at(-3.9+i*.5,-9.6),at(-3.9+i*.5,-.1),ground(*at(-3.9+i*.5,-9.6))+.03,ground(*at(-3.9+i*.5,-.1))+.03,.03,.015,PAINT,(.36,.355,.34),g0)
    return dict(jw=jw,dk=dk,ap=ap)[k]
SITES={-2:((1125,714),chapel),-3:((1866,1215),shrine),-4:((1715,1043),morrow),-5:((1712,1050),around_church),-6:((1677,1028),triangle),-7:((1383,1427),lambda *a:football(*a,0)),-14:((1402,1537),lambda *a:football(*a,1)),-8:((1545,1665),dog_field),-9:((1632,1670),horses),-10:((2425,1795),playground),-11:((2331,1629),bosuil),-12:((1770,1176),forecourts('jw')),-13:((2150,742),forecourts('dk')),-15:((1733,983),forecourts('ap'))}

# ================= ground, green, parked cars around the pinned places
PAVED=[(OUD,9.75,17,-4,9),(GEM,-5,17,-9,0),(AME,-3,18,-7,0),(AME,12.1,17,0,22),(NAC,-6,13,-6,0),(HEU,-6,18,-9,0),(JW,-1,31,-16.6,0),(MIE,-9.5,15,-11.7,0),(LEK,-2,19,-12,0),(GEZ,-2,15,-7.5,0),(COT,-1,10,-6,0),(APO,-4,9.5,-10.6,0),(CROQ,-8,10,-6,0),(TRO,-1,15.5,-8,0),(BAG,-7,18,-4,0),(CHP,-1.2,4.4,-2.6,0),(fr(1865,1217.5,1871.3,1217.5),0,6.3,0,5.6),(fr(1703.0,1054.0,1719.0,1052.0),0,16,0,6)]
NOCAR=[(BNP,5,-5,9),(BOEK,-2,-5,9),(OUD,6,-5,9),(CROQ,2,-6,9),(OPT,5,-7,13),(JW,15,-6,17),(MIE,4,-5,11),(GEZ,6,-6,10),(APO,4,-6,10),(HEU,8,-7,12),(NAC,3,-5,8),(AME,6,-6,9),(GEM,7,-7,11),(LEK,8,-7,12),(SDR,7,-5,9),(IST,8,-5,9),(CRE,6,-5,9),(BAG,5,-5,9),(MAR,5,-5,8),(F66,3,-5,9),(COT,5,-5,8),(KLE,2,-5,9),(TRO,7,-6,9),(fr(1674.9,1032.1,1679.2,1024.2),4,0,11),(fr(1711,1050,1716,1050),2.5,0,8)]
def _green():
    P=lambda F,s,t,r_:(*pos(F,s,t),r_)
    hedges=[(1127.8,711.6,1134.5,713.6,2.6,1.0),(1123.0,711.4,1106.0,702.4,2.1,1.0),(2427.0,1786.6,2416.8,1791.4,1.0,1.1),(1872.0,1212.0,1872.4,1216.2,.95,.5),(1872.4,1216.2,1870.0,1218.6,.95,.5),(1870.0,1218.6,1866.2,1218.6,.95,.5),(1866.2,1218.6,1864.4,1216.0,.95,.5),(1864.4,1216.0,1864.6,1212.4,.95,.5),(1717.0,1019.8,1709.5,1019.0,.6,.7)]
    trees=[(*pos(SCH,24,14),13,4.2,0),(*pos(SCH,31,12),14,4.5,0),(*pos(OUD,14,11),7,2.4,0),(2423.5,1788.4,7.5,1.5,0),(*pos(CRE,.6,-1.9),5.5,1.4,0),(*pos(BAG,10.9,-1.9),6,1.6,0),(*pos(LEK,1.45,-4.4),4.2,1.3,0),(*pos(LEK,15.6,-4.5),4.2,1.3,0),(*pos(CHF,7.0,14.6),7,2.0,0),(*pos(CHF,15.0,14.6),7,2.0,0),(1130.5,707.5,7,2.6,0)]
    clears=[P(OUD,12,0,5),P(OUD,12,5,4),P(HEU,3,-4,5),P(HEU,12,-4,5),P(JW,3,-5,7),P(JW,12,-5,7),P(JW,21,-5,7),P(JW,28,-5,6),P(JW,3,-13,6.5),P(JW,12,-13,6.5),P(JW,21,-13,6.5),P(JW,28,-13,5.5),(1746.6,979.9,2.5),(1304,1446,7),(1318,1534,7),(1324,1545,9),(1335,1556,9),(1326,1560,8),(1337,1540,5),(1526,1367,8),(1533,1363,8),(1540,1361,8),(1547,1359,8),(1554,1357,8),(1540,1353,7),(1549,1352,6),P(MIE,-3,-9,4.5),P(MIE,4,-9,4.5),P(MIE,11,-9,4.5),P(LEK,3,-6,6),P(LEK,12,-6,6),P(GEZ,3,-4,4.5),P(GEZ,10,-4,4.5),P(APO,10,-3,5),P(APO,4,-4,4.5),P(MIE,-3,-3,4),P(MIE,4,-3,4),P(MIE,11,-3,4),P(AME,6,-4,5),P(AME,14.5,5,2.2),P(AME,14.5,10,2.2),P(AME,14.5,16,2.2),P(NAC,4,-3,5),P(GEM,3,-5,5),P(GEM,12,-5,5),P(CROQ,2,-3,4),P(CROQ,8,-3,4),P(COT,4,-3,4),P(TRO,3,-4,4),P(TRO,11,-4,4),
     (1126,713,5.2),(1868,1214.5,6.5),(1712,1051,6.5),(1677,1028,6.5),(2424,1801,9),(2417,1806,8),(2412,1810,6),(2434.5,1794,6.5),(2431,1807,5),P(APO,1,-5,4),P(CROQ,8.8,-3.6,3),(1715.5,1042.8,2.5),(1713,1020.5,4.5),(1547,1660,6),(1537,1660,6),(1555,1658,5)]
    c=lambda Q,n=9,m=6,r_=7.5:[(*(np.array(Q[0])+(np.array(Q[1])-np.array(Q[0]))*i/n+(np.array(Q[3])-np.array(Q[0]))*j/m),r_) for i in range(n+1) for j in range(m+1)]
    return hedges,trees,clears+[tuple(map(float,q)) for q in c(MAIN)+c(TRN)]
GREEN=_green()
NOPITCH=[(1525,1321)]                                                    # overgrown since the club moved to the clay pits
FLAT=[([(1323,1523.1),(1448.7,1490.4),(1467.5,1562.3),(1341.8,1595.1)],9.0)]                                                         # an earth bank lay here when the heights were scanned
NOPROP=[(1380.3,1208.2),(1734.1,1133.3),(1655.0,1053.3),(1734.7,1159.0),(1865.0,1212.3)]          # mapped cycle stands and a litter bin that the street pictures do not show
# Stationsstraat: pavements on both sides of the asphalt, a red cycle strip along the north kerb as far as the clinkers begin
KIND=[(1514.2,1058.2,'pave'),(1511.4,1067.7,'pave')]
# Kapelleweg: concrete slabs, a grass strip with a ditch, then the asphalt cycle path on the old railway bed. The land register draws strip and path as one paved face.
KIND+=[(x,z,'verge') for x,z in((1217,1090),(1215,1078),(1197,989),(1149,737),(1145,695),(1140,515))]
PATHS=[([(1219,1097),(1218,1093),(1216,1082),(1197,989),(1179,898),(1156,774),(1148,731),(1145,693),(1142,655),(1141,613),(1140,510),(1139,503)],2.6,'road'),([(1197,989),(1209,987)],2.0,'road')]
RED=[(1514.2,1058.2,1514.7,1062.4,2.3),(1411.0,1071.4,1411.7,1075.6,2.3),(1383.3,1075.0,1384.0,1079.2,2.3),(1351.3,1077.4,1352.0,1083.4,2.3),(1335.7,1081.2,1336.3,1085.4,2.3),(1288.2,1087.1,1289.0,1091.6,2.3)]
SLABS=['Kapelleweg']                                                    # concrete over its whole length, tagged only 'paved'
CENTRE=['Ramselsesteenweg','Houtvensesteenweg','Begijnendijksesteenweg','Hoevenstraat']      # the other through roads have no centre line

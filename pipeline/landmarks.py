"""Places modelled by hand from what can be seen on site: the pharmacy, the football club, and the fronts of a few farms.
buildings.py shares its helpers (Mesh, wall, P3, ground, layer numbers ...) with this file at import time."""
import math
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
WHITE=(.86,.86,.84); BLACK=(.035,.037,.04); CREAM=(.80,.76,.66); CLUB_R=(.52,.035,.045); CLUB_G=(.03,.30,.09)

def frame(o,d):
    """local frame: s along d, t to the left of it; metres relative to the village centre -> map coordinates"""
    o=(o[0]+CX,o[1]+CY); n=(-d[1],d[0]); return lambda s,t:(o[0]+d[0]*s+n[0]*t,o[1]+d[1]*s+n[1]*t)
def rect(at,s0,s1,t0,t1): return orient(Polygon([at(s0,t0),at(s1,t0),at(s1,t1),at(s0,t1)]))
def cap(M,p,z,lay,tint,g0,up=True):
    pts,t=tri(p); M.add([P3(x,y,z) for x,y in pts],(0,1 if up else -1,0),[(x-pts[0][0],y-pts[0][1]) for x,y in pts],lay,tint,t if up else t[::-1],g0)
def prism(M,DT,p,z0,z1,lay,tint,g0,top=None,under=False,opens={}):
    """upright block on polygon p; opens = {edge number: openings}"""
    co=list(p.exterior.coords); us=0
    for i,(a,b) in enumerate(zip(co,co[1:])): L=math.dist(a,b); wall(M,DT,a,b,z0,[(0,z1),(L,z1)],lay,tint,opens.get(i,[]),g0,us); us+=L
    cap(M,p,z1,*(top or (lay,tint)),g0)
    if under: cap(M,p,z0,*(top or (lay,tint)),g0,False)
def bar(M,a,b,za,zb,w,h,lay,tint,g0):
    """straight beam from a to b (map coordinates), w wide, h high, resting on za..zb"""
    L=math.dist(a,b)
    if L<.02: return
    d=((b[0]-a[0])/L,(b[1]-a[1])/L); q=lambda p,k,z:P3(p[0]-d[1]*k*w/2,p[1]+d[0]*k*w/2,z)
    M.quad(q(a,-1,za),q(b,-1,zb),q(b,-1,zb+h),q(a,-1,za+h),lay,tint,g0); M.quad(q(b,1,zb),q(a,1,za),q(a,1,za+h),q(b,1,zb+h),lay,tint,g0)
    M.quad(q(a,-1,za+h),q(b,-1,zb+h),q(b,1,zb+h),q(a,1,za+h),lay,tint,g0); M.quad(q(b,-1,zb),q(a,-1,za),q(a,1,za),q(b,1,zb),lay,tint,g0)
    M.quad(q(a,1,za),q(a,-1,za),q(a,-1,za+h),q(a,1,za+h),lay,tint,g0); M.quad(q(b,-1,zb),q(b,1,zb),q(b,1,zb+h),q(b,-1,zb+h),lay,tint,g0)
def post(M,p,z0,z1,w,lay,tint,g0): M.box(P3(p[0]-w/2,p[1]+w/2,z0),(w,0,0),(0,z1-z0,0),(0,0,w),lay,tint,g0,'xXzZY')
def solid(col,p):
    co=[c[:2] for c in (p.exterior.coords if hasattr(p,'exterior') else p)]
    for a,b in zip(co,co[1:]): col.append((a[0]-CX,CY-a[1],b[0]-CX,CY-b[1]))

def solar(M,regs,want,g0):
    """rows of panels on the roof faces that look towards `want`"""
    for p,(a,b,c) in regs:
        s=math.hypot(a,b)
        if s<.05 or p.area<40 or -(a*want[0]+b*want[1])/s<.6: continue
        up=(a/s,b/s); al=(up[1],-up[0]); k=math.sqrt(1+s*s); m=p.centroid.coords[0]; q0=p.buffer(-.7); w,h=4.1,1.7/k
        R=int(math.hypot(p.bounds[2]-p.bounds[0],p.bounds[3]-p.bounds[1])/2/w)+1; V=int(12/h)
        for i in range(-R,R+1):
            for j in range(-V,V+1):
                x,y=m[0]+al[0]*i*w+up[0]*j*h,m[1]+al[1]*i*w+up[1]*j*h; pt=[(x+al[0]*u*2+up[0]*v*h*.485,y+al[1]*u*2+up[1]*v*h*.485) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
                if not q0.contains(Polygon(pt)): continue
                P=[P3(X,Y,a*X+b*Y+c+.2) for X,Y in pt]; A=np.array(P)
                if np.cross(A[1]-A[0],A[3]-A[0])[1]<0: P=[P[1],P[0],P[3],P[2]]
                M.quad(*P,SOLAR,(.5,.5,.5),g0,uv=[(0,0),(4,0),(4,1.65),(0,1.65)])

# ---------- pharmacy, Vennekensstraat: dark brick bands around a recessed roof terrace, all glass below (built after the height scan)
def pharmacy(g,M,DT,g0,zb,col):
    at=frame((-37.73,384.97),(.9815,.1912)); BR=(BRICK_B,(.44,.30,.245)); G=lambda s0,s1,z0,z1,**k:dict(s0=s0,s1=s1,z0=g0+z0,z1=g0+z1,kind='win',frame=BLACK,lit=.05,sill=0,**k)
    # edges of rect(): 0 south side, 1 back, 2 north side, 3 street front (running from north to south)
    prism(M,DT,rect(at,.5,19.8,0,9.8),zb,g0+2.75,PAINT,BLACK,g0,opens={3:[G(2.05,4.75,.35,2.6),G(5.15,6.75,.05,2.45,depth=.7),G(7.0,9.6,.35,2.6)],0:[G(6,8.2,.05,2.4),G(12,14.2,.05,2.4)],2:[G(5,5.9,1.6,2.4)]})
    prism(M,DT,rect(at,2.6,19.8,0,9.8),g0+2.75,g0+5.75,*BR,g0,opens={3:[G(2.9,5.6,2.95,5.35),G(5.9,9.2,2.95,5.35)],0:[G(3.5,5.0,3.6,5.2),G(9,11.6,2.95,5.2)],1:[G(1.5,4,2.95,5.2),G(5.6,8,2.95,5.2)],2:[G(4,5,3.6,5.2),G(10,11.4,3.6,5.2)]})
    cap(M,rect(at,0,2.6,0,9.8),g0+2.75,PAINT,BLACK,g0,False)                                   # underside of the projecting storey
    prism(M,DT,rect(at,0,.3,0,7.3),g0+2.75,g0+4.4,*BR,g0,(PAINT,(.12,.12,.12))); prism(M,DT,rect(at,.3,2.6,0,.3),g0+2.75,g0+4.4,*BR,g0,(PAINT,(.12,.12,.12)))
    cap(M,rect(at,.3,2.6,.3,7.3),g0+2.95,GRAVEL,(.3,.3,.29),g0)
    prism(M,DT,rect(at,0,2.6,7.3,9.8),g0+2.75,g0+5.75,*BR,g0)
    prism(M,DT,rect(at,0,19.8,.65,9.8),g0+5.75,g0+6.7,*BR,g0,(PAINT,(.12,.12,.12)),True)
    cap(M,rect(at,.3,19.5,.95,9.5),g0+6.705,GRAVEL,(.22,.22,.215),g0)
    prism(M,DT,rect(at,3,16,1.0,7.7),g0+6.7,g0+7.25,PAINT,(.07,.07,.075),g0)
    solid(col,g)
    p=at(-3.2,-5.6); y=ground(*p); post(M,p,y-.2,y+5.1,.2,PAINT,BLACK,g0); GR=(.05,.62,.17)       # cross on its mast
    a=lambda k:at(-3.2-k*.55,-5.6+k*.83)
    bar(M,a(-.2),a(1.55),y+4.75,y+4.75,.2,.55,PAINT,BLACK,g0); bar(M,a(-.9),a(.95),y+4.95,y+4.95,.24,.62,PAINT,GR,g0); bar(M,a(-.31),a(.36),y+4.35,y+4.35,.25,1.82,PAINT,GR,g0)
    q=rect(lambda s,t:(p[0]+s,p[1]+t),-.15,.15,-.15,.15); solid(col,q)
    return 1

# ---------- KFC Houtvenne: everything around the clubhouse
CLUB=((208.01,228.44),(.2646,-.9644)); TURF=[(196.7,254.4),(143.8,239.9),(170.6,142.3),(223.5,156.7)]; GRASS=[(280.7,268.5),(220.3,251.3),(250.1,147.0),(310.6,164.2)]
def goal(M,DT,m,e,back,g0,W=7.32,H=2.44,D=1.9):
    """m middle of the goal line, e along it, back = away from the field"""
    P=lambda u,v:(m[0]+CX+e[0]*u+back[0]*v,m[1]+CY+e[1]*u+back[1]*v); y=ground(*P(0,0)); net=(.62,.63,.62); w=W/2
    for u in(-w,w): post(M,P(u,0),y-.1,y+H,.12,PAINT,WHITE,g0); bar(DT,P(u,0),P(u,D*.45),y+H-.08,y+H-.08,.05,.05,PAINT,WHITE,g0); bar(DT,P(u,D*.45),P(u,D),y+H-.08,y,.05,.05,PAINT,WHITE,g0); bar(DT,P(u,0),P(u,D),y+.02,y+.02,.05,.05,PAINT,WHITE,g0)
    bar(M,P(-w-.06,0),P(w+.06,0),y+H-.12,y+H-.12,.12,.12,PAINT,WHITE,g0); bar(DT,P(-w,D),P(w,D),y+.02,y+.02,.05,.05,PAINT,WHITE,g0)
    n=round(W/.45)
    for i in range(n+1): u=-w+W*i/n; bar(DT,P(u,D*.45),P(u,D),y+H-.06,y,.014,.014,PAINT,net,g0); bar(DT,P(u,0),P(u,D*.45),y+H-.05,y+H-.05,.014,.014,PAINT,net,g0)
    for k in range(6): f=k/5; v=D*(.45+.55*f); z=y+(H-.05)*(1-f); bar(DT,P(-w,v),P(w,v),z,z,.014,.014,PAINT,net,g0); [bar(DT,P(u,0),P(u,v),z,z,.014,.014,PAINT,net,g0) for u in(-w,w)]
def goals(M,DT,Q,inset,g0):
    Q=np.array(Q); e=(Q[1]-Q[0])/np.linalg.norm(Q[1]-Q[0])
    for a,b in((Q[0]+Q[1],Q[2]+Q[3]),(Q[2]+Q[3],Q[0]+Q[1])): k=(a-b)/np.linalg.norm(a-b); goal(M,DT,a/2-k*inset,e,k,g0)
def grow(Q,m):
    Q=np.array(Q); c=Q.mean(0); u=(Q[1]-Q[0])/np.linalg.norm(Q[1]-Q[0]); v=(Q[2]-Q[1])/np.linalg.norm(Q[2]-Q[1]); return [q+u*m*np.sign((q-c)@u)+v*m*np.sign((q-c)@v) for q in Q]
def along(a,b,step):
    n=max(1,round(math.dist(a,b)/step)); return [((1-i/n)*a[0]+i/n*b[0]+CX,(1-i/n)*a[1]+i/n*b[1]+CY) for i in range(n+1)]
def mast(M,DT,p,look,g0,H=16):
    p=(p[0]+CX,p[1]+CY); y=ground(*p); look=np.array(look)-np.array(p)+np.array((CX,CY)); look=look/np.linalg.norm(look); e=(-look[1],look[0]); S=(.42,.44,.45)
    for k,(a,b) in enumerate(((0,6),(6,11),(11,H))): post(M,p,y+a-.1,y+b,.30-.07*k,PAINT,S,g0)
    bar(M,(p[0]-e[0]*1.1,p[1]-e[1]*1.1),(p[0]+e[0]*1.1,p[1]+e[1]*1.1),y+H,y+H,.1,.1,PAINT,S,g0)
    for k in(-.75,.75): c=(p[0]+e[0]*k,p[1]+e[1]*k); bar(M,(c[0]-look[0]*.1,c[1]-look[1]*.1),(c[0]+look[0]*.35,c[1]+look[1]*.35),y+H+.1,y+H-.05,.55,.4,PAINT,(.75,.76,.74),g0)
def club_turf(M,DT,col):
    """artificial pitch: goals, wire fence, floodlights"""
    g0=ground(184+CX,198+CY); goals(M,DT,TURF,1.6,g0); G=(.05,.16,.09); Q=grow(TURF,2.2)
    for k in range(4):
        a,b=Q[k],Q[(k+1)%4]
        if k==2: b=b+(a-b)/np.linalg.norm(a-b)*5            # way in, next to the clubhouse yard
        if k==3: a=a+(b-a)/np.linalg.norm(b-a)*.1
        hi=4.6 if k in(0,2) else 1.15; ps=along(a,b,3.0 if hi<2 else 5.0); solid(col,ps)
        for p in ps: y=ground(*p); post(DT if hi<2 else M,p,y-.1,y+hi,.07,PAINT,G,g0)
        for p,q in zip(ps,ps[1:]):
            yp,yq=ground(*p),ground(*q)
            for h in((.1,.6,1.1) if hi<2 else (.1,.7,1.3,1.9,2.5,3.1,3.7,4.5)): bar(DT,p,q,yp+h,yq+h,.03,.035,PAINT,G,g0)
    m=grow(TURF,3.6); c=np.mean(TURF,0)
    for k,f in((1,.12),(1,.88),(3,.15),(3,.62)): mast(M,DT,m[k]*(1-f)+m[(k+1)%4]*f,c,g0)
def club_main(M,DT,col):
    """grass pitch with boards and stand, north block, gate"""
    g0=ground(265+CX,208+CY); goals(M,DT,GRASS,3.0,g0); Q=grow(GRASS,.8); ads=((.75,.75,.73),(.07,.16,.42),(.75,.75,.73),(.66,.50,.06),(.75,.75,.73),CLUB_G,(.75,.75,.73),CLUB_R)
    for k in range(4):                                       # 0 north, 1 clubhouse side, 2 street side, 3 stand side
        a,b=Q[k],Q[(k+1)%4]
        if k==1: b=b+(a-b)/np.linalg.norm(a-b)*4.5            # way in
        ps=along(a,b,2.5); solid(col,ps)
        for i,p in enumerate(ps): y=ground(*p); post(DT,p,y-.1,y+1.08,.07,PAINT,(.6,.6,.58),g0)
        for i,(p,q) in enumerate(zip(ps,ps[1:])):
            yp,yq=ground(*p),ground(*q); bar(DT,p,q,yp+1.04,yq+1.04,.06,.06,PAINT,WHITE,g0)
            if k==2: bar(M,p,q,yp+.12,yq+.12,.04,.86,PAINT,CLUB_G if i//5%2 else CLUB_R,g0)
            elif k==3 or k==0 and i%7<4: bar(M,p,q,yp+.12,yq+.12,.04,.86,PAINT,ads[(i//2*5+k)%8],g0)
    c=np.mean(GRASS,0); m=grow(GRASS,4.2)
    for k,f in((1,.06),(1,.94)): mast(M,DT,m[k]*(1-f)+m[2]*f,c,g0)
    m=grow(GRASS,2.6)
    for f in(.04,.96): mast(M,DT,m[3]*(1-f)+m[0]*f,c,g0)
    # north block: later addition with a pale, ribbed flat roof
    at=frame(*CLUB); y=ground(*at(-10,8)); r=rect(at,-20.5,-.25,3.2,13.4); PW=(.70,.70,.67); D=lambda s,w=.95:dict(s0=s-w/2,s1=s+w/2,z0=y+.05,z1=y+2.15,kind='door',color=(.22,.24,.25)); W=lambda s,w:dict(s0=s-w/2,s1=s+w/2,z0=y+1.1,z1=y+2.2,kind='win',frame=WHITE,lit=.4)
    prism(M,DT,r,y-.4,y+3.05,METAL,PW,g0,(METAL,(.66,.65,.61)),opens={0:[D(3),W(6,1.8),D(9),D(13),W(16,1.8)],2:[W(4,2.4),D(8),W(12,2.4),W(16.5,2.4)]}); solid(col,r)
    for s in(-15.4,-10.3,-5.2): bar(M,at(s,3.2),at(s,13.4),y+3.05,y+3.05,.3,.12,PAINT,(.45,.45,.43),g0)
    # canteen terrace roof on the pitch side
    y=ground(*at(45,15)); z=y+2.95; A=[at(35,14.35),at(54.5,14.35),at(54.5,16),at(35,16)]; k=lambda i,d:P3(*A[i],(z+.22 if i<2 else z)+d)
    M.quad(k(0,.08),k(1,.08),k(2,.08),k(3,.08),METAL,(.28,.28,.28),g0); M.quad(k(3,0),k(2,0),k(1,0),k(0,0),PAINT,(.7,.69,.65),g0); bar(M,A[3],A[2],z-.12,z-.12,.05,.3,PAINT,WHITE,g0); bar(M,A[0],A[3],z,z-.12,.05,.3,PAINT,WHITE,g0); bar(M,A[2],A[1],z-.12,z,.05,.3,PAINT,WHITE,g0)
    for i in range(6): p=at(35.2+i*3.8,15.9); post(DT,p,y-.1,z,.09,PAINT,WHITE,g0)
    # gate to the car park: red leaves in green frames between grey brick piers, standing open
    a,b=(235.6,142.4),(241.8,141.0); e=np.array(b)-np.array(a); e=e/np.linalg.norm(e); n=np.array((-e[1],e[0])); 
    for s,p in((1,np.array(a)),(-1,np.array(b))):
        f=lambda s_,t_,p=p:tuple(p+np.array((CX,CY))+e*s_+n*t_); y=ground(*f(0,0)); q=orient(Polygon([f(-.3,-.3),f(.3,-.3),f(.3,.3),f(-.3,.3)])); prism(M,DT,q,y-.3,y+2.15,BRICK_B,(.40,.42,.45),g0,(STONE,(.4,.4,.4))); solid(col,q)
        g=s*e*.25+n*.97; u=lambda k:(f(s*.34,.3)[0]+g[0]*k,f(s*.34,.3)[1]+g[1]*k); bar(M,u(.05),u(2.65),y+.2,y+.2,.03,1.65,PAINT,CLUB_R,g0); solid(col,[u(0),u(2.7)])
        for h in(.12,1.85): bar(M,u(0),u(2.7),y+h,y+h,.06,.07,PAINT,CLUB_G,g0)
        for k_ in(0,1.35,2.7): post(M,u(k_),y+.1,y+1.92,.07,PAINT,CLUB_G,g0)
def club_stand(g,M,DT,g0,zb,col):
    """long covered stand: concrete back, two steps, sheet roof with a white fascia; s runs north, t towards the pitch"""
    at=frame((308.07,191.92),(-.2595,.9657)); C_=(CONCRETE,(.62,.62,.59))
    for s0,s1,H,fas,rt in((0,6.6,2.75,(.62,.10,.10),(.55,.54,.52)),(10.2,43.7,2.9,(.80,.80,.77),(.30,.17,.12))):
        prism(M,DT,rect(at,s0,s1,0,.16),zb,g0+H,*C_,g0)
        for s in(s0,s1-.16): prism(M,DT,rect(at,s,s+.16,.16,2.7),zb,g0+H,*C_,g0)
        prism(M,DT,rect(at,s0+.16,s1-.16,.16,1.1),zb,g0+.75,CONCRETE,(.45,.45,.43),g0); prism(M,DT,rect(at,s0+.16,s1-.16,1.1,2.0),zb,g0+.38,CONCRETE,(.45,.45,.43),g0)
        A=[at(s0-.15,-.2),at(s1+.15,-.2),at(s1+.15,3.75),at(s0-.15,3.75)]; k=lambda i,d:P3(*A[i],g0+H+(0 if i<2 else .28)+d)
        M.quad(k(0,.07),k(1,.07),k(2,.07),k(3,.07),METAL,rt,g0); M.quad(k(3,0),k(2,0),k(1,0),k(0,0),WOOD,(.36,.30,.24),g0)
        bar(M,A[3],A[2],g0+H-.1,g0+H-.1,.06,.58,PAINT,fas,g0)
        for a,b,za,zc in((A[0],A[3],0,.28),(A[2],A[1],.28,0)): bar(M,a,b,g0+H+za-.1,g0+H+zc-.1,.05,.22,PAINT,WHITE,g0)
        n=max(1,round((s1-s0)/4.8))
        for i in range(n+1): post(M,at(s0+.1+(s1-s0-.2)*i/n,3.55),zb,g0+H+.2,.1,PAINT,(.70,.70,.67),g0)
        solid(col,rect(at,s0,s1,0,2))
    d=rect(at,7.2,9.7,1.6,1.7); prism(M,DT,d,zb,g0+1.75,PAINT,WHITE,g0)                             # dugout
    for s in(7.2,9.6): prism(M,DT,rect(at,s,s+.1,1.7,2.9),zb,g0+1.75,PAINT,WHITE,g0)
    prism(M,DT,rect(at,7.1,9.8,1.5,3.1),g0+1.75,g0+1.83,PAINT,WHITE,g0,under=True); prism(M,DT,rect(at,7.35,9.55,1.75,2.15),zb,g0+.45,WOOD,(.3,.22,.15),g0); solid(col,rect(at,7.2,9.7,1.6,2.9))
    return 1

# ---------- farm fronts
def face(M,at0,at1,g0):
    """drawing board on a wall seen from outside, u from left (at0) to right (at1)"""
    L=math.dist(at0,at1); e=((at1[0]-at0[0])/L,(at1[1]-at0[1])/L); n=(e[1],-e[0]); Q=lambda u,z,d:P3(at0[0]+e[0]*u+n[0]*d,at0[1]+e[1]*u+n[1]*d,g0+z)
    return lambda u0,u1,z0,z1,lay,tint,d=.02:M.quad(Q(u0,z0,d),Q(u1,z0,d),Q(u1,z1,d),Q(u0,z1,d),lay,tint,g0),Q,(n[0],0,-n[1])
def pallieter(M,DT,g0,col):
    """farm restaurant: timber gable over red-and-cream striped walls"""
    at=frame((-1524.11,2173.04),(-.8353,.5498)); R,Q,N=face(M,at(.6,20.3),at(.6,9.3),g0); RD=(.30,.022,.045); WB=(.13,.045,.028)
    k=11/10.5; r=lambda a,b,*q:R(a*k,b*k,*q)
    for a,b in((0,.75),(9.65,10.5)):
        for i in range(6): r(a,b,.05+i*.5,.55+i*.5,PLASTER,CREAM if i%2 else RD)
    for a,b in((.8,3.05),(6.75,9.65)):
        n=2*round((b-a)/.29)+1
        for i in range(n): r(a+(b-a)*i/n,a+(b-a)*(i+1)/n,.05,3.0,PAINT,CREAM if i%2 else RD)
    for a,b in((3.05,3.6),(6.3,6.75)): r(a,b,.05,3.0,BRICK_R,(.40,.33,.29))
    r(3.6,6.3,.05,3.0,BRICK_B,(1.0,.98,.93)); r(3.72,4.6,1.45,2.3,PAINT,RD,.04); r(3.84,4.48,1.57,2.18,GLASS,(.3,.4,.3),.06); r(4.8,6.3,.05,2.4,PAINT,RD,.04); r(4.95,6.15,.05,2.25,DOOR,(.05,.035,.03),.06)
    z=lambda u:float(np.interp(20.3-u,(9.2,14.6,20.5),(3.9,9.2,3.7)))+.04                       # boards follow the roof line
    n=44; w=11/n
    for i in range(n):
        a,b=i*w,(i+1)*w; low=2.98-.1*(i%3); M.add([Q(a+.01,low,.16),Q(b-.01,low,.16),Q(b-.01,max(low,z(b-.01)),.16),Q(a+.01,max(low,z(a+.01)),.16)],N,[(a,low),(b,low),(b,z(b)),(a,z(a))],WOOD,tuple(q*(1+.16*((i*7%5)-2)/2) for q in WB),[0,1,2,0,2,3],g0)
    M.add([Q(0,2.98,.15),Q(11,2.98,.15),Q(11,2.98,0),Q(0,2.98,0)],(0,-1,0),[(0,0),(11,0),(11,.15),(0,.15)],WOOD,WB,[0,2,1,0,3,2],g0)
def stekke(M,DT,g0,col):
    """long farmhouse: hatch with green-and-white stripes in the street gable"""
    at=frame((-678.42,262.98),(.9999,-.0169)); R,Q,N=face(M,at(87.3,7.2),at(87.3,16.1),g0)
    for i in range(7): R(3.95+i/7,3.95+(i+1)/7,2.75,4.25,PAINT,(.80,.81,.76) if i%2 else (.10,.24,.13),.05)

BUILD={6546710:pharmacy,2251427:club_stand}                       # replaces the automatic building
EXTRA={6408034:pallieter,4117556:stekke}                          # added to it
SITES={-2:((265,-208),club_main),-3:((184,-198),club_turf)}       # stand-alone, by position (x,z)

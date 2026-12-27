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

# ---------- shops, restaurants and other businesses, built from blocks
def fan(M,P,lay,tint,g0,both=False):
    """flat polygon, corners counter-clockwise seen from outside"""
    A=np.array(P,float); n=np.cross(A[1]-A[0],A[2]-A[0]); n=n/np.linalg.norm(n); e=np.array([n[2],0,-n[0]]); l=np.linalg.norm(e); e=e/l if l>.05 else np.array([1,0,0]); f=np.cross(n,e); T=[k for i in range(1,len(P)-1) for k in(0,i,i+1)]
    M.add([tuple(p) for p in P],n,[(float((q-A[0])@e),float((q-A[0])@f)) for q in A],lay,tint,T,g0)
    if both: fan(M,P[::-1],lay,tint,g0)
def pane(M,P,g0,lit=.1): fan(M,P,GLASS,(.2,.4,lit),g0)
SIDE={'s-':(-1,0),'s+':(1,0),'t-':(0,-1),'t+':(0,1)}
def mass(g,M,DT,g0,zb,fr,bx,rf,mat,opens=(),roof=(9,(.24,.24,.23)),mats={},ov=.3,low=None,edge=(.2,.2,.2),par=.25):
    """one block: footprint g cut by the box bx (s0,s1,t0,t1) in the frame fr, roof as in btypes.OV.
    opens = (side, middle along that side, width, bottom, top, kind, options); sides s-/s+/t-/t+; low = bottom of a block that stands on a roof"""
    o,d=fr; n=(-d[1],d[0]); at=frame(o,d); O=at(0,0); r=rect(at,*bx); q=r if g is None else r.intersection(g); base=zb if low is None else g0+low
    for p in polys(q):
        if p.area<.5: continue
        for p,R in sections(orient(p),[(fr,(bx[0]-1,bx[1]+1,bx[2]-1,bx[3]+1),rf)],1,g0):
            p=orient(p); up=par if R.kind=='flat' else 0
            if up:
                z=g0+rf[1]; cap(M,p,z,*roof,g0)
                for k in polys(p.difference(p.buffer(-.2,join_style=2))): cap(M,k,z+up,PAINT,edge,g0)
                for a,b in zip(p.exterior.coords,p.exterior.coords[1:]):
                    if math.dist(a,b)>.05: L=math.dist(a,b); e=((b[1]-a[1])/L*.03,(a[0]-b[0])/L*.03); a,b=(a[0]+e[0],a[1]+e[1]),(b[0]+e[0],b[1]+e[1]); M.quad(P3(*a,z+up-.12),P3(*b,z+up-.12),P3(*b,z+up),P3(*a,z+up),PAINT,edge,g0)
            else: emit_roof(M,p,R,ov,(*roof,edge),g0,None)
            us=0
            for a,b in zip(p.exterior.coords,p.exterior.coords[1:]):
                L=math.dist(a,b)
                if L<.05: continue
                e=((b[0]-a[0])/L,(b[1]-a[1])/L); N=(e[1],-e[0]); sd=max(SIDE,key=lambda k:N[0]*(SIDE[k][0]*d[0]+SIDE[k][1]*n[0])+N[1]*(SIDE[k][0]*d[1]+SIDE[k][1]*n[1])); ax=n if sd[0]=='s' else d; k=e[0]*ax[0]+e[1]*ax[1]; op=[]
                for side,c,w,z0,z1,kind,*x in opens:
                    if side!=sd or abs(k)<.7: continue
                    u=(c-((a[0]-O[0])*ax[0]+(a[1]-O[1])*ax[1]))/k
                    if u-w/2<.07 or u+w/2>L-.07: continue
                    D=dict(s0=u-w/2,s1=u+w/2,z0=g0+z0,z1=g0+z1,kind='win' if kind=='sh' else kind,**({'win':dict(frame=WHITE,lit=.3),'sh':dict(frame=WHITE,lit=.3,shutter=1.0,shc=(.84,.84,.81))}.get(kind,dict(color=(.75,.75,.73))))); D.update(x[0] if x else {}); op.append(D)
                top=[(0,R.z(*a)+up)]+[(v*L,R.z(*lerp(a,b,v))+up) for _,v in pieces(R,a,b)]
                wall(M,DT,a,b,base,top,*mats.get(sd,mat),op,g0,us); us+=L
def awn(M,at,a,b,z,out,drop,tint,g0):
    """awning between local points a (left) and b (right), seen from the street"""
    A,B=at(*a),at(*b); L=math.dist(A,B); n=((B[1]-A[1])/L*out,(A[0]-B[0])/L*out); C,D=(B[0]+n[0],B[1]+n[1]),(A[0]+n[0],A[1]+n[1]); fan(M,[P3(*D,g0+z-drop),P3(*C,g0+z-drop),P3(*B,g0+z),P3(*A,g0+z)],PAINT,tint,g0,True); fan(M,[P3(*D,g0+z-drop-.2),P3(*C,g0+z-drop-.2),P3(*C,g0+z-drop),P3(*D,g0+z-drop)],PAINT,tint,g0,True)
def row(side,c0,step,n,w,z0,z1,kind='win',**k): return [(side,c0+i*step,w,z0,z1,kind,k) for i in range(n)]
FLAT_D=(9,(.16,.16,.165)); DK_=(.045,.05,.055); SLATE_D=(8,(.085,.088,.095)); TILE_O=(7,(.27,.105,.060))         # layer numbers as in buildings.py

def cafe(g,M,DT,g0,zb,col):
    """pigeon fanciers' cafe on the Provinciebaan"""
    F=((-221.74,1777.40),(-.9580,-.2869)); at=frame(*F); BR=(BRICK_R,(.56,.42,.36)); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)
    m((12.45,21,1.7,16.5),('t',(2.8,5.0),(10.2,8.7),(16.1,5.75)),BR,[('t+',18.35,2.8,3.75,5.2,'sh'),('t+',14.6,2.8,3.75,5.2,'sh'),('t+',18.6,2.4,.9,2.45,'win'),('t+',16.4,1.0,.05,2.3,'door',dict(color=(.30,.13,.07),light=1)),('t+',14.2,2.4,.9,2.45,'win'),('s+',13.6,1.7,.9,2.2,'sh'),('s+',9.6,1.7,.9,2.2,'sh'),('s+',12,.7,3.7,5.0,'win'),('s+',6,1.2,3.7,5.0,'win')],roof=(TILE,(.075,.075,.075)),edge=(.75,.75,.73))
    m((-1,12.45,-1,17),('flat',3.05),BR,[('t+',10.2,2.4,.9,2.3,'sh'),('t+',5.6,3.2,.05,2.4,'garage',dict(color=(.80,.80,.78))),('t+',8.0,.95,.05,2.1,'door',dict(color=(.75,.75,.73)))],edge=(.45,.16,.11))
    for s in(13.0,19.8): c=at(s,10.2); prism(M,DT,rect(at,s-.35,s+.35,9.85,10.55),g0+8,g0+9.6,*BR,g0,(STONE,(.4,.4,.4)))
    awn(M,at,(20.3,16.15),(12.6,16.15),3.05,2.6,.55,(.80,.74,.60),g0); prism(M,DT,rect(at,12.6,20.3,16.12,16.3),g0+3.05,g0+3.6,PAINT,(.62,.12,.10),g0,under=True)
    for a,b in((20.4,17.6),(15.4,12.6)):                    # screens around the terrace
        bar(M,at(a,19.2),at(b,19.2),g0+.05,g0+.05,.06,1.0,PAINT,(.78,.77,.73),g0); solid(col,[at(a,19.2),at(b,19.2)])
    bar(M,at(20.4,19.2),at(20.4,16.5),g0+.05,g0+.05,.06,1.0,PAINT,(.78,.77,.73),g0)
    for s in(19,14): 
        c=at(s,17.8); post(DT,c,g0,g0+.72,.08,PAINT,DK_,g0); prism(DT,DT,rect(at,s-.4,s+.4,17.4,18.2),g0+.72,g0+.76,WOOD,(.35,.25,.16),g0,under=True)
        for k in(-.75,.75): prism(DT,DT,rect(at,s+k-.2,s+k+.2,17.6,18.0),g0+.42,g0+.46,PAINT,DK_,g0,under=True); post(DT,at(s+k,17.8),g0,g0+.42,.3,PAINT,(.09,.09,.09),g0)
    solid(col,g); return 1

def bresse(g,M,DT,g0,zb,col):
    """shop with a slate roof and strip dormer, gabled wing on the right"""
    F=((-435.60,1678.37),(.1810,-.9835)); BR=(BRICK_R,(.50,.38,.33)); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k); SG=dict(lit=.08)
    m((-1,10.45,8.95,19),('s',(0,2.95),(4.1,7.5),(10.4,3.9)),BR,[('s-',17.35,2.7,.7,2.4,'win',dict(SG,bars=2)),('s-',15.3,1.0,.05,2.3,'win',dict(SG,sill=0)),('s-',13.35,2.5,.7,2.4,'win',dict(SG,bars=1)),('s-',10.45,2.6,.7,2.4,'win',dict(SG,bars=2)),('t+',4,1.4,.9,2.3,'win')],roof=SLATE_D,edge=(.70,.70,.67))
    m((10.45,12,8.95,19),('flat',2.9),BR,row('s+',11,3,3,1.6,.9,2.3))
    m((-1,4.3,4,8.95),('flat',3.35),BR,[('s-',6.9,2.8,.6,2.5,'win',SG),('t-',2.2,2.2,.6,2.5,'win',SG)],edge=(.45,.17,.12))
    m((4.3,18.4,-1,8.95),('t',(0,4.4),(4.5,8.1),(8.9,4.4)),BR,[('s-',2.75,1.9,4.2,5.45,'win'),('s-',6.3,1.9,4.2,5.45,'win'),('s-',2.9,2.7,.8,2.45,'win',SG),('s-',.85,.95,.05,2.2,'door',dict(color=(.6,.6,.58),light=1)),('t-',9,1.6,.9,2.3,'win'),('t-',14,1.6,.9,2.3,'win')],roof=SLATE_D,edge=(.70,.70,.67))
    m((18.4,24,-1,10),('flat',3.65),BR,[('t-',21,2.6,.05,2.4,'garage')])
    mass(None,M,DT,g0,zb,F,(.75,4.1,10,17.3),('flat',5.75),(WOOD,(.42,.27,.21)),row('s-',11.4,2.25,3,1.7,4.2,5.45),low=3.4,edge=(.70,.70,.67),par=.12)
    solid(col,g); return 1

def kosi(g,M,DT,g0,zb,col):
    """kitchen showroom: two-storey glass front under a grey band"""
    a=frame((-926.03,1468.36),(-.2168,-.9762)); A,B=a(25.4,7.7),a(10,23.1); L=math.dist(A,B); d=((B[0]-A[0])/L,(B[1]-A[1])/L); F=((A[0]-CX,A[1]-CY),d); at=frame(*F); GR=(METAL,(.50,.51,.52)); DG=(METAL,(.22,.23,.24)); f=dict(frame=(.35,.36,.37),lit=.12,sill=0,depth=.1)
    w=(L-2.9)/13; op=[]
    for i in range(13):
        c=.35+(i+.5)*w; op+=[('t-',c,w-.1,.15 if i!=11 else .15,3.0,'win',f),('t-',c,w-.1,3.1,5.55,'win',f)]
    q=rect(at,0,L,0,7.9); mass(None,M,DT,g0,zb,F,(0,L,0,7.9),('flat',6.75),GR,op+[('s-',1.5,2.2,.15,3.0,'win',f),('s-',1.5,2.2,3.1,5.55,'win',f)],roof=FLAT_D,mats={'s-':DG,'t+':DG},edge=(.45,.46,.47))
    R,Q,N=face(M,at(0,0),at(L,0),g0); R(L-2.35,L-.35,1.2,5.4,PAINT,(.72,.72,.70),.06); prism(M,DT,rect(at,-.4,L+.4,-1.3,0),zb,g0+.14,CONCRETE,(.5,.5,.48),g0)
    for p in polys(g.difference(q.buffer(.05))):
        if p.area>3: prism(M,DT,orient(p),zb,g0+5.4,*DG,g0,FLAT_D)
    solid(col,g); return 1

def concrete_barn(g,M,DT,g0,zb,col):
    """tall house and store of grey concrete panels on the Donkenstraat"""
    F=((-145.97,860.06),(.1111,-.9938)); C_=(CONCRETE,(.60,.58,.53)); f=dict(frame=(.16,.17,.18)); GR=(.20,.215,.23); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)
    m((-1,19,-1,8.62),('t',(0,6.75),(4.35,11.0),(8.6,6.75)),C_,[('t-',9.6,3.6,.05,3.9,'garage',dict(color=GR)),('t-',4.0,.95,4.4,5.4,'win',f),('t-',6.3,.95,4.4,5.4,'win',f),('t-',14.2,.95,4.4,5.4,'win',f),('s-',4.85,1.1,7.5,8.65,'win',f),('t-',12.4,.8,1.2,2.2,'win',f),('t-',14.1,1.0,.05,2.2,'door',dict(color=GR,light=1)),('t-',16.5,1.5,1.0,2.3,'win',f),('s+',3,1.4,1.0,2.3,'win',f),('s+',5.8,1.4,4.2,5.5,'win',f),('s+',2.8,1.4,4.2,5.5,'win',f)],roof=(TILE,(.105,.095,.080)))
    m((11.6,19,8.62,18),('flat',7.0),C_,[('s+',12.6,4.0,.05,4.2,'garage',dict(color=GR))]); m((-1,11.6,8.62,18),('flat',5.7),C_,[('s-',13.3,3.9,.05,4.4,'garage',dict(color=(.03,.03,.032))),('t+',4,3.6,.05,3.8,'garage',dict(color=GR))])
    solid(col,g); return 1

GRN=(.070,.255,.125)
def tuinrama(g,M,DT,g0,zb,col):
    """garden centre with a folded front of green steel and glass"""
    F=((36.22,1836.47),(-.2837,.9589)); at=frame(*F); G=(METAL,GRN); fr=dict(frame=GRN,lit=.15,sill=0,depth=.08); H=4.5; W_=(CONCRETE,(.56,.55,.51)); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k); P=lambda s,t,z:P3(*at(s,t),g0+z)
    flats=((41.6,39.4),(35.5,33.4),(23.5,21.4),(17.4,15.2)); folds=((39.4,35.5),(33.4,29.5),(27.5,23.5),(21.4,17.4))
    mass(None,M,DT,g0,zb,F,(2.0,18.3,15.1,41.6),('flat',H-.2),W_,[('s-',(a+b)/2,a-b-.3,.15,H-.3,'win',fr) for a,b in flats]+[('s-',28.5,1.8,.06,2.35,'win',fr),('s-',28.5,1.8,2.45,3.3,'win',fr)]+row('t+',3.6,2.5,3,2.2,.15,H-.3,**fr)+row('t-',3.6,2.5,1,2.2,.15,H-.3,**fr),mats={'s-':G},roof=(METAL,(.30,.31,.31)),edge=GRN,par=.2)
    for a,b in folds:
        c=(a+b)/2; S=2.0; T=.12
        for l,r_,k in(((S,a),(T,c),0),((T,c),(S,b),1)):
            mi=((l[0]+r_[0])/2,(l[1]+r_[1])/2); zl,zr=(2.6,2.95) if not k else (2.95,2.6)
            pane(M,[P(*l,.12),P(*r_,.12),P(*r_,zr),P(*mi,3.5),P(*l,zl)],g0,.12); bar(M,at(*l),at(*r_),g0,g0,.1,.16,PAINT,GRN,g0)
            e=(S,a) if not k else (S,b); X=[P(*l,zl),P(*mi,3.5),P(*e,H)] if not k else [P(*mi,3.5),P(*r_,zr),P(*e,H)]; Y=[P(*mi,3.5),P(T,c,2.95),P(*e,H)] if not k else [P(T,c,2.95),P(*mi,3.5),P(*e,H)]
            fan(M,X,*G,g0); fan(M,Y,METAL,tuple(q*.85 for q in GRN),g0)
            for x,y,z0,z1 in((l,mi,zl,3.5),(mi,r_,3.5,zr)): bar(M,at(*x),at(*y),g0+z0-.05,g0+z1-.05,.12,.12,PAINT,GRN,g0)
        fan(M,[P(S,a,H),P(T,c,2.95),P(S,b,H)],METAL,tuple(min(1,q*1.25) for q in GRN),g0); post(M,at(T,c),zb,g0+2.95,.14,PAINT,GRN,g0)
        for t in(a,b): post(M,at(S-.03,t),zb,g0+H,.17,PAINT,GRN,g0)
    for t in(41.55,15.15): post(M,at(1.97,t),zb,g0+H,.17,PAINT,GRN,g0)
    # entrance: glazed gable above, small glass porch in front
    c=28.5; pk=6.4; fan(M,[P(1.9,c+1.25,H-.7),P(1.9,c-1.25,H-.7),P(1.9,c-1.25,H+.3),P(1.9,c,pk),P(1.9,c+1.25,H+.3)],*G,g0); pane(M,[P(1.86,c,3.95),P(1.86,c-.98,4.95),P(1.86,c,5.95),P(1.86,c+.98,4.95)],g0,.02)
    for k in(1,-1): Z=[P(1.9,c,pk),P(1.9,c+k*1.25,H+.3),P(7,c+k*1.25,H+.3),P(7,c,pk)]; fan(M,Z if k<0 else Z[::-1],*G,g0,True)
    fan(M,[P(7,c-1.25,H-.1),P(7,c+1.25,H-.1),P(7,c+1.25,H+.3),P(7,c,pk),P(7,c-1.25,H+.3)],*G,g0)
    for t in(c-1.15,c+1.15):
        for s in(-.1,.9): post(M,at(s,t),zb,g0+2.75,.09,PAINT,GRN,g0)
        bar(M,at(-.1,t),at(1.9,t),g0+2.75,g0+2.75,.09,.1,PAINT,GRN,g0)
    bar(M,at(-.1,c-1.15),at(-.1,c+1.15),g0+2.75,g0+2.75,.09,.1,PAINT,GRN,g0); bar(M,at(-.1,c),at(1.9,c),g0+3.85,g0+3.85,.09,.09,PAINT,GRN,g0)
    for k in(1,-1):
        for i in range(6): s=-.1+i*.39; bar(M,at(s,c+k*1.15),at(s,c),g0+2.8,g0+3.85,.05,.06,PAINT,GRN,g0)
        Z=[P(-.1,c+k*1.15,2.82),P(1.9,c+k*1.15,2.82),P(1.9,c,3.87),P(-.1,c,3.87)]; fan(M,Z if k>0 else Z[::-1],GLASS,(.5,.4,.02),g0,True)
    # halls behind
    m((18.3,46,-1,25.1),('t',(0,4.4),(13.4,7.8),(25,4.6)),(METAL,(.50,.50,.47)),[('t-',24,4.2,.05,3.8,'garage'),('t-',34,1.0,.05,2.1,'door',dict(color=GRN))],roof=(METAL,(.20,.20,.20))); m((18.3,24,25.1,42),('flat',3.1),W_); m((46,61,-1,33),('flat',3.9),W_,[('s+',22,3.6,.05,3.2,'garage')]); m((43,46,25.1,33),('flat',3.0),W_)
    x,y=43.5,1.0                                            # flagpoles beside the front
    for i in range(3): p=at(-1.5+i*.6,45+i*2.6); y=ground(*p); post(M,p,y-.1,y+7.5,.09,PAINT,WHITE,g0); a,b=(p[0]+.06,p[1]),(p[0]+.95,p[1]+.25); fan(M,[P3(*a,y+4.6),P3(*b,y+4.5),P3(*b,y+7.2),P3(*a,y+7.4)],PAINT,((.55,.05,.05),(.60,.60,.57),(.04,.05,.10))[i],g0,True)
    solid(col,g); return 1

def grower_hall(g,M,DT,g0,zb,col):
    """large nursery hall: ribbed grey sheeting on a pale plinth"""
    F=((126.30,1861.70),(-.2920,.9564)); at=frame(*F); C_=(.36,.38,.40)
    mass(g,M,DT,g0,zb,F,(-1,79,-1,61),('flat',7.7),(METAL,(.40,.41,.42)),[('s-',50,5.4,.05,4.7,'garage',dict(color=C_)),('s-',12,4.6,.05,4.4,'garage',dict(color=C_)),('s-',36,1.1,.05,2.2,'door',dict(color=C_))]+row('t+',14,14,4,4.6,.05,4.5,'garage',color=C_)+row('s+',10,13,4,4.6,.05,4.5,'garage',color=C_),roof=(METAL,(.33,.34,.34)))
    for a,b,s in((60,52.8,.08),(47.2,36.7,.08),(35.3,31.7,.08),(23.3,14.5,17.72),(9.6,.2,18.15)): R,Q,N=face(M,at(s,a),at(s,b),g0); R(0,abs(a-b),-.2,.95,CONCRETE,(.62,.62,.59),.03)
    solid(col,g); return 1
def grower_office(g,M,DT,g0,zb,col):
    """new office: white frame with two rows of seven glazed bays, taupe end block"""
    F=((124.99,1868.71),(.9403,.3404)); W=(PLASTER,(.86,.86,.83)); TP=(PLASTER,(.29,.225,.155)); f=dict(frame=(.70,.70,.68),lit=.15,sill=0,depth=.35,bars=1); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k); b=33.0/7; op=[]
    for i in range(7): op+=[('t-',14.1+(i+.5)*b,b-.55,.12,3.05,'win',f),('t-',14.1+(i+.5)*b,b-.55,3.85,6.55,'win',f)]
    m((13.4,47.2,-1,32),('flat',7.2),W,op+[('s-',t,3.6,z,z+2.8,'win',f) for t in(5,9.5) for z in(.12,3.8)],edge=(.80,.80,.77),roof=FLAT_D); m((47.2,54,-1,32),('flat',8.5),TP,[('s+',20,3.6,.05,3.6,'garage',dict(color=(.2,.2,.2)))],edge=(.25,.21,.17),roof=FLAT_D); m((-1,13.4,-1,32),('flat',4.3),TP,[('t-',4,2.2,.06,2.6,'win',f)],edge=(.25,.21,.17),roof=FLAT_D)
    solid(col,g); return 1

def practice(g,M,DT,g0,zb,col):
    """doctors: pale concrete cube, one corner of glass behind horizontal louvres"""
    F=((-44.68,417.42),(.9619,.2735)); at=frame(*F); C_=(PLASTER,(.70,.665,.59)); f=dict(frame=DK_,lit=.2,sill=0)
    mass(g,M,DT,g0,zb,F,(-1,18,-1,16.5),('flat',6.2),C_,[('s-',7.5,3.6,.15,2.95,'win',f),('s-',7.5,3.6,3.1,5.85,'win',f),('t-',1.95,3.4,.15,2.95,'win',f),('t-',1.95,3.4,3.1,5.85,'win',f),('t-',10,2.4,.9,2.4,'win',f),('t-',14,2.4,3.6,5.0,'win',f),('t+',5,2.4,3.6,5.0,'win',f),('t+',12,2.4,.9,2.4,'win',f),('s+',4,2.4,.9,2.4,'win',f),('s+',11,2.4,3.6,5.0,'win',f)],roof=FLAT_D,edge=(.30,.30,.30))
    S=(.16,.165,.17)
    for i in range(27): z=g0+.25+i*.222; bar(M,at(-.28,9.5),at(-.28,4.7),z,z,.18,.06,PAINT,S,g0); bar(M,at(-.28,5.2),at(3.7,5.2),z,z,.18,.07,PAINT,S,g0)
    for p in((-.28,9.4),(-.28,7.3),(-.28,5.2),(1.7,5.2),(3.65,5.2)): post(M,at(*p),zb,g0+6.0,.07,PAINT,S,g0)
    solid(col,g); return 1

def gallery(g,M,DT,g0,zb,col):
    """art gallery: sand-coloured render, wide low gable, tall glass entrance"""
    F=((304.07,1913.95),(-.1475,.9891)); P_=(PLASTER,(.45,.355,.26)); f=dict(frame=DK_,lit=.2,sill=0,depth=.3); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)
    m((3.3,42,-1,34),('t',(0,3.1),(15.6,8.4),(33,2.9)),P_,[('s-',17.6,3.2,.08,2.9,'win',f),('s-',17.6,3.2,3.0,6.4,'win',f),('s-',4.4,1.6,1.3,1.8,'win',f),('s-',10.4,1.6,1.3,1.8,'win',f)]+row('t-',10,7,3,2.4,1.9,2.5,**f),roof=(METAL,(.15,.15,.15)),ov=.05,edge=(.30,.26,.21))
    m((-1,3.3,19.3,34),('flat',3.8),P_,[('s-',30.2,3.6,1.15,1.65,'win',f),('s-',24.6,3.6,1.15,1.65,'win',f)],roof=FLAT_D,edge=(.42,.36,.29))
    solid(col,g); return 1

def tennis(g,M,DT,g0,zb,col):
    """tennis club canteen"""
    F=((13.73,-182.32),(.0182,-.9998)); at=frame(*F); BR=(BRICK_O,(.62,.50,.42)); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)
    m((-1,12.95,-1,12.25),('s',(0,2.6),(6.3,3.9),(12.9,2.35)),BR,[('t-',2.4,1.2,1.05,1.95,'win'),('t-',6.0,.95,.05,2.1,'door',dict(color=(.78,.78,.76),light=1)),('t-',8.6,1.7,.9,2.05,'win'),('s-',3.2,1.0,.05,2.1,'door',dict(color=(.75,.75,.73),light=1)),('s-',6.5,2.6,.8,2.1,'win'),('s-',10,2.6,.8,2.1,'win')],roof=(TILE,(.085,.080,.075)),edge=(.72,.72,.69)); m((-1,7.05,12.25,16),('flat',2.8),BR,[('s-',13.8,1.6,.9,2.0,'win')]); m((12.95,20,-1,13),('flat',2.4),BR,[('s+',8,2.4,.05,2.1,'garage')])
    R,Q,N=face(M,at(0,0),at(12.9,0),g0)
    for i in range(4): bar(DT,at(1.95+i*.3,-.06),at(1.96+i*.3,-.06),g0+1.05,g0+1.05,.02,.9,PAINT,WHITE,g0)
    solid(col,g); return 1

BLUE=(.03,.10,.38)
def windows_shop(g,M,DT,g0,zb,col):
    """window maker's showroom: pale brick, covered front, glass gable in the middle"""
    F=((-1228.83,1273.30),(.8830,-.4694)); at=frame(*F); BR=(BRICK_B,(.98,.90,.76)); f=dict(frame=BLUE,lit=.12,sill=0); ED=(.62,.60,.54)
    mass(g,M,DT,g0,zb,F,(5.8,18.9,2.6,17.7),('flat',3.55),BR,[('s+',4.55,1.7,.1,2.75,'win',f),('s+',6.4,1.7,.1,2.75,'win',f),('s+',13.6,1.7,.1,2.75,'win',f),('t-',8,1.8,.9,2.3,'win',f),('t+',9,1.8,.9,2.3,'win',f),('t+',14,1.8,.9,2.3,'win',f)],roof=FLAT_D,edge=ED)
    for a,b in((2.65,8.2),(12.0,17.6)): prism(M,DT,rect(at,18.9,21.3,a,b),g0+2.75,g0+3.8,*BR,g0,FLAT_D,under=True)
    for a,b in((2.65,3.35),(7.3,8.2),(12.0,12.9),(16.7,17.6)): prism(M,DT,rect(at,20.5,21.3,a,b),zb,g0+2.75,*BR,g0)
    mass(g,M,DT,g0,zb,F,(15.5,23.3,8.2,12.0),('t',(8.2,4.0),(10.1,5.9),(12.0,4.0)),BR,roof=(TILE,(.12,.115,.11)),ov=.06,edge=ED)
    P=lambda t,z,k=.05:P3(*at(23.13+k,t),g0+z); q=[P(8.85,.08),P(11.35,.08),P(11.35,3.85),P(10.1,5.15),P(8.85,3.85)]; pane(M,q,g0,.1); B=lambda a,b,z0,z1:bar(M,at(23.24,a),at(23.24,b),g0+z0,g0+z1,.08,.09,PAINT,BLUE,g0)
    for z in(.05,2.3,3.8): B(8.85,11.35,z,z)
    B(8.85,10.1,3.85,5.1); B(10.1,11.35,5.1,3.85)
    for t,z in((8.88,3.85),(9.68,4.65),(10.52,4.65),(11.32,3.85)): post(M,at(23.24,t),g0,g0+z,.08,PAINT,BLUE,g0)
    for bx in((-1,5.8,7,14),(9.9,15.2,-1,2.6)): mass(g,M,DT,g0,zb,F,bx,('flat',2.6),BR,roof=FLAT_D,edge=ED)
    for i,t in enumerate((5.4,13.4,16.4)): p=at(27,t); y=ground(*p); post(M,p,y-.1,y+7.6,.09,PAINT,WHITE,g0); a,b=(p[0]+.06,p[1]),(p[0]+.9,p[1]+.35); fan(M,[P3(*a,y+4.8),P3(*b,y+4.6),P3(*b,y+7.3),P3(*a,y+7.5)],PAINT,(.05,.14,.45),g0,True)
    solid(col,g); return 1

def bakery(g,M,DT,g0,zb,col):
    """bakery on the Langestraat: brick gable, painted front with dormer and awning"""
    F=((-201.44,-292.54),(-.9150,.4034)); at=frame(*F); BR=(BRICK_O,(.60,.46,.38)); PT=(BRICK_B,(1.0,.98,.95)); f=dict(frame=(.10,.115,.13),lit=.1); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)
    m((-1,8.95,-1,10),('s',(0,3.35),(4.4,8.35),(8.9,3.9)),BR,[('s-',7.3,2.6,.6,2.4,'win',f),('s-',5.05,1.05,.05,2.35,'win',dict(f,sill=0)),('s-',2.4,3.3,.6,2.4,'win',f),('t-',4.4,1.1,3.9,5.1,'win')],roof=TILE_O,mats={'s-':PT},edge=(.05,.055,.06))
    m((8.95,13,-1,10),('flat',3.2),BR,[('t+',10.5,1.2,.05,2.1,'door')])
    mass(None,M,DT,g0,zb,F,(.35,2.35,1.9,6.9),('flat',5.55),(BRICK_B,(1.0,.98,.95)),row('s-',2.95,1.45,3,1.15,4.1,5.25,'sh'),low=3.3,edge=(.05,.055,.06),par=.2)
    awn(M,at,(-.02,8.85),(-.02,3.95),2.75,1.7,.42,(.80,.76,.64),g0); awn(M,at,(-.02,3.75),(-.02,.25),2.75,1.7,.42,(.80,.76,.64),g0); prism(M,DT,rect(at,.9,1.4,2.3,2.9),g0+5.8,g0+6.15,PAINT,WHITE,g0); prism(M,DT,rect(at,-.12,0,.05,8.95),g0+3.25,g0+3.42,PAINT,(.05,.055,.06),g0,under=True)
    sl=5/4.4
    for j in range(2):                                      # panels between dormer and ridge, seen from the street
        for i in range((7,4)[j]):
            t=(.7,2.4)[j]+i*1.1; s=2.45+j*.93; s0,s1=s,s+.86; z=lambda s:3.35+sl*s+.24; q=[P3(*at(a,b),g0+z(a)) for a,b in((s0,t+1.05),(s0,t),(s1,t),(s1,t+1.05))]
            M.quad(*q,SOLAR,(.5,.5,.5),g0,uv=[(0,0),(1,0),(1,1.65),(0,1.65)])
    solid(col,g); return 1

def old_pharmacy(g,M,DT,g0,zb,col):
    """brick house in old Flemish style with arched windows, Strokapelstraat"""
    F=((90.41,-118.51),(-.8234,.5674)); at=frame(*F); BR=(BRICK_R,(.50,.38,.32)); RF=(TILE,(.125,.100,.078)); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k); LT=(.80,.78,.70); ar=dict(arch=1,rise=.85,frame=LT,lit=.25,sill=0); GD=dict(arch=1,rise=.55,color=(.42,.47,.55)); SH=(.035,.06,.05)
    m((-1,12.2,-1,17),('t',(2.5,3.3),(8.8,9.4),(15,3.3)),BR,row('t-',2.0,2.6,2,1.15,.85,2.35)+[('t-',7.0,1.05,.05,2.2,'door',dict(color=SH,light=1))]+row('t-',9.2,2.1,1,1.15,.85,2.35)+[('s-',5.5,1.2,.9,2.4,'win'),('s-',11.5,1.2,.9,2.4,'win'),('s-',7.4,1.1,3.7,5.0,'win'),('s-',10.2,1.1,3.7,5.0,'win')],roof=RF)
    m((12.2,17.5,-1,17),('t',(2.5,3.0),(8.8,6.4),(15,3.0)),BR,[('t-',15,1.7,.25,2.5,'win',ar)],roof=RF)
    m((17.5,23.62,-1,17),('t',(0,3.05),(8.8,9.4),(15,3.3)),BR,[('t-',19.1,2.1,.3,2.65,'win',ar),('t-',22.0,2.1,.3,2.65,'win',ar),('s+',2.6,1.7,.3,2.65,'win',ar),('s+',5.0,.6,3.6,4.7,'win')],roof=RF)
    m((23.62,31,-1,17),('t',(7.2,3.2),(11.6,7.0),(16.3,3.2)),BR,[('t-',25.15,2.5,.03,2.45,'garage',GD),('t-',28.05,2.5,.03,2.45,'garage',GD)],roof=RF)
    for s in(2.0,4.6,9.2):                                  # open shutters
        R,Q,N=face(M,at(s+1.2,2.5),at(s-1.2,2.5),g0); R(.08,.6,.85,2.35,PAINT,SH,.05); R(1.8,2.32,.85,2.35,PAINT,SH,.05)
    for s in(3.3,8.6):                                      # two dormers with stepped gables
        mass(None,M,DT,g0,zb,F,(s-.85,s+.85,2.9,6.2),('s',(s-.85,4.9),(s,5.9),(s+.85,4.9)),BR,[('t-',s,.8,3.95,4.95,'win')],roof=RF,low=3.3,ov=.05)
        for k,z in((.95,5.15),(.55,5.65),(.2,6.25)): prism(M,DT,rect(at,s-k,s+k,2.72,2.92),g0+3.5,g0+z,*BR,g0,(STONE,(.42,.41,.38)))
    for s in(.7,11.6): prism(M,DT,rect(at,s-.4,s+.4,8.4,9.2),g0+8.3,g0+10.4,*BR,g0,(STONE,(.4,.4,.4)))
    solid(col,g); return 1

def corner_house(g,M,DT,g0,zb,col):
    """square brick house under a slate pyramid roof, flat wings around it, Provinciebaan"""
    F=((578.52,1897.98),(.1045,-.9946)); BR=(BRICK_R,(.52,.37,.31)); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)
    m((-1,12.95,0,8.4),('hip',((0,6.0),(4.2,10.4),(8.4,6.0)),((0,6.0),(6.5,10.4),(13,6.0))),BR,[('s-',2.3,2.2,3.75,5.3,'sh'),('s-',6.0,2.2,3.75,5.3,'sh'),('s-',2.4,2.4,.8,2.4,'win'),('s-',6.0,1.0,.05,2.3,'door',dict(color=(.25,.12,.06),light=1)),('t-',2.2,2.0,.8,2.4,'win'),('t-',3,2.2,3.75,5.3,'sh'),('t-',8.6,2.2,3.75,5.3,'sh'),('t+',4,2.0,3.75,5.3,'sh'),('t+',9.5,2.0,3.75,5.3,'win'),('s+',4.2,2.2,3.75,5.3,'win')],roof=(TILE,(.045,.048,.058)),edge=(.75,.75,.72))
    m((-1,16,-5,0),('flat',3.2),BR,[('t-',6.2,2.4,.8,2.4,'sh'),('t-',9.8,2.4,.8,2.4,'sh'),('s-',-2.1,2.4,.05,2.4,'garage')],edge=(.78,.78,.75))
    m((-1,30,8.4,14),('flat',2.75),BR,row('t+',4,3.6,3,1.6,.9,2.2),edge=(.78,.78,.75)); m((12.95,30,0,8.4),('flat',2.75),BR,row('t-',16,3.6,3,1.8,.9,2.2)+row('s+',2.5,3,2,1.8,.9,2.2),edge=(.78,.78,.75)); m((30,60,-20,30),('flat',3.3),BR,row('t-',32,3.2,3,1.6,.9,2.2)+[('s-',12,2.6,.05,2.3,'garage')],edge=(.78,.78,.75))
    m((16,30,-20,0),('flat',2.75),BR); m((-1,30,14,30),('flat',2.75),BR); solid(col,g); return 1

def white_bakery(g,M,DT,g0,zb,col):
    """bakery beside the square: white bungalow with a black gable and arched windows"""
    F=((66.64,-26.75),(.8859,.4638)); at=frame(*F); W=(BRICK_B,(1.0,.98,.94)); BK=(.035,.035,.038); ar=dict(arch=1,rise=.42,frame=(.80,.80,.78)); m=lambda *a,**k:mass(g,M,DT,g0,zb,F,*a,**k)
    m((-1,13.6,2.6,11.5),('t',(2.8,3.45),(7.0,4.75),(10.8,3.55)),W,[('s-',8.7,3.0,.62,2.85,'win',dict(frame=BK,lit=.1,sill=0)),('s-',4.0,.95,1.25,2.6,'win',ar),('t-',2.4,.95,1.25,2.6,'win',ar),('t-',5.2,.95,1.25,2.6,'win',ar),('t-',7.6,.95,1.25,2.6,'win',ar),('t+',4,1.4,1.1,2.4,'win'),('t+',9,1.4,1.1,2.4,'win')],roof=(METAL,(.10,.105,.11)),ov=.45,edge=BK)
    m((13.6,17,2.6,11.5),('flat',3.2),W,[('t+',15,1.4,1.0,2.3,'win')]); m((-1,23,-1,2.6),('flat',2.5),(BRICK_R,(.56,.42,.36)),[('s-',1.4,2.2,.05,2.2,'garage')]); m((17,23,2.6,11.5),('flat',2.5),(BRICK_R,(.56,.42,.36)),[('s+',8,2.4,.05,2.1,'garage')])
    R,Q,N=face(M,at(0,10.8),at(0,2.8),g0); fan(M,[Q(0,3.05,.06),Q(8,3.05,.06),Q(8,3.5,.06),Q(3.8,4.75,.06),Q(0,3.55,.06)],WOOD,BK,g0)
    awn(M,at,(-.05,10.7),(-.05,6.6),3.1,1.7,.35,(.10,.10,.105),g0)
    for k,z in enumerate((.6,.45,.3,.15)): prism(M,DT,rect(at,-1.5-.3*(k+1) if k else -1.5,-1.5-.3*k if k else 0,7.0,10.4) if k else rect(at,-1.5,0,5.2,10.6),zb,g0+z,CONCRETE,(.42,.42,.41),g0)
    for a,b in(((-1.45,7.0),(-1.45,5.3)),((-1.45,5.3),(-.05,5.3)),((-1.45,10.5),(-.05,10.5))):
        for h in(.55,.95): bar(M,at(*a),at(*b),g0+.6+h,g0+.6+h,.04,.05,PAINT,BK,g0)
        for p in(a,b): post(M,at(*p),g0+.5,g0+1.6,.05,PAINT,BK,g0)
        solid(col,[at(*a),at(*b)])
    solid(col,g); return 1

def business_hall(g,M,DT,g0,zb,col):
    """business units on the N15: cream concrete, two rows of windows, glazed end, small glass pyramid"""
    F=((-1062.56,1448.49),(.9807,-.1954)); at=frame(*F); C_=(CONCRETE,(.74,.70,.60)); f=dict(frame=DK_,lit=.2); D=dict(color=(.30,.31,.32))
    mass(g,M,DT,g0,zb,F,(-1,110,-1,74),('flat',6.4),C_,row('t-',2.6,3.4,17,2.5,4.3,5.6,**f)+row('t-',2.6,3.4,17,2.5,.9,2.5,**f)+row('t-',62.5,3.4,10,3.1,.4,2.9,**f)+row('t-',62.5,3.4,10,3.1,3.6,5.9,**f)+[('t+',s,4.2,.05,4.2,'garage',D) for s in(6,18,30,42,56,70,84,98)]+[('s+',t,4.2,.05,4.2,'garage',D) for t in(12,32,46,60)],roof=(GRAVEL,(.30,.30,.29)),edge=(.60,.57,.49))
    R,Q,N=face(M,at(0,0),at(96,0),g0); R(1,58,2.85,3.95,PAINT,(.58,.44,.13),.05); A=[at(28,1.2),at(33,1.2),at(33,6.2),at(28,6.2)]; T=P3(*at(30.5,3.7),g0+9.3)
    for i in range(4): a,b=A[i],A[(i+1)%4]; pane(M,[P3(*a,g0+6.6),P3(*b,g0+6.6),T],g0,.05); bar(M,a,b,g0+6.45,g0+6.45,.12,.2,PAINT,DK_,g0); bar(M,a,at(30.5,3.7),g0+6.6,g0+9.25,.07,.08,PAINT,DK_,g0)
    solid(col,g); return 1

BUILD={6546710:pharmacy,2251427:club_stand,                        # replaces the automatic building
    2250971:cafe,4117844:bresse,6012925:kosi,4545086:concrete_barn,2251130:tuinrama,5280958:grower_hall,7805097:grower_office,6012964:practice,5602899:gallery,4118754:tennis,3636291:windows_shop,5602952:bakery,2251196:old_pharmacy,4153531:corner_house,6012980:white_bakery,3636340:business_hall}
EXTRA={6408034:pallieter,4117556:stekke}                          # added to it
SITES={-2:((265,-208),club_main),-3:((184,-198),club_turf)}       # stand-alone, by position (x,z)

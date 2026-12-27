"""Pinned places as they look from the street: hand-built fronts and what stands before them.
Shares the helpers of landmarks.py and buildings.py (filled in at import time by buildings.py). Local frames: s left to right
along the front as seen from the street, t into the building; so t<0 is the forecourt. Signs are left blank on purpose."""
import math, random
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from landmarks import *
STEEL=(.42,.43,.44); GREY=(.34,.34,.33); RED=(.50,.03,.035); YEL=(.72,.50,.04); LAWN=(.17,.27,.055); BL=(.02,.10,.42); BTL=(.015,.075,.05)

class Fine:
    """mesh proxy that draws brick with thinner, longer courses"""
    def __init__(s,M,ku=.8,kv=1.7): s.M,s.ku,s.kv=M,ku,kv
    def add(s,P,N,UV,layer,*a): s.M.add(P,N,[(u*s.ku,v*s.kv) for u,v in UV] if layer<4 else UV,layer,*a)
    def quad(s,*a,**k): Mesh.quad(s,*a,**k)
    def box(s,*a,**k): Mesh.box(s,*a,**k)
def loc(at,pts): return orient(Polygon([at(*p) for p in pts]))
def arc(c,r,a0,a1,n): return [(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)),c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def block(M,at,s0,s1,t0,t1,z0,z1,lay,tint,g0): prism(M,M,rect(at,s0,s1,t0,t1),g0+z0,g0+z1,lay,tint,g0,under=z0>.05)
def curve(M,at,c,r,a0,a1,z0,z1,lay,tint,g0,n=6):
    p=[at(*q) for q in arc(c,r,a0,a1,n)]
    for a,b in zip(p,p[1:]): M.quad(P3(*a,g0+z0),P3(*b,g0+z0),P3(*b,g0+z1),P3(*a,g0+z1),lay,tint,g0)
def curvewin(M,DT,at,c,r,a0,a1,z0,z1,g0,parts=2,frame=WHITE):
    curve(M,at,c,r+.02,a0,a1,z0,z1,PAINT,frame,g0); w=(a1-a0)/parts; m=math.degrees(.07/r)
    for i in range(parts): curve(M,at,c,r+.035,a0+i*w+m,a0+(i+1)*w-m,z0+.07,z1-.07,GLASS,(.2,.4,.1),g0,4)
def roofto(M,at,eave,z,ridge,lay,tint,g0):
    """roof from an eaves line (counter-clockwise, local) up to one or two ridge points (s,t,z)"""
    near=lambda p:min(ridge,key=lambda q:math.hypot(p[0]-q[0],p[1]-q[1])); P=lambda q:P3(*at(q[0],q[1]),g0+(q[2] if len(q)>2 else z))
    for a,b in zip(eave,eave[1:]+eave[:1]):
        if math.dist(a,b)<.01: continue
        k,l=near(a),near(b); fan(M,[P(a),P(b),P(l)]+([P(k)] if k is not l else []),lay,tint,g0)
# ---------- things on the forecourt, standing on the ground there
def grassbed(DT,at,s0,s1,t0,t1,h,g0,dens=9,tint=LAWN,seed=1,kerb=None,M=None):
    """clumps of ornamental grass"""
    r=random.Random(seed); n=int(abs((s1-s0)*(t1-t0))*dens)
    if kerb:
        for a,b,c,d in((s0,s1,t0,t0+.06),(s0,s1,t1-.06,t1),(s0,s0+.06,t0,t1),(s1-.06,s1,t0,t1)): y=ground(*at((a+b)/2,(c+d)/2)); prism(M or DT,M or DT,rect(at,a,b,c,d),y-.2,y+kerb,STONE,GREY,g0)
    y=[ground(*at(s0+(s1-s0)*i,t0+(t1-t0)*j)) for i in(0,1) for j in(0,1)]
    q=[P3(*at(s,t),y[k]+.04+(kerb or 0)*.6) for s,t,k in((s0,t0,0),(s1,t0,2),(s1,t1,3),(s0,t1,1))]; fan(M or DT,q,PAINT,(.055,.06,.025),g0)
    for _ in range(n):
        s,t=r.uniform(s0+.12,s1-.12),r.uniform(t0+.12,t1-.12); p=at(s,t); z=ground(*p); H=h*r.uniform(.75,1.15); a0=r.random()*6.28
        for i in range(7):
            a=a0+i*.9+r.uniform(-.3,.3); c,d=math.cos(a),math.sin(a); w=.035; o=H*r.uniform(.25,.6); hz=H*r.uniform(.75,1); f=lambda k,u,zz:P3(p[0]+c*o*k-d*u,p[1]+d*o*k+c*u,z+zz); sh=r.uniform(.7,1.25); tn=tuple(q_*sh for q_ in tint)
            A=[f(.1,-w,0),f(.1,w,0),f(.45,w*.8,hz*.72),f(.45,-w*.8,hz*.72)]; B=[f(.45,-w*.8,hz*.72),f(.45,w*.8,hz*.72),f(1,0,hz)]
            up=(0,1,0)
            for q_,ix in((A,[0,1,2,0,2,3,2,1,0,3,2,0]),(B,[0,1,2,2,1,0])): DT.add(q_,up,[(0,0)]*len(q_),PAINT,tn,ix,g0)
def pot(M,at,s,t,r,h,tint,g0,n=8):
    p=at(s,t); y=ground(*p); f=lambda k,rr,z:P3(p[0]+rr*math.cos(k*2*math.pi/n),p[1]+rr*math.sin(k*2*math.pi/n),y+z)
    for k in range(n): M.quad(f(k,r*.75,-.05),f(k+1,r*.75,-.05),f(k+1,r,h),f(k,r,h),PAINT,tint,g0)
    M.add([P3(*p,y+h-.03)]+[f(k,r,h-.03) for k in range(n)],(0,1,0),[(0,0)]*(n+1),PAINT,(.05,.035,.02),[q for k in range(n) for q in(0,1+k,1+(k+1)%n)],g0)
def bush(DT,at,s,t,z0,r,h,tint,g0,seed=1,cone=False):
    """leafy bush or small conifer of loose blades"""
    R=random.Random(seed); p=at(s,t); y=ground(*p)+z0
    for i in range(int(150*max(.6,h))):
        u=R.random(); k=(1-u)**.8+.06 if cone else math.sqrt(max(.05,1-(2*u-1)**2)); a=R.random()*6.283; rr=r*k*R.uniform(.72,1); q=np.array(P3(p[0]+rr*math.cos(a),p[1]+rr*math.sin(a),y+u*h)); n=np.array([math.cos(a),.35,-math.sin(a)]); e=np.array([R.uniform(-1,1),R.uniform(-.6,1),R.uniform(-1,1)]); e=e/np.linalg.norm(e)*R.uniform(.09,.15); f=np.cross(n,e); sh=R.uniform(.55,1.3)*(.6+.4*k if not cone else 1)
        DT.add([tuple(q-e),tuple(q+f*.55),tuple(q+e),tuple(q-f*.55)],n/np.linalg.norm(n),[(0,0)]*4,PAINT,tuple(c*sh for c in tint),[0,1,2,0,2,3,2,1,0,3,2,0],g0)
def potted(M,DT,at,s,t,h,r,g0,pt=(.03,.03,.032),tint=(.06,.13,.03),cone=True,seed=1): pot(M,at,s,t,max(.2,r*.75),.42,pt,g0); bush(DT,at,s,t,.38,r,h,tint,g0,seed,cone)
def board(M,at,s,t,w,h,tint,g0,z=.0,dt=0,ds=1,frame=(.05,.05,.05),d=.05):
    """upright panel with a rim, ds,dt = its direction"""
    L=math.hypot(ds,dt); u=(ds/L*w/2,dt/L*w/2); a,b=at(s-u[0],t-u[1]),at(s+u[0],t+u[1]); y=ground(*at(s,t))+z; bar(M,a,b,y,y,d,h,PAINT,frame,g0); q=lambda k:(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k); bar(M,q(.06),q(.94),y+.06,y+.06,d+.02,h-.12,PAINT,tint,g0)
def aboard(M,at,s,t,w,h,tint,g0,**k):
    board(M,at,s,t,w,h,tint,g0,**k); board(M,at,s,t+.28,w,h*.96,tint,g0,**k)
def hedgebox(M,DT,at,s0,s1,t0,t1,h,tint,g0,seed=1):
    """clipped hedge in another colour than the green ones of nature.py"""
    R=random.Random(seed); y=ground(*at((s0+s1)/2,(t0+t1)/2)); prism(M,M,rect(at,s0+.07,s1-.07,t0+.07,t1-.07),y-.2,y+h-.06,PAINT,tuple(c*.7 for c in tint),g0); A=2*h*(s1-s0+t1-t0)+(s1-s0)*(t1-t0)
    o_=at(0,0); wn=lambda ds,dt:(lambda q:(q[0]-o_[0],.35,o_[1]-q[1]))(at(ds,dt))
    for _ in range(int(A*110)):
        k=R.random()*A; s,t,z=R.uniform(s0,s1),R.uniform(t0,t1),R.uniform(.02,h); lt=0; nn=(R.uniform(-.5,.5),.8,R.uniform(-.5,.5))
        if k<(s1-s0)*(t1-t0): z=h-R.random()*.06; lt=1
        elif k<(s1-s0)*(t1-t0)+2*h*(s1-s0): t=R.choice((t0,t1)); nn=wn(0,1 if t==t1 else -1)
        else: s=R.choice((s0,s1)); nn=wn(1 if s==s1 else -1,0)
        q=np.array(P3(*at(s,t),y+z)); e=np.array([R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)]); e=e/np.linalg.norm(e)*.075; f=np.cross(e,[R.uniform(-1,1),1,R.uniform(-1,1)]); f=f/np.linalg.norm(f)*.05; sh=R.uniform(.6,1.35)
        DT.add([tuple(q-e),tuple(q+f),tuple(q+e),tuple(q-f)],tuple(np.array(nn)/np.linalg.norm(nn)),[(0,0)]*4,PAINT,tuple(c*(.75+.25*sh)*(1 if lt else .5+.4*z/h) for c in tint),[0,1,2,0,2,3,2,1,0,3,2,0],g0)
def signpanel(M,at,s,t,w,z0,z1,tint,g0,ds=1,dt=0,pc=STEEL,back=(.06,.06,.06)):
    L=math.hypot(ds,dt); y=ground(*at(s,t))
    for k in(-.5,.5): post(M,at(s+ds/L*w*k,t+dt/L*w*k),y-.2,y+z1+.05,.08,PAINT,pc,g0)
    board(M,at,s,t,w,z1-z0,tint,g0,z=z0,ds=ds,dt=dt,frame=back)
def feather(M,at,s,t,h,tint,g0,ds=1,dt=0):
    """beach flag"""
    p=at(s,t); y=ground(*p); q=at(s+ds,t+dt); L=math.dist(p,q); e=((q[0]-p[0])/L,(q[1]-p[1])/L); post(M,p,y-.05,y+h,.035,PAINT,(.12,.12,.12),g0); f=lambda u,z:P3(p[0]+e[0]*u,p[1]+e[1]*u,y+z*h); fan(M,[f(.03,.2),f(.62,.26),f(.68,.62),f(.55,.86),f(.3,.985),f(.03,1)],PAINT,tint,g0,True); prism(M,M,rect(lambda a,b:(p[0]+a,p[1]+b),-.3,.3,-.3,.3),y,y+.06,PAINT,(.05,.05,.05),g0)
def flagpole(M,at,s,t,h,cols,g0,w=1.4,hh=2.2,ds=1,dt=.25):
    p=at(s,t); y=ground(*p); post(M,p,y-.1,y+h,.08,PAINT,WHITE,g0); q=at(s+ds,t+dt); L=math.dist(p,q); e=((q[0]-p[0])/L,(q[1]-p[1])/L); n=len(cols)
    for i,c in enumerate(cols): a,b=.06+w*i/n,.06+w*(i+1)/n; fan(M,[P3(p[0]+e[0]*u,p[1]+e[1]*u,y+z) for u,z in((a,h-hh-a*.12),(b,h-hh-b*.12),(b,h-.1-b*.12),(a,h-.1-a*.12))],PAINT,c,g0,True)
def bollard(M,at,s,t,g0,h=.95,band=RED): p=at(s,t); y=ground(*p); post(M,p,y-.1,y+h,.13,PAINT,(.03,.03,.032),g0); post(M,p,y+h*.78,y+h*.86,.14,PAINT,band,g0)
def rail(M,pts,at,h,g0,tint=(.04,.04,.045),mids=(.5,),col=None,step=2.0):
    for a,b in zip(pts,pts[1:]):
        A,B=at(*a),at(*b); L=math.dist(A,B); n=max(1,round(L/step)); q=[(A[0]+(B[0]-A[0])*i/n,A[1]+(B[1]-A[1])*i/n) for i in range(n+1)]
        for p in q: y=ground(*p); post(M,p,y-.1,y+h,.05,PAINT,tint,g0)
        for p,r in zip(q,q[1:]):
            for k in(1,*mids): bar(M,p,r,ground(*p)+h*k-.05,ground(*r)+h*k-.05,.05,.05,PAINT,tint,g0)
        if col is not None: solid(col,[A,B])
def stone(M,at,s0,s1,t0,t1,h,g0,lay=None,tint=(.42,.41,.39)): y=ground(*at((s0+s1)/2,(t0+t1)/2)); prism(M,M,rect(at,s0,s1,t0,t1),y-.2,y+h,STONE if lay is None else lay,tint,g0)
def paving(M,at,s0,s1,t0,t1,lay,tint,g0,lift=.03):
    """thin coloured surface over a forecourt that is already hard ground"""
    a,b=max(1,round(abs(s1-s0))),max(1,round(abs(t1-t0))); G=lambda i,j:(lambda p:P3(*p,ground(*p)+lift))(at(s0+(s1-s0)*i/a,t0+(t1-t0)*j/b))
    for i in range(a):
        for j in range(b): x,y=(s1-s0)/a,(t1-t0)/b; M.quad(G(i,j),G(i+1,j),G(i+1,j+1),G(i,j+1),lay,tint,g0,uv=[(i*x,j*y),(i*x+x,j*y),(i*x+x,j*y+y),(i*x,j*y+y)])
def W(s0,s1,z0,z1,g0,off=0,**k): return dict(s0=s0-off,s1=s1-off,z0=g0+z0,z1=g0+z1,kind='win',**{**dict(frame=WHITE,lit=.12),**k})
def D(s0,s1,z0,z1,g0,color,off=0,**k): return dict(s0=s0-off,s1=s1-off,z0=g0+z0,z1=g0+z1,kind=k.pop('kind','door'),color=color,**k)
def posters(R,items):
    """blank coloured sheets behind the glass: (s0,s1,z0,z1,tint)"""
    for i,(a,b,c,d,t) in enumerate(items): R(a,b,c,d,PAINT,t,.03+.012*i)
def shutterbox(R,s0,s1,z,h=.22): R(s0,s1,z,z+h,PAINT,WHITE,.09)

# ---------- pharmacy
PH=((-39.61,394.59),(.1912,-.9815))                     # s 0 north (left) .. 9.8 south, t 0 street front .. 19.8
def pharmacy2(g,M0,DT0,g0,zb,col):
    M,DT=Fine(M0),Fine(DT0); at=frame(*PH); BR=(BRICK_B,(.36,.205,.165)); BK=(PAINT,(.014,.015,.017)); GL=dict(frame=BLACK,lit=.05,sill=0,bars=0); w=lambda a,b,c,d,**k:W(a,b,c,d,g0,**{**GL,**k}); L=9.8
    # rect() edges: 0 street front, 1 south side, 2 back, 3 north side
    prism(M,DT,rect(at,0,L,.5,19.84),zb,g0+2.75,*BK,g0,opens={0:[w(2.2,4.85,.12,2.68,depth=.05),w(5.3,7.05,.05,2.68,depth=.75),w(7.15,9.74,.12,2.68,depth=.05)],1:[w(.06,2.6,.12,2.68,depth=.05),w(6,8.2,.05,2.4),w(12,14.2,.05,2.4)],3:[w(5,5.9,1.6,2.4)]})
    cap(M,rect(at,0,L,0,.5),g0+2.75,*BK,g0,False)
    prism(M,DT,rect(at,0,2.5,0,3.4),g0+2.75,g0+5.8,*BR,g0,BK)                                          # tall part left of the terrace
    prism(M,DT,rect(at,2.5,L,0,.3),g0+2.75,g0+4.4,*BR,g0,BK); prism(M,DT,rect(at,L-.3,L,.3,3.4),g0+2.75,g0+4.4,*BR,g0,BK)
    cap(M,rect(at,2.5,L-.3,.3,3.4),g0+3.0,GRAVEL,(.3,.3,.29),g0)
    prism(M,DT,rect(at,0,L,3.4,19.84),g0+2.75,g0+7.2,*BR,g0,BK,opens={0:[w(2.7,5.8,3.05,5.0,bars=1),w(6.0,9.6,3.05,5.0,bars=2),w(4.6,8.4,6.0,6.65,bars=2)],1:[w(.4,5.4,3.05,5.0,bars=2),w(9,11.6,3.2,5.2)],2:[w(1.5,4,2.95,5.2),w(5.6,8,2.95,5.2)],3:[w(4,5,3.6,5.2),w(10,11.4,3.6,5.2)]})
    R,Q,N=face(M,at(0,3.4),at(L,3.4),g0); R(2.5,L,5.0,5.25,*BK,.03)
    for a,b,c,d in((0,L-.65,0,.95),(0,3.5,.95,3.4),(L-1.5,L-.65,.95,3.4)): prism(M,DT,rect(at,a,b,c,d),g0+5.8,g0+6.7,*BR,g0,BK,True)     # frame round the roof opening
    prism(M,DT,rect(at,1.9,L-.65,.35,.6),g0+6.7,g0+7.2,*BR,g0,BK); prism(M,DT,rect(at,L-.9,L-.65,.6,3.4),g0+6.7,g0+7.2,*BR,g0,BK); prism(M,DT,rect(at,1.9,2.15,.6,3.4),g0+6.7,g0+7.2,*BR,g0,BK)
    for a,b in((2.5,3.5),(L-1.5,L-1.4)):                                                              # black linings of the opening
        x=b if a<5 else a; A,B=at(x+(.01 if a<5 else -.01),3.4),at(x+(.01 if a<5 else -.01),.95); q=(B,A) if a<5 else (A,B); M.quad(P3(*q[0],g0+5.8),P3(*q[1],g0+5.8),P3(*q[1],g0+6.72),P3(*q[0],g0+6.72),*BK,g0)
    cap(M,rect(at,.3,L-.3,3.7,19.5),g0+7.205,GRAVEL,(.22,.22,.215),g0)
    R,Q,N=face(M,at(0,.45),at(L,.45),g0); W_=(.78,.78,.76)
    posters(R,[(2.26,4.79,1.98,2.62,W_)]); posters(R,[(2.26,4.79,.16,.66,W_),(2.8,3.75,.70,1.95,(.55,.42,.33)),(3.75,4.6,.70,1.95,(.10,.11,.12)),(2.9,3.3,1.25,1.75,(.62,.44,.35)),(2.32,2.75,.72,1.2,(.60,.48,.05)),(3.7,4.5,2.12,2.5,(.05,.28,.52))])
    for k in range(4): R(2.45+k*.6,2.85+k*.6,.26,.56,PAINT,(.05,.22,.50),.06)
    posters(R,[(7.75,8.45,.15,1.7,(.70,.69,.66)),(8.5,9.15,1.05,1.75,(.72,.70,.68)),(8.5,9.1,.35,1.0,(.72,.17,.04)),(7.95,8.25,.15,.75,(.62,.15,.04))]); R(7.2,9.7,2.5,2.56,PAINT,(.75,.55,.2),.02)
    R(5.25,5.32,.05,2.7,*BK,.04)
    P=face(M,at(0,1.25),at(L,1.25),g0)[0]; P(5.32,5.42,.05,2.65,*BK,.05); P(6.52,6.62,.05,2.65,*BK,.05); P(6.62,7.02,.05,2.65,*BK,.04); P(5.42,6.52,2.08,2.2,*BK,.05); P(6.74,6.92,1.3,1.6,PAINT,(.5,.5,.48),.06); P(5.42,6.52,.05,.18,*BK,.05)
    for i,c in enumerate(((.012,.012,.014),(.78,.55,.03),(.60,.03,.035))):                             # flag above the door
        a,b=5.05+i*.42,5.05+(i+1)*.42; fan(M,[Q(a,2.2-.03*i,.30+.05*(i%2)),Q(b,2.17-.03*i,.30+.05*((i+1)%2)),Q(b,3.02,.52+.05*((i+1)%2)),Q(a,3.05,.52+.05*(i%2))],PAINT,c,g0,True)
    solid(col,g)
    # forecourt: clinkers, concrete path, planters with grass, cross on its mast
    paving(M0,at,-1.0,12.4,-7.6,-1.55,BRICK_R,(.50,.36,.31),g0); paving(M0,at,4.95,7.05,-2.4,.5,CONCRETE,(.40,.41,.42),g0,.045)
    grassbed(DT0,at,-1.2,4.7,-1.5,-.15,.62,g0,11,seed=4,kerb=.16,M=M0); grassbed(DT0,at,7.2,11.0,-1.5,-.15,.62,g0,11,seed=5,kerb=.16,M=M0); grassbed(DT0,at,12.5,15.4,-6.8,-1.2,.85,g0,6,tint=(.20,.27,.07),seed=6)
    for a,b in((-1.2,4.7),(7.2,11.0)): solid(col,rect(at,a,b,-1.5,-.15))
    p=(14.0,-2.2); y=ground(*at(*p)); post(M0,at(*p),y-.2,y+5.9,.26,*BK,g0); bar(M0,at(14.0,-2.2),at(14.0,-4.2),y+5.65,y+5.65,.24,.26,*BK,g0); GR=(.04,.70,.20)
    cr=lambda a,b,z0,z1,w,c:bar(M0,at(14.0,a),at(14.0,b),y+z0,y+z0,w,z1-z0,PAINT,c,g0)
    for k,c in((.0,GR),(.07,BLACK)): cr(-4.95+k,-4.35-k,4.45+k,6.65-k,.20+k*.4,c); cr(-5.65+k,-3.65-k,5.2+k,5.9-k,.21+k*.4,c)
    for a in(-5.3,-4.95,-4.6,-4.25): cr(a,a+.2,5.4,5.7,.27,GR)
    solid(col,rect(at,13.85,14.15,-2.35,-2.05))
    for i in range(17): a=-1.6; bar(DT0,at(a,-5.5+i*.55),at(a,-5.0+i*.55),ground(*at(a,-5.5+i*.55)),ground(*at(a,-5+i*.55)),.07,1.7,WOOD,(.16,.105,.065),g0)       # wattle fence
    solid(col,[at(-1.6,-5.5),at(-1.6,4)]); return 1

# ---------- night shop on the corner of the square
PR=((52.30,1.10),(-.8761,-.4822))
def prince(g,M0,DT0,g0,zb,col):
    M,DT=Fine(M0,1,1.15),Fine(DT0,1,1.15); at=frame(*PR); BR=(BRICK_R,(.50,.24,.19)); CR=(PAINT,(.80,.77,.68)); TL=(TILE,(.035,.045,.075)); BN=(.13,.06,.03); PL=(CONCRETE,(.42,.41,.39))
    c1,r1=(4.31,1.31),1.31; A1=arc(c1,r1,-90,0,8); P1=[(0,0)]+A1+[(5.69,5.9),(0,5.9)]; k=len(A1)                 # edges: 0 front, 1..8 curve, 9 side street
    shop=lambda a,b,o=0:dict(W(a,b,.68,2.56,g0,o),frame=BN,bars=1,transom=1); up=lambda a,b,o=0:W(a,b,4.05,5.35,g0,o,bars=1,lit=.75)
    prism(M,DT,loc(at,P1),zb,g0+6.05,*BR,g0,opens={0:[shop(.42,3.25),up(.8,2.9)],k:[shop(1.62,4.25,1.31),up(1.8,3.95,1.31)]})
    E=[(0,-.42)]+arc(c1,r1+.42,-90,0,8)+[(6.12,6.0),(0,6.0)]; prism(M,DT,loc(at,E),g0+6.0,g0+6.42,*CR,g0,under=True); roofto(M,at,E,6.42,[(2.7,3.1,8.75)],*TL,g0)
    R,Q,N=face(M,at(0,0),at(4.31,0),g0); S,QS,_=face(M,at(5.62,1.31),at(5.69,5.9),g0)
    for f,a,b in((R,0,4.31),(S,0,4.4)):
        n=round((b-a)/1.1); f(a,b,-.2,.62,*PL,.035); [f(a+(b-a)*i/n-.012,a+(b-a)*i/n+.012,-.2,.62,PAINT,(.16,.16,.155),.042) for i in range(1,n)]
    curve(M,at,c1,r1+.035,-90,-78,-.2,.62,*PL,g0,2)
    for f,o in((R,0),(S,1.31)):
        f(.42 if not o else 1.62-o,3.25 if not o else 4.25-o,2.56,2.7,PAINT,BN,.07); f(1.15 if not o else 2.2-o,2.45 if not o else 3.6-o,2.62,2.70,PAINT,(.9,.9,.86),.14)
    R(.68,2.86,2.9,3.36,PAINT,WHITE,.05); R(.71,2.83,2.93,3.33,PAINT,BL,.06); R(3.5,3.78,3.75,4.08,PAINT,(.60,.025,.03),.13); R(.2,.25,3.15,3.7,PAINT,WHITE,.05)
    for f,o in((R,0),(S,1.31)):                                                                       # goods and posters behind the glass
        x=.55 if not o else 1.75-o
        for i,c in enumerate(((.10,.10,.11),(.28,.05,.04),(.08,.10,.16),(.30,.24,.10),(.09,.09,.10))): f(x+i*.52,x+i*.52+.44,.76,1.15+.18*((i*3)%4),PAINT,c,.012-.0)
    curve(M,at,c1,r1+.03,-78,-4,.14,2.62,PAINT,WHITE,g0,7); curve(M,at,c1,r1+.045,-74,-56,.95,2.52,GLASS,(.2,.4,.12),g0,2); curve(M,at,c1,r1+.045,-46,-12,.85,2.45,GLASS,(.3,.4,.15),g0,3)
    curve(M,at,c1,r1+.05,-52.5,-51,.14,2.62,PAINT,(.25,.25,.24),g0,1); curve(M,at,c1,r1+.05,-46,-22,.30,.72,PAINT,(.70,.70,.68),g0,2); curve(M,at,c1,r1+.055,-68,-60,1.1,1.8,PAINT,(.5,.32,.05),g0,1); curve(M,at,c1,r1+.055,-40,-20,1.5,2.0,PAINT,(.55,.08,.06),g0,2)
    curve(M,at,c1,r1+.12,-80,-22,2.76,3.36,PAINT,(.78,.78,.76),g0,6); curve(M,at,c1,r1+.125,-76,-26,2.92,3.2,PAINT,(.62,.60,.58),g0,5)
    prism(M,DT,loc(at,[c1]+arc(c1,r1+.5,-84,2,8)),zb,g0+.14,*PL,g0)
    curvewin(M,DT,at,c1,r1,-83,-52,4.05,5.35,g0,1); curvewin(M,DT,at,c1,r1,-38,-6,4.05,5.35,g0,1); curve(M,at,c1,r1+.03,-52,-38,4.05,5.35,TILE,(.03,.04,.07),g0,2); curve(M,at,c1,r1+.08,-86,-2,3.95,4.04,STONE,(.30,.31,.32),g0)
    a=math.radians(-16); f=lambda r:at(c1[0]+r*math.cos(a),c1[1]+r*math.sin(a)); bar(M,f(r1+.08),f(r1+.72),g0+3.45,g0+3.45,.12,2.0,PAINT,WHITE,g0); bar(M,f(r1+.11),f(r1+.69),g0+3.5,g0+3.5,.14,1.9,PAINT,BL,g0)
    block(M0,at,5.68,6.0,3.95,4.75,2.95,3.55,PAINT,(.78,.78,.75),g0); face(M,at(6.0,3.95),at(6.0,4.75),g0)[0](.08,.55,3.0,3.5,PAINT,(.10,.10,.10),.01)
    # lower wing along the side street, with its own rounded corner and dormer
    c2,r2=(5.80,7.35),1.65; A2=arc(c2,r2,-90,-2,8); P2=A2+[(7.50,12.6),(0,12.6),(0,5.7)]; e=lambda t:t-A2[-1][1]
    prism(M,DT,loc(at,P2),zb,g0+2.95,*BR,g0,opens={8:[W(e(7.5),e(9.35),.92,2.32,g0,bars=2,lit=.1),D(e(10.25),e(11.1),.05,2.3,g0,(.80,.80,.78))]})
    E=arc(c2,r2+.38,-90,-2,8)+[(7.88,12.95),(-.1,12.95),(-.1,5.4)]; prism(M,DT,loc(at,E),g0+2.92,g0+3.2,PAINT,WHITE,g0,under=True); roofto(M,at,E,3.2,[(4.0,8.3,6.55),(4.0,11.0,6.55)],*TL,g0)
    curvewin(M,DT,at,c2,r2,-64,-34,.92,2.32,g0,1); curvewin(M,DT,at,c2,r2,-30,-4,.92,2.32,g0,1); curve(M,at,c2,r2+.09,-68,0,.82,.91,STONE,(.30,.31,.32),g0); curve(M,at,c2,r2+.03,-88,-2,-.2,.2,*PL,g0)
    T=face(M,at(7.45,7.3),at(7.5,12.6),g0)[0]; T(0,5.3,-.2,.2,*PL,.03); T(2.25,2.6,1.05,1.4,PAINT,(.55,.55,.54),.14); T(2.55,2.65,1.65,1.8,PAINT,(.7,.55,.05),.05)
    prism(M,DT,rect(at,4.2,6.75,7.6,10.6),g0+3.3,g0+5.62,*BR,g0,opens={1:[W(.62,2.75,3.85,5.35,g0,bars=1,lit=.6)]}); prism(M,DT,rect(at,3.9,7.15,7.25,10.95),g0+5.6,g0+5.84,PAINT,WHITE,g0,under=True)
    mass(g,M,DT,g0,zb,PR,(-13,7.6,12.6,18),('flat',2.75),BR,[('s+',13.4,.9,.05,2.3,'win',dict(sill=0)),('s+',14.55,1.2,.75,2.3,'win'),('t+',-6,2.2,.05,2.1,'garage')],edge=(.05,.05,.06),roof=FLAT_D)
    mass(g,M,DT,g0,zb,PR,(-1,5.6,5.9,12.6),('flat',2.7),BR,roof=FLAT_D)
    for s,t in((3.2,-4.0),(6.9,-1.3),(8.6,2.2)): bollard(M0,at,s,t,g0)
    aboard(M0,at,7.0,.9,.55,1.0,(.06,.30,.52),g0,ds=.7,dt=.7); solid(col,g); return 1

# ---------- corner cafe
JE=((-5.71,35.33),(-.0567,.9984))
def jeanne(g,M0,DT0,g0,zb,col):
    M,DT=Fine(M0,1,1.15),Fine(DT0,1,1.15); at=frame(*JE); BR=(BRICK_R,(.60,.38,.31)); DB=(.09,.035,.02); m=lambda *a,**k:mass(g,M,DT,g0,zb,JE,*a,**k); L=6.62
    m((-.5,7.2,-1,8.45),('t',(0,6.05),(4.2,9.0),(8.45,6.05)),BR,[('t-',1.72,2.3,3.6,4.9,'sh'),('t-',5.12,2.3,3.6,4.9,'sh'),('t-',2.28,3.35,.88,2.5,'win',dict(frame=DB,lit=.85,bars=0)),('t-',5.68,.95,.16,2.4,'door',dict(color=DB)),('t+',2,1.6,3.6,4.8,'win'),('s-',3,.9,3.7,4.7,'win')],roof=(TILE,(.055,.058,.065)),edge=(.20,.21,.21))
    m((-.5,7.2,8.45,25),('flat',3.1),BR,[('s-',10.5,1.4,.9,2.2,'win'),('t+',5,1.6,.9,2.2,'win')],roof=FLAT_D)
    R,Q,N=face(M,at(0,0),at(L,0),g0); PL=(CONCRETE,(.56,.55,.53))
    for a,b in((0,5.2),(6.16,L)): R(a,b,-.2,.42,*PL,.03)
    for i in range(1,5): R(i*1.04-.01,i*1.04+.01,-.2,.42,PAINT,(.2,.2,.2),.036)
    R(0,L,5.66,6.02,BRICK_R,(.62,.20,.15),.012); shutterbox(R,.62,3.95,2.32,.2)
    R(.68,3.88,.98,2.32,PAINT,(.50,.53,.58),-.12)
    for i in range(32): R(.70+i*.1,.735+i*.1,.98,2.32,PAINT,(.62,.65,.70) if i%3 else (.36,.39,.44),-.11)
    R(5.38,5.98,1.25,2.2,GLASS,(.3,.4,.2),-.15); R(4.62,4.95,1.12,1.3,PAINT,(.5,.5,.48),.05); R(.05,.14,-.1,6.0,PAINT,(.25,.27,.28),.10); R(5.6,5.66,2.55,2.9,PAINT,(.6,.6,.58),.04)
    P=face(M,at(5.75,0),at(5.75,-1),g0)[1]; o=[P(.42+.36*math.cos(q),3.25+.42*math.sin(q),.0) for q in np.linspace(0,2*math.pi,13)[:-1]]; fan(M,o,PAINT,(.80,.80,.78),g0,True)
    for d in(.03,-.03): o=[P(.42+.24*math.cos(q),3.2+.24*math.sin(q),d) for q in np.linspace(0,2*math.pi,11)[:-1]]; fan(M,o,PAINT,(.75,.22,.03),g0,True)
    prism(M,DT,rect(at,5.1,6.25,-.35,0),zb,g0+.15,STONE,(.33,.33,.32),g0)
    for s in(1.9,4.6):                                                                               # rooflights
        z=lambda t:6.05+t*2.95/4.2+.12; fan(M,[P3(*at(a,t),g0+z(t)) for a,t in((s-.4,1.0),(s+.4,1.0),(s+.4,1.9),(s-.4,1.9))],PAINT,(.10,.10,.11),g0); fan(M,[P3(*at(a,t),g0+z(t)+.03) for a,t in((s-.32,1.08),(s+.32,1.08),(s+.32,1.82),(s-.32,1.82))],GLASS,(.3,.4,.05),g0)
    solid(col,g); return 1

# ---------- butcher
BU=((-19.19,146.14),(-.1657,.9862))
def butcher(g,M,DT,g0,zb,col):
    at=frame(*BU); PT=(PLASTER,(.80,.80,.78)); m=lambda *a,**k:mass(g,M,DT,g0,zb,BU,*a,**k); BKF=dict(frame=(.09,.09,.095),lit=.2,sill=0)
    m((-1,11,-1,11.12),('t',(0,5.75),(5.5,8.7),(11.1,5.75)),PT,[('t-',1.85,2.8,3.65,5.2,'sh'),('t-',3.68,.8,3.05,5.2,'sh'),('t-',5.28,2.3,3.65,5.2,'sh'),('t-',1.66,2.45,.3,2.5,'win',dict(BKF,bars=0)),('t-',3.45,1.05,.05,2.5,'win',dict(BKF,bars=0)),('t-',5.2,2.4,.3,2.5,'win',dict(BKF,bars=0)),('s+',5,1.4,3.7,5.0,'sh'),('t+',3,1.6,3.7,5.0,'win'),('t+',7,1.6,3.7,5.0,'win')],roof=(TILE,(.060,.064,.070)),edge=(.055,.058,.06))
    m((-1,11,11.12,19),('flat',3.1),PT,[('t+',3.5,1.0,.05,2.1,'door'),('s+',13,1.4,1.0,2.2,'win')],roof=FLAT_D)
    R,Q,N=face(M,at(0,0),at(9.74,0),g0); R(0,.42,-.2,.32,PLASTER,(.62,.62,.60),.02); R(6.45,9.74,-.2,.32,PLASTER,(.62,.62,.60),.02); R(.38,6.48,5.2,5.34,PAINT,WHITE,.10)
    RD=(.45,.03,.03); posters(R,[(.92,2.8,.65,1.75,RD),(4.15,6.3,.65,1.75,RD),(.46,.86,.4,2.4,(.72,.75,.68)),(.52,.8,1.7,2.1,(.08,.42,.15)),(.52,.8,.9,1.3,(.08,.42,.15)),(1.1,2.6,.95,1.0,(.75,.72,.66)),(4.3,6.1,.95,1.0,(.75,.72,.66))])
    awn(M,at,(-.55,0),(6.75,0),2.95,1.7,.45,(.055,.056,.058),g0); R(-.05,6.5,2.9,3.02,PAINT,(.05,.05,.05),.12)
    prism(M,DT,rect(at,3.2,6.6,-.75,0),g0+3.0,g0+3.1,CONCRETE,(.6,.6,.58),g0,under=True)
    for z in(3.9,): bar(M,at(3.2,-.72),at(6.6,-.72),g0+z,g0+z,.05,.05,PAINT,WHITE,g0); [bar(M,at(s,-.72),at(s,0),g0+z,g0+z,.05,.05,PAINT,WHITE,g0) for s in(3.22,6.58)]
    for i in range(27): post(DT,at(3.22+i*3.36/26,-.72),g0+3.1,g0+3.92,.022,PAINT,WHITE,g0)
    for i,c in enumerate(((.02,.02,.022),(.62,.50,.28),(.62,.04,.04))): R(3.65+i*.72,4.35+i*.72,3.2,3.9,PAINT,c,.76)
    block(M,at,-.3,-.02,.1,.8,3.6,4.2,PAINT,(.76,.76,.73),g0); R(.02,.3,1.0,1.5,PAINT,(.22,.23,.24),.12)
    for s,k in((2.6,1),(4.45,2)): p=at(s,-.55); y=ground(*p); post(M,p,y-.05,y+.8,.32,PAINT,(.52,.42,.30),g0); bush(DT,at,s,-.55,.75,.33,.6,(.07,.14,.04),g0,k)
    aboard(M,at,3.4,-1.35,.7,1.2,(.03,.035,.04),g0,frame=(.30,.30,.30)); rail(M,[(6.9,-1.0),(9.7,-1.0)],at,.85,g0,mids=(),col=col)
    feather(M,at,8.0,-1.7,2.5,(.03,.08,.45),g0); feather(M,at,10.6,-4.6,3.0,RED,g0); aboard(M,at,11.4,-5.2,.65,1.25,(.60,.16,.28),g0,frame=(.10,.55,.10))
    for i in range(9): bar(DT,at(-1.6,-1+i*1.6),at(-1.6,.55+i*1.6),ground(*at(-1.6,-1+i*1.6)),ground(*at(-1.6,.55+i*1.6)),.06,1.8,WOOD,(.30,.20,.12),g0)
    solid(col,g); solid(col,[at(-1.6,-1),at(-1.6,13)]); return 1

# ---------- chip shop
FR=((182.16,69.21),(-.8634,-.5045))
def fritschuur(g,M,DT,g0,zb,col):
    at=frame(*FR); PT=(PLASTER,(.84,.84,.82)); DK=(BRICK_D,(.30,.29,.29)); TB=(.105,.095,.085); L=5.57; f=dict(frame=(.10,.105,.11),lit=.35)
    prism(M,DT,rect(at,0,L,0,18.3),zb,g0+3.3,*PT,g0,FLAT_D,opens={0:[W(1.05,2.2,.85,2.2,g0,bars=1,**f),W(3.25,5.1,.05,2.2,g0,bars=1,sill=0,**f)],1:[W(8,9.2,1.0,2.1,g0,**f),D(12,13,.05,2.1,g0,(.2,.2,.2))],2:[D(2,3,.05,2.1,g0,(.2,.2,.2))]})
    prism(M,DT,rect(at,-3.39,0,1.39,18.3),zb,g0+4.0,*DK,g0,FLAT_D,opens={3:[W(5,6.2,1.0,2.1,g0,**f)]})
    prism(M,DT,rect(at,-.12,L+.12,-.6,18.4),g0+3.2,g0+4.05,WOOD,TB,g0,(PAINT,(.07,.07,.07)),True)
    R,Q,N=face(M,at(-.12,-.6),at(L+.12,-.6),g0)
    for i in range(7): R(0,L+.24,3.24+i*.115,3.25+i*.115,PAINT,(.03,.028,.026),.01)
    R,Q,N=face(M,at(0,0),at(L,0),g0); R(0,3.2,-.2,.32,PAINT,(.13,.17,.23),.02); R(5.15,L,-.2,.32,PAINT,(.13,.17,.23),.02); shutterbox(R,1.0,2.28,2.22); shutterbox(R,3.15,5.2,2.22); R(L-.09,L,-.2,3.2,PAINT,BLACK,.02); R(4.55,4.95,.9,1.9,PAINT,(.45,.30,.12),-.1); R(5.28,5.46,1.7,2.0,PAINT,(.6,.1,.1),.02)
    solid(col,g)
    # drinks kiosk with rounded roof, stand, letter box, beds of grass
    y=ground(*at(.7,-7.4)); K=(PAINT,(.095,.105,.135)); k=lambda s0,s1,t0,t1,z0,z1,*q:prism(M,M,rect(at,s0,s1,t0,t1),y+z0,y+z1,*(q or K),g0,under=z0>.1)
    k(-.15,1.55,-8.4,-6.6,-.1,.5); k(-.15,1.55,-7.0,-6.6,.5,1.95); k(1.2,1.55,-8.4,-7.0,.5,1.95); k(-.15,-.08,-8.4,-8.33,.5,1.95); k(.35,.43,-8.4,-8.33,.5,1.95); k(.75,.83,-8.4,-8.33,.5,1.95); k(-.25,1.65,-8.5,-6.5,1.95,2.1); k(-.1,1.5,-8.3,-6.7,2.1,2.2); k(.2,1.2,-8.0,-7.0,2.2,2.28)
    fan(M,[P3(*at(s,-8.36),y+z) for s,z in((-.1,.5),(1.2,.5),(1.2,1.95),(-.1,1.95))],GLASS,(.3,.4,.5),g0); fan(M,[P3(*at(-.12,t),y+z) for t,z in((-7.0,.5),(-8.35,.5),(-8.35,1.95),(-7.0,1.95))],GLASS,(.3,.4,.3),g0)
    for i in range(3): board(M,at,1.38,-8.42,.25,.3,((.7,.7,.7),(.1,.2,.5),(.7,.7,.68))[i],g0,z=.75+i*.38,frame=(.1,.11,.14))
    solid(col,rect(at,-.15,1.55,-8.4,-6.6)); board(M,at,1.85,-6.4,.35,1.05,(.62,.06,.02),g0,z=.95); aboard(M,at,2.05,-7.0,.75,1.1,(.32,.28,.22),g0,z=.12,frame=(.45,.45,.45))
    grassbed(DT,at,1.7,5.3,-10.1,-7.6,.85,g0,7,seed=11); grassbed(DT,at,-6.4,-1.2,-10.1,-7.6,.85,g0,7,seed=12); stone(M,at,3.05,3.45,-10.7,-10.3,1.15,g0); stone(M,at,3.0,3.5,-10.75,-10.25,1.2,g0,tint=(.30,.30,.29)); solid(col,rect(at,1.7,5.3,-10.1,-7.6)); solid(col,rect(at,-6.4,-1.2,-10.1,-7.6))
    return 1

# ---------- Sint-Annakapel
AN=((-610.89,1589.96),(-.4391,.8984))
def anna(g,M0,DT,g0,zb,col):
    """small brick chapel with a three-sided end and a stepped, coped front gable"""
    M=Fine(M0,1.1,1.9); at=frame(*AN); BR=(BRICK_R,(.62,.44,.35)); CM=(PLASTER,(.62,.60,.54)); SL=(SLATE,(.17,.165,.15)); GY=(CONCRETE,(.42,.43,.43)); P=[(0,0),(3.78,0),(3.72,2.9),(-.09,2.82),(-.89,2.06),(-.88,.72)]
    grow=lambda d:[tuple(c) for c in orient(Polygon(P).buffer(d,join_style=2)).exterior.coords[:-1]]; box=lambda d,a,b,q,**k:prism(M,DT,loc(at,grow(d)),a,b,*q,g0,**k)
    box(.07,zb,g0+.42,GY); box(.05,g0+.42,g0+1.02,BR); box(.09,g0+1.02,g0+1.10,BR); q=loc(at,P); prism(M,DT,q,g0+1.0,g0+2.4,*BR,g0,opens={1:[D(.95,1.95,1.0,2.0,g0,(.05,.10,.07))]}); box(.06,g0+2.4,g0+2.63,CM); box(.11,g0+2.62,g0+2.78,CM,under=True)
    for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])):                                                       # brick strips on the corners
        if i in(1,): continue
        L=math.dist(a,b); A,B=at(*a),at(*b); f=face(M,A,B,g0)[0]; f(0,.3,1.1,2.4,*BR,.05); f(L-.3,L,1.1,2.4,*BR,.05)
    E=grow(.22); E=[p if p[0]<3.5 else (3.72,p[1]) for p in E]; roofto(M,at,E,2.76,[(.45,1.43,4.75),(3.7,1.45,4.6)],*SL,g0)
    for p in((.45,1.43),): fan(M,[P3(*at(3.72,E_[1]),g0+z) for E_,z in(((0,-.2),2.76),((0,3.1),2.76),((0,1.45),4.6))],*BR,g0)
    # front gable
    e=[(-.12,2.76),(3.02,2.76),(3.02,3.18),(2.72,3.18),(1.62,4.72),(1.62,4.95),(1.28,4.95),(1.28,4.72),(.18,3.18),(-.12,3.18)]; at2=lambda s,t:at(s,t)
    for s,rev in((3.95,0),(3.68,1)): fan_poly(M,[P3(*at(s,t),g0+z) for t,z in e],BR,g0,rev)
    for (t0,z0),(t1,z1) in zip(e[1:],e[2:]+e[:1]):
        if abs(t0-t1)+abs(z0-z1)<.01 or z0==z1==2.76: continue
        fan(M,[P3(*at(3.99,t0),g0+z0+.03),P3(*at(3.99,t1),g0+z1+.03),P3(*at(3.62,t1),g0+z1+.03),P3(*at(3.62,t0),g0+z0+.03)][::-1],STONE,(.34,.32,.28),g0,True)
    prism(M,DT,rect(at,3.68,3.95,-.12,3.02),g0+1.0,g0+2.78,*BR,g0,opens={1:[D(.97,1.97,1.0,2.1,g0,(.05,.10,.07),depth=.12)]}); prism(M,DT,rect(at,3.66,4.0,-.15,3.05),zb,g0+.42,*GY,g0); prism(M,DT,rect(at,3.68,3.97,-.13,3.03),g0+.42,g0+1.0,*BR,g0); face(M,at(4.0,-.12),at(4.0,3.02),g0)[0](.97,1.97,.05,2.1,DOOR,(.05,.10,.07),.02)
    c=at(3.82,1.45); post(M,c,g0+4.95,g0+5.6,.045,PAINT,(.03,.03,.03),g0); bar(M,at(3.82,1.2),at(3.82,1.7),g0+5.3,g0+5.3,.045,.045,PAINT,(.03,.03,.03),g0)
    for t0,t1 in((0,-1),(2.9,1)):                                                                       # round window in both sides, wall anchor
        R,Q,N=face(M,at(0,0),at(3.78,0),g0) if t1<0 else face(M,at(3.72,2.9),at(-.09,2.82),g0); u=2.35 if t1<0 else 1.4; C=lambda r,d,n=16:[Q(u+r*math.cos(k*2*math.pi/n),1.92+r*math.sin(k*2*math.pi/n),d) for k in range(n)]
        fan(M,C(.36,.02),BRICK_R,(.50,.27,.20),g0); fan(M,C(.25,.03),STONE,(.45,.44,.42),g0); fan(M,C(.20,.035),GLASS,(.2,.4,.03),g0); R(u-.012,u+.012,1.72,2.12,PAINT,BLACK,.045); R(u-.2,u+.2,1.91,1.93,PAINT,BLACK,.045); R(u-.5,u-.46,2.25,2.65,PAINT,BLACK,.11)
    solid(col,g); return 1
def fan_poly(M,P,mat,g0,rev=0):
    """any flat upright polygon, given counter-clockwise from outside"""
    A=np.array(P,float); e=A[1]-A[0]; e=e/np.linalg.norm(e); q=Polygon([(float((p-A[0])@e),float(p[1]-A[0][1])) for p in A]); pts,t=tri(orient(q)); n=np.cross(e,[0,1,0]); V=[tuple(A[0]+e*x+np.array([0,y,0])) for x,y in pts]; M.add(V,-n if rev else n,list(pts),*mat,t[::-1] if rev else t,g0)

# ---------- Strokapel
ST=((532.17,-612.98),(-.2926,.9562))
def strokapel(g,M,DT,g0,zb,col):
    at=frame(*ST); WH_=(PLASTER,(.86,.86,.85)); DG=(PLASTER,(.125,.145,.175)); SL=(SLATE,(.10,.105,.115)); L=6.54; m=lambda *a,**k:mass(g,M,DT,g0,zb,ST,*a,**k); lw=dict(glass=LEADED,frame=(.3,.3,.3),arch=1,rise=.35)
    m((-1,8,.6,24),('s',(0,4.45),(3.3,7.9),(6.6,4.45)),WH_,row('s-',3.2,3.3,5,.8,2.3,3.7,**lw)+row('s+',3.2,3.3,5,.8,2.3,3.7,**lw),roof=SL,ov=.35,edge=(.13,.17,.17))
    e=[(0,-.4),(L,-.4),(L,5.75),(L-.62,5.75),(3.62,8.75),(3.62,9.05),(2.92,9.05),(2.92,8.75),(.62,5.75),(0,5.75)]
    for t,rev in((-.02,0),(.42,1)): fan_poly(M,[P3(*at(s,t),g0+z) for s,z in e],WH_,g0,rev)
    for (a,z0),(b,z1) in zip(e[1:],e[2:]+e[:1]): fan(M,[P3(*at(a,-.02),g0+z0),P3(*at(b,-.02),g0+z1),P3(*at(b,.42),g0+z1),P3(*at(a,.42),g0+z0)][::-1],*WH_,g0,True)
    for (a,z0),(b,z1) in((e[2],e[3]),(e[3],e[4]),(e[5],e[6]),(e[7],e[8]),(e[8],e[9])): bar(M,at(a,.2),at(b,.2),g0+z0,g0+z1,.60,.09,STONE,(.22,.23,.24),g0)
    R,Q,N=face(M,at(0,-.02),at(L,-.02),g0)
    for a,b in((0,.75),(L-.75,L)): R(a,b,.8,5.75,*WH_,.10)
    for x,s in((.75,1),(L-.75,-1)): M.quad(*[Q(x,z,d) for z,d in(((-.2,.1),(-.2,.0),(5.75,.0),(5.75,.1)) if s>0 else ((-.2,.0),(-.2,.1),(5.75,.1),(5.75,.0)))],*WH_,g0)
    R(.0,2.2,-.2,.8,*DG,.12); R(4.34,L,-.2,.8,*DG,.12); R(.0,L,5.1,5.2,PLASTER,(.74,.74,.72),.12)
    c=3.27; A=lambda r,z,n=14:[(c+r*math.cos(math.pi*k/n),z+r*math.sin(math.pi*k/n)) for k in range(n+1)]                    # door in its painted surround
    o=[(c+1.07,-.1)]+A(1.07,1.87)+[(c-1.07,-.1)]; i_=[(c+.70,.05)]+A(.70,1.87)+[(c-.70,.05)]; fan(M,[Q(u,z,.13) for u,z in[(c-1.07,-.1)]+o[:-1]],*DG,g0); fan(M,[Q(u,z,.145) for u,z in[(c-.70,.05)]+i_[:-1]],WOOD,(.022,.075,.045),g0)
    R(c-.012,c+.012,.05,2.55,PAINT,(.01,.03,.02),.155); [R(c+u-.006,c+u+.006,.05,2.35,PAINT,(.012,.04,.025),.152) for u in(-.52,-.35,-.17,.17,.35,.52)]; fan(M,[Q(c-.10,2.5,.17),Q(c+.10,2.5,.17),Q(c+.15,3.02,.17),Q(c-.15,3.02,.17)],*WH_,g0)
    for u in(-1.07,.70): R(c+u,c+u+.37,1.78,1.88,*WH_,.15)
    fan(M,[Q(u,z,.035) for u,z in[(c-.50,3.35)]+[(c+.50,3.35)]+A(.50,4.55)[:-1]],PLASTER,(.80,.80,.79),g0)                      # niche with garland
    fan(M,[Q(c+.27*math.cos(k*math.pi/8),4.55+.23*math.sin(k*math.pi/8),.05) for k in range(16)],GLASS,(.2,.4,.02),g0); R(c-.17,c+.17,3.42,3.98,PAINT,(.12,.11,.09),.05); R(c-.11,c+.11,3.48,3.92,PAINT,(.40,.30,.10),.06); R(c-.3,c+.3,3.72,3.80,PAINT,(.14,.13,.11),.055)
    g_=[(c-.58,3.35+k*.17) for k in range(7)]+[(c-.58*math.cos(math.pi*k/10),4.55+.58*math.sin(math.pi*k/10)) for k in range(11)]+[(c+.58,4.45-k*.17) for k in range(7)]
    for k,(u,z) in enumerate(g_): M.box(Q(u-.065,z-.065,.03),np.array(Q(u+.065,z,0))-np.array(Q(u-.065,z,0)),(0,.13,0),tuple(q*.1 for q in N),PAINT,((.03,.14,.62),(.85,.85,.85))[k%2],g0,'xXYZy')
    for s in(1.35,L-1.35): R(s-.02,s+.02,6.0,6.5,PAINT,BLACK,.03)
    R(c-.02,c+.02,7.0,7.7,PAINT,BLACK,.03); R(c-.25,c+.25,7.33,7.37,PAINT,BLACK,.03)
    for s,cs,k in((1.45,((.80,.80,.78),(.74,.60,.08)),1),(5.35,((.05,.18,.60),(.82,.82,.82)),1)):                                   # flags on slanting poles
        a,b=Q(s,2.75,.1),Q(s+.75,5.5,1.5); a_,b_=(a[0]+CX,CY-a[2]),(b[0]+CX,CY-b[2]); bar(M,a_,b_,a[1],b[1],.045,.05,PAINT,(.75,.75,.73),g0); V=lambda k_,dz:Q(s+.75*k_,2.75+2.75*k_-dz,.1+1.4*k_)
        for i,c_ in enumerate(cs): x0,x1=.5+.24*i,.5+.24*(i+1); fan(M,[V(x0,1.75),V(x1,1.95),V(x1,0),V(x0,0)],PAINT,c_,g0,True)
    for k in range(6):                                                                                                          # buttresses on both sides
        t=1.6+k*3.3
        for s0,s1 in((-.42,.05),(L-.05+.02*t,L+.42+.02*t)): prism(M,DT,rect(at,s0,s1,t-.3,t+.3),zb,g0+.85,*DG,g0); prism(M,DT,rect(at,s0+.05*(s0<0),s1-.05*(s0>0),t-.27,t+.27),g0+.85,g0+3.6,*WH_,g0,(STONE,(.3,.3,.3)))
    x,z0=(3.3,1.6),7.4; T=(PAINT,(.10,.22,.19)); prism(M,DT,rect(at,x[0]-.5,x[0]+.5,x[1]-.5,x[1]+.5),g0+z0-.6,g0+z0+1.9,LOUVRE,(.17,.20,.19),g0,T); pr=[(.62,1.9),(.55,2.2),(.66,2.55),(.5,2.95),(.2,3.25),(.10,3.7),(.02,4.4)]; ring=lambda r,z:[P3(*at(x[0]+r*math.cos(k*math.pi/4),x[1]+r*math.sin(k*math.pi/4)),g0+z0+z) for k in range(8)]
    for (r0,a),(r1,b) in zip(pr,pr[1:]):
        A_,B_=ring(r0,a),ring(r1,b)
        for k in range(8): M.quad(A_[k],A_[(k+1)%8],B_[(k+1)%8],B_[k],*T,g0)
    for i,(s,t,h,r) in enumerate(((.55,-.65,1.35,.34),(1.45,-.6,1.2,.33),(2.02,-1.0,2.15,.40),(4.62,-1.0,2.3,.42),(5.75,-.7,1.2,.36),(6.5,-.8,1.4,.36))): potted(M,DT,at,s,t,h,r,g0,seed=20+i,cone=i in(2,3),tint=(.05,.13,.035))
    for i in range(9): u=i*2.39996; s,k=(2.02,4.62)[i%2],i/9; p=np.array(P3(*at(s+.36*math.cos(u)*(1-k*.7),-1.0-.36*abs(math.sin(u))*(1-k*.7)),g0+.6+k*1.7)); M.box(tuple(p-.06),(.12,0,0),(0,.12,0),(0,0,.12),PAINT,((.03,.14,.62),(.85,.85,.85))[i%3==0],g0)
    signpanel(M,at,8.0,-1.6,.8,.9,1.9,(.70,.69,.62),g0,pc=(.25,.17,.10)); solid(col,g); return 1

# ---------- additions to places built elsewhere
def bakery_x(M,DT,col):
    at=frame((-205.07,-300.78),(.4034,.9150)); g0=ground(*at(4.5,-.5)); R,Q,N=face(M,at(0,0),at(9.0,0),g0); DG=(PAINT,(.10,.125,.15))
    for a,b in((0,3.35),(4.45,9.0)): R(a,b,-.2,.55,*DG,.03)
    R(3.1,3.3,1.15,1.45,PAINT,(.30,.31,.32),.1); prism(M,DT,rect(at,3.2,4.7,-1.0,0),g0-.2,g0+.12,PAINT,(.22,.23,.24),g0)
    y=ground(*at(-.2,-1.2)); prism(M,DT,rect(at,-1.3,.15,-1.7,-.5),y-.1,y+2.05,PAINT,(.025,.05,.13),g0,under=True); f=face(M,at(-1.3,-1.7),at(.15,-1.7),y)[0]; f(.12,.95,.35,1.9,GLASS,(.3,.4,.6),.02); f(1.02,1.38,.9,1.6,PAINT,(.55,.55,.55),.02); solid(col,rect(at,-1.3,.15,-1.7,-.5))
    for z in(.7,1.05,1.4): f(.14,.93,z,z+.03,PAINT,(.6,.6,.6),.03)
    signpanel(M,at,-3.6,-4.2,2.0,.5,1.35,(.74,.56,.06),g0); aboard(M,at,2.0,-9.0,.65,1.1,(.74,.56,.06),g0); solid(col,[at(-4.6,-4.2),at(-2.6,-4.2)])
def practice_x(M,DT,col):
    at=frame((-48.91,432.30),(.2735,-.9619)); g0=ground(*at(5,-.5)); R,Q,N=face(M,at(0,0),at(9.98,0),g0); J=(.30,.29,.26)
    for x in(2.0,4.0,5.95): R(x-.012,x+.012,0,6.2,PAINT,J,.012)
    for z in(1.55,3.1,4.65): R(0,5.95,z-.012,z+.012,PAINT,J,.012)
    R(1.0,1.5,.5,1.0,PAINT,(.05,.22,.08),.10); grassbed(DT,at,6.6,12.6,-3.6,-1.4,.7,g0,7,seed=31); signpanel(M,at,5.2,-3.2,1.1,.5,1.5,(.62,.62,.60),g0)
    for i in range(8): bar(DT,at(-1.2,-3+i*1.5),at(-1.2,-1.55+i*1.5),ground(*at(-1.2,-3+i*1.5)),ground(*at(-1.2,-1.55+i*1.5)),.06,1.8,PAINT,(.07,.075,.08),g0)
def georgette_x(M,DT,col):
    at=frame((61.61,-17.15),(.4729,-.8811)); g0=ground(*at(4,-.5)); BK=(.035,.035,.038); R,Q,N=face(M,at(0,0),at(8.0,0),g0); 
    rail(M,[(5.6,-1.4),(11.0,-1.4)],at,1.0,g0,tint=BK,mids=(.5,.15),col=col); stone(M,at,5.3,11.0,-1.35,-.02,.32,g0,CONCRETE,(.44,.44,.43)); R(5.3,8.0,-.2,.62,BRICK_B,(.45,.30,.24),.02)
    for u in(3.75,6.1): R(u-.08,u+.08,2.1,2.45,PAINT,BK,.12)
    feather(M,at,.2,-5.4,2.9,(.74,.68,.55),g0); aboard(M,at,1.3,-5.2,.65,1.1,(.70,.66,.55),g0); grassbed(DT,at,5.4,8.6,-3.1,-1.7,.45,g0,8,tint=(.18,.22,.08),seed=41)
    for i in range(6): bar(M,at(11.3,-3+i*1.9),at(11.3,-1.2+i*1.9),ground(*at(11.3,-3+i*1.9)),ground(*at(11.3,-1.2+i*1.9)),.07,1.7,WOOD,(.26,.19,.13),g0)
def cafe_x(M,DT,col):
    at=frame((-221.74,1777.40),(-.9580,-.2869)); g0=ground(*at(16,17.5)); BR=(BRICK_R,(.56,.42,.36))
    p=at(16.5,20.3); y=ground(*p); post(M,p,y,y+2.3,.05,PAINT,(.6,.6,.6),g0); c=P3(*p,y+3.0); k=[P3(p[0]+1.5*math.cos(i*math.pi/4),p[1]+1.5*math.sin(i*math.pi/4),y+2.35) for i in range(8)]; [fan(M,[k[i],k[(i+1)%8],c],PAINT,(.72,.66,.52),g0,True) for i in range(8)]; pot(M,at,16.5,20.3,.3,.2,(.1,.1,.1),g0)
    for s,t in((11.5,21.0),(20.8,20.3)): pot(M,at,s,t,.3,.45,(.30,.14,.08),g0); bush(DT,at,s,t,.42,.42,.7,(.09,.18,.05),g0,int(s))
def bresse_x(M,DT,col):
    at=frame((-435.60,1678.37),(.1810,-.9835)); g0=ground(*at(-1,9)); signpanel(M,at,-3.2,1.5,.9,1.1,2.1,(.62,.60,.55),g0,ds=0,dt=1); face(M,at(0,12.0),at(0,11.85),g0); R,Q,N=face(M,at(0,19),at(0,8.95),g0); R(7.0,7.2,.1,2.4,STONE,(.45,.43,.40),.03)
    hedgebox(M,DT,at,-4.6,-3.9,9.5,13.6,.7,(.20,.13,.05),g0,1); hedgebox(M,DT,at,-4.6,-3.9,15.6,19.5,.7,(.20,.13,.05),g0,2); solid(col,[at(-4.2,9.5),at(-4.2,13.6)]); solid(col,[at(-4.2,15.6),at(-4.2,19.5)])
def tennis_x(M,DT,col):
    at=frame((13.73,-182.32),(.0182,-.9998)); g0=ground(*at(6,-3)); signpanel(M,at,4.4,-7.4,2.6,.75,2.15,(.02,.02,.022),g0,pc=(.05,.05,.05)); solid(col,[at(3.1,-7.4),at(5.7,-7.4)])
def school_x(M,DT,col):
    at=frame((-81.41,-96.56),(-.7177,-.6964)); g0=ground(*at(20,.5)); R,Q,N=face(M,at(0,0),at(44.15,0),g0); IR=(.025,.025,.028); BR=(BRICK_R,(.60,.42,.35))
    R(0,44.1,-.2,.5,STONE,(.40,.40,.39),.05)
    for i in range(5): u=11.5+(i+.5)*3.26; R(u-.9,u+.9,1.0,1.58,PAINT,(.40,.45,.46),-.24)
    for i in range(6):
        u=11.5+i*16.3/5; u=min(max(u,11.75),27.5)
        R(u-.02,u+.02,3.25,3.85,PAINT,IR,.10); R(u-.14,u+.14,3.5,3.54,PAINT,IR,.10)
        for q in(-.09,.09): R(u+q-.02,u+q+.02,3.5,3.72,PAINT,IR,.10)
        R(u-.05,u+.05,3.8,3.92,PAINT,IR,.10); R(u-.08,u+.08,3.18,3.26,PAINT,IR,.10)
    rail(M,[(12.5,-2.3),(18.5,-2.3)],at,1.0,g0,mids=(.5,)); rail(M,[(20.5,-2.3),(26.5,-2.3)],at,1.0,g0,mids=(.5,))
def tuin_x(M,DT,col):
    at=frame((36.22,1836.47),(-.2837,.9589)); g0=ground(*at(-3,20)); wd=frame((0,0),(1,0)); signpanel(M,wd,22.4,1827.2,2.0,2.2,5.2,(.055,.20,.10),g0,ds=.45,dt=.9,pc=GRN); board(M,wd,22.4,1827.2,1.8,.8,(.74,.76,.72),ground(*wd(22.4,1827.2)),z=4.25,ds=.45,dt=.9,d=.12,frame=(.74,.76,.72))
    for i in range(4): bush(DT,wd,21.4+i*.8,1826.4+i*.5,0,.75,1.1,(.10,.16,.05) if i%2 else (.55,.55,.47),g0,i)
    flagpole(M,wd,-4.6,1825.7,7.0,((.75,.22,.05),(.75,.75,.73)),g0,w=1.8,hh=1.2)
    for a,b in((30.5,40.5),(16.0,26.0)): grassbed(DT,at,-2.6,-1.0,a,b,.5,g0,5,tint=(.13,.20,.06),seed=int(a),kerb=.12,M=M)
def cisera_x(M,DT,col):
    at=frame((578.52,1897.98),(.1045,-.9946)); g0=ground(*at(-1,6))
    for i in range(3): stone(M,at,-1.5+i*.35,-.02,5.3-.0,6.8,.12+.13*i,g0)
def gallery_x(M,DT,col):
    at=frame((304.07,1913.95),(-.1475,.9891)); g0=ground(*at(-5,17)); stone(M,at,-9.2,-8.8,12.0,14.2,1.1,g0,tint=(.50,.45,.38)); stone(M,at,-2.2,-.1,15.8,19.4,.14,g0)
def growers_x(M,DT,col):
    at=frame((124.99,1868.71),(.9403,.3404)); g0=ground(*at(20,-4))
    for s,t in((-8.4,-3.3),(-2.4,-4.3)): flagpole(M,at,s,t,8.0,((.80,.80,.78),),g0,w=1.0,hh=3.6)
def barn_x(M,DT,col):
    """concrete barn: joints between the panels, fence, barrels and a trailer in the yard"""
    at=frame((-145.97,860.06),(.1111,-.9938)); g0=ground(*at(-1,6)); J=(PAINT,(.16,.165,.17)); R,Q,N=face(M,at(2.5,8.6),at(2.6,0),g0); top=lambda u:6.75+4.25*(1-abs(8.6-u-4.35)/4.3)
    for u in(1.9,5.7): R(u-.02,u+.02,0,top(u)-.1,*J,.03)
    for z in(1.65,4.15,6.6): R(0,8.55,z-.02,z+.02,*J,.03)
    k=(9.0-6.75)/4.25*4.3; R(8.6-8.65+k,8.6-.05-k,8.98,9.02,*J,.03)
    R,Q,N=face(M,at(0,8.6),at(2.5,8.6),g0)
    for z in(1.65,4.15): R(0,2.5,z-.02,z+.02,*J,.03)
    R,Q,N=face(M,at(0,16.7),at(0,8.6),g0); R(5.4,8.1,4.13,4.17,*J,.03); R(5.6,5.64,0,5.6,*J,.03)
    for s,t in((-.75,9.3),(-.65,9.95),(-1.2,9.7)): pot(M,at,s,t,.29,.9,(.02,.07,.42),g0,10); solid(col,[at(s-.3,t),at(s+.3,t)])
    ST=(.36,.38,.40)
    for t0,t1 in((.2,3.5),(3.9,7.2)):
        a,b=at(1.5,t0),at(1.5,t1); y=ground(*a)
        for p in(a,b): post(M,p,y-.05,y+2.0,.045,PAINT,ST,g0)
        for z in(.15,1.05,1.95): bar(M,a,b,y+z,y+z,.03,.03,PAINT,ST,g0)
        for i in range(1,22): q=(a[0]+(b[0]-a[0])*i/22,a[1]+(b[1]-a[1])*i/22); post(DT,q,y+.15,y+1.95,.012,PAINT,ST,g0)
        solid(col,[a,b])
    y=ground(*at(-2.6,20.6)); prism(M,M,rect(at,-3.7,-1.5,18.8,22.4),y+.55,y+2.9,PAINT,(.78,.78,.76),y,under=True); prism(M,M,rect(at,-3.75,-1.45,18.7,22.5),y+.4,y+.56,PAINT,STEEL,y,under=True); R,Q,N=face(M,at(-3.7,18.8),at(-1.5,18.8),y); R(1.08,1.12,.6,2.85,PAINT,STEEL,.02); solid(col,rect(at,-3.7,-1.5,18.8,22.4))
    for s in(-3.75,-1.45): post(M,at(s,20.6),y,y+.62,.3,PAINT,(.03,.03,.03),y)
def arborhall_x(M,DT,col):
    at=frame((304.07,1913.95),(-.1475,.9891)); g0=ground(*at(2,-12)); R,Q,N=face(M,at(4.3,-2.9),at(4.3,-23),g0); R(7.4,13.0,.2,5.4,PAINT,(.34,.47,.50),.04)
    for u in(10.18,): R(u,u+.05,.2,5.4,PAINT,(.22,.30,.32),.06)
    R(7.4,13.0,2.7,2.75,PAINT,(.22,.30,.32),.06)
def pastorie(g,M0,DT,g0,zb,col):
    """low flat house of dark brown brick, closed wall along the Valvekensstraat"""
    M=Fine(M0,1.0,1.25); F=((0,0),(0,1)); at=frame(*F); B=(BRICK_B,(.31,.29,.32)); f=dict(frame=(.06,.06,.065),lit=.25); m=lambda bx,op:mass(g,M,DT,g0,zb,F,bx,('flat',3.35),B,op,edge=(.42,.42,.41),roof=(9,(.2,.2,.2)))
    m((-50,20,50,100),[('t+',-28.3,1.25,.05,2.3,'garage',dict(color=(.02,.02,.022)))]+[('t-',y,1.8,.5,2.4,'win',f) for y in(-12,-16,-20.5,-24,-32,-37)]+[('s-',x,1.8,.5,2.4,'win',f) for x in(60,65,70,77,82,87)]+[('s+',x,1.8,.5,2.4,'win',f) for x in(60,65,70,75,86)])
    p=(CX-90.32,CY-20.0); post(M,p,g0+2.35,g0+2.5,.24,PAINT,(.65,.66,.66),g0); solid(col,g); return 1
def kosi_x(M,DT,col):
    pass
def pallieter_x(M,DT,col):
    at=frame((-1524.11,2173.04),(-.8353,.5498)); g0=ground(*at(-6,12)); signpanel(M,at,-12.5,16.5,2.2,.9,2.2,(.30,.022,.045),g0,ds=.3,dt=1,pc=(.20,.12,.07))
    p=at(-10,12); y=ground(*p); post(M,p,y-.1,y+2.3,.08,PAINT,BLACK,g0); post(M,p,y+2.3,y+2.65,.24,GLASS,(.2,.4,.9),g0); post(M,p,y+2.65,y+2.75,.32,PAINT,BLACK,g0)
def clubgate_x(M,DT,col):
    at=frame((235.6,142.4),(.976,-.22)); g0=ground(*at(0,0))
    for s in(-3.2,9.6): signpanel(M,at,s,-1.5,.6,1.7,2.3,BL,g0)

FRONTS={6546710:pharmacy2,4118747:prince,4118673:jeanne,4118660:butcher,6653060:fritschuur,4117686:anna,2251641:strokapel,7805682:pastorie}
PROPS={4545086:barn_x,5282091:arborhall_x,5602952:bakery_x,6012964:practice_x,6012980:georgette_x,2250971:cafe_x,4117844:bresse_x,4118754:tennis_x,7451933:school_x,2251130:tuin_x,4153531:cisera_x,5602899:gallery_x,7805097:growers_x,6408034:pallieter_x,6199685:clubgate_x}
# ---------- ground and planting around these places, read by faces.py, nature.py and life.py (frame, s0, s1, t0, t1)
def spot(F,s,t): (x,y),d=F; return x+d[0]*s-d[1]*t,-(y+d[1]*s+d[0]*t)
def quad(F,s0,s1,t0,t1): return [spot(F,*p) for p in((s0,t0),(s1,t0),(s1,t1),(s0,t1))]
BA=((-205.07,-300.78),(.4034,.9150)); PC=((-48.91,432.30),(.2735,-.9619)); GE=((61.61,-17.15),(.4729,-.8811)); CI=((579.88,1884.6),(-.1045,.9946)); GA=((299.0,1948.0),(.1475,-.9891)); TU=((24.2,1877.2),(.2837,-.9589)); BS=((-433.8,1668.4),(-.1810,.9835))
WD=((0,0),(1,0)); CH=((.18,-.16),(.938,.347)); GG=((304.07,1913.95),(-.1475,.9891))
PAVED=[(CH,-4,24,-20.5,-15.0),(PH,-1.2,12.4,-9,0),(PR,-.5,9.5,-4,0),(PR,5,9.6,0,18),(BA,-3,13,-13,0),(BU,-3,11.5,-11,0),(BU,-3,0,0,14),(FR,-6.5,9.5,-13,0),(FR,5.5,9.5,0,18),(ST,-1,10,-8,0),(GE,-1,13,-11,0),(PC,-1,6.4,-10,0)]
def GREEN():
    """hedges (x0,z0,x1,z1,height,width), trees as in btypes.GROWN and circles to clear first"""
    h=lambda F,a,b,H,w:(*spot(F,*a),*spot(F,*b),H,w); t=lambda F,s,u,H,r,k:(*spot(F,s,u),H,r,k)
    hedge=[h(BU,(10.8,-3.2),(17.5,-3.2),2.5,1.5),h(BU,(10.8,-1.8),(17.5,-1.8),2.5,1.5),h(ST,(-1.8,-1.2),(-1.8,9),1.25,1.0),h(PC,(6.2,-4.4),(12.5,-4.4),.6,.7),h(GG,(-12,-13),(-12,20),1.5,1.2),h(GG,(-12,20),(-12,50),1.5,1.2)]
    tree=[t(PH,12.6,1.8,5.6,2.0,2),t(PH,14.2,3.4,5.0,1.7,2),*[t(GG,0,u,5.3,1.15,2) for u in(35,31.2,27.2,13,9.2)],t(GG,-5.5,16,10.5,2.5,0),t(GG,-4,1,7.5,1.4,2),
          (-1501.9,-2178.3,10.5,4.6,3),(-1502.9,-2186.8,11.5,4.8,3),(-1504,-2194,10,4,3),(-1514.9,-2162.8,8,4,0),(-1508,-2161.5,3.2,1.6,3),(-1510.5,-2163.5,3,1.3,3)]
    clear=[(*spot(PH,4,-4),6),(*spot(PH,10,-4),6),(*spot(PR,4,-3),6),(*spot(PR,8,8),6),(*spot(BA,4,-5),8),(*spot(BU,4,-5),8),(*spot(BU,12,-3),4),(*spot(FR,1,-6),9),(*spot(FR,7,5),6),(*spot(FR,-8,2),6),(*spot(ST,3,-4),6),(*spot(ST,-1.8,4),4),(*spot(GE,4,-5),7),(*spot(PC,5,-4),7),(-606.8,-1590.8,3.5),(-605,-1594,3),*[(*spot(CH,s,-16.5),4.5) for s in(-2,4,10,16,22)],*[(*spot(GG,-6,u),6.5) for u in(-8,0,8,16,24,32,40)],(-1502,-2181,6),(-1504,-2189,6),(564,-1917,8),(22,-1827,5)]
    return hedge,tree,clear
NOCAR=[(PH,3,-4,7),(PR,4,-2,8),(BA,4,-5,9),(BU,4,-5,9),(JE,3,-3,7),(FR,2,-6,11),(ST,3,-4,8),(GE,4,-5,9),(PC,6,-4,6),(WD,572,1903,13),(WD,22,1828,14),(WD,34,1838,9),(WD,153,1870,14),(WD,-905,1440,9),(BS,8,-6,9),(SC:=((-81.41,-96.56),(-.7177,-.6964)),20,-6,6)]

"""Trees, shrubs, poles, wires, markings, rails, water, furniture and metadata."""
import pickle, math, struct, random, collections
from common import *
from scipy import ndimage as nd
from shapely.geometry import shape, Point, LineString, Polygon, box
from shapely.ops import unary_union, linemerge
from shapely.strtree import STRtree
from buildings import Mesh, tri, polys, PAINT, STONE, METAL, WOOD, CONCRETE, GLASS, GRAVEL, BRICK_R, CELL
import xml.etree.ElementTree as ET
rng=np.random.default_rng(7); random.seed(7)
n1=np.load(W_+'n1.npy'); hm=np.load(W_+'hm.npy').astype(np.float64); K=np.load(W_+'K.npy'); ex=np.load(W_+'exg.npy').astype(np.float32); ortho=np.load(W_+'ortho.npy',mmap_mode='r')
land,nodes=pickle.load(open(W_+'osm.pkl','rb')); faces=pickle.load(open(W_+'faces.pkl','rb')); feats=pickle.load(open(W_+'bfeats.pkl','rb'))
def gy(x,y):
    """height on the rendered terrain triangulation (2 m grid, diagonal NE-SW)"""
    fx=np.clip((np.asarray(x)-X0)/2,0,hm.shape[1]-1.001); fy=np.clip((Y1-np.asarray(y))/2,0,hm.shape[0]-1.001); i=fx.astype(int); j=fy.astype(int); a=fx-i; b=fy-j
    h00,h10,h01,h11=hm[j,i],hm[j,i+1],hm[j+1,i],hm[j+1,i+1]
    return np.where(a+b<=1,h00+(h10-h00)*a+(h01-h00)*b,h11+(h01-h11)*(1-a)+(h10-h11)*(1-b))
G=lambda x,y:float(gy(x,y))
half=lambda a:a[:HM*2,:WM*2].reshape(HM,2,WM,2).mean((1,3))
ch=Polygon([(CX+a,CY+b) for a,b in((-7,-13),(32,2),(27,12),(-7,2))]); bm=np.asarray(raster_polys([f[0] for f in feats]+[ch],res=1.0))>0; bd=nd.binary_dilation(bm,iterations=1); Km=K[::2,::2]; e1=nd.uniform_filter(half(ex),3)
o1=((np.asarray(ortho).astype(np.float32)/255)**2.2).sum(2); l1=nd.uniform_filter(half(o1),5)
col3=np.stack([nd.uniform_filter(half(np.asarray(ortho[...,c]).astype(np.float32)),5) for c in range(3)],-1)
lu=lambda *ks:np.asarray(raster_polys([g for k,g,_ in land if k in ks],res=1.0))>0
forest=lu('forest','wood'); farm=lu('farmland'); water=[shape(f['geometry']) for f in grb('WTZ')]+[g for k,g,_ in land if k=='water']; wm=np.asarray(raster_polys(water,res=1.0))>0
# ---- trees
s=nd.gaussian_filter(np.where(bd,0,n1),.8)
pk=np.zeros_like(bm)
for r,lo,hi in((2,3.2,8),(3,8,15),(4,15,60)):
    fp=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r+.3; pk|=(s==nd.maximum_filter(s,footprint=fp))&(s>lo)&(s<=hi)
sup=nd.uniform_filter((n1>2).astype(np.float32),5)
pk&=~nd.binary_dilation(np.asarray(raster_polys([ch.buffer(3)],res=1.0))>0); pk&=(sup>.3)&(l1<.9)&((Km<3)|(Km==1))&~wm
j,i=np.nonzero(pk); h=np.minimum(nd.maximum_filter(np.where(bd,0,n1),3)[j,i],34)
e=X0+i+rng.random(len(i)); nn=Y1-j-rng.random(len(j))
c=col3[j,i]; blu=c[:,2]/(c[:,1]+1); lum=c.sum(1); f_=forest[j,i]
con=(blu>np.percentile(blu,72))&(lum<np.percentile(lum,52)); ns=nd.uniform_filter(pk.astype(np.float32),15)[j,i]*225
R_=np.clip(np.where(f_,.15*h+.6,.20*h+.7),1.0,6.5); R_=np.where(ns>8,np.minimum(R_,3.4),R_)
kind=np.where(con,1,np.where((h>17)&(R_<3.6)&(rng.random(len(h))<.5),2,np.where(rng.random(len(h))<.15,3,0)))
R_=np.where(kind==1,R_*.8,R_); R_=np.clip(np.minimum(R_,nd.distance_transform_edt(~bm)[j,i]*.95+.35),.7,None)
T_=np.c_[e-CX,gy(e,nn),CY-nn,h,R_,kind].astype('<f4'); print('trees',len(T_),collections.Counter(kind.tolist()))
# ---- shrubs + hedges
sh=(n1>.55)&(n1<3.2)&~bd&(e1>-.02)&((Km<3))&~forest&~farm&~wm&(nd.maximum_filter(s,5)<4.5)
j,i=np.nonzero(sh); lone=nd.uniform_filter(sh.astype(np.float32),3)[j,i]*9; hh=n1[j,i]; big=nd.uniform_filter(sh.astype(np.float32),7)[j,i]*49; hedge=(lone>=3)&(hh<2.7)&(hh>.75)&(big<26)&(nd.distance_transform_edt(~bm)[j,i]<28); keep=hedge|((lone>=2)&((i+j)%2==0)); j,i,hedge=j[keep],i[keep],hedge[keep]; hs_=nd.median_filter(np.where(sh,n1,0),5)[j,i]
jt=np.where(hedge,0,.22); e=X0+i+.5+rng.uniform(-1,1,len(i))*jt; nn=Y1-j-.5+rng.uniform(-1,1,len(i))*jt; S_=[np.c_[e-CX,gy(e,nn),CY-nn,np.where(hedge,np.clip(np.maximum(hs_,n1[j,i]*.9),.8,2.6),np.clip(n1[j,i]*1.05,.7,3)),np.full(len(i),.85),np.where(hedge,4,rng.integers(0,4,len(i)))]]; print('hedge cells',int(hedge.sum()))
osm=ET.parse(R+'osm.xml').getroot(); tags=lambda e:{t.get('k'):t.get('v') for t in e.findall('tag')}
for w in osm.iter('way'):
    d=tags(w)
    if d.get('barrier')=='hedge':
        c=[nodes[q.get('ref')] for q in w.findall('nd') if q.get('ref') in nodes]
        if len(c)>1:
            L=LineString(c); q=[L.interpolate(t).coords[0] for t in np.arange(0,L.length,.9)]; S_.append(np.array([[x-CX,G(x,y),CY-y,1.4,.7,4] for x,y in q]))
# low box hedges in the narrow planted strips beside the carriageway (GRB verge faces in the village)
strip=[f for f,k,_ in faces if k=='verge' and 2<f.area<45 and f.area/(f.length/2)<1.6]
for f in strip:
    r=f.minimum_rotated_rectangle; c=np.array(r.exterior.coords)[:4]; a,b=(c[0]+c[3])/2,(c[1]+c[2])/2
    if np.hypot(*(c[1]-c[0]))<np.hypot(*(c[2]-c[1])): a,b=(c[0]+c[1])/2,(c[2]+c[3])/2
    L=np.hypot(*(b-a)); 
    if L<3 or random.random()<.35: continue
    q=[a+(b-a)*t for t in np.arange(.4,L-.3,.85)/L]; q=[p for p in q if f.contains(Point(p))]
    if q: S_.append(np.array([[p[0]-CX,G(*p),CY-p[1],.72,.6,4] for p in q]))
S_=np.vstack(S_).astype('<f4'); inb=lambda A:A[(A[:,0]>X0-CX+4)&(A[:,0]<X1-CX-4)&(A[:,2]>CY-Y1+4)&(A[:,2]<CY-Y0-4)]
T_,S_=inb(T_),inb(S_); 
# woods and hedgerows in the countryside outside the mapped rectangle (invented, only there to close the horizon)
q=rng.uniform((X0-1100,Y0-1100),(X1+1100,Y1+1100),(90000,2)); ds=np.maximum(np.maximum(X0-q[:,0],q[:,0]-X1),np.maximum(Y0-q[:,1],q[:,1]-Y1)); nz_=nd.gaussian_filter(rng.random((120,120)),2.2); nz_=(nz_-nz_.mean())/nz_.std(); v_=nd.map_coordinates(nz_,((q[:,1]-Y0+1200)/60,(q[:,0]-X0+1200)/60),order=1,mode='wrap')
hr=(np.abs((q[:,0]*.83+q[:,1]*.55)%310-155)<4)|(np.abs((q[:,1]*.83-q[:,0]*.55)%270-135)<4)
q=q[(ds>6)&((v_>.55)|(hr&(v_>-.9)))]; m_=len(q); kk=np.where(rng.random(m_)<.3,1,0); h_=rng.uniform(9,21,m_); T_=np.vstack([T_,np.c_[q[:,0]-CX,gy(q[:,0],q[:,1]),CY-q[:,1],h_,np.clip(h_*.24,2,5),kk].astype('<f4')]); print('horizon trees',m_)
from btypes import CLEAR
clr=lambda A:A[np.all([np.hypot(A[:,0]-x,A[:,2]-z)>r for x,z,r in CLEAR],0)]; T_,S_=clr(T_),clr(S_)
print('shrubs',len(S_)); T_.tofile(OUT+'trees.bin'); S_.tofile(OUT+'shrubs.bin')
# ---- roads
segs=[(shape(f['geometry']),f['properties']) for f in grb('Wegsegment')]; road=unary_union([f.buffer(.01) for f,k,_ in faces if k=='road']); rp=[p for p in polys(road)]; rt=STRtree(rp)
name=lambda p:next((v for v in(p['LSTRNM'],p['RSTRNM']) if v and v!='nvt'),None)
CONC={'Vennekensstraat','Strokapelstraat','Harmoniestraat','Provinciebaan','Langestraat','Houtvensesteenweg'}
MAIN={'Provinciebaan'}
cells={}
def cell(x,y):
    k=(int((x-X0)//CELL),int((Y1-y)//CELL))
    if k not in cells: ox,oz=X0+(k[0]+.5)*CELL-CX,CY-(Y1-(k[1]+.5)*CELL); cells[k]=(Mesh(ox,oz),Mesh(ox,oz))
    return cells[k]
inside=lambda x,y,m=3:X0+m<x<X1-m and Y0+m<y<Y1-m
def strip_quad(a,b,w,tint,lift=.014,layer=PAINT):
    """flat ribbon a->b of width w draped on the ground"""
    L=math.hypot(b[0]-a[0],b[1]-a[1]); 
    if L<.05 or not inside(*a) or not inside(*b): return
    nx,ny=-(b[1]-a[1])/L*w/2,(b[0]-a[0])/L*w/2; n=max(1,int(math.ceil(L/1.0))); M=cell((a[0]+b[0])/2,(a[1]+b[1])/2)[1]
    for i in range(n):
        p,q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in(i/n,(i+1)/n)]
        P=[(x-CX,G(x,y)+lift,CY-y) for x,y in((p[0]-nx,p[1]-ny),(q[0]-nx,q[1]-ny),(q[0]+nx,q[1]+ny),(p[0]+nx,p[1]+ny))]; M.quad(*P,layer,tint,0)
WHITE=(.80,.80,.77); JOINT=(.16,.15,.135); streets=[]; cross=[]
for e in osm.iter('node'):
    d=tags(e)
    if d.get('highway')=='crossing' and e.get('id') in nodes: cross.append(nodes[e.get('id')])
def width(p,d):
    nr=(-d[1],d[0]); o=[]
    for s_ in(1,-1):
        l=LineString([p,(p[0]+nr[0]*9*s_,p[1]+nr[1]*9*s_)]); best=9
        for i in rt.query(l):
            q=l.intersection(rp[i]); 
            for g in (q.geoms if hasattr(q,'geoms') else [q]):
                if g.geom_type=='LineString' and g.distance(Point(p))<.05: best=min(best,g.length)
        o.append(best)
    return o
njoint=0
for g,p in segs:
    nm=name(p); c=[q[:2] for q in g.coords]; hard='vaste' in p['LBLVERH'] and p['LBLMORF']!='aardeweg' and not p['LBLMORF'].startswith('wandel')
    streets.append(dict(n=nm,h=int(hard),c=int(nm in CONC),p=[round(v,1) for q in c for v in(q[0]-CX,CY-q[1])]))
    if not hard: continue
    for t in np.arange(1.5,g.length-1,1.0):
        a,b=g.interpolate(t-.5),g.interpolate(t+.5); L=math.hypot(b.x-a.x,b.y-a.y) or 1; d=((b.x-a.x)/L,(b.y-a.y)/L); q=g.interpolate(t).coords[0]; q=q[:2]
        if not inside(*q,m=8): continue
        k=int(t); nr=(-d[1],d[0])
        if nm in CONC and k%5==0:
            wl,wr=width(q,d)
            if wl<7 and wr<7: strip_quad((q[0]-nr[0]*(wr-.1),q[1]-nr[1]*(wr-.1)),(q[0]+nr[0]*(wl-.1),q[1]+nr[1]*(wl-.1)),.022,JOINT); njoint+=1
        if nm in CONC and k%2==0 and k>4 and k<g.length-5: strip_quad((q[0]-d[0]-.12*nr[0],q[1]-d[1]-.12*nr[1]),(q[0]+d[0]-.12*nr[0],q[1]+d[1]-.12*nr[1]),.022,JOINT)
        if nm in MAIN:
            wl,wr=width(q,d); 
            if wl<8.9 and wr<8.9:
                m=(q[0]+nr[0]*(wl-wr)/2,q[1]+nr[1]*(wl-wr)/2)
                if k%8<2: strip_quad((m[0]-d[0]*.6,m[1]-d[1]*.6),(m[0]+d[0]*.6,m[1]+d[1]*.6),.13,WHITE)
                for w_ in(-1,1):
                    e_=(wl+wr)/2-1.5
                    if e_>2.4: strip_quad((m[0]+nr[0]*e_*w_-d[0]*.52,m[1]+nr[1]*e_*w_-d[1]*.52),(m[0]+nr[0]*e_*w_+d[0]*.52,m[1]+nr[1]*e_*w_+d[1]*.52),.14,WHITE)
        elif nm in('Harmoniestraat','Strokapelstraat','Houtvensesteenweg') and k%6==0: strip_quad(q,(q[0]+d[0]*1.6,q[1]+d[1]*1.6),.11,WHITE)
hs=[(g,p) for g,p in segs if 'vaste' in p['LBLVERH']]; ht=STRtree([g for g,_ in hs])
def road_at(x,y):
    i=ht.nearest(Point(x,y)); g=hs[i][0]; t=g.project(Point(x,y)); a,b=g.interpolate(max(0,t-.6)),g.interpolate(min(g.length,t+.6)); L=math.hypot(b.x-a.x,b.y-a.y) or 1
    return g.distance(Point(x,y)),((b.x-a.x)/L,(b.y-a.y)/L),g.interpolate(t).coords[0][:2],hs[i][1],t
nz=0
for c in cross:
    if not inside(*c,m=12): continue
    dist,d,q,p,_=road_at(*c)
    if dist>4: continue
    wl,wr=width(q,d); wl,wr=min(wl,4.5),min(wr,4.5); nr=(-d[1],d[0]); nz+=1
    for t in np.arange(-wr+.45,wl-.3,1.0): x,y=q[0]+nr[0]*t,q[1]+nr[1]*t; strip_quad((x-d[0]*1.6,y-d[1]*1.6),(x+d[0]*1.6,y+d[1]*1.6),.5,WHITE,.018)
print('joints',njoint,'zebras',nz)
# ---- furniture
def cyl(M,x,y,z,r,h,layer,tint,n=8,r2=None,g0=None):
    r2=r if r2 is None else r2
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; f=lambda rr,t,zz:(x-CX+rr*math.cos(t),zz,CY-y-rr*math.sin(t)); M.quad(f(r,a,z),f(r,b,z),f(r2,b,z+h),f(r2,a,z+h),layer,tint,g0 or z)
    M.add([(x-CX,z+h,CY-y)]+[(x-CX+r2*math.cos(2*math.pi*i/n),z+h,CY-y-r2*math.sin(2*math.pi*i/n)) for i in range(n)],(0,1,0),[(0,0)]*(n+1),layer,tint,[q for i in range(n) for q in(0,1+i,1+(i+1)%n)],g0 or z)
def obox(M,x,y,z,d,l,h,w,layer,tint):
    """box centred on x,y oriented along d"""
    e=np.array([d[0],0,-d[1]]); f=np.array([d[1],0,d[0]]); o=np.array([x-CX,z,CY-y])-e*l/2-f*w/2; M.box(tuple(o),e*l,(0,h,0),f*w,layer,tint,z,'xXzZY')
cnt=collections.Counter(); places=[]
for e in osm.iter('node'):
    d=tags(e); 
    if not d or e.get('id') not in nodes: continue
    x,y=nodes[e.get('id')]
    if not inside(x,y,8): continue
    dist,dr,q,p,_=road_at(x,y); z=G(x,y); M=cell(x,y)[0]; k=d.get('amenity') or d.get('barrier') or d.get('highway') or d.get('man_made') or d.get('historic') or d.get('railway')
    if k=='bollard': cyl(M,x,y,z,.075,.85,PAINT,(.05,.05,.05)); cyl(M,x,y,z+.66,.078,.1,PAINT,(.75,.75,.73))
    elif k=='bench':
        obox(M,x,y,z+.42,dr,1.8,.06,.45,WOOD,(.34,.22,.13)); n_=(dr[1],-dr[0]); s_=1 if (q[0]-x)*n_[0]+(q[1]-y)*n_[1]<0 else -1; obox(M,x+n_[0]*.24*s_,y+n_[1]*.24*s_,z+.55,dr,1.8,.38,.05,WOOD,(.34,.22,.13))
        for t in(-.7,.7): obox(M,x+dr[0]*t,y+dr[1]*t,z,dr,.08,.42,.4,PAINT,(.06,.06,.06))
    elif k=='waste_basket': cyl(M,x,y,z+.25,.22,.65,PAINT,(.07,.13,.09),10)
    elif k=='post_box': obox(M,x,y,z+.7,dr,.45,.6,.35,PAINT,(.62,.03,.03)); cyl(M,x,y,z,.05,.7,PAINT,(.2,.2,.2))
    elif k=='bus_stop':
        if dist<2: n_=(dr[1],-dr[0]); x,y=q[0]+n_[0]*4.6,q[1]+n_[1]*4.6; z=G(x,y); M=cell(x,y)[0]
        cyl(M,x,y,z,.04,2.7,PAINT,(.5,.5,.5)); obox(M,x,y,z+2.1,(dr[1],-dr[0]),.5,.55,.04,PAINT,(.85,.68,.05)); obox(M,x,y,z+1.2,(dr[1],-dr[0]),.35,.5,.03,PAINT,(.85,.85,.85))
    elif k=='bicycle_parking':
        for t in range(4): xx,yy=x+dr[0]*t*.8,y+dr[1]*t*.8; obox(M,xx,yy,z+.75,(dr[1],-dr[0]),.75,.05,.05,PAINT,(.45,.46,.47)); [obox(M,xx+dr[1]*u,yy-dr[0]*u,z,dr,.05,.78,.05,PAINT,(.45,.46,.47)) for u in(-.35,.35)]
    elif k=='planter': obox(M,x,y,z,dr,1.8,.6,.8,WOOD,(.38,.36,.34)); obox(M,x,y,z+.6,dr,1.6,.18,.62,PAINT,(.07,.13,.04))
    elif k in('wayside_shrine','cross'): obox(M,x,y,z,dr,.8,1.7,.7,BRICK_R,(.5,.5,.5)); obox(M,x,y,z+1.7,dr,.95,.12,.85,STONE,(.4,.4,.4)); obox(M,x,y,z+1.82,dr,.08,.55,.08,PAINT,(.1,.1,.1)); obox(M,x,y,z+2.1,dr,.36,.07,.08,PAINT,(.1,.1,.1))
    else: k=None
    if k: cnt[k]+=1
    if 'name' in d and (set(d)&{'amenity','shop','tourism','leisure','historic'}) and '\ufffd' not in d['name'] and 'arking' not in d.get('amenity','') and d.get('tourism')!='artwork': places.append(dict(name=d['name'],x=round(x-CX,1),z=round(CY-y,1),kind=d.get('shop') and 'shop' or d.get('amenity') or 'place'))
for w in osm.iter('way'):
    d=tags(w)
    if 'name' in d and (set(d)&{'amenity','tourism','leisure','historic'}) and d.get('amenity')!='parking':
        c=[nodes[q.get('ref')] for q in w.findall('nd') if q.get('ref') in nodes]; x,y=np.mean(c,0)
        if inside(x,y,10): places.append(dict(name=d['name'],x=round(x-CX,1),z=round(CY-y,1),kind=d.get('amenity') or d.get('leisure') or 'place'))
print(cnt)
for f in grb('WGA'):       # bus shelters
    g=shape(f['geometry']); r=g.minimum_rotated_rectangle; c=np.array(r.exterior.coords)[:4]; x,y=c.mean(0)
    if not inside(x,y,8): continue
    e1,e2=c[1]-c[0],c[2]-c[1]; 
    if np.hypot(*e1)<np.hypot(*e2): e1,e2=e2,e1
    l,w=np.hypot(*e1),np.hypot(*e2); d=tuple(e1/l); z=G(x,y); M=cell(x,y)[0]; dist,dr,q,p,_=road_at(x,y); nv=(d[1],-d[0]); sg=1 if (q[0]-x)*nv[0]+(q[1]-y)*nv[1]<0 else -1
    obox(M,x,y,z+2.35,d,l+.3,.12,w+.3,PAINT,(.12,.13,.14)); bx,by=x+nv[0]*w/2*sg,y+nv[1]*w/2*sg; obox(M,bx,by,z+.15,d,l,2.0,.04,GLASS,(.5,.3,.2)); obox(M,bx-nv[0]*.4*sg,by-nv[1]*.4*sg,z+.42,d,l*.8,.06,.35,WOOD,(.3,.2,.12))
    for t in(-l/2,l/2):
        for v in(-w/2,w/2): obox(M,x+d[0]*t+nv[0]*v,y+d[1]*t+nv[1]*v,z,d,.07,2.4,.07,PAINT,(.12,.13,.14))
# ---- railway
for f in grb('WRL'):
    g=shape(f['geometry']); L=g.length
    for t in np.arange(0,L-.6,.6):
        a,b=g.interpolate(t).coords[0][:2],g.interpolate(t+.6).coords[0][:2]
        if not(inside(*a,8) and inside(*b,8)): continue
        l=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; d=((b[0]-a[0])/l,(b[1]-a[1])/l); nv=(-d[1],d[0]); z=G(*a); M=cell(*a)[0]
        K_=K[min(H-1,int((Y1-a[1])*2)),min(W-1,int((a[0]-X0)*2))]
        if K_!=5: obox(M,*a,z+.02,d,.62,.22,3.4,GRAVEL,(.34,.30,.26)); obox(M,*a,z+.2,d,.26,.12,2.5,CONCRETE,(.42,.41,.39))
        for s_ in(-.7535,.7535): obox(M,a[0]+nv[0]*s_+d[0]*.3,a[1]+nv[1]*s_+d[1]*.3,z+(.32 if K_!=5 else -.11),d,.64,.15,.07,PAINT,(.30,.22,.17))
# ---- poles and wires
WIRED=CONC|{'Schoolstraat','Hanestraatje','Hoogzand','Mussenstraat'}-{'Mussenstraat'}; P_=[]; grp=collections.defaultdict(list)
for f in grb('WPI'):
    if f['properties']['LBLTYPE']!='paal': continue
    x,y=f['geometry']['coordinates'][:2]
    if not inside(x,y,6): continue
    dist,d,q,p,t=road_at(x,y); nm=name(p); L=math.hypot(q[0]-x,q[1]-y) or 1; to=((q[0]-x)/L,(q[1]-y)/L); w=nm in WIRED; side=1 if d[0]*(y-q[1])-d[1]*(x-q[0])>0 else -1
    k=len(P_); P_.append([x-CX,G(x,y),CY-y,1 if w else 0,math.atan2(to[0],to[1])]); 
    if w: grp[nm].append(k)
wires=[]
for nm,ks in grp.items():
    left=set(ks); A=np.array([[P_[k][0],P_[k][2]] for k in ks]); deg=collections.Counter()
    pr=sorted((math.hypot(*(A[a]-A[b])),a,b) for a in range(len(ks)) for b in range(a)); par=list(range(len(ks)))
    def fd(a):
        while par[a]!=a: a=par[a]
        return a
    for dd,a,b in pr:
        if dd>62: break
        ra,rb=P_[ks[a]],P_[ks[b]]; opp=math.cos(ra[4]-rb[4])<.2
        if opp or dd<12 or deg[a]>1 or deg[b]>1 or fd(a)==fd(b): continue
        par[fd(a)]=fd(b); deg[a]+=1; deg[b]+=1; wires.append([ks[a],ks[b]])
print('poles',len(P_),'wires',len(wires))
# ---- water surfaces
wv=[];wi=[]
dt=nd.minimum_filter(heights('DTM'),5)
for g in water:
    for p in polys(g.buffer(.4).intersection(box(X0+2,Y0+2,X1-2,Y1-2))):
        p=p.simplify(.3)
        big=p.area>400 and p.length/p.area<.25
        pts,t=tri(p); lvl=np.array([dt[min(HM-1,int(Y1-y)),min(WM-1,int(x-X0))] for x,y in pts]); 
        if big: lvl[:]=np.percentile(lvl,30)
        b=len(wv); wv+=[(x-CX,float(l)-.12,CY-y) for (x,y),l in zip(pts,lvl)]; wi+=[b+q for q in t]
np.array(wv,'<f4').tofile(OUT+'water_v.bin'); np.array(wi,'<u4').tofile(OUT+'water_i.bin'); print('water tris',len(wi)//3)
ci=[]
for (i,j),(M,DT) in cells.items():
    a,b=M.bytes(),DT.bytes(); open(OUT+f'p_{i}_{j}.bin','wb').write(struct.pack('<4I',len(M.v),len(M.i),len(DT.v),len(DT.i))+a[0]+a[1]+b[0]+b[1]); ci.append((i,j,round(M.ox,2),round(M.oz,2)))
# ---- surface lookup, meta
sf=K[::2,::2].copy(); Image.fromarray(np.dstack([sf*40,(forest*255).astype(np.uint8),(wm*255).astype(np.uint8)])).save(OUT+'surf.png')
for p in places:                                             # the bakery moved up the street since it was mapped
    if 'Bakkershuys' in p['name']: p.update(name="'t Bakkershuys",x=-203.5,z=297.5)
places+=[dict(name='Bakkerij Georgette',x=68.0,z=23.0,kind='shop'),dict(name='Galerie Arbor',x=285.0,z=-1917.0,kind='shop')]
seen=set(); places=[p for p in places if not(p['name'] in seen or seen.add(p['name']))]
def ll(la,lo):
    from pyproj import Transformer; x,y=Transformer.from_crs(4326,31370,always_xy=True).transform(lo,la); return round(x-CX,1),round(CY-y,1)
park=[]
for k,g,d in land:
    if k=='parking' and g.area>40: r=g.minimum_rotated_rectangle; c=np.array(r.exterior.coords)[:4]; park.append([round(v,1) for q in c for v in(q[0]-CX,CY-q[1])])
pitch=[[d.get('sport',''),[round(v,1) for q in list(g.minimum_rotated_rectangle.exterior.coords)[:4] for v in(q[0]-CX,CY-q[1])]] for k,g,d in land if k=='pitch']
json.dump(dict(bounds=dict(x0=X0-CX,z0=CY-Y1,x1=X1-CX,z1=CY-Y0),gw=hm.shape[1],gh=hm.shape[0],streets=streets,places=places,poles=[[round(v,2) for v in p] for p in P_],wires=wires,pcells=ci,parking=park,pitches=pitch,spawn=ll(51.04095,4.80755)),open(OUT+'meta.json','w'))
print(places)

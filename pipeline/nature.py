"""Trees, shrubs, poles, wires, markings, rails, water, furniture and metadata."""
import pickle, math, struct, random, collections, os, shapely, hedges
from common import *
from scipy import ndimage as nd
from shapely.geometry import shape, Point, LineString, Polygon, box
from shapely.ops import unary_union, linemerge
from shapely.strtree import STRtree
from buildings import Mesh, tri, polys, PAINT, STONE, METAL, WOOD, CONCRETE, GLASS, GRAVEL, BRICK_R, CELL
import xml.etree.ElementTree as ET
import marks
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
ch=Polygon([(CX+a,CY+b) for a,b in((-7,-13),(32,2),(27,12),(-7,2))]) if HOME else Point(X0-99,Y0-99).buffer(1); bm=np.asarray(raster_polys([f[0] for f in feats]+[ch],res=1.0))>0; bd=nd.binary_dilation(bm,iterations=1); Km=K[::2,::2]; e1=nd.uniform_filter(half(ex),3)
o1=((np.asarray(ortho).astype(np.float32)/255)**2.2).sum(2); l1=nd.uniform_filter(half(o1),5)
col3=np.stack([nd.uniform_filter(half(np.asarray(ortho[...,c]).astype(np.float32)),5) for c in range(3)],-1)
lu=lambda *ks:np.asarray(raster_polys([g for k,g,_ in land if k in ks],res=1.0))>0
forest=lu('forest','wood'); farm=lu('farmland'); water=[shape(f['geometry']) for f in grb('WTZ')]+[g for k,g,_ in land if k=='water']; wm=np.asarray(raster_polys(water,res=1.0))>0
# doors and garages (buildings.py): the strip in front of them stays empty
op=np.zeros((H,W),bool)
if os.path.exists(W_+'openings.pkl'):
    op=np.asarray(raster_polys([Polygon([(x0,y0),(x1,y1),(x1+nx*d,y1+ny*d),(x0+nx*d,y0+ny*d)]) for kd,x0,y0,x1,y1,nx,ny in pickle.load(open(W_+'openings.pkl','rb')) if (d:={'garage':4,'door':1.6}.get(kd))]))>0
else: print('no openings.pkl: plants in front of doors and garages are not filtered')
B=np.asarray(raster_polys([f[0] for f in feats]+[ch]))>0; paved=np.load(W_+'yards.npy')&(K==0)           # private paving
hard=(K>=2)|paved|B|op|(np.asarray(raster_polys(water))>0)
at=lambda x,y:(np.clip(((Y1-np.asarray(y))*2).astype(int),0,H-1),np.clip(((np.asarray(x)-X0)*2).astype(int),0,W-1))
ways=np.array([shapely.force_2d(shape(f['geometry'])) for f in grb('Wegsegment')]); wt=STRtree(ways)
def waydist(x,y):
    p=shapely.points(x,y); w=ways[wt.nearest(p)]; return shapely.distance(p,w),p,w
def offroad():
    """carriageway depth per cell and the nearest cell beside it"""
    d,i=nd.distance_transform_edt(K==5,return_indices=True); return d.astype(np.float32)*RES,i.astype(np.int16)
rdD,(rdJ,rdI)=offroad()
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
# felled since the height scan (2013-15): plain lit grass or ploughed soil in the newer aerial photo where the crown should be, and no shadow beside it
L_=np.asarray(ortho).astype(np.float32).mean(2); tex=nd.uniform_filter(L_,3); tex=np.sqrt(np.maximum(nd.uniform_filter(L_*L_,3)-tex*tex,0))
def gone(x,y,h,r,wood):
    cx,cy,r=(x-X0)*2,(Y1-y)*2,min(max(r,2),3.5); jj,ii=np.mgrid[max(0,int(cy-2*r)):min(H,int(cy+2*r)+2),max(0,int(cx-2*r)):min(W,int(cx+2*r)+2)]
    d=(ii+.5-cx)**2+(jj+.5-cy)**2<=4*r*r; jj,ii=jj[d],ii[d]; l=L_[jj,ii]; med=np.median(l)
    if med<=(75 if wood else 62) or l.std()>=9: return False
    t50,t90=np.percentile(tex[jj,ii],(50,90)); c=ortho[jj,ii].mean(0); green=2*c[1]-c[0]-c[2]
    if t50>=(7 if green>=14 else 6) or t90>=(11 if green>=14 else 8.5) or c[0]-c[2]<=-12: return False
    U,V=np.meshgrid(np.arange(r+.5,max(6,min(1.2*h,22)),.5),np.arange(-1.5,1.6,.5))                        # the shadow falls to the west-north-west
    sl=L_[np.clip((cy+2*(-.2*U-.98*V)).astype(int),0,H-1),np.clip((cx+2*(-.98*U+.2*V)).astype(int),0,W-1)]
    return (sl<.72*med).mean()<.04
keep=np.array([not gone(*q) for q in zip(e,nn,h,R_,f_)]); print('trees gone from the aerial photo',int((~keep).sum()))
# trunks off the tracks and paths: the highest point of a closed canopy is not where the trunk stands
d,p,w=waydist(e,nn); q=shapely.get_coordinates(shapely.line_interpolate_point(w,shapely.line_locate_point(w,p))); v=np.c_[e,nn]-q; v/=np.maximum(np.hypot(*v.T),1e-6)[:,None]
j,i=at(e,nn); move=(d<1.6)|(K[j,i]==5); m=np.where((d<1.6)[:,None],q+v*1.7,np.c_[e,nn]); j,i=at(m[:,0],m[:,1])
onrd=np.nonzero(move&(K[j,i]==5))[0]
if len(onrd):
    t=np.c_[X0+(rdI[j[onrd],i[onrd]]+.5)*RES,Y1-(rdJ[j[onrd],i[onrd]]+.5)*RES]; u=t-m[onrd]; m[onrd]=t+u/np.maximum(np.hypot(*u.T),1e-6)[:,None]*.5
e=np.where(move,m[:,0],e); nn=np.where(move,m[:,1],nn); j,i=at(e,nn)
bad=move&((K[j,i]>=3)|B[j,i]|(waydist(e,nn)[0]<1.2)|wm[np.clip((Y1-nn).astype(int),0,HM-1),np.clip((e-X0).astype(int),0,WM-1)])
pv=np.all([paved[at(e+a,nn+b)] for a in(-.5,0,.5) for b in(-.5,0,.5)],0)
print('trunks moved off ways',int((move&~bad&keep).sum()),'dropped there',int((bad&keep).sum()),'on private paving',int((pv&keep&~bad).sum()),'before a door',int((op[j,i]&keep&~bad&~pv).sum()))
keep&=~bad&~pv&~op[j,i]; e,nn,h,R_,kind=e[keep],nn[keep],h[keep],R_[keep],kind[keep]
T_=np.c_[e-CX,gy(e,nn),CY-nn,h,R_,kind].astype('<f4'); print('trees',len(T_),collections.Counter(kind.tolist()))
# ---- shrubs + hedges
sh=(n1>.55)&(n1<3.2)&~bd&(e1>-.02)&((Km<3))&~forest&~farm&~wm&(nd.maximum_filter(s,5)<4.5)
j,i=np.nonzero(sh); lone=nd.uniform_filter(sh.astype(np.float32),3)[j,i]*9; hh=n1[j,i]; big=nd.uniform_filter(sh.astype(np.float32),7)[j,i]*49; hedge=(lone>=3)&(hh<2.7)&(hh>.75)&(big<26)&(nd.distance_transform_edt(~bm)[j,i]<28); keep=hedge|((lone>=2)&((i+j)%2==0)); j,i,hedge=j[keep],i[keep],hedge[keep]
C=np.c_[X0+i[hedge]+.5,Y1-j[hedge]-.5]                                  # hedge cells -> straight runs, laid along the plot edge where they match it
Rn,left=hedges.runs(C,n1[j[hedge],i[hedge]].astype(float))
dom=[shape(f['geometry']) for f in grb('WBN')]; Dm=np.asarray(raster_polys(dom))>0
edges=[LineString([a[:2],b[:2]]) for g in dom for r in [g.exterior,*g.interiors] for a,b in zip(r.coords,list(r.coords)[1:]) if math.dist(a[:2],b[:2])>2]
Rn,snapped=hedges.snap(Rn,edges,inside=lambda x,y:not(Dm[at(x,y)] or B[at(x,y)]))
def blocked(p,u,w):
    return sum(int(hard[at(p[0]+u[0]*s_-u[1]*t*w,p[1]+u[1]*s_+u[0]*t*w)]) for s_ in(-.35,0,.35) for t in(-.35,0,.35))>=3
def hrows(b):
    """blocks (x,y,h,width,angle) -> instance rows; the fraction of the type 4 carries the direction"""
    return np.c_[b[:,0]-CX,gy(b[:,0],b[:,1]),CY-b[:,1],b[:,2],b[:,3]/1.3,4+np.maximum(b[:,4]/math.pi*.9,1e-4)]
def clear(A):
    """drop round bushes with a third or more of their area on hard ground or before a door"""
    x,y=A[:,0]+CX,CY-A[:,2]; return A[np.mean([hard[at(x+a,y+b)] for a in(-.4,0,.4) for b in(-.4,0,.4)],0)<.32]
# the other cells stay loose bushes
lone_=np.nonzero(hedge)[0][left]; loose=~hedge; loose[lone_]=True; j,i=j[loose],i[loose]
e=X0+i+.5+rng.uniform(-.22,.22,len(i)); nn=Y1-j-.5+rng.uniform(-.22,.22,len(i))
S_=[clear(np.c_[e-CX,gy(e,nn),CY-nn,np.clip(n1[j,i]*1.05,.7,3),np.full(len(i),.85),rng.integers(0,4,len(i))]),hrows(hedges.blocks(Rn,blocked))]
print('hedge runs',len(Rn),'on the plot edge',snapped,'blocks',len(S_[1]),'loose cells',int(left.sum()))
osm=ET.parse(R+'osm.xml').getroot(); tags=lambda e:{t.get('k'):t.get('v') for t in e.findall('tag')}
for w in osm.iter('way'):
    d=tags(w)
    if d.get('barrier')=='hedge':
        c=[nodes[q.get('ref')] for q in w.findall('nd') if q.get('ref') in nodes]
        if len(c)>1:
            for p0,p1 in zip(np.array(c),np.array(c)[1:]):
                if math.dist(p0,p1)>.4: S_.append(hrows(hedges.blocks([(p0,p1,[1.4],1)],blocked,w=.9,lim=(1.4,1.4))))
# low box hedges in the narrow planted strips beside the carriageway (GRB verge faces), only where the height scan has something low
beds=pickle.load(open(W_+'beds.pkl','rb')); strip=[f for f,k,_ in faces if k=='verge' and 2<f.area<45 and f.area/(f.length/2)<1.6 and f not in beds]; n3=nd.maximum_filter(n1,3); nbox=0
for f in strip:
    r=f.minimum_rotated_rectangle; c=np.array(r.exterior.coords)[:4]; a,b=(c[0]+c[3])/2,(c[1]+c[2])/2
    if np.hypot(*(c[1]-c[0]))<np.hypot(*(c[2]-c[1])): a,b=(c[0]+c[1])/2,(c[2]+c[3])/2
    L=np.hypot(*(b-a)); wd=min(.6,min(math.dist(c[0],c[1]),math.dist(c[1],c[2]))-.3)
    if L<3 or wd<.3: continue
    u=(b-a)/L; q=a+u*np.arange(.3,L-.2,.85)[:,None]; hs=n3[np.clip((Y1-q[:,1]).astype(int),0,HM-1),np.clip((q[:,0]-X0).astype(int),0,WM-1)]
    if .4<=np.median(hs)<=1.6: S_.append(hrows(hedges.blocks([(a+u*.3,b-u*.3,hs,1)],blocked,w=wd,lim=(.5,1.1)))); nbox+=1
for f in beds:                                                      # planted beds along the red cycle tracks (faces.py), clipped low
    c=np.array(f.exterior.coords)[:4]; a,b=(c[0]+c[3])/2,(c[1]+c[2])/2; u=(b-a)/np.hypot(*(b-a)); S_.append(hrows(hedges.blocks([(a+u*.35,b-u*.35,[.55],1)],None,w=max(.45,math.dist(c[1],c[2])-.35),lim=(.5,.6))))
print('planted beds',len(beds),'verge box hedges',nbox,'of',len(strip),'strips')
S_=np.vstack(S_).astype('<f4'); inb=lambda A:A[own(A[:,0]+CX,CY-A[:,2],4)]
T_,S_=inb(T_),inb(S_); 
# woods and hedgerows in the countryside outside the mapped rectangle (invented, only there to close the horizon)
q=rng.uniform((X0-1100,Y0-1100),(X1+1100,Y1+1100),(90000,2)); ds=np.maximum(np.maximum(X0-q[:,0],q[:,0]-X1),np.maximum(Y0-q[:,1],q[:,1]-Y1)); nz_=nd.gaussian_filter(rng.random((120,120)),2.2); nz_=(nz_-nz_.mean())/nz_.std(); v_=nd.map_coordinates(nz_,((q[:,1]-Y0+1200)/60,(q[:,0]-X0+1200)/60),order=1,mode='wrap')
hr=(np.abs((q[:,0]*.83+q[:,1]*.55)%310-155)<4)|(np.abs((q[:,1]*.83-q[:,0]*.55)%270-135)<4)
q=q[(ds>6)&((v_>.55)|(hr&(v_>-.9)))]
for _,(a,b,c,d) in OLDER: q=q[np.maximum(np.maximum(a-q[:,0],q[:,0]-c),np.maximum(b-q[:,1],q[:,1]-d))>1100]            # that village has its own horizon
m_=len(q); kk=np.where(rng.random(m_)<.3,1,0); h_=rng.uniform(9,21,m_); T_=np.vstack([T_,np.c_[q[:,0]-CX,gy(q[:,0],q[:,1]),CY-q[:,1],h_,np.clip(h_*.24,2,5),kk].astype('<f4')]); print('horizon trees',m_)
from btypes import CLEAR, GROWN
from streetfronts import GREEN
HG_,TG_,CG_=GREEN() if HOME else HAND('GREEN',([],[],[])); CLEAR=CLEAR+CG_; GROWN=GROWN+TG_
clr=lambda A:A[np.all([np.hypot(A[:,0]-x,A[:,2]-z)>r for x,z,r in CLEAR],0)]; T_,S_=clr(T_),clr(S_)
S_=np.vstack([S_]+[hrows(hedges.blocks([(np.array((x0+CX,CY-z0)),np.array((x1+CX,CY-z1)),[h],1)],None,w=w,lim=(h,h))) for x0,z0,x1,z1,h,w in HG_]).astype('<f4')
T_=np.vstack([T_,np.array([[x,G(x+CX,CY-z),z,h_,r_,k_] for x,z,h_,r_,k_ in GROWN],'<f4')])
S_=S_[waydist(S_[:,0]+CX,CY-S_[:,2])[0]>=1.2]                                   # no bushes on the centreline of a way
print('shrubs',len(S_)); T_.tofile(OUT+'trees.bin'); S_.tofile(OUT+'shrubs.bin')
# ---- roads
segs=[(shape(f['geometry']),f['properties']) for f in grb('Wegsegment')]; road=unary_union([f.buffer(.01) for f,k,_ in faces if k=='road']); rp=[p for p in polys(road)]; rt=STRtree(rp)
name=lambda p:next((v for v in(p['LSTRNM'],p['RSTRNM']) if v and v!='nvt'),None)
CONC={'Vennekensstraat','Strokapelstraat','Harmoniestraat','Provinciebaan','Langestraat','Houtvensesteenweg'}
if not HOME: CONC=set(HAND('CONC',None) or street_names(lambda d:d.get('surface')=='concrete'))|set(HAND('SLABS')); print('concrete streets',CONC)
cells={}
def cell(x,y):
    k=(int((x-X0)//CELL),int((Y1-y)//CELL))
    if k not in cells: ox,oz=X0+(k[0]+.5)*CELL-CX,CY-(Y1-(k[1]+.5)*CELL); cells[k]=(Mesh(ox,oz),Mesh(ox,oz))
    return cells[k]
inside=lambda x,y,m=3:own(x,y,m)
def strip_quad(a,b,w,tint,lift=.014,layer=PAINT):
    """flat ribbon a->b of width w draped on the ground"""
    L=math.hypot(b[0]-a[0],b[1]-a[1]); 
    if L<.05 or not inside(*a) or not inside(*b): return
    nx,ny=-(b[1]-a[1])/L*w/2,(b[0]-a[0])/L*w/2; n=max(1,int(math.ceil(L/1.0))); M=cell((a[0]+b[0])/2,(a[1]+b[1])/2)[1]
    for i in range(n):
        p,q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in(i/n,(i+1)/n)]
        P=[(x-CX,G(x,y)+lift,CY-y) for x,y in((p[0]-nx,p[1]-ny),(q[0]-nx,q[1]-ny),(q[0]+nx,q[1]+ny),(p[0]+nx,p[1]+ny))]; M.quad(*P,layer,tint,0)
streets=[]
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
for g,p in segs:
    nm=name(p); c=[q[:2] for q in g.coords]; hard='vaste' in p['LBLVERH'] and p['LBLMORF']!='aardeweg' and not p['LBLMORF'].startswith('wandel')
    streets.append(dict(n=nm,h=int(hard),c=int(nm in CONC),p=[round(v,1) for q in c for v in(q[0]-CX,CY-q[1])]))
hs=[(g,p) for g,p in segs if 'vaste' in p['LBLVERH']]; ht=STRtree([g for g,_ in hs])
def road_at(x,y):
    i=ht.nearest(Point(x,y)); g=hs[i][0]; t=g.project(Point(x,y)); a,b=g.interpolate(max(0,t-.6)),g.interpolate(min(g.length,t+.6)); L=math.hypot(b.x-a.x,b.y-a.y) or 1
    return g.distance(Point(x,y)),((b.x-a.x)/L,(b.y-a.y)/L),g.interpolate(t).coords[0][:2],hs[i][1],t
def tri_mark(a,b,c,tint,lift=.018):
    """flat triangle (counter-clockwise from above) draped on the ground"""
    M=cell(*a)[1]; M.add([(x-CX,G(x,y)+lift,CY-y) for x,y in(a,b,c)],(0,1,0),[(0,0)]*3,PAINT,tint,[0,1,2],G(*a))
marks.draw(strip_quad,tri_mark,width,segs,name,CONC,inside,osm,nodes,K)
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
    if not HOME and any(math.dist((x-CX,CY-y),q_)<3 for q_ in HAND('NOPROP')): continue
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
WIRED=CONC|{'Schoolstraat','Hanestraatje','Hoogzand','Mussenstraat'}-{'Mussenstraat'} if HOME else set(HAND('WIRED',CONC)); P_=[]; grp=collections.defaultdict(list)
WAYS=[LineString([(CX+a,CY-b) for a,b in p]) for p,w,k in HAND('PATHS')]                  # lamps along a path of its own carry no wires
BP=[f[0] for f in feats]; bt=STRtree(BP); moved=isles=0
for f in grb('WPI'):
    if f['properties']['LBLTYPE']!='paal': continue
    x,y=f['geometry']['coordinates'][:2]
    if not inside(x,y,6): continue
    for k in bt.query(Point(x,y),predicate='intersects'):          # surveyed just inside a wall: step out
        r=BP[k].exterior; o=r.interpolate(r.project(Point(x,y))); l=math.hypot(o.x-x,o.y-y)
        if l>.01: x,y=o.x+(o.x-x)/l*.15,o.y+(o.y-y)/l*.15; moved+=1
    island=False; j,i=at(x,y)
    if K[j,i]==5:                                                  # on the carriageway: to its edge, or a raised island if far in
        if rdD[j,i]<1.7:
            tx,ty=X0+(rdI[j,i]+.5)*RES,Y1-(rdJ[j,i]+.5)*RES; l=math.hypot(tx-x,ty-y) or 1; ox,oy=float(tx+(tx-x)/l*.3),float(ty+(ty-y)/l*.3); x,y=(float(tx),float(ty)) if K[at(ox,oy)]==5 else (ox,oy); moved+=1
        else: island=True
    dist,d,q,p,t=road_at(x,y); nm=name(p); L=math.hypot(q[0]-x,q[1]-y) or 1; to=((q[0]-x)/L,(q[1]-y)/L); w=nm in WIRED and not any(q_.distance(Point(x,y))<4 for q_ in WAYS); side=1 if d[0]*(y-q[1])-d[1]*(x-q[0])>0 else -1
    k=len(P_); P_.append([x-CX,G(x,y),CY-y,1 if w else 0,math.atan2(to[0],to[1])]); 
    if island: obox(cell(x,y)[0],x,y,G(x,y)-.05,d,2.5,.17,1.2,CONCRETE,(.42,.41,.39)); P_[k][1]+=.12; isles+=1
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
print('poles',len(P_),'wires',len(wires),'poles moved',moved,'islands',isles)
# ---- water surfaces
wv=[];wi=[]; older_=unary_union([box(a+2,b+2,c-2,d-2) for _,(a,b,c,d) in OLDER])
dt=nd.minimum_filter(heights('DTM'),5)
for g in water:
    for p in polys(g.buffer(.4).intersection(box(X0+2,Y0+2,X1-2,Y1-2)).difference(older_) if OLDER else g.buffer(.4).intersection(box(X0+2,Y0+2,X1-2,Y1-2))):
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
for p in places if HOME else ():                                             # the bakery moved up the street since it was mapped
    if 'Bakkershuys' in p['name']: p.update(name="'t Bakkershuys",x=-203.5,z=297.5)
places+=[dict(name='Bakkerij Georgette',x=68.0,z=23.0,kind='shop'),dict(name='Galerie Arbor',x=285.0,z=-1917.0,kind='shop')] if HOME else list(HAND('PLACES'))
if not HOME: places=[{**p,**HAND('MOVED',{}).get(p['name'],{})} for p in places if p['name'] not in HAND('GONE')]
seen=set(); places=[p for p in places if not(p['name'] in seen or seen.add(p['name']))]
def ll(la,lo):
    from pyproj import Transformer; x,y=Transformer.from_crs(4326,31370,always_xy=True).transform(lo,la); return round(x-CX,1),round(CY-y,1)
park=[]
for k,g,d in land:
    if k=='parking' and g.area>40: r=g.minimum_rotated_rectangle; c=np.array(r.exterior.coords)[:4]; park.append([round(v,1) for q in c for v in(q[0]-CX,CY-q[1])])
pitch=[[d.get('sport',''),[round(v,1) for q in list(g.minimum_rotated_rectangle.exterior.coords)[:4] for v in(q[0]-CX,CY-q[1])]] for k,g,d in land if k=='pitch']
if not HOME: pitch=[[k,q if math.dist(q[:2],q[2:4])<=math.dist(q[2:4],q[4:6]) else q[2:]+q[:2]] for k,q in pitch if not any(math.dist(p,((q[0]+q[4])/2,(q[1]+q[5])/2))<25 for p in HAND('NOPITCH'))]      # goal line first; without the disused fields
json.dump(dict(bounds=dict(x0=X0-CX,z0=CY-Y1,x1=X1-CX,z1=CY-Y0),gw=hm.shape[1],gh=hm.shape[0],streets=streets,places=places,poles=[[round(v,2) for v in p] for p in P_],wires=wires,pcells=ci,parking=park,pitches=pitch,spawn=ll(51.04095,4.80755) if HOME else [AREAS[AREA]['church'][0]-CX,CY-AREAS[AREA]['church'][1]]),open(OUT+'meta.json','w'))
print(places)

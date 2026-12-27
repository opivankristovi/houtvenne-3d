"""Parked cars and street-name plates (positions only) -> life.json"""
import pickle, math, random, json
from common import *
import xml.etree.ElementTree as ET
from shapely.ops import unary_union
from scipy import ndimage as nd
from shapely.geometry import shape, Point, LineString
from shapely.strtree import STRtree
random.seed(11); rng=np.random.default_rng(11)
K=np.load(W_+'K.npy'); feats=pickle.load(open(W_+'bfeats.pkl','rb')); meta=json.load(open(OUT+'meta.json')); surf=np.asarray(Image.open(OUT+'surf.png'))
bld=np.asarray(raster_polys([f[0] for f in feats]))>0; free=(K==3)&~nd.binary_dilation(bld,iterations=1)
_,XN=pickle.load(open(W_+'osm.pkl','rb'))
ya=np.load(W_+'yards.npy')&~nd.binary_dilation(bld,iterations=1); lb,_n=nd.label(nd.binary_erosion((ya|(K>=3))&~bld,iterations=1)); hit=np.zeros(_n+1,bool); hit[np.unique(lb[K>=3])]=True; hit[0]=False
free|=ya&nd.binary_dilation(hit[lb],iterations=2)&(nd.distance_transform_edt(K<3)*.5<14)
for q_ in ET.parse(R+'osm.xml').getroot().iter('node'):                          # keep zebra landings clear
    if any(t.get('k')=='highway' and t.get('v')=='crossing' for t in q_.findall('tag')) and q_.get('id') in XN:
        x_,y_=XN[q_.get('id')]; a_,b_=int((x_-X0)*2),int((Y1-y_)*2); free[max(b_-18,0):b_+18,max(a_-18,0):a_+18]=False
          # drives too
ty=pickle.load(open(W_+'btypes.pkl','rb')); sch=unary_union([f[0].buffer(0 if HOME else 15) for f in feats if ty.get(f[2])=='school']); sch=[sch.convex_hull.buffer(1)] if HOME else [q.convex_hull.buffer(-14) for q in(sch.geoms if hasattr(sch,'geoms') else [sch])]; free&=~(np.asarray(raster_polys(sch))>0)   # no cars in the playground
pt=np.zeros_like(free); T=np.fromfile(OUT+'trees.bin','<f4').reshape(-1,6); S=np.fromfile(OUT+'shrubs.bin','<f4').reshape(-1,6)
for A in (T[:,[0,2]],S[:,[0,2]],np.array(meta['poles'])[:,[0,2]]):
    i=((A[:,0]+CX-X0)*2).astype(int); j=((A[:,1]+Y1-CY)*2).astype(int); ok=(i>=0)&(j>=0)&(i<W)&(j<H); pt[j[ok],i[ok]]=1
free&=~nd.binary_dilation(pt,iterations=1); near=nd.distance_transform_edt(~bld)*.5
segs=[(shape(f['geometry']),f['properties']) for f in grb('Wegsegment') if 'vaste' in f['properties']['LBLVERH']]; st=STRtree([g for g,_ in segs])
nm_=lambda p:(p['LSTRNM'] or 'nvt')!='nvt' or (p['RSTRNM'] or 'nvt')!='nvt'
def road(x,y):
    p=Point(x,y); g=segs[st.nearest(p)][0]; t=g.project(p); a,b=g.interpolate(max(0,t-1)),g.interpolate(min(g.length,t+1)); L=math.hypot(b.x-a.x,b.y-a.y) or 1; q=g.interpolate(t)
    return g.distance(p),((b.x-a.x)/L,(b.y-a.y)/L),(q.x,q.y)
SX,SY=np.meshgrid(np.linspace(-1.05,1.05,6),np.linspace(-2.5,2.5,11))
land,_=pickle.load(open(W_+'osm.pkl','rb')); PK=np.asarray(raster_polys([g for k,g,d in land if k=='parking' and g.area>40]))>0
AX=np.asarray(raster_polys([g.buffer(3.2) for g,p in segs if nm_(p)]))>0
lot=(((K==3)|(K==5)|(K==0))&PK&~AX)&~nd.binary_dilation(bld|(pt>0),iterations=1)
from streetfronts import NOCAR, spot
if not HOME: NOCAR=HAND('NOCAR')
NC_=[(*spot(F_,s,t),r) for F_,s,t,r in NOCAR]                            # keep the view of the pinned places open
def fits(x,y,d,free=free):
    if any(math.hypot(x-CX-a,CY-y-b)<r for a,b,r in NC_): return False
    e=x+SX*-d[1]+SY*d[0]; n=y+SX*d[0]+SY*d[1]; i=((e-X0)*2).astype(int); j=((Y1-n)*2).astype(int)
    return own(x,y,4) and i.min()>=8 and j.min()>=8 and i.max()<W-8 and j.max()<H-8 and free[j,i].mean()>.975
def blocks(x,y,d,q):
    """would a car here leave less than 1 m of a narrow pavement free?"""
    r=(x-q[0],y-q[1]); L=math.hypot(*r)
    if L<.5: return False
    r=(r[0]/L,r[1]/L); t=np.arange(0,16,.25); k=K[np.clip(((Y1-q[1]-r[1]*t)*2).astype(int),0,H-1),np.clip(((q[0]+r[0]*t-X0)*2).astype(int),0,W-1)]
    road_=np.nonzero(k==5)[0]
    if not len(road_): return False
    p=road_[0]
    while p<len(k) and k[p]==5: p+=1
    while p<len(k) and k[p]!=3 and k[p]!=5: p+=1             # past a cycle path or verge to the pavement
    n=p
    while n<len(k) and k[n]==3: n+=1
    s,w=p*.25,(n-p)*.25; a=abs(d[0]*r[0]+d[1]*r[1])*2.25+abs(d[0]*r[1]-d[1]*r[0])*.92; lo,hi=L-a,L+a
    return 0<w<=3.2 and lo<s+w-.3 and hi>s+.3 and max(0,lo-s)+max(0,s+w-hi)<1
cars=[]; grid={}
def far(x,y,r):
    a,b=int(x//16),int(y//16)
    return all(math.hypot(x-u,y-v)>r for i in(-1,0,1) for j in(-1,0,1) for u,v in grid.get((a+i,b+j),()))
def put(x,y,d):
    if random.random()<.5: d=(-d[0],-d[1])
    # yaw: 0 = facing north (-z), positive = left
    cars.append([round(x-CX,2),round(CY-y,2),round(math.atan2(-d[0],d[1]),3),random.choices([0,1,2,3],[44,24,26,6])[0],random.choices(range(9),[22,20,24,9,9,4,5,3,4])[0]]); grid.setdefault((int(x//16),int(y//16)),[]).append((x,y))
for p in meta['parking']:
    c=np.array(p).reshape(4,2); c=np.c_[c[:,0]+CX,CY-c[:,1]]; a,b=c[1]-c[0],c[3]-c[0]; la,lb=np.hypot(*a),np.hypot(*b)
    if la<lb: a,b,la,lb=b,a,lb,la
    a,b=a/la,b/lb; n=0
    for v in np.arange(2.9,lb-2.4,8.5 if lb>14 else 99):
        for u in np.arange(1.6,la-1.4,2.75):
            x,y=c[0]+a*u+b*v
            if random.random()<.42 and fits(x,y,tuple(b),lot) and far(x,y,2.5): put(x,y,tuple(b)); n+=1
npark=len(cars); jj,ii=np.nonzero(free&(near<13)&(near>1.2)); o=rng.permutation(len(jj))[:40000]
for k in o:
    if len(cars)-npark>=(470 if HOME else round(48e-6*WM*HM)): break
    x,y=X0+(ii[k]+.5)/2,Y1-(jj[k]+.5)/2
    if not far(x,y,15 if random.random()<.72 else 5.6): continue
    r,d,q=road(x,y)
    if r>32: continue
    pr=(-d[1],d[0]); opts=[pr,d] if r>5.5 else [d]
    for e in opts:
        if fits(x,y,e) and not blocks(x,y,e,q): put(x,y,e); break
signs=[]; named=[(g,p) for g,p in segs if (p['LSTRNM'] or 'nvt')!='nvt' or (p['RSTRNM'] or 'nvt')!='nvt']; nm=lambda p:p['LSTRNM'] if p['LSTRNM'] and p['LSTRNM']!='nvt' else p['RSTRNM']; used=[]
ends={}
for g,p in named:
    c=[q[:2] for q in g.coords]
    for a in (c[0],c[-1]): ends.setdefault((round(a[0]),round(a[1])),set()).add(nm(p))
for g,p in named:
    for rev in (0,1):
        c=[q[:2] for q in g.coords]; c=c[::-1] if rev else c; k=(round(c[0][0]),round(c[0][1]))
        if len(ends[k])<2 or g.length<18 or any(n==nm(p) and math.hypot(c[0][0]-u,c[0][1]-v)<45 for n,u,v in used): continue
        L=LineString(c); done=0
        for t in (6,8,10):
            a,b=L.interpolate(t),L.interpolate(t+1); d=(b.x-a.x,b.y-a.y); m=math.hypot(*d) or 1; d=(d[0]/m,d[1]/m)
            for s in (1,-1):
                for w in np.arange(2.2,8,.4):
                    x,y=a.x-d[1]*w*s,a.y+d[0]*w*s; i,j=int((x-X0)*2),int((Y1-y)*2)
                    if not own(x,y,6): break
                    if K[j,i]>=4: continue
                    if K[j-1:j+2,i-1:i+2].max()<4 and not bld[j-2:j+3,i-2:i+3].any() and not pt[j-1:j+2,i-1:i+2].any(): signs.append([round(x-CX,2),round(CY-y,2),round(math.atan2(-d[0],d[1]),3),nm(p)]); used.append((nm(p),*c[0])); done=1; break
                if done: break
            if done: break
json.dump(dict(cars=cars,signs=signs),open(OUT+'life.json','w'),ensure_ascii=False); print('cars',len(cars),'in car parks',npark,'signs',len(signs),len({s[3] for s in signs}))

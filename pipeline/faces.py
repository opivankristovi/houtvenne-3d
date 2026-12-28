"""Split the GRB road domain into carriageway / paving / red cycle path / verge / track faces."""
import pickle, collections
from common import *
from shapely.geometry import shape, LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
wbn=[shape(f['geometry']) for f in grb('WBN')]
lines=[shape(f['geometry']) for f in grb('WGO')]
segs=[(shape(f['geometry']),f['properties']) for f in grb('Wegsegment')]
dom=unary_union([g.buffer(0.02) for g in wbn])
tree=STRtree(lines)
faces=[]
for g in wbn:
    ls=[]
    for i in tree.query(g): 
        l=lines[i]
        # extend the ends slightly so nearly-touching lines close
        c=list(l.coords) if l.geom_type=='LineString' else None
        if not c or len(c)<2: continue
        def ext(a,b,e=.25):
            d=np.hypot(b[0]-a[0],b[1]-a[1]) or 1; return (b[0]+(b[0]-a[0])/d*e,b[1]+(b[1]-a[1])/d*e)
        c=[p[:2] for p in c]; c=[ext(c[1],c[0])]+c+[ext(c[-2],c[-1])]
        ls.append(LineString(c))
    m=unary_union([g.boundary]+ls)
    faces+=[f for f in polygonize(m) if f.representative_point().within(g) and f.area>.3]
B0=box(X0+1,Y0+1,X1-1,Y1-1); faces=[q for f in faces if f.intersects(B0) for q in [f.intersection(B0)] if q.geom_type=='Polygon' and q.area>.3]
print('faces',len(faces))
ortho=np.zeros((H,W,3),np.uint8)
for f in glob.glob(R+'ortho_*.jpg'):
    i,j=map(int,re.findall(r'_(\d+)_(\d+)',f)[0])
    t=np.asarray(Image.open(f).reduce(2)); x=i*1000; y=H-(j+1)*1000
    ys,xs=max(0,y),x; tt=t[ys-y:,:max(0,W-x)]; ortho[ys:ys+tt.shape[0],xs:xs+tt.shape[1]]=tt

import os
if not os.path.exists(W_+'ortho.npy'): np.save(W_+'ortho.npy',ortho)
st=STRtree([s for s,_ in segs]); out=[]
houses=[shape(f['geometry']) for f in grb('GBG')]; ht=STRtree(houses)
def stats(f):
    x0,y0,x1,y1=f.bounds
    a,b=int((x0-X0)/RES),int((Y1-y1)/RES); w,h=int((x1-x0)/RES)+2,int((y1-y0)/RES)+2
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).polygon([((p[0]-X0)/RES-a,(Y1-p[1])/RES-b) for p in f.exterior.coords],fill=1)
    sub=ortho[max(b,0):b+h,max(a,0):a+w]; m=np.asarray(im)[:sub.shape[0],:sub.shape[1]]>0
    s=sub[m].astype(float)
    if len(s)<3: return None
    l=s.sum(1); s=s[l>np.percentile(l,45)]   # prefer the sunlit half
    return s.mean(0)
for f in faces:
    kind=None; L=collections.defaultdict(float); nm=None
    for i in st.query(f):
        s,p=segs[i]; q=s.intersection(f).length
        if q>0: L['t' if (p['LBLMORF']=='aardeweg' or 'losse' in p['LBLVERH'] and 'zowel' not in p['LBLVERH']) else 'f' if p['LBLMORF'].startswith('wandel') else 'r']+=q
    c=stats(f)
    if c is None: continue
    s=c.sum()+1; exg=(2*c[1]-c[0]-c[2])/s; red=(c[0]-(c[1]+c[2])/2)/s
    if L and max(L.values())>2.5: kind={'r':'road','t':'track','f':'pave'}[max(L,key=L.get)]
    elif red>.055 and exg<.03: kind='red'
    elif exg>.045: kind='verge'
    else: kind='pave'
    if kind=='pave' and not L and c.sum()<300:   # dark roadside strips away from houses are shaded verges, not paving
        d=houses[ht.nearest(f)].distance(f)
        if d>9 or (d>4 and c.sum()<210): kind='verge'
    out.append((f,kind,c))
# long reddish strips running along a carriageway are cycle paths, whatever the segment data calls them
hue=lambda c:((c[0]-(c[1]+c[2])/2)/(c.sum()+1),(2*c[1]-c[0]-c[2])/(c.sum()+1))
rds=unary_union([f for f,k,_ in out if k=='road']).buffer(2.6)
# where OSM tags a separate cycle track, a fainter red is enough: the same track otherwise flips between red and grey along its length
import xml.etree.ElementTree as ET
from pyproj import Transformer
T=Transformer.from_crs(4326,31370,always_xy=True); osm=ET.parse(R+'osm.xml').getroot()
nodes={e.get('id'):T.transform(float(e.get('lon')),float(e.get('lat'))) for e in osm if e.tag=='node'}
ways=[([nodes[q.get('ref')] for q in e.findall('nd') if q.get('ref') in nodes],{t.get('k'):t.get('v') for t in e.findall('tag')}) for e in osm if e.tag=='way']
tr=unary_union([LineString(c) for c,d in ways if len(c)>1 and any(k.startswith('cycleway') and v=='track' for k,v in d.items())]).buffer(8)
long_=lambda f:f.length>80 and 2*f.area/f.length<5
cyc=[i for i,(f,k,c) in enumerate(out) if (k in('track','pave') and hue(c)[0]>.045 and hue(c)[1]<.02 and long_(f) and f.intersection(rds).area>.6*f.area)
     or (k=='pave' and hue(c)[0]>.03 and long_(f) and f.intersection(tr).area>.7*f.area)]
GREY=Point(CX-14,CY+211) if HOME else Point(0,0); cyc=[i for i in cyc if out[i][0].distance(GREY)>4]          # the shoulder along the field in Vennekensstraat is plain grey in the photo
for i in cyc: f,k,c=out[i]; out[i]=(f,'red',c); print('cycle path',k,round(f.area),round(f.length),round(f.centroid.x-CX),round(CY-f.centroid.y))
if cyc:
    u=unary_union([out[i][0] for i in cyc]).buffer(.4)
    for i,(f,k,c) in enumerate(out):
        if k in('pave','verge') and f.area<40 and hue(c)[0]>.04 and hue(c)[1]<.045 and f.intersects(u): out[i]=(f,'red',c)
# planted beds inside the red strips
import beds, shapely
bd=beds.find([f for f,k,_ in out if k=='red' and f.length>80],[f for f,k,_ in out if k=='road'],[shapely.force_2d(s) for s,_ in segs]); bu=unary_union(bd); print('planted beds',len(bd)); pickle.dump(bd,open(W_+'beds.pkl','wb')); cut=[]
for f,k,c in out:
    if k!='red' or not f.intersects(bu): cut.append((f,k,c)); continue
    r=f.difference(bu); cut+=[(q,k,c) for q in(r.geoms if hasattr(r,'geoms') else [r]) if q.geom_type=='Polygon' and q.area>.05]
out=cut+[(f,'verge',None) for f in bd]
# unpaved paths without a road-domain polygon
extra=[]
for s,p in segs:
    r=s.difference(dom)
    if r.length<4: continue
    paved='vaste' in p['LBLVERH'] and p['LBLMORF']!='aardeweg'
    w=1.25 if p['LBLMORF'].startswith('wandel') else (1.9 if paved else 1.45)
    extra.append((r.buffer(w,cap_style=2),'road' if paved else 'track',None))
out+=extra
if not HOME:                                                                # street parts the land register or the aerial photo labels wrongly
    at_=lambda x,z:next(i for i,(f,k,_) in enumerate(out) if k in('road','pave','red') and f.contains(Point(CX+x,CY-z)))
    for x,z,k in HAND('KIND'): i=at_(x,z); out[i]=(out[i][0],k,out[i][2])
    for x,z,x1,z1,w in HAND('RED'):                                         # red cycle strip, w wide, on the pavement at x,z along the carriageway at x1,z1
        i=at_(x,z); f,_,c=out[i]; b=out[at_(x1,z1)][0].buffer(w); ps=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.3]
        out[i:i+1]=[(q,'red',c) for q in ps(f.intersection(b))]+[(q,'pave',c) for q in ps(f.difference(b))]
    for pts,w,k in HAND('PATHS'):                                           # a path the land register does not draw apart from its verge
        p=LineString([(CX+x,CY-z) for x,z in pts]).buffer(w/2,cap_style=2)
        if k=='verge': out=[(q,k_,c) for f,k_,c in out for q in([f] if not f.intersects(p) else [q for q in getattr(f.difference(p),'geoms',[f.difference(p)]) if q.geom_type=='Polygon' and q.area>.05])]      # a green island: taken out of the road
        out.append((p,k,None))
# paved forecourts of shops and public buildings, the school yard and the hall's car park (gardens in the land register)
if os.path.exists(W_+'btypes.pkl'):
    ty=pickle.load(open(W_+'btypes.pkl','rb')); F=pickle.load(open(W_+'bfeats.pkl','rb')); hard=[f for f,k,_ in out if k in('road','pave')]; ht2=STRtree(hard); fc=[]
    for g,m,o,_ in F:
        if ty.get(o) not in('shop','civic'): continue
        q=hard[ht2.nearest(g)]
        if g.distance(q)>20: continue
        best=None; co=list(g.exterior.coords); ccw=g.exterior.is_ccw; c=g.centroid
        for a,b in zip(co,co[1:]):
            e=LineString([a[:2],b[:2]]); mid=e.interpolate(.5,normalized=True)
            if e.length<3: continue
            v=e.length*.2-q.distance(mid)
            if best is None or v>best[0]: best=(v,e)
        if best: a,b=[Point(p) for p in best[1].coords]; pr=lambda p:q.exterior.interpolate(q.exterior.project(p)); fc.append(unary_union([a,b,pr(a),pr(b)]).convex_hull.buffer(.4))
    sc=unary_union([g.buffer(0 if HOME else 15) for g,_,o,_ in F if ty.get(o)=='school'])                    # elsewhere: one yard per school
    fc+=[sc.convex_hull] if HOME else [q.convex_hull.buffer(-15) for q in(sc.geoms if hasattr(sc,'geoms') else [sc]) if not q.is_empty]
    fc.append(Polygon([(CX+x,CY-z) for x,z in((-103,80),(-84,61),(-69,70),(-90,95))]))
    from streetfronts import PAVED, quad
    if not HOME: PAVED=HAND('PAVED')
                         # forecourts of the pinned places, up to the carriageway
    rd=[f for f,k,_ in out if k in('road','red')]; rt_=STRtree(rd)
    for F_,*q in PAVED: p=Polygon([(CX+x,CY-z) for x,z in quad(F_,*q)]); p=p.difference(unary_union([rd[i] for i in rt_.query(p)])); fc+=[k for k in(p.geoms if hasattr(p,'geoms') else [p]) if k.geom_type=='Polygon' and k.area>1]
    out+=[(f,'pave',None) for f in fc if f.geom_type=='Polygon']; print('forecourts',len(fc))
print(collections.Counter(k for _,k,_ in out), 'extra',len(extra))
pickle.dump(out,open(W_+'faces.pkl','wb'))

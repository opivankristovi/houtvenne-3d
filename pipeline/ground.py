"""Terrain heights, clean ground albedo, surface distance fields, vegetation masks, minimap."""
import pickle, sys, time
from common import *
from scipy import ndimage as nd
from shapely.geometry import shape, Polygon, LineString
from shapely.ops import unary_union
import xml.etree.ElementTree as ET
from pyproj import Transformer
T0=time.time(); log=lambda *a:print(f'{time.time()-T0:5.1f}s',*a,flush=True)
dtm,dsm=heights('DTM'),heights('DSM'); n1=np.clip(dsm-dtm,0,60)
faces=pickle.load(open(W_+'faces.pkl','rb')); layer=lambda kinds:[f for f,k,_ in faces if k in kinds]; ortho=np.load(W_+'ortho.npy')
bld=[shape(f['geometry']) for l in('GBG','GBA') for f in grb(l) if f['properties'].get('LBLTYPE') not in('ingezonken garagetoegang','trap')]
water=[shape(f['geometry']) for f in grb('WTZ')]
T=Transformer.from_crs(4326,31370,always_xy=True)
r=ET.parse(R+'osm.xml').getroot()
nodes={e.get('id'):T.transform(float(e.get('lon')),float(e.get('lat'))) for e in r if e.tag=='node'}
land=[]; hws=[]
for e in r:
    if e.tag!='way': continue
    d={t.get('k'):t.get('v') for t in e.findall('tag')}; c=[nodes[q.get('ref')] for q in e.findall('nd') if q.get('ref') in nodes]
    if 'highway' in d and len(c)>1: hws.append((LineString(c),d))
    if len(c)>3 and c[0]==c[-1]:
        k=d.get('landuse') or d.get('natural') or d.get('leisure') or d.get('amenity')
        if k: land.append((k,Polygon(c).buffer(0),d))
for k,g,d in land:
    if k=='water': water.append(g)
pickle.dump((land,nodes),open(W_+'osm.pkl','wb'))
def layer(kinds): return [f for f,k,_ in faces if k in kinds]
B=np.asarray(raster_polys(bld))>0; WA=np.asarray(raster_polys(water))>0
K=np.zeros((H,W),np.uint8)
for i,k in enumerate(('verge','track','pave','red','road')): K=np.asarray(raster_polys(layer([k]),i+1,base=Image.fromarray(K)))
log('rasters')
def lu(*ks): return np.asarray(raster_polys([g for k,g,_ in land if k in ks]))>0
forest=lu('forest','wood','scrub'); field=lu('farmland'); meadow=lu('meadow','grass','heath','wetland'); nursery=lu('plant_nursery','orchard')
# --- terrain grid 2 m (nodes); bed cut just under the water surface at nodes in the water only, so the banks stay where they are
w1=(np.asarray(raster_polys(water,res=1.0))>0)&(np.asarray(raster_polys(layer(['road','track','pave','red']),res=1.0))==0)
gw,gh=WM//2+1,HM//2+1
yy,xx=np.mgrid[0:gh,0:gw]*2.0
at2=lambda z:nd.map_coordinates(z,[np.clip(yy-.5,0,HM-1),np.clip(xx-.5,0,WM-1)],order=1)
hm=at2(nd.gaussian_filter(dtm,.8)); wet=at2(w1.astype(np.float32))>.3
wet&=at2(nd.maximum_filter(np.asarray(raster_polys(layer(['road','pave','red']),res=1.0)),3).astype(np.float32))==0     # no dips in the street beside a ditch
hm=np.where(wet,np.minimum(hm,at2(nd.minimum_filter(dtm,5))-.22),hm)       # nature.py puts the water at that minimum - .12
if AREA!='houtvenne': hm-=np.where(wet,.7*np.clip(at2(nd.distance_transform_edt(w1).astype(np.float32))/2-1,0,1),0)       # deeper away from the banks: the scan of a lake is uneven and would stick out of the water
for pts,m_ in HAND('FLAT') if not HOME else ():                              # levelled after the height scan was flown
    im_=Image.new('L',hm.shape[::-1],0); ImageDraw.Draw(im_).polygon([((x+CX-X0)/2,(Y1-CY+z)/2) for x,z in pts],fill=1); q_=np.asarray(im_)>0; hm+=~wet*(np.median(hm[q_])-hm)*np.clip(1-nd.distance_transform_edt(~q_)*2/m_,0,1)
for k_,(a,b,c,d) in OLDER:                                    # one surface with the villages built before: their heights inside them, eased out over 16 m
    ow,oh=(c-a)//2+1,(d-b)//2+1; oh_=np.fromfile(DATA+('' if k_=='houtvenne' else k_+'/')+'height.bin','<u2').reshape(oh,ow)/1000.; i_=np.arange(gw)+(X0-a)//2; j_=np.arange(gh)+(d-Y1)//2
    ci,cj=np.clip(i_,0,ow-1),np.clip(j_,0,oh-1); dist=np.hypot(*np.meshgrid((i_-ci)*2.,(j_-cj)*2.)); edge=oh_[np.ix_(cj,ci)]; mine=hm[np.clip(cj-(d-Y1)//2,0,gh-1)][:,np.clip(ci-(X0-a)//2,0,gw-1)]; hm=np.where(dist==0,edge,hm+(edge-mine)*np.clip(1-dist/16,0,1))
(np.clip(hm,0,60)*1000).astype('<u2').tofile(OUT+'height.bin'); log('height',gw,gh,hm.min(),hm.max())
np.save(W_+'hm.npy',hm.astype(np.float32)); np.save(W_+'n1.npy',n1.astype(np.float32))
if 'height' in sys.argv: sys.exit()
# --- albedo cleanup
n=np.kron(n1,np.ones((2,2),np.float32)).astype(np.float32)
o=(ortho.astype(np.float32)/255)**2.2
lum=o@np.array([.3,.6,.1],np.float32); s=o.sum(2)+1e-4
exg=(2*o[...,1]-o[...,0]-o[...,2])/s
from concurrent.futures import ThreadPoolExecutor
EX=ThreadPoolExecutor(6)
os_=np.stack(list(EX.map(lambda c:nd.uniform_filter(o[...,c],7),range(3))),-1); exs=(2*os_[...,1]-os_[...,0]-os_[...,2])/(os_.sum(2)+1e-4); del os_
canopy=(n>1.6)&~nd.binary_dilation(B,iterations=1)
hid=nd.binary_dilation(canopy|B,iterations=2)
sl=nd.gaussian_filter(lum,1.2)
shadow=(sl<.062)&~WA
shadow=nd.binary_dilation(shadow,iterations=1)
bad=(hid|shadow)
paved=K>=3
green=(exg>.02)|(K==1); lush=(exg>.075)&(lum<.3)
def lowfill(mask,sig):
    """normalised convolution of colour over mask, evaluated on a 2 m grid"""
    f=4; m=mask.astype(np.float32)
    dn=lambda a:a.reshape(H//f,f,W//f,f).mean((1,3))
    md=dn(m); res=[]
    pyr=[]
    for sg in (sig,sig*3,sig*10,sig*40):
        wt=nd.gaussian_filter(md,sg/2); pyr.append((wt,[nd.gaussian_filter(dn(o[...,c]*m),sg/2)/(wt+1e-6) for c in range(3)]))
    img=np.stack(pyr[-1][1],-1)
    for wt,cs in pyr[-2::-1]:
        a=np.clip(wt/.12,0,1)[...,None]; img=img*(1-a)+np.stack(cs,-1)*a
    return np.stack([np.asarray(Image.fromarray(img[...,c].astype(np.float32)).resize((W,H),Image.BILINEAR)) for c in range(3)],-1)
hard=(K==0)&~green&~WA                                   # driveways, yards, soil outside public domain
jobs=[EX.submit(lowfill,m,sg) for m,sg in((lush&~bad&~WA&(K<2),5),(paved&~bad&(lum>.09)&(K!=4),4),(hard&~bad,4))]
gfill,pfill,hfill=[j.result() for j in jobs]; log('fills')
clean=o.copy()
isgreen=nd.gaussian_filter(((exs>-.015)|(K==1)).astype(np.float32),2.5)>.42
fill=np.where((isgreen|canopy|(K==1))[...,None],gfill,hfill); 
a=nd.gaussian_filter((bad&~paved).astype(np.float32),1.5)[...,None]
fill=np.stack(list(EX.map(lambda c:nd.gaussian_filter(fill[...,c],2),range(3))),-1)
clean=clean*(1-a)+fill*a
# carriageways: keep the regional tone, drop cars / shadows / paint, keep a little fine variation
rp=paved&(K!=4); hf=np.clip(o/(pfill+1e-3),.82,1.18); hf[bad]=1
road=pfill*nd.gaussian_filter(hf,(0.8,0.8,0)); m=nd.gaussian_filter(rp.astype(np.float32),.6)[...,None]
clean=clean*(1-m)+road*m
redc=np.array([.36,.135,.105],np.float32); m=nd.gaussian_filter((K==4).astype(np.float32),.6)[...,None]; clean=clean*(1-m)+redc*m
ff=forest&canopy; floor=np.array([.072,.062,.036],np.float32); m=nd.gaussian_filter(ff.astype(np.float32),5)[...,None]*.75; clean=clean*(1-m)+floor*m
clean[WA]=np.array([.05,.05,.03])
l_=clean.max(2,keepdims=True); clean*=np.where(l_>.36,(.36+(l_-.36)*.25)/np.maximum(l_,1e-3),1)
# lift: aerial greens are dark + cold (morning haze); neutral grade so the renderer gets plausible albedo
clean=clean*np.array([1.22,1.22,1.16],np.float32)
# carriageway material from the OSM surface tag: the terrain shader tells asphalt from concrete by the tone
for g,d in hws:
    if d.get('name') in HAND('SLABS'): d['surface']='concrete'                 # a street named by hand wins over its tag
tagged=lambda *s:(np.asarray(raster_polys([g.buffer(4.5,cap_style=2) for g,d in hws if d.get('surface') in s and d['highway'] in('residential','unclassified','tertiary','secondary','service','living_street')]))>0)&(K==5)
rest=np.asarray(raster_polys([g.buffer(3,cap_style=2) for g,d in hws if d.get('surface')!='asphalt' and d['highway'] in('residential','unclassified','tertiary','secondary')]))>0
asph=tagged('asphalt')&~rest; asph|=(np.asarray(raster_polys([LineString([(CX+x,CY-z) for x,z in p]).buffer(w/2,cap_style=2) for p,w,k in HAND('PATHS') if k=='road']))>0)&(K==5); conc=tagged('concrete')&~asph; del rest        # at a junction the road that is crossed keeps its own surface
l_=clean@np.array([.3,.6,.1],np.float32)
k_=np.where(asph,np.clip(.14/np.maximum(l_,.03),.2,1.6),np.where(conc,np.maximum(.29/np.maximum(l_,.03),1),1)).astype(np.float32)
clean*=nd.gaussian_filter(k_,.8)[...,None]; del l_,k_; log('clean')
alb=(np.clip(clean,0,1)**(1/2.2)*255).astype(np.uint8)
np.save(W_+'albedo.npy',alb); np.save(W_+'K.npy',K); np.save(W_+'exg.npy',exg.astype(np.float16))
# --- vegetation masks
cl=(clean**(1)); s2=cl.sum(2)+1e-4; e2=(2*cl[...,1]-cl[...,0]-cl[...,2])/s2
dens=np.clip((nd.gaussian_filter(e2,1.0)-.02)/.10,0,1); dens[canopy&~forest]=1; dens[K==1]=np.maximum(dens[K==1],.9); clean[K==1]=clean[K==1]*.45+np.array([.105,.135,.045],np.float32)*.55; alb=(np.clip(clean,0,1)**(1/2.2)*255).astype(np.uint8); np.save(W_+'albedo0.npy',alb); np.save(W_+'albedo.npy',alb)
wild=np.full((H,W),.22,np.float32); wild[meadow]=.62; wild[field]=.5; wild[nursery]=.45; wild[K==1]=.55; wild[forest]=1
wild=nd.gaussian_filter(wild,2)
# on the carriageway (where wild is otherwise unused) wild=1 means block paving, read by the terrain shader
wild[K==5]=0; wild[tagged('paving_stones','sett')]=1
dens[(K>=2)|B|WA]=0; dens=nd.gaussian_filter(dens,.8)
np.save(W_+'dens.npy',(dens*255).astype(np.uint8)); np.save(W_+'dens0.npy',(dens*255).astype(np.uint8)); np.save(W_+'wild.npy',(wild*255).astype(np.uint8)); log('veg')
# minimap
mm=clean.copy(); mm[B]=[.42,.16,.10]; mm[K==5]=[.72,.70,.64]; mm[K==3]=[.45,.44,.40]; mm[K==2]=[.40,.31,.2]; mm[WA]=[.10,.24,.36]; mm[canopy]=[.035,.075,.028]
Image.fromarray((np.clip(mm,0,1)**(1/2.2)*255).astype(np.uint8)).resize((W//4*2,H//4*2),Image.LANCZOS).save(OUT+'minimap.webp',quality=80); log('minimap')

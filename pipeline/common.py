import os, json, re, glob
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Every village is one rectangle (Lambert 72: west, south, east, north) with its own folders. AREA=<id> in the environment picks it; the
# default is Houtvenne, which lives in the root folders. A village that borders an EARLIER one in this list reaches 100 m into it, so that
# heights, colours and streets run on; inside() decides what belongs to whom. All corners lie on one 100 m grid (x ..00/..50, y ..50).
AREAS={
 'houtvenne':   dict(name='Houtvenne',   rect=(179300,190850,181650,195050),church=(180856,192484)),
 'ramsel':      dict(name='Ramsel',      rect=(181550,190350,183650,192750),church=(182572,191451)),
 'westmeerbeek':dict(name='Westmeerbeek',rect=(181550,192650,183650,195050),church=(182696,194571)),
 'booischot':   dict(name='Booischot',   rect=(177300,192250,179400,194650),church=(178778,193706)),
 'begijnendijk':dict(name='Begijnendijk',rect=(177800,188950,180400,190950),church=(179006,189993))}
AREA=os.environ.get('AREA','houtvenne'); HOME=AREA=='houtvenne'; _d='' if HOME else AREA+'/'
DATA=ROOT+'/web/public/data/'; R=ROOT+'/data/raw/'+_d; W_=ROOT+'/data/work/'+_d; OUT=DATA+_d
os.makedirs(R,exist_ok=True)
os.makedirs(W_,exist_ok=True); os.makedirs(OUT,exist_ok=True)
X0,Y0,X1,Y1=AREAS[AREA]['rect']; OLDER=[(k,a['rect']) for k,a in list(AREAS.items())[:list(AREAS).index(AREA)] if a['rect'][0]<X1 and a['rect'][2]>X0 and a['rect'][1]<Y1 and a['rect'][3]>Y0]
YOUNGER=[(k,a['rect']) for k,a in list(AREAS.items())[list(AREAS).index(AREA)+1:] if a['rect'][0]<X1 and a['rect'][2]>X0 and a['rect'][1]<Y1 and a['rect'][3]>Y0 and os.path.exists(DATA+k+'/surf.png')]
def own(x,y,m=0):
    """does a thing at x,y belong to this village, m metres from the map edge? An earlier village kept everything up to m metres from its
    own edge, so along a shared border this one takes over exactly there"""
    r=(X0+m<x)&(x<X1-m)&(Y0+m<y)&(y<Y1-m)
    for _,(a,b,c,d) in OLDER: r=r&~((a+m<x)&(x<c-m)&(b+m<y)&(y<d-m))
    return r
def hand(_c={}):
    """names set by hand for this village (hand/<id>.py), empty when there are none"""
    if 'm' not in _c: _c['m']=__import__('hand.'+AREA,fromlist=['x']).__dict__ if not HOME and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hand',AREA+'.py')) else {}; _c['own']=dict(_c['m'])
    return _c['m']
def HAND(k,default=(),_=hand.__defaults__[0]): hand(); return _['own'].get(k,default)      # buildings.py adds helpers to hand() later; they do not count
def street_names(test):
    """names of the streets for which test(tags) holds on more than half of their length in OpenStreetMap"""
    import xml.etree.ElementTree as ET, collections
    o=ET.parse(R+'osm.xml').getroot(); nd={n.get('id'):(float(n.get('lon'))*.628,float(n.get('lat'))) for n in o.iter('node')}; L=collections.defaultdict(lambda:[0,0])
    for w in o.iter('way'):
        d={t.get('k'):t.get('v') for t in w.findall('tag')}
        if 'highway' in d and 'name' in d: c=np.array([nd[q.get('ref')] for q in w.findall('nd') if q.get('ref') in nd]); l=np.hypot(*np.diff(c,axis=0).T).sum() if len(c)>1 else 0; L[d['name']][0]+=l; L[d['name']][1]+=l*bool(test(d))
    return {k for k,(a,b) in L.items() if b>a/2}
def index():
    """areas.json: the villages that have been built, for the game"""
    o=[]
    for k,a in AREAS.items():
        d='' if k=='houtvenne' else k+'/'
        if os.path.exists(DATA+d+'goals.json') and os.path.exists(DATA+d+'meta.json'): x0,y0,x1,y1=a['rect']; o.append(dict(id=k,name=a['name'],dir=d,bounds=dict(x0=x0-CX,z0=CY-y1,x1=x1-CX,z1=CY-y0),church=[a['church'][0]-CX,CY-a['church'][1]]))
    json.dump(o,open(DATA+'areas.json','w')); print('villages in the game:',*[a['name'] for a in o])
CX,CY=180856,192484            # world origin = Sint-Adrianus church
WM,HM=X1-X0,Y1-Y0              # metres
RES=0.5; W,H=int(WM/RES),int(HM/RES)
def grb(l): return json.load(open(R+f'grb_{l}.json'))
def px(c,res=RES): return [((p[0]-X0)/res,(Y1-p[1])/res) for p in c]
def world(p): return (p[0]-CX, CY-p[1])
def raster_polys(polys,val=1,res=RES,dtype='L',base=None):
    im=base or Image.new(dtype,(int(WM/res),int(HM/res)),0); d=ImageDraw.Draw(im)
    for i,g in enumerate(polys):
        v=val if not callable(val) else val(i)
        if g.is_empty: continue
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type!='Polygon': continue
            d.polygon(px(q.exterior.coords,res),fill=v)
            for h in q.interiors: d.polygon(px(h.coords,res),fill=0)
    return im
def heights(k):
    import tifffile
    return np.vstack([tifffile.imread(R+f'DHMVII_{k}_1m_1.tif'),tifffile.imread(R+f'DHMVII_{k}_1m_0.tif')])

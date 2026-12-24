import os, json, re, glob
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
R=ROOT+'/data/raw/'; W_=ROOT+'/data/work/'; OUT=ROOT+'/web/public/data/'
os.makedirs(W_,exist_ok=True); os.makedirs(OUT,exist_ok=True)
X0,Y0,X1,Y1=179300,190850,181650,195050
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

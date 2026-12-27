"""Download open geodata for Houtvenne (OSM + Digitaal Vlaanderen) into data/raw."""
import json, os, sys, urllib.request, urllib.parse
from pyproj import Transformer
from common import R as R_,X0,Y0,X1,Y1,HOME
R=R_.rstrip('/')
T=Transformer.from_crs(4326,31370,always_xy=True)
S,W,N,E=51.0283,4.7886,51.0638,4.8178
xs,ys=zip(*[T.transform(a,b) for a in(W,E) for b in(S,N)])
x0,y0,x1,y1=int(min(xs))//50*50-100,int(min(ys))//50*50-100,int(max(xs))//50*50+150,int(max(ys))//50*50+150
if not HOME:
    x0,y0,x1,y1=X0,Y0,X1,Y1; I=Transformer.from_crs(31370,4326,always_xy=True); lo,la=zip(*[I.transform(a,b) for a in(x0,x1) for b in(y0,y1)]); W,S,E,N=min(lo),min(la),max(lo),max(la)
print('bbox L72',x0,y0,x1,y1,x1-x0,y1-y0)
json.dump([x0,y0,x1,y1],open(R+'/bbox.json','w'))
def get(url,out,data=None):
    p=f'{R}/{out}'
    if os.path.exists(p): return p
    r=urllib.request.Request(url,data=data,headers={'User-Agent':'geo-builder/1.0'})
    b=urllib.request.urlopen(r,timeout=180).read()
    if b[:2]==b'--':  # WCS multipart: keep only the TIFF part
        k=min(x for x in(b.find(b'II*\0'),b.find(b'MM\0*')) if x>=0); b=b[k:]
    open(p,'wb').write(b); print(out,len(b),b[:60] if len(b)<3000 else ''); return p
B='https://geo.api.vlaanderen.be'
for c in('DHMVII_DTM_1m','DHMVII_DSM_1m'):
    for i,(a,b) in enumerate([(y0,(y0+y1)//2),((y0+y1)//2,y1)]):
        get(f'{B}/DHMV/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId={c}&format=image/tiff&subset=x({x0},{x1})&subset=y({a},{b})',f'{c}_{i}.tif')
for l in 'GBG GBA KNW WBN WTZ WLAS WGO WRL WGA TRN Wegsegment SBN WPI Adres'.split():
    feats=[];st=0
    p=f'{R}/grb_{l}.json'
    if os.path.exists(p): continue
    while 1:
        q=urllib.parse.urlencode(dict(service='WFS',version='2.0.0',request='GetFeature',typeNames='GRB:'+l,outputFormat='application/json',srsName='EPSG:31370',bbox=f'{x0},{y0},{x1},{y1},EPSG:31370',count=1000,startIndex=st))
        d=json.load(urllib.request.urlopen(f'{B}/GRB/wfs?'+q,timeout=180))
        feats+=d['features']; st+=1000
        if len(d['features'])<1000: break
    json.dump(feats,open(p,'w')); print(l,len(feats),feats[0]['geometry']['type'] if feats else '', list(feats[0]['properties'].items())[:14] if feats else '')
get(f'https://api.openstreetmap.org/api/0.6/map?bbox={W-.003},{S-.002},{E+.003},{N+.002}','osm.xml')
def tile(ij):  # 500 m tiles @ 0.25 m
    i,j=ij; a,b=x0+i*500,y0+j*500
    get(f'{B}/OMWRGBMRVL/wms?service=WMS&version=1.3.0&request=GetMap&layers=Ortho&styles=&crs=EPSG:31370&bbox={a},{b},{a+500},{b+500}&width=2000&height=2000&format=image/jpeg',f'ortho_{i}_{j}.jpg')
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex:
    list(ex.map(tile,[(i,j) for i in range((x1-x0+499)//500) for j in range((y1-y0+499)//500)]))

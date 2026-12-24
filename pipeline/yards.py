"""Paved private ground: drives, terraces and yards seen as bare hard surface close to houses in the aerial photo.
Run after ground.py, before tiles.py."""
import pickle
from common import *
from scipy import ndimage as nd
from shapely.geometry import shape
alb=np.load(W_+'albedo.npy').astype(np.float32)/255; K=np.load(W_+'K.npy'); wild=np.load(W_+'wild.npy'); dens=np.load(W_+'dens0.npy')
B=np.asarray(raster_polys([shape(f['geometry']) for l in('GBG','GBA') for f in grb(l)]))>0
M=np.asarray(raster_polys([shape(f['geometry']) for f in grb('GBG') if f['properties']['LBLTYPE']=='hoofdgebouw']))>0
WA=np.asarray(raster_polys([shape(f['geometry']) for f in grb('WTZ')]))>0
near=nd.distance_transform_edt(~M).astype(np.float32)*RES<20
l=alb.mean(2); s=nd.gaussian_filter(alb.max(2)-alb.min(2),1.5)/(nd.gaussian_filter(l,1.5)+1e-3)
hard=(dens<125)&(s<.60)&(l>.29)&near&(wild<100)&(K==0)&~WA
m=nd.gaussian_filter((hard|(B&near)).astype(np.float32),1.6)>.5                 # buildings count as filled so paving runs up to the walls
lab,n=nd.label(m&~B); ls=nd.gaussian_filter(l,2); a=np.bincount(lab.ravel()); far=nd.distance_transform_edt(~B)*RES>7
sls=nd.find_objects(lab)
for k in np.nonzero(a*RES*RES>100)[0]:                                          # big yards: cut darker bare soil off the bright concrete
    if k==0: continue
    sl=sls[k-1]; q=lab[sl]==k; hi=np.percentile(ls[sl][q],75)
    m[sl]&=~(q&nd.binary_opening((ls[sl]<.47)&far[sl],iterations=3))
    if hi>.5: m[sl]&=~(q&nd.binary_opening(ls[sl]<.68*hi,iterations=4))
m=nd.binary_opening(m,iterations=2)&(K==0)&~WA
land,_=pickle.load(open(W_+'osm.pkl','rb')); m|=(np.asarray(raster_polys([g for k,g,d in land if k=='parking' and g.area>40]))>0)&(K==0)&~WA&~B
lab,n=nd.label(m&~B); a=np.bincount(lab.ravel()); ok=a*RES*RES>14; ok[0]=False; m=ok[lab]
# drives cut off by a verge or a tree shadow: short strip to the nearest paving or road
hardK=K>=3; D,(iy,ix)=nd.distance_transform_edt(~hardK,return_indices=True); D=D*RES; PK=np.asarray(raster_polys([g for k,g,d in land if k=='parking' and g.area>40]))>0
lab,n=nd.label(m&~B); im=Image.new('L',(m.shape[1],m.shape[0]),0); dr=ImageDraw.Draw(im); nb=0
for k,sl in enumerate(nd.find_objects(lab),1):
    q=lab[sl]==k; d=np.where(q,D[sl],1e9); j=np.unravel_index(d.argmin(),d.shape); e=d[j]; y,x=j[0]+sl[0].start,j[1]+sl[1].start; y2,x2=int(iy[y,x]),int(ix[y,x])
    if e<1 or e>(28 if PK[sl][q].any() else 8) or q.sum()*RES*RES<25: continue
    t=np.linspace(0,1,max(4,int(e*2))); yy,xx=(y+(y2-y)*t).round().astype(int),(x+(x2-x)*t).round().astype(int)
    if B[yy,xx].any() or WA[yy,xx].any() or (dens[yy,xx].mean()>205 and not PK[sl][q].any()): continue
    dr.line([(x,y),(x2,y2)],fill=1,width=6); nb+=1
m|=(np.asarray(im)>0)&(K==0)&~B&~WA; print('drives joined to the street',nb)
m|=nd.binary_dilation(m,iterations=2)&B
np.save(W_+'yards.npy',m); d=dens.copy(); d[nd.binary_erosion(m)]=0; np.save(W_+'dens.npy',d); print('yards',int(ok.sum()),'area ha',round((m&~B).sum()*RES*RES/1e4,1))

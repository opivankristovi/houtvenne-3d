"""Paved private ground: drives, terraces and yards seen as bare hard surface close to houses in the aerial photo.
Run after ground.py, before tiles.py."""
import pickle, math
from common import *
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from shapely.geometry import shape, Polygon, box
from shapely.strtree import STRtree
alb0=np.load(W_+'albedo0.npy'); alb=alb0.astype(np.float32)/255; K=np.load(W_+'K.npy'); wild=np.load(W_+'wild.npy'); dens=np.load(W_+'dens0.npy')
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
land,_=pickle.load(open(W_+'osm.pkl','rb')); # large paved yards seen in the aerial photo that lie too far from a house for the test above (car park Harmoniestraat, greenhouse forecourt, nursery yard)
SEEN=[Polygon([(CX+x,CY-z) for x,z in p]) for p in HAND('SEEN')] if not HOME else [Polygon([(CX+x,CY-z) for x,z in p]) for p in(((481,-163),(494,-162),(520,-171.5),(535.5,-177),(539,-174),(548,-152),(484.5,-148)),
    ((293,1252),(310.5,1240.5),(316,1245.5),(319,1249),(313,1254.5),(314,1262),(308,1267.5),(306,1267)),
    ((-1493,-24),(-1479,-29.5),(-1475,-38.5),(-1469,-45),(-1467.5,-56),(-1451,-51),(-1452.5,-25),(-1474.5,-23.5)))]
m|=(np.asarray(raster_polys([g for k,g,d in land if k=='parking' and g.area>40]+SEEN))>0)&(K==0)&~WA&~B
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
# ---- a paved way from every house to the street: cheapest route round grass, hedges and buildings, then pulled straight
o=np.load(W_+'ortho.npy',mmap_mode='r'); n1=np.load(W_+'n1.npy',mmap_mode='r'); adr=STRtree([shape(f['geometry']) for f in grb('Adres')])
houses=[g for g in(shape(f['geometry']) for f in grb('GBG') if f['properties']['LBLTYPE']=='hoofdgebouw') if g.area>=45 and box(X0+13,Y0+13,X1-13,Y1-13).contains(g) and len(adr.query(g,predicate='intersects'))]
def window(g,pad):
    x0,y0,x1,y1=g.bounds; a,b=int((x0-X0)/RES),int((Y1-y1)/RES); A,Bb=max(0,a-pad),max(0,b-pad)
    s=np.s_[Bb:b+int((y1-y0)/RES)+2+pad,A:a+int((x1-x0)/RES)+2+pad]; q=Image.new('L',(K[s].shape[1],K[s].shape[0]),0)
    ImageDraw.Draw(q).polygon([((c[0]-X0)/RES-A,(Y1-c[1])/RES-Bb) for c in g.exterior.coords],fill=1); return s,A,Bb,np.asarray(q)>0
def unpaved(mask):
    """houses with no continuous paving from the wall to the public road or pavement: (distance in m, house)"""
    pub=(K>=3)&~B; lab,_=nd.label(pub|(mask&~B),np.ones((3,3))); ok=np.zeros(lab.max()+1,bool); ok[lab[pub]]=True; ok[0]=False; con=ok[lab]; D=nd.distance_transform_edt(~pub).astype(np.float32)*RES; out=[]
    for g in houses:
        s,A,Bb,own=window(g,4); r=nd.binary_dilation(own,iterations=3); d=float(D[s][r].min())
        if d<28 and not con[s][r].any(): out.append((d,g))
    return sorted(out,key=lambda q:q[0])
def cheapest(cost,src,dst):
    h,w=cost.shape; I=np.arange(h*w).reshape(h,w); r=[]; c=[]; v=[]; cf=cost.ravel()
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        a=I[:h-dy,max(0,-dx):w-max(0,dx)].ravel(); b=I[dy:,max(0,dx):w+min(0,dx)].ravel(); q=(cf[a]+cf[b])/2*math.hypot(dy,dx); r+=[a,b]; c+=[b,a]; v+=[q,q]
    G=coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(h*w,h*w)).tocsr()
    d,pre,_=dijkstra(G,indices=np.flatnonzero(src),return_predecessors=True,min_only=True); t=np.flatnonzero(dst); k=t[d[t].argmin()]
    if not d[k]<350: return None
    p=[k]
    while pre[p[-1]]>=0: p.append(pre[p[-1]])
    p=np.array(np.unravel_index(p,(h,w))).T.astype(float); return p,d[k]-d[p.astype(int)@(w,1)]      # points (street -> house), cost walked
def straighten(p,c,cost,block,own,half):
    """replace runs of the route by one straight leg where that costs little more, then round the corners"""
    top=np.array(cost.shape)-1
    def straight(i,j):
        v=p[j]-p[i]; L=math.hypot(*v); n=int(L)+2; q=p[i]+v*np.linspace(0,1,n)[:,None]; side=np.array((v[1],-v[0]))/max(L,1e-6)*half
        y,x=np.clip(q.round().astype(int),0,top).T
        if own[y,x].any() or cost[y,x].mean()*L>1.35*(c[j]-c[i])+3: return False
        return not any(block[tuple(np.clip((q+side*s).round().astype(int),0,top).T)].any() for s in(-1,0,1))
    out=[p[0]]; i=0
    while i<len(p)-1:
        i=next((j for j in range(len(p)-1,i+1,-1) if straight(i,j)),i+1); out.append(p[i])
    q=np.array(out)
    for _ in range(2):
        if len(q)>2:
            a,b=q[:-1],q[1:]; q=np.vstack([q[:1],np.stack([a*.8+b*.2,a*.2+b*.8],1).reshape(-1,2)[1:-1],q[-1:]])
    return q
todo=unpaved(m); im=Image.new('L',(m.shape[1],m.shape[0]),0); dr=ImageDraw.Draw(im); done=wide=0; paved=m.copy()
for d,g in todo:
    s,A,Bb,own=window(g,int(d/RES)+16); sh=own.shape
    c_=np.asarray(o[s]).astype(np.float32); ex=nd.uniform_filter((2*c_[...,1]-c_[...,0]-c_[...,2])/(c_.sum(2)+1),3)
    ht=np.kron(n1[s[0].start//2:(s[0].stop+1)//2+1,A//2:(s[1].stop+1)//2+1],np.ones((2,2)))[Bb%2:,A%2:][:sh[0],:sh[1]]
    block=(B[s]&~own)|WA[s]; cost=.35+4*np.clip(ex/.10,0,1)+3*((ht>.6)&(ht<4)); cost=np.where(paved[s],.25,cost); cost=np.where(block|own,400,cost)
    src=nd.binary_dilation(own,iterations=2)&~own&~B[s]; dst=(K[s]>=3)&~B[s]
    if not dst.any() or not src.any(): continue
    r=cheapest(cost,src,dst)
    if r is None or len(r[0])>d/RES*2.6+16: continue
    q=straighten(*r,cost,block,own,3); n=np.clip(np.vstack([q[k]+(q[k+1]-q[k])*np.linspace(0,1,24)[:,None] for k in range(len(q)-1)]).round().astype(int),0,np.array(sh)-1)
    wd=6 if np.median(ex[n[:,0],n[:,1]])<.045 else 3; wide+=wd==6; done+=1      # 3 m drive, or 1.5 m path through green
    pts=[(A+x,Bb+y) for y,x in q]; dr.line(pts,fill=1,width=wd,joint='curve')
    one=Image.new('L',(sh[1],sh[0]),0); ImageDraw.Draw(one).line([(x,y) for y,x in q],fill=1,width=wd,joint='curve'); paved[s]|=np.asarray(one)>0
way=(np.asarray(im)>0)&~B&~WA&(K<3); m|=way
print('houses without a paved way',len(todo),'joined',done,'drive',wide,'path',done-wide,'still without',len(unpaved(m)),'of',len(houses),'on verge m2',int((way&(K==1)).sum()*RES*RES))
m|=nd.binary_dilation(m,iterations=2)&B
np.save(W_+'yards.npy',m); d=dens.copy(); d[nd.binary_erosion(m)|way]=0; np.save(W_+'dens.npy',d)
# paved colour in the albedo under the new ways and under yard pixels that are still green, or the paving would be tinted by the grass below it
c_=alb0.astype(np.int16); green=(c_[...,1]>c_[...,0]+2)|(2*c_[...,1]-c_[...,0]-c_[...,2]>.04*c_.sum(2)); del c_
paint=way|(m&~B&(K<3)&green); wt=nd.gaussian_filter(paint.astype(np.float32),.7); wt[B|WA|(K>=3)]=0
good=(m&~B&(K<3)&~green&~way).astype(np.float32); den=nd.gaussian_filter(good,8)      # green patches inside a yard take the colour of the paving round them
j,i=np.nonzero(wt>.02); col=np.tile(np.array((150,147,140),np.float32),(len(j),1)); own=(den[j,i]>.08)&~way[j,i]
for c in range(3): col[own,c]=nd.gaussian_filter(alb0[...,c]*good,8)[j[own],i[own]]/den[j[own],i[own]]
lum=nd.gaussian_filter(alb.mean(2),2)[j,i]; a_=wt[j,i][:,None]; out=alb0.copy()
col[~own]*=np.clip(lum[~own]/.6,.9,1.08)[:,None]; out[j,i]=(alb0[j,i]*(1-a_)+col*a_).astype(np.uint8); np.save(W_+'albedo.npy',out)
print('yards',int(ok.sum()),'area ha',round((m&~B).sum()*RES*RES/1e4,1))

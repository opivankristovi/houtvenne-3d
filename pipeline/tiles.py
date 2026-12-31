"""Cut 500 m tiles: albedo jpg + two mask pngs with signed distance fields."""
import os, pickle
from multiprocessing import Pool
from common import *
from scipy import ndimage as nd
TS=500; N=1024
def cuts(ij):
    """the three pictures of one tile: ground colour, street masks, track + vegetation masks"""
    i,j=ij                                    # i east, j south
    faces=pickle.load(open(W_+'faces.pkl','rb'))
    ax,ay=X0+i*TS,Y1-j*TS                      # tile NW corner
    F=4*1; res=.25; pad=24; sz=TS*4+2*pad
    from shapely.geometry import box
    bb=box(ax-7,ay-TS-7,ax+TS+7,ay+7)
    def sdf(kinds,mg=0):
        im=Image.new('L',(sz,sz),0); d=ImageDraw.Draw(im)
        for g,k,_ in faces:
            if k not in kinds or not g.intersects(bb): continue
            for q in(g.geoms if hasattr(g,'geoms') else [g]):
                P=lambda c:[((p[0]-ax)/res+pad-.5,(ay-p[1])/res+pad-.5) for p in c]
                d.polygon(P(q.exterior.coords),fill=1)
                for h in q.interiors: d.polygon(P(h.coords),fill=0)
        m=np.asarray(im)>0
        if 'pave' in kinds and os.path.exists(W_+'yards.npy'):
            ya=np.load(W_+'yards.npy',mmap_mode='r'); x0,y0=int((ax-X0)/RES)-pad//2,int((Y1-ay)/RES)-pad//2; q=sz//2; t=np.zeros((q,q),bool)
            xa,ya0=max(x0,0),max(y0,0); w=np.asarray(ya[ya0:y0+q,xa:x0+q]); t[ya0-y0:ya0-y0+w.shape[0],xa-x0:xa-x0+w.shape[1]]=w; m=m|np.kron(t,np.ones((2,2),bool))
        if not m.any(): return np.zeros((N,N),np.uint8)
        s=(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m))*res
        s=nd.gaussian_filter(s,.8)
        c=((np.arange(N)+.5)*(TS+2*mg)/N-mg)/res-.5+pad; yy,xx=np.meshgrid(c,c,indexing='ij')
        return np.clip(128+nd.map_coordinates(s,[yy,xx],order=1)*42,0,255).astype(np.uint8)   # +-3 m
    A=np.dstack([sdf(('road',),1),sdf(('pave','road','red'),1),sdf(('red',),1)])
    tr=sdf(('track',))
    alb=np.load(W_+'albedo.npy',mmap_mode='r'); de=np.load(W_+'dens.npy',mmap_mode='r'); wi=np.load(W_+'wild.npy',mmap_mode='r')
    x,y=int(i*TS/RES),int(j*TS/RES); s=int(TS/RES)
    def cut(a,c):
        t=np.asarray(a[y:y+s,x:x+s]); pw=[(0,s-t.shape[0]),(0,s-t.shape[1])]+([(0,0)] if t.ndim==3 else [])
        return Image.fromarray(np.pad(t,pw,mode='edge')).resize((N,N),Image.BICUBIC)
    return np.asarray(cut(alb,3)),A,np.dstack([tr,np.asarray(cut(de,1)),np.asarray(cut(wi,1))])
def save(ij,a,m,b):
    i,j=ij; Image.fromarray(a).save(OUT+f'alb_{i}_{j}.jpg',quality=88,subsampling=0); Image.fromarray(m).save(OUT+f'ma_{i}_{j}.png'); Image.fromarray(b).save(OUT+f'mb_{i}_{j}.png')
def job(ij): save(ij,*cuts(ij))
if __name__=='__main__':
    with Pool(6) as p: p.map(job,[(i,j) for i in range((WM+TS-1)//TS) for j in range((HM+TS-1)//TS)],chunksize=1)

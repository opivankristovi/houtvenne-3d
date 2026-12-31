"""Let the ground run on where a village built later takes over. A village only knows the streets inside its own rectangle, so its masks draw a
kerb where a street merely leaves the map. The village next door reaches 100 m further in and knows better: the last metres fade into its data.
Run for the older village (AREA=<id>), after tiles.py of both; running it again gives the same result."""
from tiles import *
FULL,FADE=3.,8.                    # metres from the border: only the neighbour's data, only our own
CLAMP=1.8                          # at the end of the world there is no neighbour: repeat what lies this far inside (world.js does so on sides without one)
# streets that both maps know but only the neighbour shows as they are: x0,z0,x1,z1 in world coordinates, taken from the neighbour altogether
TAKE={('houtvenne','westmeerbeek'):[(777,-2474,800,-2330),(730,-1372,800,-1300),(729,-1122,800,-1074)]}
def edges():
    """(side, neighbour, from, to) for every stretch of our edge where a younger village lies outside; sides 0 west, 1 east, 2 north, 3 south"""
    o=[]
    for k,(a,b,c,d) in YOUNGER:
        for s,(p,out) in enumerate(((X0,-1),(X1,1),(Y1,1),(Y0,-1))):
            lo,hi,u,v,w0,w1=(a,c,b,d,Y0,Y1) if s<2 else (b,d,a,c,X0,X1)
            if not lo<p+out*5<hi: continue
            t=[(max(u,w0),min(v,w1))]
            for _,r in [(q,AREAS[q]['rect']) for q in list(AREAS)[:list(AREAS).index(k)] if q!=AREA]:      # not where a third village comes first
                l,h,m,n=(r[0],r[2],r[1],r[3]) if s<2 else (r[1],r[3],r[0],r[2])
                if l<p+out*5<h: t=[z for e,f in t for z in((e,min(f,m)),(max(e,n),f)) if z[1]-z[0]>1]
            o+=[(s,k,e,f) for e,f in t]
    return o
EDGES=edges()
def weight(x,y,k):
    """share of neighbour k in the ground at x,y"""
    w=np.zeros(x.shape,np.float32)
    for s,q,lo,hi in EDGES:
        if q!=k: continue
        n,t=((x-X0,X1-x,Y1-y,y-Y0)[s],y if s<2 else x); d=np.hypot(np.maximum(n,0),np.maximum(np.maximum(lo-t,t-hi),0)); w=np.maximum(w,np.clip((FADE-d)/(FADE-FULL),0,1))
    for a,b,c,d in TAKE.get((AREA,k),()):
        X,Z=x-CX,CY-y; d_=np.hypot(np.maximum(np.maximum(a-X,X-c),0),np.maximum(np.maximum(b-Z,Z-d),0)); w=np.maximum(w,np.clip(1-d_/2,0,1))
    a,b,c,d=AREAS[k]['rect']; return w*((x>a+1)&(x<c-1)&(y>b+1)&(y<d-1))
def look(k,n,x,y,c={}):
    """picture n (alb, ma, mb) of village k at x,y, between its pixels"""
    a,b,c1,d=AREAS[k]['rect']; m=1. if n=='ma' else 0.; o=np.zeros(x.shape+(3,),np.float32); I=np.floor((x-a)/TS).astype(int); J=np.floor((d-y)/TS).astype(int)
    for i,j in set(zip(I.ravel().tolist(),J.ravel().tolist())):
        f=DATA+k+f'/{n}_{i}_{j}.'+('jpg' if n=='alb' else 'png')
        if f not in c: c[f]=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
        q=(I==i)&(J==j); u=(x[q]-a-i*TS+m)/(TS+2*m)*N-.5; v=(d-j*TS-y[q]+m)/(TS+2*m)*N-.5
        for z in range(3): o[...,z][q]=nd.map_coordinates(c[f][...,z],[v,u],order=1,mode='nearest')
    return o
def grid(i,j,m):
    c=(np.arange(N)+.5)*(TS+2*m)/N-m; return np.meshgrid(X0+i*TS+c,Y1-j*TS-c)
SIDES={s for s,*_ in EDGES}
def joined(ij):
    i,j=ij; out=[]
    for n,t in zip(('alb','ma','mb'),cuts(ij)):
        m=1. if n=='ma' else 0.; x,y=grid(i,j,m); t=t.astype(np.float32)
        if n!='alb':                                          # the repeat at the end of the world, on the sides where the game no longer does it
            e=[(X0+CLAMP,X1-CLAMP,Y1-CLAMP,Y0+CLAMP)[s] if s in SIDES else None for s in range(4)]; ux,uy=x[0].copy(),y[:,0].copy()
            if e[0]: ux=np.maximum(ux,e[0])
            if e[1]: ux=np.minimum(ux,e[1])
            if e[2]: uy=np.minimum(uy,e[2])
            if e[3]: uy=np.maximum(uy,e[3])
            a=np.clip(np.round((ux-X0-i*TS+m)/(TS+2*m)*N-.5),0,N-1).astype(int); b=np.clip(np.round((Y1-j*TS-uy+m)/(TS+2*m)*N-.5),0,N-1).astype(int); t=t[b][:,a]
        for k in dict.fromkeys(q for _,q,_,_ in EDGES):
            w=weight(x,y,k); q=w>0
            if q.any(): t[q]+=(look(k,n,x[q],y[q])-t[q])*w[q][:,None]
        out.append(np.clip(np.round(t),0,255).astype(np.uint8))
    save(ij,*out); return ij
if __name__=='__main__':
    nx,ny=(WM+TS-1)//TS,(HM+TS-1)//TS; todo=[]
    for i in range(nx):
        for j in range(ny):
            b=(X0+i*TS,Y1-j*TS-TS,X0+i*TS+TS,Y1-j*TS)
            if any((b[0]<X0+FADE,b[2]>X1-FADE,b[3]>Y1-FADE,b[1]<Y0+FADE)[s] for s in SIDES) or any(CX+q[0]-2<b[2] and CX+q[2]+2>b[0] and CY-q[3]-2<b[3] and CY-q[1]+2>b[1] for (o,_),L in TAKE.items() if o==AREA for q in L): todo.append((i,j))
    print(AREA,'edges',[(('west','east','north','south')[s],k,round(b-a)) for s,k,a,b in EDGES],'tiles',len(todo),'of',nx*ny)
    if todo:
        with Pool(6) as p: p.map(joined,todo,chunksize=1)
        for f in('surf','veg'):                                 # what the ground is to ride on, and where grass grows: the neighbour's cell or ours, nothing in between
            sf=np.asarray(Image.open(OUT+f+'.png')).copy(); h,w_=sf.shape[:2]; r=WM/w_; y,x=np.mgrid[0:h,0:w_]; x,y=X0+(x+.5)*r,Y1-(y+.5)*r; n=0
            for k in dict.fromkeys(q for _,q,_,_ in EDGES):
                q=weight(x,y,k)>.5; a,b,c,d=AREAS[k]['rect']; o=np.asarray(Image.open(DATA+k+f'/{f}.png')); r_=(c-a)/o.shape[1]
                v=o[np.clip(((d-y[q])/r_).astype(int),0,o.shape[0]-1),np.clip(((x[q]-a)/r_).astype(int),0,o.shape[1]-1)]; n+=int((sf[q]!=v).any(1).sum()); sf[q]=v
            Image.fromarray(sf).save(OUT+f+'.png'); print(f,'cells changed',n)

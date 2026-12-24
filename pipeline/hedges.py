"""Height-scan hedge cells -> straight, continuous, oriented hedge runs (used by nature.py)."""
import numpy as np, math
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
def runs(C, h, band=.62, gap=2.3, minlen=4.2):
    """C: (n,2) map x,y of hedge cell centres, h heights -> list of (a,b,heights sampled each metre,thickness), leftover mask"""
    n=len(C); alive=np.ones(n,bool); tree=cKDTree(C); A=np.arange(36)*math.pi/36; U=np.c_[np.cos(A),np.sin(A)]; V=np.c_[-U[:,1],U[:,0]]
    score=np.zeros(n); best=np.zeros(n,int)
    for s in range(0,n,4000):
        nb=tree.query_ball_point(C[s:s+4000],4.6); k=np.fromiter(map(len,nb),int,len(nb)); own=np.repeat(np.arange(len(nb)),k); d=C[np.concatenate(nb).astype(int)]-C[s:s+4000][own]
        sc=np.stack([np.bincount(own,weights=(np.abs(d@V[a])<.6)*1.-(np.abs(d@V[a])>1.6)*.12,minlength=len(nb)) for a in range(36)],1); best[s:s+4000]=sc.argmax(1); score[s:s+4000]=sc.max(1)
    out=[]
    for q in np.argsort(-score):
        if not alive[q] or score[q]<3.4: continue
        p=C[q].copy(); u=U[best[q]].copy(); ok=None
        for R in (6,14,34,34):
            I=np.array([i for i in tree.query_ball_point(p,R) if alive[i]]); d=C[I]-p; t=d@u; o=np.abs(d@np.array([-u[1],u[0]])); m=o<band; I,t=I[m],t[m]
            if len(I)<3: ok=None; break
            s=np.argsort(t); I,t=I[s],t[s]; z=int(np.argmin(np.abs(t))); cut=np.nonzero(np.diff(t)>gap)[0]; lo=max([c+1 for c in cut if c<z],default=0); hi=min([c+1 for c in cut if c>=z],default=len(t)); I=I[lo:hi]
            if len(I)<3: ok=None; break
            w=np.clip(h[I],.3,2.7); c=(C[I]*w[:,None]).sum(0)/w.sum(); e=C[I]-c; _,_,vt=np.linalg.svd(e*np.sqrt(w)[:,None],full_matrices=False); nu=vt[0]*(1 if vt[0]@u>=0 else -1)
            if nu@u<.97: ok=None; break
            u=nu; p=c+u*((C[q]-c)@u); ok=I
        if ok is None: continue
        t=(C[ok]-p)@u; L=t.max()-t.min()
        if L+.8<minlen or len(ok)/(L+1)<.72: continue
        a=p+u*(t.min()-.4); b=p+u*(t.max()+.4); near=np.array(tree.query_ball_point(p+u*(t.min()+t.max())/2,L/2+2)); near=near[alive[near]]; d=C[near]-p; tn=d@u; on=np.abs(d@np.array([-u[1],u[0]]))
        belt=(tn>t.min()-.6)&(tn<t.max()+.6); th=(on[belt]<1.7).sum()/(L+1)
        side=((on>1.75)&(on<3.3)&(tn>t.min())&(tn<t.max())).sum()/(L+1)      # cells on both sides: a shrubbery, not a clipped hedge
        if side>.55+.25*(L>9) or L+.8<2.6*max(1.2,th): continue
        g=np.arange(t.min(),t.max()+1); hs=np.array([np.median(h[ok][np.abs(t-v)<3.2]) if (np.abs(t-v)<3.2).any() else np.nan for v in g]); hs=np.where(np.isnan(hs),np.nanmedian(hs),hs)
        out.append((a,b,hs,th)); alive[ok]=False; alive[near[belt&(on<1.75)]]=False
    return out,alive
def snap(R, lines, tol=1.1, inside=None):
    """lay a run exactly along the plot edge when it is parallel to it (<9 degrees) and within tol; keeps it on the private side"""
    st=STRtree(lines); o=[]; n=0
    for a,b,hs,th in R:
        w=width(th); m=(a+b)/2; u=(b-a)/np.hypot(*(b-a)); nr=np.array([-u[1],u[0]]); bestv=None
        for i in st.query(Point(m).buffer(tol+.5)):
            c=np.array(lines[i].coords)[:,:2]; e=c[1]-c[0]; l=np.hypot(*e); e=e/l
            if abs(e@u)<.988: continue
            t=np.array([(q-c[0])@e for q in(a,b)]); ov=min(t.max(),l)-max(t.min(),0)
            if ov<.6*np.hypot(*(b-a)): continue
            ne=np.array([-e[1],e[0]]); off=(m-c[0])@ne
            if abs(off)<tol+w/2 and (bestv is None or abs(off)<bestv[0]): bestv=(abs(off),c[0],e,ne)
        if bestv:
            _,c0,e,ne=bestv; e=e*(1 if e@u>0 else -1); q=c0+e*((m-c0)@e); s=1 if inside(*(q+ne*.6)) else -1; L=np.hypot(*(b-a))/2
            if inside(*(q+ne*.6*s)): m=q+ne*s*(w/2+.12); a,b=m-e*L,m+e*L; n+=1
        o.append((a,b,hs,th))
    return o,n
width=lambda th:float(np.clip(.45+.3*(th-1),.62,1.25))
def blocks(R, blocked=None, w=None, lim=(.8,2.4)):
    """-> rows x,y,h,width,angle (0..pi); neighbours overlap a little so the run reads as one hedge"""
    o=[]
    for a,b,hs,th in R:
        L=np.hypot(*(b-a)); n=max(1,int(round(L/.95))); u=(b-a)/L; ang=math.atan2(u[1],u[0])%math.pi; s=(np.arange(n)+.5)/n; H=np.interp(s*(len(hs)-1),np.arange(len(hs)),hs); H=np.clip(H,*lim); v=w or width(th)
        for i in range(n):
            p=a+(b-a)*s[i]
            if blocked is None or not blocked(p,u,v): o.append((p[0],p[1],H[i],v,ang))
    return np.array(o).reshape(-1,5)

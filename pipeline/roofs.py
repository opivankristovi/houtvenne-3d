"""Roof fitting: height scan -> parts of a building with their roof planes.
fit(part,D) -> Roof, partition(part,D) -> [(polygon,Roof)], D=(C.dsm,None).
A footprint is cut by straight right-angled lines (through its corners or at steps in the height scan) as long as that explains
the scan better than the price of one more part; every part gets the simplest roof that fits: flat, symmetric gable, hip, lean-to,
and only with clear evidence a gable with the ridge out of the middle. No eave below EAVE (1.95 m for small outbuildings)."""
import math
import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union
CAP,EAVE,PART,PART_A=2.0,2.3,7.0,.03      # error cap (m), lowest eave (m), price of a part (m2 x m) + per m2 of the whole building
PEN=dict(flat=0,gable=.03,hip=.07,shed=.07)

def axes(P):
    """main wall directions (angles mod 90 degrees), at most two"""
    c=np.array(P.exterior.coords)[:,:2]; e=np.diff(c,axis=0); l=np.hypot(e[:,0],e[:,1]); a=np.arctan2(e[:,1],e[:,0])%(math.pi/2); out=[]
    for _ in range(2):
        if l.sum()<1e-6: break
        dif=abs((a[:,None]-a[None]+math.pi/4)%(math.pi/2)-math.pi/4); near=dif<math.radians(9); s=(near*l[None]).sum(1); k=int(np.argmax(s))
        if out and s[k]<.22*tot: break
        if not out: tot=l.sum()
        m=near[k]; t=a[k]+np.average((a[m]-a[k]+math.pi/4)%(math.pi/2)-math.pi/4,weights=l[m]+1e-9); out.append((math.cos(t),math.sin(t))); l=np.where(m,0,l)
    return [np.array(u) for u in out] or [np.array((1.,0.))]
class Scan:
    """height scan cells inside one building"""
    def __init__(s,P,dsm):
        x0,y0,x1,y1=P.bounds; gx,gy=np.meshgrid(np.arange(math.floor(x0)+.5,x1+1),np.arange(math.floor(y0)+.5,y1+1)); gx,gy=gx.ravel(),gy.ravel()
        for inn in(.5,.2,-.3):
            m=contains_xy(P.buffer(-inn),gx,gy)
            if m.sum()>=6: break
        if m.sum()>2500: k=np.flatnonzero(m); m=k[np.linspace(0,len(k)-1,2500).astype(int)]
        s.x,s.y=gx[m],gy[m]; s.q=dsm[np.clip((Y1-s.y).astype(int),0,HM-1),np.clip((s.x-X0).astype(int),0,WM-1)].astype(float)
        s.g0=float(np.median([ground(*c[:2]) for c in P.exterior.coords])); s.ax=axes(P); s.A=P.area; s.price=PART+PART_A*s.A
def fit_cells(part,S,m):
    """cheapest roof for the cells m of a part; Roof.err = mean capped error + penalty"""
    q=S.q[m]; n=len(q)
    if n<4: return Roof('flat',[(0,0,S.g0+3.0 if not n else float(np.median(q)))],.5)
    x,y=S.x[m],S.y[m]; med=float(np.median(q)); best=Roof('flat',[(0,0,med)],float(np.minimum(abs(q-med),CAP).mean())); best.raw=best.err
    if n<8 or best.err<.12: return best
    co=np.array(part.exterior.coords)[:,:2]; F=[];K=[]
    for u in S.ax:
        v=np.array((-u[1],u[0])); E=[]
        for a in(u,v): t=co@a; lo,hi=t.min(),t.max(); E.append((a,hi-lo,(lo+hi)/2,x*a[0]+y*a[1]-(lo+hi)/2))
        lng=max(E[0][1],E[1][1])
        for a,B,c,d in E:
            if B<2.4: continue
            for o in(0,-.06,.06,-.12,.12,-.18,.18):
                if o and B<6 or B<3.4: continue
                o_=o*B; F.append(B/2-abs(d-o_)+abs(o_)); K.append(('gable',a,B,c,o_,PEN['gable']+(.03 if B>lng*1.15-1e-6 or B==lng and E[0][1]!=E[1][1] else 0)+(.05+abs(o)*.4 if o else 0)))
            F.append(d+B/2); K.append(('shed',a,B,c,0,PEN['shed']+(.06 if B>5.5 else 0))); F.append(B/2-d); K.append(('shed',-a,B,-c,0,PEN['shed']+(.06 if B>5.5 else 0)))
        (a,B,c,d),(a2,B2,c2,d2)=E
        if min(B,B2)>5 and part.area>.8*B*B2: F.append(np.minimum(B/2-abs(d),B2/2-abs(d2))); K.append(('hip',(a,a2),(B,B2),(c,c2),0,PEN['hip']))
    if not F: return best
    F=np.array(F); W=np.ones_like(F)                                  # z = z0 + s*f, z0 = lowest eave; trimmed least squares for all candidates at once
    lo=S.g0+(EAVE if S.A>70 else 1.95)
    for _ in range(4):
        w=W.sum(1); fm=(W*F).sum(1)/w; qm=(W*q).sum(1)/w; s=(W*(F-fm[:,None])*(q-qm[:,None])).sum(1)/np.maximum((W*(F-fm[:,None])**2).sum(1),1e-9); z0=qm-s*fm
        low=z0<lo; s=np.where(low,(W*F*(q-lo)).sum(1)/np.maximum((W*F*F).sum(1),1e-9),s); z0=np.where(low,lo,z0)
        e=abs(z0[:,None]+s[:,None]*F-q); W=(e<=np.maximum(.4,np.percentile(e,75,axis=1))[:,None]).astype(float)
    err=np.minimum(e,CAP).mean(1)
    for k in np.argsort(err+[i[5] for i in K]):
        kd,a,B,c,o,pen=K[k]; sl=float(s[k]); z=float(z0[k]); E_=float(err[k])+pen
        if E_>=best.err*.94-.01: break
        if kd=='shed':
            if not .05<sl<.7 or sl*B>3.6: continue
            P=[(sl*a[0],sl*a[1],z-sl*(c-B/2))]
        elif kd=='gable':
            if not .25<sl<1.8 or z+sl*(B/2+abs(o))-S.g0>15: continue
            h=z+sl*(B/2+abs(o)); r=c+o; P=[(-sl*a[0],-sl*a[1],h+sl*r),(sl*a[0],sl*a[1],h-sl*r)]
        else:
            if not .25<sl<1.8: continue
            P=[(g*sl*b[0],g*sl*b[1],z+sl*(D/2-g*k_)) for b,D,k_ in zip(a,B,c) for g in(1,-1)]
        best=Roof(kd,P,E_); best.raw=float(err[k]); break
    return best
def okpart(p,w=1.1): return p.geom_type=='Polygon' and p.area>6 and not p.buffer(-w).is_empty
def cuts(part,S,m):
    """(line, is it through a corner) candidates"""
    co=np.array(orient(part).exterior.coords)[:-1,:2]; out=[]; x,y,q=S.x[m],S.y[m],S.q[m]
    for u in S.ax:
        for a in(u,np.array((-u[1],u[0]))):
            b=np.array((-a[1],a[0])); t=co@a; lo,hi=t.min(),t.max(); mid=(co@b).mean(); R=np.ptp(co@b)+5; ds=x*a[0]+y*a[1]; L=[]
            for i in range(len(co)):                                    # reflex corners first
                e,g=co[i]-co[i-1],co[(i+1)%len(co)]-co[i]
                if e[0]*g[1]-e[1]*g[0]<-.1 and lo+1<t[i]<hi-1 and all(abs(t[i]-k)>.25 for k,_ in L): L.append((t[i],True))
            for k in np.arange(lo+2,hi-1.9,.5 if hi-lo<16 else 1.):       # then steps or kinks in the scan
                if any(abs(k-j)<.6 for j,_ in L if _): continue
                A,B_=(ds>k-2)&(ds<k-.4),(ds<k+2)&(ds>k+.4)
                if A.sum()>1 and B_.sum()>1 and hi-lo<60: L.append((k,False))
            for k,c in L: out.append((LineString([tuple(a*k+b*(mid-R)),tuple(a*k+b*(mid+R))]),a,k,c))
    return out
def best_cut(part,S,m,look=False):
    res=[]; big=S.A/max(1,len(S.q)); x,y=S.x,S.y
    for ln,a,k,corner in cuts(part,S,m):
        side=x*a[0]+y*a[1]>k; m1,m2=m&side,m&~side
        if m1.sum()<4 or m2.sum()<4: continue
        # cheap test on cells before the exact polygon work
        ps=polys(split(part,ln))
        if len(ps)<2 or any(not okpart(p,.75 if corner else 1.1) for p in ps) or len(ps)>3: continue
        if len(ps)==2: ms=[m1,m2] if np.dot(ps[0].representative_point().coords[0],a)>k else [m2,m1]
        else: ms=[m&contains_xy(p,x,y) for p in ps]
        fs=[fit_cells(p,S,i) for p,i in zip(ps,ms)]; cost=sum(f.err*p.area for f,p in zip(fs,ps))+S.price*(len(ps)-1)+(0 if corner else .02*S.A+1.5)
        res.append((cost,ps,ms,fs))
    res.sort(key=lambda r:r[0]); return res
def grow(part,S,m,f,depth=0):
    base=f.err*part.area
    if depth>=4 or part.area<16 or base<S.price: return [(part,f,m)]
    R=best_cut(part,S,m)
    if not R: return [(part,f,m)]
    best=R[0] if R[0][0]<base else None
    if not best and f.err>.4 and depth<3:                                 # two cuts may pay where one does not
        for c in R[:5]:
            k=max(range(len(c[1])),key=lambda i:c[3][i].err*c[1][i].area); r=best_cut(c[1][k],S,c[2][k])
            if r and c[0]-c[3][k].err*c[1][k].area+r[0][0]<base: best=c; break
    if not best: return [(part,f,m)]
    return [q for p,i,g in zip(best[1],best[2],best[3]) for q in grow(p,S,i,g,depth+1)]
def partition(part,D,depth=0):
    S=Scan(part,D[0]); m=np.ones(len(S.q),bool); f=fit_cells(part,S,m); out=grow(part,S,m,f)
    while len(out)>1:                                                     # merge neighbours again where one roof does as well
        best=None
        for i in range(len(out)):
            for j in range(i):
                (p,f,a),(q,g,b)=out[i],out[j]
                if p.distance(q)>.05 or p.buffer(.05).intersection(q).area<.08: continue
                u=p.buffer(.02,join_style=2).union(q.buffer(.02,join_style=2)).buffer(-.02,join_style=2)
                if u.geom_type!='Polygon' or u.interiors and not part.interiors: continue
                h=fit_cells(u,S,a|b); gain=f.err*p.area+g.err*q.area+S.price-h.err*u.area
                if h.kind!='flat' and u.area<.72*u.minimum_rotated_rectangle.area: continue
                if gain>0 and (best is None or gain>best[0]): best=(gain,i,j,(u.simplify(.03),h,a|b))
        if not best: break
        _,i,j,n=best; out=[o for k,o in enumerate(out) if k not in(i,j)]+[n]
    return [(p,f) for p,f,_ in out]
def fit(part,D):
    S=Scan(part,D[0]); return fit_cells(part,S,np.ones(len(S.q),bool))

def bind(B):
    """take the shared helpers from the buildings module and give it fit, partition and valley_faces"""
    g=globals()
    for n in('Roof','ground','polys','X0','Y1','HM','WM'): g[n]=B[n]
    B.update(fit=fit,partition=partition,valley_faces=valley_faces)

def valley_faces(part,roof,parts):
    """a gabled wing whose ridge meets a higher roof slope runs on into that slope: [(polygon,plane)] beyond the end of the wing"""
    if roof.kind!='gable': return []
    from shapely.geometry import Point
    (a,b,c),(a2,b2,c2)=roof.planes[:2]; s=math.hypot(a,b); u=np.array((a,b))/s; al=np.array((-u[1],u[0])); k=(a-a2)*u[0]+(b-b2)*u[1]
    if abs(k)<1e-6: return []
    rr=u*(c2-c)/k; zr=roof.z(*rr); t=np.array(part.exterior.coords)[:,:2]@al; out=[]; BIG=60
    def half(P,A,B_,K):                                                   # part of P where A*x+B*y+K >= 0
        n=math.hypot(A,B_)
        if n<1e-6: return P if K>=0 else Polygon()
        n_=np.array((A,B_))/n; cp=np.array(P.centroid.coords[0]) if not P.is_empty else rr; p=cp-n_*(n_@cp+K/n); v=np.array((-n_[1],n_[0]))
        return P.intersection(Polygon([tuple(p-v*BIG),tuple(p+v*BIG),tuple(p+v*BIG+n_*BIG),tuple(p-v*BIG+n_*BIG)]))
    for e,sg in((t.max(),1),(t.min(),-1)):
        for q,f in parts:
            j=rr+al*(e+.3*sg)
            if q is part or f.kind=='flat' or not q.contains(Point(j)): continue
            m=min(f.planes,key=lambda p:p[0]*j[0]+p[1]*j[1]+p[2]); rise=(m[0]*al[0]+m[1]*al[1])*sg; gap=zr-(m[0]*j[0]+m[1]*j[1]+m[2])
            if rise<.2 or not .5<gap or gap/rise>9: continue
            end=rr+al*(e+sg*(gap/rise+.2))
            if f.z(*end)<zr-.15 or not q.buffer(.1).contains(Point(end)): continue        # the slope has to reach the wing's ridge
            base=half(q,al[0]*sg,al[1]*sg,-e*sg+.02)
            for i,w in enumerate(roof.planes):
                r=base
                for o in roof.planes[:i]+roof.planes[i+1:]: r=half(r,o[0]-w[0],o[1]-w[1],o[2]-w[2]) if not r.is_empty else r
                if not r.is_empty: r=half(r,w[0]-m[0],w[1]-m[1],w[2]-m[2])
                out+=[(g,w) for g in polys(r) if g.area>.05]
    return out

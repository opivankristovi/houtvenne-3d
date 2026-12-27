"""Footprint + LiDAR -> LoD2.5 buildings with fitted roofs, eaves, windows, doors. One binary per 250 m cell."""
import os, sys, pickle, math, random, struct, colorsys
from multiprocessing import Pool
from common import *
from btypes import OV, classify
import landmarks, streetfronts, roofs
import mapbox_earcut as earcut
from shapely.geometry import shape, Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, split
from shapely.strtree import STRtree
from shapely import affinity
from shapely.geometry.polygon import orient
CELL=250; U=.005
BRICK_R,BRICK_O,BRICK_B,BRICK_D,PLASTER,CONCRETE,WOOD,TILE,SLATE,GRAVEL,METAL,PAINT,GLASS,DOOR,STONE,SOLAR,LOUVRE,LEADED=range(18)

class Mesh:
    def __init__(s,ox,oz): s.v=[];s.i=[];s.ox=ox;s.oz=oz
    def add(s,P,N,UV,layer,tint,tris,g0):
        """P: world (x,y,z) list"""
        b=len(s.v); t=[max(0,min(255,int(c*255))) for c in tint]
        for p,uv in zip(P,UV):
            n=N if not isinstance(N,list) else N[len(s.v)-b]
            s.v.append((int(round((p[0]-s.ox)/U)),int(round(p[1]/U)),int(round((p[2]-s.oz)/U)),max(-32000,min(32000,int((p[1]-g0)*100))),
                int(n[0]*127),int(n[1]*127),int(n[2]*127),0,max(-32700,min(32700,int(uv[0]*100))),max(-32700,min(32700,int(uv[1]*100))),t[0],t[1],t[2],layer))
        s.i+= [b+k for k in tris]
    def quad(s,a,b,c,d,layer,tint,g0,uv=None):
        """a,b,c,d counter-clockwise seen from outside"""
        A,B,D=np.array(a),np.array(b),np.array(d); n=np.cross(B-A,D-A); l=np.linalg.norm(n)
        if l<1e-7: return
        n=n/l; w=np.linalg.norm(B-A); h=np.linalg.norm(D-A)
        s.add([a,b,c,d],n,uv or [(0,0),(w,0),(w,h),(0,h)],layer,tint,[0,1,2,0,2,3],g0)
    def box(s,o,ex,ey,ez,layer,tint,g0,faces='xXyYzZ'):
        """o corner, ex/ey/ez edge vectors (right handed, ey up)"""
        o,ex,ey,ez=map(np.array,(o,ex,ey,ez)); c=lambda i,j,k:tuple(o+ex*i+ey*j+ez*k)
        F={'z':((1,0,0),(0,0,0),(0,1,0),(1,1,0)),'Z':((0,0,1),(1,0,1),(1,1,1),(0,1,1)),'x':((0,0,0),(0,0,1),(0,1,1),(0,1,0)),'X':((1,0,1),(1,0,0),(1,1,0),(1,1,1)),'Y':((0,1,1),(1,1,1),(1,1,0),(0,1,0)),'y':((0,0,0),(1,0,0),(1,0,1),(0,0,1))}
        for f in faces: s.quad(*[c(*q) for q in F[f]],layer,tint,g0)
    def bytes(s):
        if not s.v: return b'',b''
        a=np.zeros(len(s.v),dtype=[('p','<i2',4),('n','i1',4),('uv','<i2',2),('c','u1',4)]); v=np.array(s.v,dtype=np.int32)
        a['p']=np.clip(v[:,:4],-32767,32767); a['n']=v[:,4:8]; a['uv']=v[:,8:10]; a['c']=v[:,10:14]
        return a.tobytes(),np.array(s.i,'<u4').tobytes()

def tri(poly):
    """earcut a shapely polygon -> (pts, tris) counter-clockwise"""
    poly=orient(poly); rings=[list(poly.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in poly.interiors]
    pts=np.array([p[:2] for r in rings for p in r],np.float64); ends=np.cumsum([len(r) for r in rings]).astype(np.uint32)
    t=earcut.triangulate_float64(pts,ends)
    out=[]
    for k in range(0,len(t),3):
        a,b,c=pts[t[k]],pts[t[k+1]],pts[t[k+2]]; q=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        out+= [t[k],t[k+1],t[k+2]] if q>0 else [t[k],t[k+2],t[k+1]]
    return pts,[int(x) for x in out]
def polys(g):
    if g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>1e-3]

# ---------- roof fitting (Lambert coordinates; z = height above DTM + ground)
class Roof:
    def __init__(s,kind,planes,err): s.kind=kind; s.planes=planes; s.err=err
    def z(s,x,y): return min(a*x+b*y+c for a,b,c in s.planes)
def lin(c): return tuple((max(0,min(1,x)))**2.2 for x in c)
class Ctx: pass
OPENINGS=[]                                    # (kind, both ends, outward normal) of doors and garage doors, read by nature.py
C=Ctx()
def init():
    C.dtm,C.dsm=heights('DTM'),heights('DSM'); C.hm=np.load(W_+'hm.npy'); C.ortho=np.load(W_+'ortho.npy',mmap_mode='r'); C.n=np.clip(C.dsm-C.dtm,0,60)
    C.feats=pickle.load(open(W_+'bfeats.pkl','rb')); C.g=[f[0] for f in C.feats]; C.tree=STRtree(C.g)
    C.typ=pickle.load(open(W_+'btypes.pkl','rb')) if os.path.exists(W_+'btypes.pkl') else {}
    fc=pickle.load(open(W_+'faces.pkl','rb')); C.roads=[f for f,k,_ in fc if k=='road']; C.rt=STRtree(C.roads)
def ground(x,y):
    fx,fy=min(max((x-X0)/2,0),C.hm.shape[1]-1.01),min(max((Y1-y)/2,0),C.hm.shape[0]-1.01); i,j=int(fx),int(fy); a,b=fx-i,fy-j; h=C.hm
    return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
def roofcol(p):
    x0,y0,x1,y1=p.bounds; a,b=int((x0-X0)/RES),int((Y1-y1)/RES); w,h=int((x1-x0)/RES)+1,int((y1-y0)/RES)+1
    q=np.asarray(C.ortho[max(b,0):b+h,max(a,0):a+w]).reshape(-1,3).astype(float)
    if not len(q): return np.array([90,80,75.])
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).polygon([((c[0]-X0)/RES-a,(Y1-c[1])/RES-b) for c in p.exterior.coords],fill=1)
    m=np.asarray(im)[:min(h,8400),:].ravel()>0
    if len(m)==len(q) and m.sum()>3: q=q[m]
    l=q.sum(1); return q[l>=np.percentile(l,55)].mean(0)

P3=lambda x,y,z:(x-CX,z,CY-y)
roofs.bind(globals())
def emit_roof(M,part,roof,ov,style,g0,neigh):
    """tiled roof incl. overhang, fascia and soffit"""
    lay,tint=style[:2]; T=.13
    ex=part.buffer(ov,join_style=2,mitre_limit=2.5) if ov>0 else part
    if ov>0 and neigh is not None and not neigh.is_empty: ex=ex.difference(neigh)
    ex=[p for p in polys(ex) if p.intersects(part)]
    if not ex: ex=[part]
    ex=max(ex,key=lambda p:p.area)
    regions=[]; BIG=400; cx,cy=part.centroid.coords[0]
    for i,(a,b,c) in enumerate(roof.planes):
        reg=ex
        for j,(a2,b2,c2) in enumerate(roof.planes):
            if i==j: continue
            A,B_,K_=a2-a,b2-b,c2-c; n=math.hypot(A,B_)
            if n<1e-6: continue
            nx,ny=A/n,B_/n; d=(A*cx+B_*cy+K_)/n; px_,py_=cx-nx*d,cy-ny*d   # keep side where plane j >= plane i
            hp=Polygon([(px_-ny*BIG,py_+nx*BIG),(px_+ny*BIG,py_-nx*BIG),(px_+ny*BIG+nx*BIG,py_-nx*BIG+ny*BIG),(px_-ny*BIG+nx*BIG,py_+nx*BIG+ny*BIG)])
            reg=reg.intersection(hp)
            if reg.is_empty: break
        for p in polys(reg): regions.append((p,(a,b,c)))
    soff=ex.difference(part.buffer(-.02)) if ov>0 else None
    for p,(a,b,c) in regions:
        pts,t=tri(p); n=np.array([-a,1,b]); n=n/np.linalg.norm(n); s=math.hypot(a,b)
        if s>1e-3: dx,dy=a/s,b/s
        else: dx,dy=0,1
        k=math.sqrt(1+s*s); uv=[((x-cx)*dy-(y-cy)*dx,((x-cx)*dx+(y-cy)*dy)*k) for x,y in pts]
        M.add([P3(x,y,a*x+b*y+c+T) for x,y in pts],n,uv,lay,tint,t,g0)
        if soff is not None:
            for q in polys(soff.intersection(p)):
                pts,t=tri(q); M.add([P3(x,y,a*x+b*y+c-.05) for x,y in pts],-n,[(x-pts[0][0],y-pts[0][1]) for x,y in pts],PAINT,(.62,.6,.56),t[::-1],g0)
    if ov>0:
        co=list(orient(ex).exterior.coords)
        for a,b in zip(co,co[1:]):
            for t0,t1 in pieces(roof,a,b):
                p,q=lerp(a,b,t0),lerp(a,b,t1); za,zb=roof.z(*p),roof.z(*q)
                M.quad(P3(*p,za-.05),P3(*q,zb-.05),P3(*q,zb+T),P3(*p,za+T),PAINT,style[2] if len(style)>2 else (.25,.24,.23),g0)
    return ex,regions
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def pieces(roof,a,b):
    ts=[0,1]; Ls=[(p[0]*a[0]+p[1]*a[1]+p[2],p[0]*(b[0]-a[0])+p[1]*(b[1]-a[1])) for p in roof.planes]
    for i in range(len(Ls)):
        for j in range(i):
            d=Ls[i][1]-Ls[j][1]
            if abs(d)>1e-9:
                t=(Ls[j][0]-Ls[i][0])/d
                if 1e-3<t<1-1e-3 and abs(Ls[i][0]+Ls[i][1]*t-min(l[0]+l[1]*t for l in Ls))<1e-3: ts.append(t)
    ts=sorted(set(ts)); return list(zip(ts,ts[1:]))

def wall(M,DT,a,b,zb,top,layer,tint,opens,g0,ustart=0,thick=.13):
    """wall a->b (outside on the right-hand side, CCW footprint) with openings
    top: list of (s,z); opens: list of dict(s0,s1,z0,z1,kind,arch,...)"""
    L=math.hypot(b[0]-a[0],b[1]-a[1]); 
    if L<.05: return
    d=((b[0]-a[0])/L,(b[1]-a[1])/L); nr=(d[1],-d[0])      # outward normal in map coords
    N=np.array([nr[0],0,-nr[1]]); at=lambda s,z,dp=0:P3(a[0]+d[0]*s+nr[0]*dp,a[1]+d[1]*s+nr[1]*dp,z)
    P=Polygon([(0,zb),(L,zb)]+[(s,z) for s,z in reversed(top)]).buffer(0); holes=[]
    for o in opens:
        s0,s1,z0,z1=o['s0'],o['s1'],o['z0'],o['z1']; ar=o.get('arch',0)
        if ar: # arch: 1 = round/segment, 2 = pointed
            w=s1-s0; rise=o.get('rise',w*.5); k=8; pts=[]
            for i in range(k+1):
                t=i/k; x=s1-w*t
                y=rise*math.sin(math.pi*t)**.62 if ar==1 else rise*(1-abs(2*t-1)**1.6)
                pts.append((x,z1-rise+y))
            ring=[(s0,z0),(s1,z0)]+pts
        else: ring=[(s0,z0),(s1,z0),(s1,z1),(s0,z1)]
        hp=Polygon(ring)
        if not hp.is_valid or not P.buffer(-.06).contains(hp): continue
        holes.append((o,ring,hp))
        if z0<g0+.5: OPENINGS.append((o['kind'],*[round(float(q),2) for q in(a[0]+d[0]*s0,a[1]+d[1]*s0,a[0]+d[0]*s1,a[1]+d[1]*s1)],round(float(nr[0]),3),round(float(nr[1]),3)))
    P0=P; ar_=lambda o:o.get('arch',0)
    if holes: P=P.difference(unary_union([h[2] for h in holes]))
    for p in polys(P):
        pts,t=tri(p); M.add([at(s,z) for s,z in pts],N,[(s+ustart,z-zb) for s,z in pts],layer,tint,t,g0)
    for o,ring,hp in holes:
        k=o['kind']; dp=-o.get('depth',thick); s0,s1,z0,z1=o['s0'],o['s1'],o['z0'],o['z1']; fc=o.get('frame',(.9,.9,.88))
        pts,t=tri(hp)
        if k=='win':
            M.add([at(s,z,dp) for s,z in pts],N,[(s-s0,z-z0) for s,z in pts],o.get('glass',GLASS),(random.random()*(.29 if o.get('lit',.5)<=.2 else 1),random.random()*.999,o.get('lit',.5)),t,g0)
            f=.065; big=s1-s0
            inner=hp.buffer(-f,join_style=2); fr=hp.difference(inner)
            bars=[]
            if o.get('arch')!=2:
                nb=o.get('bars',0 if big<1.0 else 1 if big<2.0 else 2)
                for i in range(nb): x=s0+big*(i+1)/(nb+1); bars.append(box(x-.045,z0,x+.045,z1))
                if o.get('transom'): bars.append(box(s0,z1-.45,s1,z1-.39))
                for z_ in o.get('rails',()): bars.append(box(s0,z0+z_-.035,s1,z0+z_+.035))
            if bars: fr=fr.union(unary_union(bars).intersection(hp))
            for p in polys(fr):
                pp,tt=tri(p); DT.add([at(s,z,dp+.045) for s,z in pp],N,[(s,z) for s,z in pp],PAINT,fc,tt,g0)
            if o.get('shutter',0)>0:      # roller shutter partly down
                h=(z1-z0)*o['shutter']; DT.quad(at(s0,z1-h,dp+.06),at(s1,z1-h,dp+.06),at(s1,z1,dp+.06),at(s0,z1,dp+.06),LOUVRE,o.get('shc',(.8,.8,.77)),g0)
            if o.get('lint') and not ar_(o) and P0.contains(box(s0-.12,z1+.01,s1+.12,z1+.2)): DT.quad(at(s0-.12,z1,.014),at(s1+.12,z1,.014),at(s1+.12,z1+.19,.014),at(s0-.12,z1+.19,.014),*o['lint'],g0)
            if o.get('sill',1): 
                q=at(s0-.05,z0-.07,dp); e=np.array([d[0],0,-d[1]])*(s1-s0+.1); DT.box(q,e,(0,.07,0),N*(-dp+.05),STONE,(.36,.38,.40),g0,'xXYZy')
        else:
            M.add([at(s,z,dp) for s,z in pts],N,[((s-s0)/(s1-s0),(z-z0)/2.1) if k=='door' else (s-s0,z-z0) for s,z in pts],DOOR if k=='door' else LOUVRE,o['color'],t,g0)
            if k=='door' and o.get('light'):
                w=s1-s0; DT.quad(at(s0+w*.3,z0+1.25,dp+.02),at(s1-w*.3,z0+1.25,dp+.02),at(s1-w*.3,z0+1.9,dp+.02),at(s0+w*.3,z0+1.9,dp+.02),GLASS,(.3,.4,.3),g0)
        r=ring+[ring[0]]
        for (s,z),(s2,z2) in zip(r,r[1:]): DT.quad(at(s,z),at(s2,z2),at(s2,z2,dp),at(s,z,dp),layer,tint,g0)

FACADES=[((BRICK_R),.36),((BRICK_O),.15),((BRICK_B),.19),((PLASTER),.15),((BRICK_D),.07),((CONCRETE),.0),((-1),.08)]
def pick(r,ws):
    x=r.random()*sum(w for _,w in ws)
    for k,w in ws:
        x-=w
        if x<=0: return k
    return ws[0][0]
def scan(g):
    """scanned heights above ground inside a footprint"""
    x0,y0,x1,y1=g.bounds; a,b,c,d=int(x0-X0),int(x1-X0)+1,int(Y1-y1),int(Y1-y0)+1; im=Image.new('L',(b-a+1,d-c+1),0); ImageDraw.Draw(im).polygon([(p[0]-X0-a,Y1-p[1]-c) for p in g.exterior.coords],fill=1)
    s=C.n[c:d+1,a:b+1]; q=s[np.asarray(im)[:s.shape[0],:s.shape[1]]>0]; return q if len(q) else np.zeros(1)
def hip(p,g0,eave,ridge):
    c=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; k=c.mean(0); W=min(np.hypot(*(c[1]-c[0])),np.hypot(*(c[2]-c[1]))); s=(ridge-eave)/(W/2); P=[]
    for i in range(4):
        m=(c[i]+c[(i+1)%4])/2; n=m-k; h=np.hypot(*n); n=n/h; P.append((-s*n[0],-s*n[1],g0+eave+s*(n@m)))
    return Roof('hip',P,0)
def gable(p,g0,eave,ridge):
    c=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; e=min((c[1]-c[0],c[2]-c[1]),key=lambda q:np.hypot(*q)); W=np.hypot(*e); n=e/W; k=c.mean(0); s=(ridge-eave)/(W/2)
    return Roof('gable',[(-s*n[0],-s*n[1],g0+ridge+s*(n@k)),(s*n[0],s*n[1],g0+ridge-s*(n@k))],0)
def sections(P,secs,rest,g0):
    """explicit roof sections, see btypes.OV"""
    out=[]; left=P
    for (o,d),(s0,s1,t0,t1),rf,*ov in secs:
        o=(o[0]+CX,o[1]+CY); n=(-d[1],d[0]); at=lambda s,t:(o[0]+d[0]*s+n[0]*t,o[1]+d[1]*s+n[1]*t); bx=Polygon([at(s0,t0),at(s1,t0),at(s1,t1),at(s0,t1)])
        def prof(u,pts): return [(k*u[0],k*u[1],g0+z0-k*(p0+o[0]*u[0]+o[1]*u[1])) for (p0,z0),(p1,z1) in zip(pts,pts[1:]) for k in((z1-z0)/(p1-p0),)]
        if rf[0]=='flat': R=Roof('flat',[(0,0,g0+rf[1])],0)
        elif rf[0]=='hip': R=Roof('hip',prof(n,rf[1])+prof(d,rf[2]),0)
        else: R=Roof('gable' if len(rf)>3 else 'shed',prof(d if rf[0]=='s' else n,rf[1:]),0)
        R.over=ov[0] if ov else {}
        out+=[(q,R) for q in polys(left.intersection(bx).buffer(-.1).buffer(.1,join_style=2)) if q.area>2]; left=left.difference(bx.buffer(.01))
    for q in polys(left.buffer(-.15).buffer(.15,join_style=2)):
        if q.area>3: out+=[(q,Roof('flat',[(0,0,g0+rest)],0))] if rest else partition(q.simplify(.05),(C.dsm,None))
    return out
def fix_low(part,roof,g0,depth=0):
    """a pitched fit that runs into the ground: split off the low strip as a flat annexe and refit the house itself"""
    low=lambda f,p:min(f.z(*c[:2]) for c in p.exterior.coords)-g0
    if roof.kind=='flat' or low(roof,part)>.9: return [(part,roof)]
    main,strips=part,[]; x0,y0,x1,y1=part.bounds; B=x1-x0+y1-y0+10
    for a,b,c in roof.planes:
        s=math.hypot(a,b)
        if s<.05: continue
        u=(a/s,b/s); p=(g0+2.45-c)/s; m=(u[0]*p,u[1]*p); t=part.centroid.coords[0]; w=(t[0]*-u[1]+t[1]*u[0]); m=(m[0]-u[1]*w,m[1]+u[0]*w); v=(-u[1],u[0])
        half=Polygon([(m[0]+v[0]*B,m[1]+v[1]*B),(m[0]-v[0]*B,m[1]-v[1]*B),(m[0]-v[0]*B-u[0]*B,m[1]-v[1]*B-u[1]*B),(m[0]+v[0]*B-u[0]*B,m[1]+v[1]*B-u[1]*B)])
        q=[k for k in polys(main.intersection(half)) if k.area>1.5 and not k.buffer(-.6).is_empty]
        if q: strips+=q; main=main.difference(unary_union(q).buffer(.01))
    main=[k for k in polys(main.buffer(-.1).buffer(.1,join_style=2)) if k.area>2]; out=[]
    if sum(k.area for k in main)<.3*part.area:                                     # hopeless fit: trust the scan, not the slope
        h=float(np.percentile(scan(part.buffer(-.5) if not part.buffer(-.5).is_empty and part.buffer(-.5).geom_type=='Polygon' else part),50)); return [(part,Roof('flat',[(0,0,g0+max(2.4,h))],0))]
    for k in main:
        f=fit(k,(C.dsm,None)); out.append((k,f if f.kind!='flat' and low(f,k)>1.9 else roof))
    lo=min([low(f,k) for k,f in out if f.kind!='flat'] or [2.5])
    for k in strips:
        h=float(np.median(scan(k))); R=Roof('flat',[(0,0,g0+(min(h,6.2) if h>3.5 else float(np.clip(h,2.3,max(2.4,lo-.1)))))],0); R.nopar=h<=3.5; out.append((k,R))
    return out
def canopy(g,parts,M,DT,g0,near,tint):
    """open roof on posts"""
    P=Polygon(g.exterior); B=300; T=.16
    for part,f in parts:
        part=orient(part); h=[f.z(*c[:2])-g0 for c in part.exterior.coords]
        if min(h)<2.15 or max(h)>7: f=Roof('flat',[(0,0,g0+float(np.clip(np.median(scan(part)),2.4,4.5)))],0)
        for i,(a,b,c) in enumerate(f.planes):
            q=part
            for j,(a2,b2,c2) in enumerate(f.planes):
                if i==j: continue
                da,db,dc=a-a2,b-b2,c-c2; s=math.hypot(da,db)
                if s<1e-6: continue
                u=(da/s,db/s); m=(-u[0]*dc/s,-u[1]*dc/s); t=part.centroid.coords[0]; w=-t[0]*u[1]+t[1]*u[0]; m=(m[0]-u[1]*w,m[1]+u[0]*w); v=(-u[1],u[0])
                q=q.intersection(Polygon([(m[0]+v[0]*B,m[1]+v[1]*B),(m[0]-v[0]*B,m[1]-v[1]*B),(m[0]-v[0]*B-u[0]*B,m[1]-v[1]*B-u[1]*B),(m[0]+v[0]*B-u[0]*B,m[1]+v[1]*B-u[1]*B)]))
            k=math.sqrt(1+a*a+b*b)
            for r in polys(q):
                pts,t=tri(r); uv=[(x-pts[0][0],y-pts[0][1]) for x,y in pts]; z=lambda x,y:a*x+b*y+c
                M.add([P3(x,y,z(x,y)) for x,y in pts],(-a/k,1/k,b/k),uv,METAL,tint,t,g0); M.add([P3(x,y,z(x,y)-T) for x,y in pts],(a/k,-1/k,-b/k),uv,WOOD,(.34,.27,.2),t[::-1],g0)
        co=[q[:2] for q in part.exterior.coords]
        for a,b in zip(co,co[1:]):
            for t0,t1 in pieces(f,a,b):
                A,Q=lerp(a,b,t0),lerp(a,b,t1); M.quad(P3(*A,f.z(*A)-T),P3(*Q,f.z(*Q)-T),P3(*Q,f.z(*Q)),P3(*A,f.z(*A)),PAINT,(.2,.2,.2),g0)
            L=math.dist(a,b)
            if L<1.2: continue
            n=max(1,round(L/4.5)); inn=part.buffer(-.12)
            if inn.is_empty: continue
            for j in range(n):
                p=lerp(a,b,j/n); p=inn.exterior.interpolate(inn.exterior.project(Point(p))).coords[0] if inn.geom_type=='Polygon' else p
                if any(q.distance(Point(p))<.45 for q in near): continue
                y=ground(*p); M.box(P3(p[0]-.06,p[1]+.06,y-.1),(.12,0,0),(0,f.z(*p)-T-y+.1,0),(0,0,.12),PAINT,(.26,.2,.15),g0,'xXzZ')
    return len(parts)
def greenhouse(g,M,DT,g0,zb,col):
    """glass walls and rows of small glass roofs"""
    c=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e1,e2=c[1]-c[0],c[2]-c[1]
    if np.hypot(*e1)<np.hypot(*e2): e1,e2,c=e2,-e1,np.roll(c,-1,0)
    L,W=np.hypot(*e1),np.hypot(*e2); u,v=e1/L,e2/W; n=max(1,round(W/6.4)) if W>13 else 1; w=W/n; eave,rise=(4.0,1.5) if n>1 else (2.2,min(2.2,w*.3)); k=rise/(w/2); GT=(.5,.2,.3); FR=(.62,.65,.66)
    P=Polygon(g.exterior)
    for i in range(n):
        o=c[0]+v*w*i; st=Polygon([tuple(o-u),tuple(o+u*(L+1)),tuple(o+u*(L+1)+v*w),tuple(o-u+v*w)])
        pl=[(k*v[0],k*v[1],g0+eave-k*(v@o)),(-k*v[0],-k*v[1],g0+eave+k*(v@o+w))]; R=Roof('gable',pl,0)
        for part in polys(P.intersection(st)):
            part=orient(part)
            for h in(0,1):
                hs=Polygon([tuple(o-u+v*w*h/2),tuple(o+u*(L+1)+v*w*h/2),tuple(o+u*(L+1)+v*w*(h+1)/2),tuple(o-u+v*w*(h+1)/2)]); a,b,cc=pl[h]; m=math.sqrt(1+a*a+b*b)
                for q in polys(part.intersection(hs)):
                    if q.area<.3: continue
                    pts,t=tri(q); M.add([P3(x,y,a*x+b*y+cc) for x,y in pts],(-a/m,1/m,b/m),[((np.array(p)-o)@u,(np.array(p)-o)@v) for p in pts],PAINT,(.46,.54,.53),t,g0)
            co=[q[:2] for q in part.exterior.coords]
            for a,b in zip(co,co[1:]):
                l=math.dist(a,b)
                if l<.05: continue
                nx,ny=(b[1]-a[1])/l,-(b[0]-a[0])/l
                if P.contains(Point((a[0]+b[0])/2+nx*.3,(a[1]+b[1])/2+ny*.3)): continue
                for t0,t1 in pieces(R,a,b):
                    A,B=lerp(a,b,t0),lerp(a,b,t1); M.quad(P3(*A,g0+.4),P3(*B,g0+.4),P3(*B,R.z(*B)),P3(*A,R.z(*A)),GLASS,GT,g0); M.quad(P3(*A,zb),P3(*B,zb),P3(*B,g0+.4),P3(*A,g0+.4),CONCRETE,(.5,.49,.46),g0)
                e=np.array([b[0]-a[0],0,a[1]-b[1]])/l; N=np.array([nx,0,-ny]); m=max(1,round(l/3.2))
                for j in range(m+1): q=lerp(a,b,j/m); DT.box(tuple(np.array(P3(*q,g0+.4))-e*.03),e*.06,(0,R.z(*q)-g0-.4,0),N*.05,PAINT,FR,g0,'xXZ')
                for t0,t1 in pieces(R,a,b):
                    A,B=lerp(a,b,t0),lerp(a,b,t1); p,q=np.array(P3(*A,R.z(*A)-.1)),np.array(P3(*B,R.z(*B)-.1)); DT.box(tuple(p),q-p,(0,.12,0),N*.07,PAINT,FR,g0)
        if i:                                                                        # valley gutters
            for q in [LineString([tuple(o-u),tuple(o+u*(L+1))]).intersection(P)]:
                for s in(q.geoms if hasattr(q,'geoms') else [q]):
                    if s.length>1: a,b=s.coords[0],s.coords[-1]; p,q_=np.array(P3(*a,g0+eave)),np.array(P3(*b,g0+eave)); r_=(q_-p)/s.length; DT.box(tuple(p-np.cross(np.array([0,1,0]),r_)*-.12),q_-p,(0,.07,0),np.cross(r_,np.array([0,1,0]))*.24,PAINT,FR,g0)
    for a,b in zip(g.exterior.coords,g.exterior.coords[1:]): col.append((a[0]-CX,CY-a[1],b[0]-CX,CY-b[1]))
    return n
def wing(P,w,g0,back=()):
    """strips along a street front with given eaves/ridge heights; what is left is fitted from LiDAR as usual"""
    o,d,wd,secs=w; o=(o[0]+CX,o[1]+CY); n=(-d[1],d[0]); at=lambda s,t:(o[0]+d[0]*s+n[0]*t,o[1]+d[1]*s+n[1]*t); out=[]; rest=P
    for s0,s1,e,ri in secs:
        strip=Polygon([at(s0,-1.5),at(s1,-1.5),at(s1,wd),at(s0,wd)]); q=max(polys(P.intersection(strip)),key=lambda q:q.area); rest=rest.difference(strip.buffer(.01))
        if ri is None: out.append((q,Roof('flat',[(0,0,g0+e)],0))); continue
        k=(ri-e)/(wd/2); z=lambda sg,t0,z0:(sg*k*n[0],sg*k*n[1],g0+z0-sg*k*(n[0]*at(0,t0)[0]+n[1]*at(0,t0)[1])); out.append((q,Roof('gable',[z(1,0,e),z(-1,wd,e)],0)))
    for q in polys(rest.buffer(-.15).buffer(.15,join_style=2)):
        if q.area>5: out+=sections(q,back,None,g0)
    return out
def big_openings(typ,r,L,isf,eave,free,g0,tint,doorc):
    op=[]; n=max(1,int(L//(5.4 if typ=='hall' else 4.6))); bw=L/n; gate=r.randrange(2); ribbon=r.random()<.55; fr=r.choice(((.12,.12,.12),(.75,.75,.73))); gc=r.choice(((.62,.63,.62),(.16,.17,.18),tuple(tint)))
    if L<2.6: return op
    office=int(n*.4+.5) if isf and typ=='hall' and L>14 else 0
    for i in range(n):
        s=(i+.5)*bw
        if not free(s): continue
        if i<office:
            for q in(-1,1):
                for f in range(2 if eave>5.4 else 1): op.append(dict(s0=s+q*bw/4-min(1.0,bw/4-.25),s1=s+q*bw/4+min(1.0,bw/4-.25),z0=g0+.85+f*2.85,z1=g0+min(2.35+f*2.85,eave-.3),kind='win',frame=(.1,.1,.1),lit=.2))
        elif i==office and isf and office: op.append(dict(s0=s-.6,s1=s+.6,z0=g0+.04,z1=g0+min(2.3,eave-.2),kind='win',frame=(.1,.1,.1),sill=0,lit=.1))
        elif (isf and i%2==gate or not isf and r.random()<.14) and eave>2.5: w=min(1.75,bw/2-.3); op.append(dict(s0=s-w,s1=s+w,z0=g0+.02,z1=g0+min(3.7,eave-.3),kind='garage',color=gc))
        elif r.random()<.12: op.append(dict(s0=s-.48,s1=s+.48,z0=g0+.02,z1=g0+min(2.1,eave-.2),kind='door',color=doorc))
        elif typ=='hall' and ribbon and eave>3: op.append(dict(s0=s-bw/2+.35,s1=s+bw/2-.35,z0=g0+eave-1.75,z1=g0+eave-.7,kind='win',frame=fr,lit=.6,sill=0))
        elif eave>2.2 and r.random()<.75: w=min(.85,bw/2-.4); op.append(dict(s0=s-w,s1=s+w,z0=g0+1.15,z1=g0+min(2.1,eave-.3),kind='win',frame=fr,lit=.8))
    return op
def public_openings(typ,DT,a,b,L,nr,fd,isf,flat,eave,peak,top,par,free,g0,frame,fac,tint,doorc,r):
    op=[]; dt=nr[0]*fd[0]+nr[1]*fd[1] if fd else 0; e=np.array([b[0]-a[0],0,a[1]-b[1]])/L; N=np.array([nr[0],0,-nr[1]]); dk=tuple(q*.8 for q in tint); q0=lambda s,z:tuple(np.array(P3(a[0],a[1],g0+z))+e*s); W=lambda s,w,z0,z1,**k:op.append({**dict(s0=s-w/2,s1=s+w/2,z0=g0+z0,z1=g0+z1,kind='win',frame=frame,lit=r.random()*.5),**k})
    if typ=='school' and L>2.8:
        two=eave>6; street=dt>.85 and L>6 and free(L/2); hi=min(eave,9)-.12
        if street:
            n=max(1,round(L/(2.85 if two else 4.1 if flat else 3.3))); w=1.2 if two else 2.35 if flat else 1.6
            for i in range(n):
                s=(i+.5)*L/n
                if two and i==1: op.append(dict(s0=s-.52,s1=s+.52,z0=g0+.05,z1=g0+2.75,kind='door',color=(.27,.30,.31),light=1))
                else: W(s,w,.95,3.05,arch=1,rise=.2,transom=1,**({} if two or flat else dict(s0=s-.95,s1=s+.95,bars=2,rails=(.66,))))
                if two: W(s,1.12,4.15,5.95,arch=1,rise=.16)
            if not two:
                for i in range(n+1): s=min(max(i*L/n,.2),L-.2); DT.box(q0(s-.2,-.2),e*.4,(0,hi-.35,0),N*.075,fac,tint,g0,'xXYZ')
            for z_,h_,d_ in((hi-.55,.13,.06),(hi-.3,.13,.09),(hi-.14,.14,.12)): DT.box(q0(0,z_),e*L,(0,h_,0),N*d_,fac,dk,g0,'xXyYZ')
        else:
            n=max(1,int(L/3.3)); bw=L/n
            for i in range(n):
                s=(i+.5)*bw
                if not free(s): continue
                if i%4==2 or n==1 and L>4 and r.random()<.4: W(s,1.5,.05,min(2.6,eave-.3),sill=0)
                else: W(s,min(2.4,bw-.6),.85,min(2.75,eave-.4),transom=1,frame=(.80,.80,.78) if flat else frame)
                if two: W(s,min(1.5,bw-.6),4.0,min(5.8,eave-.3))
    elif typ=='civic':
        n=max(1,round(L/(4.4 if isf else 5.2))); bw=L/n
        for i in range(n):
            s=(i+.5)*bw
            if not free(s): continue
            if isf and i==0: W(s,1.9,.05,min(2.55,eave-.3),sill=0,frame=(.07,.07,.07),depth=.9)
            elif isf: W(s,min(3.3,bw-.7),.4,min(2.75,eave-.25),lit=.15,depth=.25)
            elif r.random()<.7: W(s,1.5,1.3,min(2.4,eave-.25))
        if flat is not None: DT.box(q0(0,min(z for _,z in top)-g0-.42),e*L,(0,.34,0),N*.08,PAINT,(.10,.09,.085),g0,'xXyYZ')
    elif typ=='chapel':
        lv=dict(glass=LEADED,arch=1)
        if peak-eave>1.5:                       # gable ends
            if isf: op.append(dict(s0=L/2-.75,s1=L/2+.75,z0=g0+.05,z1=g0+2.7,kind='door',color=(.05,.06,.07),arch=1,rise=.7)); W(L/2,1.3,3.5,5.4,rise=.65,**lv)
            else: W(L/2,.9,2.4,4.3,rise=.45,**lv)
        elif L>3:
            n=max(2,round(L/2.9))
            for i in range(n): 
                if free((i+.5)*L/n): W((i+.5)*L/n,.85,1.35,3.15,rise=.42,**lv)
    return op
def turret(M,part,roof,front,g0):
    c=part.centroid.coords[0]; v=np.array(front)-c; L=np.hypot(*v); u=v/L; p=np.array(c)+u*(L-1.3); z=roof.z(*p); u=np.array([u[0],u[1]]); w=np.array([-u[1],u[0]]); S=(SLATE,(.085,.088,.095))
    f=lambda h,zz:[P3(*(p+u*i*h+w*k*h),zz) for i,k in((1,-1),(1,1),(-1,1),(-1,-1))]
    lv=[(.62,z-.9,S),(.55,z+.5,(LOUVRE,(.09,.09,.09))),(.55,z+1.5,S),(.80,z+1.55,S),(.32,z+2.2,S),(.03,z+3.7,S)]
    for (h0,z0,_),(h1,z1,st) in zip(lv,lv[1:]):
        A,B=f(h0,z0),f(h1,z1)
        for i in range(4): M.quad(A[i],A[(i+1)%4],B[(i+1)%4],B[i],st[0],st[1],g0)
    M.box(P3(p[0]-.03,p[1]+.03,z+3.6),(.06,0,0),(0,.9,0),(0,0,.06),PAINT,(.05,.05,.05),g0)
def dormer(M,DT,part,regs,front,r,frame,rl,rt,g0,mod):
    if not front: return
    best=None
    for p,(a,b,c) in regs:
        s=math.hypot(a,b)
        if p.area<26 or not .55<s<1.5: continue
        n=(-a/s,-b/s); q=p.centroid.coords[0]; v=(front[0]-q[0],front[1]-q[1]); k=(v[0]*n[0]+v[1]*n[1])/(math.hypot(*v) or 1)
        if k>.5 and (best is None or k>best[0]): best=(k,p,(a,b,c),n,s)
    if not best: return
    _,p,(a,b,c),n,s=best; al=(-n[1],n[0]); q=p.centroid.coords[0]; ps=[(x-q[0])*al[0]+(y-q[1])*al[1] for x,y in p.exterior.coords]; span=max(ps)-min(ps); two=span>9; w=r.uniform(1.5,2.2); h=1.3; dep=h/s
    for off in((-span*.22,span*.22) if two else (0,)):
        o=(q[0]+al[0]*off+n[0]*dep*.7,q[1]+al[1]*off+n[1]*dep*.7); A=(o[0]-al[0]*w/2,o[1]-al[1]*w/2); B=(o[0]+al[0]*w/2,o[1]+al[1]*w/2); bk=lambda P,d=dep:(P[0]-n[0]*d,P[1]-n[1]*d)
        if not p.buffer(-.35).contains(Polygon([A,B,bk(B),bk(A)])): continue
        z=a*o[0]+b*o[1]+c+.05; st=(rl,rt) if rl!=TILE or r.random()<.5 else (PAINT,(.10,.10,.10) if mod else (.70,.69,.65))
        # al is chosen so that A->B has the outside (downhill) on its right
        wall(M,DT,A,B,z-.12,[(0,z+h),(w,z+h)],st[0],st[1],[dict(s0=.16,s1=w-.16,z0=z+.12,z1=z+h-.12,kind='win',frame=frame,lit=r.random(),sill=0)],g0,0,.08)
        for P,sg in((B,1),(A,-1)):
            t=[P3(*P,z-.12),P3(*bk(P),z+h),P3(*P,z+h)]; M.add(t if sg>0 else t[::-1],(al[0]*sg,0,-al[1]*sg),[(0,0),(dep,h),(0,h)] if sg>0 else [(0,h),(dep,h),(0,0)],st[0],st[1],[0,1,2],g0)
        e=np.array(P3(*B,0))-np.array(P3(*A,0)); u=np.array([n[0],0,-n[1]]); oo=np.array(P3(*bk(A,dep+.1),z+h)); DT.box(tuple(oo-e/w*.14),e*(1+.28/w),(0,.13,0),u*(dep+.32),PAINT,(.10,.10,.10) if mod else (.62,.61,.58),g0)
def street_front(g,sp):
    """(middle of the front wall, frame) of a house: frame = origin at the left end of the front seen from the street, direction to the right"""
    k=C.rt.nearest(g.centroid); bb=C.roads[k].boundary; co=list(orient(g).exterior.coords); ed=[]
    for a,b in zip(co,co[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<2.4: continue
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; nx,ny=(b[1]-a[1])/L,-(b[0]-a[0])/L
        if 'face' in sp: s=nx*sp['face'][0]*9+ny*sp['face'][1]*9+min(L,9)*.05
        else: q=bb.interpolate(bb.project(Point(mx,my))); dx,dy=q.x-mx,q.y-my; dd=math.hypot(dx,dy) or 1; s=(nx*dx+ny*dy)/dd*12-dd*.6+min(L,9)*.5
        ed.append((s,(mx,my),((b[0]-a[0])/L,(b[1]-a[1])/L)))
    if not ed: return None
    _,m,d=max(ed); n=(-d[1],d[0]); q=[((c[0]-m[0])*d[0]+(c[1]-m[1])*d[1],(c[0]-m[0])*n[0]+(c[1]-m[1])*n[1]) for c in co]
    s=[a for a,b in q if b<sp.get('deep',2.6)]; s0,s1=min(s),max(s); return m,(m[0]+d[0]*s0,m[1]+d[1]*s0),d,s1-s0
def own_front(sp,ff,a,b,L,N,g0,eave,M,DT,lit):
    """openings of a front given in btypes.OV: front=[(position 0..1 from the left, width, bottom, top, kind, colour)]
    w window, s window with the blind down, h window with hinged shutters, d door, g garage door, b bay or panel standing out of the wall (colour = (layer, tint, depth, its own openings))"""
    _,o,d,W=ff
    if N[0]*d[1]-N[1]*d[0]<.9: return None                               # not a wall that looks at the street
    k=(a[0]-o[0])*d[0]+(a[1]-o[1])*d[1]; dep=-((a[0]-o[0])*-d[1]+(a[1]-o[1])*d[0])
    if dep<-sp.get('deep',2.6): return None
    fr=sp.get('frame',(.86,.86,.84)); out=[]
    def mk(c,w,z0,z1,kind,cl=None,top=99):
        q=dict(s0=c-w/2,s1=c+w/2,z0=g0+z0,z1=g0+min(z1,top))
        if kind=='d': q.update(kind='door',color=cl or sp.get('doorc',(.10,.10,.10)),light=1 if w<1.15 else 0)
        elif kind=='g': q.update(kind='garage',color=cl or (.75,.75,.73))
        else: q.update(kind='win',frame=fr,lit=lit(),transom=sp.get('transom',0),shutter=1.0 if kind=='s' else 0,shc=cl if kind=='s' and cl else (.84,.84,.81),lint=sp.get('lint'),arch=sp.get('arch',0),rise=.14)
        return q
    e=np.array([d[0],0,-d[1]]); n3=np.array([N[0],0,-N[1]])
    for f,w,z0,z1,kind,*x in sp['front']:
        c=f*W-k; cl=x[0] if x else None
        if c-w/2<.06 or c+w/2>L-.06: 
            if not(kind=='b' and 0<c<L): continue
        if kind=='b':
            lay,tn,dp,ops=cl; q=lambda s,v:(a[0]+d[0]*s+N[0]*v,a[1]+d[1]*s+N[1]*v); s0,s1=max(0,c-w/2),min(L,c+w/2); w=s1-s0
            wall(M,DT,q(s0,dp),q(s1,dp),g0+z0,[(0,g0+z1),(w,g0+z1)],lay,tn,[{**mk(u*w,v,z0+h0,z0+h1,y,*r),'depth':min(.13,dp-.012)} for u,v,h0,h1,y,*r in ops],g0)
            M.quad(P3(*q(s0,-.1),g0+z0),P3(*q(s0,dp),g0+z0),P3(*q(s0,dp),g0+z1),P3(*q(s0,-.1),g0+z1),lay,tn,g0); M.quad(P3(*q(s1,dp),g0+z0),P3(*q(s1,-.1),g0+z0),P3(*q(s1,-.1),g0+z1),P3(*q(s1,dp),g0+z1),lay,tn,g0)
            bk=max(.1,x[1]) if len(x)>1 else .1
            M.quad(P3(*q(s0-.05,dp+.06),g0+z1),P3(*q(s1+.05,dp+.06),g0+z1),P3(*q(s1+.05,-bk),g0+z1+.06),P3(*q(s0-.05,-bk),g0+z1+.06),PAINT,(.2,.2,.2),g0)
            if bk>.2:
                for s,sg in((s0,-1),(s1,1)): P=[P3(*q(s,-.1),g0+z0),P3(*q(s,-.1),g0+z1),P3(*q(s,-bk),g0+z1)]; M.add(P if sg<0 else P[::-1],tuple(e*sg),[(0,0),(0,1),(1,1)],lay,tn,[0,1,2],g0)
            if z0>.5: M.quad(P3(*q(s0,-.1),g0+z0),P3(*q(s1,-.1),g0+z0),P3(*q(s1,dp),g0+z0),P3(*q(s0,dp),g0+z0),lay,tuple(v*.7 for v in tn),g0)
            continue
        out.append(mk(c,w,z0,z1,kind,cl if kind!='h' else None,eave-.12 if z0<eave-.6 else 99))
        if kind=='h':
            z1=min(z1,eave-.12); hw=min(.45,w*.45)
            for s in(c-w/2-hw-.03,c+w/2+.03):
                if .02<s and s+hw<L-.02: DT.box(tuple(np.array(P3(a[0]+d[0]*s,a[1]+d[1]*s,g0+z0-.04))),e*hw,(0,z1-z0+.08,0),n3*.05,LOUVRE,cl or (.12,.2,.14),g0,'xXYZy')
    return out
def building(idx,M,DT,col):
    g,main,oidn,kind=C.feats[idx]; r=random.Random(oidn); random.seed(oidn)
    g=orient(g.simplify(.12)); 
    if g.area<2 or g.geom_type!='Polygon': return 0
    cx,cy=g.centroid.coords[0]; gz=[ground(*c[:2]) for c in g.exterior.coords]; g0=float(np.median(gz)); zb=min(gz)-.35
    near=[C.g[i] for i in C.tree.query(g.buffer(1.6)) if i!=idx]; neigh=unary_union([q.buffer(.03) for q in near]) if near else Polygon(); near=[C.g[i] for i in C.tree.query(g.buffer(1.6)) if i!=idx and C.feats[i][3]!='afdak']      # canopies do not block doors
    xs,ys=np.array(g.exterior.coords).T[:2]
    sp=OV.get(oidn,{}); typ=sp.get('typ') or C.typ.get(oidn,'house' if main else 'shed'); cabin=typ=='cabin'
    if oidn in landmarks.BUILD: return landmarks.BUILD[oidn](g,M,DT,g0,zb,col)
    if typ=='greenhouse': return greenhouse(g,M,DT,g0,zb,col)
    if kind=='afdak': return canopy(g,partition(Polygon(g.exterior),(C.dsm,None)),M,DT,g0,near,sp.get('roof',(0,random.choice(((.20,.21,.22),(.34,.33,.31),(.16,.13,.11)))))[1])
    if cabin: typ='shed'; main=False
    main=main or typ not in('shed','barn','hall'); q_n=g.buffer(-.7); q_n=scan(q_n if q_n.geom_type=='Polygon' and not q_n.is_empty else g)
    ff=street_front(g,sp) if 'front' in sp or 'fsecs' in sp else None
    if 'fsecs' in sp: fo=((ff[1][0]-CX,ff[1][1]-CY),ff[2]); parts=sections(Polygon(g.exterior),[(fo,*q) for q in sp['fsecs']],sp.get('rest'),g0)
    elif 'wing' in sp: parts=wing(Polygon(g.exterior),sp['wing'],g0,sp['secs'])
    elif 'secs' in sp: parts=sections(Polygon(g.exterior),sp['secs'],sp.get('rest'),g0)
    elif cabin: parts=[(Polygon(g.exterior),Roof('flat',[(0,0,g0+float(np.clip(np.median(q_n),2.5,3.0)))],0))]
    elif 'flat' in sp: parts=[(Polygon(g.exterior),Roof('flat',[(0,0,g0+sp['flat'])],0))]
    else: parts=partition(Polygon(g.exterior),(C.dsm,None))
    if 'hip' in sp: e_,r_i=sp['hip']; q0=gable(parts[0][0],g0,e_,r_i); k=max(range(len(parts)),key=lambda i:parts[i][0].area); parts[k]=(parts[k][0],hip(parts[k][0],g0,e_,r_i))
    if 'gable' in sp: k=max(range(len(parts)),key=lambda i:parts[i][0].area); parts[k]=(parts[k][0],gable(parts[k][0],g0,*sp['gable']))
    hts=[f.z(*p.representative_point().coords[0])-g0 for p,f in parts]; shaped=any(k in sp for k in('wing','secs','fsecs','flat','hip','gable')); new=max(hts)<1.7 or (main and not shaped and float((q_n>1.8).mean())<.48)     # built or rebuilt after the height scan
    if main and not shaped and not new and len(parts)>1:                          # parts added after the scan
        med=lambda p:float(np.median(scan(p.buffer(-.5) if p.buffer(-.5).geom_type=='Polygon' and not p.buffer(-.5).is_empty else p))); gone=[med(p)<1.2 for p,_ in parts]
        if sum(p.area for (p,_),k in zip(parts,gone) if k)>.45*g.area: new=True
        else: parts=[(p,Roof('flat',[(0,0,g0+2.95)],0) if k else f) for (p,f),k in zip(parts,gone)]
    if main and not shaped and not new and g.area<400 and sum(getattr(f,'raw',0)*p.area for p,f in parts)>.95*g.area: new=True      # trees over the roof: the scan says nothing
    rc=roofcol(g)/255; hue,sat,val=colorsys.rgb_to_hsv(*rc); red=rc[0]>rc[2]*1.18 and rc[0]>rc[1]*1.10
    area=g.area
    if new and not shaped and not cabin:
        h=(3.6 if area>140 else 3.0) if typ in('barn','hall') and not main else 2.7 if not main else r.choice((3.0,5.4,5.6,5.8)) if area<380 else 3.4; r_=g.minimum_rotated_rectangle; c=np.array(r_.exterior.coords)[:4]; e=c[1]-c[0],c[2]-c[1]
        e=min(e,key=lambda q:np.hypot(*q)); Wd=np.hypot(*e); n=e/Wd; k=c.mean(0); s=min(.75,4.2/(Wd/2)) if typ not in('barn','hall') else .3
        if main and 60<area<350 and (red or r.random()<.74) or typ=='barn' and Wd<26: parts=[(Polygon(g.exterior),Roof('gable',[(-s*n[0],-s*n[1],g0+h+s*(Wd/2+n@k)),(s*n[0],s*n[1],g0+h+s*(Wd/2-n@k))],0))]
        else: parts=[(Polygon(g.exterior),Roof('flat',[(0,0,g0+h)],0))]
    indus=typ in('hall','barn'); shed=typ=='shed'
    # nearest road decides the street front
    p0=Point(cx,cy); k=C.rt.nearest(p0); rd=C.roads[k]; rdist=rd.distance(p0)
    fac=pick(r,FACADES)
    if new: fac=pick(r,[(BRICK_D,.4),(PLASTER,.3),(BRICK_B,.3)])
    if typ=='hall': fac=pick(r,[(METAL,.6),(BRICK_R,.12),(CONCRETE,.28)])
    elif typ=='barn': fac=pick(r,[(METAL,.3),(BRICK_R,.3),(WOOD,.15),(CONCRETE,.25)])
    elif shed: fac=pick(r,[(BRICK_R,.42),(WOOD,.2),(BRICK_B,.18),(CONCRETE,.12),(PLASTER,.08)])
    j=lambda b,a=.08:tuple(max(0,min(1,q*(1+r.uniform(-a,a)))) for q in b)
    v=r.uniform(.42,.56); tint={PLASTER:j((.80,.79,.75),.05),METAL:j(r.choice(((.42,.44,.46),(.55,.56,.55),(.24,.30,.27),(.62,.60,.54))),.05),WOOD:j((.30,.2,.13),.25),CONCRETE:j((.5,.49,.46)),-1:(.66,.60,.50)}.get(fac,(v*r.uniform(.96,1.06),v,v*r.uniform(.94,1.04)))
    if fac==-1: fac=BRICK_B; tint=(.82,.74,.60)            # sand-coloured brick
    mod=new or fac==BRICK_D or r.random()<.22
    frame=pick(r,[((.86,.86,.84),.5),((.045,.05,.055),.33 if not mod else 1.2),((.20,.10,.05),.17),((.12,.18,.14),.05)])
    doorc=r.choice(((.05,.055,.06),(.16,.05,.035),(.05,.10,.08),(.22,.12,.06),(.5,.5,.48),(.06,.09,.16)))
    # roof look from the aerial photo
    lr=np.array(lin(rc*1.12)); 
    if red: rl=TILE; m_=float(lr.mean()); rt=tuple(np.clip(np.array([2.05,.80,.48])*np.clip(m_,.08,.22)*r.uniform(.62,.92),0,1))
    else: m_=float(lr.mean()); rl=SLATE if r.random()<.28 else TILE; k_=np.clip(m_,.05,.30)**1.25*r.uniform(.55,.95)+.018; rt=tuple(np.clip((lr/m_*.45+np.array([1.02,1.0,.98])*.55)*k_,.02,.24))
    if indus or area<14: rl=METAL; rt=tuple(np.clip(lr*.95,.05,.5))
    shut=r.random()<.35; shc=r.choice(((.8,.8,.77),(.45,.44,.42),(.18,.18,.18)))
    if 'fac' in sp: fac=sp['fac']; tint=sp.get('tint') or (j((.80,.79,.75),.05) if fac==PLASTER else (v,v,v))
    mod=sp.get('mod',mod); frame=sp.get('frame',frame); shut=sp.get('shut',shut)
    if sp.get('slate'): rl=SLATE; rt=(.085,.088,.095)
    if 'roof' in sp: rl,rt=sp['roof']
    doorc=sp.get('doorc',doorc); base=dict(typ=typ,fac=fac,tint=tint,roof=(rl,rt))
    lint=None if mod or indus or shed or r.random()<.3 else ((STONE,(.42,.42,.41)) if fac==PLASTER or r.random()<.25 else (fac,tuple(q*.62 for q in tint)))
    fasc=sp.get('fascia') or r.choice(((.05,.05,.055),(.03,.07,.16),(.16,.03,.03),(.05,.10,.06),(.55,.53,.48)))
    frontdone=False; nparts=0
    # choose front edge globally
    ed=[]; co=list(g.exterior.coords)
    for a,b in zip(co,co[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<2.4: continue
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; nx,ny=(b[1]-a[1])/L,-(b[0]-a[0])/L
        bb=rd.boundary; q=bb.interpolate(bb.project(Point(mx,my))); dx,dy=q.x-mx,q.y-my; dd=math.hypot(dx,dy) or 1
        ed.append(((nx*dx+ny*dy)/dd*12-dd*.6+min(L,9)*.5-(25 if any(q.contains(Point(mx+nx*.9,my+ny*.9)) for q in near) else 0),(mx,my)))
    if 'face' in sp: fd=sp['face']; front=max(((b[1]-a[1])*fd[0]-(b[0]-a[0])*fd[1],((a[0]+b[0])/2,(a[1]+b[1])/2)) for a,b in zip(co,co[1:]))[1]
    else: fd=(0,0); front=max(ed)[1] if ed else None
    if ff: front=ff[0]
    parts=[(orient(p),f) for p,f in parts]
    # LiDAR hits overhanging trees: cap parts that would become implausible towers
    zr=lambda p,f:f.z(*p.representative_point().coords[0])-g0; bigp=max(parts,key=lambda q:q[0].area); hb=zr(*bigp); q_=[]
    for p,f in parts:
        if shaped or new or cabin: q_.append((p,f)); continue
        rr=p.minimum_rotated_rectangle; c_=np.array(rr.exterior.coords)[:3] if rr.geom_type=='Polygon' else np.zeros((3,2)); wd_=min(np.hypot(*(c_[1]-c_[0])),np.hypot(*(c_[2]-c_[1]))); h_=zr(p,f); cap=None
        if shed and h_>4.6 and area<160: cap=r.uniform(2.5,2.9)
        elif not shed and p.area<70 and h_>max(6.6,1.35*wd_+1.5) and not(f.kind!='flat' and getattr(f,'raw',9)<.45 and wd_>3.8) and (p is bigp[0] or h_>hb+1.2): cap=None if main and np.percentile(q_n,10)>2.7 and any(p.buffer(.4).intersection(q).area>1 and q.area>45 for q in near) else min(6.0,2.9 if wd_<4 else 5.7) if p is bigp[0] else min(max(hb,2.8),6.2)
        elif not shed and f.kind=='flat' and (h_>9.5 or h_>7 and f.err>1.2) and area<260: cap=6.0
        q_.append((p,Roof('flat',[(0,0,g0+cap)],0)) if cap else (p,f))
    parts=[(orient(p),f) for p0_,f0_ in q_ for p,f in (fix_low(p0_,f0_,g0) if not shed and not shaped and p0_.area>20 else [(p0_,f0_)])]
    for part,roof in parts:
        if part.area<1.5: continue
        O_={**base,**getattr(roof,'over',{})}; typ,fac,tint=O_['typ'],O_['fac'],O_['tint']; rl,rt=O_['roof']; indus=typ in('hall','barn')
        flat=roof.kind=='flat'; topmin=min(roof.z(*c[:2]) for c in part.exterior.coords)-g0
        if topmin<1.9:                                            # impossible eaves: lift noisy fits
            zc=max(2.3,float(np.mean([roof.z(*c[:2]) for c in part.exterior.coords]))-g0)
            if roof.kind in('gable','hip') and topmin>.9: d_=1.9-topmin; roof=Roof(roof.kind,[(a,b,c+d_) for a,b,c in roof.planes],0)
            else: roof=Roof('flat',[(0,0,g0+zc)],0); flat=True
        par=.28 if flat and part.area>12 and not getattr(roof,'nopar',0) else 0
        if flat: 
            z=roof.planes[0][2]; pts,t=tri(part); M.add([P3(x,y,z) for x,y in pts],(0,1,0),[(x-pts[0][0],y-pts[0][1]) for x,y in pts],GRAVEL if not indus else METAL,tuple(np.clip(lr*.6,.04,.3)),t,g0)
            if par:
                for q in polys(part.difference(part.buffer(-.22,join_style=2))):
                    pts,t=tri(q); M.add([P3(x,y,z+par) for x,y in pts],(0,1,0),[(x-pts[0][0],y-pts[0][1]) for x,y in pts],PAINT,(.2,.2,.2) if mod else (.4,.4,.38),t,g0)
                co=list(part.exterior.coords)
                for a,b in zip(co,co[1:]):   # slim coping
                    M.quad(P3(*a[:2],z+par-.07),P3(*b[:2],z+par-.07),P3(*b[:2],z+par),P3(*a[:2],z+par),PAINT,(.2,.2,.2) if mod else (.4,.4,.38),g0)
        else:
            oth=[q for q,_ in parts if q is not part]; ng=unary_union([neigh]+[q.buffer(.0) for q in oth])
            ov=0 if area<9 else (.22 if shed or indus else r.choice((.18,.35,.45)))
            ex,regs=emit_roof(M,part,roof,ov,(*((METAL,(.17,.172,.178)) if max(math.hypot(q[0],q[1]) for q in roof.planes)<.2 and not indus and not shed and 'roof' not in sp else (rl,rt)),(.75,.74,.70) if r.random()<.35 and not mod else (.16,.155,.15)),g0,ng)
            for p,(a,b,c) in valley_faces(part,roof,parts):
                pts,t=tri(p); s=math.hypot(a,b); k=math.sqrt(1+s*s); dx,dy=a/s,b/s; n=np.array([-a,1,b])/k; o_=part.centroid.coords[0]
                M.add([P3(x,y,a*x+b*y+c+.13) for x,y in pts],n,[((x-o_[0])*dy-(y-o_[1])*dx,((x-o_[0])*dx+(y-o_[1])*dy)*k) for x,y in pts],rl,rt,t,g0)
            if typ=='chapel': turret(M,part,roof,front,g0)
            if 'solar' in sp: landmarks.solar(M,regs,sp['solar'],g0)
            if main and not indus and typ!='chapel' and roof.kind in('gable','hip') and part.area>45:
                if typ!='school' and not sp.get('plain') and r.random()<.24: dormer(M,DT,part,regs,front,r,frame,rl,rt,g0,mod)
                big=max(regs,key=lambda q:q[0].area)
                hz=max(roof.z(*part.representative_point().coords[0]),max(roof.z(*lerp(*[part.exterior.coords[i] for i in(0,2)],t)) for t in(.3,.5,.7)) if len(part.exterior.coords)>3 else 0)
                # chimney near the ridge
                if r.random()<.8:
                    x0,y0,x1,y1=part.bounds; cand=[(r.uniform(x0,x1),r.uniform(y0,y1)) for _ in range(50)]; cand=[c for c in cand if part.buffer(-.8).contains(Point(c))]
                    if cand:
                        c=max(cand,key=lambda c:roof.z(*c)); z=roof.z(*c); w=.38; M.box(P3(c[0]-w,c[1]-w,z-1),(2*w,0,0),(0,1.9,0),(0,0,-2*w),fac if fac!=PLASTER else BRICK_R,tint if fac!=PLASTER else (.5,.5,.5),g0,'')
                        q=P3(c[0]-w,c[1]+w,z-.6); M.box(q,(2*w,0,0),(0,1.6,0),(0,0,2*w),fac if fac!=PLASTER else BRICK_R,tint if fac!=PLASTER else (.5,.5,.5),g0,'xXzZ'); q=P3(c[0]-w-.06,c[1]+w+.06,z+1.0); M.box(q,(2*w+.12,0,0),(0,.1,0),(0,0,2*w+.12),STONE,(.42,.41,.39),g0)
                # skylights / solar panels on the largest faces
                for p,(a,b,c) in ([] if sp.get('plain') or 'solar' in sp else regs):
                    s=math.hypot(a,b); south=-(b)<0 if s<1e-6 else (b/s)>.35
                    if p.area<14 or s<.2: continue
                    up=(a/s,b/s); al=(up[1],-up[0]); k_=math.sqrt(1+s*s); cc=p.centroid.coords[0]; q0=p.buffer(-.45)
                    def rq(cx_,cy_,w,h,lay,tn,lift):
                        h/=k_; pt=[(cx_+al[0]*i*w/2+up[0]*jj*h/2,cy_+al[1]*i*w/2+up[1]*jj*h/2) for i,jj in((-1,-1),(1,-1),(1,1),(-1,1))]
                        if not q0.contains(Polygon(pt)): return
                        P=[P3(x,y,a*x+b*y+c+lift) for x,y in pt]
                        A=np.array(P); n=np.cross(A[1]-A[0],A[3]-A[0]); 
                        if n[1]<0: P=[P[1],P[0],P[3],P[2]]
                        M.quad(*P,lay,tn,g0,uv=[(0,0),(w,0),(w,h*k_),(0,h*k_)])
                    if south and r.random()<.38:
                        for i in range(-5,6):
                            for jj in range(-1,2): rq(cc[0]+al[0]*i*1.05+up[0]*jj*1.72/k_,cc[1]+al[1]*i*1.05+up[1]*jj*1.72/k_,1.0,1.65,SOLAR,(.5,.5,.5),.2)
                    elif r.random()<.4:
                        for i in range(r.choice((1,2,3))): rq(cc[0]+al[0]*(i-1)*2.4,cc[1]+al[1]*(i-1)*2.4,.8,1.2,PAINT,(.06,.06,.06),.19); rq(cc[0]+al[0]*(i-1)*2.4,cc[1]+al[1]*(i-1)*2.4,.64,1.04,GLASS,(.5,.2,.3),.21)
        nparts+=1
        co=[c[:2] for c in part.exterior.coords]; us=0
        for a,b in zip(co,co[1:]):
            L=math.hypot(b[0]-a[0],b[1]-a[1])
            if L<.03: continue
            pc=pieces(roof,a,b); top=[(0,roof.z(*a)+par)]+[(t1*L,roof.z(*lerp(a,b,t1))+par) for _,t1 in pc]
            nx,ny=(b[1]-a[1])/L,-(b[0]-a[0])/L; mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
            free=lambda s,dist=.9:not any(q.contains(Point(a[0]+(b[0]-a[0])*s/L+nx*dist,a[1]+(b[1]-a[1])*s/L+ny*dist)) for q in near) and not any(q is not part and (q.contains(Point(a[0]+(b[0]-a[0])*s/L+nx*.25,a[1]+(b[1]-a[1])*s/L+ny*.25)) or q.contains(Point(a[0]+(b[0]-a[0])*s/L+nx*.08,a[1]+(b[1]-a[1])*s/L+ny*.08))) for q,_ in parts)
            nearby=lambda s:any(q.contains(Point(a[0]+(b[0]-a[0])*s/L+nx*.9,a[1]+(b[1]-a[1])*s/L+ny*.9)) for q in near)
            def lowroof(s):
                h=0
                for q,f in parts:
                    if q is part: continue
                    for e in(.08,.25):
                        x,y=a[0]+(b[0]-a[0])*s/L+nx*e,a[1]+(b[1]-a[1])*s/L+ny*e
                        if q.contains(Point(x,y)): h=max(h,f.z(x,y)+(.42 if f.kind=='flat' else .28))
                return h                                              # top of the lower roof against the wall, 0 = none
            above=lambda s,z:not nearby(s) and lowroof(s)<z
            bb_=rd.boundary; q_r=bb_.interpolate(bb_.project(Point(mx,my))); street=((q_r.x-mx)*nx+(q_r.y-my)*ny)>.7*(math.hypot(q_r.x-mx,q_r.y-my) or 1) and rdist<40
            isf=front and math.hypot(mx-front[0],my-front[1])<.2+L/2 and abs((front[0]-a[0])*nx+(front[1]-a[1])*ny)<.6
            eave=min(top[0][1],top[-1][1])-par-g0; peak=max(z for _,z in top)-g0; op=[]
            fl=g0+.12
            mid=free(L/2)
            if L>1.7 and (mid or (L>4 and not shed and any(free(s) or eave>4.6 and above(s,g0+eave-1.1) for s in np.linspace(.8,L-.8,max(3,int(L/1.2)))))):
                if cabin:
                    if isf and L>1.8: op=[dict(s0=L/2-.5,s1=L/2+.5,z0=g0+.05,z1=g0+2.15,kind='door',color=(.20,.26,.22))]
                elif indus: op=big_openings(typ,r,L,isf,eave,free,g0,tint,doorc)
                elif typ in('school','civic','chapel'): op=public_openings(typ,DT,a,b,L,(nx,ny),fd,isf or bool(O_.get('front')) and nx*fd[0]+ny*fd[1]>.9,flat,eave,peak,top,par,free,g0,frame,fac,tint,doorc,r) if mid or typ!='chapel' else []
                elif shed:
                    if isf and L>3 and eave>2.05: w=min(1.25,L/2-.35); op.append(dict(s0=L/2-w,s1=L/2+w,z0=g0+.02,z1=g0+min(2.2,eave-.15),kind='garage',color=doorc if r.random()<.5 else (.72,.72,.7)))
                    elif L>2.4 and eave>2.1 and r.random()<.35: op.append(dict(s0=L/2-.45,s1=L/2+.45,z0=g0+.02,z1=g0+2.0,kind='door',color=doorc))
                    elif L>2.6 and eave>2.1 and r.random()<.45: w=r.uniform(.4,.7); op.append(dict(s0=L/2-w,s1=L/2+w,z0=g0+1.0,z1=g0+min(1.95,eave-.2),kind='win',frame=frame,lit=.9))
                else:
                    storeys=max(1,min(4,int((peak+.65)//2.65))); prob=1.01 if isf or street else .92 if typ=='apt' else .72; shop=typ=='shop' and isf and L>3.6 and mid
                    ts_=[q[0] for q in top]; zs_=[q[1]-par for q in top]; tz=lambda q:float(np.interp(q,ts_,zs_))
                    bay=r.uniform(2.35,2.95); n=max(1,int((L-.5)//bay)); fb_=[i for i in range(n) if free(.25+(i+.5)*(L-.5)/n)]; db=r.choice(fb_) if isf and fb_ and not frontdone and L>2.6 else -1
                    if not isf and r.random()<.28 and n: db=r.randrange(n)
                    gar=-1
                    if isf and db>=0 and n>=3 and r.random()<.45: gar=0 if db!=0 else n-1
                    if isf and db>=0: frontdone=True
                    if typ=='apt': gar=-1; db=(1 if n>2 else 0) if isf else db
                    if shop:
                        db=gar=-1; m_n=max(2,round((L-.5)/2.9)); dd_=m_n//2; w_=(L-.5)/m_n; hz_=min(2.62,eave-.35)
                        for i in range(m_n):
                            s=.25+(i+.5)*w_
                            if i==dd_: op.append(dict(s0=s-.52,s1=s+.52,z0=g0+.05,z1=g0+min(2.35,hz_),kind='win',frame=frame,lit=.05,sill=0))
                            else: op.append(dict(s0=s-w_/2+.22,s1=s+w_/2-.22,z0=g0+.45,z1=g0+hz_,kind='win',frame=frame,lit=.05,transom=0))
                        e_=np.array([b[0]-a[0],0,a[1]-b[1]])/L; N_=np.array([nx,0,-ny]); q_0=np.array(P3(a[0],a[1],g0+hz_+.1))+e_*.15
                        if eave>hz_+.5: DT.box(tuple(q_0),e_*(L-.3),(0,.46,0),N_*.11,PAINT,fasc,g0)
                        if sp.get('awning') or (not sp and r.random()<.5): cl=sp.get('awning') or fasc; A_=[q_0+e_*.1+N_*.12+np.array([0,.02,0]),q_0+e_*.1+N_*1.25-np.array([0,.36,0]),q_0+e_*(L-.4)+N_*1.25-np.array([0,.36,0]),q_0+e_*(L-.4)+N_*.12+np.array([0,.02,0])]; DT.quad(*[tuple(q) for q in A_],PAINT,cl,g0); DT.quad(*[tuple(q-np.array([0,.02,0])) for q in A_[::-1]],PAINT,tuple(q*.6 for q in cl),g0)
                    ww=r.uniform(1.15,1.75) if not mod else r.uniform(1.6,2.2); ar=1 if not mod and not sp and fac in(BRICK_R,BRICK_B) and r.random()<.3 else 0; tr=r.random()<.3 and not mod
                    for f in range(storeys):
                        z=fl+f*2.75
                        for i in range(n):
                            s=.25+(i+.5)*(L-.5)/n; bw=(L-.5)/n
                            nd_=f==0 and i==db and n==1 and L>3.3            # narrow front: door beside a window
                            if nd_: op.append(dict(s0=.4,s1=1.36,z0=g0+.05,z1=g0+min(2.2,eave-.1),kind='door',color=doorc,light=1)); bw=L-1.7; s=1.6+bw/2
                            if not (free(s) if f==0 else above(s,z+1.4)) or (shop and f==0): continue
                            if f==0 and i==db and not nd_:
                                op.append(dict(s0=s-.5,s1=s+.5,z0=g0+.05,z1=g0+min(2.2,eave-.1),kind='door',color=doorc,light=r.random()<.7)); continue
                            if f==0 and i==gar and bw>2.6: op.append(dict(s0=s-1.2,s1=s+1.2,z0=g0+.03,z1=g0+min(2.3,eave-.1),kind='garage',color=r.choice(((.75,.75,.73),(.2,.2,.21),doorc)))); continue
                            if r.random()>prob: continue
                            w=min(ww*(1 if f==0 else .82),bw-(.3 if nd_ else .7)); 
                            if w<.45: continue
                            z0=z+(.75 if f==0 else .85); 
                            if f==0 and not isf and r.random()<.3 and bw>2.6: z0=z+.02; w=min(2.2,bw-.5)
                            if sp.get('tall'): w=min(1.0+.75*((i*7+f*3)%5==0),bw-.6); z0=z+(.12 if f else .3)
                            if f: z0=max(z0,lowroof(s-w/2),lowroof(s),lowroof(s+w/2))
                            z1=min(z+2.15,min(tz(s-w/2),tz(s+w/2))-.16)
                            if z1-z0<.62: continue
                            op.append(dict(s0=s-w/2,s1=s+w/2,z0=z0,z1=z1,kind='win',frame=frame,arch=ar,rise=.14,transom=tr and f==0,shutter=(r.choice((0,0,.25,.5,1.0)) if shut and r.random()<.5 else 0),shc=shc,lit=r.random(),lint=lint))
                    if False:      # attic window in the gable
                        k=max(top,key=lambda q:q[1])[0]; z=g0+max(eave+.35,storeys*2.75+.5)
                        if g0+peak-z>2.0: op.append(dict(s0=k-.5,s1=k+.5,z0=z,z1=z+1.15,kind='win',frame=frame,arch=ar,rise=.12,lit=r.random()))
            if 'front' in sp and L>.8 and free(L/2):
                o_=own_front(sp,ff,a,b,L,(nx,ny),g0,min(float(np.interp(q,[v[0] for v in top],[v[1] for v in top])) for q in(L*.25,L*.75))-par-g0,M,DT,r.random)
                if o_ is not None: op=o_
            if 'blank' in O_ and nx*O_['blank'][0]+ny*O_['blank'][1]>.9: op=[]
            if sp.get('bands'):
                e=np.array([b[0]-a[0],0,a[1]-b[1]]); N=np.array([nx,0,-ny])
                for z_ in(3.0,3.42,5.75):
                    if z_<eave-.2 and free(L/2): DT.box(P3(a[0],a[1],g0+z_),e,(0,.11,0),N*.02,PAINT,(.72,.69,.62),g0,'YZ')
            if not shed: op=[o for o in op if (above(o['s0']+.1,o['z0']+.01) and above(o['s1']-.1,o['z0']+.01) if o['z0']>g0+2.8 else free(o['s0']+.1) and free(o['s1']-.1))]
            wall(M,DT,a,b,zb,top,fac,tint,op,g0,us); us+=L
            # plinth + gutter as near-field detail
            if main and not indus and L>1.5 and free(L/2,.3) and not any(o['kind']!='win' and o['z0']<g0+.1 for o in op):
                e=np.array([b[0]-a[0],0,a[1]-b[1]]); N=np.array([nx,0,-ny]); DT.box(P3(a[0],a[1],zb),e,(0,g0-zb+.28,0),N*.02,STONE,(.33,.33,.33),g0,'YZxX')
            if not flat and ov>.1 and abs(top[0][1]-top[-1][1])<.05 and len(pc)==1 and free(L/2,.5) and L>2:
                N=np.array([nx,0,-ny]); e=np.array([b[0]-a[0],0,a[1]-b[1]]); z=top[0][1]-abs(ov*math.hypot(*roof.planes[0][:2])); DT.box(tuple(np.array(P3(a[0],a[1],z-.04))+N*ov),e,(0,.12,0),N*.11,PAINT,(.36,.37,.38) if r.random()<.6 else (.75,.75,.73),g0)
                if main: DT.box(tuple(np.array(P3(a[0]+(b[0]-a[0])*.15/L,a[1]+(b[1]-a[1])*.15/L,g0))+N*.02),e/L*.08,(0,z-g0,0),N*.08,PAINT,(.36,.37,.38),g0,'xXZ')
    for a,b in zip(g.exterior.coords,g.exterior.coords[1:]): col.append((a[0]-CX,CY-a[1],b[0]-CX,CY-b[1]))
    if oidn in landmarks.EXTRA: landmarks.EXTRA[oidn](M,DT,g0,col)
    return nparts

# ---------- Sint-Adrianuskerk, modelled by hand on the GRB footprint and LiDAR heights
def church(M,DT,col):
    random.seed(1); ax=(.938,.347); O=(CX+.18,CY-.16)
    def m(s,t): return (O[0]+ax[0]*s-ax[1]*t,O[1]+ax[1]*s+ax[0]*t)
    g0=ground(*m(5,-14)); zb=g0-.4; BR=(BRICK_R,(.47,.43,.41)); LS=(PLASTER,(.62,.56,.44)); SL=(SLATE,(.15,.165,.19),(.3,.3,.3))
    def gl(w): return dict(kind='win',glass=LEADED,arch=1,rise=w*.5,frame=(.72,.70,.64),depth=.28,sill=1,bars=0)
    def block(pts,top,wins,layer=BR,base=zb):
        """pts CCW (s,t); top fn(x,y)->z or const; wins {edge:[(centre,width,z0,z1)]}"""
        for i in range(len(pts)):
            a,b=m(*pts[i]),m(*pts[(i+1)%len(pts)]); L=math.hypot(b[0]-a[0],b[1]-a[1]); T=top(a,b,L) if callable(top) else [(0,g0+top),(L,g0+top)]
            ops=[dict(s0=c-w/2,s1=c+w/2,z0=g0+z0,z1=g0+z1,**(o or gl(w))) for c,w,z0,z1,o in wins.get(i,[])]
            wall(M,M,a,b,base,T,layer[0],layer[1],ops,g0)
            for c,w,z0,z1,o in wins.get(i,[]):       # limestone surround
                if o is None or o.get('sur'):
                    d=((b[0]-a[0])/L,(b[1]-a[1])/L); N=np.array([d[1],0,d[0]]); k=14; rise=w*.5; W2=w+.44
                    A=[(c-W2/2,z0),(c-w/2,z0)]; inn=[(c-w/2,z0)]+[(c-w/2+w*q/k,z1-rise+rise*math.sin(math.pi*q/k)**.62) for q in range(k+1)]+[(c+w/2,z0)]
                    out=[(c-W2/2,z0)]+[(c-W2/2+W2*q/k,z1-rise+(rise+.22)*math.sin(math.pi*q/k)**.62) for q in range(k+1)]+[(c+W2/2,z0)]
                    at=lambda s,z:tuple(np.array(P3(a[0]+d[0]*s,a[1]+d[1]*s,g0+z))+N*.045)
                    for q in range(len(inn)-1): M.quad(at(*out[q+1]),at(*out[q]),at(*inn[q]),at(*inn[q+1]),BR[0],(.40,.33,.30),g0)
                    if o is None and w>=.9:                                                # stone tracery: three lights under roundels
                        tr=lambda s,z:tuple(np.array(P3(a[0]+d[0]*s,a[1]+d[1]*s,g0+z))-N*.17); TC=(PAINT,(.70,.67,.60)); zs=z1-rise-.12*w; b_=.05 if w<1.6 else .07
                        def ln(p,q_): e=np.array(q_)-np.array(p); e=e/np.linalg.norm(e); n_=(-e[1]*b_,e[0]*b_); M.quad(tr(p[0]-n_[0],p[1]-n_[1]),tr(q_[0]-n_[0],q_[1]-n_[1]),tr(q_[0]+n_[0],q_[1]+n_[1]),tr(p[0]+n_[0],p[1]+n_[1]),*TC,g0)
                        cir=lambda x,z,r_,n=12:[ln((x+r_*math.cos(2*math.pi*(i_+1)/n),z+r_*math.sin(2*math.pi*(i_+1)/n))[::1],(x+r_*math.cos(2*math.pi*i_/n),z+r_*math.sin(2*math.pi*i_/n))) for i_ in range(n)]
                        L3=3 if w>=1.3 else 2
                        for j in range(1,L3): x=c-w/2+w*j/L3; ln((x,z0),(x,zs))
                        for j in range(L3):
                            x,r_=c-w/2+w*(j+.5)/L3,w/L3/2
                            for i_ in range(6): ln((x+r_*math.cos(math.pi*(i_+1)/6),zs+r_*math.sin(math.pi*(i_+1)/6)),(x+r_*math.cos(math.pi*i_/6),zs+r_*math.sin(math.pi*i_/6)))
                        cir(c,z1-w*.26,w*.17)
                        if L3==3: cir(c-w*.27,z1-w*.44,w*.09); cir(c+w*.27,z1-w*.44,w*.09)
    def band(pts,z,h=.22,out=.07,skip=(),mt=None):
        for i in range(len(pts)):
            if i in skip: continue
            a,b=m(*pts[i]),m(*pts[(i+1)%len(pts)]); L=math.hypot(b[0]-a[0],b[1]-a[1]); d=((b[0]-a[0])/L,(b[1]-a[1])/L); N=np.array([d[1],0,d[0]])
            M.box(P3(a[0]-d[0]*out,a[1]-d[1]*out,g0+z),np.array([d[0],0,-d[1]])*(L+2*out),(0,h,0),N*out,*(mt or LS),g0)
    def frieze(pts,edges,z,step=.42,strips=()):
        """row of small brick arches under the eaves, pilaster strips with stone caps at the given places"""
        for i in edges:
            a,b=m(*pts[i]),m(*pts[(i+1)%len(pts)]); L=math.hypot(b[0]-a[0],b[1]-a[1]); d=((b[0]-a[0])/L,(b[1]-a[1])/L); N=np.array([d[1],0,d[0]]); e=np.array([d[0],0,-d[1]]); P_=lambda s,z_:P3(a[0]+d[0]*s,a[1]+d[1]*s,g0+z_); n=int(L/step)
            M.box(P_(0,z),e*L,(0,.42,0),N*.12,BR[0],BR[1],g0,'xXyYZ')
            for q in range(n): M.box(P_((q+.5)*L/n-.09,z-.26),e*.18,(0,.27,0),N*.10,BR[0],BR[1],g0,'xXyZ')
            for s in(strips.get(i,()) if strips else ()): M.box(P_(s-.32,-.4),e*.64,(0,z+.35,0),N*.36,BR[0],BR[1],g0,'xXYZ'); M.box(P_(s-.38,z-.08),e*.76,(0,.14,0),N*.44,LS[0],LS[1],g0,'xXyYZ')
    def roofg(poly,planes,ov=.35):
        emit_roof(M,Polygon([m(*p) for p in poly]),Roof('gable',planes,0),ov,SL,g0,None)
    def plane(ds,dt,s0,t0,z0):  # z = z0 + ds*(s-s0)+dt*(t-t0)
        a=ds*ax[0]-dt*ax[1]; b=ds*ax[1]+dt*ax[0]; p=m(s0,t0); return (a,b,g0+z0-a*p[0]-b*p[1])
    def gab(planes): 
        R=Roof('g',planes,0); return lambda a,b,L:[(0,R.z(*a))]+[(t*L,R.z(*lerp(a,b,t))) for _,t in pieces(R,a,b)]
    c=-5.25
    # nave
    nave=[(-3.9,-10.9),(12.2,-10.9),(12.2,.4),(-3.9,.4)]; NP=[plane(0,1.0,0,-10.9,6.9),plane(0,-1.0,0,.4,6.9)]
    w=[(x,2.05,2.1,5.55,None) for x in(4.7,8.4,12.1)]; block(nave,gab(NP),{0:[(q+1.4,a,b,d,e) for q,a,b,d,e in w],2:[(16.1-q-1.4,a,b,d,e) for q,a,b,d,e in w]}); roofg(nave,NP)
    PLN=(BRICK_R,(.36,.31,.30)); band(nave,-.4,1.3,.09,(1,3),PLN); frieze(nave,(0,2),6.35,strips={0:(4.55,7.95,11.65),2:(4.45,8.15,11.55)})
    a,b=m(-3.9,-8.9),m(-3.9,-10.1); d=((b[0]-a[0])/1.2,(b[1]-a[1])/1.2); N=np.array([d[1],0,d[0]]); f=lambda s,z,o:tuple(np.array(P3(a[0]+d[0]*s,a[1]+d[1]*s,g0+z))+N*o)      # niche with statue beside the tower
    M.quad(f(.2,2.5,.02),f(1.0,2.5,.02),f(1.0,4.3,.02),f(.2,4.3,.02),BRICK_R,(.25,.20,.18),g0); M.box(f(.15,2.3,0),np.array(f(1.05,2.3,0))-np.array(f(.15,2.3,0)),(0,.2,0),N*.3,LS[0],LS[1],g0); M.box(f(.42,2.5,.03),np.array(f(.78,2.5,0))-np.array(f(.42,2.5,0)),(0,1.1,0),N*.2,LS[0],LS[1],g0); M.box(f(.51,3.6,.05),np.array(f(.69,2.5,0))-np.array(f(.51,2.5,0)),(0,.26,0),N*.17,LS[0],LS[1],g0); M.box(f(.15,4.3,0),np.array(f(1.05,2.3,0))-np.array(f(.15,2.3,0)),(0,.16,0),N*.1,LS[0],LS[1],g0)
    # transept
    tr=[(12.0,-13.5),(23.4,-13.5),(23.4,3.1),(12.0,3.1)]; TP=[plane(1.0,0,12,0,7.1),plane(-1.0,0,23.4,0,7.1)]
    block(tr,gab(TP),{0:[(5.7,3.0,2.3,7.6,None),(2.1,1.0,2.4,5.4,None),(9.3,1.0,2.4,5.4,None)],2:[(5.7,3.0,2.3,7.6,None),(2.1,1.0,2.4,5.4,None),(9.3,1.0,2.4,5.4,None)]}); roofg(tr,TP,.3); band(tr,-.4,1.3,.09,(1,3),PLN)
    # choir + apse
    ch=[(23.3,-9.0),(26.7,-9.0),(29.6,-7.1),(29.6,-3.4),(26.7,-1.5),(23.3,-1.5)]
    CP=[plane(0,1.12,0,-9,7.1),plane(0,-1.12,0,-1.5,7.1),plane(-1.1,0,29.6,0,7.1),plane(-.62,.94,28.15,-8.05,7.1),plane(-.62,-.94,28.15,-2.45,7.1)]
    k={i:[(l/2,1.15,2.6,6.4,None)] for i,l in((0,3.4),(1,3.47),(2,3.7),(3,3.47),(4,3.4))}; block(ch,lambda a,b,L:[(0,g0+7.1),(L,g0+7.1)],k); roofg(ch,CP,.35); band(ch,-.4,1.3,.09,(5,),PLN); frieze(ch,range(5),6.55)
    # crossing turret
    x,y=m(17.7,c); z=g0+12.4
    def pyr(cx_,cy_,rad,z0,z1,n,rot,sty,r1=0.0):
        for i in range(n):
            a0,a1=rot+2*math.pi*i/n,rot+2*math.pi*(i+1)/n; f=lambda r_,a_,z_:P3(cx_+r_*math.cos(a_),cy_+r_*math.sin(a_),z_)
            if r1<=0:
                P=[f(rad,a0,z0),f(rad,a1,z0),P3(cx_,cy_,z1)]; A=np.array(P); nn=np.cross(A[1]-A[0],A[2]-A[0]); nn/=np.linalg.norm(nn); M.add(P,nn,[(0,0),(rad*.77,0),(rad*.38,z1-z0)],sty[0],sty[1],[0,1,2],g0)
            else: M.quad(f(rad,a0,z0),f(rad,a1,z0),f(r1,a1,z1),f(r1,a0,z1),sty[0],sty[1],g0)
    th=math.atan2(ax[1],ax[0]); pyr(x,y,.75,z,z+1.6,8,th,(LOUVRE,(.12,.12,.12)),.7); pyr(x,y,.95,z+1.6,z+6,8,th,SL); M.box(P3(x-.03,y+.03,z+5.8),(.06,0,0),(0,1.3,0),(0,0,.06),PAINT,(.05,.05,.05),g0)
    # tower
    s0,s1,t0,t1=-4.6,1.0,c-2.8,c+2.8; TW=[(s0,t0),(s1,t0),(s1,t1),(s0,t1)]; H=17.4
    bel=[(q,1.0,14.0,16.6,dict(kind='louv',color=(.16,.14,.12),arch=1,rise=.5,depth=.3)) for q in(1.95,3.65)]
    west=[(2.8,1.9,.05,3.6,dict(kind='louv',color=(.045,.06,.05),arch=1,rise=.95,depth=.4)),(2.8,1.7,5.6,9.0,None)]+bel
    side=lambda:[(2.8,.6,5.8,8.0,dict(kind='louv',color=(.1,.1,.1),arch=1,rise=.3,depth=.25))]+bel
    block(TW,H,{3:west,0:side(),2:side(),1:bel})
    for z_ in(4.7,9.7,13.3): band(TW,z_)
    band(TW,H-.35,.35,.16)
    # corner buttresses and stair turret
    for s,t in((s0,t0),(s0,t1)):
        for ds,dt,ws,wt in((-.55,-.05,.55,.9) if t==t0 else (-.55,-.85,.55,.9),(-.05,-.5,.9,.5) if t==t0 else (-.05,0,.9,.5)):
            p=m(s+ds,t+dt+wt); e=np.array([ax[0],0,-ax[1]]); f=np.array([ax[1],0,ax[0]])
            M.box(P3(p[0],p[1],zb),e*ws,(0,12.6,0),f*wt,BR[0],BR[1],g0); M.box(tuple(np.array(P3(p[0],p[1],g0+12.2))-(e+f)*.05),e*(ws+.1),(0,.18,0),f*(wt+.1),LS[0],LS[1],g0)
    # clocks (three visible faces)
    for i in(3,0,2):
        a,b=m(*TW[i]),m(*TW[(i+1)%4]); L=5.6; d=((b[0]-a[0])/L,(b[1]-a[1])/L); N=np.array([d[1],0,d[0]]); E_=np.array([d[0],0,-d[1]]); ce=np.array(P3((a[0]+b[0])/2,(a[1]+b[1])/2,g0+11.7))
        def disc(r0,r1,o,lay,tn,k=28):
            for q in range(k):
                A0,A1=2*math.pi*q/k,2*math.pi*(q+1)/k; f=lambda r_,A:tuple(ce+N*o+E_*math.cos(A)*r_+np.array([0,math.sin(A)*r_,0]))
                if r0==0: M.add([tuple(ce+N*o),f(r1,A0),f(r1,A1)],N,[(0,0)]*3,lay,tn,[0,1,2],g0)
                else: M.quad(f(r0,A0),f(r1,A0),f(r1,A1),f(r0,A1),lay,tn,g0)
        disc(0,1.02,.05,PAINT,(.03,.035,.05)); disc(.93,1.05,.09,PAINT,(.75,.52,.12)); disc(.60,.64,.07,PAINT,(.75,.52,.12))
        for q in range(12):
            A=math.pi*q/6; u=E_*math.cos(A)+np.array([0,math.sin(A),0]); v_=E_*-math.sin(A)+np.array([0,math.cos(A),0]); M.quad(*[tuple(ce+N*.08+u*r_+v_*w_) for r_,w_ in((.68,-.035),(.9,-.045),(.9,.045),(.68,.035))],PAINT,(.75,.52,.12),g0)
        for A,l,w_ in((math.radians(60),.55,.05),(math.radians(-30),.82,.035)):
            u=E_*math.cos(A)+np.array([0,math.sin(A),0]); v_=E_*-math.sin(A)+np.array([0,math.cos(A),0]); M.quad(*[tuple(ce+N*.1+u*r_+v_*q) for r_,q in((-.12,-w_),(l,-w_*.5),(l,w_*.5),(-.12,w_))],PAINT,(.75,.52,.12),g0)
    # flared spire: square skirt -> octagonal needle
    cs,ct=(s0+s1)/2,(t0+t1)/2; x,y=m(cs,ct); z=g0+H; rot=th+math.pi/8
    def ring(half,zz,sq):   # 8 points, sq=1 square corners .. 0 regular octagon
        o=[]
        for i in range(8):
            a=rot+2*math.pi*i/8-th; k=1/max(abs(math.cos(a)),abs(math.sin(a))); rr=half*(k*sq+(1/math.cos(math.pi/8))*(1-sq)); s_,t_=cs+rr*math.cos(a),ct+rr*math.sin(a)
            if sq==1: s_=cs+half*(1 if math.cos(a)>0 else -1)*(1 if abs(math.cos(a))>.5 else .45); t_=ct+half*(1 if math.sin(a)>0 else -1)*(1 if abs(math.sin(a))>.5 else .45)
            o.append(P3(*m(s_,t_),zz))
        return o
    lv=[ring(3.3,z-.05,1),ring(2.35,z+1.35,.35),ring(1.72,z+3.0,0),ring(.06,z+12.6,0)]
    M.add(ring(3.3,z-.05,1)+[P3(x,y,z-.05)],(0,-1,0),[(0,0)]*9,PAINT,(.3,.3,.3),[q for i in range(8) for q in(8,(i+1)%8,i)],g0)
    for A,B in zip(lv,lv[1:]):
        for i in range(8): M.quad(A[i],A[(i+1)%8],B[(i+1)%8],B[i],SL[0],SL[1],g0)
    M.box(P3(x-.045,y+.045,z+12.4),(.09,0,0),(0,2.6,0),(0,0,.09),PAINT,(.04,.04,.04),g0); q=np.array(P3(x,y,z+14.1)); f=np.array([ax[1],0,ax[0]]); M.box(tuple(q-f*.6-np.array([.04,0,0])),(.08,0,0),(0,.09,0),f*1.2,PAINT,(.04,.04,.04),g0)
    for p in(nave,tr,ch):
        for a,b in zip(p,p[1:]+p[:1]): a,b=m(*a),m(*b); col.append((a[0]-CX,CY-a[1],b[0]-CX,CY-b[1]))
    for a,b in zip(TW,TW[1:]+TW[:1]): a,b=m(*a),m(*b); col.append((a[0]-CX,CY-a[1],b[0]-CX,CY-b[1]))

def job(c):
    OPENINGS.clear()
    (i,j),ids=c; M=Mesh(X0+(i+.5)*CELL-CX,CY-(Y1-(j+.5)*CELL)); DT=Mesh(M.ox,M.oz); col=[]; np_=0; bad=0
    for k in ids:
        if k==-1: church(M,DT,col); continue
        try:
            if k<-1: landmarks.SITES[k][1](M,DT,col); np_+=1
            else:
                np_+=building(k,M,DT,col); f_=streetfronts.PROPS.get(C.feats[k][2])
                if f_: f_(M,DT,col)
        except Exception as e:
            bad+=1
            if bad<3: import traceback; traceback.print_exc()
    a,b=M.bytes(),DT.bytes(); open(OUT+f'b_{i}_{j}.bin','wb').write(struct.pack('<4I',len(M.v),len(M.i),len(DT.v),len(DT.i))+a[0]+a[1]+b[0]+b[1])
    return (i,j,round(M.ox,2),round(M.oz,2)),len(M.i)//3,len(DT.i)//3,col,np_,bad,list(OPENINGS)
landmarks.__dict__.update({k:v for k,v in globals().items() if not k.startswith('__') and k not in landmarks.__dict__})
streetfronts.__dict__.update({k:v for k,v in landmarks.__dict__.items() if not k.startswith('__') and k not in streetfronts.__dict__}); landmarks.BUILD.update(streetfronts.FRONTS)
if not HOME:                                                   # the other villages bring their own fronts, with the same helpers at hand
    H_=hand(); own_={k:H_[k] for k in('SITES','BUILD','EXTRA','PROPS') if k in H_}; H_.update({k:v for k,v in streetfronts.__dict__.items() if not k.startswith('__') and k not in H_})
    landmarks.SITES=own_.get('SITES',{}); landmarks.BUILD.update(own_.get('BUILD',{})); landmarks.EXTRA.update(own_.get('EXTRA',{})); streetfronts.PROPS.update(own_.get('PROPS',{}))
if __name__=='__main__':
    F=[]; ch=Polygon([(CX-3,CY-8),(CX+27,CY+3),(CX+20,CY+9),(CX-3,CY)])
    for l in('GBG','GBA'):
        for f in grb(l):
            k=f['properties']['LBLTYPE']
            if l=='GBA' and k!='afdak': continue
            g=shape(f['geometry']); g=Polygon([p[:2] for p in g.exterior.coords],[[p[:2] for p in h.coords] for h in g.interiors]) if g.geom_type=='Polygon' else None
            if g is None or not g.is_valid: continue
            x,y=g.centroid.coords[0]
            if not own(x,y,15): continue
            if HOME and g.intersection(ch).area>120: print('church footprint',g.area); continue
            F.append((g,k=='hoofdgebouw',f['properties']['OIDN'],k))
    pickle.dump(F,open(W_+'bfeats.pkl','wb')); ty=classify(F); pickle.dump(ty,open(W_+'btypes.pkl','wb')); print({k:list(ty.values()).count(k) for k in set(ty.values())}); cells={}
    if 'classify' in sys.argv: sys.exit()                       # faces.py only needs the building types
    for k,(g,*_) in enumerate(F): x,y=g.centroid.coords[0]; cells.setdefault((int((x-X0)//CELL),int((Y1-y)//CELL)),[]).append(k)
    c0=(int((CX-X0)//CELL),int((Y1-CY)//CELL)); HOME and cells.setdefault(c0,[]).append(-1)
    for k,((x,z),_) in landmarks.SITES.items(): cells.setdefault((int((x+CX-X0)//CELL),int((Y1-CY+z)//CELL)),[]).append(k)
    it=sorted(cells.items(),key=lambda q:-len(q[1])); 
    if len(sys.argv)>1: it=[q for q in it if q[0]==c0]
    with Pool(7,init) as p: res=p.map(job,it,chunksize=1)
    json.dump([r[0] for r in res],open(OUT+'cells.json','w')); np.array([c for r in res for c in r[3]],'<f4').tofile(OUT+'colliders.bin')
    op=[o for r in res for o in r[6]]; pickle.dump(op,open(W_+'openings.pkl','wb')); print('openings',{k:sum(o[0]==k for o in op) for k in{o[0] for o in op}})
    print('cells',len(res),'base tris',sum(r[1] for r in res),'detail tris',sum(r[2] for r in res),'parts',sum(r[4] for r in res),'failed',sum(r[5] for r in res))

"""Things to find and rides to do -> web/public/data/goals.json. Reads only the baked game data, so run it last."""
import json, math, heapq, random, os
import numpy as np
from PIL import Image
from common import OUT as D, HOME, AREA, AREAS, HAND, OLDER, CX, CY, own, index
M=json.load(open(D+'meta.json',encoding='utf8')); B=M['bounds']; EDGE=45
surf=np.asarray(Image.open(D+'surf.png').convert('RGBA')); col=np.fromfile(D+'colliders.bin','<f4').reshape(-1,4); tr=np.fromfile(D+'trees.bin','<f4').reshape(-1,6)[:,[0,2]]; cars=np.array([c[:2] for c in json.load(open(D+'life.json',encoding='utf8'))['cars']]); poles=np.array([[p[0],p[2]] for p in M['poles']])
inside=lambda x,z,m=EDGE: B['x0']+m<x<B['x1']-m and B['z0']+m<z<B['z1']-m and not any(a-CX-5<x<c-CX+5 and CY-d-5<z<CY-b+5 for _,(a,b,c,d) in OLDER)
START=(-81,84) if HOME else tuple(HAND('START',None) or M['spawn'])
def px(x,z): return surf[min(surf.shape[0]-1,max(0,int(z-B['z0']))),min(surf.shape[1]-1,max(0,int(x-B['x0'])))]
def wall(x,z):
    a,d=col[:,:2],col[:,2:]-col[:,:2]; t=np.clip(((x-a[:,0])*d[:,0]+(z-a[:,1])*d[:,1])/np.maximum((d**2).sum(1),1e-6),0,1); return np.hypot(a[:,0]+d[:,0]*t-x,a[:,1]+d[:,1]*t-z).min()
near=lambda P,x,z: np.hypot(P[:,0]-x,P[:,1]-z).min()

# street network: polylines share their junction points
G={}; key=lambda x,z:(round(x*2),round(z*2)); pos={}
for s in M['streets']:
    if not(s['h'] or s['c']): continue
    P=[tuple(s['p'][i:i+2]) for i in range(0,len(s['p']),2)]
    for a,b in zip(P,P[1:]):
        if not(inside(*a,32) and inside(*b,32)): continue
        L=math.dist(a,b)*(1 if s['h'] else 1.15); i,j=key(*a),key(*b); pos.setdefault(i,a); pos.setdefault(j,b); G.setdefault(i,[]).append((j,L)); G.setdefault(j,[]).append((i,L))
def dij(a,stop=None):
    d={a:0}; p={}; q=[(0,a)]
    while q:
        c,n=heapq.heappop(q)
        if n==stop: break
        if c>d[n]: continue
        for m,L in G[n]:
            if c+L<d.get(m,1e18): d[m]=c+L; p[m]=n; heapq.heappush(q,(c+L,m))
    return d,p
snap=lambda x,z,S=None: min(S or G,key=lambda k:math.dist(pos[k],(x,z)))
reach=set(dij(snap(*START))[0]); print('network points',len(G),'reachable from the start',len(reach))

# waypoints; medal limits: a time in seconds for silver and gold, or None to work them out from the length
SOUTH=[(-15,22),(38,0),(88,95),(225,335),(150,410),(65,398),(-70,365),(-205,318),(-150,165),(-81,84)]
RIDES=[('kerk','Village loop',[(-81,84),*SOUTH]),
 ('bakkers','Errands',[(-203,310),(-150,165),(-15,22),(0,-50),(-26,-240),(-50,-391)]),
 ('provincie','Provinciebaan sprint',[(-900,-1460),(-427,-1673),(84,-1880)]),
 ('kapellen','Two chapels',[(519,612),(225,335),(38,0),(-26,-240),(-235,-1240),(-410,-1200),(-613,-1610)]),
 ('ronde','Tour of Houtvenne',[(-81,84),*SOUTH,(-15,22),(0,-50),(-26,-240),(-235,-1240),(-280,-1720),(-620,-1610),(-430,-1200),(-700,-1070),(-780,-900),(-590,-500),(-565,105),(-150,165),(-81,84)])]
if not HOME: RIDES=[(f'{AREA}-{i}',n,w) for i,n,w in HAND('RIDES')]
def resample(P,step):
    P=[np.array(p,float) for p in P]; out=[P[0]]; carry=0.
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a); t=step-carry
        while t<=L: out.append(a+(b-a)*t/L); t+=step
        carry=L-(t-step)
    if np.linalg.norm(out[-1]-P[-1])>step*.4: out.append(P[-1])
    else: out[-1]=P[-1]
    return out
rides=[]
for id_,name,W in RIDES:
    K=[snap(*w,reach) for w in W]; R=[K[0]]
    for a,b in zip(K,K[1:]):
        _,p=dij(a,b); q=[b]
        while q[-1]!=a: q.append(p[q[-1]])
        R+=q[::-1][1:]
    # a waypoint in a side street must not make the route go in and out of it
    i=1
    while i<len(R)-1:
        if R[i-1]==R[i+1]: del R[i:i+2]; i=max(1,i-1)
        else: i+=1
    Q=resample([pos[k] for k in R],2.)
    for i in range(6,len(Q)-6,2):
        u,v=Q[i]-Q[i-5],Q[i+5]-Q[i]
        if np.linalg.norm(u)*np.linalg.norm(v)<1 or u@v/np.linalg.norm(u)/np.linalg.norm(v)<-.35: print('  SHARP TURN in',name,'at',Q[i].round())
    P=[pos[k] for k in R]; L=sum(math.dist(a,b) for a,b in zip(P,P[1:])); n=max(4,round(L/210)); S=resample(P,2.); gates=[S[round(len(S)*k/n)-1 if k==n else round(len(S)*k/n)] for k in range(1,n+1)]
    rides.append(dict(id=id_,name=name,length=round(L),**({} if HOME else dict(silver=round(L/7.6/5)*5,gold=round(L/9.4/5)*5)),line=[round(float(v),1) for p in resample(P,6.) for v in p],gates=[round(float(v),1) for p in gates for v in p])); print(name,round(L),'m',n,'gates')

# lost pigeons: beside streets all over the map, on open ground that can be reached
random.seed(24); C=[]
for s in M['streets']:
    if not(s['h'] or s['c']) : continue
    for i in range(0,len(s['p'])-2,2):
        a,b=np.array(s['p'][i:i+2]),np.array(s['p'][i+2:i+4]); L=np.linalg.norm(b-a)
        if L<14 or key(*s['p'][i:i+2]) not in reach: continue
        u=(b-a)/L; side=random.choice((-1,1)); q=a+u*L*random.uniform(.3,.7)+np.array((-u[1],u[0]))*side*random.uniform(4.6,7)
        C.append((float(q[0]),float(q[1])))
def ok(x,z):
    if not inside(x,z): return False
    k=round(int(px(x,z)[0])/40)
    return k in(0,1,2,3) and all(px(x+a,z+b)[2]<100 for a in(-3,0,3) for b in(-3,0,3)) and wall(x,z)>1.6 and near(tr,x,z)>1.6 and near(cars,x,z)>3.5 and near(poles,x,z)>1
C=[c for c in C if ok(*c)]; start=START; P=[min(C,key=lambda c:abs(math.dist(c,start)-70))]          # the first one waits close to the start
while len(P)<(24 if HOME else HAND('PIGEONS',12)): P.append(max(C,key=lambda c:min(math.dist(c,p) for p in P)*(1.25 if (abs(c[0])<700 and abs(c[1])<900 if HOME else math.dist(c,M['spawn'])<600) else 1)))
print('pigeon spots',len(C),'closest pair',round(min(math.dist(a,b) for i,a in enumerate(P) for b in P[:i])))

# places: everything on the map, plus some that are only shown once found. The radius reaches at least the nearest street one can ride on
SECRET=[('pastorie',-70,25,0),('horses',-58,-1548,75),('river',-810,-2334,55),('summit',276,-2186,0),('shrine',-611,1501,0),('benches',-229,-1039,0),('court',115,-90,0),('forest',-1114,-2243,0),('barn',-844,810,0),('pond',-1074,-578,0)]
if not HOME: SECRET=[(f'{AREA}-{i}',*q[:3]) for i,q in HAND('SECRET',{}).items()]
# ground one can really ride to from the start: no water, walls or trunks in the way (1 m cells)
from scipy import ndimage as nd
from PIL import ImageDraw
W,H=int(B['x1']-B['x0']),int(B['z1']-B['z0']); k=np.round(surf[:H,:W,0]/40.); im=Image.new('L',(W,H)); dr=ImageDraw.Draw(im)
for a in col: dr.line([a[0]-B['x0'],a[1]-B['z0'],a[2]-B['x0'],a[3]-B['z0']],fill=1,width=2)
for x,z in tr: dr.point((x-B['x0'],z-B['z0']),fill=1)
free=(np.asarray(im)==0)&~((surf[:H,:W,2]>128)&(k<2)); free[:31]=free[-31:]=0; free[:,:31]=free[:,-31:]=0; lab,_=nd.label(free); st0=pos[snap(*START)]; ride=lab==lab[int(st0[1]-B['z0']),int(st0[0]-B['x0'])]; print('rideable share of the map',round(ride.mean(),2)); far=nd.distance_transform_edt(~ride)
gap=lambda x,z: far[min(H-1,max(0,int(z-B['z0']))),min(W-1,max(0,int(x-B['x0'])))]
SEG=np.array([(*pos[a],*pos[b]) for a in reach for b,_ in G[a]])
def road(x,z):
    a,d=SEG[:,:2],SEG[:,2:]-SEG[:,:2]; t=np.clip(((x-a[:,0])*d[:,0]+(z-a[:,1])*d[:,1])/np.maximum((d**2).sum(1),1e-6),0,1); return np.hypot(a[:,0]+d[:,0]*t-x,a[:,1]+d[:,1]*t-z).min()
def text(k,sec):
    """the other villages carry their own words: TEXT[name]=(sentence, shown name), SECRET[id]=(x,z,radius,name,sentence,clue)"""
    if sec: q=HAND('SECRET')[k[len(AREA)+1:]]; return dict(name=q[3],text=q[4],hint=q[5])
    t=HAND('TEXT',{}).get(k,()); return dict(kind=next((p['kind'] for p in M['places'] if p['name']==k),'place'),**({'text':t[0]} if t else {}),**({'name':t[1]} if len(t)>1 else {}))
places=[]
for id_,x,z,r,sec in [(p['name'],p['x'],p['z'],0,0) for p in M['places'] if HOME or inside(p['x'],p['z'],10)]+[(*s,1) for s in SECRET]:
    d=road(x,z); r=r or round(min(60,max(24,d+9))); places.append(dict(id=id_,x=x,z=z,r=r,**({'secret':1} if sec else {}),**({} if HOME else text(id_,sec))))
    if gap(x,z)>r-6: print('NOT REACHABLE',id_,round(gap(x,z)),r)
    if d>45: print('far from a street:',id_,round(d),'m, radius',r,', nearest rideable ground',round(gap(x,z)))

# named streets that have a decent length inside the playable area
st={}
for s in M['streets']:
    if s['n'] and (s['h'] or s['c']):
        for i in range(0,len(s['p'])-2,2):
            a,b=s['p'][i:i+2],s['p'][i+2:i+4]; mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if inside(*mid,35) and key(*a) in reach: st[s['n']]=st.get(s['n'],0)+math.dist(a,b)
streets=sorted(k for k,v in st.items() if v>=60); print('streets',len(streets),'left out',sorted(set(s['n'] for s in M['streets'] if s['n'])-set(streets)))
print('pigeons too far from rideable ground',[p for p in P if gap(*p)>5])
json.dump(dict(places=places,pigeons=[[round(v,1) for v in p] for p in P],rides=rides,streets=streets),open(D+'goals.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print('goals.json',os.path.getsize(D+'goals.json'))
index()

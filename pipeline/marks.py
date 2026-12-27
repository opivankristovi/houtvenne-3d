"""All road markings: slab joints, centre / edge / cycle-lane lines, crossings, give-way teeth and stop lines.
Used by nature.py, which supplies the draping helpers."""
import math, collections
import numpy as np
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
from common import *
WHITE=(.80,.80,.77); JOINT=(.16,.15,.135)
SECOND={'Provinciebaan','Varkensmarkt','Westmeerbeeksteenweg','Stationsstraat'}           # one main road: solid edge lines + double broken cycle-lane lines
CENTRE={'Begijnendijksesteenweg','Houtvensesteenweg','Strokapelstraat','Harmoniestraat'}   # broken centre line only
if not HOME: SECOND,CENTRE=set(HAND('SECOND')),set(HAND('CENTRE',None) or street_names(lambda d:d['highway'] in('secondary','tertiary')))
CARS=('residential','unclassified','tertiary','secondary','service','living_street')
def unit(g,t,h=.6):
    """point and direction of line g at distance t"""
    a,b=g.interpolate(max(0,t-h)),g.interpolate(min(g.length,t+h)); d=np.array((b.x-a.x,b.y-a.y)); return np.array(g.interpolate(t).coords[0][:2]),d/(math.hypot(*d) or 1)
def draw(strip_quad,tri,width,segs,name,conc,inside,osm,nodes,K):
    """strip_quad(a,b,w,tint,lift); tri(a,b,c,tint[,lift]) counter-clockwise; width(p,d) -> carriageway left and right of p (9 = no edge found)"""
    n=collections.Counter(); tags=lambda e:{t.get('k'):t.get('v') for t in e.findall('tag')}
    ways=[]
    for w in osm.iter('way'):
        d=tags(w)
        if 'highway' in d:
            r=[q.get('ref') for q in w.findall('nd') if q.get('ref') in nodes]
            if len(r)>1: ways.append((LineString([nodes[i] for i in r]),d,r))
    cars=[(g,d) for g,d,r in ways if d['highway'] in CARS]; ct=STRtree([g for g,_ in cars])
    def concrete(p,nm):                          # the OSM surface tag where there is one, else the hand list of concrete streets
        if nm in HAND('SLABS'): return True       # named by hand for this village
        P=Point(p); i=ct.nearest(P); s=cars[i][1].get('surface') if cars[i][0].distance(P)<7 else None
        return s.startswith('concrete') if s else nm in conc
    def at(p): return K[min(H-1,max(0,int((Y1-p[1])/RES))),min(W-1,max(0,int((p[0]-X0)/RES)))]
    main=[(g,name(p)) for g,p in segs if 'vaste' in p['LBLVERH'] and not p['LBLMORF'].startswith('wandel')]
    ends=collections.Counter(tuple(np.round(c[:2],1)) for g,_ in main for c in(g.coords[0],g.coords[-1]))
    jt=STRtree([Point(c) for c,k in ends.items() if k>2])
    def seam(a,b,w):                             # the long joint between two slabs: one quad per 2 m keeps the triangle count down
        d=b-a; v=np.array((-d[1],d[0]))/(math.hypot(*d) or 1)*w/2
        if inside(*a) and inside(*b): tri(a-v,b-v,b+v,JOINT,.022); tri(a-v,b+v,a+v,JOINT,.022)
    # ---- along the street
    for g,p in segs:
        nm=name(p)
        if 'vaste' not in p['LBLVERH'] or p['LBLMORF']=='aardeweg' or p['LBLMORF'].startswith('wandel'): continue
        for t in np.arange(1.5,g.length-1,1.0):
            q,d=unit(g,t,.5); nr=np.array((-d[1],d[0])); k=int(t)
            if not inside(*q,m=8): continue
            if concrete(q,nm):
                if k%5==0:
                    wl,wr=width(q,d)
                    if wl<7 and wr<7: strip_quad(q-nr*(wr-.1),q+nr*(wl-.1),.022,JOINT); n['joints']+=1
                if k%2==0 and k>4 and k<g.length-5: seam(q-d-nr*.12,q+d-nr*.12,.022)
            if nm not in SECOND|CENTRE or jt.geometries[jt.nearest(Point(q))].distance(Point(q))<9: continue
            if k%13==0 and t+3<g.length: strip_quad(q,q+d*2.5,.15,WHITE); n['centre dashes']+=1
            if nm in SECOND:
                for s in(1,-1):
                    half=next((w for w in np.arange(3.4,8,.25) if at(q+nr*w*s) not in(3,5)),8)-.3     # paved half width incl. the strip with the cycle lane
                    if half<3.6: continue
                    e=min(3.4,half-1.9) if half<5.3 else 3.4; x=q+nr*e*s; strip_quad(x-d*.4999,x+d*.4999,.16,WHITE); n['edge m']+=1
                    if half>=5.0 and t%2.5<1:
                        o=min(half,6.3)
                        for w in(o,o-1.1): x=q+nr*w*s; strip_quad(x-d*.4999,x+d*.4999,.13,WHITE); n['cycle-lane dashes']+=1
    # ---- crossings: zebra bars, or two rows of blocks where the crossing is for cyclists
    mt=STRtree([g for g,_ in main])
    for e in osm.iter('node'):
        c=tags(e)
        if c.get('highway')!='crossing' or e.get('id') not in nodes: continue
        p=nodes[e.get('id')]; mk=c.get('crossing:markings','zebra')
        if mk=='no' or not inside(*p,m=12): continue
        g=main[mt.nearest(Point(p))][0]
        if g.distance(Point(p))>4: continue
        q,d=unit(g,g.project(Point(p))); nr=np.array((-d[1],d[0])); wl,wr=[min(w,4.5) for w in width(q,d)]
        for t in np.arange(-wr+.45,wl-.3,1.0):
            x=q+nr*t
            if mk=='zebra': strip_quad(x-d*1.6,x+d*1.6,.5,WHITE,.018)
            else:
                for s in(-.95,.95): strip_quad(x+d*(s-.25),x+d*(s+.25),.5,WHITE,.018)
        n['zebras' if mk=='zebra' else 'cycle crossings']+=1
    # ---- give way / stop: at the last point before the carriageway that is crossed
    cr={e.get('id') for e in osm.iter('node') if tags(e).get('highway')=='crossing'}
    on=collections.defaultdict(list)
    for g,d,r in ways:
        for i in r: on[i].append((g,d,r))
    for e in osm.iter('node'):
        c=tags(e); i=e.get('id'); kind=c.get('highway')
        if kind not in('give_way','stop') or i not in on or not inside(*nodes[i],m=12): continue
        g,wd,r=next((q for q in on[i] if q[1]['highway'] in CARS),on[i][0]); car=wd['highway'] in CARS
        t=g.project(Point(nodes[i])); sense=c.get('direction'); fwd=sense=='forward' if sense in('forward','backward') else g.length-t<t
        s=1 if fwd else -1; line=t
        other=lambda j:next((q for q in on[j] if q[0] is not g and q[1]['highway'] in CARS and q[1].get('name',0)!=wd.get('name',1)),None)
        ahead=sorted(((g.project(Point(nodes[j]))-t)*s,j) for j in r)
        ahead=[(u,j) for u,j in ahead if .5<u<20 and other(j)]
        if car and ahead:
            dist,j=ahead[0]; og,od,_=other(j); u=og.project(Point(nodes[j])); own=unit(g,t+s*dist,2)[1]; half=[]; sin=1
            for v in(u-9,u+9):                                                  # half width of the crossed road, clear of the junction flare
                if not 0<v<og.length: continue
                q,d=unit(og,v); wl,wr=width(q,d)
                if wl<8 and wr<8: half.append((wl+wr)/2); sin=abs(own[0]*d[1]-own[1]*d[0])
            h=min(half) if half else 3.0
            if od.get('name') in SECOND: h=max(h,5.2)                           # its cycle lane is crossed too
            new=t+s*(dist-h/max(sin,.6)-.6)
            if -4<(new-t)*s<10: line=new; n['moved to the junction']+=1
        for j in r:                                                             # never on top of or past a crossing on this road: stop short of it
            if j in cr:
                u=g.project(Point(nodes[j]))
                if -5<(u-t)*s<(line-t)*s+2.6: line=u-s*2.6
        q,d=unit(g,line,1); d=d*s; rt=np.array((d[1],-d[0]))                   # travel direction and right-hand side
        if car:
            wl,wr=width(*unit(g,line-s*2.5,1))                                    # widths a little back from the flare
            if wl<6 and wr<6: q=q+rt*(wr-wl)/2*s; half=(wl+wr)/2                  # recentre on the surveyed carriageway
            else: half=min(wl,wr,3.0)
        else: half=1.0
        lo=-half+.15 if wd.get('oneway')=='yes' else .15
        if kind=='stop': strip_quad(q+rt*lo,q+rt*(half-.15),.5,WHITE,.018); n['stop lines']+=1; continue
        for w in np.arange(lo+.25,half-.2,.75):
            x=q+rt*w; tri(x-rt*.25+d*.3,x-d*.3,x+rt*.25+d*.3,WHITE); n['teeth']+=1
        n['give-way rows']+=1
    print('markings',dict(n))

"""What each building is: general type from map tags and land use, plus facts checked by eye for the village centre.
Types: house, apt, shop, school, civic, chapel (always with real windows); hall, barn, shed, cabin, greenhouse."""
import math
import xml.etree.ElementTree as ET
from common import *
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree
BRICK_R,BRICK_O,BRICK_B,BRICK_D,PLASTER,CONCRETE,WOOD,TILE,SLATE,GRAVEL,METAL,PAINT=range(12)
WHITE_BRICK=(BRICK_B,(1.0,.97,.90)); MULTI=(BRICK_B,(.80,.66,.58)); GREY=(.30,.32,.33); WH=(.86,.86,.84); DK=(.045,.05,.055)
RED=dict(fac=BRICK_R); BROWN=dict(fac=BRICK_B)
NEWRED=dict(fac=BRICK_R,mod=1,frame=DK,tall=1,typ='apt'); NEWWHITE=dict(fac=WHITE_BRICK[0],tint=WHITE_BRICK[1],mod=1,frame=(.16,.16,.16),tall=1,typ='apt',flat=6.7)
# Roof sections measured in the height data: frame (origin, direction s; t = left of it), box (s0,s1,t0,t1), roof.
# (the south wing of 4118645 got its pitched roof after the scan: taken from the aerial photo)
# roof = ('flat',h) | ('s'|'t', (pos,height), ... ) profile across that axis | ('hip', t-profile, s-profile); 'rest' = flat height of what is left
SCH=((-81.41,-96.56),(-.7177,-.6964)); HALL=((-102.16,-79.85),(.7468,.6651)); CORNER=((11.46,-26.58),(-.8700,-.4930)); ORANGE=(14.39,-103.27)
# keyed by the building's own id in the Flemish register (OIDN)
OV={
 # primary school: street wing = two storeys, then one storey with a steep roof, then a flat-roofed part. s,t in metres along/behind the street front
 7451933:dict(typ='school',fac=BRICK_R,frame=GREY,mod=0,face=(-.696,.718),slate=1,
    wing=((-81.41,-96.56),(-.7177,-.6964),8.25,[(-1,11.5,7.1,11.8),(11.5,27.8,5.0,9.2),(27.8,45,4.35,None)]),
    secs=[(SCH,(-20,30,8.25,23.5),('flat',7.65)),(SCH,(-20,30,23.5,60),('flat',4.8))]),
 7451937:dict(typ='school',fac=BRICK_R,frame=GREY,mod=0), 318556:dict(typ='school',fac=BRICK_R,frame=GREY,mod=0),
 4118531:dict(typ='civic',secs=[(HALL,(-2,40,-2,6.4),('t',(0,3.75),(6.4,4.35))),(HALL,(7.2,40,6.4,24.7),('t',(6.4,5.6),(16.2,6.55),(24.7,5.7))),(HALL,(-2,7.2,6.4,24.7),('s',(2.2,3.85),(7.2,4.4)))],rest=3.95,fac=BRICK_R,frame=WH,mod=0,face=(.72,-.69)),
 7805682:dict(fac=BRICK_B,frame=DK,typ='house'),
 4118748:dict(typ='apt',fac=BRICK_B,frame=WH,mod=0,gable=(5.6,10.4)), 4118747:dict(typ='shop',hip=(5.6,8.4),fac=BRICK_R,frame=WH,fascia=(.03,.09,.42)),
 7743407:dict(NEWRED,gable=(5.9,9.4)),6013079:dict(NEWRED,gable=(5.9,9.6)),5250589:dict(NEWRED,secs=[(((63.53,42.81),(.3602,-.9329)),(4.2,30,-3,30),('s',(4.2,5.9),(11.2,10.7),(17,6.1)))],rest=3.2),4118704:dict(fac=PLASTER,typ='apt',mod=0),5250830:dict(fac=BRICK_B,typ='apt'),
 7036718:NEWWHITE,7036719:NEWWHITE,7036717:NEWWHITE,6013132:NEWWHITE,
 4118654:dict(typ='apt',fac=BRICK_B,frame=DK,mod=0), 4118655:dict(typ='shop',secs=[(CORNER,(-30,20,-3,8.4),('t',(0,5.5),(4.3,7.6),(8.4,4.0)))],rest=3.5,fac=BRICK_R,frame=WH,mod=0,shut=1,fascia=(.12,.09,.07)), 4118656:dict(typ='shop',secs=[(CORNER,(-3,20,-3,9.6),('t',(0,6.3),(5,10.4),(9.6,7.1))),(CORNER,(2.45,20,9.6,40),('s',(2.45,3.4),(7.4,6.85),(12.2,3.5)))],rest=2.4,fac=BRICK_R,frame=WH,mod=0,bands=1),
 4118779:dict(gable=(5.5,9.4),fac=BRICK_B,frame=WH,mod=0,typ='house'),4118786:dict(fac=BRICK_B,frame=DK,mod=0),4118639:dict(fac=BRICK_R,frame=WH,mod=0,shut=1),
 4118640:dict(typ='shop',secs=[(((-63.42,-81.75),(.7742,-.6329)),(-3,9.2,4.2,30),('hip',((4.2,5.5),(8.9,8.9),(14,5.9)),((.8,5.6),(4.9,8.9),(9.2,5.3))))],rest=3.0,fac=BRICK_R,frame=(.03,.07,.35),mod=0,shut=1,fascia=(.02,.04,.20)), 6012958:dict(fac=BRICK_B,frame=WH,mod=0,typ='apt'),4118742:dict(fac=BRICK_B,frame=WH,mod=0),
 **{k:dict(fac=MULTI[0],tint=MULTI[1],frame=WH,mod=0,typ='apt') for k in(4118616,4118913)}, 6546694:dict(fac=MULTI[0],tint=MULTI[1],frame=WH,mod=0,typ='apt',gable=(5.7,10.4)), 4118614:dict(fac=MULTI[0],tint=MULTI[1],frame=WH),
 4118523:dict(fac=BRICK_R,frame=(.16,.07,.05),mod=0),4118524:dict(fac=BRICK_R,frame=(.16,.07,.05),mod=0),4118520:dict(fac=WHITE_BRICK[0],tint=WHITE_BRICK[1],frame=WH,mod=0,shut=1),4118521:dict(fac=BRICK_B,tint=(.72,.66,.56),frame=(.2,.1,.05),mod=0),
 4118681:RED, 4118673:dict(typ='shop',fac=BRICK_R,frame=WH,mod=0,shut=1,fascia=(.25,.03,.03)), 7434210:dict(secs=[(((-6.65,52.40),(-.9998,-.0175)),(-3,9.45,-3,30),('s',(0,6.2),(4.8,9.9),(9.45,6.2)))],rest=3.2,fac=MULTI[0],tint=MULTI[1],frame=DK,mod=1,typ='apt'), 4118671:dict(fac=BRICK_B,frame=WH,mod=0),
 6012980:dict(fac=PLASTER,frame=DK),6013129:BROWN,4118645:dict(fac=BRICK_B,frame=WH,mod=0,typ='apt',secs=[((ORANGE,(.6992,.7149)),(0,40,-5,30),('t',(0,4.5),(4,6.9),(9.7,3.2))),((ORANGE,(.5774,.8164)),(-40,3,-5,30),('t',(0,4.5),(4,6.9),(9.7,3.2)))]),4118780:BROWN,4118684:BROWN,
 6653060:dict(typ='shop',fac=BRICK_D,frame=DK,mod=1,flat=3.2,fascia=(.05,.05,.05)), 4118660:dict(typ='shop',fac=PLASTER,tint=(.88,.87,.84),frame=WH,mod=0,shut=1,awning=(.10,.10,.10),fascia=(.75,.74,.70)),
 2251641:dict(typ='chapel',fac=PLASTER,tint=(.93,.92,.89),frame=(.12,.12,.12),mod=0,face=(.93,.36),slate=1),
}
SHOP={'pub','restaurant','fast_food','cafe','pharmacy','doctors','bank'}
def classify(F):
    """F: list of (polygon, main?, oidn, kind) -> {oidn: type}"""
    o=ET.parse(R+'osm.xml').getroot(); nd={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in o.iter('node')}
    import pickle; _,nodes=pickle.load(open(W_+'osm.pkl','rb'))
    g=[f[0] for f in F]; t=STRtree(g); T={}; rank={'hall':1,'barn':1,'apt':2,'shop':3,'civic':3,'chapel':4,'school':4}
    zone={'industrial':'hall','commercial':'hall','farmyard':'barn'}
    GH=set()
    def put(i,k):
        if rank[k]>rank.get(T.get(i),0): T[i]=k
    for w in list(o.iter('way'))+list(o.iter('node')):
        d={q.get('k'):q.get('v') for q in w.findall('tag')}
        if not d: continue
        a,b,s=d.get('amenity'),d.get('building'),d.get('shop')
        if b=='greenhouse' and w.tag=='way':
            c=[nodes[q.get('ref')] for q in w.findall('nd') if q.get('ref') in nodes]
            if len(c)>3:
                P=Polygon(c).buffer(0); GH.update(F[int(i)][2] for i in t.query(P) if g[int(i)].intersection(P).area>.4*g[int(i)].area)
        k='school' if a=='school' or b in('school','kindergarten') else 'chapel' if b=='chapel' else 'apt' if b=='apartments' else 'shop' if a in SHOP or s else 'civic' if a in('community_centre','townhall') or b in('civic','public') or d.get('leisure')=='sports_centre' else None
        z=zone.get(d.get('landuse')) or {'industrial':'hall','warehouse':'hall','farm_auxiliary':'barn'}.get(b)
        if not k and not z: continue
        if w.tag=='way':
            c=[nodes[q.get('ref')] for q in w.findall('nd') if q.get('ref') in nodes]
            if len(c)<4: continue
            P=Polygon(c).buffer(0)
        elif w.get('id') in nodes: P=Point(nodes[w.get('id')])
        else: continue
        for i in t.query(P):
            i=int(i)
            if not(g[i].contains(P) if w.tag=='node' else g[i].intersection(P).area>.4*g[i].area): continue
            A,main=g[i].area,F[i][1]
            if k:
                if k=='shop' and A>900: put(i,'hall')
                elif main or A>70: put(i,k)
            elif z=='hall' and (A>200 or b in('industrial','warehouse')): put(i,'hall')
            elif z=='barn' and ((not main and A>90) or A>850 or b): put(i,'barn')
    out={}
    for i,(p,main,oidn,_) in enumerate(F):
        k=T.get(i)
        if not k: k=('house' if p.area<900 else 'barn') if main else ('barn' if p.area>200 else 'shed')
        if oidn in GH: k='greenhouse'
        elif k=='house' and p.area<30: k='cabin'                    # transformer huts and the like
        out[oidn]=OV.get(oidn,{}).get('typ',k)
    return out

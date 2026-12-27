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
CLUB=((208.01,228.44),(.2646,-.9644)); STEKKE=((-678.42,262.98),(.9999,-.0169)); PAL=((-1524.11,2173.04),(-.8353,.5498)); STROOI=((-1190.69,-627.45),(-.9261,-.3774)); KOUW=((-382.99,1271.89),(-.9743,-.2251)); KOUW2=((-382.36,1251.69),(-.9525,-.3045))
ORANGE_T=(TILE,(.27,.105,.060)); BROWN_T=(TILE,(.17,.082,.052)); DARK_T=(TILE,(.060,.060,.062)); SLATES=(SLATE,(.085,.088,.095)); DARK_M=(METAL,(.105,.112,.122)); GREY_M=(METAL,(.25,.25,.24)); RED_M=(METAL,(.27,.072,.060)); PINK_M=(METAL,(.27,.20,.18))
# keyed by the building's own id in the Flemish register (OIDN)
OV={
 # primary school: street wing = two storeys, then one storey with a steep roof, then a flat-roofed part. s,t in metres along/behind the street front
 7451933:dict(typ='school',fac=BRICK_R,frame=GREY,mod=0,face=(-.696,.718),slate=1,
    wing=((-81.41,-96.56),(-.7177,-.6964),8.25,[(-1,11.5,7.1,11.8),(11.5,27.8,5.0,9.2),(27.8,45,4.35,None)]),
    secs=[(SCH,(-20,30,8.25,23.5),('flat',7.65)),(SCH,(-20,30,23.5,60),('flat',4.8))]),
 7451937:dict(typ='school',fac=BRICK_R,frame=GREY,mod=0), 318556:dict(typ='school',fac=BRICK_R,frame=GREY,mod=0),
 4118531:dict(typ='civic',secs=[(HALL,(-2,40,-2,6.4),('t',(0,3.75),(6.4,4.35))),(HALL,(7.2,40,6.4,24.7),('t',(6.4,5.6),(16.2,6.55),(24.7,5.7))),(HALL,(-2,7.2,6.4,24.7),('s',(2.2,3.85),(7.2,4.4)))],rest=3.95,fac=BRICK_R,frame=WH,mod=0,face=(.72,-.69)),
 7805682:dict(fac=BRICK_B,frame=DK,typ='house'), 5282091:dict(typ='hall',fac=PLASTER,tint=(.62,.61,.57),frame=DK,mod=1),
 4118748:dict(typ='apt',fac=BRICK_B,frame=WH,mod=0,gable=(5.6,10.4)), 4118747:dict(typ='shop',hip=(5.6,8.4),fac=BRICK_R,frame=WH,fascia=(.03,.09,.42)),
 7743407:dict(NEWRED,gable=(5.9,9.4)),6013079:dict(NEWRED,gable=(5.9,9.6)),5250589:dict(NEWRED,secs=[(((63.53,42.81),(.3602,-.9329)),(4.2,30,-3,30),('s',(4.2,5.9),(11.2,10.7),(17,6.1)))],rest=3.2),4118704:dict(fac=PLASTER,typ='apt',mod=0),5250830:dict(fac=BRICK_B,typ='apt'),
 7036718:NEWWHITE,7036719:NEWWHITE,7036717:NEWWHITE,6013132:NEWWHITE,
 4118654:dict(typ='apt',fac=BRICK_B,frame=DK,mod=0), 4118655:dict(typ='shop',secs=[(CORNER,(-30,20,-3,8.4),('t',(0,5.5),(4.3,7.6),(8.4,4.0)))],rest=3.5,fac=BRICK_R,frame=WH,mod=0,shut=1,fascia=(.12,.09,.07)), 4118656:dict(typ='shop',secs=[(CORNER,(-3,20,-3,9.6),('t',(0,6.3),(5,10.4),(9.6,7.1))),(CORNER,(2.45,20,9.6,40),('s',(2.45,3.4),(7.4,6.85),(12.2,3.5)))],rest=2.4,fac=BRICK_R,frame=WH,mod=0,bands=1),
 4118779:dict(gable=(5.5,9.4),fac=BRICK_B,frame=WH,mod=0,typ='house'),4118786:dict(fac=BRICK_B,frame=DK,mod=0),4118639:dict(fac=BRICK_R,frame=WH,mod=0,shut=1),
 4118640:dict(typ='shop',secs=[(((-63.42,-81.75),(.7742,-.6329)),(-3,9.2,4.2,30),('hip',((4.2,5.5),(8.9,8.9),(14,5.9)),((.8,5.6),(4.9,8.9),(9.2,5.3))))],rest=3.0,fac=BRICK_R,frame=(.03,.07,.35),mod=0,shut=1,fascia=(.02,.04,.20)), 6012958:dict(fac=BRICK_B,frame=WH,mod=0,typ='apt'),4118742:dict(fac=BRICK_B,frame=WH,mod=0),
 **{k:dict(fac=MULTI[0],tint=MULTI[1],frame=WH,mod=0,typ='apt') for k in(4118616,4118913)}, 6546694:dict(fac=MULTI[0],tint=MULTI[1],frame=WH,mod=0,typ='apt',gable=(5.7,10.4)), 4118614:dict(fac=MULTI[0],tint=MULTI[1],frame=WH),
 4118523:dict(fac=BRICK_R,frame=(.16,.07,.05),mod=0),4118524:dict(fac=BRICK_R,frame=(.16,.07,.05),mod=0),4118520:dict(fac=WHITE_BRICK[0],tint=WHITE_BRICK[1],frame=WH,mod=0,shut=1),4118521:dict(fac=BRICK_B,tint=(.72,.66,.56),frame=(.2,.1,.05),mod=0),
 4118681:RED, 4118673:dict(typ='shop',fac=BRICK_R,frame=WH,mod=0,shut=1,fascia=(.25,.03,.03)), 7434210:dict(secs=[(((-6.65,52.40),(-.9998,-.0175)),(-3,9.45,-3,30),('s',(0,6.2),(4.8,9.9),(9.45,6.2)))],rest=3.2,fac=MULTI[0],tint=MULTI[1],frame=DK,mod=1,typ='apt'), 4118671:dict(fac=BRICK_B,frame=WH,mod=0),
 6013129:BROWN,4118645:dict(fac=BRICK_B,frame=WH,mod=0,typ='apt',secs=[((ORANGE,(.6992,.7149)),(0,40,-5,30),('t',(0,4.5),(4,6.9),(9.7,3.2))),((ORANGE,(.5774,.8164)),(-40,3,-5,30),('t',(0,4.5),(4,6.9),(9.7,3.2)))]),4118780:BROWN,4118684:BROWN,
 6653060:dict(typ='shop',fac=BRICK_D,frame=DK,mod=1,flat=3.2,fascia=(.05,.05,.05)), 4118660:dict(typ='shop',fac=PLASTER,tint=(.88,.87,.84),frame=WH,mod=0,shut=1,awning=(.10,.10,.10),fascia=(.75,.74,.70)),
 # football club: canteen between two lower wings, flat strip along the artificial pitch (the rest is in landmarks.py)
 6199685:dict(typ='civic',fac=BRICK_B,tint=(.62,.50,.43),frame=WH,mod=0,face=(.9644,.2646),plain=1,roof=(TILE,(.115,.108,.102)),rest=3.0,
    secs=[(CLUB,(-1,34.5,3.5,15),('t',(3.5,3.15),(8.9,4.4),(14.3,3.0)),dict(front=1)),(CLUB,(34.5,54.5,3.5,15),('t',(3.5,3.5),(8.9,4.95),(14.3,3.4)),dict(front=1)),(CLUB,(54.5,62,3.5,15),('t',(3.5,3.2),(8.9,4.45),(14.3,3.0)))]),
 # farms
 4117556:dict(typ='barn',fac=BRICK_R,tint=(.62,.55,.50),frame=WH,mod=0,plain=1,roof=PINK_M,rest=2.6,secs=[(STEKKE,(-1,6.2,-1,22),('s',(0,4.1),(6.2,5.1)),dict(roof=(METAL,(.42,.43,.43)))),(STEKKE,(6.2,55.35,-1,22),('t',(0,5.0),(10.6,7.6),(21.1,5.0))),
    (STEKKE,(55.35,88,7.1,16.2),('t',(7.2,2.75),(11.65,5.6),(16.1,2.75)),dict(typ='house',fac=BRICK_B,tint=(.66,.54,.46),roof=DARK_T,blank=(1,0)))]),
 4118829:dict(fac=BRICK_B,tint=(.64,.52,.46),frame=WH,mod=0,shut=1,roof=DARK_T,plain=1),
 4117832:dict(fac=BRICK_R,tint=(.66,.52,.45),frame=WH,mod=0,roof=ORANGE_T,plain=1,secs=[(KOUW,(32.4,49,-1,10.15),('t',(0,4.7),(5,8.3),(10.1,4.7)),dict(typ='barn')),(KOUW,(41.2,49,10.15,25),('s',(41.6,2.6),(44.4,4.4),(47.3,2.6)),dict(typ='barn',blank=(-.974,-.225)))]),
 4117833:dict(fac=BRICK_R,tint=(.72,.56,.48),frame=WH,mod=0,roof=SLATES,plain=1,secs=[(KOUW2,(28.4,41,-1,10.5),('hip',((0,6.6),(4.9,9.9),(9.7,6.6)),((28.4,6.6),(33,9.9),(39.7,6.6)))),(KOUW2,(11.2,28.4,-1,10.5),('t',(0,4.9),(4.6,8.0),(9.3,4.9)))]),
 5602707:dict(typ='barn',fac=METAL,tint=(.52,.56,.62),mod=0,plain=1,roof=DARK_M,secs=[(((-630.65,-805.07),(.630,.777)),(-1.5,17.5,-12.6,1.2),('t',(-12.1,4.0),(-5.5,7.4),(1.2,4.0)))]),
 5602954:dict(typ='house',fac=BRICK_R,tint=(.60,.44,.36),frame=WH,mod=0,plain=1,roof=ORANGE_T,face=(.82,-.57)),
 5602933:dict(typ='shop',fac=PLASTER,tint=(.86,.86,.84),frame=WH,mod=0,plain=1,roof=DARK_M,face=(.82,-.57),fascia=(.80,.80,.78)),
 4118842:dict(typ='barn',fac=CONCRETE,roof=DARK_M), 6545979:dict(typ='barn',fac=METAL,tint=(.45,.47,.48),roof=GREY_M), 4118841:dict(fac=PLASTER,tint=(.88,.88,.86),frame=DK,mod=1),
 6012022:dict(typ='barn',fac=METAL,tint=(.30,.32,.33),roof=DARK_M,solar=(.62,-.78),secs=[(((-796.50,-804.28),(.7791,.6269)),(-1,25,-1,15.2),('t',(0,4.0),(7.1,6.4),(14.2,4.0)))]), 4117907:dict(typ='barn',roof=GREY_M),6545983:dict(typ='barn',roof=ORANGE_T,fac=BRICK_R),
 6546679:dict(typ='barn',fac=CONCRETE,roof=DARK_M,solar=(-.27,-.96)),4118878:dict(typ='barn',fac=CONCRETE,roof=GREY_M),4118879:dict(typ='barn',fac=CONCRETE,roof=DARK_M,solar=(.96,-.28)),5602910:dict(typ='barn',fac=BRICK_R,roof=(METAL,(.20,.125,.10))),
 2781766:dict(typ='house',fac=BRICK_B,tint=(.70,.58,.48),frame=WH,mod=0,plain=1,roof=ORANGE_T,rest=2.9,secs=[(STROOI,(19.5,37.2,-1,21),('t',(2.2,2.7),(13.5,7.2),(20.2,4.7)),dict(typ='barn',fac=METAL,tint=(.46,.44,.46),roof=RED_M)),(STROOI,(37.2,45,-1,21),('s',(37.2,3.8),(44,2.8)),dict(typ='barn',fac=METAL,tint=(.46,.44,.46),roof=RED_M)),
    (STROOI,(-1,19.5,5,17),('t',(5.5,2.7),(12.4,6.4),(16.8,3.8)))]), 765776:dict(roof=DARK_M),
 4117673:dict(typ='house',fac=BRICK_B,tint=(.74,.60,.48),frame=WH,mod=0,shut=1,plain=1,roof=BROWN_T,doorc=(.20,.03,.035)),
 6408034:dict(typ='house',fac=BRICK_R,tint=(.52,.45,.41),frame=(.30,.022,.045),mod=0,plain=1,roof=BROWN_T,rest=3.05,secs=[(PAL,(-1,20.95,9.2,20.5),('t',(9.2,3.9),(14.6,9.2),(20.5,3.7)),dict(typ='barn',blank=(.8353,-.5498))),(PAL,(-1,20.95,-1,9.2),('flat',3.35)),(PAL,(20.95,27,-1,24.5),('flat',3.6))]),
 3636087:dict(typ='barn',fac=BRICK_R,tint=(.52,.45,.41),roof=BROWN_T), 3636112:dict(fac=BRICK_R,tint=(.52,.45,.41),frame=WH,mod=0,plain=1,roof=ORANGE_T),
 4117603:dict(typ='house',fac=BRICK_R,tint=(.60,.50,.45),frame=WH,mod=0,roof=ORANGE_T,solar=(-.5,-.87)), 2251875:dict(typ='house',fac=BRICK_R,tint=(.52,.45,.41),frame=WH,mod=0,shut=0,plain=1,roof=ORANGE_T),
 # businesses that look like a house or a plain hall (the others are in landmarks.py)
 4118720:dict(fac=BRICK_B,tint=(.50,.34,.29),frame=WH,mod=0,shut=1,plain=1,roof=SLATES), 7805681:dict(typ='house',fac=PLASTER,tint=(.86,.86,.84),frame=DK,mod=1,flat=6.1),
 4117847:dict(typ='house',fac=BRICK_R,tint=(.60,.40,.32),frame=WH,mod=0,plain=1,roof=DARK_T), 6408234:dict(typ='hall',fac=PLASTER,tint=(.86,.86,.84),mod=1,frame=DK),
 2251641:dict(typ='chapel',fac=PLASTER,tint=(.93,.92,.89),frame=(.12,.12,.12),mod=0,face=(.93,.36),slate=1),
}
from houses import HOUSES
OV={**OV,**HOUSES}
if not HOME: OV,CLEAR,GROWN=dict(HAND('OV',{})),[],[]
# hedges and trees read from the old height scan that would stand in a gateway, a new building or in front of a landmark: (x, z, radius)
CLEAR=[(238.5,-141,6),(238,-150,5),(236.5,-159,5),(210,-243,8),(215,-238,8),(-41,-381.5,5),(-1527,-2157,8),(-1522,-2152,6),(-202,302,5),(-197,299,4),(292,-1902,4),
 # open field and new plots along Vennekensstraat: felled since the scan
 (1,-245,3),(20,-255,3),(21,-248,3),(26,-265,3),(32,-260,3),(33,-255,3),(36,-240,3),(36,-234,3),(36,-224,3),(41,-208,3),(40,-200,3),(17,-276,3),(24,-278,3),(23,-283,3),(17,-288,3),(15,-286,3),(12,-292,3),(6,-298,3),(1,-303,3),(8,-311,3),(17,-313,3),(17,-308,3),(19,-302,3),(22,-309,3),(23,-297,3),(25,-293,3)]
# trees grown since the scan, read from the aerial photo: x, z, height, crown radius, kind
GROWN=[(54,-150,8.5,4,0),(56,-136,9,4.5,0),(60,-124,9,4,0),(57,-114,9.5,4.5,3)]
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
        k='school' if a=='school' or b in('school','kindergarten') else 'chapel' if b=='chapel' or not HOME and (b=='church' or a=='place_of_worship') else 'apt' if b=='apartments' else 'shop' if a in SHOP or s else 'civic' if a in('community_centre','townhall') or b in('civic','public') or d.get('leisure')=='sports_centre' else None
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

"""Planted beds between the red cycle track and the carriageway, read from the aerial photo (used by faces.py)."""
import numpy as np
from common import *
from scipy import ndimage as nd
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree
def find(reds,roads,lines):
    """dark, narrow, straight patches in a red strip, parallel to the street and against the carriageway -> list of rectangles"""
    o=np.load(W_+'ortho.npy',mmap_mode='r'); rt=STRtree(roads); lt=STRtree(lines); out=[]
    for f in reds:
        x0,y0,x1,y1=f.bounds; a,b=int((x0-X0)/RES)-4,int((Y1-y1)/RES)-4; w,h=int((x1-x0)/RES)+10,int((y1-y0)/RES)+10; a,b=max(0,a),max(0,b); w,h=min(w,o.shape[1]-a),min(h,o.shape[0]-b); q=np.asarray(o[b:b+h,a:a+w]).astype(np.float32)
        im=Image.new('L',(w,h),0); ImageDraw.Draw(im).polygon([((x-X0)/RES-a,(Y1-y)/RES-b) for x,y in f.exterior.coords],fill=1); m=np.asarray(im)>0
        r=(q[...,0]-(q[...,1]+q[...,2])/2)/(q.sum(2)+1); l=q.mean(2); red=m&(r>.035)&(l>95)
        if red.sum()<40: continue
        lab,_=nd.label(m&(l<.66*np.median(l[red]))&(r>-.13))
        for k,sl in enumerate(nd.find_objects(lab),1):
            j,i=np.nonzero(lab[sl]==k); A=len(j)*RES*RES
            if not 3<=A<=45: continue
            p=np.c_[X0+(a+sl[1].start+i+.5)*RES,Y1-(b+sl[0].start+j+.5)*RES]; c=p.mean(0); v=np.linalg.svd(p-c,full_matrices=False)[2]; s0,s1=np.percentile((p-c)@v[0],(1,99)); u0,u1=np.percentile((p-c)@v[1],(4,96)); L=s1-s0+.5; W=A/L
            if not 4<=L<=30 or not .7<W<2.3 or u1-u0>W*1.7: continue
            c=c+v[0]*(s0+s1)/2+v[1]*(u0+u1)/2; P=Point(c); g=lines[lt.nearest(P)]; t=g.project(P); A1,A2=g.interpolate(max(0,t-3)),g.interpolate(t+3); d=np.array((A2.x-A1.x,A2.y-A1.y)); d/=np.hypot(*d) or 1
            if abs(d@v[0])<.985 or roads[rt.nearest(P)].distance(P)>W/2+.9: continue
            e,z=v[0]*L/2,v[1]*W/2; out.append(Polygon([c-e-z,c+e-z,c+e+z,c-e+z]))
    return out

"""Build one village from start to finish: python build.py [id] [first step]   (ids: common.AREAS, default houtvenne)"""
import os, subprocess, sys, time
from common import AREAS
S=['fetch','faces first','ground first','buildings classify','faces','ground','yards','tiles','textures','buildings','nature','life','goals']
a=next((q for q in sys.argv[1:] if q in AREAS),'houtvenne'); first=next((q for q in sys.argv[1:] if q in S),S[0]); here=os.path.dirname(os.path.abspath(__file__))
for s in S[S.index(first):]:
    t=time.time(); print('==',a,s,flush=True); f,*o=s.split(); o={'faces first':[],'ground first':['height']}.get(s,o)
    subprocess.run([sys.executable,'-B',os.path.join(here,f+'.py'),*o],check=True,env={**os.environ,'AREA':a,'PYTHONIOENCODING':'utf8'}); print(f'   {time.time()-t:.0f} s',flush=True)
for k,b in AREAS.items():      # the villages built before run on into this one, and this one into the later ones that are there already
    r,q=AREAS[a]['rect'],b['rect']
    if (k==a or list(AREAS).index(k)<list(AREAS).index(a)) and r[0]<q[2] and r[2]>q[0] and r[1]<q[3] and r[3]>q[1]: print('== join',k,flush=True); subprocess.run([sys.executable,'-B',os.path.join(here,'join.py')],check=True,env={**os.environ,'AREA':k,'PYTHONIOENCODING':'utf8'})

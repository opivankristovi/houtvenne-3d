"""Build one village from start to finish: python build.py [id] [first step]   (ids: common.AREAS, default houtvenne)"""
import os, subprocess, sys, time
from common import AREAS
S=['fetch','faces first','ground first','buildings classify','faces','ground','yards','tiles','textures','buildings','nature','life','goals']
a=next((q for q in sys.argv[1:] if q in AREAS),'houtvenne'); first=next((q for q in sys.argv[1:] if q in S),S[0]); here=os.path.dirname(os.path.abspath(__file__))
for s in S[S.index(first):]:
    t=time.time(); print('==',a,s,flush=True); f,*o=s.split(); o={'faces first':[],'ground first':['height']}.get(s,o)
    subprocess.run([sys.executable,'-B',os.path.join(here,f+'.py'),*o],check=True,env={**os.environ,'AREA':a,'PYTHONIOENCODING':'utf8'}); print(f'   {time.time()-t:.0f} s',flush=True)

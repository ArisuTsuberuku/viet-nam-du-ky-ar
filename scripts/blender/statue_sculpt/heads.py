from paths import HI, OUT, REPO, WORK
import figs,vnkit,json,numpy as np
from vnhuman import Human
R={}; cur=[None]
class Stop(Exception): pass
op=Human.pose
def sim(h,pose,*a,**k): X=op(h,pose); cur[0]=h; raise Stop
figs.simulate=sim
import inspect
sc={}
for n,f in figs.FIG.items():
    try: f()
    except Stop: h=cur[0]; R[n]=(h.bone_pt('head',.45)).tolist()
json.dump(R,open(HI/'heads.json','w')); print(R)

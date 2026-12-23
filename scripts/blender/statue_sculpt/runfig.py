from paths import HI, OUT, REPO, WORK
import sys,traceback
from figs import *
for n in sys.argv[1:]:
    try:
        clear(); g=mat('g',(.72,.70,.65)); parts=FIG[n](); V,T=fuse(parts,vox=.003 if 'child' not in n else .0026); kw={}
        if HL[0]: h,sc=HL[0]; kw={'gR':grip_center(h,'.R')[0]*sc,'gL':grip_center(h,'.L')[0]*sc,'pel':h.bone_pt('spine05')*sc}; HL[0]=None
        np.savez(HI/f'{n}.npz',**kw,V=V.astype(np.float32),T=T.astype(np.int32))
        o=bigmesh('hi',V,T); o.data.materials.append(g); s=max(V[:,2].max()-V[:,2].min(),V[:,0].max()-V[:,0].min())
        import rview; import shutil
        c=(V.min(0)+V.max(0))/2
        render(f'{WORK}/f_{n}.jpg',tuple(c),s*1.08,res=400,samples=6)
        print('OK',n,flush=True)
    except Exception: print('ERR',n); traceback.print_exc()

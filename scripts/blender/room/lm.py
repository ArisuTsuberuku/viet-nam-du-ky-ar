import os
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import numpy as np,json,sys
from scipy import ndimage as nd
from PIL import Image
import pyoidn
D=REPO+'/public/assets/materials/'; meta={}
for k in sys.argv[1:]:
    a=np.load(f'{WORK}/lm_{k}.npy')[::-1].copy()   # goc tren trai
    m=a.max(-1)>1e-6
    idx=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); a=a[idx[0],idx[1]]
    a=np.minimum(a,np.percentile(a,99.93)*1.0)
    try:
        dv=pyoidn.Device(); dv.commit(); f=pyoidn.Filter(dv,pyoidn.OIDN_FILTER_TYPE_RT_LIGHTMAP); src=np.ascontiguousarray(a.astype(np.float32)); out=np.zeros_like(src)
        f.set_image('color',src,pyoidn.OIDN_FORMAT_FLOAT3,src.shape[1],src.shape[0]); f.set_image('output',out,pyoidn.OIDN_FORMAT_FLOAT3,src.shape[1],src.shape[0]); f.commit(); f.execute(); print('err',dv.get_error()); a=out
    except Exception as e: print('OIDN loi',e); a=nd.gaussian_filter(a,(1.2,1.2,0))
    E=float(min(np.percentile(a,99.6),3.4)); print(k,'E',E,np.percentile(a.mean(-1),[10,50,90,99]))
    e=np.clip(a/E,0,1); s=np.where(e<=.0031308,e*12.92,1.055*e**(1/2.4)-.055)
    Image.fromarray((s*255+.5).astype(np.uint8)).save(D+f'phong_lm_{k}.webp',quality=86,method=5); meta[k]=round(E,4)
p=D+'phong_lightmap.json'
try: o=json.load(open(p))
except Exception: o={'ngay':1,'dem':1}
o.update(meta); json.dump(o,open(p,'w')); print(o)

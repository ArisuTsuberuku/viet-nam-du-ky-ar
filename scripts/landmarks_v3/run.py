"""python run.py [ten khoi ...] [--out thu_muc]: dung cac khoi v3. Khong ten = dung het."""
import sys,time,importlib,os,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit
def table():
    T={}
    for f in sorted(glob.glob(os.path.join(kit.HERE,'khoi_*.py'))):
        m=importlib.import_module(os.path.basename(f)[:-3])
        for k,v in vars(m).items():
            if callable(v) and getattr(v,'__module__','')==m.__name__ and k[-3:-1]=='_l' and k[-1].isdigit(): T[k]=v
    return T
if __name__=='__main__':
    a=sys.argv[1:]; out='out'
    if '--out' in a: i=a.index('--out'); out=a[i+1]; del a[i:i+2]
    os.makedirs(out,exist_ok=True); T=table()
    for n in a or T:
        t=time.time(); kit.build(n,T[n],f'{out}/{n}.glb'); print('   ',round(time.time()-t,1),'s')

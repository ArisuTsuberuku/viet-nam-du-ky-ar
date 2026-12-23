import numpy as np
from scipy import ndimage as nd
def grid(shape,cells,seed,order=3):
    """nhieu gia tri lap duoc; cells=(cy,cx)"""
    r=np.random.default_rng(seed); g=r.random(cells)
    h,w=shape; y=(np.arange(h)+.5)/h*cells[0]-.5; x=(np.arange(w)+.5)/w*cells[1]-.5
    yy,xx=np.meshgrid(y,x,indexing='ij')
    return nd.map_coordinates(g,[yy,xx],order=order,mode='grid-wrap').astype(np.float32)
def fbm(shape,cells,seed,oct=5,gain=.5):
    o=np.zeros(shape,np.float32);a=1;t=0;c=list(cells)
    for i in range(oct):
        if c[0]>shape[0] or c[1]>shape[1]: break
        o+=a*(grid(shape,tuple(c),seed+i*17)*2-1);t+=a;a*=gain;c=[c[0]*2,c[1]*2]
    return o/t
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ramp(t,stops):
    xs=[s[0] for s in stops]; cs=np.array([s[1] for s in stops],float)
    return np.stack([np.interp(t,xs,cs[:,k]) for k in range(3)],-1)
def hexc(h): return tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
def normal(h,strength,wrap=True):
    m='wrap' if wrap else 'nearest'
    gx=nd.sobel(h,1,mode=m)/8; gy=nd.sobel(h,0,mode=m)/8
    n=np.stack([-gx*strength,gy*strength,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    return n*.5+.5
def save(a,fn,q=88,size=None):
    from PIL import Image
    if a.ndim==2: a=np.repeat(a[...,None],3,-1)
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
    if size: im=im.resize(size,Image.LANCZOS)
    im.save(fn,quality=q,method=6) if fn.endswith('webp') else im.save(fn)

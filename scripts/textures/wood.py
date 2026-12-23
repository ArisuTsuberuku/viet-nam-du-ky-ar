from noise import *
import sys
def plank(shape,seed,kind,scale=1.0):
    """mot tam van: van chay doc truc x. Mo phong cat tiep tuyen: vong nam nghieng + nhieu"""
    h,w=shape; r=np.random.default_rng(seed)
    y=(np.arange(h)/h-.5)[:,None]; x=(np.arange(w)/w)[None,:]
    # truc tam cay lech, do sau thay doi theo x -> van nui (cathedral)
    cy=r.uniform(-.5,.5)*kind.get('cy',1); dep=r.uniform(*kind.get('dep',(.12,.5)))
    warp=fbm(shape,(2,3),seed+1,4)*.10+fbm(shape,(5,2),seed+2,4)*.045
    fine=fbm(shape,(24,5),seed+3,4)*.008
    dv=kind.get('dv',1.); depth=dep+dv*.30*np.sin(2*np.pi*(x+r.random()))*r.uniform(.4,1)+dv*.10*np.sin(4*np.pi*(x+r.random()))
    rad=np.sqrt((y-cy+warp)**2*1.0+(depth)**2*.55)+fine
    rings=rad*kind['rings']*scale+fbm(shape,(3,2),seed+9,3)*.6
    if kind.get('thang'): rings=(y+.5)*kind['rings']+fbm(shape,(3,1),seed+1,3)*1.9+fbm(shape,(6,3),seed+2,4)*.75+fbm(shape,(40,6),seed+3,3)*.22+1.3*fbm(shape,(5,1),seed+4,1)
    f=rings-np.floor(rings)
    late=sm(.35,.93,f)*(1-sm(.93,1.0,f))      # go muon: dam dan roi tut nhanh
    amp=.55+.45*grid((h,w),(9,2),seed+5)
    streak=fbm(shape,(h//6,6),seed+6,3)                   # soi go manh
    broad=fbm(shape,(4,2),seed+7,3)
    # lo mach: vach ngan toi
    pr=np.random.default_rng(seed+8); p=(pr.random(shape)>1-kind['pore']).astype(np.float32)
    L=kind['porelen']; k=np.exp(-np.linspace(-2,2,L)**2)[None,:]
    pores=np.clip(nd.convolve(p,k,mode='wrap'),0,1)*(.35+.65*late)
    pores=np.clip(pores,0,1)
    t=np.clip(.50+kind.get('con',.33)*(late*amp-.28)+.11*streak+.13*broad+r.uniform(-1,1)*kind.get('var',.09),0,1)
    return t,pores,late*amp,streak
def make(name,size,rows,kind,seed,gap=True,joints=True):
    H,W=size; T=np.zeros((H,W),np.float32);P=np.zeros_like(T);Lt=np.zeros_like(T);S=np.zeros_like(T);hue=np.zeros_like(T);edge=np.zeros_like(T)+9.
    ph=H//rows; r=np.random.default_rng(seed)
    for i in range(rows):
        t,p,l,s=plank((ph,W),seed+i*101,kind)
        if joints:   # cat doc tam: 2 doan
            c=int(W*(.18+.64*((i*.618)%1))); t2,p2,l2,s2=plank((ph,W),seed+i*101+55,kind)
            m=np.zeros((1,W),bool); m[:,c:c+W//2]=1
            if c+W//2>W: m[:,:(c+W//2)-W]=1
            t=np.where(m,t2,t);p=np.where(m,p2,p);l=np.where(m,l2,l);s=np.where(m,s2,s)
            xs=np.arange(W); d=np.minimum(np.abs(xs-c),np.abs(xs-((c+W//2)%W)))[None,:]
        else: d=np.full((1,W),99)
        ys=np.arange(ph)[:,None]; dy=np.minimum(ys,ph-1-ys)
        e=np.minimum(dy,d).astype(np.float32)
        T[i*ph:(i+1)*ph]=t;P[i*ph:(i+1)*ph]=p;Lt[i*ph:(i+1)*ph]=l;S[i*ph:(i+1)*ph]=s;edge[i*ph:(i+1)*ph]=e
    col=ramp(T,kind['ramp'])
    col=col*(1-.55*P[...,None]*np.array([.8,.95,1.0]))
    g=np.zeros_like(T)
    if gap:
        u=size[0]/2048
        g=1-sm(.6*u,3.2*u,edge); col=col*(1-.80*g[...,None]); col*= (1-.10*(1-sm(3*u,16*u,edge)))[...,None]
    hgt=-P*.8-Lt*.16+S*.12-g*3.2
    blot=fbm((H,W),(6,6),seed+77,4)
    rough=np.clip(kind['rough']+.22*P+.07*blot-.05*Lt+.35*g+.03*S,.05,1)
    ao=np.clip(1-.25*P-.6*g,0,1)
    return col,hgt,rough,ao
KW={
 'ban':dict(rings=34,dv=.62,dep=(.2,.62),var=.17,con=.27,pore=.0035,porelen=41,rough=.40,ramp=[(0,hexc('#8a5229')),(.30,hexc('#7a431f')),(.52,hexc('#673517')),(.75,hexc('#4c2510')),(1,hexc('#331709'))]),
 'go':dict(thang=1,rings=30,dv=.10,dep=(.02,.12),cy=2.4,var=.03,con=.26,pore=.0032,porelen=35,rough=.42,ramp=[(0,hexc('#c78b52')),(.30,hexc('#b67842')),(.52,hexc('#9d6231')),(.75,hexc('#7c4820')),(1,hexc('#553013'))]),
}
if __name__=='__main__':
    if sys.argv[1]=='ban':
        c,h,r,ao=make('ban',(2048,2048),6,KW['ban'],11)
    else: c,h,r,ao=make('go',(1024,1024),1,KW['go'],407,gap=False,joints=False)
    n={'ban':'go_ban','go':'go_min'}[sys.argv[1]]
    save(c,n+'_mau.png'); save(normal(h,1.1),n+'_n.png'); save(np.stack([ao,r,np.zeros_like(r)],-1),n+'_orm.png')

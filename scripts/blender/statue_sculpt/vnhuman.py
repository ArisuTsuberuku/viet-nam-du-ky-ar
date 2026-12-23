"""Cơ thể người tham số + tư thế (dữ liệu MakeHuman CC0). Hệ trục Blender: +X = bên TRÁI nhân vật, -Y = phía trước, +Z = lên."""
import numpy as np
from pathlib import Path
_D=None
def data():
    global _D
    if _D is None: _D=dict(np.load(Path(__file__).with_name('mh_cc0.npz')))
    return _D
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def rot(axis,deg):
    a=np.radians(deg);x,y,z=nrm(axis);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def align(a,b):
    a=nrm(a);b=nrm(b);c=np.cross(a,b);d=a@b
    if d<-0.9999:
        p=nrm(np.cross(a,[1,0,0] if abs(a[0])<.9 else [0,1,0])); return rot(p,180)
    K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/(1+d)
class Human:
    def __init__(s,gender='male',age='young',muscle='averagemuscle',weight='averageweight',ideal=0.6,mix=None):
        d=data(); V=d['V'].astype(float).copy()
        def add(k,w):
            if 'ti_'+k in d and w: V[d['ti_'+k]]+=w*d['td_'+k].astype(float)
        for ag,w in (mix or {age:1}).items():
            add(f'universal-{gender}-{ag}-{muscle}-{weight}',w); add(f'asian-{gender}-{ag}',w)
            add(f'{gender}-{ag}-averagemuscle-averageweight-idealproportions',ideal*w)
        V=np.stack([V[:,0],-V[:,2],V[:,1]],1)*0.1
        F=d['F'];gi=d['gi'];s.names=list(d['gnames']); s.F=F; s.gi=gi
        body=np.unique(F[gi==s.names.index('body')]); body=body[body>=0]
        z0=V[body,2].min(); V[:,2]-=z0; s.R=V; s.bodyv=body; s.H=V[body,2].max()
        s.bones=list(d['bones']); s.par=d['par']; off=np.r_[0,np.cumsum(d['jl'])]
        jp=np.array([V[d['jf'][off[i]:off[i+1]]].mean(0) for i in range(len(d['jl']))])
        s.head=jp[0::2]; s.tail=jp[1::2]
        n=len(V); W=np.zeros((n,len(s.bones)),np.float32); W[d['wv'],d['wb']]=d['ww']
        t=W.sum(1,keepdims=True); s.W=np.where(t>0,W/np.maximum(t,1e-9),0)
        # đỉnh helper chưa có trọng số -> lấy theo đỉnh cơ thể gần nhất
        miss=np.where(t[:,0]<=0)[0]
        if len(miss):
            from scipy.spatial import cKDTree
            k=cKDTree(V[body]); _,ix=k.query(V[miss]); s.W[miss]=s.W[body[ix]]
    def b(s,n): return s.bones.index(n)
    def pose(s,p=None):
        """p: dict: uarm.R/L, larm.R/L, hand.R/L=(hướng ngón, hướng lòng bàn tay), grip.R/L 0..1, uleg/lleg/foot.R/L hướng,
        spine=(cúi, nghiêng, xoay) độ, head=(cúi, nghiêng, xoay) độ, splay.R/L"""
        p=p or {}; n=len(s.bones); G=[None]*n; P=np.zeros((n,3)); ov={}
        G0=np.eye(3)
        def aim(i,parentG,tgt):
            nm=s.bones[i]; e=s.tail[i]
            if nm[:-2] in('upperarm01','lowerarm01','upperleg01','lowerleg01'): e=s.tail[s.b(nm[:-4]+'02'+nm[-2:])]
            r=parentG@(e-s.head[i]); return align(r,tgt)@parentG
        def eul(c,t,x): return rot([0,0,1],x)@rot([0,1,0],t)@rot([1,0,0],c)
        sp=p.get('spine',(0,0,0)); hd=p.get('head',(0,0,0)); hips=p.get('hips',(0,0,0))
        for i,nm in enumerate(s.bones):
            pa=s.par[i]; g=G[pa] if pa>=0 else eul(*hips)
            P[i]=s.head[i] if pa<0 else P[pa]+G[pa]@(s.head[i]-s.head[pa])
            sd=nm[-2:] if nm[-2:] in('.L','.R') else ''; base=nm[:-2] if sd else nm
            if base.startswith('spine') : g=eul(*[a/5 for a in sp])@g
            elif base.startswith('neck'): g=eul(*[a*0.2 for a in hd])@g
            elif base=='head': g=eul(*[a*0.4 for a in hd])@g
            elif base=='clavicle' and ('uarm'+sd) in p:
                u=nrm(p['uarm'+sd]); el=np.degrees(np.arcsin(np.clip(u[2],-1,1)))+50   # độ nâng so với tư thế xuôi
                lift=np.clip(el*0.28,-6,34); fw=np.clip(-u[1]*18,-10,16); sg=1 if sd=='.L' else -1
                g=rot([0,0,1],-sg*fw)@rot([0,1,0],-sg*lift)@g
            elif base in('upperarm01','upperarm02') and ('uarm'+sd) in p:
                if base=='upperarm01': g=aim(i,g,p['uarm'+sd]); g=rot(p['uarm'+sd],p.get('utw'+sd,0))@g
            elif base=='lowerarm01' and ('larm'+sd) in p: g=aim(i,g,p['larm'+sd])
            elif base in('lowerarm02','wrist') and ('hand'+sd) in p:
                f,pn=p['hand'+sd]; f=nrm(f); pn=nrm(np.asarray(pn,float)-np.dot(pn,f)*f)
                w=s.b('wrist'+sd); rf,rn=s.handframe(sd)
                A=np.stack([rf,rn,np.cross(rf,rn)],1); B=np.stack([f,pn,np.cross(f,pn)],1); T=B@A.T
                if base=='wrist': g=T
                else:
                    # xoắn một nửa cẳng tay theo bàn tay
                    ax=nrm(g@(s.tail[i]-s.head[i])); q=g@rn; q=nrm(q-ax*(q@ax)); t=pn-ax*(pn@ax)
                    if np.linalg.norm(t)>.2:
                        t=nrm(t); an=np.degrees(np.arctan2(np.cross(q,t)@ax,q@t)); g=rot(ax,an*0.55)@g
            elif base.startswith('finger') and ('grip'+sd) in p:
                k=int(base[6]); jn=int(base[-1]); c=p['grip'+sd]; c=c[k-1] if isinstance(c,(list,tuple)) else c
                rf,rn=s.handframe(sd); d0=nrm(s.tail[i]-s.head[i])
                if k==1: ax=np.cross(d0,nrm(rn+0.6*rf)); an={1:22,2:28,3:40}[jn]*c
                else: ax=np.cross(d0,rn); an={1:72,2:88,3:55}[jn]*c
                g=g@rot(ax,an) if np.linalg.norm(ax)>1e-6 else g
            elif base in('upperleg01',) and ('uleg'+sd) in p: g=aim(i,g,p['uleg'+sd]); g=rot([0,0,1],p.get('toe'+sd,0))@g
            elif base=='lowerleg01' and ('lleg'+sd) in p: g=aim(i,g,p['lleg'+sd])
            elif base=='foot':
                if ('foot'+sd) in p: g=eul(*p['foot'+sd])
                elif ('lleg'+sd) in p or ('uleg'+sd) in p: g=rot([0,0,1],p.get('toe'+sd,0))
            G[i]=g
        G=np.array(G); s.G=G; s.P=P
        T=P-np.einsum('bij,bj->bi',G,s.head)
        X=np.einsum('vb,bij,vj->vi',s.W,G,s.R,optimize=True)+s.W@T
        return X
    def lerp_pose(s,p,t):
        '''Tư thế trung gian từ tư thế gốc (t=0) tới tư thế đích p (t=1) để vải chạy theo cơ thể.'''
        if t>=1: return p
        q={}
        for k,v in p.items():
            sd=k[-2:]
            seg={'uarm':'upperarm','larm':'lowerarm','uleg':'upperleg','lleg':'lowerleg'}.get(k[:-2])
            if seg: r=nrm(s.tail[s.b(seg+'02'+sd)]-s.head[s.b(seg+'01'+sd)]); q[k]=nrm(r*(1-t)+nrm(v)*t)
            elif k[:-2]=='hand':
                f,n=s.handframe(sd); q[k]=(nrm(f*(1-t)+nrm(v[0])*t),nrm(n*(1-t)+nrm(v[1])*t))
            elif isinstance(v,(tuple,list)): q[k]=tuple(a*t for a in v)
            else: q[k]=v*t
        return q
    def handframe(s,sd):
        a=s.head[s.b('finger2-1'+sd)];b=s.head[s.b('finger5-1'+sd)];w=s.head[s.b('wrist'+sd)]
        f=nrm((a+b)/2-w); n=np.cross(a-b,f) if sd=='.L' else np.cross(b-a,f)
        n=nrm(n); 
        # lòng bàn tay: phía ngón cái cong vào; tư thế gốc lòng bàn tay hướng xuống/ra trước
        t=s.tail[s.b('finger1-3'+sd)]-w
        return f,nrm(n-f*(n@f))*(1 if n@np.array([0,-.3,-1])>0 else -1)
    def bone_pt(s,name,t=0.0):
        i=s.b(name); return s.P[i]+s.G[i]@(s.tail[i]-s.head[i])*t
    def faces(s,*groups):
        m=np.isin(s.gi,[s.names.index(g) for g in groups]); return s.F[m]

"""Bộ đồ nghề điêu khắc: trang phục (mô phỏng vải), tóc/mũ, đạo cụ, gộp khối, giảm lưới, nướng normal/AO."""
import bpy, bmesh, math, numpy as np, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy import ndimage
from vnhuman import *
from rview import mk, clear, mat, render
LOG=lambda *a:print('[vn]',*a,flush=True)
A=lambda *x:np.array(x,float)

# ---------- mảng lưới ----------
def tri(F):
    T=[]
    for f in F:
        f=[i for i in f if i>=0]
        for k in range(1,len(f)-1): T.append((f[0],f[k],f[k+1]))
    return np.array(T,int).reshape(-1,3)
def cat(*P):
    V=[];F=[];n=0
    for v,f in P:
        V.append(np.asarray(v,float)); F.append(np.asarray(f,int)+n); n+=len(v)
    return np.concatenate(V),np.concatenate(F)
def from_obj(o,ev=True):
    if ev:
        dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); m=e.to_mesh()
    else: m=o.data
    v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); m.calc_loop_triangles()
    t=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',t)
    if ev: e.to_mesh_clear()
    v=v.reshape(-1,3).astype(float); M=np.array(o.matrix_world); return v@M[:3,:3].T+M[:3,3],t.reshape(-1,3).astype(int)
def bigmesh(name,V,T,smooth=True):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel())
    T=np.asarray(T,np.int32); me.loops.add(len(T)*3); me.loops.foreach_set('vertex_index',T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype=np.int32)); me.update(calc_edges=True); me.validate()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def kill(o):
    d=o.data; bpy.data.objects.remove(o); 
    if d.users==0: bpy.data.meshes.remove(d)
def act(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o
def mods(o,*ms):
    act(o)
    for t,kw in ms:
        m=o.modifiers.new('m',t)
        for k,v in kw.items(): setattr(m,k,v)
        bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def compact(V,F):
    u,inv=np.unique(np.asarray(F).ravel(),return_inverse=True); return V[u],inv.reshape(np.shape(F)),u
def vnormals(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,T[:,k],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def smoothv(V,T,it=5,lam=.5,mask=None):
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=np.unique(np.sort(E,1),axis=0); n=len(V); V=V.copy()
    dg=np.bincount(E.ravel(),minlength=n)[:,None]
    for _ in range(it):
        S=np.zeros_like(V); np.add.at(S,E[:,0],V[E[:,1]]); np.add.at(S,E[:,1],V[E[:,0]]); D=lam*(S/np.maximum(dg,1)-V)
        V+=D if mask is None else D*mask[:,None]
    return V

# ---------- khối cơ bản ----------
def ellipsoid(c,r,R=None,nu=24,nv=14):
    V=[];F=[]
    for j in range(nv+1):
        t=math.pi*j/nv
        for i in range(nu): p=2*math.pi*i/nu; V.append((math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t)))
    for j in range(nv):
        for i in range(nu): a=j*nu+i;b=j*nu+(i+1)%nu; F+= [(a,a+nu,b+nu),(a,b+nu,b)]
    V=np.array(V)*np.asarray(r); V=V@(np.eye(3) if R is None else R).T+c; return V,np.array(F)
def tube(pts,rad,n=12,flat=1.0,up=None,cap=True,square=False):
    """Ống theo đường gấp khúc; rad: số hoặc danh sách; flat: tỉ lệ dẹt."""
    P=np.array(pts,float); m=len(P); r=np.broadcast_to(np.asarray(rad,float),(m,)); V=[];F=[]
    T=np.gradient(P,axis=0); u=nrm(up if up is not None else ([0,0,1] if abs(nrm(T[0])[2])<.9 else [0,-1,0]))
    for i in range(m):
        t=nrm(T[i]); x=nrm(np.cross(u,t)); y=np.cross(t,x); 
        if up is None: u=y
        for k in range(n):
            a=2*math.pi*(k+(.5 if square else 0))/n; V.append(P[i]+r[i]*(math.cos(a)*x+flat*math.sin(a)*y))
    for i in range(m-1):
        for k in range(n): a=i*n+k;b=i*n+(k+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    if cap:
        V+= [P[0],P[-1]]; c0=m*n;c1=c0+1
        for k in range(n): F+=[(c0,(k+1)%n,k),(c1,(m-1)*n+k,(m-1)*n+(k+1)%n)]
    return np.array(V),np.array(F)
def box(c,d,R=None):
    d=np.asarray(d,float)/2; V=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*d
    F=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
    return V@(np.eye(3) if R is None else R).T+np.asarray(c),np.array(F)
def lathe(prof,c=(0,0,0),R=None,n=32,sx=1,sy=1):
    V=[];F=[];m=len(prof)
    for r,z in prof:
        for k in range(n): a=2*math.pi*k/n; V.append((r*math.cos(a)*sx,r*math.sin(a)*sy,z))
    for i in range(m-1):
        for k in range(n): a=i*n+k;b=i*n+(k+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    return np.array(V)@(np.eye(3) if R is None else R).T+np.asarray(c),np.array(F)
def frame(z,y=None):
    """ma trận xoay đưa trục Z tới z, trục Y gần y"""
    z=nrm(z); y=nrm(y if y is not None else ([0,1,0] if abs(z[1])<.9 else [1,0,0])); x=nrm(np.cross(y,z)); return np.stack([x,np.cross(z,x),z],1)

# ---------- vải ----------
class Cloth:
    """Tấm vải may trên tư thế gốc rồi chạy mô phỏng theo cơ thể tới tư thế đích."""
    def __init__(s,V,F,W,pin,quads=True): s.V=V;s.F=F;s.W=W;s.pin=pin
def bodymesh(h,full=True): return compact(h.R,h.faces('body'))
def wnear(h,P,k=6,groups=('body',)):
    idx=np.unique(h.faces(*groups)); idx=idx[idx>=0]; t=cKDTree(h.R[idx]); d,i=t.query(P,k=k); w=1/(d+1e-3)**2; w/=w.sum(1,keepdims=True)
    return np.einsum('ij,ijk->ik',w,h.W[idx[i]])
def simulate(h,pose,cloths,frames=26,settle=26,wind=None,shrink=-0.04,quality=7,bend=.6,mass=.3,ease_col=.006,extra_col=None,wrinkle=True,grav=1.0,static=False):
    """Trả về danh sách (V,T) sau mô phỏng. Tất cả vải trong một lần chạy, không va chạm lẫn nhau (xếp lớp bằng ease)."""
    t0=time.time(); sc=bpy.context.scene; clothobjs=[]
    ks=8; ts=[k/ks for k in range(ks+1)]
    bi=np.unique(h.faces('body')); bi=bi[bi>=0]; BF=np.array(h.faces('body')); rem=-np.ones(len(h.R),int); rem[bi]=np.arange(len(bi)); BF=rem[BF]
    poses=[]; Gs=[]
    for t in ts:
        X=h.pose(h.lerp_pose(pose,t) if t<1 and not static else pose); poses.append(X[bi]); Gs.append((h.G.copy(),h.P-np.einsum('bij,bj->bi',h.G,h.head)))
    def animate(o,Vs):
        o.shape_key_add(name='b'); 
        for k in range(1,ks+1):
            sk=o.shape_key_add(name=f'k{k}',from_mix=False); sk.data.foreach_set('co',np.asarray(Vs[k],np.float32).ravel())
            f0=1+frames*(k-1)/ks; f1=1+frames*k/ks; f2=1+frames*(k+1)/ks
            for f,v in ((f0,0),(f1,1))+(((f2,0),) if k<ks else ()):
                sk.value=v; sk.keyframe_insert('value',frame=f)
        for fc in _fcurves(o.data.shape_keys): 
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    body=mk('B',poses[0],BF); animate(body,poses); c=body.modifiers.new('c','COLLISION'); body.collision.thickness_outer=ease_col; body.collision.thickness_inner=.05; body.collision.cloth_friction=12
    if extra_col is not None:
        ex=mk('X',*extra_col); ex.modifiers.new('c','COLLISION'); ex.collision.thickness_outer=ease_col
    for ci,cl in enumerate(cloths):
        Vs=[np.einsum('vb,bij,vj->vi',cl.W,G,cl.V,optimize=True)+cl.W@T for G,T in Gs]
        o=mk(f'C{ci}',Vs[0],cl.F); vg=o.vertex_groups.new(name='pin')
        for i,w in enumerate(cl.pin):
            if w>0: vg.add([i],float(w),'REPLACE')
        animate(o,Vs); m=o.modifiers.new('cl','CLOTH'); st=m.settings
        st.quality=quality; st.mass=mass; st.vertex_group_mass='pin'; st.pin_stiffness=1.5; st.shrink_min=shrink if getattr(cl,'shrink',None) is None else cl.shrink; st.bending_stiffness=bend; st.tension_stiffness=18; st.compression_stiffness=18; st.shear_stiffness=6; st.air_damping=1.5
        st.effector_weights.gravity=grav
        m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.004; m.collision_settings.use_self_collision=False
        m.point_cache.frame_start=1; m.point_cache.frame_end=frames+settle+2; clothobjs.append(o)
    if wind:
        w=bpy.data.objects.new('W',None); sc.collection.objects.link(w); act(w); bpy.ops.object.forcefield_toggle(); w.field.type='WIND'; w.field.strength=wind[1]; w.field.flow=.3; w.field.noise=.6; w.field.seed=3; w.rotation_euler=Vector(wind[0]).to_track_quat('Z','Y').to_euler()
    sc.frame_start=1; sc.frame_end=frames+settle
    for f in range(1,frames+settle+1): sc.frame_set(f)
    out=[]
    for o in clothobjs:
        r=from_obj(o); 
        if not np.isfinite(r[0]).all(): raise RuntimeError('vải nổ')
        out.append(r)
    for o in clothobjs+[body]+([ex] if extra_col is not None else []): kill(o)
    if wind: bpy.data.objects.remove(w)
    sc.frame_set(1); LOG('vải',len(cloths),f'{time.time()-t0:.0f}s'); return out
def _fcurves(sk):
    a=sk.animation_data.action
    try: return list(a.fcurves)
    except Exception: return [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]

def tights_part(h,keep,ease,smooth=6,subdiv=1):
    """Lấy phần 'tights' của MakeHuman, giữ các mặt có tâm thoả keep(P,W), nới rộng ease(P,W)."""
    F=h.faces('helper-tights'); V,F2,u=compact(h.R,F); W=h.W[u]; T=tri(F2); N=vnormals(V,T)
    V=smoothv(V,T,smooth); e=ease(V,W); V=V+N*e[:,None]; V=smoothv(V,T,3)
    c=V[F2].mean(1); wc=W[F2].mean(1); F3=F2[keep(c,wc)]; V,F3,u2=compact(V,F3); W=W[u2]
    for _ in range(subdiv): V,F3,W=subq(V,F3,W)
    return V,F3,W
def subq(V,F,W):
    """chia nhỏ lưới tứ giác 1 lần (giữ trọng số)"""
    E={};nv=list(V);nw=list(W)
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in E: E[k]=len(nv); nv.append((V[a]+V[b])/2); nw.append((W[a]+W[b])/2)
        return E[k]
    G=[]
    for f in F:
        a,b,c,d=f; ab,bc,cd,da=mid(a,b),mid(b,c),mid(c,d),mid(d,a); m=len(nv); nv.append(V[[a,b,c,d]].mean(0)); nw.append(W[[a,b,c,d]].mean(0))
        G+=[(a,ab,m,da),(ab,b,bc,m),(m,bc,c,cd),(da,m,cd,d)]
    return np.array(nv),np.array(G),np.array(nw)
def bw(h,W,*names):
    ix=[i for i,b in enumerate(h.bones) if any(str(b).startswith(n) for n in names)]; return W[:,ix].sum(1)
def boundary_loops(F):
    from collections import defaultdict
    cnt=defaultdict(int); 
    for f in F:
        for a,b in zip(f,np.roll(f,-1)): cnt[(min(a,b),max(a,b))]+=1
    adj=defaultdict(list)
    for (a,b),c in cnt.items():
        if c==1: adj[a].append(b);adj[b].append(a)
    L=[];seen=set()
    for s0 in list(adj):
        if s0 in seen: continue
        l=[s0];seen.add(s0);cur=s0
        while True:
            nx=[x for x in adj[cur] if x not in seen]
            if not nx: break
            cur=nx[0];seen.add(cur);l.append(cur)
        L.append(l)
    return L
def ringskirt(h,z0,z1,r0,flare,n=96,m=26,pleats=0,depth=.012,ellipse=.72,cx=0,front_gap=0,ph=0.,ease=.02,legw=None):
    """Tà áo/váy: ống quấn quanh người từ z0 (eo) xuống z1; bán kính bao lồi theo cơ thể + loe."""
    P=h.R[h.bodyv]; hand=bw(h,h.W[h.bodyv],'finger','wrist','lowerarm','upperarm','metacarpal')>.3; P=P[~hand]
    an=np.linspace(0,2*np.pi,n,endpoint=False)-np.pi/2; D=np.stack([np.cos(an),np.sin(an)],1); V=[];cy=P[np.abs(P[:,2]-z0)<.03][:,1].mean()
    prev=None
    for j in range(m):
        t=j/(m-1); z=z0+(z1-z0)*t; q=P[np.abs(P[:,2]-z)<.025]; q=q[:,:2]-[cx,cy]
        sup=(q@D.T).max(0)+ease+(flare*t); r=sup if prev is None else np.maximum(sup,prev+(z0-z1)/(m-1)*.02); prev=r
        k=np.ones(5)/5; r=np.convolve(np.r_[r[-2:],r,r[:2]],k,'valid')
        # bao lồi -> bán kính cực
        S=D*r[:,None]; X=[]
        for a in range(n):
            d=D@D[a]; X.append(np.min(np.where(d>.2,r/np.maximum(d,1e-3),9)))
        r2=np.array(X)*(1+0) + (depth*min(1,t*3))*np.cos(pleats*an+ph)
        V.append(np.stack([cx+D[:,0]*r2,cy+D[:,1]*r2,np.full(n,z)],1))
    V=np.concatenate(V); F=[(j*n+(k+1)%n,j*n+k,(j+1)*n+k,(j+1)*n+(k+1)%n) for j in range(m-1) for k in range(n)]
    W=np.zeros((len(V),len(h.bones))); t=np.repeat(np.linspace(0,1,m),n); s5=h.b('spine05'); ro=h.b('root')
    side=np.clip(V[:,0]/.12,-1,1); lw=np.clip(t*(1.1 if legw is None else legw),0,.7)
    W[:,s5]=(1-lw)*.5; W[:,ro]=(1-lw)*.5; W[:,h.b('upperleg01.L')]=lw*(1+side)/2; W[:,h.b('upperleg01.R')]=lw*(1-side)/2
    return V,np.array(F),W

def shell(V,T,th=.01,inward=True):
    N=vnormals(V,T); n=len(V); Vi=V-N*th
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); key=np.sort(E,1); _,ix,c=np.unique(key,axis=0,return_index=True,return_counts=True); B=E[ix[c==1]]
    S=np.concatenate([np.stack([B[:,1],B[:,0],B[:,0]+n],1),np.stack([B[:,1],B[:,0]+n,B[:,1]+n],1)])
    return np.concatenate([V,Vi]),np.concatenate([T,T[:,::-1]+n,S])
def patch_on(V,T,mask_fn,off,th=.006):
    """miếng nổi (túi, huy hiệu, nẹp) dán trên bề mặt vải: chọn mặt theo mask_fn(tâm) rồi đùn ra."""
    c=V[T].mean(1); N=vnormals(V,T); f=T[mask_fn(c)]
    if len(f)==0: return np.zeros((0,3)),np.zeros((0,3),int)
    v,f2,u=compact(V,f); v=v+N[u]*off; return shell(v,f2,off+th)

def cut_z(V,F,W,z,keep_above=True,only=None):
    """Cắt gấu phẳng: bỏ mặt nằm hẳn ngoài, kéo đỉnh ngoài về mặt phẳng z."""
    s=1 if keep_above else -1; out=(s*(V[:,2]-z)<0)
    if only is not None: out&=only
    F=F[~out[F].all(1)]; V=V.copy(); u=np.unique(F); m=np.zeros(len(V),bool); m[u]=1; m&=out; V[m,2]=z
    V,F,u=compact(V,F); return V,F,W[u]
def cut_open(V,F,W,gap,zmin=-9,zmax=9,x0=0.):
    c=V[F].mean(1); bad=(c[:,1]<-.02)&(np.abs(c[:,0]-x0)<gap)&(c[:,2]>zmin)&(c[:,2]<zmax); V,F,u=compact(V,F[~bad]); return V,F,W[u]
def extend_loop(V,F,W,loop,dz,steps=5,flare=.01,convex=True):
    """Nối dài gấu áo xuống dz mét; mặt cắt lồi để không lõm vào khe."""
    l=np.array(loop); P=V[l]; c=P.mean(0); a=np.arctan2(P[:,1]-c[1],P[:,0]-c[0]); 
    if np.sum(np.diff(np.unwrap(a)))<0: l=l[::-1]; P=V[l]; a=a[::-1]
    D=np.stack([np.cos(a),np.sin(a)],1); q=P[:,:2]-c[:2]
    if convex: r=np.array([np.min(np.where(D@d>.15,(q@D.T).max(0)/np.maximum(D@d,1e-3),9)) for d in D]); S=D*r[:,None]
    else: S=q
    Vn=[V];Wn=[W];Fn=[F];prev=l;n=len(V)
    for k in range(1,steps+1):
        t=k/steps; X=q*(1-min(1,t*1.5))+S*min(1,t*1.5); X=X*(1+flare*t/np.linalg.norm(X,axis=1,keepdims=True)); Y=np.c_[X+c[:2],np.full(len(l),P[:,2].mean()+dz*t)]
        cur=np.arange(len(l))+n; n+=len(l); Vn.append(Y); Wn.append(W[l]); i=np.arange(len(l)); j=(i+1)%len(l); Fn.append(np.stack([prev[j],prev[i],cur[i],cur[j]],1)); prev=cur
    return np.concatenate(Vn),np.concatenate(Fn),np.concatenate(Wn)

LM={}
TORSO={}  # id(mảng đỉnh vải đã mô phỏng) -> mặt nạ đỉnh thân (không phải tay)
def marks(h):
    g=lambda b,t=0:(h.head[h.b(b)]*(1-t)+h.tail[h.b(b)]*t)
    return dict(crotch=g('upperleg01.L')[2]-.05,waist=g('spine04')[2],neck=g('neck01')[2],knee=g('lowerleg01.L')[2],ankle=g('foot.L')[2],chest=g('spine02')[2],sh=g('upperarm01.L'),head=g('head'),chin=0)
arms=lambda h,W:bw(h,W,'upperarm','lowerarm','wrist','shoulder01')
def g_trousers(h,hem=None,ease0=.012,ease1=.047,top=None,bag=0,tuck=False):
    M=marks(h); hem=M['ankle']+.01 if hem is None else hem; top=M['waist']+.02 if top is None else top
    def e(V,W):
        t=np.clip((M['crotch']+.08-V[:,2])/.3,0,1); r=ease0+(ease1-ease0)*t
        if tuck: r=np.where(V[:,2]<hem+.12,ease0+(r-ease0)*np.clip((V[:,2]-hem)/.12,0,1)**.5,r)
        return r
    V,F,W=tights_part(h,lambda c,w:(c[:,2]<top+.03)&(c[:,2]>hem-.05)&(bw(h,w,'foot','toe')<.55),e); V,F,W=cut_z(V,F,W,hem); V,F,W=cut_z(V,F,W,top,False)
    pin=np.where(V[:,2]>top-.03,1.,0.); 
    if tuck: pin=np.maximum(pin,np.where(V[:,2]<hem+.025,1.,0.))
    return Cloth(V,F,W,pin)
def g_jacket(h,down=.06,ease=.026,sleeve=.012,open_=0,cuff=0.,collar_z=None,flare=.02,open_zmin=-9,bottom=None,steps=6,sleeve_cut=None):
    M=marks(h); hz=M['crotch']+.05 if bottom is None else bottom
    V,F,W=tights_part(h,lambda c,w:(c[:,2]>hz-.05)|(arms(h,w)>.5),lambda V,W:ease+sleeve*np.clip(arms(h,W),0,1))
    isarm=arms(h,W)>.5; V,F,W=cut_z(V,F,W,hz,only=~isarm)
    cz=M['neck']+.03 if collar_z is None else collar_z; V,F,W=cut_z(V,F,W,cz,False)
    if sleeve_cut: # cắt tay áo ngắn: bỏ phần cẳng tay
        lw=bw(h,W,'lowerarm','wrist'); keep=~(lw[F].min(1)>sleeve_cut); V,F,u=compact(V,F[keep]); W=W[u]
    if down>0:
        L=[l for l in boundary_loops(F) if abs(V[l][:,2].mean()-hz)<.02]; L=max(L,key=len); V,F,W=extend_loop(V,F,W,L,-down,steps,flare)
    if open_: V,F,W=cut_open(V,F,W,open_,open_zmin)
    pin=np.clip((V[:,2]-(M['neck']-.015))*40,0,1)
    return Cloth(V,F,W,pin)
def g_skirt(h,z1,top=None,flare=.12,pleats=0,depth=.012,ease=.03,legw=None,ph=0,m=30,split=None):
    M=marks(h); top=M['waist']+.01 if top is None else top
    V,F,W=ringskirt(h,top,z1,0,flare,pleats=pleats,depth=depth,ease=ease,legw=legw,ph=ph,m=m)
    if split: # xẻ tà: danh sách góc (độ, 0=trước, + sang trái)
        a=np.degrees(np.arctan2(V[:,0]-V[:,0].mean(),-(V[:,1]-V[:,1].mean()))); c=a[F]; keep=np.ones(len(F),bool); zt=split[1]
        for s in split[0]: keep&=~((np.abs(((c-s+180)%360-180)).min(1)<2.5)&(V[F][:,:,2].mean(1)<zt))
        V,F,u=compact(V,F[keep]); W=W[u]
    return Cloth(V,F,W,np.where(V[:,2]>top-.02,1.,0.))
def g_cape(h,z1,half=150,flare=.16,n=70,m=44,ease=.05,top=None,gather=5,depth=.02):
    """áo choàng: nửa ống ôm vai rồi đổ sau lưng."""
    M=marks(h); top=M['neck']+.005 if top is None else top; ny=h.head[h.b('neck01')]; sw=abs(M['sh'][0])+.07; an=np.radians(np.linspace(-half,half,n))+np.pi/2; V=[]
    for j in range(m):
        t=j/(m-1); z=top+(z1-top)*t; s=min(1,(t/.16))**.6; rx=.085+(sw+.02-.085)*s+flare*max(0,t-.12)*.8; ry=.085+(.13-.085)*s+flare*max(0,t-.12)*1.3; g=depth*min(1,t*2.5)*np.cos(gather*2*(an-np.pi/2))
        spread=1-.35*max(0,t-.05); a=np.pi/2+(an-np.pi/2)*spread
        V.append(np.stack([(rx+g+ease*.3)*np.cos(a),ny[1]+.01+(ry+g+ease)*np.sin(a),np.full(n,z)],1))
    V=np.concatenate(V); F=np.array([(j*n+k,j*n+k+1,(j+1)*n+k+1,(j+1)*n+k) for j in range(m-1) for k in range(n-1)]); F=F[:,::-1]
    W=np.zeros((len(V),len(h.bones))); W[:,h.b('spine01')]=1; pin=np.repeat((np.linspace(0,1,m)<.05).astype(float),n)
    return Cloth(V,F,W,pin)

# ---------- phần thân tĩnh ----------
def part_body(h,X,drop=None):
    F=np.array(h.faces('body')); 
    if drop is not None: F=F[~drop(h.R[F].mean(1),h.W[F].mean(1))]
    V,F,u=compact(X,F); return V,tri(F)
def part_eyes(h,X):
    V,F,u=compact(X,np.array(h.faces('helper-l-eye','helper-r-eye'))); return V,tri(F)
def shoes(h,X,off=.011,top=None,boot=None,sole=.014):
    M=marks(h); top=(M['ankle']-.01 if top is None else top) if boot is None else boot
    F=np.array(h.faces('body')); F=F[(h.R[F][:,:,2].min(1)<top)&(bw(h,h.W[F].mean(1),'foot','toe','lowerleg')>.5)]; V,F,u=compact(h.R,F); T=tri(F); W=h.W[u]
    m=np.clip((M['ankle']+.02-V[:,2])/.05,0,1); V=smoothv(V,T,40,.6,m); 
    if boot: V=smoothv(V,T,12,.5)
    V=V+vnormals(V,T)*(off+(.006 if boot else 0)); V[:,2]=np.maximum(V[:,2],-sole)
    Y=np.zeros_like(V)
    G=h.G;Tt=h.P-np.einsum('bij,bj->bi',G,h.head); return np.einsum('vb,bij,vj->vi',W,G,V,optimize=True)+W@Tt,T
def hair(h,X,th=.012,front=.62,side=.45,back=.12,noise=.0025,seed=1,bun=False,strands=26,part=0.):
    """Tóc: lớp vỏ dày th trên da đầu phía trên đường chân tóc (tỉ lệ theo chiều cao đầu)."""
    F=np.array(h.faces('body')); hw=bw(h,h.W,'head','neck','jaw','eye','orbic','oculi','temporal','levator','oris','risor','special','tongue'); P=h.R; hv=[i for i in h.bodyv if P[i,2]>h.head[h.b('head')][2]-.02 and abs(P[i,0])<.13]
    z1=P[hv][:,2].max(); hp=P[hv]; z0=h.head[h.b('head')][2]-.035; H=z1-z0; y0=hp[:,1].min();y1=hp[:,1].max()
    c=P[F].mean(1); t=(c[:,2]-z0)/H; u=(c[:,1]-y0)/(y1-y0) # u=0 mặt trước, 1 sau gáy
    line=np.interp(u,[0,.28,.42,.5,.56,.62,1],[front,front,side+.16,side,side*.6,back,back]); line=line+np.where(u<.5,.07*np.exp(-((np.abs(c[:,0])-.045)/.018)**2),0); m=(t>line)&(np.abs(c[:,0])<.12)&(c[:,2]>z0-.05)
    ear=(np.abs(c[:,0])>.066)&(t<.62)&(u>.40)&(u<.66); m&=~ear
    V,F2,uix=compact(P,F[m]); T=tri(F2); W=h.W[uix]; N=vnormals(V,T); V=smoothv(V,T,8)
    ctr=A(0,(y0+y1)/2+.01,z0+H*.55); d=V-ctr; az=np.arctan2(d[:,0],-d[:,1]); r=np.random.default_rng(seed); f=np.sin(az*strands+3*np.sin(d[:,2]*60))*noise
    B=np.zeros(len(V)); 
    V2=V+N*(th+f)[:,None]
    Tt=h.P-np.einsum('bij,bj->bi',h.G,h.head); sk=lambda V,W:np.einsum('vb,bij,vj->vi',W,h.G,V,optimize=True)+W@Tt
    v,t2=shell(bsmooth(sk(V2,W),T,14),T,th+.012); parts=[(v,t2)]
    if bun: parts.append(ellipsoid(sk_pt(h,'head',A(0,y1-.012,z0+H*.86)),A(.036,.034,.036)))
    return cat(*parts)
def sk_pt(h,b,p):
    i=h.b(b); return h.G[i]@(np.asarray(p)-h.head[i])+h.P[i]
def headbox(h):
    P=h.R[h.bodyv]; q=P[P[:,2]>h.head[h.b('head')][2]-.035]; q=q[np.abs(q[:,0])<.12]; return q.min(0),q.max(0)
def on_head(h,part):
    V,F=part; i=h.b('head'); return (V-h.head[i])@h.G[i].T+h.P[i],F
def beard(h,L=.09,w=.022,must=True,full=False):
    lo,hi=headbox(h); H=hi[2]-lo[2]; P=h.R[h.bodyv]; pr=lambda z:P[(np.abs(P[:,0])<.012)&(np.abs(P[:,2]-z)<.005)][:,1].min(); zz=np.arange(hi[2]-.75*H,hi[2]-.93*H-.03,-.003); nose=zz[0]+0
    zn=np.arange(hi[2]-.60*H,hi[2]-.9*H,-.003); nz=zn[np.argmin([pr(z) for z in zn])]; zc=np.arange(nz-.052,nz-.085,-.003); cz=zc[np.argmin([pr(z)+.25*(nz-z-.06)**2*400 for z in zc])]; chin=A(0,pr(cz),cz)
    ps=[tube([chin+A(0,.012,.018),chin+A(0,.0,-.005),chin+A(0,-.002,-L*.45),chin+A(0,.012,-L)],[w*.8,w,w*.72,.003],10,flat=.7)]
    if full: ps+=[ellipsoid(chin+A(s*.028,.022,.012),A(.026,.022,.03)) for s in(-1,1)]
    if must:
        z=nz-.018; g=P[(np.abs(P[:,0])<.006)&(np.abs(P[:,2]-z)<.006)&(P[:,2]>lo[2])]; y=g[:,1].min() if len(g) else chin[1]-.004
        for s in(-1,1): ps.append(tube([A(0,y-.002,z),A(s*.014,y,z-.001),A(s*.03,y+.012,z-.014),A(s*.036,y+.018,z-.03)],[.005,.0065,.005,.002],8))
    return on_head(h,cat(*ps))
def skull(h,t):
    """bán trục và tâm hộp sọ (bỏ tai, mũi) tại cao độ t theo chiều cao đầu"""
    lo,hi=headbox(h); H=hi[2]-lo[2]; P=h.R[h.bodyv]; q=P[(P[:,2]>lo[2]+H*max(t,.74))&(np.abs(P[:,0])<.12)]; return (q[:,0].max()-q[:,0].min())/2,(q[:,1].max()-q[:,1].min())/2,(q[:,1].max()+q[:,1].min())/2,lo[2]+H*t,hi[2],H
def turban(h,th=.010,z=.74,band=.036,tail=True,knot=None):
    """khăn vấn / khăn đầu rìu: vành quấn 3 lớp ôm sát trán, chỏm theo hộp sọ"""
    rx,ry,cy,zc,zt,H=skull(h,z); ps=[]
    for k in range(3):
        a=np.linspace(0,2*np.pi,48); r=1.0-.05*k; ps.append(tube([A((rx+.007)*r*np.cos(t),cy+(ry+.007)*r*np.sin(t),zc+k*band/3+.010*np.sin(t)+.007*np.sin(t*1+1.6*k)) for t in a],[th*(1.25-.12*k)]*48,8,flat=1.05,cap=False))
    ps.append(ellipsoid(A(0,cy,zc),A(rx+.007,ry+.007,zt-zc+.014)))
    if tail:
        ps.append(ellipsoid(A(0,cy+ry+.012,zc+.012),A(.018,.013,.015)))
        for s in(-1,1): ps.append(tube([A(0,cy+ry+.012,zc+.010),A(s*.016,cy+ry+.024,zc-.025),A(s*.024,cy+ry+.022,zc-.075)],[.009,.014,.010],8,flat=.45))
    return on_head(h,cat(*ps))
def pith(h,net=True):
    """mũ nan bộ đội: chỏm cao tròn, vành rộng cụp, đai mũ, sao phía trước"""
    rx,ry,cy,z,zt,H=skull(h,.72); top=zt-z+.026
    prof=[(1.50,-.032),(1.54,-.030),(1.50,-.022),(1.22,.004),(1.10,.012),(1.12,.020),(1.12,.034),(1.085,.036)]+[(1.085*math.cos(a),.036+(top-.036)*math.sin(a)) for a in np.linspace(.12,1.5,9)]
    v,f=lathe(prof,n=48); v=v*A(rx+.004,ry+.004,1)+A(0,cy,z); v,f=shell(v,f,.013); st=ellipsoid(A(0,cy-(ry+.004)*1.09,z+top*.5),A(.013,.008,.013))
    R=rot([1,0,0],5); p=A(0,cy,z); v2,f2=cat((v,f),st); return on_head(h,((v2-p)@R.T+p,f2))

# ---------- đạo cụ ----------
def grip_center(h,sd):
    w=h.bone_pt('wrist'+sd); k=(h.bone_pt('finger2-1'+sd)+h.bone_pt('finger5-1'+sd))/2; f,n=h.handframe(sd); G=h.G[h.b('wrist'+sd)]; return k*.85+w*.15+G@n*.030, G@f, G@n
def sword(p,d,L=.75,up=(0,-1,0),sheath=True,hilt=.17,w=.024,curve=.03):
    """p = tâm bàn tay nắm chuôi; d = hướng mũi kiếm"""
    d=nrm(d); R=frame(d,up); X=lambda x,y,z:p+R@A(x,y,z)
    ps=[tube([X(0,0,-hilt*.55),X(0,0,hilt*.45)],[.014,.013],10),ellipsoid(X(0,0,-hilt*.6),A(.02,.02,.022)),
        tube([X(0,0,hilt*.45),X(0,0,hilt*.45+.014)],[.045,.045],14,flat=.6)]
    zz=np.linspace(hilt*.5,L,9); ps.append(tube([X(0,curve*((z-hilt*.5)/L)**2*3,z) for z in zz],[w*(1.12 if sheath else 1)]*8+[w*.35],10,flat=.42,up=R[:,1]))
    if sheath:
        for z in(.3,.55,.8): ps.append(tube([X(0,curve*(z)**2*3,L*z),X(0,curve*(z)**2*3,L*z+.03)],w*1.3,10,flat=.5,up=R[:,1]))
    return cat(*ps)
def rifle(p,d,up=(0,0,1),k=1.0):
    """súng tiểu liên (kiểu K-50/AK giản lược), p = tay cầm cò, d = hướng nòng"""
    d=nrm(d); R=frame(d,up); X=lambda x,y,z:p+R@(A(x,y,z)*k)
    ps=[box(X(0,.045,.10),A(.036,.060,.30)*k,R),box(X(0,.015,-.17),A(.030,.085,.26)*k,R),box(X(0,.055,.34),A(.040,.045,.20)*k,R),
        tube([X(0,.06,.42),X(0,.06,.78)],.0115*k,10),tube([X(0,.06,.68),X(0,.105,.70)],.008*k,6),tube([X(0,.06,.77),X(0,.06,.80)],.016*k,8),box(X(0,-.015,-.0),A(.026,.09,.036)*k,R@rot([1,0,0],-14)),
        tube([X(0,.02,.15),X(0,-.07,.165),X(0,-.15,.21)],[.028*k]*3,8,flat=.6,up=R[:,0])]
    return cat(*ps)
def flag_grid(O,U,Vv,nu=60,nv=26,wave=.05,waves=1.6,ph=0,N=None,taper=1.,sag=0,crease=.5):
    """lá cờ: O gốc trên cán, U vectơ chiều bay, Vv vectơ dọc cán"""
    O=A(*O);U=A(*U);Vv=A(*Vv); N=nrm(np.cross(U,Vv)) if N is None else N; P=[]
    for j in range(nv):
        for i in range(nu):
            u=i/(nu-1);v=j/(nv-1); w=wave*(min(1,u*3))*(math.sin(2*math.pi*(waves*u+.18*v)+ph)+crease*.5*math.sin(2*math.pi*(waves*2.3*u-.35*v)+1.3+ph)); k=1+(taper-1)*u
            P.append(O+U*u+Vv*((v-.5)*k+.5)+N*w+A(0,0,-1)*sag*u*u)
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    return np.array(P),tri(F)

# ---------- gộp khối, giảm lưới ----------
def fuse(parts,vox=.0045,close=.014,smooth=1,flat_z=None):
    """gộp mọi phần thành 1 khối kín; bỏ mặt khuất bên trong"""
    V,F=cat(*parts); o=bigmesh('F',V,F); t0=time.time()
    act(o); o.data.remesh_voxel_size=vox; o.data.remesh_voxel_adaptivity=0; o.data.use_remesh_preserve_volume=False; bpy.ops.object.voxel_remesh()
    V,T=from_obj(o,False); kill(o)
    g=vox*1.6; lo=V.min(0)-g*14; n=np.ceil((V.max(0)+g*14-lo)/g).astype(int); occ=np.zeros(n,bool); c=V[T].mean(1)
    for P in(V,c): i=((P-lo)/g).astype(int); occ[i[:,0],i[:,1],i[:,2]]=1
    r=max(1,int(round(close/g))); dt=ndimage.distance_transform_edt(~occ); free=dt>r; lab,_=ndimage.label(free); ext=lab==lab[0,0,0]
    near=ndimage.distance_transform_edt(~ext)<=r+2.2; N=vnormals(V,T); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
    i=((c+fn*g*1.2-lo)/g).astype(int); keep=near[i[:,0],i[:,1],i[:,2]]
    vk=np.zeros(len(V)); np.add.at(vk,T.ravel(),np.repeat(keep,3)*1.); vc=np.bincount(T.ravel(),minlength=len(V)); fr=vk/np.maximum(vc,1)
    for _ in range(3): fv=fr[T].mean(1); fr=np.zeros(len(V)); np.add.at(fr,T.ravel(),np.repeat(fv,3)); fr/=np.maximum(vc,1)
    V,T,_=compact(V,T[fr[T].mean(1)>.45])
    # bỏ mảnh vụn
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]]]); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,l=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(V),)*2)); cnt=np.bincount(l[T[:,0]]); big=cnt>max(400,cnt.max()*.004); T=T[big[l[T[:,0]]]]; V,T,_=compact(V,T)
    if smooth: V=smoothv(V,T,smooth,.4)
    if flat_z is not None: V[:,2]=np.maximum(V[:,2],flat_z)
    LOG('gộp',len(T),'tam giác',f'{time.time()-t0:.0f}s'); return V,T
def mesh_np(o):
    me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); return v.reshape(-1,3),t.reshape(-1,3)
def headmask(V,heads,k=1.):
    """True với đỉnh nằm trong các quả cầu đầu (tâm, bán kính)"""
    m=np.zeros(len(V),bool)
    for c,r in heads or (): m|=np.linalg.norm(V-np.asarray(c),axis=1)<r*k
    return m
def decimate(V,T,n,name='low',heads=None,share=.26):
    """giảm lưới; dò hệ số để đầu/mặt giữ ~share tổng số tam giác"""
    def run(V,T,n,f=0.):
        o=bigmesh(name,V,T); kw=dict(ratio=min(1,n/len(T)),use_collapse_triangulate=True)
        if f>0:
            m=headmask(V,heads); g=o.vertex_groups.new(name='d'); g.add(np.where(~m)[0].tolist(),1.,'REPLACE'); g.add(np.where(m)[0].tolist(),.02,'REPLACE'); kw.update(vertex_group='d',vertex_group_factor=f)
        mods(o,('DECIMATE',kw)); o.vertex_groups.clear(); return o
    if not heads or not headmask(V,heads).any(): return run(V,T,n)
    if len(T)>n*14: o=run(V,T,n*14); V,T=mesh_np(o); bpy.data.objects.remove(o)
    lo,hi=1e-5,1e3; o=None
    for _ in range(12):
        f=(lo*hi)**.5
        if o: bpy.data.objects.remove(o)
        o=run(V,T,n,f); v,t=mesh_np(o); s=headmask(v,heads)[t].all(1).mean()
        if abs(s-share)<.02: break
        lo,hi=(f,hi) if s<share else (lo,f)
    print(f'[vn] đầu {s:.2f} hệ số {f:.1e} tris {len(t)}',flush=True); return o
def boost_uv(o,heads,k):
    """phóng to đảo UV của đầu/mặt để nướng nét hơn"""
    me=o.data; n=len(me.loops); uv=np.empty(n*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2).astype(float); lv=np.empty(n,np.int32); me.loops.foreach_get('vertex_index',lv)
    F=np.arange(n).reshape(-1,3); _,q=np.unique(np.c_[lv,np.round(uv*1e5)].astype(np.int64),axis=0,return_inverse=True); q=q.ravel()
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    a=q[F]; _,l=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[a[:,0],a[:,1]],np.r_[a[:,1],a[:,2]])),shape=(q.max()+1,)*2)); isl=l[a[:,0]]
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); hm=headmask(co.reshape(-1,3),heads)[lv[F]].all(1); tot=np.bincount(isl); hd=np.bincount(isl,hm); up=(hd/np.maximum(tot,1)>.6)[isl]
    fi=np.repeat(isl,3)
    for i in np.unique(isl[up]): s=np.where(fi==i)[0]; c=uv[s].mean(0); uv[s]=c+(uv[s]-c)*k
    me.uv_layers.active.data.foreach_set('uv',uv.astype(np.float32).ravel())
def bsmooth(V,T,it=8,lam=.5):
    """làm mượt đường viền hở (gấu áo, mép túi) theo chính đường viền"""
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); k,c=np.unique(np.sort(E,1),axis=0,return_counts=True); B=k[c==1]; V=V.copy()
    if len(B)==0: return V
    dg=np.bincount(B.ravel(),minlength=len(V)); m=dg>0
    for _ in range(it):
        S=np.zeros_like(V); np.add.at(S,B[:,0],V[B[:,1]]); np.add.at(S,B[:,1],V[B[:,0]]); V[m]+=lam*(S[m]/dg[m][:,None]-V[m])
    return V
def closed(V,T,th=.012):
    E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); _,c=np.unique(E,axis=0,return_counts=True)
    return (V,T) if (c==1).sum()==0 else shell(V,T,th)
def cut_open(V,F,W,gap,zmin=-9,zmax=9,x0=0.):
    fr=(V[:,1]<-.0)&(V[:,2]>zmin)&(V[:,2]<zmax); ins=fr&(np.abs(V[:,0]-x0)<gap); F=F[~ins[F].all(1)]
    V=V.copy(); u=np.unique(F); m=np.zeros(len(V),bool); m[u]=1; m&=ins; s=np.sign(V[m,0]-x0); V[m,0]=x0+np.where(s==0,1,s)*gap; V,F,u=compact(V,F); return V,F,W[u]
def capholes(V,T):
    """bịt lỗ hở bằng quạt tam giác quanh trọng tâm từng vòng biên (giữ nguyên mí mắt, môi)"""
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); _,ix,c=np.unique(np.sort(E,1),axis=0,return_index=True,return_counts=True); B=E[ix[c==1]]
    if len(B)==0: return V,T
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,l=connected_components(coo_matrix((np.ones(len(B)),(B[:,0],B[:,1])),shape=(len(V),)*2)); lb=l[B[:,0]]; Vs=[V];Ts=[T];n=len(V)
    for k in np.unique(lb): b=B[lb==k]; Vs.append(V[np.unique(b)].mean(0)[None]); Ts.append(np.c_[b[:,1],b[:,0],np.full(len(b),n)]); n+=1
    return np.concatenate(Vs),np.concatenate(Ts)
_part_body=part_body
def part_body(h,X,drop=None): return capholes(*_part_body(h,X,drop))
_shoes=shoes
def shoes(*a,**k): return closed(*_shoes(*a,**k))
def shoes(h,X=None,kind='shoe',boot=None,scale=1.0):
    """giày/ủng khối gọn, đặt theo xương bàn chân. kind: shoe | sandal | boot"""
    ps=[]
    for sd in('.L','.R'):
        i=h.b('foot'+sd); an=h.bone_pt('foot'+sd); G=h.G[i]; f0=h.tail[i]-h.head[i]; f=nrm(A(f0[0],f0[1],0)); f=nrm(G@f); up=nrm(G@A(0,0,1)); x=np.cross(f,up); ah=h.head[i][2]
        base=an-up*ah; 
        sec=[(-.075,.026,.045),(-.062,.037,.066),(-.03,.040,.074),(.01,.041,.074),(.05,.043,.062),(.09,.047,.050),(.125,.048,.044),(.155,.041,.040),(.175,.028,.034),(.184,.012,.026)]
        V=[];F=[];n=20
        for y,w,z in sec:
            for k in range(n):
                a=2*math.pi*k/n; cx=w*math.cos(a); cz=z*(math.sin(a) if math.sin(a)>0 else math.sin(a)*.0)
                V.append(base+f*y*scale+x*cx*scale*1.05+up*(cz+.0)*scale)
        m=len(sec)
        for i2 in range(m-1):
            for k in range(n): a=i2*n+k;b=i2*n+(k+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
        V+=[base+f*sec[0][0]*scale,base+f*sec[-1][0]*scale]
        for k in range(n): F+=[(m*n,(k+1)%n,k),(m*n+1,(m-1)*n+k,(m-1)*n+(k+1)%n)]
        ps.append((np.array(V),np.array(F)))
        # đế
        ps.append(tube([base+f*-.078*scale+up*.004,base+f*-.03*scale+up*.004,base+f*.10*scale+up*.004,base+f*.17*scale+up*.004,base+f*.192*scale+up*.004],[.028,.046,.055,.044,.012],16,flat=.22,up=up))
        if boot:
            kn=h.bone_pt('lowerleg01'+sd); t=(boot-ah)/(h.head[h.b('lowerleg01'+sd)][2]-ah); top=an+(kn-an)*t; mid=an+(kn-an)*t*.5
            ps.append(tube([base+up*.03,an-f*.0,mid-f*.004,top-f*.004],[.050,.050,.060,.068],18)); ps.append(tube([top+(an-kn)*.02,top+(kn-an)*.05],[.073,.074],18))
    return cat(*ps)
def bake_statue(low,V,T,name,base_rgb,size=512,ao_dist=.25,rough=.6,metal=0.,ao_strength=.75,ext=.03,grain=.05,cavity=None,samples=24,isl=.004,ang=66,tint=None,vcol=None,heads=None,boost=2.0):
    """UV + nướng normal map + AO từ khối điêu khắc chi tiết sang lưới nhẹ. Trả về vật liệu đã gán."""
    from PIL import Image
    t0=time.time(); act(low); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(ang),island_margin=isl,area_weight=.2,scale_to_bounds=False); 
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    if heads: boost_uv(low,heads,boost)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=isl); bpy.ops.object.mode_set(mode='OBJECT'); low.data.shade_smooth()
    hi=bigmesh('hi',V,T); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=False
    sc.world=sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance=ao_dist
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; low.data.materials.clear(); low.data.materials.append(m); im={}
    for k,cs in(('n','Non-Color'),('a','Non-Color')):
        i=bpy.data.images.new(name+'_'+k,size,size,alpha=False); i.colorspace_settings.name=cs; im[k]=i; nd=nt.nodes.new('ShaderNodeTexImage'); nd.image=i; nd.name=k
    hidden=[o for o in sc.objects if o.type=='MESH' and o not in(low,hi) and not o.hide_render]
    for o in hidden: o.hide_render=True
    for x in bpy.context.selected_objects: x.select_set(False)
    hi.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active=low
    for k,ty in(('n','NORMAL'),('a','AO')):
        for nd in nt.nodes: nd.select=False
        nt.nodes[k].select=True; nt.nodes.active=nt.nodes[k]
        bpy.ops.object.bake(type=ty,use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=ext*2.2,margin=6,use_clear=True,normal_space='TANGENT')
    if vcol is not None: # màu theo đỉnh của khối chi tiết (tượng nhiều màu)
        ca=hi.data.color_attributes.new('c','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[vcol,np.ones(len(vcol))].astype(np.float32).ravel())
        hm=bpy.data.materials.new('hc'); hm.use_nodes=True; ht=hm.node_tree; ht.nodes.clear(); at=ht.nodes.new('ShaderNodeVertexColor'); at.layer_name='c'; em=ht.nodes.new('ShaderNodeEmission'); ou=ht.nodes.new('ShaderNodeOutputMaterial'); ht.links.new(at.outputs[0],em.inputs[0]); ht.links.new(em.outputs[0],ou.inputs[0]); hi.data.materials.append(hm)
        i=bpy.data.images.new(name+'_c',size,size,alpha=False,float_buffer=True); i.colorspace_settings.name='Non-Color'; im['c']=i; nd=nt.nodes.new('ShaderNodeTexImage'); nd.image=i; nd.name='c'
        for nd in nt.nodes: nd.select=False
        nt.nodes['c'].select=True; nt.nodes.active=nt.nodes['c']; bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=ext*2.2,margin=6,use_clear=True); bpy.data.materials.remove(hm)
    for o in hidden: o.hide_render=False
    kill(hi)
    ao=np.array(im['a'].pixels[:],np.float32).reshape(size,size,4)[...,0]; ao=np.clip(ao,0,1); ao=ndimage.gaussian_filter(ao,.6); nm=np.array(im['n'].pixels[:],np.float32).reshape(size,size,4)
    rg=np.random.default_rng(5); nz=ndimage.gaussian_filter(rg.normal(size=(size,size)),1.2); nz/=nz.std(); nz2=ndimage.gaussian_filter(rg.normal(size=(size,size)),14); nz2/=nz2.std()
    sh=1-ao_strength*(1-ao)**.8; cb=np.array(base_rgb)[None,None] if vcol is None else np.array(im['c'].pixels[:],np.float32).reshape(size,size,4)[...,:3]
    if vcol is not None: nt.nodes.remove(nt.nodes['c']); bpy.data.images.remove(im['c'])
    col=cb*(sh*(1+grain*nz*.5+grain*nz2*.6))[...,None]
    if tint is not None: # hốc lõm ngả màu (rêu, gỉ đồng)
        w=np.clip((.75-ao)*1.6,0,1)[...,None]*tint[1]; col=col*(1-w)+np.array(tint[0])*w
    if cavity: col=col*(1+cavity*np.clip(ao-.8,0,.2)*5)[...,None]
    px=np.ones((size,size,4),np.float32); c=np.clip(col,0,1); px[...,:3]=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    bi=bpy.data.images.new(name+'_col',size,size,alpha=False); bi.pixels.foreach_set(px.ravel()); bi.update(); bi.pack(); bi.name=name+'_col'
    im['n'].pack(); nt.nodes.remove(nt.nodes['a']); bpy.data.images.remove(im['a'])
    b=nt.nodes['Principled BSDF']; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=bi; nt.links.new(tx.outputs[0],b.inputs['Base Color']); nn=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nt.nodes['n'].outputs[0],nn.inputs['Color']); nt.links.new(nn.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    LOG('nướng',name,f'{time.time()-t0:.0f}s'); return m

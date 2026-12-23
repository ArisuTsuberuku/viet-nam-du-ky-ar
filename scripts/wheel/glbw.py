"""Ghi GLB bang numpy: khong can Blender. Moi luoi: (ten, vat lieu, P, N, UV|None, F)."""
import json,struct,numpy as np
def write(path,nodes,mats,gen='numpy'):
    """nodes: [(name,parent|None,[(mat,P,N,UV,F)],translation|None)]; mats: {ten:{pbr}}"""
    J={'asset':{'version':'2.0','generator':gen},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[{}]}; B=bytearray(); mi={}
    def view(a,ct,ty,tg,mm=False):
        while len(B)%4: B.append(0)
        J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes,'target':tg}); B.extend(a.tobytes())
        ac={'bufferView':len(J['bufferViews'])-1,'componentType':ct,'count':len(a),'type':ty}
        if mm: ac['min']=[float(x) for x in a.min(0)]; ac['max']=[float(x) for x in a.max(0)]
        J['accessors'].append(ac); return len(J['accessors'])-1
    ix={}; tris=0
    for name,par,prims,tr in nodes:
        nd={'name':name}
        if tr is not None: nd['translation']=[float(x) for x in tr]
        if prims:
            pr=[]
            for m,P,N,UV,F in prims:
                if m not in mi: mi[m]=len(J['materials']); J['materials'].append({'name':m,**mats[m]})
                key=np.round(np.concatenate([P,N]+([UV] if UV is not None else []),1),5); _,u,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); F2=inv[F]; F2=F2[(F2[:,0]!=F2[:,1])&(F2[:,1]!=F2[:,2])&(F2[:,0]!=F2[:,2])]
                at={'POSITION':view(P[u].astype(np.float32),5126,'VEC3',34962,True),'NORMAL':view(N[u].astype(np.float32),5126,'VEC3',34962)}
                if UV is not None: at['TEXCOORD_0']=view(UV[u].astype(np.float32),5126,'VEC2',34962)
                f=F2.reshape(-1); f=f.astype(np.uint16 if len(u)<65536 else np.uint32); tris+=len(F2)
                pr.append({'attributes':at,'indices':view(f,5123 if f.dtype==np.uint16 else 5125,'SCALAR',34963),'material':mi[m]})
            J['meshes'].append({'name':name,'primitives':pr}); nd['mesh']=len(J['meshes'])-1
        J['nodes'].append(nd); ix[name]=len(J['nodes'])-1
        if par is None: J['scenes'][0]['nodes'].append(ix[name])
        else: J['nodes'][ix[par]].setdefault('children',[]).append(ix[name])
    while len(B)%4: B.append(0)
    J['buffers'][0]['byteLength']=len(B); js=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode(); js+=b' '*(-len(js)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+bytes(B)); return tris,(28+len(js)+len(B))/1024
def read(path):
    """tra ve {node:(mat,P,N,UV,F)} trong he toa do the gioi"""
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; out={}
    T={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}; C={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t=np.dtype(T[a['componentType']]); c=C[a['type']]; st=v.get('byteStride') or t.itemsize*c
        return np.stack([np.frombuffer(B,t,c,o+k*st) for k in range(a['count'])]) if st!=t.itemsize*c else np.frombuffer(B,t,a['count']*c,o).reshape(-1,c)
    def go(i,off):
        nd=j['nodes'][i]; off=off+np.array(nd.get('translation',[0,0,0]))
        if 'mesh' in nd:
            q=j['meshes'][nd['mesh']]['primitives'][0]; A=q['attributes']; out[nd['name']]=(j['materials'][q['material']]['name'],acc(A['POSITION'])+off,acc(A['NORMAL']),acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None,acc(q['indices']).reshape(-1,3).astype(int))
        for c in nd.get('children',[]): go(c,off)
    for i in j['scenes'][0]['nodes']: go(i,np.zeros(3))
    return out
def lathe(prof,seg,mat,crease=38,uvmode=None,rep=1,flip=False,a0=0,a1=2*np.pi):
    """prof [(r,y[,v])]; phap tuyen tu tinh, gap goc > crease thi tach canh. uvmode 'strip' (u vong, v doc cung) hoac ('planar',R)"""
    pr=np.array([p[:2] for p in prof],float); d=np.diff(pr,axis=0); L=np.hypot(d[:,0],d[:,1]); sn=np.stack([d[:,1],-d[:,0]],1)/np.maximum(L,1e-9)[:,None]
    if flip: sn=-sn
    s=np.concatenate([[0],np.cumsum(L)]); s/=s[-1]
    if len(prof[0])>2: s=np.array([p[2] for p in prof],float)
    th=np.linspace(a0,a1,seg+1); P=[];N=[];U=[];F=[]; k=0
    def vn(i,side):
        a=sn[i]; o=i-1 if side==0 else i+1
        if 0<=o<len(sn) and np.dot(a,sn[o])>np.cos(np.radians(crease)): m=a+sn[o]; return m/np.linalg.norm(m)
        return a
    for i in range(len(pr)-1):
        for e in(0,1):
            r,y=pr[i+e]; n=vn(i,e); sx,cx=np.sin(th),-np.cos(th)
            P.append(np.stack([sx*r,np.full_like(th,y),cx*r],1)); N.append(np.stack([sx*n[0],np.full_like(th,n[1]),cx*n[0]],1))
            if uvmode and uvmode[0]=='planar': R=uvmode[1]; U.append(np.stack([.5+sx*r/(2*R),.5+cx*r/(2*R)],1))
            else: U.append(np.stack([th/(2*np.pi)*rep,np.full_like(th,s[i+e])],1))
        a=np.arange(seg)+k; b=a+seg+1; q=np.stack([a,a+1,b+1],1),np.stack([a,b+1,b],1)
        F+=[x if not flip else x[:,::-1] for x in q]; k+=2*(seg+1)
    P,N,U,F=map(np.concatenate,(P,N,U,F))
    g=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); w=(g*N[F[:,0]]).sum(1)<0; F[w]=F[w][:,::-1]
    return (mat,P,N,U if uvmode else None,F)
def cat(L):
    P=[];N=[];U=[];F=[];k=0
    for m,p,n,u,f in L: P.append(p);N.append(n);U.append(u if u is not None else np.zeros((len(p),2)));F.append(f+k);k+=len(p)
    return (L[0][0],np.concatenate(P),np.concatenate(N),np.concatenate(U) if L[0][3] is not None else None,np.concatenate(F))
def xf(me,R=None,t=(0,0,0)):
    m,p,n,u,f=me; R=np.eye(3) if R is None else R; return (m,p@R.T+np.array(t),n@R.T,u,f if np.linalg.det(R)>0 else f[:,::-1])
def roty(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def flat(P,F,mat):
    """luoi phang tung mat"""
    P=np.asarray(P,float); F=np.asarray(F); q=P[F].reshape(-1,3); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); return (mat,q,np.repeat(n,3,0),None,np.arange(len(q)).reshape(-1,3))
def rbox(sx,sy,sz,b,mat):
    """hop vat canh"""
    s=np.array([sx,sy,sz])/2; V=[];F=[]
    for ix in(-1,1):
        for iy in(-1,1):
            for iz in(-1,1):
                g=np.array([ix,iy,iz]); 
                for a in range(3): v=g*(s-b); v[a]=g[a]*s[a]; V.append(v)
    V=np.array(V); id=lambda x,y,z,a:((x>0)*4+(y>0)*2+(z>0))*3+a
    for a in range(3):
        o=[i for i in range(3) if i!=a]
        for sg in(-1,1):
            q=[]
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)): g=[0,0,0]; g[a]=sg; g[o[0]]=u; g[o[1]]=v; q.append(id(*g,a))
            F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
        for u in(-1,1):
            for v in(-1,1):   # canh song song truc a
                g0=[0,0,0]; g0[a]=-1; g0[o[0]]=u; g0[o[1]]=v; g1=list(g0); g1[a]=1; q=[id(*g0,o[0]),id(*g1,o[0]),id(*g1,o[1]),id(*g0,o[1])]; F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    for k in range(8): F.append([k*3,k*3+1,k*3+2])
    F=np.array(F); c=V[F].mean(1); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); w=(n*c).sum(1)<0; F[w]=F[w][:,::-1]
    return flat(V,F,mat)

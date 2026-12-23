"""Giảm lưới tượng đã tạc rồi trải lại UV cho ít mảnh, nướng lại màu + pháp tuyến từ bản gốc. Nhờ vậy số đỉnh giảm khoảng một nửa.
python reuv.py <thu_muc_tuong> <ten> [ti_le_luoi=.85] [canh_anh=640] [thu_muc_ra] -> <thu_muc_tuong>/nhe/<ten>.glb   (cần bpy, xatlas, Pillow, scipy)"""
import sys,os,io,json,struct
import numpy as np,bpy,bmesh,xatlas
from PIL import Image
from scipy import ndimage as nd
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def doc(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); b=d[28+n:]
    def ac(i): a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; c={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]; dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; return np.frombuffer(b,dt,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    p=J['meshes'][0]['primitives'][0]; mt=J['materials'][p['material']]
    def im(t): v=J['textures'][t['index']]; v=v.get('source',v.get('extensions',{}).get('EXT_texture_webp',{}).get('source')); v=J['bufferViews'][J['images'][v]['bufferView']]; return np.asarray(Image.open(io.BytesIO(b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB')).astype(float)/255
    A=p['attributes']; return ac(p['indices']).astype(int).reshape(-1,3),*[ac(A[k]).astype(float) for k in('POSITION','NORMAL','TEXCOORD_0')],im(mt['pbrMetallicRoughness']['baseColorTexture']),im(mt['normalTexture']),mt
def giam(P,I,r):
    _,fi,iv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True); iv=iv.reshape(-1); V=P[fi]; F=iv[I]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    me=bpy.data.meshes.new('t'); me.from_pydata(V.tolist(),[],F.tolist()); 
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=12); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); nb=sum(e.is_boundary for e in bm.edges); print('  tam giac sau khi va lo',len(bm.faces),'canh ho con',nb); bm.to_mesh(me); bm.free(); r=r*len(F)/len(me.polygons)
    o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o)
    if r<1: md=o.modifiers.new('d','DECIMATE'); md.ratio=r
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); V=np.array([v.co[:] for v in e.vertices]); N=np.array([v.normal[:] for v in e.vertices]); F=np.array([t.vertices[:] for t in e.loop_triangles]); return V,N,F
def khung(P,U,N):
    """T, B theo dP/du, dP/dv (uv kieu glTF) cho tung tam giac; P (n,3,3) U (n,3,2) N (n,3) da noi suy"""
    e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0]; d1,d2=U[:,1]-U[:,0],U[:,2]-U[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; det=np.where(np.abs(det)<1e-14,1e-14,det)[:,None]
    T=(e1*d2[:,1:]-e2*d1[:,1:])/det; B=(e2*d1[:,:1]-e1*d2[:,:1])/det; T=nrm(T-N*(T*N).sum(1,keepdims=True)); B=nrm(B-N*(B*N).sum(1,keepdims=True)); return T,B
def mau(im,uv):
    h,w=im.shape[:2]; x=np.clip(uv[:,0]*w-.5,0,w-1.001); y=np.clip(uv[:,1]*h-.5,0,h-1.001); a,b=x.astype(int),y.astype(int); fx,fy=(x-a)[:,None],(y-b)[:,None]; return (im[b,a]*(1-fx)+im[b,a+1]*fx)*(1-fy)+(im[b+1,a]*(1-fx)+im[b+1,a+1]*fx)*fy
def chay(D,ten,r=.85,W=640,O=None):
    O=O or D+'/nhe'
    I,P,N,U,ic,inn,mt=doc(f'{D}/{ten}.glb'); V,VN,F=giam(P,I,r)
    at=xatlas.Atlas(); at.add_mesh(V.astype(np.float32),F.astype(np.uint32),VN.astype(np.float32)); co=xatlas.ChartOptions(); co.max_cost=9.; co.normal_deviation_weight=.55; co.roundness_weight=.01; co.straightness_weight=2.; co.normal_seam_weight=0.; co.max_iterations=4; po=xatlas.PackOptions(); po.padding=3; po.resolution=W; po.bruteForce=True; po.bilinear=True; at.generate(co,po)
    vm,F2,u2=at[0]; F2=F2.astype(int); aw,ah=at.width,at.height; u2=u2*[aw,ah]/max(aw,ah); P2,N2=V[vm],nrm(VN[vm])
    # raster hoa uv moi
    S=W; tid=np.full((S,S),-1); bc=np.zeros((S,S,3)); q=u2*S-.5
    for t,(a,b,c) in enumerate(F2):
        A,B,C=q[a],q[b],q[c]; x0,y0=np.floor(np.minimum.reduce([A,B,C])).astype(int); x1,y1=np.ceil(np.maximum.reduce([A,B,C])).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,S-1),min(y1,S-1)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); de=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
        if abs(de)<1e-9: continue
        w1=((X-A[0])*(C[1]-A[1])-(C[0]-A[0])*(Y-A[1]))/de; w2=((B[0]-A[0])*(Y-A[1])-(X-A[0])*(B[1]-A[1]))/de; w0=1-w1-w2; k=(w0>-.02)&(w1>-.02)&(w2>-.02); yy,xx=Y[k],X[k]; tid[yy,xx]=t; bc[yy,xx]=np.stack([w0[k],w1[k],w2[k]],1)
    yy,xx=np.nonzero(tid>=0); t=tid[yy,xx]; b=np.clip(bc[yy,xx],0,1); b/=b.sum(1,keepdims=True); p=(P2[F2[t]]*b[...,None]).sum(1); n=nrm((N2[F2[t]]*b[...,None]).sum(1))
    bvh=BVHTree.FromPolygons([tuple(v) for v in P],[tuple(v) for v in I.tolist()]); ti=np.zeros(len(p),int); hp=np.zeros_like(p)
    for i in range(len(p)): h=bvh.find_nearest(Vector(p[i])); ti[i]=h[2]; hp[i]=h[0]
    T3=P[I[ti]]; v0,v1,v2=T3[:,1]-T3[:,0],T3[:,2]-T3[:,0],hp-T3[:,0]; d00,d01,d11,d20,d21=[(a*c).sum(1) for a,c in((v0,v0),(v0,v1),(v1,v1),(v2,v0),(v2,v1))]; de=np.maximum(d00*d11-d01*d01,1e-18); bb=(d11*d20-d01*d21)/de; cc=(d00*d21-d01*d20)/de; w=np.clip(np.stack([1-bb-cc,bb,cc],1),0,1); w/=w.sum(1,keepdims=True)
    ou=(U[I[ti]]*w[...,None]).sum(1); on=nrm((N[I[ti]]*w[...,None]).sum(1)); col=mau(ic,ou); m=mau(inn,ou)*2-1; To,Bo=khung(P[I[ti]],U[I[ti]],on); wn=nrm(To*m[:,:1]-Bo*m[:,1:2]+on*m[:,2:3]); bad=(wn*n).sum(1)<.05; wn[bad]=n[bad]
    Tn,Bn=khung(P2[F2[t]],u2[F2[t]],n); M=np.stack([Tn,-Bn,n],2); s=np.linalg.solve(M+np.eye(3)*1e-6,wn[...,None])[...,0]; s=nrm(s); s[~np.isfinite(s).all(1)]=(0,0,1)
    C=np.zeros((S,S,3)); Nn=np.zeros((S,S,3)); C[yy,xx]=col; Nn[yy,xx]=s*.5+.5; k=tid<0; ix=nd.distance_transform_edt(k,return_distances=False,return_indices=True); C=C[ix[0],ix[1]]; Nn=Nn[ix[0],ix[1]]
    def wp(a,q): z=io.BytesIO(); Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(z,'WEBP',quality=q,method=6); return z.getvalue()
    # ghi glb
    Bf=bytearray(); bv=[]
    def add(d,**kw):
        while len(Bf)%4: Bf.append(0)
        bv.append({'buffer':0,'byteOffset':len(Bf),'byteLength':len(d),**kw}); Bf.extend(d); return len(bv)-1
    ac=[]; 
    def acc(a,ct,ty,mm=False): z={'bufferView':add(a.tobytes()),'componentType':ct,'count':len(a),'type':ty}; z.update({'min':a.min(0).tolist(),'max':a.max(0).tolist()} if mm else {}); ac.append(z); return len(ac)-1
    at_={'POSITION':acc(P2.astype('<f4'),5126,'VEC3',True),'NORMAL':acc(N2.astype('<f4'),5126,'VEC3'),'TEXCOORD_0':acc(u2.astype('<f4'),5126,'VEC2')}; ii=acc(F2.reshape(-1,1).astype('<u4'),5125,'SCALAR'); im=[add(wp(C,92)),add(wp(Nn,90))]; pb=mt['pbrMetallicRoughness']
    J={'asset':{'version':'2.0','generator':'reuv'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':ten}],'meshes':[{'primitives':[{'attributes':at_,'indices':ii,'material':0}]}],'accessors':ac,'bufferViews':bv,'images':[{'bufferView':v,'mimeType':'image/webp'} for v in im],'textures':[{'extensions':{'EXT_texture_webp':{'source':i}}} for i in(0,1)],'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'roughnessFactor':pb.get('roughnessFactor',1),'metallicFactor':pb.get('metallicFactor',0)},'normalTexture':{'index':1}}],'extensionsUsed':['EXT_texture_webp'],'extensionsRequired':['EXT_texture_webp']}
    while len(Bf)%4: Bf.append(0)
    J['buffers']=[{'byteLength':len(Bf)}]; js=json.dumps(J).encode(); js+=b' '*(-len(js)%4); os.makedirs(O,exist_ok=True); open(f'{O}/{ten}.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(Bf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(Bf),0x004E4942)+bytes(Bf))
    print(ten,'tris',len(I),'->',len(F2),'dinh',len(P),'->',len(P2),'manh uv',at.chart_count,'phu',round((tid>=0).mean(),2),flush=True)
if __name__=='__main__': a=sys.argv[1:]; chay(a[0],a[1],float(a[2]) if len(a)>2 else .85,int(a[3]) if len(a)>3 else 640,a[4] if len(a)>4 else None)

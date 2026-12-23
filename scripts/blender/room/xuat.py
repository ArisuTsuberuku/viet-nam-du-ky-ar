import os
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import bpy,numpy as np,json,struct
bpy.ops.wm.open_mainfile(filepath=WORK+'/room.blend')
def arr(c,a,n,t=np.float32): v=np.empty(len(c)*n,t); c.foreach_get(a,v); return v.reshape(-1,n) if n>1 else v
J={'asset':{'version':'2.0','generator':'build_room.py'},'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[{}]}
B=bytearray()
def view(a,ct,ty,norm=False,target=34962,mm=None):
    while len(B)%4: B.append(0)
    off=len(B); b=a.tobytes(); B.extend(b); J['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(b),'target':target,**({'byteStride':a.strides[0]} if target==34962 else {})})
    ac={'bufferView':len(J['bufferViews'])-1,'componentType':ct,'count':len(a),'type':ty}
    if norm: ac['normalized']=True
    if mm: ac['min'],ac['max']=mm
    J['accessors'].append(ac); return len(J['accessors'])-1
tot=0
for ob in ('PHONG','NGOAI'):
    me=bpy.data.objects[ob].data; me.calc_loop_triangles()
    P=arr(me.vertices,'co',3); lv=arr(me.loops,'vertex_index',1,np.int32); N=arr(me.corner_normals,'vector',3); U0=arr(me.uv_layers['UVMap'].data,'uv',2); U1=arr(me.uv_layers['LM'].data,'uv',2) if 'LM' in me.uv_layers else U0*0
    C=arr(me.color_attributes['Col'].data,'color',4); T=arr(me.loop_triangles,'loops',3,np.int32); M=arr(me.loop_triangles,'material_index',1,np.int32)
    for mi,m in enumerate(me.materials):
        t=T[M==mi]
        if not len(t): continue
        n=m.name; l=t.reshape(-1); vc=n in('PH_MAU','PH_DEN')
        p=P[lv[l]][:,[0,2,1]]*np.array([1,1,-1]); q=np.round(p/6*32767).astype(np.int16); nn=N[l][:,[0,2,1]]*np.array([1,1,-1]); nq=np.round(nn*127).astype(np.int8)
        u1=np.stack([U1[l][:,0],1-U1[l][:,1]],-1); uq=np.round(np.clip(u1,0,1)*65535).astype(np.uint16)
        cols=[q,nq,uq]; 
        if vc: cq=np.round(np.clip(C[l][:,:3],0,1)*65535).astype(np.uint16); cols.append(cq)
        else: u0=U0[l]*np.array([1,1]); u0=np.stack([u0[:,0],1-u0[:,1]],-1).astype(np.float32); cols.append(np.round(u0*4096).astype(np.int32))
        key=np.concatenate([c.astype(np.int64) for c in cols],1); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); tot+=len(ix)
        pad=lambda a,w:np.concatenate([a,np.zeros((len(a),w),a.dtype)],1)
        at={'POSITION':view(pad(q[ix],1),5122,'VEC3',True,mm=([float(x)/32767 for x in q[ix].min(0)],[float(x)/32767 for x in q[ix].max(0)])),'NORMAL':view(pad(nq[ix],1),5120,'VEC3',True),'TEXCOORD_1':view(uq[ix],5123,'VEC2',True)}
        if vc: at['COLOR_0']=view(pad(cq[ix],1),5123,'VEC3',True); at['TEXCOORD_0']=at['TEXCOORD_1']
        else: at['TEXCOORD_0']=view(u0[ix],5126,'VEC2')
        idx=inv.astype(np.uint16 if len(ix)<65536 else np.uint32); ia=view(idx,5123 if idx.dtype==np.uint16 else 5125,'SCALAR',target=34963)
        # accessor min/max cua so nguyen chuan hoa phai la gia tri goc
        J['accessors'][at['POSITION']]['min']=[int(x) for x in q[ix].min(0)]; J['accessors'][at['POSITION']]['max']=[int(x) for x in q[ix].max(0)]
        J['materials'].append({'name':n,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.8},'doubleSided':n=='PH_MAU'}); J['meshes'].append({'name':n,'primitives':[{'attributes':at,'indices':ia,'material':len(J['materials'])-1}]})
        J['nodes'].append({'name':'PHONG_'+n,'mesh':len(J['meshes'])-1,'scale':[6,6,6]}); J['scenes'][0]['nodes'].append(len(J['nodes'])-1); print(n,len(t),len(ix))
while len(B)%4: B.append(0)
J['buffers'][0]['byteLength']=len(B); js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
out=REPO+'/public/models/room_dong_duong.glb'; open(out,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+bytes(B)); print(tot,(28+len(js)+len(B))//1024,'KB')

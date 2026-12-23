"""xuat_do_ban.py — nuong bong khe (AO) theo dinh + bong tiep xuc xuong mat ban cho do bay tren ban, roi ghi do_ban.glb
va do_ban_bong.webp (2x2 o: TRA, THAM_HIEM / DEN, SO_TAY; phu 0,40 m)."""
import os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work')
import bpy,numpy as np,json,struct
from PIL import Image
from scipy import ndimage as nd
bpy.ops.wm.open_mainfile(filepath=WORK+'/do_ban.blend'); J0=json.load(open(WORK+'/do_ban.json')); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=int(sys.argv[1]) if len(sys.argv)>1 else 128; sc.cycles.use_denoising=False
CUM=['TRA','THAM_HIEM','DEN','SO_TAY']; MO=['KIM','KINH_DEN','KINH_LUP','LUA']; VI={'TRA':(0,0),'THAM_HIEM':(2,0),'DEN':(0,2),'SO_TAY':(2,2)}
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.light_settings.distance=.16
tr=bpy.data.materials.new('t'); tr.use_nodes=True
g=lambda c,a,n,t=np.float32:(lambda v:(c.foreach_get(a,v),v.reshape(-1,n) if n>1 else v)[1])(np.empty(len(c)*n,t))
for n in MO: bpy.data.objects[n].hide_render=True
for n in CUM: bpy.data.objects[n].location=(*VI[n],0)
bpy.context.view_layer.update()
def nuong(V,uv,W,F=None,kieu='AO'):
    q=bpy.data.meshes.new('do'); q.from_pydata([tuple(v) for v in V],[],F or [(3*i,3*i+1,3*i+2) for i in range(len(V)//3)]); l=q.uv_layers.new(name='LM'); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel()); o=bpy.data.objects.new('DO',q); sc.collection.objects.link(o); mt=bpy.data.materials.new('do'); mt.use_nodes=True; q.materials.append(mt); im=bpy.data.images.new('LM',W,W,float_buffer=True,alpha=False); nn=mt.node_tree.nodes.new('ShaderNodeTexImage'); nn.image=im; mt.node_tree.nodes.active=nn
    for f in('diffuse','glossy','transmission','shadow'): setattr(o,'visible_'+f,False)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bk=sc.render.bake; bk.use_pass_direct,bk.use_pass_indirect,bk.use_pass_color=True,False,False; bpy.ops.object.bake(type=kieu,margin=0,use_clear=True); A=np.empty(W*W*4,np.float32); im.pixels.foreach_get(A); bpy.data.objects.remove(o); return A.reshape(W,W,4)[...,0]
# 1. bong tiep xuc xuong ban
K=.40; W=512; Vb=[(VI[n][0]+K*(x-.5),VI[n][1]+K*(y-.5),.0004) for n in CUM for x,y in((0,0),(1,0),(1,1),(0,1))]; Ub=[((i%2+x)/2,(1-i//2+y)/2) for i in range(4) for x,y in((0,0),(1,0),(1,1),(0,1))]; Fb=[tuple(range(4*i,4*i+4)) for i in range(4)]; a=nuong(Vb,Ub,W,Fb)
# bong nang theo dung huong den chinh trong tro choi (-42, 48, -26): khong can bong thoi gian thuc o goc ban
from mathutils import Vector
l=bpy.data.lights.new('s','SUN'); l.energy=1; l.angle=.10; lo=bpy.data.objects.new('s',l); lo.rotation_euler=Vector((42,-26,-48)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo); w.node_tree.nodes['Background'].inputs[1].default_value=0
n_=nuong(Vb,Ub,W,Fb,'DIFFUSE'); n_=n_/np.percentile(n_,98); bpy.data.objects.remove(lo); w.node_tree.nodes['Background'].inputs[1].default_value=1; print('nang',np.percentile(n_,[2,20,50,98])); a=np.clip(a,0,1)*(.42+.58*np.clip(n_,0,1))
s=nd.gaussian_filter(np.clip((1-a)*1.04-.035,0,1),1.3)[::-1]; e=np.ones((W//2,W//2)); y,x=np.mgrid[0:W//2,0:W//2]/(W/2-1)-.5; e=np.clip((.5-np.hypot(x,y))/.10,0,1); s=s*np.tile(e,(2,2)); im=np.zeros((W,W,4),np.uint8); im[...,:3]=(14,7,4); im[...,3]=(np.clip(s,0,.92)*255).astype(np.uint8); Image.fromarray(im).save(REPO+'/public/assets/materials/do_ban_bong.webp',quality=80,method=6,exact=True)
# 2. mat ban de che AO tu duoi
bpy.ops.mesh.primitive_plane_add(size=12,location=(3,3,0)); bpy.context.object.data.materials.append(tr)
J={'asset':{'version':'2.0','generator':'do_ban.py'},'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[{}]}; B=bytearray()
def view(a,ct,ty,norm=False,target=34962,mm=None):
    while len(B)%4: B.append(0)
    off=len(B); b=a.tobytes(); B.extend(b); J['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(b),'target':target,**({'byteStride':a.strides[0]} if target==34962 else {})}); ac={'bufferView':len(J['bufferViews'])-1,'componentType':ct,'count':len(a),'type':ty}
    if norm: ac['normalized']=True
    if mm: ac['min'],ac['max']=mm
    J['accessors'].append(ac); return len(J['accessors'])-1
pad=lambda a,w:np.concatenate([a,np.zeros((len(a),w),a.dtype)],1); tt=0; Q=.25
for n in CUM+MO:
    ob=bpy.data.objects[n]; me=ob.data; me.calc_loop_triangles(); P=g(me.vertices,'co',3); lv=g(me.loops,'vertex_index',1,np.int32); N=g(me.corner_normals,'vector',3); U=g(me.uv_layers['UVMap'].data,'uv',2); C=g(me.color_attributes['Col'].data,'color',4); T=g(me.loop_triangles,'loops',3,np.int32).reshape(-1); ao=np.ones(len(lv),np.float32)
    if n in CUM:
        ls=g(me.polygons,'loop_start',1,np.int32); lt=g(me.polygons,'loop_total',1,np.int32); ce=g(me.polygons,'center',3); sm=g(me.polygons,'use_smooth',1,bool); pi=np.repeat(np.arange(len(ls)),lt); p=P[lv]; d=ce[pi]-p; L=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; p=p+np.where(sm[pi][:,None],0,d/L*np.minimum(L*.2,.003))+N*.0005+np.array([*VI[n],0])
        key=np.concatenate([lv[:,None],np.round(N*40).astype(np.int64)],1); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); p,nn=p[ix],N[ix]; m=len(ix); h=np.where(np.abs(nn[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]); u=np.cross(h,nn); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(nn,u); e=.0001; V=np.stack([p+u*e,p-u*e*.5+v*e*.87,p-u*e*.5-v*e*.87],1).reshape(-1,3); W=int(np.ceil(np.sqrt(m)))*2; cx=(np.arange(m)%(W//2))*2; cy=(np.arange(m)//(W//2))*2; uv=np.stack([np.stack([cx+.02,cy+.02],1),np.stack([cx+1.98,cy+.02],1),np.stack([cx+.02,cy+1.98],1)],1).reshape(-1,2)/W
        ao=nuong(V,uv,W)[cy,cx][inv]; print(n,'AO',np.percentile(ao,[5,50,95]))
    ob.location=(0,0,0); l=T; q=np.round(P[lv[l]][:,[0,2,1]]*[1,1,-1]/Q*32767).astype(np.int16); nq=np.round(N[l][:,[0,2,1]]*[1,1,-1]*127).astype(np.int8); c=C[l].copy(); c[:,:3]*=(.22+.78*np.clip(ao[l],0,1))[:,None]; cq=np.round(np.concatenate([np.sqrt(np.clip(c[:,:3],0,1)),c[:,3:4]],1)*255).astype(np.uint8); uq=np.round(np.clip(np.stack([U[l][:,0],1-U[l][:,1]],-1),0,1)*65535).astype(np.uint16)
    k=np.concatenate([x.astype(np.int64) for x in(q,nq,cq,uq)],1); _,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1).astype(np.uint16); assert len(ix)<65536; tt+=len(l)//3
    at={'POSITION':view(pad(q[ix],1),5122,'VEC3',True,mm=([int(x) for x in q[ix].min(0)],[int(x) for x in q[ix].max(0)])),'NORMAL':view(pad(nq[ix],1),5120,'VEC3',True),'COLOR_0':view(cq[ix],5121,'VEC4',True),'TEXCOORD_0':view(uq[ix],5123,'VEC2',True)}; ia=view(inv,5123,'SCALAR',target=34963)
    mn='BAN_KINH' if 'KINH' in n else 'BAN_LUA' if n=='LUA' else 'BAN_DO'
    if not any(m['name']==mn for m in J['materials']): J['materials'].append({'name':mn,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.4}})
    J['meshes'].append({'name':n,'primitives':[{'attributes':at,'indices':ia,'material':[m['name'] for m in J['materials']].index(mn)}]}); t=[0,0,0]
    if n=='KIM': x,y,z=J0['KIM']; t=[x,z,-y]
    J['nodes'].append({'name':n,'mesh':len(J['meshes'])-1,'scale':[Q]*3,'translation':t}); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
while len(B)%4: B.append(0)
J['buffers'][0]['byteLength']=len(B); js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); out=REPO+'/public/models/do_ban.glb'
open(out,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+bytes(B)); print('tris',tt,(28+len(js)+len(B))//1024,'KB',J0)

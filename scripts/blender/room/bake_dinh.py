"""bake_dinh.py — nuong anh sang vao tung dinh cho do vat nho (sach, binh, canh chop, cay, den): khong loang lo nhu
anh lightmap do phan giai thap. Moi goc mat co mot tam giac do ti hon dat cach mat that 2 mm; vat phang thi lui ve
giua mat de khong lay nham bong o khe. Chay: python3 bake_dinh.py ngay|dem <so mau>. Ghi WORK/dinh_<k>.npy (theo loop)"""
import os,sys,time
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); sys.path[:0]=[REPO+'/scripts/blender/room']
import bpy,numpy as np
k,sp=sys.argv[1],int(sys.argv[2]); t0=time.time()
bpy.ops.wm.open_mainfile(filepath=WORK+'/room.blend'); import light; light.setup(k=='dem')
sc=bpy.context.scene; sc.cycles.samples=sp; sc.cycles.use_denoising=False; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=5; sc.cycles.sample_clamp_indirect=4; sc.cycles.caustics_reflective=False
me=bpy.data.objects['DO_VAT'].data; g=lambda c,a,n,t=np.float32:(lambda v:(c.foreach_get(a,v),v.reshape(-1,n) if n>1 else v)[1])(np.empty(len(c)*n,t))
co=g(me.vertices,'co',3); lv=g(me.loops,'vertex_index',1,np.int32); N=g(me.corner_normals,'vector',3); ls=g(me.polygons,'loop_start',1,np.int32); lt=g(me.polygons,'loop_total',1,np.int32); ce=g(me.polygons,'center',3); sm=g(me.polygons,'use_smooth',1,bool)
pi=np.repeat(np.arange(len(ls)),lt); P=co[lv]; d=ce[pi]-P; L=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; P=P+np.where(sm[pi][:,None],0,d/L*np.minimum(L*.18,.012))+N*.002
key=np.concatenate([np.round(P*2000),np.round(N*60)],1).astype(np.int64); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); p,n=P[ix],N[ix]; m=len(ix); print('goc',len(P),'diem do',m)
a=np.where(np.abs(n[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]); u=np.cross(a,n); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(n,u); e=.0004
V=np.stack([p+u*e,p-u*e*.5+v*e*.87,p-u*e*.5-v*e*.87],1).reshape(-1,3).astype(np.float32); q=bpy.data.meshes.new('do'); q.vertices.add(3*m); q.vertices.foreach_set('co',V.ravel()); q.loops.add(3*m); q.loops.foreach_set('vertex_index',np.arange(3*m,dtype=np.int32)); q.polygons.add(m); q.polygons.foreach_set('loop_start',np.arange(0,3*m,3,dtype=np.int32)); q.update(calc_edges=True); q.validate()
# moi tam giac mot o 2x2 diem anh
W=int(np.ceil(np.sqrt(m)))*2; cx=(np.arange(m)%(W//2))*2; cy=(np.arange(m)//(W//2))*2; uv=np.stack([np.stack([cx-.5,cy-.5],1),np.stack([cx+4.5,cy-.5],1),np.stack([cx-.5,cy+4.5],1)],1).reshape(-1,2)
uv=np.stack([np.stack([cx+.02,cy+.02],1),np.stack([cx+1.98,cy+.02],1),np.stack([cx+.02,cy+1.98],1)],1).reshape(-1,2)/W; l=q.uv_layers.new(name='LM'); l.data.foreach_set('uv',uv.astype(np.float32).ravel())
o=bpy.data.objects.new('DO',q); bpy.context.collection.objects.link(o); mt=bpy.data.materials.new('do'); mt.use_nodes=True; q.materials.append(mt); im=bpy.data.images.new('LM',W,W,float_buffer=True,alpha=False); nd=mt.node_tree.nodes.new('ShaderNodeTexImage'); nd.image=im; mt.node_tree.nodes.active=nd
for f in('diffuse','glossy','transmission','shadow','volume_scatter'): setattr(o,'visible_'+f,False)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bk=sc.render.bake; bk.use_pass_direct=True; bk.use_pass_indirect=True; bk.use_pass_color=False
bpy.ops.object.bake(type='DIFFUSE',margin=0,use_clear=True); A=np.empty(W*W*4,np.float32); im.pixels.foreach_get(A); A=A.reshape(W,W,4)[...,:3]
r=A[cy,cx]; print('den tuyen',(r.max(1)<=0).mean(),'phan vi',np.percentile(r.mean(1),[5,25,50,75,95,99.5])); np.save(f'{WORK}/dinh_{k}.npy',r[inv]); print('XONG',k,W,time.time()-t0)

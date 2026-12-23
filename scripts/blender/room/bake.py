import os
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import bpy,sys,time,numpy as np; sys.path[:0]=[REPO+'/scripts/blender/room',REPO+'/scripts/textures',REPO+'/scripts/wheel']
k,N,sp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); t=time.time()
bpy.context.preferences.filepaths.use_scripts_auto_execute=False; bpy.ops.wm.open_mainfile(filepath=WORK+'/room.blend'); import light; light.setup(k=='dem')
sc=bpy.context.scene; sc.cycles.samples=sp; sc.cycles.use_denoising=False; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=5; sc.cycles.sample_clamp_indirect=6; sc.cycles.caustics_reflective=False
o=bpy.data.objects['PHONG']; im=bpy.data.images.new('LM',N,N,float_buffer=True,alpha=False); 
for m in o.data.materials:
    n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
o.data.uv_layers.active=o.data.uv_layers['LM']
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
bpy.ops.object.bake(type='DIFFUSE',margin=6,margin_type='EXTEND',use_clear=True)
a=np.empty(N*N*4,np.float32); im.pixels.foreach_get(a); np.save(f'{WORK}/lm_{k}.npy',a.reshape(N,N,4)[...,:3]); print('XONG',k,time.time()-t,a.reshape(-1,4)[:,:3].max(0),np.percentile(a.reshape(-1,4)[:,:3],[50,90,99],0))

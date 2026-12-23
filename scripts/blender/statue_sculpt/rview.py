from paths import HI, OUT, REPO, WORK
import bpy, math, numpy as np
from mathutils import Vector
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,rough=.6,metal=0.):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    return m
def mk(name,V,F,m=None,smooth=True):
    me=bpy.data.meshes.new(name); F=[[int(i) for i in f if i>=0] for f in F]
    me.from_pydata([tuple(v) for v in V],[],F); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def render(path,center,size,views=((0,8),(35,10),(90,8),(180,8)),res=500,samples=24,cols=None,sun=3.2):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
    sc.view_settings.view_transform='AgX' if False else 'Standard'
    sc.render.resolution_x=res; sc.render.resolution_y=res; sc.render.film_transparent=False
    w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.68,.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=size
    L=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); L.data.energy=sun; L.data.angle=.05; sc.collection.objects.link(L)
    from PIL import Image
    ims=[]
    c=Vector(center); dist=size*3
    for k,(az,el) in enumerate(views):
        a=math.radians(az);e=math.radians(el)
        d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
        cam.location=c+d*dist; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        l=Vector((math.sin(a-0.75),-math.cos(a-0.75),.95)); L.rotation_euler=(-l).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{WORK}/_v{k}_{__import__('os').getpid()}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(sc.render.filepath).convert('RGB'))
    cols=cols or len(ims); rows=-(-len(ims)//cols); S=Image.new('RGB',(cols*res,rows*res))
    for k,i in enumerate(ims): S.paste(i,((k%cols)*res,(k//cols)*res))
    S.save(path,quality=90)
    for o in(cam,L): bpy.data.objects.remove(o)

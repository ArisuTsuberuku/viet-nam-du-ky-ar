import os
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import bpy,sys,math; sys.path[:0]=[REPO+'/scripts/blender/room',REPO+'/scripts/textures',REPO+'/scripts/wheel']
from mathutils import Vector
a=sys.argv; bpy.ops.wm.open_mainfile(filepath='room.blend'); import light; light.setup(a[1]=='dem')
sc=bpy.context.scene; c=bpy.data.cameras.new('c'); c.angle=math.radians(78); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); sc.camera=o
sc.render.resolution_x=800; sc.render.resolution_y=450; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=float(a[3]) if len(a)>3 else 0
for i,(p,t) in enumerate([((2.6,-2.6,2.5),(-1.2,1.2,.7)),((-2.6,2.6,2.3),(1.2,-1.4,.8))]):
    o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{WORK}/{a[2]}{i}.png'; bpy.ops.render.render(write_still=True)

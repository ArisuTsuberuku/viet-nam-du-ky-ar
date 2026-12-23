"""prev.py — xem nhanh can phong bang Cycles: python3 prev.py ngay|dem <tien to> [goc,goc...]"""
import os,sys,math
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); sys.path[:0]=[REPO+'/scripts/blender/room']
import bpy
from mathutils import Vector
a=sys.argv; bpy.ops.wm.open_mainfile(filepath=WORK+'/room.blend'); import light; light.setup(a[1]=='dem')
sc=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); sc.camera=o
sc.render.resolution_x=960; sc.render.resolution_y=540; sc.cycles.samples=int(os.environ.get('SP','32')); sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=float(os.environ.get('EV','0'))
V={'ke':((0,.4,1.7),(0,3.4,1.5),62),'keg':((-.9,2.1,1.5),(-.95,3.4,1.35),50),'cua':((1.4,.4,1.6),(-3.5,0,1.7),62),'cuag':((-1.2,0.2,1.7),(-3.5,1.02,1.6),60),'goc':((-1.0,-1.0,1.8),(3.2,3.2,1.2),66),'nam':((0,.4,1.6),(0,-3.4,1.5),66),'dong':((-1,0,1.7),(3.4,0,1.7),80),'tu':((.1,-1.6,1.35),(0,-3.3,1.05),52)}
for k in (a[3] if len(a)>3 else ','.join(V)).split(','):
    p,t,f=V[k]; o.location=p; c.angle=math.radians(f); o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{WORK}/{a[2]}_{k}.png'; bpy.ops.render.render(write_still=True)

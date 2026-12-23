import bpy,math
from mathutils import Vector
def setup(night=False):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.75,.88,1,1) if not night else (.10,.16,.32,1); bg.inputs[1].default_value=1.2 if not night else .10
    E=lambda n:bpy.data.materials[n].node_tree.nodes['EM'].inputs[1]
    E('PH_NGOAI').default_value=5.0 if not night else .10; E('PH_DEN').default_value=.9 if not night else 9.
    def lamp(t,n,loc,rot=None,**k):
        d=bpy.data.lights.new(n,t); [setattr(d,a,b) for a,b in k.items()]; o=bpy.data.objects.new(n,d); o.location=loc; bpy.context.collection.objects.link(o)
        if rot is not None: o.rotation_euler=Vector(rot).to_track_quat('-Z','Y').to_euler()
        return o
    if not night:
        lamp('SUN','nang',(0,0,5),(.80,-.36,-.62),energy=11,angle=math.radians(1.2),color=(1,.88,.68))
        for c in(-2.05,0,2.05): lamp('AREA','cs',(-3.62,c,1.7),(1,0,-.12),energy=95,shape='RECTANGLE',size=1.1,size_y=2.6,color=(.86,.94,1))
        lamp('AREA','tran',(0,0,4.0),(0,0,-1),energy=70,shape='SQUARE',size=5,color=(1,.93,.82))
    else:
        for i,(x,y) in enumerate(((-2.35,2.35),(2.35,2.35),(-2.35,-2.35),(2.35,-2.35))): lamp('POINT','dl',(x,y,2.55),energy=26,shadow_soft_size=.22,color=[(1,.42,.26),(1,.72,.32),(.62,1,.80),(1,.55,.66)][i])
        for x in(-.8,.8): lamp('POINT','db',(x,-3.24,1.22),energy=16,shadow_soft_size=.08,color=(1,.70,.36))
        lamp('AREA','ban',(0,0,3.6),(0,0,-1),energy=62,shape='DISK',size=.9,color=(1,.78,.50))
        for c in(-2.05,0,2.05): lamp('AREA','cs',(-3.62,c,1.7),(1,0,-.35),energy=11,shape='RECTANGLE',size=1.1,size_y=2.6,color=(.42,.58,1))

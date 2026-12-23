"""canh.py — dung canh roi ket xuat: cua so nhin ra Ho Guom va 4 buc tranh phong canh treo tuong.
Moi canh lay khoi dia danh cua chinh tro choi, dat vao troi, nuoc, cay va suong xa; tranh duoc loc net co o tranh_ve.py.
Chay: python3 canh.py <ten canh> [mau]   (ten: ngoai, ho_guom, ha_long, hoi_an, hue)"""
import os,sys,math,random
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import bpy,bmesh
from mathutils import Vector,Matrix,noise
K=sys.argv[1]; SP=int(sys.argv[2]) if len(sys.argv)>2 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; R=random.Random(11)
def lin(h):
    f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4); return tuple(f(int(h[i:i+2],16)/255) for i in(1,3,5))
SAN=set()
def khoi(name,loc=(0,0,0),s=1,rz=0):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{REPO}/public/models/landmarks/{name}.glb'); n=[o for o in bpy.data.objects if o not in a]
    M=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(s,4)
    for o in n:
        if o.parent is None: o.matrix_world=M@o.matrix_world
    SAN.update(m for o in n if o.type=='MESH' for m in o.data.materials); bpy.context.view_layer.update(); return n
def mat(n,c,rough=.8,spec=.3,var=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if var:
        nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=var; r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72
        r.color_ramp.elements[0].color=(*[x*.55 for x in c],1); r.color_ramp.elements[1].color=(*[min(1,x*1.5) for x in c],1); g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'],t.inputs['Vector']); nt.links.new(t.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
def nuoc(z,c,size=600,rough=.08,song=.05,k=1.2,cat=None):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); o=bpy.context.object; m=mat('nuoc',c,rough,.5); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=k; t.inputs['Detail'].default_value=3
    g=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(1,.35,1); nt.links.new(g.outputs['Position'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs['Vector'])
    b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=song; nt.links.new(t.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); o.data.materials.append(m); return o
def tan_cay(n=3,seed=0):
    """tan la: qua cau nhieu lop, mep la gon"""
    bm=bmesh.new(); r=random.Random(seed)
    for _ in range(n*4):
        a=r.uniform(0,6.28); h=r.uniform(-.25,.55); d=r.uniform(.1,.62)*(1-abs(h)*.6); s=r.uniform(.32,.55); q=bmesh.ops.create_icosphere(bm,subdivisions=4,radius=s,matrix=Matrix.Translation((d*math.cos(a),d*math.sin(a),h)))
        for v in q['verts']:
            p=v.co*7; v.co+=Vector((noise.noise(p),noise.noise(p+Vector((9,0,0))),noise.noise(p+Vector((0,9,0)))))*.10
    me=bpy.data.meshes.new('tan'); bm.to_mesh(me); bm.free(); return me
GREEN=[lin(h) for h in('#5d7f2f','#6f9238','#46692a','#83a045','#557a3b')]
def rung(pts,seed=1,mau=GREEN,flat=1.0):
    ms=[tan_cay(3,seed+i) for i in range(4)]; mt=[mat(f'la{seed}{i}',c,.7,.25,2.2) for i,c in enumerate(mau)]; th=mat('than',lin('#4a3a2a'))
    r=random.Random(seed)
    for (x,y,z,s) in pts:
        me=r.choice(ms).copy(); me.materials.clear(); me.materials.append(r.choice(mt)); o=bpy.data.objects.new('c',me); sc.collection.objects.link(o); o.location=(x,y,z+s*.95); o.scale=(s*r.uniform(.9,1.15),s*r.uniform(.9,1.15),s*r.uniform(.8,1.1)*flat); o.rotation_euler=(0,0,r.uniform(0,6.28)); me.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=s*.07,depth=s,location=(x,y,z+s*.4)); bpy.context.object.data.materials.append(th)
def suong(col,d,cap=.92):
    """suong xa: tron moi vat lieu voi mau chan troi theo khoang cach toi may anh"""
    for m in bpy.data.materials:
        if not m.use_nodes or m in SAN: continue   # khoi o gan, la cay co lo thung: khong phu suong
        nt=m.node_tree; out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not out or not out.inputs[0].links: continue
        src=out.inputs[0].links[0].from_socket; cd=nt.nodes.new('ShaderNodeCameraData'); mt=nt.nodes.new('ShaderNodeMath'); mt.operation='DIVIDE'; nt.links.new(cd.outputs['View Distance'],mt.inputs[0]); mt.inputs[1].default_value=-d
        ex=nt.nodes.new('ShaderNodeMath'); ex.operation='EXPONENT'; nt.links.new(mt.outputs[0],ex.inputs[0]); sb=nt.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; sb.inputs[0].default_value=1; nt.links.new(ex.outputs[0],sb.inputs[1]); mn=nt.nodes.new('ShaderNodeMath'); mn.operation='MINIMUM'; mn.inputs[1].default_value=cap; nt.links.new(sb.outputs[0],mn.inputs[0])
        lp=nt.nodes.new('ShaderNodeLightPath'); ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; nt.links.new(mn.outputs[0],ml.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'],ml.inputs[1])
        e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ml.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
def troi(top,mid,hor,may=.0,scale=2.6,seed=0,strength=1.0):
    """troi chuyen mau theo do cao, co may"""
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; bg.inputs[1].default_value=strength
    tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(*hor,1); e[1].position=.75; e[1].color=(*top,1); q=e.new(.18); q.color=(*mid,1); nt.links.new(sx.outputs[2],r.inputs[0])
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.6); mp.inputs['Location'].default_value=(seed,seed*1.7,0); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.55; nt.links.new(mp.outputs[0],n.inputs['Vector'])
    c=nt.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position=.50; c.color_ramp.elements[1].position=.68; nt.links.new(n.outputs[0],c.inputs[0]); m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=may; nt.links.new(c.outputs[0],m.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[7].default_value=(1,.97,.92,1); nt.links.new(m.outputs[0],mx.inputs[0]); nt.links.new(r.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],bg.inputs[0])
def nang(d,e,c,ang=1.5):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=math.radians(ang); o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def may_anh(p,t,W,H,fov,sy=0,dof=None):
    c=bpy.data.cameras.new('c'); c.angle=math.radians(fov); c.shift_y=sy; c.clip_end=5000; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof[0]; c.dof.aperture_fstop=dof[1]
    sc.render.resolution_x=W; sc.render.resolution_y=H
def nui_da(x,y,z,r,h,seed,m):
    """dao da voi: tru doc, vach thang, dinh tron, cay phu"""
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
    for v in bm.verts:
        p=v.co.copy(); q=Vector((p.x*1.5+seed,p.y*1.5,p.z*.7)); k=max(0,p.z); rr=(1-k**4.2*.72)*(1+.42*noise.noise(q)+.20*noise.noise(q*2.7)+.10*noise.noise(q*6)+.05*noise.noise(q*13)); v.co=Vector((p.x*rr,p.y*rr,(abs(p.z)**.62*(1 if p.z>0 else -1))*(1+.42*noise.noise(Vector((p.x*1.7+seed,p.y*1.7,3)))+.14*noise.noise(Vector((p.x*5+seed,p.y*5,3))))))
    me=bpy.data.meshes.new('d'); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); o=bpy.data.objects.new('d',me); sc.collection.objects.link(o); o.location=(x,y,z); o.scale=(r,r*.85,h); o.rotation_euler=(0,0,seed)
def da_mat(rock,gr):
    m=mat('da',rock,.9,.2); nt=m.node_tree; b=nt.nodes['Principled BSDF']; g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'],s.inputs[0]); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.55; n.inputs['Detail'].default_value=8; nt.links.new(g.outputs['Position'],n.inputs['Vector'])
    a=nt.nodes.new('ShaderNodeMath'); a.operation='ADD'; nt.links.new(s.outputs[2],a.inputs[0]); nt.links.new(n.outputs[0],a.inputs[1]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.55; r.color_ramp.elements[0].color=(*rock,1); r.color_ramp.elements[1].position=.80; r.color_ramp.elements[1].color=(*gr,1); q=r.color_ramp.elements.new(.45); q.color=(*[x*.5 for x in rock],1); nt.links.new(a.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); return m
def bbox(ns): 
    P=[o.matrix_world@Vector(c) for o in ns if o.type=='MESH' for c in o.bound_box]; return Vector(map(min,*P)),Vector(map(max,*P))
sc.render.engine='CYCLES'; sc.cycles.samples=SP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.45
if K in('ngoai','ho_guom'):
    s=9.0; g=khoi('ha_noi_l3',(0,0,0),s,0); mn,mx=bbox(g); print('bbox',mn,mx)
    # mat nuoc cua khoi: do bang tia tu tren xuong o goc khoi
    dg=bpy.context.evaluated_depsgraph_get(); z=sc.ray_cast(dg,Vector((mn.x+.25*s/9,mn.y+.25,mx.z+5)),Vector((0,0,-1)))[1].z; print('nuoc z',z)
    nuoc(z+.02,lin('#3f6a55'),900,.10,.10,1.6)
    B=[]; r=random.Random(3)
    if K=='ngoai':
        # phong o tang hai, nhin ve huong -X; toa do canh: mat nuoc z0, thap cach 42 m
        for i in range(150): a=r.uniform(-1.15,1.15); d=r.uniform(74,104); B.append((-d*math.cos(a),d*math.sin(a)*1.1,z-.4,r.uniform(5.5,9.5)))
        for i in range(12): a=r.uniform(.5,1.2)*r.choice((-1,1)); d=r.uniform(40,60); B.append((-d*math.cos(a),d*math.sin(a),z-.3,r.uniform(4,6)))
        for o in g:
            if o.parent is None: o.matrix_world=Matrix.Translation((-27,-1.7,0))@Matrix.Rotation(math.radians(108),4,'Z')@Matrix.Translation((0,0,0))@o.matrix_world
        rung(B,5); troi(lin('#6fa9d8'),lin('#a9cfe6'),lin('#e6ead8'),.75,2.4,3.1); nang((.80,-.36,-.62),4.2,(1,.93,.80)); suong(lin('#cfe0dc'),420,.5)
        ez=z+5.2; may_anh((.5,0,ez),(-10,0,ez),1300,800,2*math.degrees(math.atan(5.2/5.6)),.7/10.4)
    else:
        for i in range(120): a=r.uniform(-1.2,1.2); d=r.uniform(58,92); B.append((d*math.sin(a),d*math.cos(a),z-1.2,r.uniform(3.6,6.2)))
        rung(B,5,[lin(h) for h in('#6d8a35','#8a9a3c','#4f6f2c','#a58f3a','#5d7f3b')]); troi(lin('#7fb3d6'),lin('#d8dcc4'),lin('#f6dfae'),.7,2.2,1.3); nang((.45,.75,-.6),4.0,(1,.88,.66)); nang((-.75,.25,-.5),2.0,(1,.86,.62)); suong(lin('#ecdcb4'),330,.6)
        may_anh((-10.5,-22,z+2.6),(-.6,0,z+2.75),1280,768,36)
elif K=='ha_long':
    m=da_mat(lin('#7d8078'),lin('#2f5a26')); m2=da_mat(lin('#7f9490'),lin('#3f6f4a')); nuoc(0,lin('#2f6f6c'),3000,.07,.10,.5)
    for i,(x,y,r0,h) in enumerate(((-26,40,8,17),(-14,52,6,12),(9,60,7,19),(21,48,9,14),(33,64,9,22),(-40,66,12,24),(-3,86,10,20),(17,96,10,25),(-24,100,13,27),(46,92,12,22),(-62,110,14,27),(3,130,13,30),(38,140,14,30))): nui_da(x,y,-1,r0,h,i*3.7+1,m if y<70 else m2)
    # thuyen buom canh doi
    go=mat('go',lin('#5a3118'),.6); vai=mat('vai',lin('#b0482a'),.85,.2,3)
    def thuyen(x,y,s,rz):
        M=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(s,4)
        bm=bmesh.new(); n=14; L=[]
        for i in range(n+1):
            t=i/n*2-1; w=.62*(1-abs(t)**3.0); zt=.42+.42*abs(t)**2.4; L.append([bm.verts.new((t*2.6,-w,zt)),bm.verts.new((t*2.35,-w*.7,-.05)),bm.verts.new((t*2.35,w*.7,-.05)),bm.verts.new((t*2.6,w,zt))])
        for a,b in zip(L,L[1:]):
            for k in range(3): bm.faces.new((a[k],b[k],b[k+1],a[k+1]))
            bm.faces.new((a[3],b[3],b[0],a[0]))
        me=bpy.data.meshes.new('th'); bm.to_mesh(me); bm.free(); me.materials.append(go); me.transform(M); sc.collection.objects.link(bpy.data.objects.new('th',me))
        for x0,h,w in((-1.75,2.5,.78),(.0,3.7,1.08),(1.85,2.3,.72)):
            bm=bmesh.new(); G=[]
            for i in range(9):
                v=i/8; ww=w*(.62+.55*math.sin(math.pi*(.18+.62*v))); G.append([bm.verts.new((x0+(u/6-.42)*ww*1.5+.22*v*w,.10+.30*math.sin(math.pi*u/6)*math.sin(math.pi*min(1,v+.15)),.62+v*h)) for u in range(7)])
            for a,b in zip(G,G[1:]):
                for k in range(6): bm.faces.new((a[k],a[k+1],b[k+1],b[k]))
            me=bpy.data.meshes.new('bu'); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(vai); me.transform(M); sc.collection.objects.link(bpy.data.objects.new('bu',me))
            for i in range(1,8): 
                v=i/8; ww=w*(.62+.55*math.sin(math.pi*(.18+.62*v))); bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.022,depth=ww*1.5); o=bpy.context.object; o.matrix_world=M@Matrix.Translation((x0+.08*ww+.22*v*w,.02,.62+v*h))@Matrix.Rotation(math.pi/2,4,'Y'); o.data.materials.append(go)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.04,depth=h+.7); o=bpy.context.object; o.matrix_world=M@Matrix.Translation((x0,.06,.3+(h+.7)/2)); o.data.materials.append(go)
    thuyen(-5.6,25,1.15,24); thuyen(8.8,46,1.15,-28); thuyen(-20,60,1.1,12)
    troi(lin('#6d9fc4'),lin('#f2b877'),lin('#f79a4a'),.8,2.0,4.4); nang((-.62,-.55,-.36),4.2,(1,.78,.52)); nang((.4,.7,-.5),.9,(.7,.85,1)); suong(lin('#f0c79a'),300,.66); may_anh((0,-6,4.6),(.6,30,7.0),1280,768,46)
elif K=='hoi_an':
    s=9; g=khoi('da_nang_l3',(0,0,0),s,0); mn,mx=bbox(g); dg=bpy.context.evaluated_depsgraph_get(); z=sc.ray_cast(dg,Vector((mn.x*.12+mx.x*.0,mn.y+.4,mx.z+5)),Vector((0,0,-1)))[1].z; nuoc(z+.01,lin('#3a6f63'),400,.08,.12,2.0)
    r=random.Random(5); rung([(r.uniform(-34,34),r.uniform(13,30),z,r.uniform(3,5.5)) for _ in range(46)],9); troi(lin('#5c7fb4'),lin('#e8b48c'),lin('#f6c27c'),.6,2.2,2.2); nang((-.6,.35,-.45),3.6,(1,.76,.5)); suong(lin('#efc79c'),260,.45); may_anh((-1.5,-19.5,z+3.6),(.2,0,z+2.5),960,768,36)
elif K=='hue':
    s=9; g=khoi('hue_l3',(0,0,0),s,0); mn,mx=bbox(g); dg=bpy.context.evaluated_depsgraph_get(); z=sc.ray_cast(dg,Vector((mn.x+.6,mn.y+.9,mx.z+5)),Vector((0,0,-1)))[1].z; bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,z-.03)); bpy.context.object.data.materials.append(mat('co',lin('#7d9a45'),.95,.1,.8))
    r=random.Random(6); rung([(r.uniform(-34,34),r.uniform(12,30),z,r.uniform(3,5.5)) for _ in range(50)],3); troi(lin('#5f9ad0'),lin('#bcd9ea'),lin('#f2ead0'),.85,2.4,6.2); nang((.55,.5,-.6),4.6,(1,.92,.78)); suong(lin('#dfe6dc'),300,.5); may_anh((-7.5,-20,z+4.6),(.2,0,z+2.3),960,768,38)
sc.render.filepath=f'{WORK}/canh_{K}.png'; bpy.ops.render.render(write_still=True); print('XONG',K)

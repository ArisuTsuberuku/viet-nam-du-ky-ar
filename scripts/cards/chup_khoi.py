"""Chup khoi 3D bang Cycles lam hinh the choi. --tat-ca: chup du 102 hinh nho va 56 hinh lon.
python scripts/cards/chup_khoi.py --out <thu muc> [--spp 48] ten:url:kieu[:mau] ...   kieu = hero | nho"""
import sys,os,math,time,bpy
from mathutils import Vector
a=sys.argv[1:]; out=a[a.index('--out')+1]; spp=int(a[a.index('--spp')+1]) if '--spp' in a else 48
jobs=[x for x in a if '|' in x]; os.makedirs(out,exist_ok=True)
def tat_ca():
    import json
    R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); B=json.load(open(f'{R}/data/board_graph.json',encoding='utf-8')); M=json.load(open(f'{R}/data/landmark_models_manifest.json',encoding='utf-8')); C=B['meta']['clusters']; T=[]; J=[]
    nhat=lambda c,k:'#%02x%02x%02x'%tuple(round(int(c[i:i+2],16)*k+b*(1-k)) for i,b in zip((1,3,5),(255,246,228))); MI={'bac':'#d9a441','trung':'#e07a5f','nam':'#4fb0c6'}
    for n in B['nodes']:
        if n['type']!='province': J.append(f"{n['id']}_h|{R}/public/{M['specials'][n['id']]['url'][2:]}|hero|{nhat(MI.get(n.get('region'),'#d9a441'),.42)}"); continue
        k=C[n['cluster']]['color']
        for st in n['stages']:
            m=st['modelKey']; u=f'{R}/public/models/landmarks/{m}.glb'; T.append(f'{m}|{u}|nho|{nhat(k,.25)}')
            if st['stage']==3: J.append(f'{m}_h|{u}|hero|{nhat(k,.42)}')
    return T+J
if '--tat-ca' in a: jobs+=tat_ca()
lin=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
hx=lambda c:[lin(int(c[i:i+2],16)/255) for i in(1,3,5)]
def sun(rot,e,ang,col=(1,1,1)): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=ang; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(v) for v in rot]; bpy.context.scene.collection.objects.link(o)
def nap(url):
    bpy.ops.import_scene.gltf(filepath=url,import_webp_texture=True) if 'import_webp_texture' in bpy.ops.import_scene.gltf.get_rna_type().properties else bpy.ops.import_scene.gltf(filepath=url)
    for m in bpy.data.materials:     # nhan mau dinh (bong tiep xuc) vao mau goc
        if not m.use_nodes or m.get('ok'): continue
        m['ok']=1; nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not b: continue
        if m.use_backface_culling and b.inputs['Alpha'].links:     # Cycles ve ca mat sau: chu ten san bay hai mat se chong len nhau
            o_=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); g_=nt.nodes.new('ShaderNodeNewGeometry'); t_=nt.nodes.new('ShaderNodeBsdfTransparent'); x_=nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(g_.outputs['Backfacing'],x_.inputs[0]); nt.links.new(o_.inputs['Surface'].links[0].from_socket,x_.inputs[1]); nt.links.new(t_.outputs[0],x_.inputs[2]); nt.links.new(x_.outputs[0],o_.inputs['Surface'])
        ob=next((o for o in bpy.data.objects if o.type=='MESH' and any(s.material==m for s in o.material_slots)),None)
        if not ob or not ob.data.color_attributes: continue
        s=b.inputs['Base Color']; v=nt.nodes.new('ShaderNodeVertexColor'); v.layer_name=ob.data.color_attributes[0].name
        if any(n.type=='VERTEX_COLOR' and n is not v for n in nt.nodes): continue
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1.
        if s.links: nt.links.new(s.links[0].from_socket,x.inputs[6])
        else: x.inputs[6].default_value=s.default_value[:]
        nt.links.new(v.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],s)
def chup(ten,url,kieu,mau,az=24,el=23):
    t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; nap(url)
    P=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); c=(lo+hi)/2
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.72,.84,1,1); bg.inputs[1].default_value=.75
    sun((48,0,38),3.6,.05,(1,.93,.82)); sun((62,0,-120),.7,.6,(.75,.85,1))
    k=hx(mau) if mau else (.8,.78,.72); g=bpy.data.materials.new('nen'); g.use_nodes=True; b=g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=[*k,1]; b.inputs['Roughness'].default_value=.9
    # phong nen cong (cyclorama)
    R=6.; n=16; V=[]; F=[]; y1=c.y+5.; prof=[(c.y-14,lo.z)]+[(y1+R*math.sin(q*math.pi/2/n),lo.z+R-R*math.cos(q*math.pi/2/n)) for q in range(n+1)]+[(y1+R,lo.z+30)]
    d=Vector((math.sin(math.radians(az)),-math.cos(math.radians(az)),0))
    for x in(-40,40): V+=[(x,y,z) for y,z in prof]
    m=len(prof); F=[(i,i+1,m+i+1,m+i) for i in range(m-1)]; me=bpy.data.meshes.new('n'); me.from_pydata(V,[],F); me.shade_smooth(); me.materials.append(g); o=bpy.data.objects.new('n',me); o.rotation_euler=(0,0,math.radians(az)); sc.collection.objects.link(o)
    cam=bpy.data.cameras.new('c'); cam.lens=70; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
    e=math.radians(el); D=Vector((d.x*math.cos(e),d.y*math.cos(e),math.sin(e))); co.rotation_euler=(-D).to_track_quat('-Z','Y').to_euler()
    hero=kieu=='hero'; W,H=(1120,1080) if hero else (400,300); sc.render.resolution_x=W; sc.render.resolution_y=H; bpy.context.view_layer.update()
    # can khung: thu moi goc hop, lui may cho vua
    Q=co.rotation_euler.to_matrix().inverted(); tanx=18/cam.lens*(1 if W>=H else W/H); tany=tanx*H/W; lim=.93 if hero else .97; limy=.80 if hero else .95; best=0; 
    for it in range(3):
        X=[Q@(p-c) for p in P]; best=max(max(abs(q.x)/(tanx*lim)+q.z,abs(q.y)/(tany*limy)+q.z) for q in X); mx=[(q.y/(best-q.z)) for q in X]; my=(max(mx)+min(mx))/2; nx=[(q.x/(best-q.z)) for q in X]; mxx=(max(nx)+min(nx))/2; c=c+co.rotation_euler.to_matrix()@Vector((mxx*best,my*best,0))
    co.location=c+D*best+ (co.rotation_euler.to_matrix()@Vector((0,best*tany*(-.05 if hero else 0),0)))
    if hero: cam.dof.use_dof=True; cam.dof.focus_distance=best-.1; cam.dof.aperture_fstop=.9*70/50
    sc.render.engine='CYCLES'; sc.cycles.samples=spp if hero else max(16,spp//2); sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=6; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.55; sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'{out}/{ten}.png'; bpy.ops.render.render(write_still=True); print(ten,round(time.time()-t,1),'s',flush=True)
for j in jobs:
    p=j.split('|'); chup(p[0],p[1],p[2],p[3] if len(p)>3 and p[3] else None,*(float(v) for v in p[4].split(',')) if len(p)>4 else ())

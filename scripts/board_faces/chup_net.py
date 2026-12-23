"""Chụp khối địa danh nhìn gần ngang để làm tranh khắc trên mặt ô.
Mỗi khối ra 3 ảnh PNG: <mã>_s (sáng tối), <mã>_n (pháp tuyến), <mã>_d (độ sâu).
python scripts/board_faces/chup_net.py --out <thư mục> [ma_khoi:az:el ...]"""
import sys, os, math, time, json, bpy
from mathutils import Vector
A = sys.argv[1:]; OUT = A[A.index('--out') + 1]; os.makedirs(OUT, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
KHOI = json.load(open(os.path.join(os.path.dirname(__file__), 'tranh.json'), encoding='utf-8'))['tranh']
only = [x for x in A[A.index('--out') + 2:]]
W, H = 1120, 800

def emission(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], o.inputs[0])
    nt.links.new(build(nt), e.inputs[0]); return m

def vmath(nt, op, a, b):
    n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = op; nt.links.new(a, n.inputs[0]); n.inputs[1].default_value = b; return n.outputs[0]

def shoot(code, az, el):
    t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=f'{ROOT}/public/models/landmarks/{code}.glb')
    P = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == 'MESH' for c in o.bound_box]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .55
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 4.2; l.angle = .03; o = bpy.data.objects.new('s', l); o.rotation_euler = (math.radians(50), 0, math.radians(az - 48)); sc.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el); D = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); q = co.rotation_euler.to_matrix(); qi = q.inverted()
    X = [qi @ (p - c) for p in P]; x0, x1 = min(p.x for p in X), max(p.x for p in X); y0, y1 = min(p.y for p in X), max(p.y for p in X)
    cam.ortho_scale = max((x1 - x0) * 1.04, (y1 - y0) * 1.06 * W / H); r = max((hi - lo).length, 1)
    top = y1 + .03 * (y1 - y0)                                   # canh theo đáy: phần thừa để ở phía trên
    cy = y0 + cam.ortho_scale * H / W / 2 - .01 * (y1 - y0); cy = max(cy, top - cam.ortho_scale * H / W / 2) if cam.ortho_scale * H / W < (y1 - y0) else cy
    co.location = c + q @ Vector(((x0 + x1) / 2, cy, 0)) + D * r * 2; cam.clip_end = r * 6; cam.clip_start = .001
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.engine = 'CYCLES'; sc.cycles.max_bounces = 3; sc.cycles.use_denoising = True; sc.cycles.samples = 20; sc.view_settings.view_transform = 'Standard'
    sc.render.filepath = f'{OUT}/{code}_s.png'; bpy.ops.render.render(write_still=True)
    sc.cycles.use_denoising = False; sc.cycles.samples = 6; sc.view_settings.view_transform = 'Raw'
    def nrm(nt):
        g = nt.nodes.new('ShaderNodeNewGeometry'); return vmath(nt, 'ADD', vmath(nt, 'MULTIPLY', g.outputs['Normal'], (.5, .5, .5)), (.5, .5, .5))
    def dep(nt):
        g = nt.nodes.new('ShaderNodeCameraData'); m = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(g.outputs['View Z Depth'], m.inputs[0]); m.inputs[1].default_value = r * 1.2; m.inputs[2].default_value = r * 2.8; return m.outputs[0]
    for suf, fn in (('n', nrm), ('d', dep)):
        bpy.context.view_layer.material_override = emission(suf, fn); sc.render.image_settings.color_depth = '16'
        sc.render.filepath = f'{OUT}/{code}_{suf}.png'; bpy.ops.render.render(write_still=True)
    print(code, round(time.time() - t, 1), 's', flush=True)

for x in KHOI:
    code, az, el = x['khoi'], x.get('az', 22), x.get('el', 9)
    if only and code not in only: continue
    shoot(code, az, el)

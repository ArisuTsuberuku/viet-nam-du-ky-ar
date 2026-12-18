"""
Thư viện dựng mô hình 3D Blender 5.1.2 (Headless bpy) chuẩn Smooth Stylized Diorama
cho Việt Nam Du Ký AR:
- Áp dụng Bevel (1-2 segments) + Shade Smooth + Weighted Normals (tương thích Blender 5.x,
  không gọi use_auto_smooth đã bỏ từ Blender 4.1+).
- Tạo khung node chuẩn: BASE_TERRAIN, GEAR_MECHANISM, LED_RING, SHADOW_DECAL,
  STAGE_1, STAGE_2, STAGE_3, ANCHOR_TOKEN_0..3.
"""
import bpy
import bmesh
import math


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pbr_mat(
    name,
    base_color=(0.8, 0.8, 0.8, 1.0),
    roughness=0.5,
    metallic=0.0,
    emission=(0.0, 0.0, 0.0, 1.0),
    emission_strength=0.0,
):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        nodes.clear()
        bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
        out = nodes.new(type="ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def apply_smooth_diorama(obj, bevel_width=0.012, segments=1):
    """
    Áp dụng thuật toán Bevel + Smooth Shading + Weighted Normals
    giúp mép công trình bo mượt tự nhiên mà không tốn nhiều polygon.
    """
    if obj.type != "MESH":
        return

    mesh = obj.data
    for poly in mesh.polygons:
        poly.use_smooth = True

    if bevel_width > 0 and segments >= 1:
        bevel = obj.modifiers.new(name="DioramaBevel", type="BEVEL")
        bevel.width = bevel_width
        bevel.segments = segments
        bevel.limit_method = "ANGLE"
        bevel.angle_limit = math.radians(32.0)
        bevel.harden_normals = False

    wn = obj.modifiers.new(name="DioramaWeightedNormal", type="WEIGHTED_NORMAL")
    wn.mode = "FACE_AREA"
    wn.weight = 50
    wn.keep_sharp = False


def link_to_parent(obj, parent):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent


def create_empty(name, location=(0.0, 0.0, 0.0), parent=None):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.2
    empty.location = location
    link_to_parent(empty, parent)
    return empty


def create_box(
    name,
    size=(1.0, 1.0, 1.0),
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat=None,
    parent=None,
    bevel=0.012,
    segments=1,
):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    apply_smooth_diorama(obj, bevel_width=bevel, segments=segments)
    return obj


def create_cylinder(
    name,
    radius1=0.5,
    radius2=0.5,
    depth=1.0,
    vertices=16,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat=None,
    parent=None,
    bevel=0.01,
    segments=1,
):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=vertices,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
    )
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    apply_smooth_diorama(obj, bevel_width=bevel, segments=segments)
    return obj


def create_torus_ring(name, major_r=0.95, minor_r=0.035, major_seg=24, minor_seg=6, z=0.14, mat=None, parent=None):
    bm = bmesh.new()
    for i in range(major_seg):
        theta = (2.0 * math.pi * i) / major_seg
        cx, cy = math.cos(theta), math.sin(theta)
        for j in range(minor_seg):
            phi = (2.0 * math.pi * j) / minor_seg
            r = major_r + minor_r * math.cos(phi)
            vx = r * cx
            vy = r * cy
            vz = z + minor_r * math.sin(phi)
            bm.verts.new((vx, vy, vz))
    bm.verts.ensure_lookup_table()
    for i in range(major_seg):
        ni = (i + 1) % major_seg
        for j in range(minor_seg):
            nj = (j + 1) % minor_seg
            v1 = bm.verts[i * minor_seg + j]
            v2 = bm.verts[ni * minor_seg + j]
            v3 = bm.verts[ni * minor_seg + nj]
            v4 = bm.verts[i * minor_seg + nj]
            bm.faces.new((v1, v2, v3, v4))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def create_gear(name, radius=0.82, teeth=12, thickness=0.06, z=0.04, mat=None, parent=None):
    """Tạo vành bánh răng cơ khí ROKR Fortune Quest gọn tam giác nhưng bắt sáng tốt."""
    bm = bmesh.new()
    pts = []
    steps = teeth * 2
    for i in range(steps):
        a0 = (2.0 * math.pi * i) / steps
        a1 = (2.0 * math.pi * (i + 0.65)) / steps
        r = radius + (0.09 if i % 2 == 0 else -0.02)
        pts.append((r * math.cos(a0), r * math.sin(a0)))
        pts.append((r * math.cos(a1), r * math.sin(a1)))

    bot_verts = [bm.verts.new((x, y, z)) for (x, y) in pts]
    top_verts = [bm.verts.new((x, y, z + thickness)) for (x, y) in pts]
    bm.faces.new(list(reversed(bot_verts)))
    bm.faces.new(top_verts)
    n = len(pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((bot_verts[i], bot_verts[ni], top_verts[ni], top_verts[i]))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def build_tile_chassis(root_name, terrain_color, accent_color=(0.35, 0.22, 0.12, 1.0)):
    """
    Khởi tạo khung đế cơ khí chuẩn cho 1 ô đất danh thắng:
    Tâm mặt đáy tại (0, 0, 0), chứa đủ các node bắt buộc theo Spec GĐ-3.
    """
    root = create_empty(root_name, (0.0, 0.0, 0.0))

    mat_wood = make_pbr_mat("MAT_WOOD_BASE", (0.28, 0.17, 0.09, 1.0), roughness=0.55, metallic=0.05)
    mat_brass = make_pbr_mat("MAT_BRASS_GEAR", (0.83, 0.65, 0.24, 1.0), roughness=0.28, metallic=0.88)
    mat_terrain = make_pbr_mat("MAT_TERRAIN_TOP", terrain_color, roughness=0.72, metallic=0.02)
    mat_led = make_pbr_mat(
        "MAT_LED_RING",
        (0.2, 0.75, 0.95, 1.0),
        roughness=0.25,
        metallic=0.1,
        emission=(0.2, 0.75, 0.95, 1.0),
        emission_strength=1.5,
    )
    mat_shadow = make_pbr_mat("MAT_SHADOW_DECAL", (0.03, 0.04, 0.06, 1.0), roughness=0.95)

    # 1. BASE_TERRAIN
    base_group = create_empty("BASE_TERRAIN", (0.0, 0.0, 0.0), parent=root)
    create_cylinder(
        "BASE_WOOD_PLINTH",
        radius1=0.98,
        radius2=0.94,
        depth=0.12,
        vertices=16,
        location=(0.0, 0.0, 0.06),
        mat=mat_wood,
        parent=base_group,
        bevel=0.015,
        segments=1,
    )
    create_cylinder(
        "BASE_TERRAIN_CAP",
        radius1=0.88,
        radius2=0.86,
        depth=0.06,
        vertices=16,
        location=(0.0, 0.0, 0.14),
        mat=mat_terrain,
        parent=base_group,
        bevel=0.012,
        segments=1,
    )

    # 2. GEAR_MECHANISM
    create_gear(
        "GEAR_MECHANISM",
        radius=0.95,
        teeth=12,
        thickness=0.05,
        z=0.02,
        mat=mat_brass,
        parent=root,
    )

    # 3. LED_RING
    create_torus_ring(
        "LED_RING",
        major_r=0.90,
        minor_r=0.025,
        major_seg=20,
        minor_seg=6,
        z=0.145,
        mat=mat_led,
        parent=root,
    )

    # 4. SHADOW_DECAL
    create_cylinder(
        "SHADOW_DECAL",
        radius1=1.05,
        radius2=1.05,
        depth=0.005,
        vertices=14,
        location=(0.0, 0.0, 0.003),
        mat=mat_shadow,
        parent=root,
        bevel=0.0,
        segments=0,
    )

    # 5. STAGE_1, STAGE_2, STAGE_3 Empty containers
    stage1 = create_empty("STAGE_1", (0.0, 0.0, 0.0), parent=root)
    stage2 = create_empty("STAGE_2", (0.0, 0.0, 0.0), parent=root)
    stage3 = create_empty("STAGE_3", (0.0, 0.0, 0.0), parent=root)

    # 6. ANCHOR_TOKEN_0..3 (đặt trên vành ngoài đế để quân cờ đứng gọn gàng)
    anchors = [
        (-0.62, -0.62, 0.17),
        (0.62, -0.62, 0.17),
        (0.62, 0.62, 0.17),
        (-0.62, 0.62, 0.17),
    ]
    for idx, pos in enumerate(anchors):
        create_empty(f"ANCHOR_TOKEN_{idx}", pos, parent=root)

    return root, stage1, stage2, stage3


def export_glb(filepath):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_normals=True,
        export_materials="EXPORT",
    )

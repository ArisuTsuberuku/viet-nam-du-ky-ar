"""Rút lưới của 3 mẫu Sketchfab có giấy phép mở thành prop0..2.npz (chạy 1 lần trước figs/props)."""
from paths import HI, OUT, REPO, WORK
import bpy, numpy as np
SF = REPO / "art" / "imports" / "sketchfab"
SRC = ("prop_bac_ho_bust/08d6a987c39b4bc0849f3be7e274dc97.glb", "prop_tran_hung_dao/fd66a9b3221f4711bd9e3d4120250af4.glb", "prop_bodhisattva_cma/1a57a0d6609145b486ed5b1d3e9ec7fb.glb")
for i, rel in enumerate(SRC):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(SF / rel))
    bpy.context.view_layer.update()
    verts, faces, n = [], [], 0
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        me, M = o.data, np.array(o.matrix_world)
        v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        me.calc_loop_triangles()
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
        verts.append(v); faces.append(t.reshape(-1, 3) + n); n += len(v)
    np.savez(WORK / f"prop{i}.npz", V=np.concatenate(verts), F=np.concatenate(faces))
    print("OK", rel, n)

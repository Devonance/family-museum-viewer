"""One leather loafer and a sock, fitted to the walking body -> assets/models/shoe.glb (src/body.js mirrors it for the other foot).
usage: blender -b --disable-autoexec source/bk/loafer/loafer.blend --python tools/shoes.py
The shape is a CC0 loafer from BlenderKit; its printed cloth is left out: plain colours per part, the leather grain comes from assets/tex."""
import bpy, math, numpy as np; from pathlib import Path; from mathutils import Vector
M = Path(__file__).resolve().parent.parent; o = bpy.data.objects["ManLoafers_left"]; me = o.data; W = o.matrix_world.copy()
P = np.array([W @ v.co for v in me.vertices]); uv = me.uv_layers[0].data
toe_up = P[P[:, 1] > np.percentile(P[:, 1], 80), 2].max(); heel_up = P[P[:, 1] < np.percentile(P[:, 1], 20), 2].max(); s = 1 if toe_up < heel_up else -1        # the low end is the toe, and it has to point to +y
P[:, 0] *= s; P[:, 1] *= s; lo, hi = P.min(0), P.max(0); k = .29 / (hi[1] - lo[1]); P = (P - [(lo[0] + hi[0]) / 2, lo[1], lo[2]]) * k + [-.203, -.066, 0]
for v, p in zip(me.vertices, P): v.co = p
o.matrix_world.identity(); o.parent = None
col = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER"); UP, TRIM, SOLE, LINE = (.30, .135, .062, 1), (.16, .068, .032, 1), (.022, .017, .014, 1), (.34, .2, .11, 1)
for f in me.polygons:
    f.use_smooth = True; u = np.mean([uv[i].uv[:] for i in f.loop_indices], 0); x, y = u[0], 1 - u[1]; z = np.mean([P[i][2] for i in f.vertices])
    c = UP if x > .39 and y < .57 and not (x > .77 and .22 < y < .41) and not (x < .64 and y > .36 + (x - .4) * .85) else SOLE if z < .024 or f.normal.z * 1 < -.6 and z < .03 else LINE if (x < .38 and y < .4) or (x > .77 and .22 < y < .41) or x < .21 else TRIM
    for i in f.loop_indices: col.data[i].color = c
mat = bpy.data.materials.new("leather"); me.materials.clear(); me.materials.append(mat)
bpy.context.view_layer.objects.active = o; d = o.modifiers.new("d", "DECIMATE"); d.ratio = .6
n, V_, F_ = 24, [], []                                          # the sock: from inside the shoe up into the trouser leg
for j in range(9):
    t = j / 8; z = .045 + .075 * t; r = (.034, .043 - .006 * t); c = (-.203 + .006 * t, .004 + .004 * t)
    V_ += [(c[0] + r[0] * math.cos(2 * math.pi * i / n), c[1] + r[1] * math.sin(2 * math.pi * i / n), z) for i in range(n)]
F_ = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(8) for i in range(n)]
sm = bpy.data.meshes.new("sock"); sm.from_pydata(V_, [], F_); u = sm.uv_layers.new(); [setattr(u.data[l], "uv", (math.atan2(V_[sm.loops[l].vertex_index][1], V_[sm.loops[l].vertex_index][0] + .2) * .045, V_[sm.loops[l].vertex_index][2])) for l in range(len(sm.loops))]
for f in sm.polygons: f.use_smooth = True
so = bpy.data.objects.new("sock", sm); bpy.context.collection.objects.link(so); sm.materials.append(bpy.data.materials.new("knit"))
bpy.ops.object.select_all(action="DESELECT"); o.name = "shoe"; o.select_set(True); so.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(M / "assets/models/shoe.glb"), export_format="GLB", use_selection=True, export_apply=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="PLACEHOLDER", export_yup=True)
print("SHOE", s, k, P.min(0), P.max(0))

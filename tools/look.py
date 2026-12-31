"""Contact sheet of models: blender -b --python tools/look.py -- out.png name name ..."""
import sys, bpy, math, numpy as np; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from bl import M
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; x = 0; H = 0
for n in a[1:]:
    d = np.load(M / f"source/npz/{n}.npz"); me = bpy.data.meshes.new(n); w = np.ptp(d["p"][:, 0]) / 2 + .15; x += w; p = d["p"]; me.from_pydata(np.stack([p[:, 0] + x, -p[:, 2], p[:, 1] - min(0, p[:, 1].min())], 1).tolist(), [], d["t"].tolist()); x += w; H = max(H, np.ptp(p[:, 1]))
    me.normals_split_custom_set_from_vertices(np.stack([d["n"][:, 0], -d["n"][:, 2], d["n"][:, 1]], 1).tolist())
    for c in d["col"]: m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .45; me.materials.append(m)
    me.polygons.foreach_set("material_index", d["m"].astype(np.int32)); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=60); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .55, .6, 1)
l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy = 500; l.data.size = 3; l.location = (x / 2 - 2, -5, 5); l.rotation_euler = (.8, 0, -.3); sc.collection.objects.link(l)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.ortho_scale = max(x, (H + .3) * 1.8) + .2; c.location = (x / 2, -12, H / 2 + 2.2); c.rotation_euler = (math.radians(80), 0, 0)
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.render.resolution_x = 1600; sc.render.resolution_y = max(420, int(1600 * (H + .4) / c.data.ortho_scale)); sc.view_settings.view_transform = "AgX"
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; sc.cycles.device = "GPU"; sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True)

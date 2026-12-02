import bpy, sys, math, numpy as np
npz_path, out_png = sys.argv[sys.argv.index('--') + 1:][:2]
ob = bpy.data.objects['voxel_thin_decimate']
if ob.name not in bpy.context.view_layer.objects:
    bpy.context.scene.collection.objects.link(ob)
ob.location = (0, 0, 0)
ob.color = (0.75, 0.75, 0.75, 1)
d = np.load(npz_path)
offset = d['offset']; L0 = float(d['L0'])
n = 0
for k in d.files:
    if not (k.startswith('line') or k.startswith('loop')): continue
    X = d[k] - offset
    cu = bpy.data.curves.new(k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.12 * L0; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(X) - 1)
    for i, p in enumerate(X):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    co = bpy.data.objects.new(k, cu); bpy.context.scene.collection.objects.link(co)
    co.color = (1.0, 0.1, 0.1, 1); n += 1
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_object_outline = False
sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'
if sc.world is None: sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = False; sc.world.color = (1, 1, 1)
sc.render.resolution_x = sc.render.resolution_y = 2000
cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
bb = np.array([v[:] for v in ob.bound_box]); c = bb.mean(0); span = (bb.max(0) - bb.min(0))
cam.location = (c[0], c[1] - 5.0, c[2]); cam.rotation_euler = (math.radians(90), 0, 0); cam_data.ortho_scale = max(span[0], span[2]) * 1.1
sc.render.filepath = out_png; bpy.ops.render.render(write_still=True)
print(f"LINES drawn {n}, L0 {L0:.4f}, saved {out_png}")

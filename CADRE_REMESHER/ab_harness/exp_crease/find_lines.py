"""Test 2: draw the fold lines the finder keeps on a sculpt, no engine involved.

blender -b --factory-startup --python find_lines.py -- <ref_world.obj> <out_prefix> <quads> <threshold,threshold,...> [px]
Writes <out_prefix>_th<T>_<view>.png for views threeq, front, back, and <out_prefix>.json (line counts and lengths).
env: QCREASE_RATIO, QCREASE_MINLEN as in crease_test.py
"""
import bpy, bmesh, os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from ab_common import *
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import crease_test

a = args_after_dashes()
ref, prefix, quads = a[0], a[1], int(a[2])
ths = [float(x) for x in a[3].split(',')]
px = int(a[4]) if len(a) > 4 else 800

clear_scene()
verts, faces = read_obj(ref)
bvh = BVHTree.FromPolygons(verts, faces)
surf = obj_from_pydata('sculpt', verts, faces); bpy.context.view_layer.update()
for p in surf.data.polygons:
    p.use_smooth = True
surf.color = (0.80, 0.82, 0.86, 1)
bm = bmesh.new(); bm.from_mesh(surf.data)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_shadows = False; sh.show_cavity = True
sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = False; sc.world.color = (1, 1, 1)
V = np.array(verts); lo, hi = V.min(0), V.max(0); c = Vector(0.5 * (lo + hi)); size = float(np.linalg.norm(hi - lo))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 0.85; cam.data.clip_end = size * 10
sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = px
VIEWS = {'threeq': Vector((0.7, -1, 0.35)).normalized(), 'front': Vector((0, -1, 0)), 'back': Vector((0, 1, 0))}

report = {}
for th in ths:
    crease_test.TH = th
    chains, L0, ncand = crease_test.find(bm, bvh, quads)
    bm.verts.ensure_lookup_table()
    cu = bpy.data.curves.new(f'lines{th}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.10 * L0; cu.bevel_resolution = 2
    for length, chain in chains:
        X = np.array([bm.verts[v].co[:] for v in chain])
        for _ in range(10):
            X[1:-1] = 0.25 * X[:-2] + 0.5 * X[1:-1] + 0.25 * X[2:]
            for i in range(1, len(X) - 1):
                hit = bvh.find_nearest(Vector(X[i]))
                if hit[0] is not None:
                    X[i] = hit[0]
        sp = cu.splines.new('POLY'); sp.points.add(len(X) - 1)
        for i, x in enumerate(X):
            sp.points[i].co = (x[0], x[1], x[2], 1.0)
    ob = bpy.data.objects.new(f'lines{th}', cu); sc.collection.objects.link(ob); ob.color = (1.0, 0.12, 0.05, 1)
    for name, d in VIEWS.items():
        cam.location = c + d * size * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f"{prefix}_th{int(th)}_{name}.png"
        bpy.ops.render.render(write_still=True)
    ob.hide_render = True
    report[str(int(th))] = {'fold_points': ncand, 'lines': len(chains), 'lengths': [round(float(l), 1) for l, _ in chains],
                            'total': round(float(sum(l for l, _ in chains)), 1)}
    print("FINDLINES", os.path.basename(ref), th, report[str(int(th))]['lines'], report[str(int(th))]['total'])
json.dump(report, open(prefix + '.json', 'w'), indent=1)

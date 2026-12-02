"""Per-change tests for Quadre 0.4.12.   blender -b --factory-startup --python fix_tests.py -- <src dir> <test> [<test> ...]"""
import sys, os, math, traceback
a = sys.argv[sys.argv.index('--') + 1:]
src, tests = a[0], a[1:]
sys.dont_write_bytecode = True
sys.path.insert(0, src)
import bpy, bmesh, mathutils
import numpy as np
from collections import Counter
import quadre
quadre.register()

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if hasattr(bpy.types.Scene, 'kb_quadre'): quadre.unregister()
    quadre.register()

def monkey(name="Suzanne", levels=2):
    bpy.ops.mesh.primitive_monkey_add()
    ob = bpy.context.active_object
    ob.name = name
    m = ob.modifiers.new("s", 'SUBSURF'); m.levels = levels
    bpy.ops.object.modifier_apply(modifier=m.name)
    return ob

def run(ob, count=1000, sx=False, sy=False):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    p = bpy.context.scene.kb_quadre
    p.quad_count = count; p.symmetry_x = sx; p.symmetry_y = sy
    before = set(o.name for o in bpy.data.objects)
    try: r = bpy.ops.quadre.cleanup()
    except Exception as e: r = f"RAISED {e}"
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o.name not in before and o.type == 'MESH']
    return r, (new[0] if new else None)

def size_of(ob):
    cs = [ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
    return max(max(c[i] for c in cs) - min(c[i] for c in cs) for i in range(3))

def surface_error(orig, res):
    """max and mean world distance from the result's vertices to the original's surface, in shape sizes"""
    dg = bpy.context.evaluated_depsgraph_get()
    oe = orig.evaluated_get(dg)
    inv = orig.matrix_world.inverted()
    size = size_of(orig)
    ds = []
    for v in res.data.vertices:
        w = res.matrix_world @ v.co
        ok, loc, n, i = oe.closest_point_on_mesh(inv @ w)
        ds.append(((orig.matrix_world @ loc) - w).length / size)
    return round(max(ds), 4), round(sum(ds) / len(ds), 4)

def seam(me):
    c = Counter(k for p in me.polygons for k in p.edge_keys)
    areas = np.array([p.area for p in me.polygons])
    return dict(faces=len(me.polygons), open_edges=sum(1 for v in c.values() if v == 1), non_manifold=sum(1 for v in c.values() if v > 2),
                collapsed=int((areas < 1e-3 * float(np.median(areas))).sum()), tris=sum(1 for p in me.polygons if len(p.vertices) == 3))

def rot_deg(ob):
    return tuple(round(math.degrees(x), 1) for x in ob.rotation_euler)

def T1():
    print("\n== T1 parented, delta-transformed and quaternion objects land on the original")
    cases = []
    def plain(ob): pass
    def parented(ob):
        bpy.ops.object.empty_add(location=(5, 0, 0)); par = bpy.context.active_object
        par.scale = (2, 2, 2); par.rotation_euler = (0, 0, math.radians(90)); ob.parent = par
    def own(ob):
        ob.location = (1, 2, 3); ob.rotation_euler = (0.3, 0.2, 1.0); ob.scale = (1.5, 1.5, 1.5)
    def delta(ob):
        ob.delta_location = (2, 0, 0); ob.delta_rotation_euler = (0, 0, math.radians(45)); ob.delta_scale = (0.5, 0.5, 0.5)
    def quat(ob):
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = mathutils.Euler((0.4, 0.1, 0.9)).to_quaternion(); ob.location = (0, 3, 0)
    def axis(ob):
        ob.rotation_mode = 'AXIS_ANGLE'; ob.rotation_axis_angle = (1.0, 0.0, 0.0, 1.0); ob.location = (0, -3, 0)
    for name, setup in (("plain", plain), ("parented", parented), ("own transform", own), ("delta transform", delta), ("quaternion mode", quat), ("axis-angle mode", axis)):
        reset(); ob = monkey("S"); setup(ob); bpy.context.view_layer.update()
        r, res = run(ob, 1000)
        print(f"T1 {name}: {r} faces {len(res.data.polygons) if res else None} surface error (max, mean) {surface_error(ob, res) if res else None} result rotation {rot_deg(res) if res else None} scale {tuple(round(x, 3) for x in res.scale) if res else None} parent {res.parent.name if res and res.parent else None}")

def T2():
    print("\n== T2 symmetry follows the shape's own axes")
    for name, rot, sx, sy in (("unturned, X", 0, True, False), ("turned 90 about Z, X", 90, True, False), ("turned 30 about Z, X", 30, True, False), ("turned 90 about Z, X + Y", 90, True, True)):
        reset(); ob = monkey("R"); ob.rotation_euler = (0, 0, math.radians(rot)); bpy.context.view_layer.update()
        r, res = run(ob, 1000, sx=sx, sy=sy)
        print(f"T2 {name}: {r} surface error (max, mean) {surface_error(ob, res) if res else None} result rotation {rot_deg(res) if res else None} seam {seam(res.data) if res else None}")

def T3():
    print("\n== T3 small shapes with symmetry")
    for scale in (1.0, 0.3, 0.1, 0.03, 0.005):
        for sx in (True, False):
            reset(); ob = monkey("Z"); ob.scale = (scale,) * 3; bpy.ops.object.transform_apply(scale=True)
            r, res = run(ob, 1500, sx=sx)
            print(f"T3 size {size_of(ob):.4f} {'X' if sx else 'no symmetry'}: {r} {seam(res.data) if res else None} surface error {surface_error(ob, res) if res else None}")

def T3u():
    print("\n== T3u a small shape by unapplied scale (object scale 0.005), X")
    reset(); ob = monkey("U"); ob.scale = (0.005,) * 3; bpy.context.view_layer.update()
    r, res = run(ob, 1500, sx=True)
    print(f"T3u: {r} {seam(res.data) if res else None} surface error {surface_error(ob, res) if res else None}")

def T8():
    print("\n== T8 names")
    reset(); ob = monkey('Tête "A" 形')
    r, res = run(ob, 800)
    files = sorted(f for f in os.listdir(bpy.app.tempdir) if f.endswith('.obj'))
    print(f"T8: {r} result {res.name if res else None}; temp OBJ files: {files}")

for t in tests:
    try: globals()[t]()
    except Exception: traceback.print_exc()
print("\nFIX TESTS DONE")

"""Student-path test for a Quadre zip: fresh Blender user folders, Install from Disk, then the button on class shapes.
blender -b --python student_path_test.py -- <zip> [<blend>::<object>::<count>::<sym> ...]
"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
zip_path, specs = a[0], a[1:]

print("SP ext dir:", bpy.utils.user_resource('EXTENSIONS'))
print("SP addons before:", [k for k in bpy.context.preferences.addons.keys() if 'quadre' in k])
t0 = time.time()
r = bpy.ops.extensions.package_install_files(filepath=zip_path, repo='user_default', enable_on_install=True)
print(f"SP install result: {r} in {time.time()-t0:.1f}s")
mani = os.path.join(bpy.utils.user_resource('EXTENSIONS'), 'user_default', 'quadre', 'blender_manifest.toml')
ver = next((l.strip() for l in open(mani)) if os.path.exists(mani) else [], None) if False else None
if os.path.exists(mani):
    ver = [l.strip() for l in open(mani) if l.startswith('version')][0]
print("SP installed manifest:", ver)
print("SP addons after:", [k for k in bpy.context.preferences.addons.keys() if 'quadre' in k])
print("SP operator present:", hasattr(bpy.ops, 'quadre') and 'cleanup' in dir(bpy.ops.quadre))
print("SP panel props present:", hasattr(bpy.context.scene, 'kb_quadre'))

def np_boundary(me):
    import numpy as np
    n = len(me.loops)
    vi = np.empty(n, dtype=np.int32); me.loops.foreach_get('vertex_index', vi)
    ls = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('loop_start', ls)
    lt = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('loop_total', lt)
    nxt = np.arange(n) + 1
    ends = ls + lt - 1
    nxt[ends] = ls
    a, b = vi, vi[nxt]
    e = np.sort(np.stack([a, b], 1), 1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    return int((cnt == 1).sum()), int((cnt > 2).sum())

def unhide_all(ob):
    def walk(lc):
        lc.exclude = False
        lc.hide_viewport = False
        lc.collection.hide_viewport = False
        for c in lc.children: walk(c)
    walk(bpy.context.view_layer.layer_collection)
    ob.hide_viewport = False; ob.hide_render = False
    try: ob.hide_set(False)
    except Exception: pass

def edge_report(me):
    from collections import Counter
    c = Counter()
    for p in me.polygons:
        for k in p.edge_keys:
            c[k] += 1
    return sum(1 for v in c.values() if v == 1), sum(1 for v in c.values() if v > 2)

for spec in specs:
    blend, obname, count, sym = spec.split('::')
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
    ob = bpy.data.objects.get(obname)
    if ob is None:
        print(f"SP FAIL {obname}: not in {os.path.basename(blend)}; meshes = {[o.name for o in bpy.data.objects if o.type=='MESH'][:12]}")
        continue
    unhide_all(ob)
    ib, inm = np_boundary(ob.data)
    print(f"SP input {obname}: boundary edges {ib}, non-manifold {inm}, hide_viewport was reset")
    try:
        bpy.ops.object.mode_set(mode='OBJECT')
    except Exception:
        pass
    for o in bpy.context.view_layer.objects:
        o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    props = bpy.context.scene.kb_quadre
    props.quad_count = int(count)
    props.symmetry_x = 'X' in sym
    props.symmetry_y = 'Y' in sym
    before = set(bpy.data.objects)
    nin = len(ob.data.polygons)
    t0 = time.time()
    try:
        r = bpy.ops.quadre.cleanup()
    except RuntimeError as e:
        print(f"SP FAIL {obname}: {str(e).strip()[:300]} after {time.time()-t0:.1f}s")
        continue
    dt = time.time() - t0
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    if 'FINISHED' not in r or not new:
        print(f"SP FAIL {obname}: {r} no result after {dt:.1f}s")
        continue
    me = new[0].data
    nq = sum(1 for p in me.polygons if len(p.vertices) == 4)
    b, nm = edge_report(me)
    smooth = all(p.use_smooth for p in me.polygons)
    from collections import Counter
    c = Counter(k for p in me.polygons for k in p.edge_keys)
    bx = [abs(me.vertices[k[0]].co.x) for k, v in c.items() if v == 1]
    if bx: print(f"SP result boundary |x| range {min(bx):.4f} .. {max(bx):.4f} (seam = 0)")
    print(f"SP OK {obname} ({os.path.basename(blend)}): in {nin:,} faces -> {len(me.polygons):,} faces ({nq:,} quads), boundary edges {b}, non-manifold {nm}, smooth {smooth}, {dt:.1f}s, sym {sym or 'off'}")

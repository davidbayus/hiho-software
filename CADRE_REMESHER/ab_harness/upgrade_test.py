"""Student upgrade path: install OLD zip, press the button; install NEW zip over it (no restart); press again.
blender -b --python upgrade_test.py -- <old_zip> <new_zip> <blend>::<object>::<count>::<sym>
"""
import bpy, sys, os, time
from collections import Counter
a = sys.argv[sys.argv.index('--') + 1:]
old_zip, new_zip, spec = a[0], a[1], a[2]

def unhide_all(ob):
    def walk(lc):
        lc.exclude = False; lc.hide_viewport = False; lc.collection.hide_viewport = False
        for c in lc.children: walk(c)
    walk(bpy.context.view_layer.layer_collection)
    ob.hide_viewport = False; ob.hide_render = False
    try: ob.hide_set(False)
    except Exception: pass

def version():
    mani = os.path.join(bpy.utils.user_resource('EXTENSIONS'), 'user_default', 'quadre', 'blender_manifest.toml')
    return [l.strip() for l in open(mani) if l.startswith('version')][0] if os.path.exists(mani) else None

def press(label):
    blend, obname, count, sym = spec.split('::')
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
    ob = bpy.data.objects[obname]
    unhide_all(ob)
    try: bpy.ops.object.mode_set(mode='OBJECT')
    except Exception: pass
    for o in bpy.context.view_layer.objects: o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    props = bpy.context.scene.kb_quadre
    props.quad_count = int(count); props.symmetry_x = 'X' in sym; props.symmetry_y = 'Y' in sym
    before = set(bpy.data.objects); t0 = time.time()
    r = bpy.ops.quadre.cleanup()
    dt = time.time() - t0
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    if 'FINISHED' not in r or not new:
        print(f"UP FAIL {label}: {r}"); return
    me = new[0].data
    c = Counter(k for p in me.polygons for k in p.edge_keys)
    b = sum(1 for v in c.values() if v == 1); nm = sum(1 for v in c.values() if v > 2)
    bx = [abs(me.vertices[k[0]].co.x) for k, v in c.items() if v == 1]
    rng = f"{min(bx):.4f}..{max(bx):.4f}" if bx else "-"
    print(f"UP {label} {obname}: {len(me.polygons):,} faces, boundary edges {b} (|x| {rng}), non-manifold {nm}, smooth {all(p.use_smooth for p in me.polygons)}, {dt:.1f}s")

r = bpy.ops.extensions.package_install_files(filepath=old_zip, repo='user_default', enable_on_install=True)
print("UP install old:", r, version(), [k for k in bpy.context.preferences.addons.keys() if 'quadre' in k])
press("OLD 0.4.7")
r = bpy.ops.extensions.package_install_files(filepath=new_zip, repo='user_default', enable_on_install=True, overwrite=True)
print("UP install new over old:", r, version(), [k for k in bpy.context.preferences.addons.keys() if 'quadre' in k])
mod = sys.modules.get('bl_ext.user_default.quadre')
print("UP module version in memory:", getattr(getattr(mod, 'bl_info', None), 'get', lambda k, d=None: d)('version') if mod else None, getattr(mod, '__file__', None))
press("NEW 0.4.11 (same session)")

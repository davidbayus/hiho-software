import bpy, bmesh, sys, os, numpy as np, mathutils, types, importlib
H = os.path.dirname(os.path.abspath(__file__))
pkg = types.ModuleType('quadre'); pkg.__path__ = [os.path.join(H, 'sfpkg2', 'quadre')]; sys.modules['quadre'] = pkg
regions = importlib.import_module('quadre.regions')
os.environ['QREGION_H'] = '0.5'; os.environ['QREGION_R'] = '0.35'
def report(tag, me, quad_count):
    bm = bmesh.new(); bm.from_mesh(me)
    strong, L0, P = regions._bend(bm, None, quad_count)
    pct = np.percentile(strong, [50, 75, 90, 95, 99])
    print(f"BEND {tag}: L0 {L0*1000:.1f} mm, median {pct[0]:.1f}, p75 {pct[1]:.1f}, p90 {pct[2]:.1f}, p99 {pct[4]:.1f} deg/quad-edge; frac>=20 {float((strong>=20).mean()):.2f} >=45 {float((strong>=45).mean()):.2f}", flush=True)
    bm.free()
# 1. analytic sphere r=0.3, 5000 quads -> expected ~2.9 deg per quad edge
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, segments=256, ring_count=128)
sph = bpy.context.active_object
m = sph.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier=m.name)
report('sphere r=0.3 (expect ~2.9)', sph.data, 5000)
# 2. the armor copy as handed to the engine, then smoothed
with bpy.data.libraries.load(os.path.join(H, 'SIMPLIFIED_COPIES2.blend')) as (src, dst):
    dst.objects = ['thin_40k']
copy = dst.objects[0]; bpy.context.scene.collection.objects.link(copy)
report('thin_40k copy as is', copy.data, 5000)
for its in (5, 15):
    bpy.context.view_layer.objects.active = copy; copy.select_set(True)
    c2 = copy.copy(); c2.data = copy.data.copy(); bpy.context.scene.collection.objects.link(c2); bpy.context.view_layer.objects.active = c2
    m = c2.modifiers.new('s', 'SMOOTH'); m.factor = 0.5; m.iterations = its; bpy.ops.object.modifier_apply(modifier=m.name)
    report(f'thin_40k smoothed {its} x 0.5', c2.data, 5000)
# 3. the dense sculpt's own normals at the same scale (vertex normals of the 1.35M mesh, sampled)
dense = bpy.data.objects['Roundcube.006_clean.003']

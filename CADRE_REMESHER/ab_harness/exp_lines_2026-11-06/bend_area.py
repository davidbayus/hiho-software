import bpy, bmesh, sys, os, numpy as np, types, importlib
H = os.path.dirname(os.path.abspath(__file__))
pkg = types.ModuleType('quadre'); pkg.__path__ = [os.path.join(H, 'sfpkg2', 'quadre')]; sys.modules['quadre'] = pkg
regions = importlib.import_module('quadre.regions')
with bpy.data.libraries.load(os.path.join(H, 'SIMPLIFIED_COPIES2.blend')) as (src, dst):
    dst.objects = ['thin_40k']
copy = dst.objects[0]
bm = bmesh.new(); bm.from_mesh(copy.data)
strong, L0, P = regions._bend(bm, None, 5000)
fb = np.array([np.mean([strong[v.index] for v in f.verts]) for f in bm.faces]); A = np.array([f.calc_area() for f in bm.faces])
order = np.argsort(fb); cum = np.cumsum(A[order]) / A.sum()
print("AREA-WEIGHTED face bend: " + ', '.join(f"p{int(q*100)}={fb[order][np.searchsorted(cum, q)]:.1f}" for q in (0.5, 0.7, 0.8, 0.9, 0.95)) + " deg/quad-edge; area share with bend >= 20/30/45/60/90: " + ' '.join(f"{A[fb >= t].sum() / A.sum():.2f}" for t in (20, 30, 45, 60, 90)), flush=True)

"""Run the real Quadre operator headless on one object with per-stage timers.

    Blender --background --factory-startup <input.blend> --python profile_quadre.py -- \
        --src <folder holding the quadre package> --object <name> --count 5000 [--sym-x] \
        --out <folder> [--profile]
"""
import argparse
import cProfile
import glob
import io
import os
import pstats
import shutil
import sys
import time

import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--src', required=True)
ap.add_argument('--object', required=True)
ap.add_argument('--count', type=int, default=5000)
ap.add_argument('--sym-x', action='store_true')
ap.add_argument('--out', required=True)
ap.add_argument('--profile', action='store_true')
ap.add_argument('--no-angle-test', action='store_true')
args = ap.parse_args(argv)
os.makedirs(args.out, exist_ok=True)

sys.path.insert(0, args.src)
import quadre  # noqa: E402
quadre.register()
from quadre import operator, stages, child, flow, relax, score  # noqa: E402
from quadre.util import importer, bisect as qbisect  # noqa: E402
if args.no_angle_test:
    operator.SHARP_ANGLE = 1e9

T0 = time.monotonic()


def log(msg):
    print(f"[{time.monotonic() - T0:8.1f}s] {msg}", flush=True)


def timed(label, fn):
    def wrapper(*a, **k):
        t = time.monotonic()
        log(f"start {label}")
        try:
            return fn(*a, **k)
        finally:
            log(f"end   {label}  ({time.monotonic() - t:.1f}s)")
    return wrapper


def mesh_facts(me):
    nf = len(me.polygons)
    le = np.zeros(len(me.loops), dtype=np.int32)
    me.loops.foreach_get('edge_index', le)
    bc = np.bincount(le, minlength=len(me.edges))
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    return f"{nf:,} faces / {tris:,} tris, {int((bc == 1).sum()):,} boundary edges, {int((bc > 2).sum()):,} non-manifold edges"


child.run_steps = timed('child.run_steps (engine child processes)', child.run_steps)
flow.write_flow_fields = timed('flow.write_flow_fields', flow.write_flow_fields)
flow.normal_lookup = timed('flow.normal_lookup', flow.normal_lookup)
relax.finish_quads = timed('relax.finish_quads', relax.finish_quads)
relax.load_lines = timed('relax.load_lines', relax.load_lines)
relax.load_flow = timed('relax.load_flow', relax.load_flow)
importer.import_mesh = timed('importer.import_mesh', importer.import_mesh)
qbisect.bisect_on_axes = timed('bisect_on_axes', qbisect.bisect_on_axes)
score.score_quads = timed('score.score_quads', score.score_quads)
stages.layout_folder = timed('stages.layout_folder', stages.layout_folder)
operator.exporter.export_mesh = timed('exporter.export_mesh', operator.exporter.export_mesh)
operator.exporter.export_sharp_features = timed('exporter.export_sharp_features', operator.exporter.export_sharp_features)

Op = operator.QUADRE_OT_cleanup
for name in ('_finish', '_finish_quads', '_mirror_geometry', '_remove_loose_geometry', '_count_connected_parts'):
    setattr(Op, name, timed(f'operator.{name}', getattr(Op, name)))

JOB = {}
_orig_prep = Op._prep


def _prep(self, context):
    t = time.monotonic()
    log('start operator._prep')
    job = _orig_prep(self, context)
    log(f'end   operator._prep  ({time.monotonic() - t:.1f}s)')
    if job is not None:
        JOB['job'] = job
        with open(job.qw.sharp_path) as f:
            n_sharp = int(f.readline().strip() or 0)
        log(f'ENGINE INPUT: {stages.count_obj_faces(job.qw.mesh_path):,} tris handed to the engine, '
            f'{n_sharp:,} sharp edges marked, target_faces {job.target_faces}, pieces {job.n_parts}, '
            f'sym x={job.sym_x} y={job.sym_y}, tempdir {bpy.app.tempdir}')
    return job


Op._prep = _prep

_orig_dec = Op._make_decimated_copy


def _make_decimated_copy(self, *args):
    t = time.monotonic()
    log('start operator._make_decimated_copy')
    out = _orig_dec(self, *args)
    temp_obj = out[0] if isinstance(out, tuple) else out
    log(f'end   operator._make_decimated_copy  ({time.monotonic() - t:.1f}s)')
    log(f'SIMPLIFIED COPY: {mesh_facts(temp_obj.data)}' + (f', thin={out[1]}' if isinstance(out, tuple) else ''))
    keep = temp_obj.data.copy()
    keep.name = 'QUADRE_SIMPLIFIED_COPY'
    keep.use_fake_user = True
    return out


Op._make_decimated_copy = _make_decimated_copy

_orig_rebuild = stages.rebuild
_orig_job_run = operator._Job.run


def _job_run(self):
    t = time.monotonic()
    log('start _Job.run (worker)')
    try:
        return _orig_job_run(self)
    finally:
        log(f'end   _Job.run  ({time.monotonic() - t:.1f}s)  ok={self.finished_ok} stuck={self.stuck} '
            f'cancelled={self.cancelled} error={self.error}')
        if os.path.exists(self.qw.remeshed_path):
            with open(self.qw.sharp_path) as f:
                n_sharp = int(f.readline().strip() or 0)
            log(f'ENGINE REBUILT SURFACE: {stages.count_obj_faces(self.qw.remeshed_path):,} tris, {n_sharp:,} sharp edges')
        for side in sorted(glob.glob(self.qw.mesh_path_without_ext + '_layout_*')):
            res = glob.glob(os.path.join(side, '*quadrangulation_smooth.obj'))
            if res:
                log(f'LAYOUT {os.path.basename(side)}: {stages.count_obj_faces(res[0]):,} faces')


operator._Job.run = _job_run

# ---------------- the run ----------------
ob = bpy.data.objects[args.object]
if ob.name not in bpy.context.view_layer.objects:
    bpy.context.scene.collection.objects.link(ob)
for o in bpy.data.objects:
    o.select_set(False)
ob.hide_set(False)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
props = bpy.context.scene.kb_quadre
props.quad_count = args.count
props.symmetry_x = args.sym_x
props.symmetry_y = False
log(f'INPUT {ob.name}: {mesh_facts(ob.data)}, dims {[round(x, 3) for x in ob.dimensions]}, '
    f'quad count {args.count}, sym x={args.sym_x}, blender {bpy.app.version_string}, python {sys.executable}')

t_run = time.monotonic()
if args.profile:
    pr = cProfile.Profile()
    pr.enable()
try:
    ret = bpy.ops.quadre.cleanup()
except Exception as e:
    ret = f'RAISED {e!r}'
if args.profile:
    pr.disable()
log(f'OPERATOR RETURNED {ret} after {time.monotonic() - t_run:.1f}s')

res = bpy.context.view_layer.objects.active
if res is not None and res.name != ob.name and os.environ.get('QBALLAST'):
    import bmesh as _bmesh
    _bm = _bmesh.new(); _bm.from_mesh(res.data)
    _xmax = max(v.co.x for v in ob.data.vertices) * ob.scale.x
    _kill = [v for v in _bm.verts if abs(v.co.x) > _xmax + 0.02]
    _bmesh.ops.delete(_bm, geom=_kill, context='VERTS')
    _bm.to_mesh(res.data); _bm.free(); res.data.update()
    log(f'BALLAST stripped: {len(_kill)} verts beyond x={_xmax + 0.02:.3f}')
if res is not None and res.name != ob.name:
    me = res.data
    smooth = sum(1 for p in me.polygons if p.use_smooth)
    log(f'RESULT {res.name}: {mesh_facts(me)}, smooth faces {smooth:,} of {len(me.polygons):,}')
    bpy.data.libraries.write(os.path.join(args.out, 'result.blend'), {res}, fake_user=True)

# the engine's temp files + child logs vanish with Blender's temp folder, so copy them out first
tmp = bpy.app.tempdir
for path in glob.glob(os.path.join(tmp, '*')):
    if os.path.isdir(path):
        for inner in glob.glob(os.path.join(path, '*.log')) + glob.glob(os.path.join(path, '*.error')):
            shutil.copy(inner, os.path.join(args.out, os.path.basename(path) + '__' + os.path.basename(inner)))
    elif path.endswith(('.log', '.error', '.sharp', '.obj', '.rosy', '.guide')):
        shutil.copy(path, args.out)
log('temp files: ' + ', '.join(f'{os.path.basename(p)} {os.path.getsize(p) / 1e6:.1f}MB' for p in sorted(glob.glob(os.path.join(tmp, '*'))) if not os.path.isdir(p)))
for logf in sorted(glob.glob(os.path.join(args.out, '*.log'))):
    with open(logf, errors='replace') as f:
        text = f.read()
    print(f'===== {os.path.basename(logf)} ({len(text)} chars) =====')
    print(text[-6000:])

if args.profile:
    s = io.StringIO()
    ps = pstats.Stats(pr, stream=s)
    ps.sort_stats('cumulative').print_stats(45)
    ps.sort_stats('tottime').print_stats(35)
    print(s.getvalue())
    pr.dump_stats(os.path.join(args.out, 'profile.prof'))
log('done')

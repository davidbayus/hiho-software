"""
QUADRE — 'Clean Up My Shape' operator.

One button. Takes a messy sculpt and gives back clean quads.
All presets run through QuadWild-BiMDF with density tuned per preset.

The heavy QuadWild stages run on a worker thread (they are pure ctypes
and never touch bpy) while a modal timer keeps the UI alive and shows
progress. Headless/script calls fall back to the old synchronous path.
See QUADRE_NOFREEZE_DESIGN_2026-07-06.md.

The engine builds one quad layout per flow map, and the layout that
measures best is the one that gets finished and handed back. The engine
itself runs as separate child processes (child.py), so a hang or a crash
in it cannot take Blender down; if that is not possible on a computer,
the same steps run inside Blender as they used to.
See QUADRE_PHASE1_DESIGN_2026-10-03.md.
"""

import os
import math
import re
import shutil
import threading
import time

import bpy
import bmesh
import mathutils
import numpy as np

from . import child, flow, relax, score, stages
from .lib import Quadwild, EngineLoadError, native_dir
from .stages import SHARP_ANGLE
from .util import bisect, exporter, importer


# ---------- defaults tuned for character work ----------

# Max input triangles before we auto-decimate.
# QRemeshify recommends < 100K. We enforce it so students
# don't wait forever on a 500K mesh.
MAX_INPUT_TRIS = 100_000

# Tri count the auto-decimate aims for — under MAX_INPUT_TRIS with
# headroom, since voxel remeshing overshoots on curvy shapes.
DECIMATE_TARGET_TRIS = 80_000

# A voxel-simplified copy with fewer triangles than this is scraps, not a
# shape (seen: 12 faces from a 287K-triangle open hand)
VOXEL_SCRAPS_TRIS = 2_000

# A wall-safe voxel pass expected to make more triangles than this (a big,
# paper-thin sheet) would be slow and hungry: collapse the sculpt instead
VOXEL_MAX_TRIS = 1_500_000

# A thin shell skips the engine's own rebuild of the surface: the engine
# sizes that rebuild by how ball-like the shape is (2000 / sphericity²
# triangles, from its source), and a thin shell scores so low that the
# engine works at 100K–190K triangles and takes minutes. Instead the copy
# handed over is already at the size the engine should work at: this many
# triangles per asked quad, within these bounds (per half when a symmetry
# axis is on). Measured on the Goblin Armor (QUADRE_THIN_SHELL_DESIGN_
# 2026-11-06): 8 per quad came out whole, 4 per quad left small holes
THIN_TRIS_PER_QUAD = 8
THIN_MIN_TRIS = 20_000
THIN_MAX_TRIS = 100_000

# Where a closed shape has a strip narrower than a quad (the wall of a
# recess in the Goblin Armor), the engine leaves that patch out and the
# result has a small hole. A hole with up to this many edges is closed with
# quads; bigger ones are reported, because they mean the Quad Count is too
# low for the shape. The input must have been closed: on an open shape a
# small boundary loop may be real (an eye socket cut through)
MAX_HOLE_EDGES = 16

# The symmetry step asks two small questions in plain distances: is this
# vertex on the mirror plane (relax.PLANE_EPS), and are these two the same
# vertex (the mirror's merge distance, ten times that). The numbers were
# set on shapes about 2 units across. On a small shape they were a large
# part of a quad: a 1 cm figurine came back with its centre seam welded
# into 50 non-manifold edges (2026-11-09). For a shape smaller than this
# many units (its longest side) they shrink in proportion; larger shapes
# keep the values they always had. The floor is the precision of the
# engine's files (six decimals)
SYMMETRY_FULL_SIZE = 2.0
PLANE_EPS_FLOOR = 2e-6

# The finishing pass keeps separate pieces from snapping onto each other.
# Labelling the pieces of the original is plain Python, so it only runs
# when the original is small enough for that to be quick
PIECE_GUARD_MAX_FACES = 150_000


STAGE_LABELS = {
    1: "Step 1 of 3 — rebuilding the surface…",
    2: "Step 2 of 3 — building quad layouts…",
    3: "Step 3 of 3 — squaring up the best layout…",
}


class _Job:
    """Everything the worker thread needs — plain Python, no bpy.

    The worker only touches ctypes calls and file reads; all Blender
    data work happens on the main thread before (prep) and after
    (finish) this job runs.
    """

    def __init__(self, qw, target_faces, quad_count, obj_name,
                 original_location, original_rotation, sym_x, sym_y, n_parts,
                 ref_co, ref_no, engine_matrix, host_dir, engine_rebuild=True,
                 input_closed=False, plane_eps=relax.PLANE_EPS, fit=False):
        self.qw = qw
        # False for a thin shell: the copy handed over is already at the
        # engine's working size, and its own rebuild would blow that up
        self.engine_rebuild = engine_rebuild
        # A closed input has no real borders: any small boundary loop in
        # the result is the engine's, and gets closed
        self.input_closed = input_closed
        # The Fit for Subdivision box, as it stood when the button was pressed
        self.fit = fit
        # The engine runs as child processes until one fails to start;
        # from then on this job runs it inside Blender
        self.use_child = True
        self.host_dir = host_dir
        # What took the original's own coordinates into the engine's: its
        # scale (and a parent's stretch). Its turn and its position are left
        # out and put on the result object at the end, so the engine works
        # along the shape's own axes
        self.engine_matrix = engine_matrix
        # Positions + normals of the mesh handed to the engine — what the
        # flow map reads the shape's curvature from
        self.ref_co = ref_co
        self.ref_no = ref_no
        self.target_faces = target_faces   # what the engine aims for
        self.quad_count = quad_count       # what the student typed
        self.obj_name = obj_name
        self.original_location = original_location
        self.original_rotation = original_rotation
        self.sym_x = sym_x
        self.sym_y = sym_y
        # How close to a mirror plane counts as on it, sized to the shape
        self.plane_eps = plane_eps
        self.n_parts = n_parts

        # One layout per flow map; the best one's quads end up here
        self.layouts_total = 0
        self.layouts_done = 0
        self.result_path = None
        # What the finishing pass turns quads toward: Quadre's guide when
        # its maps could be drawn, otherwise the engine's map
        self.flow_path = qw.field_path

        self.stage = 0
        self.stage_started = time.monotonic()
        self.cancel_requested = False
        self.cancelled = False
        self.finished_ok = False
        self.error = None
        self.stuck = False
        self.done = False

    def _enter_stage(self, n):
        self.stage = n
        self.stage_started = time.monotonic()

    def status_line(self):
        elapsed = int(time.monotonic() - self.stage_started)
        line = f"QUADRE: {STAGE_LABELS.get(self.stage, 'working…')} {elapsed}s"
        if self.stage == 2 and self.layouts_total:
            line += f"  ({self.layouts_done} of {self.layouts_total} done)"
        if self.cancel_requested:
            line += "  (stopping…)" if self.use_child else "  (stopping after this step)"
        return line

    def _engine(self, steps, on_done=None):
        """Run engine steps; one outcome each (None = done, else the
        exception that says why not). Child processes side by side where
        that works, otherwise inside Blender one after another."""
        if self.use_child:
            outcomes = child.run_steps(
                steps, self.host_dir, lambda: self.cancel_requested, on_done
            )
            unavailable = [o for o in outcomes if isinstance(o, child.Unavailable)]
            if not unavailable:
                return outcomes
            print(f"QUADRE: running the engine inside Blender ({unavailable[0]})")
            self.use_child = False
            self.layouts_done = 0

        outcomes = []
        for step in steps:
            try:
                qw = Quadwild(step[1])
                if step[0] == 'rebuild':
                    stages.rebuild(qw, remesh=len(step) < 3 or str(step[2]) != '0')
                elif stages.layout(qw, step[2], lambda: self.cancel_requested) is None:
                    raise child.Stopped()
                outcomes.append(None)
            except child.Stopped:
                raise
            except Exception as e:
                outcomes.append(e)
            if on_done is not None:
                on_done()
        return outcomes

    def run(self):
        try:
            self._enter_stage(1)
            failure = self._engine([
                ('rebuild', self.qw.mesh_path, 1 if self.engine_rebuild else 0)
            ])[0]
            if failure is not None:
                raise failure
            if not os.path.exists(self.qw.remeshed_path):
                raise stages.EngineError(
                    "the engine could not rebuild the surface of this shape"
                )
            if self.cancel_requested:
                raise child.Stopped()

            # One folder per layout: Quadre's own flow maps first, then the
            # map the engine wrote in step 1. If Quadre's maps cannot be
            # drawn, the engine's map alone still gives a result
            names = [name for name, _, _ in flow.MAPS]
            normals_at = None
            sides = []
            try:
                normals_at = flow.normal_lookup(self.ref_co, self.ref_no)
                sides = [stages.layout_folder(self.qw, k) for k in range(len(names))]
                guide_path = sides[0].field_path + ".guide"
                flow.write_flow_fields(
                    self.qw.remeshed_path, self.qw.sharp_path, normals_at,
                    self.target_faces, [side.field_path for side in sides],
                    guide_path,
                )
                self.flow_path = guide_path
            except Exception as e:
                print(f"QUADRE: used the engine's own flow map only ({e})")
                names, normals_at, sides = [], None, []
            engine_side = stages.layout_folder(self.qw, len(sides))
            shutil.copyfile(self.qw.field_path, engine_side.field_path)
            names.append('engine')
            sides.append(engine_side)

            self.layouts_total = len(sides)
            self._enter_stage(2)

            def one_done():
                self.layouts_done += 1

            outcomes = self._engine(
                [('layout', side.mesh_path, self.target_faces) for side in sides],
                one_done,
            )
            if self.cancel_requested:
                raise child.Stopped()

            # One layout failing is not the end: the others still count
            best = None
            failure = None
            notes = []
            for name, side, outcome in zip(names, sides, outcomes):
                result_path = side.output_smoothed_path
                if outcome is None and not os.path.exists(result_path):
                    outcome = stages.EngineError(
                        "the engine finished without producing a result"
                    )
                if outcome is not None:
                    failure = outcome
                    notes.append(f"{name} failed")
                    continue
                total = self._measure(result_path, normals_at)
                notes.append(f"{name} {total:.1f}")
                if best is None or total < best[0]:
                    best = (total, name, result_path)
            if best is None:
                raise failure
            print(f"QUADRE: layouts (loops + corners off, degrees): {', '.join(notes)}; kept {best[1]}")
            self.result_path = best[2]
            self.finished_ok = True

        except child.Stopped:
            self.cancelled = True
        except child.Stuck:
            self.stuck = True
            self.error = "the engine got stuck"
        except Exception as e:
            self.error = str(e)
        finally:
            self.done = True

    def _measure(self, result_path, normals_at):
        """Lower is better: loops off the form plus corners off square. A
        layout that cannot be measured still counts, in last place."""
        if normals_at is None:
            return 0.0
        try:
            measured = score.score_quads(result_path, normals_at)
        except Exception as e:
            print(f"QUADRE: could not measure a layout ({e})")
            measured = None
        if measured is None:
            return float('inf')
        return measured['flow'] + measured['corners']


class QUADRE_OT_cleanup(bpy.types.Operator):
    """Clean up your shape — turns messy geometry into clean quads ready for UV, sculpting, and rigging"""
    bl_idname = "quadre.cleanup"
    bl_label = "Clean Up My Shape"
    bl_options = {'REGISTER', 'UNDO'}

    # The single running job, if any — read by the panel for its status line
    active_job = None

    _timer = None
    _thread = None

    @classmethod
    def poll(cls, context):
        if cls.active_job is not None:
            return False
        obj = context.active_object
        return obj is not None and obj.type == 'MESH' and context.mode == 'OBJECT'

    # ---------- entry points ----------

    def invoke(self, context, event):
        if context.window is None:
            return self.execute(context)

        job = self._prep(context)
        if job is None:
            return {'CANCELLED'}

        QUADRE_OT_cleanup.active_job = job
        self._thread = threading.Thread(target=job.run, daemon=True)
        self._thread.start()

        wm = context.window_manager
        self._timer = wm.event_timer_add(0.25, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set(job.status_line())
        return {'RUNNING_MODAL'}

    def execute(self, context):
        # Synchronous path — scripts and --background get the same
        # blocking behavior as before
        job = self._prep(context)
        if job is None:
            return {'CANCELLED'}
        job.run()
        return self._finish(context, job)

    def modal(self, context, event):
        job = QUADRE_OT_cleanup.active_job

        if event.type == 'ESC' and event.value == 'PRESS':
            job.cancel_requested = True
            return {'RUNNING_MODAL'}

        if event.type != 'TIMER':
            # Let every other event through — the student keeps working
            return {'PASS_THROUGH'}

        if not job.done:
            context.workspace.status_text_set(job.status_line())
            self._tag_redraw(context)
            return {'RUNNING_MODAL'}

        # The finishing pass pauses the window for a moment, so the status
        # line gets one redraw to say what is happening first
        if job.finished_ok and not job.cancelled and job.stage != 3:
            job._enter_stage(3)
            context.workspace.status_text_set(job.status_line())
            self._tag_redraw(context)
            return {'RUNNING_MODAL'}

        self._thread.join()
        context.window_manager.event_timer_remove(self._timer)
        context.workspace.status_text_set(None)
        self._timer = None
        self._thread = None
        result = self._finish(context, job)
        self._tag_redraw(context)
        return result

    def cancel(self, context):
        # Blender calls this when it ends the operator itself: another file
        # is opened, or the window closes, while a cleanup runs. _finish
        # never gets its turn then, so the job is called off here (the
        # engine's programs are stopped the way Esc stops them). Without
        # this the button stayed greyed out until Blender was restarted
        job = QUADRE_OT_cleanup.active_job
        QUADRE_OT_cleanup.active_job = None
        if job is not None:
            job.cancel_requested = True
        if self._timer is not None:
            try:
                context.window_manager.event_timer_remove(self._timer)
            except Exception:
                pass
            self._timer = None
        try:
            context.workspace.status_text_set(None)
        except Exception:
            pass
        self._thread = None

    def _tag_redraw(self, context):
        for window in context.window_manager.windows:
            for area in window.screen.areas:
                if area.type == 'VIEW_3D':
                    area.tag_redraw()

    # ---------- phase 1: prep (main thread, all bpy work) ----------

    def _prep(self, context):
        """Everything that touches Blender data, ending with the OBJ export.
        Returns a ready-to-run _Job, or None after reporting an error."""
        props = context.scene.kb_quadre
        obj = context.active_object

        # Honest interim answer to the native-crash risk: a rare engine
        # crash takes unsaved work with it, so nudge — never block
        if bpy.data.is_dirty:
            self.report({'INFO'}, "Tip: save your file first — just in case")

        if len(obj.data.polygons) == 0:
            self.report({'ERROR'}, "This shape has no faces — nothing to clean up")
            return None

        # The engine's working files get a fixed plain name. The engine's C
        # code reads paths as plain bytes: named after the object, a shape
        # called anything with accents, non-Latin letters or a double quote
        # gave Windows a file the engine could not open. native_dir() does
        # the same for the folder's own spelling (a Windows user name)
        mesh_filepath = os.path.join(native_dir(bpy.app.tempdir), "quadre_shape.obj")

        bm = None
        evaluated_obj = None
        temp_obj = None

        try:
            # Loads the native engine — on a fresh Mac install this is where
            # Gatekeeper says no, so it must fail with a friendly message
            # before any heavy mesh work starts
            qw = Quadwild(mesh_filepath)

            # Evaluate mesh with modifiers applied
            depsgraph = bpy.context.evaluated_depsgraph_get()
            evaluated_obj = obj.evaluated_get(depsgraph)
            mesh = evaluated_obj.to_mesh()

            # If the shape is too dense, simplify a temporary COPY —
            # the student's original mesh is never modified
            tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
            simplified = tri_count > MAX_INPUT_TRIS
            thin = False
            # With symmetry on the engine only sees one half (or quarter)
            sym_divisor = (2 if props.symmetry_x else 1) * (2 if props.symmetry_y else 1)
            if simplified:
                self.report({'INFO'}, f"Shape has {tri_count:,} triangles — simplifying a copy first...")
                per_part = max(props.quad_count // sym_divisor, 1)
                thin_tris = sym_divisor * min(
                    max(THIN_TRIS_PER_QUAD * per_part, THIN_MIN_TRIS), THIN_MAX_TRIS
                )
                temp_obj, thin = self._make_decimated_copy(evaluated_obj, depsgraph, thin_tris)
                source_mesh = temp_obj.data
            else:
                source_mesh = mesh

            bm = bmesh.new()
            bm.from_mesh(source_mesh)

            # Preflight: stray edges/points confuse QuadWild — drop them
            # from our working copy, and note disconnected pieces so the
            # student knows why a result might look off
            self._remove_loose_geometry(bm)
            if len(bm.faces) == 0:
                self.report({'ERROR'}, "This shape has no solid surfaces — nothing to clean up")
                return None
            n_parts = self._count_connected_parts(bm)
            # Read before the symmetry cut opens the shape along the plane
            input_closed = not any(e.is_boundary for e in bm.edges)

            # Where the shape really sits is its world matrix: everything
            # Blender applies to it (a parent, delta transforms, any rotation
            # mode). Reading the object's own rotation and scale instead sent
            # a parented shape's result to the wrong place, size and turn.
            # The matrix is split in three. The position and the turn are
            # left out and put on the result object at the end; what is left
            # (the scale, and a parent's stretch) goes into the engine's
            # space. Leaving the turn out keeps the engine on the shape's own
            # axes, so Symmetry X means the shape's own X, as it does in
            # Sculpt Mode and the Mirror modifier (with the turn baked in it
            # meant the world's X: a turned character got its front mirrored
            # onto its back)
            world = evaluated_obj.matrix_world.copy()
            original_location, original_rotation, _ = world.decompose()
            matrix = (original_rotation.to_matrix().inverted() @ world.to_3x3()).to_4x4()
            bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)

            # Symmetry — bisect on chosen axes so QuadWild produces
            # symmetrical quad flow, then mirror the result back
            sym_x = props.symmetry_x
            sym_y = props.symmetry_y
            plane_eps = relax.PLANE_EPS
            if sym_x or sym_y:
                # Sized to the shape (see SYMMETRY_FULL_SIZE)
                lo = [min(v.co[k] for v in bm.verts) for k in range(3)]
                hi = [max(v.co[k] for v in bm.verts) for k in range(3)]
                size = max(hi[k] - lo[k] for k in range(3))
                plane_eps = max(
                    relax.PLANE_EPS * min(1.0, size / SYMMETRY_FULL_SIZE), PLANE_EPS_FLOOR
                )
                bisect.bisect_on_axes(bm, sym_x, sym_y, False, dist=plane_eps)
                # A shape sitting entirely to one side of its center loses
                # everything here — exporting an empty mesh sends the native
                # engine down its hard-crash road
                if len(bm.faces) == 0:
                    self.report(
                        {'ERROR'},
                        "Symmetry removed everything — your shape sits to one "
                        "side of its center. Turn off Symmetry, or use Object "
                        "→ Set Origin → Origin to Geometry, then try again",
                    )
                    return None

            # Mark sharp edges from angle threshold, seams, material boundaries.
            # The angle test only runs on the student's own geometry: the
            # simplified copy is covered in short false creases, and the
            # engine bends the quad flow around every one of them (measured
            # 2026-10-02 on the Chibi sculpt: 112 poles with them, 48 without)
            face_set_layer = bm.faces.layers.int.get('.sculpt_face_set')
            bm.edges.ensure_lookup_table()
            for edge in bm.edges:
                is_sharp = (
                    not simplified
                    and math.degrees(edge.calc_face_angle(0)) > SHARP_ANGLE
                )
                is_material_boundary = (
                    len(edge.link_faces) > 1 and
                    edge.link_faces[0].material_index != edge.link_faces[1].material_index
                )
                is_face_set_boundary = (
                    face_set_layer is not None and
                    len(edge.link_faces) > 1 and
                    edge.link_faces[0][face_set_layer] != edge.link_faces[1][face_set_layer]
                )

                if is_sharp or edge.is_boundary or edge.seam or is_material_boundary or is_face_set_boundary:
                    edge.smooth = False

            # Triangulate for QuadWild
            bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE', ngon_method='BEAUTY')

            bm.normal_update()
            ref_co = np.array([v.co[:] for v in bm.verts])
            ref_no = np.array([v.normal[:] for v in bm.verts])

            # Export
            exporter.export_mesh(bm, mesh_filepath)
            exporter.export_sharp_features(bm, qw.sharp_path, SHARP_ANGLE)

            # The typed Quad Count is for the WHOLE shape. With symmetry on
            # the engine only ever sees one half (or quarter) and the mirror
            # step doubles the result afterwards, so the half must aim for
            # half the count (measured 2026-09-16: without this, X symmetry
            # delivered ~2.7× the typed number). The worker solves for the
            # density once the remeshed tri count exists
            target_faces = max(props.quad_count // sym_divisor, 1)

            return _Job(
                qw=qw,
                target_faces=target_faces,
                quad_count=props.quad_count,
                obj_name=obj.name,
                original_location=original_location,
                original_rotation=original_rotation,
                sym_x=sym_x,
                sym_y=sym_y,
                n_parts=n_parts,
                ref_co=ref_co,
                ref_no=ref_no,
                engine_matrix=matrix.to_4x4(),
                host_dir=os.path.dirname(bpy.app.binary_path),
                engine_rebuild=not thin,
                input_closed=input_closed,
                plane_eps=plane_eps,
                fit=props.fit_subdivision,
            )

        except EngineLoadError as e:
            self.report({'ERROR'}, str(e))
            return None

        except Exception as e:
            self.report({'ERROR'}, f"Cleanup failed — this shape confused the engine. Try Blender's Voxel Remesh first, or check your shape for holes. ({e})")
            return None

        finally:
            if bm is not None:
                bm.free()
            if evaluated_obj is not None:
                evaluated_obj.to_mesh_clear()
            if temp_obj is not None:
                temp_mesh = temp_obj.data
                bpy.data.objects.remove(temp_obj)
                bpy.data.meshes.remove(temp_mesh)

    # ---------- phase 3: finish (main thread, all bpy work) ----------

    def _finish(self, context, job):
        QUADRE_OT_cleanup.active_job = None
        try:
            if job.cancelled:
                self.report({'INFO'}, "Cancelled — your shape is untouched")
                return {'CANCELLED'}

            if job.stuck:
                self.report(
                    {'ERROR'},
                    "QUADRE's engine got stuck on this shape and was stopped. "
                    "Blender and your shape are fine. Flat sheets and "
                    "paper-thin shapes can do this: give the shape some "
                    "thickness (Solidify), or try Blender's Voxel Remesh first",
                )
                return {'CANCELLED'}

            if job.error is not None or not job.finished_ok:
                self.report(
                    {'ERROR'},
                    f"Cleanup failed — this shape confused the engine. Try Blender's Voxel Remesh first, or check your shape for holes. ({job.error})",
                )
                return {'CANCELLED'}

            obj = bpy.data.objects.get(job.obj_name)

            # Import the result. Clean quads are for sculpting, subdividing
            # and rigging, so they come back shaded smooth, the way the paid
            # remesher's do (it copies the input's shading; a sculpt is
            # smooth). A hard-surface student is one Shade Flat away
            final_mesh = importer.import_mesh(job.result_path)
            final_mesh.shade_smooth()

            holes_closed, holes_left = 0, 0
            if job.input_closed:
                holes_closed, holes_left = self._close_small_holes(
                    final_mesh, job.sym_x, job.sym_y, job.plane_eps
                )

            # Finishing pass: square the quads up and sit them on the
            # original. If the original is gone or anything goes wrong, the
            # engine's result stands as it is
            if obj is not None:
                try:
                    self._finish_quads(context, job, obj, final_mesh)
                except Exception as e:
                    print(f"QUADRE: skipped the finishing pass ({e})")
            # Re-cleaning a result should yield X_clean.001 (Blender's own
            # numbering), never X_clean_clean
            m = re.match(r"^(.*_clean)(\.\d+)?$", job.obj_name)
            result_name = m.group(1) if m else f"{job.obj_name}_clean"
            final_obj = bpy.data.objects.new(result_name, final_mesh)
            context.collection.objects.link(final_obj)
            context.view_layer.objects.active = final_obj
            final_obj.select_set(True)
            final_obj.location = job.original_location
            final_obj.rotation_euler = job.original_rotation.to_euler()

            # If symmetry was used, mirror the mesh geometry back to a
            # complete solid object — no modifiers left behind
            if job.sym_x or job.sym_y:
                self._mirror_geometry(final_obj, job.sym_x, job.sym_y, 10.0 * job.plane_eps)

            # Hide the original (it may have been deleted mid-run — that's fine)
            if obj is not None:
                obj.hide_set(True)
                obj.select_set(False)

            # The count is now a promise the student typed, so say how
            # close the engine landed — it aims for the number, never hits
            # it exactly, and sharp features can hold it above the target
            face_count = len(final_obj.data.polygons)
            summary = (
                f"Done! Clean shape has {face_count:,} faces "
                f"(you asked for {job.quad_count:,})"
            )
            if holes_closed:
                summary += (
                    f". {holes_closed} tiny hole{'s' if holes_closed != 1 else ''} "
                    f"closed where the shape is finer than the quads"
                )
            if holes_left:
                summary += (
                    f". Heads up: {holes_left} hole{'s' if holes_left != 1 else ''} "
                    f"left where the shape is much finer than the quads — "
                    f"raise the Quad Count, or fill them (Mesh → Clean Up → Fill Holes)"
                )
            if job.n_parts > 1:
                self.report(
                    {'WARNING'},
                    f"{summary}. Heads up: your shape was {job.n_parts} separate "
                    f"pieces — Quadre works best on one connected piece, so check "
                    f"the result where pieces meet",
                )
            else:
                self.report({'INFO'}, summary)
            return {'FINISHED'}

        except Exception as e:
            self.report({'ERROR'}, f"Cleanup failed — this shape confused the engine. Try Blender's Voxel Remesh first, or check your shape for holes. ({e})")
            return {'CANCELLED'}

        finally:
            job.qw = None

    def _finish_quads(self, context, job, obj, mesh):
        depsgraph = context.evaluated_depsgraph_get()
        original = obj.evaluated_get(depsgraph)
        to_engine = job.engine_matrix
        to_original = to_engine.inverted()
        normal_to_engine = to_original.to_3x3().transposed()
        facing = []   # +1 / -1 once known: does the engine wind its quads our way?

        # A shape made of separate pieces (Suzanne's eyeballs sit inside
        # her eye sockets): each piece of the result may only snap to the
        # piece of the original it came from, or neighbours swap surfaces
        source_piece = None
        result_piece = None
        piece_match = {}
        polygons = original.data.polygons
        if job.n_parts > 1 and len(polygons) <= PIECE_GUARD_MAX_FACES:
            source_piece = self._face_pieces(
                len(original.data.vertices), [p.vertices[:] for p in polygons]
            )
            faces = [p.vertices[:] for p in mesh.polygons]
            piece_of_face = self._face_pieces(len(mesh.vertices), faces)
            result_piece = {}
            for face, piece in zip(faces, piece_of_face):
                for v in face:
                    result_piece[v] = piece

        def snap(X, indices, normals, max_dist):
            hits = {}
            for i in indices:
                found, loc, nrm, face = original.closest_point_on_mesh(
                    to_original @ mathutils.Vector(X[i])
                )
                if not found:
                    continue
                point = to_engine @ loc
                # Too far to be the same piece of surface — leave it
                if (point - mathutils.Vector(X[i])).length > max_dist:
                    continue
                side = (normal_to_engine @ nrm).dot(mathutils.Vector(normals[i]))
                hits[i] = (point, side, face)
            if not hits:
                return
            if not facing:
                sides = sorted(h[1] for h in hits.values())
                facing.append(1.0 if sides[len(sides) // 2] >= 0 else -1.0)
                if source_piece is not None:
                    votes = {}
                    for i, (_, _, face) in hits.items():
                        tally = votes.setdefault(result_piece.get(i), {})
                        tally[source_piece[face]] = tally.get(source_piece[face], 0) + 1
                    for piece, tally in votes.items():
                        piece_match[piece] = max(tally, key=tally.get)
            for i, (point, side, face) in hits.items():
                # A surface facing the other way is the far side of a thin
                # wall, not the spot this vertex came from
                if side * facing[0] < 0:
                    continue
                if source_piece is not None and (
                    piece_match.get(result_piece.get(i)) != source_piece[face]
                ):
                    continue
                X[i] = point[:]

        # Without the crease and border lines the pass still runs, the way
        # it did before it knew about them
        fit = job.fit
        try:
            lines = relax.load_lines(job.qw, job.sym_x, job.sym_y, job.plane_eps)
        except Exception as e:
            print(f"QUADRE: finishing pass ran without the crease lines ({e})")
            lines = None
            # Without the lines a hard edge cannot be told from open ground
            fit = False
        relax.finish_quads(
            mesh, snap, relax.load_flow(job.qw.remeshed_path, job.flow_path),
            job.sym_x, job.sym_y, lines, job.plane_eps, fit=fit,
        )

    def _close_small_holes(self, mesh, sym_x, sym_y, plane_eps=relax.PLANE_EPS):
        """Close boundary loops of up to MAX_HOLE_EDGES edges with quads (a
        stray triangle at most). Loops touching a mirror plane are the
        symmetry cut, not holes, and are left alone. Returns (closed, left)."""
        bm = bmesh.new()
        bm.from_mesh(mesh)

        def on_plane(v):
            return (sym_x and abs(v.co.x) < plane_eps) or (
                sym_y and abs(v.co.y) < plane_eps
            )

        border = [e for e in bm.edges if e.is_boundary]
        around = {}
        for e in border:
            for v in e.verts:
                around.setdefault(v, []).append(e)
        seen = set()
        small, left = [], 0
        for first in border:
            if first in seen:
                continue
            loop, stack = [], [first]
            while stack:
                e = stack.pop()
                if e in seen:
                    continue
                seen.add(e)
                loop.append(e)
                for v in e.verts:
                    stack.extend(around[v])
            if any(on_plane(v) for e in loop for v in e.verts):
                continue
            if len(loop) <= MAX_HOLE_EDGES:
                small.extend(loop)
            else:
                left += 1
        if not small:
            bm.free()
            return 0, left
        before = set(bm.faces)
        bmesh.ops.holes_fill(bm, edges=small, sides=MAX_HOLE_EDGES)
        new_faces = [f for f in bm.faces if f not in before]
        closed = len(new_faces)
        if new_faces:
            tris = bmesh.ops.triangulate(bm, faces=new_faces, quad_method='BEAUTY', ngon_method='BEAUTY')
            # The patch is a strip narrower than a quad, so its quads are
            # long and thin: join wherever two triangles share an edge
            bmesh.ops.join_triangles(
                bm, faces=tris['faces'],
                angle_face_threshold=math.pi,
                angle_shape_threshold=math.pi,
            )
        bm.to_mesh(mesh)
        bm.free()
        mesh.shade_smooth()
        mesh.update()
        return closed, left

    def _face_pieces(self, n_verts, faces):
        """Connected-piece id for every face (union-find over shared vertices)."""
        parent = list(range(n_verts))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for face in faces:
            root = find(face[0])
            for v in face[1:]:
                other = find(v)
                if other != root:
                    parent[other] = root
        return [find(face[0]) for face in faces]

    def _mirror_geometry(self, obj, x: bool, y: bool, merge: float = 0.001):
        """Mirror mesh geometry and merge — produces a solid complete mesh, no modifiers."""
        mirror = obj.modifiers.new("_quadre_mirror", 'MIRROR')
        mirror.use_axis[0] = x
        mirror.use_axis[1] = y
        mirror.use_clip = True
        mirror.merge_threshold = merge
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mirror.name)

    def _remove_loose_geometry(self, bm):
        """Remove wire edges and stray vertices from the working copy."""
        for edge in [e for e in bm.edges if e.is_wire]:
            bm.edges.remove(edge)
        for vert in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(vert)

    def _count_connected_parts(self, bm):
        """Count disconnected pieces (islands) in the mesh."""
        bm.verts.index_update()
        seen = set()
        parts = 0
        for v in bm.verts:
            if v.index in seen:
                continue
            parts += 1
            stack = [v]
            while stack:
                cur = stack.pop()
                if cur.index in seen:
                    continue
                seen.add(cur.index)
                for e in cur.link_edges:
                    other = e.other_vert(cur)
                    if other.index not in seen:
                        stack.append(other)
        return parts

    def _make_decimated_copy(self, evaluated_obj, depsgraph, thin_tris):
        """Simplify a temporary copy of an oversized mesh down to the tri
        budget. Watertight shapes are voxel-remeshed (fast) and brought the
        rest of the way by coarser voxel passes (a thin shell: by edge
        collapse); open shapes are collapse-decimated from the start,
        because voxel remeshing turns an open shell into scraps. For a thin
        shell (armor, a cup, clothing) the voxel is never bigger than half
        the wall, so it comes through whole, not in pieces.

        Returns (the copy, whether the shape is a thin shell). A thin shell's
        copy is brought to thin_tris triangles, the size the engine will work
        at directly (see THIN_TRIS_PER_QUAD)."""
        temp_mesh = bpy.data.meshes.new_from_object(
            evaluated_obj, preserve_all_data_layers=False, depsgraph=depsgraph
        )
        temp_obj = bpy.data.objects.new("_quadre_decimate_tmp", temp_mesh)
        bpy.context.collection.objects.link(temp_obj)

        area = sum(p.area for p in temp_mesh.polygons)
        # Voxel remeshing yields roughly 2 triangles per voxel-sized
        # square of surface, so: voxel = sqrt(area * 2 / target_tris).
        # A fixed size can EXPLODE the count on larger meshes
        voxel = math.sqrt(area * 2.0 / DECIMATE_TARGET_TRIS) if area > 0 else 0.02

        # Thin-wall rule (THIN_WALL_RESEARCH_2026-07-06; the Goblin Armor,
        # QUADRE_THIN_SHELL_DESIGN_2026-11-06): a voxel bigger than half the
        # wall can't see the cavity between two walls, fuses them, and
        # breaks the shell into pieces (an 8 mm armor shell came back as 20
        # fragments). Characteristic wall ≈ 2·volume/area — only meaningful
        # on a closed mesh. The voxel is capped at half the wall; the count
        # is then brought down by edge collapse, never by a coarser voxel
        is_closed = False
        thin = False
        budget_max, budget_target = MAX_INPUT_TRIS, DECIMATE_TARGET_TRIS
        if area > 0:
            bm_check = bmesh.new()
            bm_check.from_mesh(temp_mesh)
            is_closed = all(not e.is_boundary for e in bm_check.edges)
            if is_closed:
                thickness = 2.0 * abs(bm_check.calc_volume(signed=True)) / area
                if voxel > thickness / 2.0:
                    thin = True
                    voxel = thickness / 2.0
                    budget_max = budget_target = thin_tris
                    self.report(
                        {'INFO'},
                        "Thin walls — simplifying at a finer size so they come through whole",
                    )
            bm_check.free()

        prev_active = bpy.context.view_layer.objects.active
        bpy.context.view_layer.objects.active = temp_obj
        try:
            voxel_ok = False
            voxel_tried = False
            if is_closed and 2.0 * area / (voxel * voxel) <= VOXEL_MAX_TRIS:
                voxel_tried = True
                mod = temp_obj.modifiers.new("_quadre_decimate", 'REMESH')
                mod.mode = 'VOXEL'
                mod.voxel_size = voxel
                bpy.ops.object.modifier_apply(modifier=mod.name)
                tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
                # Over budget. A thin shell: collapse edges down to it (1–3 s
                # on a few hundred thousand triangles); re-voxelizing coarser,
                # as 0.4.7 did, is what shredded thin shells. Any other shape:
                # the coarser voxel passes 0.4.7 made, pass for pass. The
                # engine's layout is touchy about the copy it is handed, and
                # collapsing ordinary sculpts too (0.4.8 to 0.4.12) moved
                # which Quad Counts draw a broken layout: the class Chibi's
                # eye sockets came out as ramps at 1,500 (2026-11-30). With
                # this an ordinary sculpt gets the copy, and so the quads,
                # that 0.4.7 gave it
                if tris > budget_max and thin:
                    self._collapse(temp_obj, budget_target)
                    tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
                elif tris > budget_max:
                    for _ in range(2):
                        voxel *= 1.5
                        mod = temp_obj.modifiers.new("_quadre_decimate", 'REMESH')
                        mod.mode = 'VOXEL'
                        mod.voxel_size = voxel
                        bpy.ops.object.modifier_apply(modifier=mod.name)
                        tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
                        if tris <= MAX_INPUT_TRIS:
                            break
                voxel_ok = tris >= VOXEL_SCRAPS_TRIS

            if not voxel_ok:
                # An open shape (a hand cut at the wrist, a head with no
                # neck cap) has no inside for the voxel grid to fill: it
                # came back as two 6-face scraps on the benchmark hand, and
                # the engine never returns from scraps (2026-10-02). Start
                # again from the real surface and collapse edges instead —
                # slower, but it keeps open borders where they are
                if voxel_tried:
                    scraps = temp_obj.data
                    temp_obj.data = bpy.data.meshes.new_from_object(
                        evaluated_obj, preserve_all_data_layers=False, depsgraph=depsgraph
                    )
                    bpy.data.meshes.remove(scraps)
                self._collapse(temp_obj, budget_target)
        finally:
            bpy.context.view_layer.objects.active = prev_active
        return temp_obj, thin

    def _collapse(self, obj, target_tris):
        """Edge-collapse the active object's mesh down to about target_tris."""
        tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        mod = obj.modifiers.new("_quadre_decimate", 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = min(1.0, target_tris / max(tris, 1))
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)

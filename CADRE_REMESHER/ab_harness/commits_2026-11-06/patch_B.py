"""Change B (0.4.9): thin shells skip the engine's rebuild and get a copy at Quadre's own size.
Run from CADRE_REMESHER: python3 patch_B.py"""
import sys

def sub(path, old, new, count=1):
    s = open(path).read()
    assert s.count(old) == count, (path, old[:60], s.count(old))
    open(path, 'w').write(s.replace(old, new))

# ---------------- operator.py ----------------
P = 'quadre/operator.py'

sub(P, """# A wall-safe voxel pass expected to make more triangles than this (a big,
# paper-thin sheet) would be slow and hungry: collapse the sculpt instead
VOXEL_MAX_TRIS = 1_500_000
""", """# A wall-safe voxel pass expected to make more triangles than this (a big,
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
""")

# _Job carries whether the engine rebuilds the surface
sub(P, """    def __init__(self, qw, target_faces, quad_count, obj_name,
                 original_location, sym_x, sym_y, n_parts, ref_co, ref_no,
                 engine_matrix, host_dir):
        self.qw = qw
""", """    def __init__(self, qw, target_faces, quad_count, obj_name,
                 original_location, sym_x, sym_y, n_parts, ref_co, ref_no,
                 engine_matrix, host_dir, engine_rebuild=True):
        self.qw = qw
        # False for a thin shell: the copy handed over is already at the
        # engine's working size, and its own rebuild would blow that up
        self.engine_rebuild = engine_rebuild
""")

sub(P, """                if step[0] == 'rebuild':
                    stages.rebuild(qw)
""", """                if step[0] == 'rebuild':
                    stages.rebuild(qw, remesh=len(step) < 3 or str(step[2]) != '0')
""")

sub(P, """            failure = self._engine([('rebuild', self.qw.mesh_path)])[0]
""", """            failure = self._engine([
                ('rebuild', self.qw.mesh_path, 1 if self.engine_rebuild else 0)
            ])[0]
""")

# _prep: the budget for a thin shell, computed before the copy is made
sub(P, """            tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
            simplified = tri_count > MAX_INPUT_TRIS
            if simplified:
                self.report({'INFO'}, f"Shape has {tri_count:,} triangles — simplifying a copy first...")
                temp_obj = self._make_decimated_copy(evaluated_obj, depsgraph)
                source_mesh = temp_obj.data
            else:
                source_mesh = mesh
""", """            tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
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
""")

sub(P, """            sym_divisor = (2 if sym_x else 1) * (2 if sym_y else 1)
            target_faces = max(props.quad_count // sym_divisor, 1)

            return _Job(
""", """            target_faces = max(props.quad_count // sym_divisor, 1)

            return _Job(
""")

sub(P, """                engine_matrix=matrix.to_4x4(),
                host_dir=os.path.dirname(bpy.app.binary_path),
            )
""", """                engine_matrix=matrix.to_4x4(),
                host_dir=os.path.dirname(bpy.app.binary_path),
                engine_rebuild=not thin,
            )
""")

# _make_decimated_copy: takes the thin-shell budget, returns (copy, thin)
sub(P, """    def _make_decimated_copy(self, evaluated_obj, depsgraph):
        \"\"\"Simplify a temporary copy of an oversized mesh down to the tri
        budget. Watertight shapes are voxel-remeshed (fast) and brought the
        rest of the way by edge collapse; open shapes are collapse-decimated
        from the start, because voxel remeshing turns an open shell into
        scraps. The voxel is never bigger than half the wall, so a thin
        shell (armor, a cup, clothing) comes through whole, not in pieces.\"\"\"
""", """    def _make_decimated_copy(self, evaluated_obj, depsgraph, thin_tris):
        \"\"\"Simplify a temporary copy of an oversized mesh down to the tri
        budget. Watertight shapes are voxel-remeshed (fast) and brought the
        rest of the way by edge collapse; open shapes are collapse-decimated
        from the start, because voxel remeshing turns an open shell into
        scraps. The voxel is never bigger than half the wall, so a thin
        shell (armor, a cup, clothing) comes through whole, not in pieces.

        Returns (the copy, whether the shape is a thin shell). A thin shell's
        copy is brought to thin_tris triangles, the size the engine will work
        at directly (see THIN_TRIS_PER_QUAD).\"\"\"
""")

sub(P, """        is_closed = False
        if area > 0:
            bm_check = bmesh.new()
            bm_check.from_mesh(temp_mesh)
            is_closed = all(not e.is_boundary for e in bm_check.edges)
            if is_closed:
                thickness = 2.0 * abs(bm_check.calc_volume(signed=True)) / area
                if voxel > thickness / 2.0:
                    voxel = thickness / 2.0
                    self.report(
                        {'INFO'},
                        "Thin walls — simplifying at a finer size so they come through whole",
                    )
            bm_check.free()
""", """        is_closed = False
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
""")

sub(P, """                if tris > MAX_INPUT_TRIS:
                    self._collapse(temp_obj, DECIMATE_TARGET_TRIS)
                    tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
                voxel_ok = tris >= VOXEL_SCRAPS_TRIS
""", """                if tris > budget_max:
                    self._collapse(temp_obj, budget_target)
                    tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
                voxel_ok = tris >= VOXEL_SCRAPS_TRIS
""")

sub(P, """                self._collapse(temp_obj, DECIMATE_TARGET_TRIS)
        finally:
            bpy.context.view_layer.objects.active = prev_active
        return temp_obj
""", """                self._collapse(temp_obj, budget_target)
        finally:
            bpy.context.view_layer.objects.active = prev_active
        return temp_obj, thin
""")

# ---------------- stages.py ----------------
S = 'quadre/stages.py'
sub(S, """def rebuild(qw):
    \"\"\"Step 1: the engine's own clean triangle copy of the shape, with its
    crease list and its own flow map.\"\"\"
    for stale in (qw.remeshed_path, qw.field_path):
        if os.path.exists(stale):
            os.remove(stale)
    qw.remeshAndField(remesh=True, enableSharp=True, sharpAngle=SHARP_ANGLE)
""", """def rebuild(qw, remesh=True):
    \"\"\"Step 1: the engine's own clean triangle copy of the shape, with its
    crease list and its own flow map. With remesh off the engine keeps the
    triangles it was handed (a thin shell: see operator.THIN_TRIS_PER_QUAD)
    and only writes the crease list and the map.\"\"\"
    for stale in (qw.remeshed_path, qw.field_path):
        if os.path.exists(stale):
            os.remove(stale)
    qw.remeshAndField(remesh=remesh, enableSharp=True, sharpAngle=SHARP_ANGLE)
""")

# ---------------- engine_runner.py ----------------
E = 'quadre/engine_runner.py'
sub(E, """    python engine_runner.py <seconds> <ready file> rebuild <mesh.obj>
""", """    python engine_runner.py <seconds> <ready file> rebuild <mesh.obj> [<remesh 1|0>]
""")
sub(E, """        if step == 'rebuild':
            stages.rebuild(qw)
""", """        if step == 'rebuild':
            stages.rebuild(qw, remesh=len(argv) < 5 or argv[4] != '0')
""")

# ---------------- version ----------------
sub('quadre/__init__.py', '"version": (0, 4, 8),', '"version": (0, 4, 9),')
sub('quadre/blender_manifest.toml', 'version = "0.4.8"', 'version = "0.4.9"')
print("patch B applied")

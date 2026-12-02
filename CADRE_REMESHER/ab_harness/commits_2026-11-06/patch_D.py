"""Change D (0.4.11): tiny holes the engine leaves in a closed shape are closed.
Run from CADRE_REMESHER: python3 patch_D.py"""

def sub(path, old, new, count=1):
    s = open(path).read()
    assert s.count(old) == count, (path, old[:70], s.count(old))
    open(path, 'w').write(s.replace(old, new))

P = 'quadre/operator.py'

sub(P, """THIN_TRIS_PER_QUAD = 8
THIN_MIN_TRIS = 20_000
THIN_MAX_TRIS = 100_000
""", """THIN_TRIS_PER_QUAD = 8
THIN_MIN_TRIS = 20_000
THIN_MAX_TRIS = 100_000

# Where a closed shape has a strip narrower than a quad (the wall of a
# recess in the Goblin Armor), the engine leaves that patch out and the
# result has a small hole. A hole with up to this many edges is closed with
# quads; bigger ones are reported, because they mean the Quad Count is too
# low for the shape. The input must have been closed: on an open shape a
# small boundary loop may be real (an eye socket cut through)
MAX_HOLE_EDGES = 16
""")

sub(P, """                 engine_matrix, host_dir, engine_rebuild=True):
        self.qw = qw
        # False for a thin shell: the copy handed over is already at the
        # engine's working size, and its own rebuild would blow that up
        self.engine_rebuild = engine_rebuild
""", """                 engine_matrix, host_dir, engine_rebuild=True, input_closed=False):
        self.qw = qw
        # False for a thin shell: the copy handed over is already at the
        # engine's working size, and its own rebuild would blow that up
        self.engine_rebuild = engine_rebuild
        # A closed input has no real borders: any small boundary loop in
        # the result is the engine's, and gets closed
        self.input_closed = input_closed
""")

sub(P, """            n_parts = self._count_connected_parts(bm)
""", """            n_parts = self._count_connected_parts(bm)
            # Read before the symmetry cut opens the shape along the plane
            input_closed = not any(e.is_boundary for e in bm.edges)
""")

sub(P, """                engine_rebuild=not thin,
            )
""", """                engine_rebuild=not thin,
                input_closed=input_closed,
            )
""")

sub(P, """            final_mesh = importer.import_mesh(job.result_path)
            final_mesh.shade_smooth()
""", """            final_mesh = importer.import_mesh(job.result_path)
            final_mesh.shade_smooth()

            holes_closed, holes_left = 0, 0
            if job.input_closed:
                holes_closed, holes_left = self._close_small_holes(
                    final_mesh, job.sym_x, job.sym_y
                )
""")

sub(P, """            face_count = len(final_obj.data.polygons)
            summary = (
                f"Done! Clean shape has {face_count:,} faces "
                f"(you asked for {job.quad_count:,})"
            )
""", """            face_count = len(final_obj.data.polygons)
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
""")

sub(P, """    def _face_pieces(self, n_verts, faces):
""", """    def _close_small_holes(self, mesh, sym_x, sym_y):
        \"\"\"Close boundary loops of up to MAX_HOLE_EDGES edges with quads (a
        stray triangle at most). Loops touching a mirror plane are the
        symmetry cut, not holes, and are left alone. Returns (closed, left).\"\"\"
        bm = bmesh.new()
        bm.from_mesh(mesh)

        def on_plane(v):
            return (sym_x and abs(v.co.x) < relax.PLANE_EPS) or (
                sym_y and abs(v.co.y) < relax.PLANE_EPS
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
""")

sub('quadre/__init__.py', '"version": (0, 4, 10),', '"version": (0, 4, 11),')
sub('quadre/blender_manifest.toml', 'version = "0.4.10"', 'version = "0.4.11"')
print("patch D applied")

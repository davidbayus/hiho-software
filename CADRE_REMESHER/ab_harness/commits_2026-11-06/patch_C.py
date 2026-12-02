"""Change C (0.4.10): results come back shaded smooth. Run from CADRE_REMESHER: python3 patch_C.py"""

def sub(path, old, new, count=1):
    s = open(path).read()
    assert s.count(old) == count, (path, old[:60], s.count(old))
    open(path, 'w').write(s.replace(old, new))

P = 'quadre/operator.py'
sub(P, """            # Import the result
            final_mesh = importer.import_mesh(job.result_path)
""", """            # Import the result. Clean quads are for sculpting, subdividing
            # and rigging, so they come back shaded smooth, the way the paid
            # remesher's do (it copies the input's shading; a sculpt is
            # smooth). A hard-surface student is one Shade Flat away
            final_mesh = importer.import_mesh(job.result_path)
            final_mesh.shade_smooth()
""")
sub('quadre/__init__.py', '"version": (0, 4, 9),', '"version": (0, 4, 10),')
sub('quadre/blender_manifest.toml', 'version = "0.4.9"', 'version = "0.4.10"')
print("patch C applied")

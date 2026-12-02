"""Experiment: feature LOOPS from fold-band boundaries (2026-11-06 afternoon).

The chain finder (crease_test.py) hands the engine fragments: arcs, loose
ends, doubled lines, and the engine answers with T-junctions and pole knots.
Here the copy is split into fold bands (bent more than a threshold at the
quad scale) and calm regions; the boundaries between the two are closed
loops by construction, one ring round a dish, two rings round a wall. Those
loops are smoothed onto the sculpt and marked as feature lines.

env: QREGION_TH (20, degrees per quad edge), QREGION_MINLEN (8 quad edges),
QREGION_MINBAND (30 faces: smaller fold blobs are noise), QREGION_MINCALM
(60 faces: smaller calm islands inside a band are filled), QREGION_DILATE (1),
QREGION_OUT (.npz of the kept loops + offset).
"""
import os, time
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

from .crease_test import _bvh

TH = float(os.environ.get('QREGION_TH', 20))
MINLEN = float(os.environ.get('QREGION_MINLEN', 8))
MINBAND = int(os.environ.get('QREGION_MINBAND', 30))
MINCALM = int(os.environ.get('QREGION_MINCALM', 60))
DILATE = int(os.environ.get('QREGION_DILATE', 1))
SMOOTH_ROUNDS = int(os.environ.get('QREGION_SMOOTH', 10))


def _bend(bm, bvh, quad_count):
    """Strongest bend per vertex (degrees per quad edge), read at the quad scale
    from the COPY's own normals averaged over a radius: the dense sculpt's
    stroke noise made the old probe read folds everywhere (median 39 deg on
    the Goblin Armor's flat plates)."""
    bm.normal_update(); bm.verts.ensure_lookup_table()
    area = sum(f.calc_area() for f in bm.faces)
    L0 = (area / quad_count) ** 0.5
    h = float(os.environ.get('QREGION_H', 0.5)) * L0
    r = float(os.environ.get('QREGION_R', 0.35)) * L0
    P = np.array([v.co[:] for v in bm.verts]); N = np.array([v.normal[:] for v in bm.verts])
    kd = KDTree(len(P))
    for i in range(len(P)):
        kd.insert(P[i], i)
    kd.balance()

    def normal(p):
        hits = kd.find_range(p, r)
        if hits:
            n = N[[hh[1] for hh in hits]].sum(0)
        else:
            n = N[kd.find(p)[1]]
        L = np.linalg.norm(n)
        return n / L if L > 0 else n

    def curv(p, d):
        n1 = normal(p + h * d); n2 = normal(p - h * d)
        return float(np.degrees(np.dot(n1 - n2, d) / (2 * h) * L0))

    strong = np.zeros(len(P))
    for i in range(len(P)):
        n = N[i]
        a = np.cross(n, (1.0, 0, 0) if abs(n[0]) < 0.9 else (0, 1.0, 0)); a /= max(np.linalg.norm(a), 1e-12)
        b = np.cross(n, a)
        k = [curv(P[i], np.cos(t) * a + np.sin(t) * b) for t in (0, np.pi / 4, np.pi / 2, 3 * np.pi / 4)]
        m, bb, cc = sum(k) / 4, (k[0] - k[2]) / 2, (k[1] - k[3]) / 2
        R = (bb * bb + cc * cc) ** 0.5
        strong[i] = max(abs(m + R), abs(m - R))
    return strong, L0, P


def _components(faces, in_set, adjacency):
    """Connected components of the faces in in_set (bool per face)."""
    comp = -np.ones(len(faces), dtype=np.int64)
    n = 0
    for f in range(len(faces)):
        if not in_set[f] or comp[f] >= 0:
            continue
        stack = [f]; comp[f] = n
        while stack:
            g = stack.pop()
            for h in adjacency[g]:
                if in_set[h] and comp[h] < 0:
                    comp[h] = n; stack.append(h)
        n += 1
    return comp, n


def mark(bm, dense_mesh, matrix, quad_count, offset=(0, 0, 0), sym_x=False, sym_y=False):
    t0 = time.time()
    bvh = _bvh(dense_mesh, matrix)
    bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    strong, L0, P = _bend(bm, bvh, quad_count)
    fold_v = strong >= TH
    nF = len(bm.faces)
    # A face is in a band when its corners bend that much on average; "any
    # corner" marked every big flat face, because collapse decimation crowds
    # the vertices onto the fillets and a flat face borrows their corners
    fold_f = np.array([np.mean([strong[v.index] for v in f.verts]) >= TH for f in bm.faces], dtype=bool)
    areas = np.array([f.calc_area() for f in bm.faces])
    adjacency = [[g.index for e in f.edges for g in e.link_faces if g is not f] for f in bm.faces]
    for _ in range(DILATE - 1):
        grow = fold_f.copy()
        for f in np.nonzero(fold_f)[0]:
            for g in adjacency[f]:
                grow[g] = True
        fold_f = grow
    # Drop fold blobs too small to be a feature, fill calm islands inside bands
    comp, n = _components(bm.faces, fold_f, adjacency)
    sizes = np.bincount(comp[comp >= 0], minlength=n)
    for f in np.nonzero(fold_f)[0]:
        if sizes[comp[f]] < MINBAND:
            fold_f[f] = False
    comp, n = _components(bm.faces, ~fold_f, adjacency)
    sizes = np.bincount(comp[comp >= 0], minlength=n)
    for f in np.nonzero(~fold_f)[0]:
        if sizes[comp[f]] < MINCALM:
            fold_f[f] = True
    # Boundary edges between band and calm, linked into loops
    eps = 1e-4 * float(np.linalg.norm(P.max(0) - P.min(0)))
    boundary = [e for e in bm.edges if len(e.link_faces) == 2 and fold_f[e.link_faces[0].index] != fold_f[e.link_faces[1].index]]
    around = {}
    for e in boundary:
        for v in e.verts:
            around.setdefault(v.index, []).append(e)
    seen = set(); loops = []
    for e0 in boundary:
        if e0.index in seen:
            continue
        # walk the loop
        chain_e = [e0]; seen.add(e0.index)
        for direction in (0, 1):
            v = e0.verts[direction]
            while True:
                nxt = [e for e in around.get(v.index, []) if e.index not in seen]
                if len(nxt) != 1:
                    break
                e = nxt[0]; seen.add(e.index)
                if direction == 0:
                    chain_e.insert(0, e)
                else:
                    chain_e.append(e)
                v = e.other_vert(v)
        loops.append(chain_e)
    kept = []; out = {}; total_marked = 0
    for chain_e in loops:
        length = sum(e.calc_length() for e in chain_e) / L0
        if length < MINLEN:
            continue
        # ordered vertices along the loop
        verts = []
        if len(chain_e) == 1:
            verts = [chain_e[0].verts[0], chain_e[0].verts[1]]
        else:
            first = [v for v in chain_e[0].verts if v not in chain_e[1].verts][0]
            verts = [first]
            for e in chain_e:
                verts.append(e.other_vert(verts[-1]))
        closed = verts[0] is verts[-1]
        X = np.array([v.co[:] for v in verts])
        on_mirror = [(sym_x and abs(v.co.x) < eps) or (sym_y and abs(v.co.y) < eps) for v in verts]
        # Smooth the zigzag out along the loop, stay on the sculpt, hold the ends and mirror points
        for _ in range(SMOOTH_ROUNDS):
            Y = X.copy()
            if closed:
                Y[:-1] = 0.25 * np.roll(X[:-1], 1, 0) + 0.5 * X[:-1] + 0.25 * np.roll(X[:-1], -1, 0); Y[-1] = Y[0]
            else:
                Y[1:-1] = 0.25 * X[:-2] + 0.5 * X[1:-1] + 0.25 * X[2:]
            for i in range(len(Y)):
                if on_mirror[i] or (not closed and i in (0, len(Y) - 1)):
                    Y[i] = X[i]; continue
                hit = bvh.find_nearest(Vector(Y[i]))
                if hit[0] is not None:
                    Y[i] = hit[0]
            X = Y
        for v, x in zip(verts, X):
            v.co = x
        for e in chain_e:
            e.smooth = False
        total_marked += len(chain_e)
        kept.append(round(float(length), 1))
        out[f'loop{len(kept)}'] = X + np.array(offset)
    bm.normal_update()
    print(f"QREGION fold verts {int(fold_v.sum())} of {len(P)}, band faces {int(fold_f.sum())} of {nF} ({100 * areas[fold_f].sum() / areas.sum():.0f}% of area), loops found {len(loops)}, "
          f"kept {len(kept)} ({sorted(kept, reverse=True)} quad edges), {total_marked} edges marked, L0 {L0:.4f}, {time.time() - t0:.1f}s", flush=True)
    if os.environ.get('QREGION_OUT'):
        np.savez(os.environ['QREGION_OUT'], L0=L0, offset=np.array(offset), **out)
    return len(kept)

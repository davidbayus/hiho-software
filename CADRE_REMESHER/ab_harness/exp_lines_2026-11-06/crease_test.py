"""Experiment, not shipped: find fold lines on the original sculpt and mark them on the copy handed
to the engine. Design: ../../QUADRE_CREASE_LINES_DESIGN_2026-10-04.md (Steps A to D, first cut).

Dropped into a scratch copy of quadre/ and called from the operator just before it marks sharp edges
(see README). env: QCREASE_TH (60 degrees per even-quad edge), QCREASE_RATIO (3), QCREASE_PEAK (1.5: the bend on the line against the bend one
quad edge to either side; a tube bends the same all the way round and is not a fold), QCREASE_MINLEN (8
quad edges), QCREASE_PINCH (0.36: how far a marked line is pushed into its fold,
in side-edge lengths; 0 = off), QCREASE_MINFOLD (24), QCREASE_CAP (0.15), QCREASE_MAX (how many lines to keep, longest first; 0 = all), QCREASE_OUT (.npz of the
kept lines, in the mesh's own space plus `offset`).
"""
import os, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

TH = float(os.environ.get('QCREASE_TH', 60))
RATIO = float(os.environ.get('QCREASE_RATIO', 3))
MINLEN = float(os.environ.get('QCREASE_MINLEN', 8))
MAXN = int(os.environ.get('QCREASE_MAX', 0))
PEAK = float(os.environ.get('QCREASE_PEAK', 1.5))
PINCH = float(os.environ.get('QCREASE_PINCH', 0))   # tried 2026-10-04: made things much worse, leave at 0
MINFOLD = float(os.environ.get('QCREASE_MINFOLD', 24))   # degrees the copy must fold along a kept line
CAP = float(os.environ.get('QCREASE_CAP', 0.15))        # kept lines, as a share of all edge length at the typed count
AFTER = bool(os.environ.get('QCREASE_AFTER'))          # put the lines in after the engine's first step instead
LAST = []


def _bvh(dense_mesh, matrix):
    n = len(dense_mesh.vertices)
    co = np.empty(n * 3); dense_mesh.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3) @ np.array(matrix.to_3x3()).T
    dense_mesh.calc_loop_triangles()
    tri = np.empty(len(dense_mesh.loop_triangles) * 3, dtype=np.int32)
    dense_mesh.loop_triangles.foreach_get('vertices', tri)
    return BVHTree.FromPolygons(co.tolist(), tri.reshape(-1, 3).tolist())


def find(bm, bvh, quad_count, exclude=None):
    bm.normal_update(); bm.verts.ensure_lookup_table()
    area = sum(f.calc_area() for f in bm.faces)
    L0 = (area / quad_count) ** 0.5
    h, r = 0.25 * L0, 0.10 * L0
    nV = len(bm.verts)
    P = np.array([v.co[:] for v in bm.verts]); N = np.array([v.normal[:] for v in bm.verts])

    def normal(p, a, b):
        n = np.zeros(3); loc = None
        for off in (0 * a, r * a, -r * a, r * b, -r * b):
            hit = bvh.find_nearest(Vector(p + off))
            if hit[0] is not None:
                n += np.array(hit[1])
                if loc is None:
                    loc = np.array(hit[0])
        L = np.linalg.norm(n)
        return (n / L if L > 0 else n), (p if loc is None else loc)

    def curv(p, d, o):                       # signed, degrees per L0
        n1, p1 = normal(p + h * d, d, o); n2, p2 = normal(p - h * d, d, o)
        span = np.linalg.norm(p1 - p2)
        return 0.0 if span < 1e-12 else float(np.degrees(np.dot(n1 - n2, (p1 - p2) / span) / span * L0))

    strong = np.zeros(nV); other = np.zeros(nV); along = np.zeros((nV, 3))
    for i in range(nV):
        n = N[i]
        a = np.cross(n, (1.0, 0, 0) if abs(n[0]) < 0.9 else (0, 1.0, 0)); a /= max(np.linalg.norm(a), 1e-12)
        b = np.cross(n, a)
        k = [curv(P[i], np.cos(t) * a + np.sin(t) * b, -np.sin(t) * a + np.cos(t) * b) for t in (0, np.pi / 4, np.pi / 2, 3 * np.pi / 4)]
        m, bb, cc = sum(k) / 4, (k[0] - k[2]) / 2, (k[1] - k[3]) / 2
        R = (bb * bb + cc * cc) ** 0.5; t1 = 0.5 * np.arctan2(cc, bb)
        if abs(m + R) < abs(m - R):
            t1 += np.pi / 2; strong[i], other[i] = abs(m - R), abs(m + R)
        else:
            strong[i], other[i] = abs(m + R), abs(m - R)
        along[i] = -np.sin(t1) * a + np.cos(t1) * b      # the fold runs across its strong bend
    cand = (strong >= min(TH, 20.0)) & (strong >= 0.6 * RATIO * other)
    if exclude is not None:
        cand &= ~exclude
    peak = np.zeros(nV, dtype=bool)
    for i in np.nonzero(cand)[0]:
        ac = np.cross(along[i], N[i])
        side = [abs(curv(P[i] + s * L0 * ac, ac, along[i])) for s in (1.0, -1.0)]
        peak[i] = strong[i] >= PEAK * 0.5 * (side[0] + side[1])
    weak = cand & peak & (strong >= 0.6 * TH)
    cand = weak & (strong >= TH) & (strong >= RATIO * other)

    ring1 = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]

    def reach(v):            # one or two edges away: {vertex: the vertex in between, or None}
        out = {u: None for u in ring1[v]}
        for u in ring1[v]:
            for w in ring1[u]:
                if w != v and w not in out:
                    out[w] = u
        return out
    kd = KDTree(nV)
    for i in range(nV):
        kd.insert(P[i], i)
    kd.balance()
    used = np.zeros(nV, dtype=bool)
    chains = []
    for seed in np.argsort(-strong):
        if strong[seed] < TH:
            break
        if used[seed] or not cand[seed]:
            continue
        halves = []
        for sign in (1.0, -1.0):
            path = []; v = seed; t = sign * along[seed]
            while True:
                best, bs, mid = None, 0.0, None
                for u, via in reach(v).items():
                    if used[u] or not weak[u] or u == seed or u in path:
                        continue
                    e = P[u] - P[v]; L = np.linalg.norm(e)
                    if L > 0 and np.dot(e, t) / L > 0.8 and strong[u] > bs:
                        best, bs, mid = u, strong[u], via
                if best is None:
                    break
                e = P[best] - P[v]
                t = along[best] if np.dot(along[best], e) > 0 else -along[best]
                if mid is not None and mid not in path and mid != seed:
                    path.append(mid)
                path.append(best); v = best
            halves.append(path)
        chain = halves[1][::-1] + [seed] + halves[0]
        # On a ring the two halves meet: keep each vertex once
        seen_v = set(); dedup = []
        for v in chain:
            if v in seen_v:
                break
            seen_v.add(v); dedup.append(v)
        chain = dedup
        # A long chain whose ends come back together is a ring: close it
        # through up to three edges, so the engine sees a loop, not a gap
        if len(chain) >= 10 and chain[0] != chain[-1] and np.linalg.norm(P[chain[0]] - P[chain[-1]]) < 1.5 * L0:
            in_chain = set(chain)
            prev = {chain[-1]: None}; frontier = [chain[-1]]; found = None
            for _ in range(3):
                nxt = []
                for a in frontier:
                    for b in ring1[a]:
                        if b == chain[0]:
                            prev[b] = a; found = b; break
                        if b not in prev and b not in in_chain:
                            prev[b] = a; nxt.append(b)
                    if found is not None:
                        break
                if found is not None:
                    break
                frontier = nxt
            if found is not None:
                path = []; v = found; walked = set()
                while prev[v] is not None and v not in walked and len(path) < 8:
                    walked.add(v); path.append(v); v = prev[v]
                if path and path[0] == chain[0]:
                    chain = chain + path[::-1]
        for v in chain:
            for (_, u, _) in kd.find_range(P[v], L0):
                # The other rim of a narrow wall runs within a quad edge of
                # this one and faces another way: it is its own line
                if float(np.dot(N[u], N[v])) > float(os.environ.get('QCREASE_SAMESIDE', 0.5)):
                    used[u] = True
        length = sum(np.linalg.norm(P[chain[i + 1]] - P[chain[i]]) for i in range(len(chain) - 1)) / L0
        if length >= MINLEN:
            chains.append((length, chain))
    chains.sort(key=lambda c: -c[0])
    if MAXN:
        chains = chains[:MAXN]
    return chains, L0, int(cand.sum())


def mark(bm, dense_mesh, matrix, quad_count, offset=(0, 0, 0), sym_x=False, sym_y=False):
    t0 = time.time()
    bvh = _bvh(dense_mesh, matrix)
    bm.verts.ensure_lookup_table(); bm.normal_update()
    L0 = (sum(f.calc_area() for f in bm.faces) / quad_count) ** 0.5
    P = np.array([v.co[:] for v in bm.verts])
    eps = 1e-4 * float(np.linalg.norm(P.max(0) - P.min(0)))
    on_mirror = np.zeros(len(P), dtype=bool)
    if sym_x:
        on_mirror |= np.abs(P[:, 0]) < eps
    if sym_y:
        on_mirror |= np.abs(P[:, 1]) < eps
    border = [v.index for v in bm.verts if v.is_boundary and not on_mirror[v.index]]
    exclude = np.zeros(len(P), dtype=bool)          # Step C: nothing within one quad edge of an open border
    if border:
        kd = KDTree(len(border))
        for k, b in enumerate(border):
            kd.insert(P[b], k)
        kd.balance()
        for v in range(len(P)):
            exclude[v] = kd.find(P[v])[2] < L0
    chains, L0, ncand = find(bm, bvh, quad_count, exclude)
    out = {}; kept = []; dropped = {'wanders': 0, 'too softly folded': 0, 'over the length cap': 0}
    cap = CAP * 2.0 * quad_count                     # all edge length at the typed count is about 2 x quads
    total = 0.0; LAST.clear()
    for length, chain in chains:
        # Step C: a line that stops just short of the mirror plane is carried on to it
        for end in (0, -1):
            v = chain[end]; steps = []
            for _ in range(8):
                if on_mirror[v]:
                    break
                axis = [k for k, on in ((0, sym_x), (1, sym_y)) if on]
                if not axis:
                    break
                k = min(axis, key=lambda a: abs(P[v][a]))
                if abs(P[v][k]) > 1.5 * L0:
                    break
                nxt = min((e.other_vert(bm.verts[v]).index for e in bm.verts[v].link_edges), key=lambda u: abs(P[u][k]))
                if abs(P[nxt][k]) >= abs(P[v][k]) or nxt in chain or nxt in steps:
                    break
                steps.append(nxt); v = nxt
            if steps and on_mirror[v]:
                chain = (chain + steps) if end == -1 else (steps[::-1] + chain)
        X = np.array([bm.verts[v].co[:] for v in chain])
        pin = [0, len(X) - 1]
        for _ in range(10):                          # take the stair-steps out, stay on the sculpt
            X[1:-1] = 0.25 * X[:-2] + 0.5 * X[1:-1] + 0.25 * X[2:]
            for i in range(1, len(X) - 1):
                hit = bvh.find_nearest(Vector(X[i]))
                if hit[0] is not None:
                    X[i] = hit[0]
        seg = np.linalg.norm(X[1:] - X[:-1], axis=1); arc = np.concatenate([[0], np.cumsum(seg)])
        D = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
        A = np.abs(arc[:, None] - arc[None, :])
        if ((D < L0) & (A > 3 * L0) & (A < 0.8 * arc[-1])).any():       # Step C: turns back on itself
            dropped['wanders'] += 1
            continue
        if AFTER:
            LAST.append(X.copy()); out[f'line{len(kept)}'] = X + np.array(offset); kept.append(arc[-1] / L0)
            continue
        old = [bm.verts[v].co.copy() for v in chain]
        if not os.environ.get('QCREASE_NOMOVE'):
            for v, x in zip(chain, X):
                bm.verts[v].co = x
        edges = [bm.edges.get((bm.verts[a], bm.verts[b])) for a, b in zip(chain[:-1], chain[1:])]
        edges = [e for e in edges if e is not None and len(e.link_faces) == 2]
        bm.normal_update()
        fold = float(np.mean([np.degrees(e.calc_face_angle(0.0)) for e in edges])) if edges else 0.0
        reason = None
        if fold < MINFOLD:
            reason = 'too softly folded'              # the engine's rebuild would drop it anyway (design section 11)
        elif total + arc[-1] / L0 > cap:
            reason = 'over the length cap'
        if reason:
            dropped[reason] += 1
            for v, co in zip(chain, old):
                bm.verts[v].co = co
            continue
        for e in edges:
            e.smooth = False
        total += arc[-1] / L0
        out[f'line{len(kept)}'] = X + np.array(offset); kept.append(round(arc[-1] / L0, 1))
    bm.normal_update()
    print(f"QCREASE fold points {ncand}, lines found {len(chains)}, kept {len(kept)} ({[round(float(k), 1) for k in kept]} quad edges), "
          f"dropped {dropped}, L0 {L0:.4f}, {time.time() - t0:.1f}s")
    if os.environ.get('QCREASE_OUT'):
        np.savez(os.environ['QCREASE_OUT'], L0=L0, offset=np.array(offset), **out)
    return len(kept)

def _near_polyline(P, X):
    best = np.full(len(P), 1e18); pt = np.zeros((len(P), 3))
    for a, b in zip(X[:-1], X[1:]):
        ab = b - a; L2 = max(float(ab @ ab), 1e-20)
        t = np.clip(((P - a) @ ab) / L2, 0, 1)
        q = a + t[:, None] * ab
        d = np.linalg.norm(P - q, axis=1)
        m = d < best
        best[m] = d[m]; pt[m] = q[m]
    return best, pt


def inject(rem_path, sharp_path):
    """Design Step D, second route: lay the found lines on the engine's own rebuilt triangles
    (after its first step, so nothing can drop them) and add them to its line list."""
    if not LAST:
        return
    text = open(rem_path).read().split('\n')
    vi = [i for i, l in enumerate(text) if l.startswith('v ')]
    V = np.array([[float(x) for x in text[i].split()[1:4]] for i in vi])
    F = [[int(t.split('/')[0]) - 1 for t in l.split()[1:]] for l in text if l.startswith('f ')]
    V0 = V.copy()
    edge_face = {}; nbr = [set() for _ in range(len(V))]
    for fi, f in enumerate(F):
        for k in range(3):
            a, b = f[k], f[(k + 1) % 3]
            edge_face.setdefault((min(a, b), max(a, b)), []).append((fi, k))
            nbr[a].add(b); nbr[b].add(a)
    E = np.array(list(edge_face.keys()))
    mean_edge = float(np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1).mean())
    sharp_lines = [l for l in open(sharp_path).read().split('\n')[1:] if l.strip()]
    have = set()
    for l in sharp_lines:
        t = l.split(','); f = F[int(t[1])]; k = int(t[2])
        have.add((min(f[k], f[(k + 1) % 3]), max(f[k], f[(k + 1) % 3])))
    fixed = {v for e in have for v in e}
    added = 0; kept_lines = 0

    def path_between(u, w):
        prev = {u: None}; frontier = [u]
        for _ in range(4):
            nxt = []
            for a in frontier:
                for b in nbr[a]:
                    if b not in prev:
                        prev[b] = a; nxt.append(b)
                        if b == w:
                            out = [w]
                            while prev[out[-1]] is not None:
                                out.append(prev[out[-1]])
                            return out[::-1]
            frontier = nxt
        return None

    for X in LAST:
        seg = np.linalg.norm(X[1:] - X[:-1], axis=1)
        s = np.concatenate([[0], np.cumsum(seg)])
        t = np.arange(0, s[-1], 0.25 * mean_edge)
        samples = np.stack([np.interp(t, s, X[:, k]) for k in range(3)], 1)
        seq = []
        for p in samples:
            d = np.linalg.norm(V0 - p, axis=1); j = int(d.argmin())
            if d[j] < 0.75 * mean_edge and (not seq or seq[-1] != j):
                seq.append(j)
        path = seq[:1]
        for w in seq[1:]:
            hop = path_between(path[-1], w)
            if hop is None:
                continue
            for v in hop[1:]:
                if v in path:
                    path = path[:path.index(v) + 1]
                else:
                    path.append(v)
        if len(path) < 4:
            continue
        kept_lines += 1
        d, q = _near_polyline(V0[path], X)
        for v, target in zip(path, q):
            if v in fixed:
                continue
            old = V[v].copy(); V[v] = target
            for fi in {fi for b in nbr[v] for fi, _ in edge_face[(min(v, b), max(v, b))]}:
                a, b, c = F[fi]
                n0 = np.cross(V0[b] - V0[a], V0[c] - V0[a]); n1 = np.cross(V[b] - V[a], V[c] - V[a])
                if n0 @ n1 < 0.2 * np.linalg.norm(n0) * np.linalg.norm(n1):
                    V[v] = old
                    break
            fixed.add(v)
        for a, b in zip(path[:-1], path[1:]):
            key = (min(a, b), max(a, b))
            if key in have or key not in edge_face:
                continue
            have.add(key); added += 1
            for fi, k in edge_face[key]:
                sharp_lines.append(f"0,{fi},{k}")
    for i, v in zip(vi, V):
        text[i] = f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}"
    open(rem_path, 'w').write('\n'.join(text))
    open(sharp_path, 'w').write(f"{len(sharp_lines)}\n" + '\n'.join(sharp_lines) + '\n')
    print(f"QCREASE after step 1: {kept_lines} of {len(LAST)} lines laid on the rebuilt surface, {added} edges added to the line list")

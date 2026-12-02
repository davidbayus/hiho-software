"""Experiment, not shipped: automatic loop cuts on a finished quad mesh.

Design: ../../QUADRE_LOOP_CUTS_DESIGN_2026-10-04.md

blender -b --factory-startup --python loopcut.py -- <ref_world.obj> <asked> <sym: X|off> <in.obj> <out.obj>

env: LC_K (10, the rule's constant), LC_SHARE (0.5, which rung along a strip decides: 0.5 = median),
     LC_MAX (3 cuts per strip), LC_RAMP (1.3), LC_ROUNDS (40), LC_SHARP (40 degrees), LC_SMOOTH (10), LC_STEP (0.5), LC_NOEVEN=1
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ab_common import *
from size_rule import Probe
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

K = float(os.environ.get('LC_K', 10))
SHARE = float(os.environ.get('LC_SHARE', 0.5))
MAXCUT = int(os.environ.get('LC_MAX', 3))
RAMP = float(os.environ.get('LC_RAMP', 1.3))
ROUNDS = int(os.environ.get('LC_ROUNDS', 40))
SHARP = float(os.environ.get('LC_SHARP', 40))
SMOOTH = int(os.environ.get('LC_SMOOTH', 10))
STEP = float(os.environ.get('LC_STEP', 0.5))


def edge_table(faces):
    eid, E, ef = {}, [], []
    for fi, f in enumerate(faces):
        n = len(f)
        for k in range(n):
            a, b = f[k], f[(k + 1) % n]
            key = (a, b) if a < b else (b, a)
            if key not in eid:
                eid[key] = len(E); E.append(key); ef.append([])
            ef[eid[key]].append(fi)
    return eid, np.array(E, dtype=np.int64), ef


def edge_bend(V, E, probe):
    """Degrees per L0 the sculpt turns along each edge, probed at its midpoint."""
    T = np.zeros(len(E))
    for i, (a, b) in enumerate(E):
        d = V[b] - V[a]
        L = np.linalg.norm(d)
        if L < 1e-12:
            continue
        d /= L
        c = 0.5 * (V[a] + V[b])
        hit = probe.bvh.find_nearest(Vector(c))
        n = np.array(hit[1]) if hit[0] is not None else np.array((0.0, 0.0, 1.0))
        o = np.cross(n, d)
        T[i] = probe.bend(c, d, o)
    return T


def rule(T):
    return np.minimum(1.0, np.sqrt(K / np.maximum(T, 1e-6)))


def strips(faces, eid):
    parent = list(range(len(eid)))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    blocked = set()
    for f in faces:
        ids = [eid[(f[k], f[(k + 1) % len(f)]) if f[k] < f[(k + 1) % len(f)] else (f[(k + 1) % len(f)], f[k])] for k in range(len(f))]
        if len(f) != 4:
            blocked.update(ids)
            continue
        for x, y in ((ids[0], ids[2]), (ids[1], ids[3])):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry
    root = np.array([find(i) for i in range(len(eid))])
    return root, {root[b] for b in blocked}


def mirror_x(V, probe):
    """The mirror plane: the x value the most vertices share."""
    q = np.round(V[:, 0] / (1e-3 * probe.L0)).astype(np.int64)
    vals, counts = np.unique(q, return_counts=True)
    return float(V[q == vals[counts.argmax()], 0].mean())


def decide(V, faces, probe, sym):
    eid, E, ef = edge_table(faces)
    L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / probe.L0
    T = edge_bend(V, E, probe)
    want = np.clip(np.floor(L / rule(T) + 0.5) - 1, 0, MAXCUT).astype(int)
    root, blocked = strips(faces, eid)
    cuts = {}
    for r in np.unique(root):
        if r in blocked:
            cuts[r] = 0
            continue
        w = np.sort(want[root == r])
        cuts[r] = int(w[min(len(w) - 1, int((1.0 - SHARE) * len(w)))])
    if sym == 'X':
        kd = KDTree(len(V))
        for i, p in enumerate(V):
            kd.insert(p, i)
        kd.balance()
        cx = mirror_x(V, probe)
        partner = np.array([kd.find((2 * cx - p[0], p[1], p[2]))[1] for p in V])
        mirror = {}
        for i, (a, b) in enumerate(E):
            pa, pb = partner[a], partner[b]
            j = eid.get((pa, pb) if pa < pb else (pb, pa))
            if j is not None:
                mirror[root[i]] = root[j]
        for r, m in mirror.items():
            if r not in blocked and m not in blocked:
                cuts[r] = cuts[m] = max(cuts[r], cuts[m])
    k_edge = np.array([cuts[r] for r in root])
    cut_rungs = k_edge > 0
    stats = {
        'strips': len(cuts), 'strips_cut': sum(1 for c in cuts.values() if c > 0),
        'rungs_asking_pct': 100.0 * (want > 0).mean(),
        'cut_rungs_that_asked_pct': 100.0 * (want[cut_rungs] > 0).mean() if cut_rungs.any() else 0.0,
        'asking_reached_pct': 100.0 * np.minimum(want, k_edge).sum() / max(want.sum(), 1),
    }
    return eid, E, k_edge, stats


def cut(V, faces, eid, E, k_edge):
    verts = [v for v in V]
    pts = {}
    for i, (a, b) in enumerate(E):
        k = k_edge[i]
        row = [a]
        for s in range(1, k + 1):
            t = s / (k + 1)
            verts.append((1 - t) * V[a] + t * V[b]); row.append(len(verts) - 1)
        row.append(b)
        pts[i] = row
    def run(a, b):
        row = pts[eid[(a, b) if a < b else (b, a)]]
        return row if a < b else row[::-1]
    out = []
    for f in faces:
        if len(f) != 4:
            out.append(tuple(f))
            continue
        A, B, C, D = f
        bottom, top, left, right = run(A, B), run(D, C), run(A, D), run(B, C)
        nx, ny = len(bottom) - 1, len(left) - 1
        if nx == 1 and ny == 1:
            out.append(tuple(f))
            continue
        G = [[None] * (ny + 1) for _ in range(nx + 1)]
        for i in range(nx + 1):
            G[i][0], G[i][ny] = bottom[i], top[i]
        for j in range(ny + 1):
            G[0][j], G[nx][j] = left[j], right[j]
        for i in range(1, nx):
            for j in range(1, ny):
                s = i / nx
                verts.append((1 - s) * np.asarray(verts[left[j]]) + s * np.asarray(verts[right[j]]))
                G[i][j] = len(verts) - 1
        for i in range(nx):
            for j in range(ny):
                out.append((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    return np.array(verts), out


def lines(V, faces, eid, E, ef):
    """For every vertex that may slide: the neighbour pairs it slides between."""
    nV = len(V)
    FN = []
    for f in faces:
        n = np.zeros(3)
        for k in range(1, len(f) - 1):
            n += np.cross(V[f[k]] - V[f[0]], V[f[k + 1]] - V[f[0]])
        L = np.linalg.norm(n)
        FN.append(n / L if L > 0 else n)
    border = np.array([len(x) == 1 for x in ef])
    sharp = np.zeros(len(E), dtype=bool)
    cs = np.cos(np.radians(SHARP))
    for i, fl in enumerate(ef):
        if len(fl) == 2 and np.dot(FN[fl[0]], FN[fl[1]]) < cs:
            sharp[i] = True
    nbr = [[] for _ in range(nV)]            # (neighbour, edge id)
    for i, (a, b) in enumerate(E):
        nbr[a].append((b, i)); nbr[b].append((a, i))
    vf = [[] for _ in range(nV)]
    for fi, f in enumerate(faces):
        for v in f:
            vf[v].append(fi)
    quad = [len(f) == 4 for f in faces]
    pairs = []                                # (v, p, q, edge vp, edge vq)
    for v in range(nV):
        line = [(n, e) for n, e in nbr[v] if border[e] or sharp[e]]
        if line:
            if len(line) == 2:
                pairs.append((v, line[0][0], line[1][0], line[0][1], line[1][1]))
            continue
        if len(nbr[v]) != 4 or not all(quad[f] for f in vf[v]):
            continue
        fs = {n: set(ef[e]) for n, e in nbr[v]}
        used = set()
        for n, e in nbr[v]:
            if n in used:
                continue
            for m, e2 in nbr[v]:
                if m != n and m not in used and not (fs[n] & fs[m]):
                    pairs.append((v, n, m, e, e2)); used.update((n, m))
                    break
    return np.array(pairs, dtype=np.int64)


def even_out(V, faces, probe, sym):
    eid, E, ef = edge_table(faces)
    P = lines(V, faces, eid, E, ef)
    v, p, q, ep, eq = P.T
    key = lambda a, b: eid[(a, b) if a < b else (b, a)]
    opp = np.array([(key(f[i], f[i + 1]), key(f[i + 2], f[(i + 3) % 4])) for f in faces if len(f) == 4 for i in (0, 1)], dtype=np.int64)
    cx = mirror_x(V, probe) if sym == 'X' else 0.0
    plane = np.abs(V[:, 0] - cx) < 1e-3 * probe.L0 if sym == 'X' else np.zeros(len(V), dtype=bool)
    for it in range(ROUNDS):
        if it % 8 == 0:
            t = rule(edge_bend(V, E, probe))
            lt = np.log(t)                    # rungs of one strip agree, so a whole line moves together
            for _ in range(SMOOTH):
                acc = lt.copy(); cnt = np.ones(len(E))
                np.add.at(acc, opp[:, 0], lt[opp[:, 1]]); np.add.at(cnt, opp[:, 0], 1)
                np.add.at(acc, opp[:, 1], lt[opp[:, 0]]); np.add.at(cnt, opp[:, 1], 1)
                lt = acc / cnt
            t = np.exp(lt)
            for _ in range(12):               # neighbours along a line differ by at most RAMP
                lo = np.minimum(t[ep], t[eq]) * RAMP
                np.minimum.at(t, ep, lo); np.minimum.at(t, eq, lo)
        a = np.linalg.norm(V[v] - V[p], axis=1)
        b = np.linalg.norm(V[v] - V[q], axis=1)
        a2 = (a + b) * t[ep] / (t[ep] + t[eq])
        toward_p = a2 < a
        x = np.where(toward_p[:, None],
                     V[p] + (V[v] - V[p]) * (a2 / np.maximum(a, 1e-12))[:, None],
                     V[q] + (V[v] - V[q]) * ((a + b - a2) / np.maximum(b, 1e-12))[:, None])
        delta = np.zeros_like(V)
        np.add.at(delta, v, x - V[v])
        moved = np.unique(v)
        V[moved] += STEP * delta[moved]
        for i in moved:
            hit = probe.bvh.find_nearest(Vector(V[i]))
            if hit[0] is not None:
                V[i] = hit[0]
        V[plane, 0] = cx
    return V


if __name__ == '__main__':
    a = args_after_dashes()
    ref, asked, sym, src, dst = a[0], int(a[1]), a[2], a[3], a[4]
    probe = Probe(ref, asked)
    verts, faces = read_obj(src)
    V = np.array(verts)
    eid, E, k_edge, stats = decide(V, faces, probe, sym)
    V2, F2 = cut(V, faces, eid, E, k_edge)
    if not os.environ.get('LC_NOEVEN'):
        V2 = even_out(V2, F2, probe, sym)
    write_obj(dst, V2, F2)
    print("LOOPCUT", os.path.basename(src), f"faces {len(faces)} -> {len(F2)}",
          " ".join(f"{k}={v:.1f}" if isinstance(v, float) else f"{k}={v}" for k, v in stats.items()))

"""How much of each marked line ended up with result edges lying on it (plain python3 + numpy).
python3 on_line.py <lines.npz> <result.obj> [...]   an edge counts when both its ends are within 0.05 quad edges of the line
"""
import sys, numpy as np

def read(path):
    V, E = [], set()
    for l in open(path):
        if l.startswith('v '):
            V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '):
            f = [int(t.split('/')[0]) - 1 for t in l.split()[1:]]
            for k in range(len(f)):
                a, b = f[k], f[(k + 1) % len(f)]
                E.add((min(a, b), max(a, b)))
    return np.array(V), np.array(sorted(E))

def dist_to_polyline(P, X):
    d = np.full(len(P), 1e18)
    for a, b in zip(X[:-1], X[1:]):
        ab = b - a; L2 = max(float(ab @ ab), 1e-20)
        t = np.clip(((P - a) @ ab) / L2, 0, 1)
        d = np.minimum(d, np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
    return d

z = np.load(sys.argv[1]); L0 = float(z['L0'])
for path in sys.argv[2:]:
    V, E = read(path)
    row = []
    for k in sorted(k for k in z.files if k.startswith('line')):
        X = z[k]; length = np.linalg.norm(X[1:] - X[:-1], axis=1).sum()
        on = dist_to_polyline(V, X) < 0.05 * L0
        e = E[on[E[:, 0]] & on[E[:, 1]]]
        cov = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1).sum() / length if len(e) else 0.0
        row.append(f"{k} ({length / L0:.1f} quad edges): {100 * cov:.0f}% covered, {int(on.sum())} points on it")
    print(path.split('/')[-1], '|', ' ; '.join(row))

import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto as sp
unit, dot = sp.unit, sp.dot


def tables(Ls):
    A = np.radians(np.arange(-30, 96, 5)); B = np.radians(np.arange(-20, 116, 5)); Cc = np.radians(np.arange(-30, 101, 10))
    out = {}
    for kind in ("coupled", "free"):
        if kind == "coupled":
            a, b = np.meshgrid(A, B, indexing="ij"); a, b = a.ravel(), b.ravel(); c = (2 / 3) * b
        else:
            a, b, c = np.meshgrid(A, B, Cc, indexing="ij"); a, b, c = a.ravel(), b.ravel(), c.ravel()
        t1, t2, t3 = a, a + b, a + b + c
        p1 = np.stack([Ls[0] * np.cos(t1), Ls[0] * np.sin(t1)], -1)
        p2 = p1 + np.stack([Ls[1] * np.cos(t2), Ls[1] * np.sin(t2)], -1)
        p3 = p2 + np.stack([Ls[2] * np.cos(t3), Ls[2] * np.sin(t3)], -1)
        T = np.stack([p1, p2, p3], 1)
        out[kind] = np.concatenate([T, T * np.array([1, -1])], 0)      # either bend direction in the fitted plane
    return out


def best(C, W, T):
    r = []
    for s in range(0, len(C), 200):
        e = ((C[s:s + 200, None] - T[None]) ** 2).sum(-1).sum(-1).min(1)
        r.append(np.sqrt((e + (W[s:s + 200] ** 2).sum(-1)) / 3) * 1000)
    return np.concatenate(r)


out = {}
for t in ["2026-11-18_16-02-38", "2026-11-18_15-46-32", "2026-11-25_15-19-23"]:
    d = load_aligned_data("/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/" + t)
    for side in ("left", "right"):
        X = d[f"{side}_hand"].astype(np.float64)[::5]
        R, ref, pe = sp.fit_palm(X)
        loc = np.einsum("fji,fkj->fki", R, X - X[:, :1])
        refd = dict(zip(sp.PALM, ref))
        row = {}
        for name, (m, p, dd, tt) in sp.FINGERS.items():
            Ls = [np.median(np.linalg.norm(X[:, b] - X[:, a], axis=1)) for a, b in ((m, p), (p, dd), (dd, tt))]
            pts = loc[:, [p, dd, tt]] - loc[:, m][:, None]
            _, _, vt = np.linalg.svd(pts)
            n = vt[:, 2]
            e1 = unit(pts[:, 0] - dot(pts[:, 0], n)[:, None] * n)
            e2 = np.cross(n, e1)
            C = np.stack([dot(pts, e1[:, None]), dot(pts, e2[:, None])], -1)
            W = dot(pts, n[:, None])
            T = tables(Ls)
            row[name] = {"plate_vs_raw_mcp_mm_p50": round(float(np.median(np.linalg.norm(loc[:, m] - refd[m], axis=1) * 1000)), 1),
                         "coupled": [round(float(np.percentile(v, q)), 1) for v in [best(C, W, T["coupled"])] for q in (50, 90)],
                         "free": [round(float(np.percentile(v, q)), 1) for v in [best(C, W, T["free"])] for q in (50, 90)],
                         "seg": [round(1000 * x, 1) for x in Ls]}
        out[f"{t[5:]}_{side}"] = row
print("DIAG_START"); print(json.dumps(out)); print("DIAG_END")

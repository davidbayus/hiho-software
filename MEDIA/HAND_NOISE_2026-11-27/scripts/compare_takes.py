"""How noisy are the fingers on each FreeMoCap 2.0 take? Read-only. Same measures on every take."""
import json, sys
import numpy as np
C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
FING = {"index": [5, 6, 7, 8], "middle": [9, 10, 11, 12], "ring": [13, 14, 15, 16], "pinky": [17, 18, 19, 20]}
PALM = [0, 5, 9, 13, 17]
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
dot = lambda a, b: (a * b).sum(-1)


def palm_rms(X):
    ref = np.nanmedian(X[:, PALM], 0); b = ref - ref.mean(0); out = []
    for P in X[:, PALM]:
        a = P - P.mean(0); u, s, vt = np.linalg.svd(a.T @ b); d = np.sign(np.linalg.det(u @ vt))
        R = u @ np.diag([1, 1, d]) @ vt; out.append(np.sqrt(((a @ R - b) ** 2).sum(1).mean()))
    return np.array(out)


res = {}
for t in TAKES:
    o = C + t + "/output_data/"
    row = {}
    for side in ("right", "left"):
        X = np.load(o + f"mediapipe_{side}_hand_3d_xyz.npy")
        y = unit(X[:, 9] - X[:, 0]); n = unit(np.cross(X[:, 5] - X[:, 17], y))
        side_deg = []
        for c in FING.values():
            segs = [unit(X[:, c[i + 1]] - X[:, c[i]]) for i in range(3)]
            for a, b in ((segs[0], segs[1]), (segs[1], segs[2])):          # PIP and DIP: pure hinges
                p = unit(np.cross(n, a))
                side_deg.append(np.degrees(np.arcsin(np.clip(np.abs(dot(b, p)), 0, 1))))
        side_deg = np.stack(side_deg, 1)
        worst = side_deg.max(1)
        pe = palm_rms(X)
        # fingertip shake against the palm: frame-to-frame change of the middle fingertip in the palm's own frame
        x = np.cross(y, n); M = np.stack([x, y, n], 1)
        tip = np.einsum("fij,fj->fi", M, X[:, 12] - X[:, 0])
        shake = np.linalg.norm(np.diff(tip, axis=0), axis=1)
        tangled = (pe > 25) | ((side_deg > 45).sum(1) >= 3)
        row[side] = {"palm_shape_error_mm_p50_p90": [round(float(np.percentile(pe, 50)), 1), round(float(np.percentile(pe, 90)), 1)],
                     "pip_dip_sideways_deg_median_joint": round(float(np.median(side_deg)), 1),
                     "fingertip_shake_mm_per_frame_p50": round(float(np.median(shake)), 1),
                     "tangled_frames_pct": round(100 * float(tangled.mean()), 1)}
        if t.endswith("15-19-23"):
            row[side]["tangled_at_1276"] = bool(tangled[1275])
            row[side]["palm_err_1276"] = round(float(pe[1275]), 1)
            row[side]["sideways_joints_over_45_at_1276"] = int((side_deg[1275] > 45).sum())
            b = tangled; runs, cur = [], 0
            for v in b:
                if v: cur += 1
                elif cur: runs.append(cur); cur = 0
            if cur: runs.append(cur)
            row[side]["tangled_runs"] = {"count": len(runs), "longest": max(runs), "median": int(np.median(runs))}
            lo = hi = 1275
            if b[1275]:
                while lo > 0 and b[lo - 1]: lo -= 1
                while hi < len(b) - 1 and b[hi + 1]: hi += 1
                row[side]["tangled_stretch_around_1276_blender"] = [lo + 1, hi + 1]
            np.save(f"tangled_{side}.npy", tangled)
    res[t] = row
print(json.dumps(res, indent=1))
json.dump(res, open("compare_takes.json", "w"), indent=1)

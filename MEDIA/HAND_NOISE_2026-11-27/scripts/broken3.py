"""'Visibly broken' finger frames on the four 2.0 takes: a finger joint bent backward past 60 deg, a PIP/DIP bent
sideways past 30 deg, or the palm's shape off by more than 25 mm. Anatomy (not this data) set the limits. Read-only."""
import json
import numpy as np
C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
FING = [[5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [17, 18, 19, 20]]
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
    row = {}
    for side in ("right", "left"):
        X = np.load(C + t + f"/output_data/mediapipe_{side}_hand_3d_xyz.npy")
        y = unit(X[:, 9] - X[:, 0])
        xr = X[:, 5] - X[:, 17]
        x = unit(xr - dot(xr, y)[:, None] * y)          # knuckle line, square to wrist->middle knuckle
        flex, sideways = [], []
        for c in FING:
            chain = [unit(X[:, c[0]] - X[:, 0])] + [unit(X[:, c[i + 1]] - X[:, c[i]]) for i in range(3)]
            for j, (a, b) in enumerate(zip(chain[:-1], chain[1:])):
                flex.append(np.degrees(np.arctan2(dot(np.cross(a, b), x), dot(a, b))))   # turn about the knuckle line
                if j > 0:
                    sideways.append(np.abs(np.degrees(np.arcsin(np.clip(dot(b, x), -1, 1)) - np.arcsin(np.clip(dot(a, x), -1, 1)))))
        flex = np.stack(flex, 1); sideways = np.stack(sideways, 1)
        curl = np.sign(np.median(flex[:, 1::3]))
        backward = (-curl * flex).max(1)
        pe = palm_rms(X)
        broken = (backward > 60) | (sideways.max(1) > 30) | (pe > 25)
        r = {"broken_pct": round(100 * float(broken.mean()), 1),
             "backward_over_60_pct": round(100 * float((backward > 60).mean()), 1),
             "sideways_over_30_pct": round(100 * float((sideways.max(1) > 30).mean()), 1),
             "palm_over_25mm_pct": round(100 * float((pe > 25).mean()), 1)}
        runs, cur = [], 0
        for v in broken:
            if v: cur += 1
            elif cur: runs.append(cur); cur = 0
        if cur: runs.append(cur)
        r["runs"] = {"count": len(runs), "median_frames": int(np.median(runs)) if runs else 0, "longest_frames": max(runs) if runs else 0,
                     "share_of_broken_frames_in_runs_up_to_30": round(float(sum(x for x in runs if x <= 30) / max(1, sum(runs))), 2)}
        if t.endswith("15-19-23"):
            r["at_1266_1276"] = [bool(broken[1265]), bool(broken[1275])]
            np.save(f"broken3_{side}.npy", broken)
        row[side] = r
    res[t] = row
print(json.dumps(res, indent=1))
json.dump(res, open("broken3.json", "w"), indent=1)

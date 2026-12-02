"""Per-frame hand health on the tantrum take, second pass with corrected joint measures. Read-only."""
import json, sys
import numpy as np

T = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23/output_data/"
OUT = sys.argv[1]
W = np.load(T + "per_camera_weights.npy")
SL = {"right": slice(23, 44), "left": slice(44, 65)}
H = {s: np.load(T + f"mediapipe_{s}_hand_3d_xyz.npy") for s in SL}
F = W.shape[0]
FING = {"thumb": [1, 2, 3, 4], "index": [5, 6, 7, 8], "middle": [9, 10, 11, 12], "ring": [13, 14, 15, 16], "pinky": [17, 18, 19, 20]}
SEGS = [(0, 1)] + [(c[i], c[i + 1]) for c in FING.values() for i in range(3)] + [(0, 5), (0, 9), (0, 13), (0, 17)]
PALM = [0, 5, 9, 13, 17]


def unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n == 0, 1, n)


def dot(a, b):
    return (a * b).sum(-1)


def procrustes_rms(X, ref):
    a = X - X.mean(0); b = ref - ref.mean(0)
    u, s, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(u @ vt))
    R = u @ np.diag([1, 1, d]) @ vt
    return float(np.sqrt(((a @ R - b) ** 2).sum(1).mean()))


pct = lambda v: {f"p{q}": round(float(np.nanpercentile(v, q)), 1) for q in (50, 75, 90, 99)}
report, per_frame = {}, {}
for side in SL:
    X = H[side]
    cams = np.isfinite(W[:, SL[side], :]).sum(2)
    seglen = np.stack([np.linalg.norm(X[:, b] - X[:, a], axis=1) for a, b in SEGS], 1)
    med = np.nanmedian(seglen, 0)
    stretch = np.max(np.abs(np.log(np.maximum(seglen, 1e-6) / med)), 1)
    palm_ref = np.nanmedian(X[:, PALM], 0)
    palm_err = np.array([procrustes_rms(X[f, PALM], palm_ref) for f in range(F)])
    y = unit(X[:, 9] - X[:, 0])
    across = X[:, 5] - X[:, 17]
    n = unit(np.cross(across, y))
    # side-specific sign so n points to the BACK of the hand: decided below from the data (fingers curl to the palm)
    sideways, flex = [], []
    for name in ("index", "middle", "ring", "pinky"):
        c = FING[name]
        segs = [unit(X[:, c[i + 1]] - X[:, c[i]]) for i in range(3)]
        knuckle_dir = unit(X[:, c[0]] - X[:, 0])
        chain = [knuckle_dir] + segs            # MCP joint = palm bone -> proximal; PIP; DIP
        for a, b in zip(chain[:-1], chain[1:]):
            p = unit(np.cross(n, a))           # perpendicular to the flexion plane (plane of a and the palm normal)
            sideways.append(np.degrees(np.arcsin(np.clip(np.abs(dot(b, p)), 0, 1))))
            nperp = unit(n - dot(n, a)[:, None] * a)
            flex.append(np.degrees(np.arctan2(dot(b, nperp), dot(b, a))))   # + = toward n
    sideways = np.stack(sideways, 1)   # (F, 12): index MCP,PIP,DIP, middle ..., pinky ...
    flex = np.stack(flex, 1)
    sign = -1.0 if np.nanmedian(flex[:, 1::3]) > 0 else 1.0   # PIP joints mostly curl to the palm: make that negative... 
    # convention after this: flex > 0 = toward the PALM (normal curl); flex < 0 = bent backward
    flex = flex * (-sign) if False else flex
    curl_sign = np.sign(np.nanmedian(flex[:, 1::3]))           # sign of a normal PIP curl in this data
    flex = flex * curl_sign                                       # now + = curl, - = backward
    pip_dip_side = np.max(sideways[:, [1, 2, 4, 5, 7, 8, 10, 11]], 1)   # PIP and DIP are pure hinges
    mcp_side = np.max(sideways[:, [0, 3, 6, 9]], 1)                      # MCP may spread ~20-30 deg
    backward = np.max(-flex, 1)                                         # worst backward bend, any joint
    per_frame[side] = dict(min_cams=cams.min(1).astype(float), mean_cams=cams.mean(1), stretch=stretch, palm_err=palm_err,
                           pip_dip_side=pip_dip_side, mcp_side=mcp_side, backward=backward)
    report[side] = {"curl_sign_in_data": float(curl_sign),
                    "take_percentiles": {k: pct(v) for k, v in per_frame[side].items()},
                    "median_pip_curl_deg": round(float(np.nanmedian(flex[:, 1::3])), 1),
                    "median_dip_curl_deg": round(float(np.nanmedian(flex[:, 2::3])), 1)}

# limits from anatomy (degrees, mm), written before looking at frame 1276's numbers
LIM = dict(stretch=np.log(1.5), palm_err=10.0, pip_dip_side=25.0, mcp_side=40.0, backward=45.0)
for side in SL:
    p = per_frame[side]
    flags = {k: p[k] > v for k, v in LIM.items()}
    broken = np.any(np.stack(list(flags.values()), 1), 1)
    p["broken"] = broken
    r = report[side]
    r["limits"] = {k: round(float(v), 3) for k, v in LIM.items()}
    r["share_of_frames_over_each_limit_pct"] = {k: round(100 * float(v.mean()), 1) for k, v in flags.items()}
    r["frames_broken_pct"] = round(100 * float(broken.mean()), 1)
    mc = p["mean_cams"]
    for lo, hi in ((0, 3), (3, 4), (4, 5), (5, 7)):
        m = (mc >= lo) & (mc < hi)
        r[f"broken_pct_when_mean_cams_{lo}-{hi}"] = (round(100 * float(broken[m].mean()), 1), int(m.sum()))
    runs, cur = [], 0
    for v in broken:
        if v: cur += 1
        elif cur: runs.append(cur); cur = 0
    if cur: runs.append(cur)
    r["broken_runs"] = {"count": len(runs), "longest_frames": max(runs) if runs else 0,
                        "median_frames": int(np.median(runs)) if runs else 0, "over_60_frames": int(sum(x > 60 for x in runs))}
    for fr in (1275,):
        r["blender_frame_1276"] = {k: (round(float(v[fr]), 2) if v.dtype != bool else bool(v[fr])) for k, v in p.items()}
        r["blender_frame_1276"]["cams_per_point"] = np.isfinite(W[fr, SL[side], :]).sum(1).tolist()
    b = broken; lo = hi = 1275
    if b[1275]:
        while lo > 0 and b[lo - 1]: lo -= 1
        while hi < F - 1 and b[hi + 1]: hi += 1
        r["bad_stretch_around_1276_blender_frames"] = [lo + 1, hi + 1]
    score = p["palm_err"] / LIM["palm_err"] + p["stretch"] / LIM["stretch"] + p["pip_dip_side"] / 25 + p["backward"] / 45 - 0.3 * p["mean_cams"]
    r["cleanest_blender_frames"] = (np.argsort(score)[:6] + 1).tolist()

np.savez(OUT + "/per_frame.npz", **{f"{s}_{k}": v for s in per_frame for k, v in per_frame[s].items()})
json.dump(report, open(OUT + "/hand_health.json", "w"), indent=1)
print(json.dumps(report, indent=1))

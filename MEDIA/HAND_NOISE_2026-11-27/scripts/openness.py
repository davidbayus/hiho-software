"""Does a broken hand still say 'open' or 'closed'? Openness = mean fingertip-to-wrist distance over the wrist-to-
knuckle distance (about 1.8 open, about 1.0 in a fist). Compare how much it jumps frame to frame in broken vs
clean frames, and what it reads at Blender frame 1276. Read-only."""
import json
import numpy as np
T = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23/output_data/"
out = {}
for s in ("right", "left"):
    X = np.load(T + f"mediapipe_{s}_hand_3d_xyz.npy")
    broken = np.load(f"broken3_{s}.npy")
    palm = np.mean([np.linalg.norm(X[:, k] - X[:, 0], axis=1) for k in (5, 9, 13, 17)], 0)
    tips = np.mean([np.linalg.norm(X[:, k] - X[:, 0], axis=1) for k in (8, 12, 16, 20)], 0)
    o = tips / palm
    # per-finger direction noise for comparison: frame-to-frame turn of the middle finger's tip bone
    d = X[:, 12] - X[:, 11]; d /= np.linalg.norm(d, axis=1, keepdims=True)
    turn = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1)))
    jump = np.abs(np.diff(o))
    b = broken[1:] | broken[:-1]
    out[s] = {"openness_percentiles_p5_p50_p95": np.round(np.percentile(o, [5, 50, 95]), 2).tolist(),
              "openness_jump_per_frame_median_clean_vs_broken": [round(float(np.median(jump[~b])), 3), round(float(np.median(jump[b])), 3)],
              "tipbone_turn_deg_per_frame_median_clean_vs_broken": [round(float(np.median(turn[~b])), 1), round(float(np.median(turn[b])), 1)],
              "openness_at_1266_1276": [round(float(o[1265]), 2), round(float(o[1275]), 2)],
              "openness_at_126": round(float(o[125]), 2)}
print(json.dumps(out, indent=1))

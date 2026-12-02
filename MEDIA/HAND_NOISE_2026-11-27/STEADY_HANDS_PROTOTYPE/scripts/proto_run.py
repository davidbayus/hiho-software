"""Run the Steady hands prototype on the four 2.0 takes through the add-on's own loader. Blender background.
Numbers only; saves the tantrum's before/after hands for the pictures. Read-only on the takes."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data   # noqa: E402
import steady_proto as sp                              # noqa: E402

C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
unit, dot = sp.unit, sp.dot


def broken(X):
    """Same anatomy limits as the research note (backward > 60, PIP/DIP sideways > 30, palm > 25 mm). X in metres."""
    X = X * 1000.0
    y = unit(X[:, 9] - X[:, 0]); xr = X[:, 5] - X[:, 17]; x = unit(xr - dot(xr, y)[:, None] * y)
    flex, side = [], []
    for c in sp.FINGERS.values():
        ch = [unit(X[:, c[0]] - X[:, 0])] + [unit(X[:, c[i + 1]] - X[:, c[i]]) for i in range(3)]
        for j, (a, b) in enumerate(zip(ch[:-1], ch[1:])):
            flex.append(np.degrees(np.arctan2(dot(np.cross(a, b), x), dot(a, b))))
            if j:
                side.append(np.abs(np.degrees(np.arcsin(np.clip(dot(b, x), -1, 1)) - np.arcsin(np.clip(dot(a, x), -1, 1)))))
    flex = np.stack(flex, 1); side = np.stack(side, 1)
    back = (-np.sign(np.median(flex[:, 1::3])) * flex).max(1)
    _, _, pe = sp.fit_palm(X / 1000.0)
    return {"back60": back > 60, "side30": side.max(1) > 30, "palm25": pe > 25}


def shake(X):
    R = sp.raw_frames(X)
    tip = np.einsum("fji,fj->fi", R, X[:, 12] - X[:, 0]) * 1000
    return float(np.median(np.linalg.norm(np.diff(tip, axis=0), axis=1)))


res = {}
for t in TAKES:
    d = load_aligned_data(C + t)
    row = {}
    for side in ("right", "left"):
        X = d[f"{side}_hand"].astype(np.float64)
        Y, rep, info = sp.steady_hand(X)
        bb, ba = broken(X), broken(Y)
        anyfill = np.any([info["bad"][n] for n in info["bad"]], 0)
        fingers = [k for c in list(sp.FINGERS.values()) + [sp.THUMB] for k in c[1:]]
        disp = np.linalg.norm(Y[:, fingers] - X[:, fingers], axis=-1).mean(1) * 1000
        o_b = info["openness"]
        pl = np.mean([np.linalg.norm(Y[:, k] - Y[:, 0], axis=1) for k in (5, 9, 13, 17)], 0)
        o_a = np.mean([np.linalg.norm(Y[:, k] - Y[:, 0], axis=1) for k in (8, 12, 16, 20)], 0) / pl
        row[side] = {
            "broken_before_pct": {k: round(100 * float(v.mean()), 1) for k, v in bb.items()},
            "broken_after_pct": {k: round(100 * float(v.mean()), 1) for k, v in ba.items()},
            "frames_with_any_finger_filled_pct": round(100 * float(anyfill.mean()), 1),
            "filled_pct_by_finger": rep["filled_pct"],
            "long_stretch_presets": rep["long_stretch_presets_used"],
            "move_on_kept_frames_mm_p50_p95": [round(float(np.percentile(disp[~anyfill], 50)), 1), round(float(np.percentile(disp[~anyfill], 95)), 1)] if (~anyfill).any() else None,
            "openness_change_on_kept_frames_median": round(float(np.median(np.abs(o_a - o_b)[~anyfill])), 3) if (~anyfill).any() else None,
            "fingertip_shake_mm_per_frame_before_after": [round(shake(X), 2), round(shake(Y), 2)],
            "fit_leftover_mm_p50_p90": rep["finger_fit_leftover_mm_p50_p90"],
            "palm_err_mm_p50_p90": rep["palm_err_mm_p50_p90"],
        }
        if t.endswith("15-19-23"):
            np.save(os.path.join(HERE, f"steady_{side}_before.npy"), X)
            np.save(os.path.join(HERE, f"steady_{side}_after.npy"), Y)
            row[side]["filled_at_1266_1276"] = [bool(anyfill[1265]), bool(anyfill[1275])]
            row[side]["openness_1276_before_after"] = [round(float(o_b[1275]), 2), round(float(o_a[1275]), 2)]
    res[t] = row
json.dump(res, open(os.path.join(HERE, "proto_results.json"), "w"), indent=1)
print("PROTO_JSON_START"); print(json.dumps(res, indent=1)); print("PROTO_JSON_END")

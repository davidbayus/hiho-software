"""Fable review: the reference (steady_ref.py, default settings) on the four takes, plus its edge cases.
Blender background: Blender --background --factory-startup --python ref_run.py   Read-only on the takes."""
import hashlib, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto as sp
import steady_ref as ref
unit, dot = sp.unit, sp.dot
C = os.path.expanduser("~/Desktop/HIHO_ALL/HIHO_CAPTURES/")
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
TIPS = (4, 8, 12, 16, 20)
FING = [k for c in list(sp.FINGERS.values()) + [sp.THUMB] for k in c[1:]]
def back60(X):
    y = unit(X[:, 9] - X[:, 0]); xr = X[:, 5] - X[:, 17]; x = unit(xr - dot(xr, y)[:, None] * y); flex = []
    for c in sp.FINGERS.values():
        ch = [unit(X[:, c[0]] - X[:, 0])] + [unit(X[:, c[i + 1]] - X[:, c[i]]) for i in range(3)]
        for a, b in zip(ch[:-1], ch[1:]):
            flex.append(np.degrees(np.arctan2(dot(np.cross(a, b), x), dot(a, b))))
    flex = np.stack(flex, 1)
    return (-np.sign(np.median(flex[:, 1::3])) * flex).max(1) > 60
def shake(X):
    R = sp.raw_frames(X); tip = np.einsum("fji,fj->fi", R, X[:, 12] - X[:, 0]) * 1000
    return float(np.median(np.linalg.norm(np.diff(tip, axis=0), axis=1)))
def tipjump(X):
    R = sp.raw_frames(X); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1])[:, TIPS] * 1000
    return np.linalg.norm(np.diff(loc, axis=0), axis=-1)
def fp(a):
    return hashlib.blake2b(np.ascontiguousarray(a, dtype=np.float32).tobytes(), digest_size=8).hexdigest()
res = {"takes": {}, "edge": {}}
D = {}
for t in TAKES:
    d = load_aligned_data(C + t); D[t] = d; Pp = d["positions"]; row = {}
    for side in ("right", "left"):
        X = d[f"{side}_hand"].astype(np.float64); w = Pp[f"{side}_wrist"].astype(np.float64); e = Pp[f"{side}_elbow"].astype(np.float64)
        trk = ref.tracked_mask(X[:, 0], w)
        Y, rep, I = ref.steady_hand(X, side, 60.0, wrist=w, elbow=e, tracked=trk)
        anyb = np.any([I["bad"][n] for n in I["bad"]], 0)
        disp = np.linalg.norm(Y[:, FING] - X[:, FING], axis=-1).mean(1) * 1000
        fa = unit(w - e)
        wb = np.degrees(np.arccos(np.clip(dot(fa, unit(X[:, 9] - X[:, 0])), -1, 1))); wa = np.degrees(np.arccos(np.clip(dot(fa, unit(Y[:, 9] - Y[:, 0])), -1, 1)))
        j = tipjump(Y); jb = tipjump(X)
        seg = [(c[i], c[i + 1]) for c in list(sp.FINGERS.values()) + [sp.THUMB] for i in range(3)] + [(0, k) for k in (1, 5, 9, 13, 17)]
        lenerr = max(float(np.abs(np.linalg.norm(Y[:, b] - Y[:, a], axis=1) - np.median(np.linalg.norm(X[:, b] - X[:, a], axis=1))).max()) for a, b in seg) * 1000
        hm = ref.aim_points(Y, w, float(np.median(np.linalg.norm(Pp[f"{side}_hand_middle"] - w, axis=1))))["hand_middle"]
        aim = np.degrees(np.arccos(np.clip(dot(unit(hm - w), unit(Pp[f"{side}_hand_middle"].astype(np.float64) - w)), -1, 1)))
        row[side] = {
            "untracked_frames": int((~trk).sum()), "palm_side_vote_agrees": rep["palm_side_vote_agrees"],
            "back60_pct_before_after": [round(100 * float(back60(X).mean()), 1), round(100 * float(back60(Y).mean()), 2)],
            "any_finger_bridged_pct": rep["any_finger_bridged_pct"], "any_finger_fallback_pct": rep["any_finger_fallback_pct"],
            "bridged_pct_by_finger": rep["bridged_pct_by_finger"], "palm_untrusted_pct": rep["palm_untrusted_pct"],
            "kept_frames_moved_mm_p50_p95": [round(float(np.percentile(disp[~anyb], 50)), 2), round(float(np.percentile(disp[~anyb], 95)), 2)],
            "shake_mm_before_after": [round(shake(X), 2), round(shake(Y), 2)],
            "tip_jump_mm_max_before_after": [round(float(jb.max()), 1), round(float(j.max()), 1)], "tip_jump_mm_p99_after": round(float(np.percentile(j, 99)), 1),
            "wrist_past_right_angle_pct_before_after": [round(float((wb > 90).mean() * 100), 2), round(float((wa > 90).mean() * 100), 2)], "wrist_bend_max_after": round(float(wa.max()), 1),
            "bone_length_error_mm_max": round(lenerr, 4), "wrist_moved_mm_max": round(float(np.abs(Y[:, 0] - w).max() * 1000), 5),
            "hand_aim_change_deg_p50_p95": [round(float(np.percentile(aim, 50)), 2), round(float(np.percentile(aim, 95)), 2)],
            "fingerprint": fp(Y),
        }
        if t.endswith("15-19-23"):
            np.save(os.path.join(HERE, f"ref_tantrum_{side}.npy"), Y)
            row[side]["clip_window_tip_jump_max_mm"] = round(float(j[1215:1335].max()), 1)
    res["takes"][t] = row
# ---- edge cases on the cleanest right hand and TANTRUM right
d = D[TAKES[2]]; Pp = d["positions"]; X = d["right_hand"].astype(np.float64); w = Pp["right_wrist"].astype(np.float64); e = Pp["right_elbow"].astype(np.float64)
Y0, _, I0 = ref.steady_hand(X, "right", 60.0, wrist=w, elbow=e)
E = res["edge"]
# 1 untracked stretch the way the empties hold it: every hand point frozen in the room for half a second while the arm moves on
Xu = X.copy(); Xu[1000:1030] = Xu[999]
trk = ref.tracked_mask(Xu[:, 0], w)
Yu, ru, Iu = ref.steady_hand(Xu, "right", 60.0, wrist=w, elbow=e, tracked=trk)
E["frozen_half_second"] = {"frames_seen_as_untracked": int((~trk).sum()), "all_finite": bool(np.isfinite(Yu).all()), "wrist_stays_on_body_wrist_mm": round(float(np.abs(Yu[:, 0] - w).max() * 1000), 5),
                           "fingertips_vs_untouched_run_in_the_stretch_mm_p50_max": [round(float(np.median(np.linalg.norm(Yu[1000:1030, TIPS] - Y0[1000:1030, TIPS], axis=-1)) * 1000), 1), round(float(np.linalg.norm(Yu[1000:1030, TIPS] - Y0[1000:1030, TIPS], axis=-1).max() * 1000), 1)],
                           "raw_frozen_fingertips_were_off_by_mm_max": round(float(np.linalg.norm(Xu[1000:1030, TIPS] - X[1000:1030, TIPS], axis=-1).max() * 1000), 1),
                           "outside_the_stretch_changed_mm_max": round(float(np.abs(np.delete(Yu, np.s_[990:1040], 0) - np.delete(Y0, np.s_[990:1040], 0)).max() * 1000), 3)}
# 2 non-finite input
Xn = X.copy(); Xn[1000:1030] = np.nan
Yn, rn, _ = ref.steady_hand(Xn, "right", 60.0, wrist=w, elbow=e)
E["nan_half_second"] = {"all_finite": bool(np.isfinite(Yn).all()), "untracked_pct": rn["untracked_pct"]}
Ya, ra, _ = ref.steady_hand(np.full_like(X, np.nan), "right", 60.0, wrist=w, elbow=e)
E["never_tracked"] = {"skipped": ra.get("skipped"), "returned_unchanged": bool(np.isnan(Ya).all())}
# 3 garbage all take -> left as recorded
rng = np.random.default_rng(0); Xg = X.copy(); Xg[:, 1:] = Xg[:, :1] + rng.normal(0, 0.04, (len(X), 20, 3))
Yg, rg, _ = ref.steady_hand(Xg, "right", 60.0, wrist=w, elbow=e)
E["garbage_all_take"] = {"skipped": rg.get("skipped"), "returned_unchanged": bool(np.array_equal(Yg, Xg))}
# 4 one finger garbage all take -> that finger falls back for the whole take
Xi = X.copy(); Xi[:, 6:9] = Xi[:, :1] + rng.normal(0, 0.04, (len(X), 3, 3))
Yi, ri, Ii = ref.steady_hand(Xi, "right", 60.0, wrist=w, elbow=e)
E["index_garbage_all_take"] = {"index_bridged_pct": ri["bridged_pct_by_finger"]["index"], "index_tip_jump_mm_max": round(float(tipjump(Yi)[:, 1].max()), 1), "back60_after_pct": round(100 * float(back60(Yi).mean()), 2), "other_fingers_bridged_pct": ri["bridged_pct_by_finger"]["ring"]}
# 5 garbage at both ends
Xs = X.copy(); Xs[:120] = Xg[:120]; Xs[-120:] = Xg[-120:]
Ys, rs, _ = ref.steady_hand(Xs, "right", 60.0, wrist=w, elbow=e)
E["garbage_first_and_last_2s"] = {"tip_jump_mm_max_first_2s": round(float(tipjump(Ys)[:119].max()), 1), "tip_jump_mm_max_last_2s": round(float(tipjump(Ys)[-119:].max()), 1), "all_finite": bool(np.isfinite(Ys).all())}
# 6 short takes
for n in (40, 12):
    Yq, rq, _ = ref.steady_hand(X[:n], "right", 60.0, wrist=w[:n], elbow=e[:n])
    E[f"short_{n}_frames"] = {"all_finite": bool(np.isfinite(Yq).all()), "skipped": rq.get("skipped"), "moved_mm_max": round(float(np.abs(Yq - X[:n]).max() * 1000), 2)}
Yq, rq, _ = ref.steady_hand(X[:3], "right", 60.0, wrist=w[:3], elbow=e[:3]); E["short_3_frames"] = {"skipped": rq.get("skipped"), "returned_unchanged": bool(np.array_equal(Yq, X[:3]))}
# 7 a 30 fps take (every second frame)
for t in (TAKES[1], TAKES[3]):
    dd = D[t]; Xt = dd["right_hand"].astype(np.float64); wt = dd["positions"]["right_wrist"].astype(np.float64); et = dd["positions"]["right_elbow"].astype(np.float64)
    Y60, r60, _ = ref.steady_hand(Xt, "right", 60.0, wrist=wt, elbow=et); Y30, r30, _ = ref.steady_hand(Xt[::2], "right", 30.0, wrist=wt[::2], elbow=et[::2])
    E[f"30fps_{t}"] = {"any_finger_bridged_pct_60_vs_30": [r60["any_finger_bridged_pct"], r30["any_finger_bridged_pct"]], "back60_after_pct_30": round(100 * float(back60(Y30).mean()), 2),
                       "fingertip_difference_mm_p50": round(float(np.median(np.linalg.norm(Y30 - Y60[::2], axis=-1)[:, TIPS]) * 1000), 2)}
# 8 Lock Feet's kind of shift commutes
dz = np.zeros((len(X), 3)); dz[:, 2] = 0.03 * np.sin(np.arange(len(X)) / 40.0)
Yz, _, _ = ref.steady_hand(X + dz[:, None], "right", 60.0, wrist=w + dz, elbow=e + dz)
E["shift_then_steady_vs_steady_then_shift_mm_max"] = round(float(np.abs(Yz - (Y0 + dz[:, None])).max() * 1000), 6)
# 9 left/right named wrongly must be noticed
_, rw, _ = ref.steady_hand(X, "left", 60.0, wrist=w, elbow=e); E["right_hand_called_left"] = {"palm_side_vote_agrees": rw["palm_side_vote_agrees"]}
json.dump(res, open(os.path.join(HERE, "ref_results.json"), "w"), indent=1)
print("REF_JSON_START"); print(json.dumps(res, indent=1)); print("REF_JSON_END")

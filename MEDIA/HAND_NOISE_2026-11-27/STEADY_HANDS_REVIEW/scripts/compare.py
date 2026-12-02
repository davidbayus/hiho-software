"""Fable review: the reference with each fix switched on in turn, on the four takes. Read-only on the takes."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto as sp
import steady_ref as ref
unit, dot = sp.unit, sp.dot
C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
VARIANTS = json.loads(os.environ.get("VARIANTS", "null")) or {
    "A fixes only": {},
    "B +carry": dict(carry_palm=True),
    "C +wrist100": dict(carry_palm=True, wrist_limit_deg=100.0),
    "D +centre35": dict(carry_palm=True, wrist_limit_deg=100.0, centre_planes=True, plane_limit_deg=35.0),
    "E +centre30": dict(carry_palm=True, wrist_limit_deg=100.0, centre_planes=True, plane_limit_deg=30.0),
    "F +centre25": dict(carry_palm=True, wrist_limit_deg=100.0, centre_planes=True, plane_limit_deg=25.0),
}
TIPS = (4, 8, 12, 16, 20)
FING = [k for c in list(sp.FINGERS.values()) + [sp.THUMB] for k in c[1:]]
def back60(X):
    Xm = X * 1000.0
    y = unit(Xm[:, 9] - Xm[:, 0]); xr = Xm[:, 5] - Xm[:, 17]; x = unit(xr - dot(xr, y)[:, None] * y)
    flex = []
    for c in sp.FINGERS.values():
        ch = [unit(Xm[:, c[0]] - Xm[:, 0])] + [unit(Xm[:, c[i + 1]] - Xm[:, c[i]]) for i in range(3)]
        for a, b in zip(ch[:-1], ch[1:]):
            flex.append(np.degrees(np.arctan2(dot(np.cross(a, b), x), dot(a, b))))
    flex = np.stack(flex, 1)
    return float(((-np.sign(np.median(flex[:, 1::3])) * flex).max(1) > 60).mean() * 100)
def shake(X):
    R = sp.raw_frames(X); tip = np.einsum("fji,fj->fi", R, X[:, 12] - X[:, 0]) * 1000
    return float(np.median(np.linalg.norm(np.diff(tip, axis=0), axis=1)))
def tipjump(X):
    R = sp.raw_frames(X); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1])[:, TIPS] * 1000
    return np.linalg.norm(np.diff(loc, axis=0), axis=-1)
def crossing(X, margin=0.008):
    R = sp.raw_frames(X); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1]); bad = np.zeros(len(X), bool)
    for fa, fb in (((5, 6, 7, 8), (9, 10, 11, 12)), ((9, 10, 11, 12), (13, 14, 15, 16)), ((13, 14, 15, 16), (17, 18, 19, 20))):
        for i in (2, 3):
            bad |= loc[:, fa[i], 0] < loc[:, fb[i], 0] - margin
    return float(bad.mean() * 100)
def turn(X):
    R = sp.raw_frames(X); return np.degrees(np.arccos(np.clip((np.einsum("fij,fij->f", R[1:], R[:-1]) - 1) / 2, -1, 1)))
D = {t: load_aligned_data(C + t) for t in TAKES}
out = {}
save = os.environ.get("SAVE")
for vname, kw in VARIANTS.items():
    print(f"\n### {vname}  {kw}")
    print("take        hand  back60  anyBridged fallback  keptMoved  shake(b->a)   tipjump p99/max  crossed  wrist>90(b->a) wristMax  palmTurnMax  clamped(index/pinky)  vsProto p50/p99")
    for t in TAKES:
        d = D[t]; Pp = d["positions"]
        for side in ("right", "left"):
            X = d[f"{side}_hand"].astype(np.float64)
            wrist = Pp[f"{side}_wrist"].astype(np.float64); elbow = Pp[f"{side}_elbow"].astype(np.float64)
            Y, rep, I = ref.steady_hand(X, side, 60.0, wrist=wrist, elbow=elbow, **kw)
            Yp = sp.steady_hand(X)[0].astype(np.float64)
            anyb = np.any([I["bad"][n] for n in I["bad"]], 0)
            disp = np.linalg.norm(Y[:, FING] - X[:, FING], axis=-1).mean(1) * 1000
            fa = unit(wrist - elbow)
            wb = np.degrees(np.arccos(np.clip(dot(fa, unit(X[:, 9] - X[:, 0])), -1, 1))); wa = np.degrees(np.arccos(np.clip(dot(fa, unit(Y[:, 9] - Y[:, 0])), -1, 1)))
            j = tipjump(Y); dp = np.linalg.norm(Y - Yp, axis=-1).ravel() * 1000
            trusted_i = ~I["bad"]["index"]; trusted_p = ~I["bad"]["pinky"]
            lim = kw.get("plane_limit_deg", 35.0)
            row = dict(back60=round(back60(Y), 2), any=rep["any_finger_bridged_pct"], fallback=rep["any_finger_fallback_pct"], kept=round(float(np.median(disp[~anyb])), 2) if (~anyb).any() else None,
                       shake=[round(shake(X), 2), round(shake(Y), 2)], jump=[round(float(np.percentile(j, 99)), 1), round(float(j.max()), 1)], cross=round(crossing(Y), 2),
                       wrist90=[round(float((wb > 90).mean() * 100), 2), round(float((wa > 90).mean() * 100), 2)], wristmax=round(float(wa.max()), 1), turnmax=round(float(turn(Y).max()), 1),
                       clamp=[round(float((I["tilt"]["index"][trusted_i] > lim).mean() * 100), 1), round(float((I["tilt"]["pinky"][trusted_p] > lim).mean() * 100), 1)],
                       proto=[round(float(np.median(dp)), 2), round(float(np.percentile(dp, 99)), 1)], by=rep["bridged_pct_by_finger"], palm=rep["palm_untrusted_pct"], vote=rep["palm_side_vote_agrees"])
            out.setdefault(vname, {})[f"{t} {side}"] = row
            print(f"{t[5:]} {side:5s} {row['back60']:5.2f}   {row['any']:5.1f}     {row['fallback']:5.1f}    {row['kept']}     {row['shake'][0]}->{row['shake'][1]}    {row['jump'][0]}/{row['jump'][1]}    {row['cross']:5.2f}   {row['wrist90'][0]}->{row['wrist90'][1]}   {row['wristmax']:6.1f}   {row['turnmax']:6.1f}     {row['clamp'][0]}/{row['clamp'][1]}     {row['proto'][0]}/{row['proto'][1]}  idx {row['by']['index']} palm {row['palm']} vote {row['vote']}")
            if save and vname == save:
                np.save(os.path.join(HERE, f"ref_{t}_{side}.npy"), Y)
json.dump(out, open(os.path.join(HERE, os.environ.get("OUT", "compare_results.json")), "w"), indent=1)
print("COMPARE DONE")

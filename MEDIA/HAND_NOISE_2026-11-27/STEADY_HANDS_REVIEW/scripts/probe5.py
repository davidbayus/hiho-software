import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto as sp, steady_ref as ref
unit, dot = sp.unit, sp.dot
C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
def cross_mask(X, margin=0.008):
    R = sp.raw_frames(X); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1]); bad = np.zeros(len(X), bool); which = {}
    for nm, fa, fb in (("index-middle", (5, 6, 7, 8), (9, 10, 11, 12)), ("middle-ring", (9, 10, 11, 12), (13, 14, 15, 16)), ("ring-pinky", (13, 14, 15, 16), (17, 18, 19, 20))):
        m = np.zeros(len(X), bool)
        for i in (2, 3):
            m |= loc[:, fa[i], 0] < loc[:, fb[i], 0] - margin
        which[nm] = m; bad |= m
    return bad, which
for t in ("2026-11-25_15-19-23", "2026-11-18_15-46-32"):
    d = load_aligned_data(C + t); Pp = d["positions"]
    for side in ("right", "left"):
        X = d[f"{side}_hand"].astype(np.float64); w = Pp[f"{side}_wrist"].astype(np.float64); e = Pp[f"{side}_elbow"].astype(np.float64)
        for label, kw in (("A", {}), ("E centre30", dict(carry_palm=True, wrist_limit_deg=100.0, centre_planes=True, plane_limit_deg=30.0))):
            Y, rep, I = ref.steady_hand(X, side, 60.0, wrist=w, elbow=e, **kw)
            cm, which = cross_mask(Y)
            anyb = np.any([I["bad"][n] for n in sp.FINGERS], 0); allb = np.all([I["bad"][n] for n in sp.FINGERS], 0)
            fb = I["fallback"]; allfb = np.zeros(len(X), bool)
            per = {n: np.zeros(len(X), bool) for n in sp.FINGERS}
            for n in sp.FINGERS:
                for a0, b0 in sp.gaps(I["bad"][n]):
                    if b0 - a0 + 1 > 30: per[n][a0:b0 + 1] = True
            allfb = np.all([per[n] for n in sp.FINGERS], 0)
            kept = ~anyb
            usual_off = {n: round(float(np.degrees(np.arccos(np.clip(np.dot(I["usual"][n], unit(np.cross(unit(np.array([dict(zip(sp.PALM, I['ref']))[sp.FINGERS[n][0]][0], dict(zip(sp.PALM, I['ref']))[sp.FINGERS[n][0]][1], 0.0])), np.array([0, 0, 1.0 if side == 'right' else -1.0])))), -1, 1)))), 1) for n in sp.FINGERS}
            print(f"{t[5:]} {side} {label}: crossed {round(100*cm.mean(),2)}% | in all-fingers-kept frames {round(100*cm[kept].mean(),2)}% (n={int(kept.sum())}) | all four fingers on fallback {round(100*cm[allfb].mean(),2) if allfb.any() else None}% (n={int(allfb.sum())}) | mixed {round(100*cm[~kept & ~allfb].mean(),2)}% (n={int((~kept & ~allfb).sum())}) | pairs { {k: round(100*float(v.mean()),2) for k, v in which.items()} } | usual plane off knuckle line {usual_off}")

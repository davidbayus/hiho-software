"""Fable review probes, part 1. Read-only on the takes. Blender background."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto as sp
unit, dot = sp.unit, sp.dot
C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
np.set_printoptions(precision=2, suppress=True)
def pct(v, qs=(50, 90, 95, 99)): return [round(float(np.percentile(v, q)), 2) for q in qs]
out = {}
for t in TAKES:
    d = load_aligned_data(C + t)
    P = d["positions"]
    print("\n=====", t, "frames", len(d["body"]))
    print("A NaN: body", int(np.isnan(d["body"]).any(axis=(1, 2)).sum()), "R", int(np.isnan(d["right_hand"]).any(axis=(1, 2)).sum()), "L", int(np.isnan(d["left_hand"]).any(axis=(1, 2)).sum()))
    for side in ("right", "left"):
        X = d[f"{side}_hand"].astype(np.float64)
        F = len(X)
        # B: body hand points vs hand points
        bi, bp, bt, hm, bw = (P[f"{side}_index"], P[f"{side}_pinky"], P[f"{side}_thumb"], P[f"{side}_hand_middle"], P[f"{side}_wrist"])
        def nearest(pt):
            dd = np.linalg.norm(X - pt[:, None], axis=-1) * 1000
            k = int(np.argmin(np.median(dd, 0))); return k, round(float(np.median(dd[:, k])), 2)
        print(f" B {side}: body index nearest hand pt {nearest(bi)}, pinky {nearest(bp)}, thumb {nearest(bt)}, wrist-vs-hand0 {round(float(np.median(np.linalg.norm(X[:,0]-bw,axis=1))*1000),3)} mm")
        mid = (X[:, 5] + X[:, 17]) / 2
        dm = np.linalg.norm(hm - mid, axis=1) * 1000
        ang = np.degrees(np.arccos(np.clip(dot(unit(hm - X[:, 0]), unit(mid - X[:, 0])), -1, 1)))
        print(f"   hand_middle vs mid(MCP5,MCP17): dist mm p50/90/95/99 {pct(dm)}; aim angle deg {pct(ang)}; |hm-wrist| mm {pct(np.linalg.norm(hm - X[:,0],axis=1)*1000,(1,50,99))}; |mid-wrist| {pct(np.linalg.norm(mid - X[:,0],axis=1)*1000,(1,50,99))}")
        mid_b = (bi + bp) / 2
        print(f"   hand_middle vs mid(body index, body pinky): mm {pct(np.linalg.norm(hm - mid_b, axis=1)*1000)}")
        # C: palm side sign
        R, ref, pe = sp.fit_palm(X)
        loc = np.einsum("fji,fkj->fki", R, X - X[:, :1])
        refd = dict(zip(sp.PALM, ref))
        zs = [float(np.median(loc[:, f[3], 2] - refd[f[0]][2]) * 1000) for f in sp.FINGERS.values()]
        zall = np.concatenate([loc[:, f[3], 2] - refd[f[0]][2] for f in sp.FINGERS.values()]) * 1000
        print(f" C {side}: tip z-offset medians mm {np.round(zs,1)}; share of tip samples on + side {round(float((zall>0).mean()),3)} -> s={np.sign(np.median(zs))} (anatomy says {'+1' if side=='right' else '-1'})")
        # D: palm spoke lengths
        Y, rep, info = sp.steady_hand(X)
        for k in (1, 5, 9, 13, 17):
            Lr = np.linalg.norm(X[:, k] - X[:, 0], axis=1) * 1000; La = np.linalg.norm(Y[:, k] - Y[:, 0], axis=1) * 1000
            print(f" D {side} spoke 0-{k}: raw len mm min/med/max {round(Lr.min(),2)}/{round(float(np.median(Lr)),2)}/{round(Lr.max(),2)} | plate |ref| {round(float(np.linalg.norm(refd[k])*1000),2)} | after min/med/max {round(La.min(),2)}/{round(float(np.median(La)),2)}/{round(La.max(),2)}")
        segs = [(c[i], c[i + 1]) for c in list(sp.FINGERS.values()) + [sp.THUMB] for i in range(3)]
        worst = max(float(np.abs(np.linalg.norm(Y[:, b] - Y[:, a], axis=1) - np.median(np.linalg.norm(X[:, b] - X[:, a], axis=1))).max()) * 1000 for a, b in segs)
        rawvar = max(float(np.ptp(np.linalg.norm(X[:, b] - X[:, a], axis=1))) * 1000 for a, b in segs)
        print(f"   finger segment length error after (worst, mm): {round(worst,4)}; raw segment length spread (worst ptp mm): {round(rawvar,4)}; wrist moved mm {round(float(np.abs(Y[:,0]-X[:,0]).max()*1000),5)}")
        # E: ref consistency: redo one more kabsch with the returned ref
        w = np.array([0.0, 1, 1, 1, 1, 1]); rel = X[:, list(sp.PALM)] - X[:, :1]
        R2 = sp.kabsch_pinned(ref, rel, w)
        dR = np.degrees(np.arccos(np.clip((np.einsum("fij,fij->f", R, R2) - 1) / 2, -1, 1)))
        print(f" E {side}: returned R vs R refit to returned ref: deg p50/p99/max {round(float(np.median(dR)),4)}/{round(float(np.percentile(dR,99)),4)}/{round(float(dR.max()),4)}")
        print(f"   palm_err mm p50/90/95/99 {pct(pe)}; share>20 {round(float((pe>20).mean()*100),2)}%  >15 {round(float((pe>15).mean()*100),2)}%  >25 {round(float((pe>25).mean()*100),2)}%")
print("PROBE1 DONE")

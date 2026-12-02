"""Fable review probes, part 2: why frames are bridged, plane tilt, gaps, wrist, crossing, jumps."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto_i as sp
unit, dot = sp.unit, sp.dot
C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
def pct(v, qs=(50, 90, 95, 99)): return [round(float(np.percentile(v, q)), 1) for q in qs] if len(v) else None
TIPS = (4, 8, 12, 16, 20)
def tipjump(X):
    R = sp.raw_frames(X); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1])[:, TIPS] * 1000
    return np.linalg.norm(np.diff(loc, axis=0), axis=-1)       # (F-1, 5) mm
def crossing(X, margin=0.008):
    R = sp.raw_frames(X); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1])
    bad = np.zeros(len(X), bool)
    for (fa, fb) in (((5,6,7,8),(9,10,11,12)), ((9,10,11,12),(13,14,15,16)), ((13,14,15,16),(17,18,19,20))):
        for i in (2, 3):
            bad |= loc[:, fa[i], 0] < loc[:, fb[i], 0] - margin
    return bad
for t in TAKES:
    d = load_aligned_data(C + t); P = d["positions"]
    print("\n=====", t)
    for side in ("right", "left"):
        X = d[f"{side}_hand"].astype(np.float64); F = len(X); fps = 60.0
        Y, rep, I = sp.steady_hand(X)
        Y = Y.astype(np.float64)
        anyfill = np.any([I["bad"][n] for n in I["bad"]], 0)
        # F: plane tilt on trusted frames
        print(f" [{side}] F plane tilt deg on trusted frames p50/90/95/99 and share clamped(>35):")
        for n in sp.FINGERS:
            k = ~I["bad"][n]
            print(f"    {n:6s} {pct(I['angs'][n][k])}  clamped {round(float((I['angs'][n][k] > 35).mean()*100),1)}%   (all frames clamped {round(float((I['angs'][n] > 35).mean()*100),1)}%)")
        k = ~I["bad"]["thumb"]
        print(f"    thumb base off usual dir {pct(I['thumb_ang'][k])} beyond 40: {round(float((I['thumb_ang'][k] > 40).mean()*100),1)}% ; thumb plane {pct(I['thumb_plane_ang'][k])} >35: {round(float((I['thumb_plane_ang'][k] > 35).mean()*100),1)}%")
        # G: causes (before widening), share of frames
        print(f"    G causes % of frames: palm_bad {round(float(I['palm_bad'].mean()*100),1)}  many(3+ fingers) {round(float(I['many'].mean()*100),1)}")
        for n in I["resid"]:
            r = I["resid"][n] > 10; v = I["viol"].get(n, np.zeros(F, bool)); pb = I["palm_bad"]
            own = r | v | pb
            print(f"    {n:6s} fit>10mm {round(float(r.mean()*100),1)}  backward>60 {round(float(np.asarray(v).mean()*100),1)}  fit-only(not backward, not palm) {round(float((r & ~v & ~pb).mean()*100),1)}  own {round(float(own.mean()*100),1)}  +many {round(float((own|I['many']).mean()*100),1)}  +widen {round(float(I['bad'][n].mean()*100),1)} | resid p50/90/95/99 {pct(I['resid'][n])}")
        # N: gap lengths
        for n in ("index", "thumb"):
            g = sp.gaps(I["bad"][n]); ln = np.array([b - a + 1 for a, b in g]) / fps
            longf = sum(b - a + 1 for a, b in g if (b - a + 1) > 30)
            print(f"    N {n}: {len(g)} stretches; length s p50/90/max {pct(ln,(50,90,100)) if len(ln) else None}; frames in stretches >0.5 s: {round(100*longf/F,1)}% of take; in <=0.5 s: {round(100*(I['bad'][n].sum()-longf)/F,1)}%")
        pg = sp.gaps(np.convolve(I["palm_bad"].astype(int), np.ones(5, int), mode="same") > 0); pl = np.array([b - a + 1 for a, b in pg]) / fps
        print(f"    H palm-bad stretches: {len(pg)}; length s p50/90/max {pct(pl,(50,90,100)) if len(pl) else None}; count >0.25 s: {int((pl>0.25).sum())}, >0.5 s: {int((pl>0.5).sum())}")
        # H: wrist bend angle (forearm vs palm forward)
        fa = unit(P[f"{side}_wrist"] - P[f"{side}_elbow"]).astype(np.float64)
        wb = np.degrees(np.arccos(np.clip(dot(fa, unit(X[:, 9] - X[:, 0])), -1, 1)))
        wa = np.degrees(np.arccos(np.clip(dot(fa, unit(Y[:, 9] - Y[:, 0])), -1, 1)))
        pgm = np.convolve(I["palm_bad"].astype(int), np.ones(5, int), mode="same") > 0
        print(f"    H wrist bend deg (forearm vs palm) before p50/95/99 {pct(wb,(50,95,99))} share>90: {round(float((wb>90).mean()*100),2)}% | after {pct(wa,(50,95,99))} share>90: {round(float((wa>90).mean()*100),2)}% | inside palm-bad stretches: before>90 {round(float((wb[pgm]>90).mean()*100),1) if pgm.any() else None}% after>90 {round(float((wa[pgm]>90).mean()*100),1) if pgm.any() else None}%  after max {round(float(wa.max()),1)}")
        # palm turn speed deg/frame
        def turn(Xa):
            R = sp.raw_frames(Xa); return np.degrees(np.arccos(np.clip((np.einsum("fij,fij->f", R[1:], R[:-1]) - 1) / 2, -1, 1)))
        print(f"    palm turn per frame deg before p50/99/max {pct(turn(X),(50,99,100))} after {pct(turn(Y),(50,99,100))}")
        # I: crossing
        print(f"    I neighbour fingers crossed (>8 mm past each other at DIP or tip): before {round(float(crossing(X).mean()*100),1)}% after {round(float(crossing(Y).mean()*100),1)}% ; after on trusted frames {round(float(crossing(Y)[~anyfill].mean()*100),1) if (~anyfill).any() else None}%")
        # K: tip jumps
        jb, ja = tipjump(X), tipjump(Y)
        print(f"    K fingertip jump per frame rel. to palm mm: before p50/99/max {pct(jb.ravel(),(50,99,100))} after {pct(ja.ravel(),(50,99,100))}" + (f" ; clip window 1216-1335 after max {round(float(ja[1215:1335].max()),1)} (right)" if t.endswith("15-19-23") else ""))
        # J: model openness vs the reading that drives it
        pl = np.mean([np.linalg.norm(Y[:, k] - Y[:, 0], axis=1) for k in (5, 9, 13, 17)], 0)
        oa = np.mean([np.linalg.norm(Y[:, k] - Y[:, 0], axis=1) for k in (8, 12, 16, 20)], 0) / pl
        longmask = np.zeros(F, bool)
        for a, b in sp.gaps(np.all([I["bad"][n] for n in sp.FINGERS], 0)):
            if b - a + 1 > 30 + 24: longmask[a + 12:b - 11] = True
        if longmask.sum() > 5:
            print(f"    J inside long all-finger stretches ({int(longmask.sum())} frames): smoothed raw reading p10/50/90 {pct(I['o_s'][longmask],(10,50,90))}  steadied hand's own reading {pct(oa[longmask],(10,50,90))}  difference (after-raw) p10/50/90 {[round(float(x),2) for x in np.percentile((oa-I['o_s'])[longmask],(10,50,90))]}")
print("PROBE2 DONE")

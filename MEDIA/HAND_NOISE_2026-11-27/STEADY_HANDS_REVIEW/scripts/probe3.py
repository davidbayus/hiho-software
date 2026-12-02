"""Fable review probes, part 3: what the fit-only flags are, usual planes, fps, edge cases, thresholds."""
import os, sys, traceback
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto_i as sp
unit, dot = sp.unit, sp.dot
C = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/"
TAKES = ["2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"]
def pct(v, qs=(50, 90, 95, 99)): return [round(float(np.percentile(v, q)), 1) for q in qs] if len(v) else None
def table(Ls, coupled=True):
    A = np.radians(np.arange(-30, 95.01, 5)); B = np.radians(np.arange(0 if coupled else -20, 115.01, 5))
    if coupled:
        a, b = np.meshgrid(A, B, indexing="ij"); a, b = a.ravel(), b.ravel(); c = (2 / 3) * b
    else:
        Cc = np.radians(np.arange(-30, 100.01, 10)); a, b, c = np.meshgrid(A, B, Cc, indexing="ij"); a, b, c = a.ravel(), b.ravel(), c.ravel()
    t1, t2, t3 = a, a + b, a + b + c
    p1 = np.stack([Ls[0] * np.cos(t1), Ls[0] * np.sin(t1)], -1); p2 = p1 + np.stack([Ls[1] * np.cos(t2), Ls[1] * np.sin(t2)], -1); p3 = p2 + np.stack([Ls[2] * np.cos(t3), Ls[2] * np.sin(t3)], -1)
    return np.stack([p1, p2, p3], 1)
def best(Cc, W, T):
    r = []
    for s in range(0, len(Cc), 300):
        e = ((Cc[s:s + 300, None] - T[None]) ** 2).sum(-1).sum(-1).min(1); r.append(np.sqrt((e + (W[s:s + 300] ** 2).sum(-1)) / 3) * 1000)
    return np.concatenate(r) if r else np.zeros(0)
D = {t: load_aligned_data(C + t) for t in TAKES}
for t in TAKES:
    d = D[t]; print("\n=====", t)
    for side in ("right", "left"):
        X = d[f"{side}_hand"].astype(np.float64); F = len(X)
        Y, rep, I = sp.steady_hand(X)
        R, ref = I["R"], I["ref"]; refd = dict(zip(sp.PALM, ref)); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1]); v_hat = np.array([0, 0, I["s"]])
        print(f" [{side}]")
        for name, (m, p, dd, tt) in sp.FINGERS.items():
            plate = refd[m]; d0 = unit(np.array([plate[0], plate[1], 0.0])); h0 = unit(np.cross(d0, v_hat))
            off = loc[:, m] - plate; off = off * np.minimum(1.0, 0.010 / np.maximum(np.linalg.norm(off, axis=1), 1e-9))[:, None]; off[I["palm_bad"]] = 0
            rr = loc[:, [p, dd, tt]] - (plate + off)[:, None]
            _, sv, vt = np.linalg.svd(rr); n = vt[:, 2]; n = np.where((dot(n, h0) < 0)[:, None], -n, n)
            u = unit(d0 - dot(np.broadcast_to(d0, n.shape), n)[:, None] * n); v = np.cross(n, u)
            Cc = np.stack([dot(rr, u[:, None]), dot(rr, v[:, None])], -1); W = dot(rr, n[:, None])
            Ls = [I["L"][(m, p)], I["L"][(p, dd)], I["L"][(dd, tt)]]
            fo = (I["resid"][name] > 10) & ~I["viol"][name] & ~I["palm_bad"]
            nonplanar = sv[:, 2] / np.sqrt(3) * 1000
            r_pf = best(Cc[fo], W[fo], table(Ls, True)); r_fr = best(Cc[fo], W[fo], table(Ls, False))
            cat_np = nonplanar[fo] > 5; cat_plane = ~cat_np & (r_pf <= 5); cat_rule = ~cat_np & ~cat_plane & (r_fr <= 5); cat_other = ~cat_np & ~cat_plane & ~cat_rule
            nfo = max(int(fo.sum()), 1)
            # usual plane from trusted, clearly bent frames
            trusted = ~I["bad"][name]; bent = I["params"][name][:, 1] > np.radians(20)
            sel = trusted & bent
            n0 = unit(np.median(n[sel], 0)) if sel.sum() > 30 else h0
            tilt0 = np.degrees(np.arccos(np.clip(dot(n, n0), -1, 1)))
            off_h0 = float(np.degrees(np.arccos(np.clip(np.dot(n0, h0), -1, 1))))
            # flicker of the plane vs how bent
            dn = np.degrees(np.arccos(np.clip(dot(n[1:], n[:-1]), -1, 1))); bb = np.degrees(I["params"][name][:, 1]); k2 = trusted[1:] & trusted[:-1]
            st = k2 & (bb[1:] < 10); bn = k2 & (bb[1:] > 30)
            print(f"   {name:6s} fit-only flags {round(100*fo.mean(),1)}% of frames -> out-of-plane zigzag {round(100*cat_np.sum()/nfo)}%, plane limit {round(100*cat_plane.sum()/nfo)}%, fingertip rule/range {round(100*cat_rule.sum()/nfo)}%, other in-plane {round(100*cat_other.sum()/nfo)}% | usual plane sits {round(off_h0,1)} deg off the knuckle line; tilt from usual plane on trusted frames p50/90/95/99 {pct(tilt0[trusted])}, trusted+bent {pct(tilt0[sel])} | plane flicker deg/frame straight(<10) {pct(dn[st],(50,90))} n={int(st.sum())} bent(>30) {pct(dn[bn],(50,90))} n={int(bn.sum())}")
# fps test on one calm hand and tantrum
print("\n===== FPS test (every second frame = a 30 fps take)")
for t in (TAKES[1], TAKES[3]):
    X = D[t]["right_hand"].astype(np.float64)
    Y60, _, I60 = sp.steady_hand(X, fps=60.0)
    X30 = X[::2]
    for label, kw in (("as coded (2 frames wide, 1 frame smooth)", dict(fps=30.0)), ("seconds (1 frame wide, half-frame smooth)", dict(fps=30.0, dilate=1, smooth_sigma=0.5))):
        Y30, _, I30 = sp.steady_hand(X30, **kw)
        b60 = np.mean([I60["bad"][n][::2] for n in sp.FINGERS], 0); b30 = np.mean([I30["bad"][n] for n in sp.FINGERS], 0)
        diff = np.linalg.norm(Y30.astype(np.float64) - Y60.astype(np.float64)[::2], axis=-1)[:, [8, 12, 16, 20]] * 1000
        print(f"  {t} right, 30 fps {label}: fingers bridged {round(100*b30.mean(),1)}% (60 fps: {round(100*b60.mean(),1)}%), fingertip difference to the 60 fps result mm p50/95/max {pct(diff.ravel(),(50,95,100))}")
# threshold sweep
print("\n===== threshold sweep (right hands)")
def tipjump(X):
    R = sp.raw_frames(X); loc = np.einsum("fji,fkj->fki", R, X - X[:, :1])[:, (4, 8, 12, 16, 20)] * 1000
    return np.linalg.norm(np.diff(loc, axis=0), axis=-1)
fingers = [k for c in list(sp.FINGERS.values()) + [sp.THUMB] for k in c[1:]]
for t in TAKES:
    X = D[t]["right_hand"].astype(np.float64)
    for fb, pb in ((6, 20), (8, 20), (10, 20), (12, 20), (15, 20), (10, 15), (10, 25)):
        Y, rep, I = sp.steady_hand(X, finger_bad_mm=fb, palm_bad_mm=pb); Y = Y.astype(np.float64)
        anyfill = np.any([I["bad"][n] for n in I["bad"]], 0); idx = I["bad"]["index"]
        g = sp.gaps(idx); longf = sum(b - a + 1 for a, b in g if b - a + 1 > 30)
        disp = np.linalg.norm(Y[:, fingers] - X[:, fingers], axis=-1).mean(1) * 1000
        j = tipjump(Y)
        print(f"  {t[5:]} finger>{fb} palm>{pb}: any-finger bridged {round(100*anyfill.mean(),1)}%, index bridged {round(100*idx.mean(),1)}% (fallback {round(100*longf/len(X),1)}%), kept frames moved p50 {round(float(np.median(disp[~anyfill])),2)} mm, tip jump p99/max {pct(j.ravel(),(99,100))}")
# edge cases
print("\n===== edge cases")
X = D[TAKES[2]]["right_hand"].astype(np.float64)
def tryrun(label, Xe, **kw):
    try:
        Y, rep, I = sp.steady_hand(Xe, **kw)
        Y = Y.astype(np.float64)
        print(f"  {label}: ran. NaN frames out {int(np.isnan(Y).any(axis=(1,2)).sum())} of {len(Y)}; index bridged {round(100*I['bad']['index'].mean(),1)}%; out-vs-in fingertip diff p50/max mm {pct(np.linalg.norm(Y-Xe,axis=-1)[:, [8,12,16,20]].ravel()[~np.isnan(np.linalg.norm(Y-Xe,axis=-1)[:, [8,12,16,20]].ravel())]*1000,(50,100))}")
        return Y, I
    except Exception as e:
        print(f"  {label}: CRASH {type(e).__name__}: {str(e)[:90]}")
        return None, None
Xn = X.copy(); Xn[100:130] = np.nan; tryrun("30 untracked (NaN) frames in the middle", Xn)
Xf = X.copy(); Xf[100:130] = Xf[99]; Xf[100:130] += (D[TAKES[2]]["body"][100:130, 16] - D[TAKES[2]]["body"][99, 16]).astype(np.float64)[:, None] * 0
Yf, If = tryrun("30 frozen frames (what the empties hold when tracking drops; hand stays put in the room)", Xf)
if If is not None: print(f"     frozen frames flagged untrusted: palm {int(If['palm_bad'][100:130].sum())}/30, index {int(If['bad0']['index'][100:130].sum())}/30")
tryrun("short take, 40 frames", X[:40]); tryrun("very short, 5 frames", X[:5])
rng = np.random.default_rng(0); Xg = X.copy(); Xg[:, 1:] = Xg[:, :1] + rng.normal(0, 0.04, (len(X), 20, 3))
Yg, Ig = tryrun("a hand that is garbage all take", Xg)
if Yg is not None:
    print(f"     garbage hand: palm_bad {round(100*Ig['palm_bad'].mean(),1)}%, index bridged {round(100*Ig['bad']['index'].mean(),1)}%, tip jump after p50/99 {pct(tipjump(Yg).ravel(),(50,99))} mm (before {pct(tipjump(Xg).ravel(),(50,99))})")
Xs = X.copy(); Xs[:120] = Xg[:120]; Xs[-120:] = Xg[-120:]
Ys, Is = tryrun("garbage in the first and last 2 seconds", Xs)
if Ys is not None: print(f"     start/end: tip jump after max in first 2 s {round(float(tipjump(Ys)[:119].max()),1)} mm, last 2 s {round(float(tipjump(Ys)[-119:].max()),1)} mm; index bridged first2s {round(100*Is['bad']['index'][:120].mean())}% last2s {round(100*Is['bad']['index'][-120:].mean())}%")
# idempotence and translation
Y1, _, I1 = sp.steady_hand(X); Y1 = Y1.astype(np.float64); Y2, _, I2 = sp.steady_hand(Y1); Y2 = Y2.astype(np.float64)
print(f"  run twice (cleanest right): second pass bridges index {round(100*I2['bad']['index'].mean(),2)}% and moves fingertips p50/max {pct(np.linalg.norm(Y2-Y1,axis=-1)[:, [8,12,16,20]].ravel()*1000,(50,100))} mm")
Xt = D[TAKES[3]]["right_hand"].astype(np.float64); Yt1, _, It1 = sp.steady_hand(Xt); Yt2, _, It2 = sp.steady_hand(Yt1.astype(np.float64))
print(f"  run twice (TANTRUM right): second pass bridges index {round(100*It2['bad']['index'].mean(),2)}% and moves fingertips p50/95/max {pct(np.linalg.norm(Yt2.astype(np.float64)-Yt1.astype(np.float64),axis=-1)[:, [8,12,16,20]].ravel()*1000,(50,95,100))} mm")
dz = np.zeros((len(Xt), 1, 3)); dz[:, 0, 2] = 0.03 * np.sin(np.arange(len(Xt)) / 40.0)
Ysh, _, _ = sp.steady_hand(Xt + dz)
print(f"  shift the whole hand up and down first (what Lock Feet does), then steady, vs steady then shift: max difference {round(float(np.abs(Ysh.astype(np.float64) - (Yt1.astype(np.float64) + dz)).max()*1000),4)} mm")
print("PROBE3 DONE")

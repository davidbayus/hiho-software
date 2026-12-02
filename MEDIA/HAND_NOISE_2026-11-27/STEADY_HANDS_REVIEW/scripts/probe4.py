import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
import steady_proto_i as sp
d = load_aligned_data("/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23")
np.save(os.path.join(HERE, "tantrum_body.npy"), d["body"])
for side in ("right", "left"):
    X = d[f"{side}_hand"].astype(np.float64); Y, rep, I = sp.steady_hand(X); Y = Y.astype(np.float64)
    np.save(os.path.join(HERE, f"t_{side}_X.npy"), X); np.save(os.path.join(HERE, f"t_{side}_Y.npy"), Y)
    F = len(X)
    def state(name):
        s = np.array(["K"] * F)
        for a, b in sp.gaps(I["bad"][name]):
            s[a:b + 1] = "F" if (b - a + 1) > 30 else "b"
        return s
    pl = np.mean([np.linalg.norm(Y[:, k] - Y[:, 0], axis=1) for k in (5, 9, 13, 17)], 0)
    oa = np.mean([np.linalg.norm(Y[:, k] - Y[:, 0], axis=1) for k in (8, 12, 16, 20)], 0) / pl
    R = sp.raw_frames(Y); loc = np.einsum("fji,fkj->fki", R, Y - Y[:, :1])[:, (4, 8, 12, 16, 20)] * 1000
    sp_a = np.r_[0, np.linalg.norm(np.diff(loc, axis=0), axis=-1).max(1)]
    Rb = sp.raw_frames(X); locb = np.einsum("fji,fkj->fki", Rb, X - X[:, :1])[:, (4, 8, 12, 16, 20)] * 1000
    sp_b = np.r_[0, np.linalg.norm(np.diff(locb, axis=0), axis=-1).max(1)]
    print(f"\n{side} hand, Blender frames 1216-1335. K = fitted to the cameras, b = short bridge, F = open/closed fallback")
    for nm in ("index", "middle", "ring", "pinky", "thumb"):
        print(f"  {nm:6s} " + "".join(state(nm)[1215:1335]))
    print("  palm   " + "".join(np.where(np.convolve(I['palm_bad'].astype(int), np.ones(5, int), mode='same') > 0, "P", ".")[1215:1335]))
    print("  frame  raw-open  steadied-open  index a/b deg   fastest tip mm/frame before -> after")
    for f in range(1215, 1335, 6):
        print(f"  {f+1}   {I['openness'][f]:.2f}({I['o_s'][f]:.2f})   {oa[f]:.2f}    {np.degrees(I['params']['index'][f,0]):5.0f}/{np.degrees(I['params']['index'][f,1]):4.0f}    {sp_b[f]:6.1f} -> {sp_a[f]:5.1f}")

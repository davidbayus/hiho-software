"""Steady hands, PROTOTYPE (scratch, not add-on code). Pure numpy.

One hand = (F, 21, 3) points in metres, MediaPipe order, as core/loader.py hands them to the empties
(aligned, wrist on the body wrist, bone lengths fixed). Returns the steadied points plus a report.

1. Palm = a rigid plate (wrist, thumb base, four knuckles). Each frame the take's own median palm shape is fitted
   to the frame's points with the wrist pinned; the fit's leftover is the palm's trust.
2. Each finger = three numbers in the palm's frame: spread at the knuckle, bend at the knuckle, curl at the middle
   joint; the fingertip joint follows the middle joint at two-thirds. Fitted to the frame's three finger points; the
   fit's leftover is the finger's trust. The thumb = its base direction (held inside a cone) and two hinge bends.
3. Untrusted frames are treated as missing: short stretches are bridged from the good hand before to the good hand
   after (the take is finished, so both sides are known); long stretches ease to a relaxed hand or a fist, chosen by
   how far the raw fingertips sit from the wrist, which survives the noise.
4. The hand is rebuilt from the plate and the numbers with the same bone lengths, so nothing on the rig changes.
"""
import numpy as np

FINGERS = {"index": (5, 6, 7, 8), "middle": (9, 10, 11, 12), "ring": (13, 14, 15, 16), "pinky": (17, 18, 19, 20)}
THUMB = (1, 2, 3, 4)
PALM = (0, 1, 5, 9, 13, 17)
DIP_OF_PIP = 2.0 / 3.0
A_RANGE = np.radians(np.arange(-30.0, 95.01, 2.5))      # bend at the knuckle (MCP); minus = bent back
B_RANGE = np.radians(np.arange(0.0, 115.01, 2.5))       # curl at the middle joint (PIP); never backward
SPREAD_MAX = np.radians(25.0)
T1_RANGE = np.radians(np.arange(-20.0, 70.01, 2.5))     # thumb MCP
T2_RANGE = np.radians(np.arange(-20.0, 90.01, 2.5))     # thumb IP
THUMB_CONE = np.radians(40.0)
PRESETS = {"relaxed": dict(a=np.radians(10), b=np.radians(25), t1=np.radians(10), t2=np.radians(15)),
           "fist": dict(a=np.radians(75), b=np.radians(95), t1=np.radians(40), t2=np.radians(45))}


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def dot(a, b):
    return (a * b).sum(-1)


def raw_frames(X):
    """Per-frame raw palm frame, columns x (pinky->index knuckles), y (wrist->middle knuckle), z = x cross y."""
    y = unit(X[:, 9] - X[:, 0])
    xr = X[:, 5] - X[:, 17]
    x = unit(xr - dot(xr, y)[:, None] * y)
    return np.stack([x, y, np.cross(x, y)], -1)


def kabsch_pinned(ref, pts, w):
    """Rotations R (F,3,3) with R @ ref_k ~ pts_k (both relative to the wrist), weighted."""
    Hm = np.einsum("k,ki,fkj->fij", w, ref, pts)
    U, S, Vt = np.linalg.svd(Hm)
    d = np.sign(np.linalg.det(np.einsum("fij,fjk->fik", U, Vt)))
    D = np.zeros_like(Hm); D[:, 0, 0] = 1; D[:, 1, 1] = 1; D[:, 2, 2] = d
    return np.einsum("fij,fjk,fkl->fil", np.transpose(Vt, (0, 2, 1)), D, np.transpose(U, (0, 2, 1)))


def fit_palm(X, good_mm=12.0):
    rel = X[:, list(PALM)] - X[:, :1]
    R0 = raw_frames(X)
    local = np.einsum("fji,fkj->fki", R0, rel)                    # R0^T @ rel
    ref = np.median(local, 0)
    w = np.array([0.0, 1, 1, 1, 1, 1])
    for _ in range(3):
        R = kabsch_pinned(ref, rel, w)
        fit = np.einsum("fij,kj->fki", R, ref)
        err = np.sqrt(((fit - rel)[:, 1:] ** 2).sum(-1).mean(-1)) * 1000
        good = err < good_mm
        if good.sum() > 50:
            local = np.einsum("fji,fkj->fki", R, rel)
            ref = np.median(local[good], 0)
    return R, ref, err


def quat_from_mat(R):
    from math import sqrt
    q = np.zeros((len(R), 4))
    for i, m in enumerate(R):
        t = np.trace(m)
        if t > 0:
            s = sqrt(t + 1) * 2; q[i] = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
        elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
            s = sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; q[i] = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
        elif m[1, 1] > m[2, 2]:
            s = sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; q[i] = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
        else:
            s = sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; q[i] = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    for i in range(1, len(q)):
        if dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    return q


def mat_from_quat(q):
    q = unit(q); w, x, y, z = q.T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)


def gaps(bad):
    out, i, F = [], 0, len(bad)
    while i < F:
        if bad[i]:
            j = i
            while j + 1 < F and bad[j + 1]:
                j += 1
            out.append((i, j)); i = j + 1
        else:
            i += 1
    return out


def fill(series, bad, preset_for_gap, long_frames, ease_frames):
    """series (F, k): bridge each bad stretch; long stretches ease to a preset and back."""
    s = series.copy()
    F = len(s)
    for a, b in gaps(bad):
        left = s[a - 1] if a > 0 else None
        right = s[b + 1] if b + 1 < F else None
        n = b - a + 1
        if left is None and right is None:
            continue
        if left is None: left = right
        if right is None: right = left
        if n <= long_frames:
            t = (np.arange(n) + 1) / (n + 1)
            s[a:b + 1] = left + (right - left) * t[:, None]
        else:
            p = np.asarray(preset_for_gap(a, b))
            p = np.broadcast_to(p, (n,) + s.shape[1:]) if p.ndim == s.ndim - 1 else p
            e = min(ease_frames, n // 2)
            for k in range(n):
                if k < e:
                    u = (k + 1) / (e + 1); u = u * u * (3 - 2 * u); s[a + k] = left + (p[k] - left) * u
                elif k >= n - e:
                    u = (n - k) / (e + 1); u = u * u * (3 - 2 * u); s[a + k] = right + (p[k] - right) * u
                else:
                    s[a + k] = p[k]
    return s


def gauss_smooth(x, sigma):
    if sigma <= 0:
        return x
    r = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    pad = np.concatenate([np.repeat(x[:1], r, 0), x, np.repeat(x[-1:], r, 0)], 0)
    return np.stack([np.convolve(pad[:, j], k, mode="valid") for j in range(x.shape[1])], 1)


def chain_table(L1, L2, L3, A, B, k=DIP_OF_PIP):
    """In-plane (u, v) of PIP, DIP, TIP for every (a, b) pair. Shape (len(A)*len(B), 3, 2)."""
    a, b = np.meshgrid(A, B, indexing="ij"); a = a.ravel(); b = b.ravel()
    t1, t2, t3 = a, a + b, a + b + k * b
    p1 = np.stack([L1 * np.cos(t1), L1 * np.sin(t1)], -1)
    p2 = p1 + np.stack([L2 * np.cos(t2), L2 * np.sin(t2)], -1)
    p3 = p2 + np.stack([L3 * np.cos(t3), L3 * np.sin(t3)], -1)
    return np.stack([p1, p2, p3], 1), a, b


def best_on_table(C, W, table):
    """C (F,3,2) in-plane raw, W (F,3) out-of-plane raw. Returns index (F,) and leftover RMS (F,) in metres."""
    F = len(C); idx = np.zeros(F, int); res = np.zeros(F)
    for s in range(0, F, 400):
        c = C[s:s + 400]
        e = ((c[:, None] - table[None]) ** 2).sum(-1).sum(-1)              # (f, combos)
        i = e.argmin(1); idx[s:s + 400] = i
        res[s:s + 400] = np.sqrt((e[np.arange(len(i)), i] + (W[s:s + 400] ** 2).sum(-1)) / 3)
    return idx, res


def refine(idx, table_shape, A, B, C, table):
    """Parabolic refinement of (a, b) on the grid to remove the 2.5-degree steps."""
    na, nb = table_shape
    ia, ib = np.divmod(idx, nb)
    def err(iA, iB):
        iA = np.clip(iA, 0, na - 1); iB = np.clip(iB, 0, nb - 1)
        t = table[iA * nb + iB]
        return ((C - t) ** 2).sum(-1).sum(-1)
    e0 = err(ia, ib)
    out = []
    for (d, grid, i, n) in (((1, 0), A, ia, na), ((0, 1), B, ib, nb)):
        em = err(ia - d[0], ib - d[1]); ep = err(ia + d[0], ib + d[1])
        den = em - 2 * e0 + ep
        off = np.where((den > 1e-12) & (i > 0) & (i < n - 1), 0.5 * (em - ep) / np.where(den > 1e-12, den, 1), 0.0)
        step = grid[1] - grid[0]
        out.append(grid[i] + np.clip(off, -1, 1) * step)
    return out[0], out[1]


def steady_hand(X, fps=60.0, palm_bad_mm=20.0, finger_bad_mm=10.0, back_deg=60.0, side_deg=None, long_s=0.5, ease_s=0.2, smooth_sigma=1.0, dilate=2):
    F = len(X)
    rep = {}
    L = {k: np.median(np.linalg.norm(X[:, k[1]] - X[:, k[0]], axis=1)) for k in
         [(c[i], c[i + 1]) for c in list(FINGERS.values()) + [THUMB] for i in range(3)]}
    R, ref, palm_err = fit_palm(X)
    palm_bad = palm_err > palm_bad_mm
    rep["palm_bad_pct"] = round(100 * palm_bad.mean(), 1)
    rel = X - X[:, :1]
    loc = np.einsum("fji,fkj->fki", R, rel)                     # every raw point in the palm's own frame
    refd = dict(zip(PALM, ref))
    # which way is the palm side: fingertips sit on it more often than not
    s = np.sign(np.median([np.median(loc[:, f[3], 2] - refd[f[0]][2]) for f in FINGERS.values()]))
    s = s if s != 0 else 1.0
    v_hat = np.array([0, 0, s])
    params, resid, viol = {}, {}, {}
    angs = {}
    h_max = np.radians(35.0)
    for name, (m, p, d, t) in FINGERS.items():
        plate = refd[m]
        d0 = unit(np.array([plate[0], plate[1], 0.0]))
        h0 = unit(np.cross(d0, v_hat))                              # the knuckle-line hinge of a finger at rest
        off = loc[:, m] - plate                                     # knuckles may move a little (the palm cups)
        off = off * np.minimum(1.0, 0.010 / np.maximum(np.linalg.norm(off, axis=1), 1e-9))[:, None]
        off[palm_bad] = 0
        mcp = plate + off
        rr = loc[:, [p, d, t]] - mcp[:, None]
        _, _, vt = np.linalg.svd(rr)                                # the finger's own bending plane
        n = vt[:, 2]
        n = np.where((dot(n, h0) < 0)[:, None], -n, n)
        ang = np.arccos(np.clip(dot(n, h0), -1, 1))
        angs[name] = np.degrees(ang)
        perp = unit(n - dot(n, h0)[:, None] * h0)
        n = np.where((ang > h_max)[:, None], np.cos(h_max) * h0 + np.sin(h_max) * perp, n)
        u = unit(d0 - dot(np.broadcast_to(d0, n.shape), n)[:, None] * n)
        v = np.cross(n, u)
        C = np.stack([dot(rr, u[:, None]), dot(rr, v[:, None])], -1)
        Wo = dot(rr, n[:, None])
        table, _, _ = chain_table(L[(m, p)], L[(p, d)], L[(d, t)], A_RANGE, B_RANGE)
        idx, res = best_on_table(C, Wo, table)
        a, b = refine(idx, (len(A_RANGE), len(B_RANGE)), A_RANGE, B_RANGE, C, table)
        params[name] = np.concatenate([np.stack([a, b], -1), n, off], 1)
        resid[name] = res * 1000
        chain = [unit(loc[:, m])] + [unit(loc[:, j1] - loc[:, j0]) for j0, j1 in ((m, p), (p, d), (d, t))]
        v_bad = np.zeros(F, bool)
        for j, (s1, s2) in enumerate(zip(chain[:-1], chain[1:])):
            flex = np.degrees(np.arctan2(dot(np.cross(s1, s2), h0), dot(s1, s2)))
            v_bad |= flex < -back_deg
        viol[name] = v_bad
    # thumb: base direction inside a cone, two hinge bends in its own plane
    cmc = refd[1]
    meta = unit(loc[:, 2] - cmc)
    good0 = ~palm_bad
    m0 = unit(np.median(meta[good0], 0))
    ang = np.arccos(np.clip(dot(meta, m0), -1, 1))
    over = ang > THUMB_CONE
    perp = unit(meta - dot(meta, m0)[:, None] * m0)
    meta_c = np.where(over[:, None], np.cos(THUMB_CONE) * m0 + np.sin(THUMB_CONE) * perp, meta)
    prox = unit(loc[:, 3] - loc[:, 2])
    bend = np.linalg.norm(np.cross(meta, prox), axis=1)
    hinge = np.cross(meta, prox)
    sel = good0 & (bend > 0.25)
    h_t = unit(np.median(unit(hinge[sel]) if sel.sum() > 20 else unit(hinge), 0))
    # the thumb's own bending plane each frame (it must contain the thumb's base bone), kept within 35 deg of its usual
    Lm_ = L[(1, 2)]
    mcp_raw = cmc + Lm_ * meta_c
    rq = loc[:, [3, 4]] - mcp_raw[:, None]
    e1 = unit(np.cross(meta_c, np.broadcast_to(h_t, meta_c.shape)))
    e2 = np.cross(meta_c, e1)
    Q = np.stack([dot(rq, e1[:, None]), dot(rq, e2[:, None])], -1)          # (F,2,2): points across the base bone
    Mcov = np.einsum("fki,fkj->fij", Q, Q)
    w_, V_ = np.linalg.eigh(Mcov)
    minor = V_[:, :, 0]
    n_t = unit(minor[:, :1] * e1 + minor[:, 1:2] * e2)
    h_tb = unit(np.broadcast_to(h_t, meta_c.shape) - dot(np.broadcast_to(h_t, meta_c.shape), meta_c)[:, None] * meta_c)
    n_t = np.where((dot(n_t, h_tb) < 0)[:, None], -n_t, n_t)
    angt = np.arccos(np.clip(dot(n_t, h_tb), -1, 1))
    perpt = unit(n_t - dot(n_t, h_tb)[:, None] * h_tb)
    ht = np.where((angt > np.radians(35))[:, None], np.cos(np.radians(35)) * h_tb + np.sin(np.radians(35)) * perpt, n_t)
    vt = np.cross(ht, meta_c)
    Lm, Lp, Ld = L[(1, 2)], L[(2, 3)], L[(3, 4)]
    mcp_t = cmc + Lm * meta_c
    rr = loc[:, [3, 4]] - mcp_t[:, None]
    Ct = np.stack([dot(rr, meta_c[:, None]), dot(rr, vt[:, None])], -1)
    Wt = dot(rr, ht[:, None])
    t1g, t2g = np.meshgrid(T1_RANGE, T2_RANGE, indexing="ij"); t1g = t1g.ravel(); t2g = t2g.ravel()
    q1 = np.stack([Lp * np.cos(t1g), Lp * np.sin(t1g)], -1)
    q2 = q1 + np.stack([Ld * np.cos(t1g + t2g), Ld * np.sin(t1g + t2g)], -1)
    ttable = np.stack([q1, q2], 1)
    Fn = len(Ct); tidx = np.zeros(Fn, int); tres = np.zeros(Fn)
    for s0 in range(0, Fn, 400):
        e = ((Ct[s0:s0 + 400, None] - ttable[None]) ** 2).sum(-1).sum(-1)
        i = e.argmin(1); tidx[s0:s0 + 400] = i
        tres[s0:s0 + 400] = np.sqrt((e[np.arange(len(i)), i] + (Wt[s0:s0 + 400] ** 2).sum(-1)) / 2)
    t1 = t1g[tidx]; t2 = t2g[tidx]
    meta_err = np.degrees(np.maximum(ang - THUMB_CONE, 0))
    resid["thumb"] = tres * 1000 + np.maximum(meta_err - 10, 0) * 0.5
    # trust -> bad frames (per finger), a blurred hand (3+ fingers bad) counts as all bad
    bad = {n: (resid[n] > finger_bad_mm) | palm_bad | viol.get(n, False) for n in resid}
    bad0 = {n: bad[n].copy() for n in bad}
    many = np.sum([bad[n] for n in bad], 0) >= 3
    for n in bad:
        b = bad[n] | many
        if dilate:
            b = np.convolve(b.astype(int), np.ones(2 * dilate + 1, int), mode="same") > 0
        bad[n] = b
    # openness from the RAW points: chooses relaxed or fist for long stretches
    palm_len = np.mean([np.linalg.norm(X[:, k] - X[:, 0], axis=1) for k in (5, 9, 13, 17)], 0)
    tips = np.mean([np.linalg.norm(X[:, k] - X[:, 0], axis=1) for k in (8, 12, 16, 20)], 0)
    openness = tips / palm_len
    o_s = gauss_smooth(openness[:, None], 0.15 * fps)[:, 0]
    closed = np.clip((1.6 - o_s) / 0.6, 0, 1)
    def preset_name(a0, b0):
        return "fist" if np.median(openness[a0:b0 + 1]) < 1.3 else "relaxed"
    long_f, ease_f = int(round(long_s * fps)), int(round(ease_s * fps))
    pick = {"relaxed": 0, "fist": 0}
    for name in FINGERS:
        def pre(a0, b0, name=name):
            pick[preset_name(a0, b0)] += 1
            c = closed[a0:b0 + 1]
            R_, F_ = PRESETS["relaxed"], PRESETS["fist"]
            pl = refd[FINGERS[name][0]]; h0_ = unit(np.cross(unit(np.array([pl[0], pl[1], 0.0])), v_hat))
            return np.concatenate([np.stack([R_["a"] + (F_["a"] - R_["a"]) * c, R_["b"] + (F_["b"] - R_["b"]) * c], -1),
                                   np.broadcast_to(h0_, (len(c), 3)), np.zeros((len(c), 3))], 1)
        params[name] = gauss_smooth(fill(params[name], bad[name], pre, long_f, ease_f), smooth_sigma)
    tser = np.concatenate([np.stack([t1, t2], -1), meta_c, ht], 1)
    def pre_t(a0, b0):
        c = closed[a0:b0 + 1]
        R_, F_ = PRESETS["relaxed"], PRESETS["fist"]
        return np.concatenate([np.stack([R_["t1"] + (F_["t1"] - R_["t1"]) * c, R_["t2"] + (F_["t2"] - R_["t2"]) * c], -1),
                               np.broadcast_to(m0, (len(c), 3)), np.broadcast_to(h_t, (len(c), 3))], 1)
    tser = gauss_smooth(fill(tser, bad["thumb"], pre_t, long_f, ease_f), smooth_sigma)
    # palm rotation: bridge bad palm frames on quaternions
    q = quat_from_mat(R)
    qf = fill(q, np.convolve(palm_bad.astype(int), np.ones(2 * dilate + 1, int), mode="same") > 0,
              lambda a0, b0: None, 10 ** 9, 1)
    Rf = mat_from_quat(gauss_smooth(qf, smooth_sigma))
    # rebuild in the palm frame, then to the world
    out_loc = np.zeros_like(loc)
    for k in PALM:
        out_loc[:, k] = refd[k]
    for name, (m, p, d, t) in FINGERS.items():
        a, b = params[name][:, 0], params[name][:, 1]
        n = unit(params[name][:, 2:5]); off = params[name][:, 5:8]
        plate = refd[m]; d0 = unit(np.array([plate[0], plate[1], 0.0]))
        u = unit(d0 - dot(np.broadcast_to(d0, n.shape), n)[:, None] * n)
        v = np.cross(n, u)
        cur = plate + off
        out_loc[:, m] = cur
        pts = []
        for ang_, (j0, j1) in zip([a, a + b, a + b + DIP_OF_PIP * b], ((m, p), (p, d), (d, t))):
            cur = cur + L[(j0, j1)] * (np.cos(ang_)[:, None] * u + np.sin(ang_)[:, None] * v)
            pts.append(cur)
        out_loc[:, p], out_loc[:, d], out_loc[:, t] = pts
    t1s, t2s, mc = tser[:, 0], tser[:, 1], unit(tser[:, 2:5])
    hs = unit(tser[:, 5:8])
    ht2 = unit(hs - dot(hs, mc)[:, None] * mc)
    vt2 = np.cross(ht2, mc)
    mcp_t = cmc + Lm * mc
    ipp = mcp_t + Lp * (np.cos(t1s)[:, None] * mc + np.sin(t1s)[:, None] * vt2)
    tip = ipp + Ld * (np.cos(t1s + t2s)[:, None] * mc + np.sin(t1s + t2s)[:, None] * vt2)
    out_loc[:, 2], out_loc[:, 3], out_loc[:, 4] = mcp_t, ipp, tip
    Y = X[:, :1] + np.einsum("fij,fkj->fki", Rf, out_loc)
    rep.update({"filled_pct": {n: round(100 * bad[n].mean(), 1) for n in bad},
                "long_stretch_presets_used": pick,
                "finger_fit_leftover_mm_p50_p90": {n: [round(float(np.percentile(resid[n], 50)), 1), round(float(np.percentile(resid[n], 90)), 1)] for n in resid},
                "palm_err_mm_p50_p90": [round(float(np.percentile(palm_err, 50)), 1), round(float(np.percentile(palm_err, 90)), 1)]})
    return Y.astype(X.dtype), rep, {"bad": bad, "palm_bad": palm_bad, "openness": openness, "resid": resid, "viol": viol, "angs": angs, "bad0": bad0, "many": many, "params": params, "tser": tser, "R": R, "Rf": Rf, "ref": ref, "closed": closed, "o_s": o_s, "s": s, "L": L, "thumb_ang": np.degrees(ang), "thumb_plane_ang": np.degrees(angt), "palm_err": palm_err}

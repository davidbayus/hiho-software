"""Steady Hands: keep each hand a hand.

Fingers the cameras lost (folded backward, crossed into a knot, pointing where the hand
used to be) are rebuilt from the good frames around them, and in long blurry stretches
from how open or closed the hand reads. The palm is a rigid plate, each finger a few
numbers in the palm's frame; untrusted stretches are bridged, the hand is rebuilt with
the take's own bone lengths and anchored on the body's wrist.

A port of the reference that the planner measured on the four November takes
(SOFTWARE/MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_REVIEW/scripts/steady_ref.py, with
its unchanged helpers from steady_proto.py), plane centring left out (design note 9.4).
Design: STEADY_HANDS_DESIGN_2026-11-27.md section 9; build: STEADY_HANDS_WORK_ORDER_2026-11-27.md.

Pure numpy, no bpy. The operator (operators/cleanup.py, operators/steady_hands.py) owns
all Blender work.
"""
import numpy as np

FINGERS = {"index": (5, 6, 7, 8), "middle": (9, 10, 11, 12), "ring": (13, 14, 15, 16), "pinky": (17, 18, 19, 20)}
THUMB = (1, 2, 3, 4)
PALM = (0, 1, 5, 9, 13, 17)
DIP_OF_PIP = 2.0 / 3.0
A_RANGE = np.radians(np.arange(-30.0, 95.01, 2.5))      # bend at the knuckle (MCP); minus = bent back
B_RANGE = np.radians(np.arange(0.0, 115.01, 2.5))       # curl at the middle joint (PIP); never backward
T1_RANGE = np.radians(np.arange(-20.0, 70.01, 2.5))     # thumb MCP
T2_RANGE = np.radians(np.arange(-20.0, 90.01, 2.5))     # thumb IP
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


SPOKES = (1, 5, 9, 13, 17)

DEFAULTS = dict(
    palm_bad_mm=20.0, finger_bad_mm=10.0, back_deg=60.0, hand_bad_fingers=3,
    widen_s=2 / 60.0, long_s=0.5, ease_s=0.2, smooth_s=1 / 60.0, open_smooth_s=0.15,
    knuckle_slack_m=0.010, thumb_cone_deg=40.0, thumb_plane_deg=35.0,
    plane_limit_deg=35.0,
    carry_palm=True, wrist_limit_deg=100.0,
)


def _fill_nonfinite(A):
    """Frames with any non-finite value take the nearest earlier finite frame (later one at the start)."""
    ok = np.isfinite(A).all(axis=tuple(range(1, A.ndim)))
    if ok.all() or not ok.any():
        return A, ok
    valid = np.flatnonzero(ok)
    idx = np.clip(np.searchsorted(valid, np.arange(len(A)), side="right") - 1, 0, valid.size - 1)
    return A[valid[idx]], ok


def fit_palm(X, use, good_mm=12.0):
    rel = X[:, list(PALM)] - X[:, :1]
    R0 = raw_frames(X)
    local = np.einsum("fji,fkj->fki", R0, rel)
    ref = np.median(local[use], 0)
    w = np.array([0.0, 1, 1, 1, 1, 1])
    for _ in range(3):
        R = kabsch_pinned(ref, rel, w)
        fit = np.einsum("fij,kj->fki", R, ref)
        err = np.sqrt(((fit - rel)[:, 1:] ** 2).sum(-1).mean(-1)) * 1000
        good = (err < good_mm) & use
        if good.sum() > 50:
            ref = np.median(np.einsum("fji,fkj->fki", R, rel)[good], 0)
    # spokes at their exact bone length (the loader already holds them constant), then one last fit so that the
    # returned turn, the returned plate and the returned error all belong together
    lens = np.median(np.linalg.norm(rel[use], axis=-1), 0)
    ref = ref.copy()
    ref[1:] = unit(ref[1:]) * lens[1:, None]
    R = kabsch_pinned(ref, rel, w)
    fit = np.einsum("fij,kj->fki", R, ref)
    err = np.sqrt(((fit - rel)[:, 1:] ** 2).sum(-1).mean(-1)) * 1000
    return R, ref, err, lens


def _arc(u, v):
    """Shortest turn taking unit vectors u (3,) or (n,3) onto v (n,3). Returns (n,3,3)."""
    u = np.broadcast_to(u, v.shape)
    axis = np.cross(u, v)
    s = np.linalg.norm(axis, axis=1)
    c = np.clip(dot(u, v), -1.0, 1.0)
    flip = (s < 1e-9) & (c < 0)                                   # exactly opposite: any axis across u will do
    if flip.any():
        other = np.where((np.abs(u[:, :1]) < 0.9), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))
        axis = np.where(flip[:, None], np.cross(u, other), axis)
    k = unit(axis)
    ang = np.where(flip, np.pi, np.arctan2(s, c))
    K = np.zeros((len(v), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]
    out = np.eye(3)[None] + np.sin(ang)[:, None, None] * K + (1 - np.cos(ang))[:, None, None] * (K @ K)
    out[(s < 1e-9) & (c >= 0)] = np.eye(3)
    return out


def _bridge_palm(R, bad, forearm, carry):
    """Untrusted palm stretches: blend the trusted turn before into the trusted turn after. With carry, each end is
    first carried along with the forearm, so the hand travels with the arm through the stretch."""
    q = quat_from_mat(R)
    F = len(R)
    for a, b in gaps(bad):
        lo, hi = a - 1, b + 1
        t = np.arange(a, b + 1)
        cands = []
        for end in (lo, hi):
            if end < 0 or end >= F:
                cands.append(None)
                continue
            if carry and forearm is not None:
                cands.append(np.einsum("fij,jk->fik", _arc(forearm[end], forearm[t]), R[end]))
            else:
                cands.append(np.broadcast_to(R[end], (len(t), 3, 3)))
        if cands[0] is None and cands[1] is None:
            continue
        if cands[0] is None or cands[1] is None:
            q[t] = quat_from_mat(np.ascontiguousarray(cands[0] if cands[1] is None else cands[1]))
            continue
        qa, qb = quat_from_mat(np.ascontiguousarray(cands[0])), quat_from_mat(np.ascontiguousarray(cands[1]))
        qb = np.where((dot(qa, qb) < 0)[:, None], -qb, qb)
        u = (t - lo) / float(hi - lo)
        u = u * u * (3 - 2 * u)
        q[t] = unit(qa + (qb - qa) * u[:, None])
    for i in range(1, F):                                         # one spelling of each turn, for the smoothing
        if dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    return q


def _fill(series, bad, preset_for_gap, long_frames, ease_frames):
    """steady_proto.fill, plus: a series with no trusted frame at all takes the preset for the whole take."""
    s = series.copy()
    F = len(s)
    for a, b in gaps(bad):
        left = s[a - 1] if a > 0 else None
        right = s[b + 1] if b + 1 < F else None
        n = b - a + 1
        if left is None and right is None:
            s[:] = np.asarray(preset_for_gap(a, b))
            continue
        if left is None: left = right
        if right is None: right = left
        if n <= long_frames:
            t = (np.arange(n) + 1) / (n + 1)
            s[a:b + 1] = left + (right - left) * t[:, None]
        else:
            p = np.asarray(preset_for_gap(a, b))
            e = min(ease_frames, n // 2)
            for k in range(n):
                if k < e:
                    u = (k + 1) / (e + 1); u = u * u * (3 - 2 * u); s[a + k] = left + (p[k] - left) * u
                elif k >= n - e:
                    u = (n - k) / (e + 1); u = u * u * (3 - 2 * u); s[a + k] = right + (p[k] - right) * u
                else:
                    s[a + k] = p[k]
    return s


def _cone(n, centre, limit):
    """Keep unit vectors n within `limit` radians of `centre` (same side of it first)."""
    centre = np.broadcast_to(centre, n.shape)
    n = np.where((dot(n, centre) < 0)[:, None], -n, n)
    ang = np.arccos(np.clip(dot(n, centre), -1, 1))
    perp = unit(n - dot(n, centre)[:, None] * centre)
    return np.where((ang > limit)[:, None], np.cos(limit) * centre + np.sin(limit) * perp, n), ang


def steady_hand(X, side, fps, wrist=None, elbow=None, tracked=None, **opts):
    """X (F,21,3) metres, MediaPipe hand order, as the hiho_* empties hold it. side 'right' or 'left'.
    wrist, elbow (F,3): the body's wrist and elbow points (wrist anchors the result; elbow gives the forearm).
    tracked (F,) bool: False where the hand was not tracked (the empties hold a frozen copy there).
    Returns (Y, report, info). Y == X (and report['skipped']) when the hand cannot be steadied."""
    o = dict(DEFAULTS); o.update(opts)
    assert side in ("right", "left")
    X = np.asarray(X, dtype=np.float64)
    F = len(X)
    rep = {"side": side, "frames": F}
    Xf, finite = _fill_nonfinite(X)
    if not finite.any():
        rep["skipped"] = "never tracked"
        return X.copy(), rep, {}
    tracked = finite if tracked is None else (np.asarray(tracked, bool) & finite)
    if tracked.sum() < 5:
        rep["skipped"] = "never tracked"
        return X.copy(), rep, {}
    anchor = Xf[:, 0] if wrist is None else _fill_nonfinite(np.asarray(wrist, np.float64))[0]
    forearm = None
    if elbow is not None and wrist is not None:
        forearm = unit(anchor - _fill_nonfinite(np.asarray(elbow, np.float64))[0])
    X = Xf
    dil = max(1, int(round(o["widen_s"] * fps)))
    sig = o["smooth_s"] * fps
    long_f, ease_f = int(round(o["long_s"] * fps)), int(round(o["ease_s"] * fps))
    widen = lambda m: np.convolve(m.astype(int), np.ones(2 * dil + 1, int), mode="same") > 0

    L = {k: np.median(np.linalg.norm(X[tracked][:, k[1]] - X[tracked][:, k[0]], axis=1)) for k in
         [(c[i], c[i + 1]) for c in list(FINGERS.values()) + [THUMB] for i in range(3)]}
    R, ref, palm_err, spoke_len = fit_palm(X, tracked)
    palm_bad = (palm_err > o["palm_bad_mm"]) | ~tracked
    wrist_bend = None
    if forearm is not None:
        fwd = np.einsum("fij,j->fi", R, unit(ref[PALM.index(9)]))
        wrist_bend = np.degrees(np.arccos(np.clip(dot(forearm, fwd), -1, 1)))
        if o["wrist_limit_deg"] is not None:
            palm_bad = palm_bad | (wrist_bend > o["wrist_limit_deg"])
    rep["palm_untrusted_pct"] = round(100 * float(palm_bad.mean()), 1)
    if (~palm_bad).sum() < 5:
        rep["skipped"] = "palm never trusted"
        return X.copy(), rep, {}
    rel = X - X[:, :1]
    loc = np.einsum("fji,fkj->fki", R, rel)
    refd = dict(zip(PALM, ref))
    sl = dict(zip(PALM, spoke_len))
    s = 1.0 if side == "right" else -1.0                           # palm side of the plate, by anatomy
    v_hat = np.array([0, 0, s])
    vote = np.sign(np.median([np.median(loc[tracked][:, f[3], 2] - refd[f[0]][2]) for f in FINGERS.values()]))
    rep["palm_side_vote_agrees"] = bool(vote == s)
    params, resid, viol, usual, tilt = {}, {}, {}, {}, {}
    h_max = np.radians(o["plane_limit_deg"])
    slack = o["knuckle_slack_m"]

    def knuckle(plate, off, length):
        return unit(plate + off) * length                          # a knuckle may slide, never change its spoke length

    for name, (m, p, d, t) in FINGERS.items():
        plate = refd[m]
        d0 = unit(np.array([plate[0], plate[1], 0.0]))
        h0 = unit(np.cross(d0, v_hat))
        off = loc[:, m] - plate
        off = off * np.minimum(1.0, slack / np.maximum(np.linalg.norm(off, axis=1), 1e-9))[:, None]
        off[palm_bad] = 0
        mcp = knuckle(plate, off, sl[m])
        rr = loc[:, [p, d, t]] - mcp[:, None]
        _, sv, vt = np.linalg.svd(rr)
        n_raw = vt[:, 2]
        n_raw = np.where((dot(n_raw, h0) < 0)[:, None], -n_raw, n_raw)
        chain = [unit(loc[:, m])] + [unit(loc[:, j1] - loc[:, j0]) for j0, j1 in ((m, p), (p, d), (d, t))]
        v_bad = np.zeros(F, bool)
        for s1, s2 in zip(chain[:-1], chain[1:]):
            v_bad |= np.degrees(np.arctan2(dot(np.cross(s1, s2), h0), dot(s1, s2))) < -o["back_deg"]
        viol[name] = v_bad
        centre = h0
        usual[name] = centre
        n, ang = _cone(n_raw, centre, h_max)
        tilt[name] = np.degrees(ang)
        u = unit(d0 - dot(np.broadcast_to(d0, n.shape), n)[:, None] * n)
        v = np.cross(n, u)
        C = np.stack([dot(rr, u[:, None]), dot(rr, v[:, None])], -1)
        Wo = dot(rr, n[:, None])
        table, _, _ = chain_table(L[(m, p)], L[(p, d)], L[(d, t)], A_RANGE, B_RANGE)
        idx, res = best_on_table(C, Wo, table)
        a, b = refine(idx, (len(A_RANGE), len(B_RANGE)), A_RANGE, B_RANGE, C, table)
        params[name] = np.concatenate([np.stack([a, b], -1), n, off], 1)
        resid[name] = res * 1000

    cone_t = np.radians(o["thumb_cone_deg"])
    cmc = refd[1]
    meta = unit(loc[:, 2] - cmc)
    good0 = ~palm_bad
    m0 = unit(np.median(meta[good0], 0))
    meta_c, ang = _cone_dir(meta, m0, cone_t)
    prox = unit(loc[:, 3] - loc[:, 2])
    hinge = np.cross(meta, prox)
    sel = good0 & (np.linalg.norm(hinge, axis=1) > 0.25)
    h_t = unit(np.median(unit(hinge[sel]) if sel.sum() > 20 else unit(hinge[good0]), 0))
    Lm, Lp, Ld = L[(1, 2)], L[(2, 3)], L[(3, 4)]
    mcp_t = cmc + Lm * meta_c
    rq = loc[:, [3, 4]] - mcp_t[:, None]
    e1 = unit(np.cross(meta_c, np.broadcast_to(h_t, meta_c.shape)))
    e2 = np.cross(meta_c, e1)
    Q = np.stack([dot(rq, e1[:, None]), dot(rq, e2[:, None])], -1)
    _, V_ = np.linalg.eigh(np.einsum("fki,fkj->fij", Q, Q))
    n_t = unit(V_[:, :1, 0] * e1 + V_[:, 1:2, 0] * e2)
    h_tb = unit(np.broadcast_to(h_t, meta_c.shape) - dot(np.broadcast_to(h_t, meta_c.shape), meta_c)[:, None] * meta_c)
    n_t = np.where((dot(n_t, h_tb) < 0)[:, None], -n_t, n_t)
    angt = np.arccos(np.clip(dot(n_t, h_tb), -1, 1))
    perpt = unit(n_t - dot(n_t, h_tb)[:, None] * h_tb)
    lim_t = np.radians(o["thumb_plane_deg"])
    ht = np.where((angt > lim_t)[:, None], np.cos(lim_t) * h_tb + np.sin(lim_t) * perpt, n_t)
    vt_ = np.cross(ht, meta_c)
    Ct = np.stack([dot(rq, meta_c[:, None]), dot(rq, vt_[:, None])], -1)
    Wt = dot(rq, ht[:, None])
    t1g, t2g = np.meshgrid(T1_RANGE, T2_RANGE, indexing="ij"); t1g = t1g.ravel(); t2g = t2g.ravel()
    q1 = np.stack([Lp * np.cos(t1g), Lp * np.sin(t1g)], -1)
    q2 = q1 + np.stack([Ld * np.cos(t1g + t2g), Ld * np.sin(t1g + t2g)], -1)
    ttable = np.stack([q1, q2], 1)
    tidx = np.zeros(F, int); tres = np.zeros(F)
    for s0 in range(0, F, 400):
        e = ((Ct[s0:s0 + 400, None] - ttable[None]) ** 2).sum(-1).sum(-1)
        i = e.argmin(1); tidx[s0:s0 + 400] = i
        tres[s0:s0 + 400] = np.sqrt((e[np.arange(len(i)), i] + (Wt[s0:s0 + 400] ** 2).sum(-1)) / 2)
    t1, t2 = t1g[tidx], t2g[tidx]
    resid["thumb"] = tres * 1000 + np.maximum(np.degrees(np.maximum(ang - cone_t, 0)) - 10, 0) * 0.5

    bad0 = {n: (resid[n] > o["finger_bad_mm"]) | palm_bad | viol.get(n, False) for n in resid}
    many = np.sum([bad0[n] for n in bad0], 0) >= o["hand_bad_fingers"]
    bad = {n: widen(bad0[n] | many) for n in bad0}

    palm_len = np.mean([np.linalg.norm(rel[:, k], axis=1) for k in (5, 9, 13, 17)], 0)
    tips = np.mean([np.linalg.norm(rel[:, k], axis=1) for k in (8, 12, 16, 20)], 0)
    openness = tips / palm_len
    o_s = gauss_smooth(openness[:, None], o["open_smooth_s"] * fps)[:, 0]
    closed = np.clip((1.6 - o_s) / 0.6, 0, 1)
    PR, PF = PRESETS["relaxed"], PRESETS["fist"]
    for name in FINGERS:
        def pre(a0, b0, name=name):
            c = closed[a0:b0 + 1]
            return np.concatenate([np.stack([PR["a"] + (PF["a"] - PR["a"]) * c, PR["b"] + (PF["b"] - PR["b"]) * c], -1),
                                   np.broadcast_to(usual[name], (len(c), 3)), np.zeros((len(c), 3))], 1)
        params[name] = gauss_smooth(_fill(params[name], bad[name], pre, long_f, ease_f), sig)
    tser = np.concatenate([np.stack([t1, t2], -1), meta_c, ht], 1)
    def pre_t(a0, b0):
        c = closed[a0:b0 + 1]
        return np.concatenate([np.stack([PR["t1"] + (PF["t1"] - PR["t1"]) * c, PR["t2"] + (PF["t2"] - PR["t2"]) * c], -1),
                               np.broadcast_to(m0, (len(c), 3)), np.broadcast_to(h_t, (len(c), 3))], 1)
    tser = gauss_smooth(_fill(tser, bad["thumb"], pre_t, long_f, ease_f), sig)

    palm_fill = widen(palm_bad)
    Rf = mat_from_quat(gauss_smooth(_bridge_palm(R, palm_fill, forearm, o["carry_palm"]), sig))

    out_loc = np.zeros_like(loc)
    for k in PALM:
        out_loc[:, k] = refd[k]
    for name, (m, p, d, t) in FINGERS.items():
        a, b = params[name][:, 0], params[name][:, 1]
        n = unit(params[name][:, 2:5]); off = params[name][:, 5:8]
        plate = refd[m]; d0 = unit(np.array([plate[0], plate[1], 0.0]))
        u = unit(d0 - dot(np.broadcast_to(d0, n.shape), n)[:, None] * n)
        v = np.cross(n, u)
        cur = knuckle(plate, off, sl[m])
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
    mcp_o = cmc + Lm * mc
    ipp = mcp_o + Lp * (np.cos(t1s)[:, None] * mc + np.sin(t1s)[:, None] * vt2)
    tip = ipp + Ld * (np.cos(t1s + t2s)[:, None] * mc + np.sin(t1s + t2s)[:, None] * vt2)
    out_loc[:, 2], out_loc[:, 3], out_loc[:, 4] = mcp_o, ipp, tip
    Y = anchor[:, None] + np.einsum("fij,fkj->fki", Rf, out_loc)

    anyb = np.any([bad[n] for n in bad], 0)
    fallback = np.zeros(F, bool)
    for n in bad:
        for a0, b0 in gaps(bad[n]):
            if b0 - a0 + 1 > long_f:
                fallback[a0:b0 + 1] = True
    rep.update({"untracked_pct": round(100 * float((~tracked).mean()), 1),
                "any_finger_bridged_pct": round(100 * float(anyb.mean()), 1),
                "any_finger_fallback_pct": round(100 * float(fallback.mean()), 1),
                "bridged_pct_by_finger": {n: round(100 * float(bad[n].mean()), 1) for n in bad}})
    info = {"bad": bad, "bad0": bad0, "palm_bad": palm_bad, "palm_fill": palm_fill, "openness": openness, "o_s": o_s,
            "resid": resid, "viol": viol, "tilt": tilt, "usual": usual, "params": params, "R": R, "Rf": Rf, "ref": ref,
            "wrist_bend": wrist_bend, "fallback": fallback, "L": L, "tracked": tracked}
    return Y, rep, info


def _cone_dir(v, centre, limit):
    """Like _cone but for a direction (no flipping to the centre's side). Returns (clamped, angle)."""
    centre = np.broadcast_to(centre, v.shape)
    ang = np.arccos(np.clip(dot(v, centre), -1, 1))
    perp = unit(v - dot(v, centre)[:, None] * centre)
    return np.where((ang > limit)[:, None], np.cos(limit) * centre + np.sin(limit) * perp, v), ang


def aim_points(Y, wrist, hand_len):
    """The body-side points that follow the hand: index, pinky, thumb, and the hand-middle point that aims the hand
    bone (kept at the hand bone's own length from the wrist)."""
    mid = (Y[:, 5] + Y[:, 17]) / 2
    return {"index": Y[:, 5], "pinky": Y[:, 17], "thumb": Y[:, 2], "hand_middle": wrist + hand_len * unit(mid - wrist)}


def tracked_mask(hand_wrist, body_wrist, tol_m=0.001):
    """False where the hand was not tracked. The loader puts the hand's wrist exactly on the body's wrist on every
    tracked frame; where tracking dropped, the empties hold a frozen copy and the two drift apart."""
    d = np.linalg.norm(np.asarray(hand_wrist, np.float64) - np.asarray(body_wrist, np.float64), axis=1)
    return np.isfinite(d) & (d < tol_m)

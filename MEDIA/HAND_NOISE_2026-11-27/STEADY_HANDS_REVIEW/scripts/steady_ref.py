"""Steady Hands, REFERENCE after the Fable review (2026-11-27). Scratch evidence, NOT add-on code. Pure numpy.

Same idea as steady_proto.py (palm = rigid plate, each finger = a few numbers, untrusted stretches bridged, long
stretches follow the open/closed reading), with the review's fixes, each behind a switch so it can be measured alone:

  always on   handedness from the side's name (not a vote), every time setting in seconds, non-finite and untracked
              frames handled, a finger with no trusted frame falls back for the whole take, a hand whose palm is never
              trusted is left as recorded, the palm fit and the plate agree, palm spokes at their exact bone length.
  carry_palm  (ON)  untrusted palm stretches ride along with the forearm instead of being blended in the room.
  wrist_limit_deg (100)  a palm bent further than this from the forearm is untrusted (None = off).
  centre_planes (OFF: measured, not adopted, review section R4)  each finger's sideways limit centred on that
              finger's own usual bending plane.
  plane_limit_deg (35)  the sideways limit itself.

Helpers that did not change are imported from steady_proto.py (kept beside this file).
"""
import numpy as np

import steady_proto as P

unit, dot, gaps, gauss_smooth = P.unit, P.dot, P.gaps, P.gauss_smooth
FINGERS, THUMB, PALM = P.FINGERS, P.THUMB, P.PALM
SPOKES = (1, 5, 9, 13, 17)

DEFAULTS = dict(
    palm_bad_mm=20.0, finger_bad_mm=10.0, back_deg=60.0, hand_bad_fingers=3,
    widen_s=2 / 60.0, long_s=0.5, ease_s=0.2, smooth_s=1 / 60.0, open_smooth_s=0.15,
    knuckle_slack_m=0.010, thumb_cone_deg=40.0, thumb_plane_deg=35.0,
    plane_limit_deg=35.0, centre_planes=False, usual_plane_max_deg=30.0,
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
    R0 = P.raw_frames(X)
    local = np.einsum("fji,fkj->fki", R0, rel)
    ref = np.median(local[use], 0)
    w = np.array([0.0, 1, 1, 1, 1, 1])
    for _ in range(3):
        R = P.kabsch_pinned(ref, rel, w)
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
    R = P.kabsch_pinned(ref, rel, w)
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
    q = P.quat_from_mat(R)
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
            q[t] = P.quat_from_mat(np.ascontiguousarray(cands[0] if cands[1] is None else cands[1]))
            continue
        qa, qb = P.quat_from_mat(np.ascontiguousarray(cands[0])), P.quat_from_mat(np.ascontiguousarray(cands[1]))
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
        if o["centre_planes"]:
            bend = np.degrees(np.arccos(np.clip(dot(chain[1], chain[3]), -1, 1)))
            sel = tracked & ~palm_bad & ~v_bad & (bend > 30.0) & (sv[:, 2] / np.sqrt(3) < 0.003)
            if sel.sum() >= 30:
                centre = unit(np.median(n_raw[sel], 0))
                centre = _cone(centre[None], h0, np.radians(o["usual_plane_max_deg"]))[0][0]
        usual[name] = centre
        n, ang = _cone(n_raw, centre, h_max)
        tilt[name] = np.degrees(ang)
        u = unit(d0 - dot(np.broadcast_to(d0, n.shape), n)[:, None] * n)
        v = np.cross(n, u)
        C = np.stack([dot(rr, u[:, None]), dot(rr, v[:, None])], -1)
        Wo = dot(rr, n[:, None])
        table, _, _ = P.chain_table(L[(m, p)], L[(p, d)], L[(d, t)], P.A_RANGE, P.B_RANGE)
        idx, res = P.best_on_table(C, Wo, table)
        a, b = P.refine(idx, (len(P.A_RANGE), len(P.B_RANGE)), P.A_RANGE, P.B_RANGE, C, table)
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
    t1g, t2g = np.meshgrid(P.T1_RANGE, P.T2_RANGE, indexing="ij"); t1g = t1g.ravel(); t2g = t2g.ravel()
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
    PR, PF = P.PRESETS["relaxed"], P.PRESETS["fist"]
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
    Rf = P.mat_from_quat(gauss_smooth(_bridge_palm(R, palm_fill, forearm, o["carry_palm"]), sig))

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
        for ang_, (j0, j1) in zip([a, a + b, a + b + P.DIP_OF_PIP * b], ((m, p), (p, d), (d, t))):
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

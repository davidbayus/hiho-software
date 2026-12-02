"""How many pixels a hand and a fingertip bone cover in each camera on the tantrum take, and in the model's own
256x192 input (the tracker crops the person's box and shrinks it to 256 tall). Read-only."""
import json, re
import numpy as np
T = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23/"
txt = open(T + "2026-11-25_15-13-48_camera_calibration.toml").read()
cams = []
for blk in re.split(r"\n(?=\[cam_)", txt):
    if not blk.startswith("[cam_"): continue
    get = lambda k: np.array(eval(re.search(k + r" = (\[.*?\]),?\n", blk, re.S).group(1).replace("\n", "")), float)
    cams.append(dict(K=get("matrix"), r=get("rotation"), t=get("translation")))
def rod(v):
    th = np.linalg.norm(v); k = v / th; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * Kx + (1 - np.cos(th)) * Kx @ Kx
body = np.load(T + "output_data/rtmpose_body_3d_xyz.npy")      # (F,27,3) raw tracker order
H = {s: np.load(T + f"output_data/mediapipe_{s}_hand_3d_xyz.npy") for s in ("right", "left")}
out = {}
for i, c in enumerate(cams):
    R = rod(c["r"]); f = c["K"][0, 0]
    def proj(X):
        Y = X @ R.T + c["t"]; return f * Y[..., :2] / Y[..., 2:3], Y[..., 2]
    ub, zb = proj(body)
    person_h = np.nanmax(ub[..., 1], 1) - np.nanmin(ub[..., 1], 1)          # body box height in px, per frame
    row = {"person_box_height_px_median": round(float(np.nanmedian(person_h)), 0)}
    for s, X in H.items():
        u, z = proj(X)
        hand_len = np.linalg.norm(u[:, 12] - u[:, 0], axis=1)            # wrist -> middle tip, on screen
        tipbone = np.linalg.norm(u[:, 12] - u[:, 11], axis=1)
        scale = 256 / np.maximum(person_h * 1.25, 1)                      # box padded ~1.25 before the 256 resize
        row[s] = {"distance_m_median": round(float(np.nanmedian(z)) / 1000, 2),
                  "hand_len_px_video_median": round(float(np.nanmedian(hand_len)), 0),
                  "fingertip_bone_px_video_median": round(float(np.nanmedian(tipbone)), 1),
                  "hand_len_px_model_input_median": round(float(np.nanmedian(hand_len * scale)), 1),
                  "fingertip_bone_px_model_input_median": round(float(np.nanmedian(tipbone * scale)), 2)}
    out[f"Camera_{i}"] = row
print(json.dumps(out, indent=1))

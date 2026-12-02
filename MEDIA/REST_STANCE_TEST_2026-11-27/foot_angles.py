import sys, math, json
import numpy as np
sys.path.insert(0, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
from HIHO_MOCAP.core.loader import load_aligned_data
out = {}
for take in sys.argv[sys.argv.index("--") + 1:]:
    P = load_aligned_data(take)["positions"]
    r = {}
    for s, side in (("R", "right"), ("L", "left")):
        ankle, toe, heel, knee, hip = (P[f"{side}_{n}"] for n in ("ankle", "foot_index", "heel", "knee", "hip"))
        planted = (toe[:, 2] < np.nanpercentile(toe[:, 2], 40)) & (heel[:, 2] < np.nanpercentile(heel[:, 2], 40))
        f = toe - ankle; h = heel - ankle
        decl = np.degrees(np.arcsin(-f[:, 2] / np.linalg.norm(f, axis=1)))
        hback = np.degrees(np.arccos(-h[:, 2] / np.linalg.norm(h, axis=1)))
        r[s] = {"planted_frames": int(planted.sum()),
                "foot_down_deg_median_when_planted": round(float(np.nanmedian(decl[planted])), 1),
                "foot_down_deg_p10_p90": [round(float(np.nanpercentile(decl[planted], p)), 1) for p in (10, 90)],
                "heel_from_vertical_deg_median_when_planted": round(float(np.nanmedian(hback[planted])), 1),
                "toe_minus_heel_height_mm_median_when_planted": round(float(np.nanmedian((toe[:, 2] - heel[:, 2])[planted]) * 1000), 1)}
    out[take.split("/")[-1]] = r
print(json.dumps(out, indent=1))

import json, sys
import numpy as np
a, b = sys.argv[1], sys.argv[2]
A, B = np.load(a), np.load(b); ma, mb = json.load(open(a + ".json")), json.load(open(b + ".json"))
ka, kb = set(A.files), set(B.files)
print("COMPARE", a.split("/")[-1], "vs", b.split("/")[-1])
print("  same set of arrays:", ka == kb, "| curves", ma["meta"]["curves"], mb["meta"]["curves"])
worst = {"co": 0.0, "hl": 0.0, "hr": 0.0, "pose": 0.0}; shape_bad = 0
for k in sorted(ka & kb):
    if A[k].shape != B[k].shape:
        shape_bad += 1; continue
    d = float(np.abs(A[k] - B[k]).max()) if A[k].size else 0.0
    kind = "pose" if k.startswith("pose_") else k.rsplit("|", 1)[1]
    worst[kind] = max(worst[kind], d)
print("  arrays of different length:", shape_bad, "| largest difference: key values", worst["co"], "| left handles", worst["hl"], "| right handles", worst["hr"], "| pose shown", worst["pose"])
for f in ("action", "slot", "layers", "strips", "constraints_left", "frame_current"):
    print(f"  {f}: {ma['meta'][f]} | {mb['meta'][f]} | same: {ma['meta'][f] == mb['meta'][f]}")
print("  curve order, groups, key kinds, smoothing, extrapolation all the same:", ma["meta"]["order"] == mb["meta"]["order"])
if ma["meta"]["order"] != mb["meta"]["order"]:
    for x, y in zip(ma["meta"]["order"], mb["meta"]["order"]):
        if x != y:
            print("   first difference:", x, "|", y); break
print("  example curve:", ma["meta"]["order"][0])
print("  timings:", ma["timings"], "|", mb["timings"])

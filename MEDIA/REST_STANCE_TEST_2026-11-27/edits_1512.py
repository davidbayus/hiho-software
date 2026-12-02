"""The exact text edits of the 1.5.12 work order, as data. Used two ways: (1) the test applies them to build_rig.py
IN MEMORY (the add-on on disk is not changed), (2) the work order quotes them. Variant A = the table as approved
(A-pose roll numbers kept); variant B = same directions, rolls recomputed so each bone keeps its own axes, shoulders
left at upstream's entry."""
import json, os

SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ["shoulder", "upper_arm", "forearm", "hand", "thumb.carpal", "thumb.01", "thumb.02", "thumb.03",
         "palm.01", "f_index.01", "f_index.02", "f_index.03", "palm.02", "f_middle.01", "f_middle.02", "f_middle.03",
         "palm.03", "f_ring.01", "f_ring.02", "f_ring.03", "palm.04", "f_pinky.01", "f_pinky.02", "f_pinky.03",
         "thigh", "shin", "foot", "heel.02"]


def right_side(variant):
    J = json.load(open(os.path.join(SOFTWARE, "HIHO_MOCAP", "REST_STANCE_TABLE_2026-11-27.json")))["table"]
    out = {}
    if variant == "A":
        for b in ORDER:
            out[f"{b}.R"] = (J[f"{b}.R"][0], J[f"{b}.R"][1])
    else:
        V2 = json.load(open(os.path.join(SOFTWARE, "HIHO_MOCAP", "REST_STANCE_TABLE_PLANNER_2026-11-27.json")))["table"]
        for b in ORDER:
            if f"{b}.R" in V2:                      # the planner table leaves the shoulders out
                out[f"{b}.R"] = (V2[f"{b}.R"][0], V2[f"{b}.R"][1])
    return out


def fmt(v):
    v = float(v) + 0.0
    return f"{v:.3f}".rstrip("0").rstrip(".") if "." in f"{v:.3f}" else f"{v:.3f}"


def stance_block(variant):
    rows = []
    for name, (rot, roll) in right_side(variant).items():
        key = f'"{name}":'
        rows.append(f"    {key:<18}(({fmt(rot[0])}, {fmt(rot[1])}, {fmt(rot[2])}), {fmt(roll)}),")
    n = len(rows)
    return f'''# The HIHO stance (1.5.12): Auto-Rig Pro's articulation on HIHO's own bones.
# Arms 21° below horizontal, elbows bent 12°, knees 7°, hands flat, fingers
# gently curled. The menu calls it "A-pose" and the stored identifier stays
# "APOSE", so every machine that saved "A-pose" builds the stance by itself.
# RIGHT side only, in DEGREES: ((Euler X, Y, Z), roll). The left side is the
# exact mirror (Euler Y, Euler Z and the roll change sign). Bones not listed
# keep upstream's entry. {n} right-side bones = {2 * n} bones changed.
# How the numbers were made and proven: REST_STANCE_DESIGN_2026-11-27.md.
# Generated from the table file; do not edit by hand.
_STANCE_RIGHT_DEG: Dict[str, Tuple[Tuple[float, float, float], float]] = {{
{chr(10).join(rows)}
}}


def _stance_table() -> Dict[str, Tuple[Tuple[float, float, float], float]]:
    table = dict(_APOSE_UPSTREAM)
    for name, ((x, y, z), roll) in _STANCE_RIGHT_DEG.items():
        table[name] = (
            (math.radians(x), math.radians(y), math.radians(z)), math.radians(roll))
        table[name[:-1] + "L"] = (
            (math.radians(x), math.radians(-y), math.radians(-z)), math.radians(-roll))
    return table


_STANCE = _stance_table()

_REST_POSES = {{"APOSE": _STANCE, "TPOSE": _TPOSE}}'''


E1_OLD = '''# A-pose: the arm chain swings 45° down from the T-pose, the wrist roll goes
# to 0, everything else is identical. Verbatim from ajc27 freemocap_apose.py
# (the rest pose upstream's 2.0 GUI offers since 2026-09-24, addon PR #77).
_APOSE: Dict[str, Tuple[Tuple[float, float, float], float]] = {'''
E1_NEW = '''# Upstream's A-pose: the arm chain swings 45° down from the T-pose, the wrist
# roll goes to 0, everything else is identical. Verbatim from ajc27
# freemocap_apose.py (the rest pose upstream's 2.0 GUI offers since 2026-09-24,
# addon PR #77). Not in the menu since 1.5.12: the HIHO stance below took its
# place. Kept as the record of what 1.5.8 to 1.5.11 built, as the base the
# stance table starts from, and for diagnostics that compare against it.
_APOSE_UPSTREAM: Dict[str, Tuple[Tuple[float, float, float], float]] = {'''

E2_OLD = '''_REST_POSES = {"APOSE": _APOSE, "TPOSE": _TPOSE}'''

E3_OLD = '''    """The rest pose the preferences ask for (A-pose unless switched to T)."""'''
E3_NEW = '''    """The rest pose the preferences ask for: the A-pose (since 1.5.12 the
    HIHO stance) unless switched to T."""'''

E4_OLD = '''    return _REST_POSES.get(choice, _APOSE)'''
E4_NEW = '''    return _REST_POSES.get(choice, _STANCE)'''

E5_OLD = '''# ---- Public API -------------------------------------------------------------
'''
E5_NEW = '''def _standing_height(rest_pose, bone_lengths: Dict[str, float]) -> float:
    """Hip height that rests the lowest point of the feet on the floor.

    For each leg: how far down the thigh and the shin reach in this rest pose
    (bone length times how steeply the bone points down), plus the foot or the
    heel, whichever ends lower. The two legs are averaged, as upstream does.
    """
    def reach(bone_name: str) -> float:
        rotation, _roll = rest_pose[bone_name]
        direction = mathutils.Euler(rotation, "XYZ").to_matrix() @ mathutils.Vector((0.0, 0.0, 1.0))
        default = _ARMATURE_DEFINITION[bone_name].get("default_length", 0.05)
        return -direction.z * bone_lengths.get(bone_name, default)

    total = 0.0
    for side in ("R", "L"):
        total += reach(f"thigh.{side}") + reach(f"shin.{side}")
        total += max(reach(f"foot.{side}"), reach(f"heel.02.{side}"))
    return total / 2.0


# ---- Public API -------------------------------------------------------------
'''

E6_OLD = '''    pelvis_z = avg_ankle_proj + avg_shin + avg_thigh
'''
E6_NEW = '''    pelvis_z = avg_ankle_proj + avg_shin + avg_thigh
    # The lines above are upstream's straight-leg sum and stay as they are for
    # upstream's T-pose (1:1). Any other rest pose bends or angles the legs, so
    # its hip height comes from the table's own angles instead.
    if rest_pose is not _TPOSE:
        pelvis_z = _standing_height(rest_pose, bone_lengths)
'''

P1_OLD = '''            "A-pose (arms 45 degrees down) is what characters are modeled "
            "around and what rigging tools expect; T-pose matches "'''
P1_NEW = '''            "A-pose (arms a little down, soft elbows and knees, hands flat) "
            "is what characters are modeled around and what rigging tools "
            "expect; T-pose matches "'''
P2_OLD = '''            ('APOSE', "A-pose", "Arms 45 degrees down, fingers fanned (HIHO default)"),'''
P2_NEW = '''            ('APOSE', "A-pose", "Arms a little down with soft elbows and knees, hands flat, "
                                "fingers curled: the standard rigging stance (HIHO default)"),'''


def build_rig_edits(variant):
    return [(E1_OLD, E1_NEW), (E2_OLD, stance_block(variant)), (E3_OLD, E3_NEW), (E4_OLD, E4_NEW),
            (E5_OLD, E5_NEW), (E6_OLD, E6_NEW)]


def properties_edits():
    return [(P1_OLD, P1_NEW), (P2_OLD, P2_NEW)]


def apply(src, edits):
    for old, new in edits:
        assert src.count(old) == 1, f"edit anchor found {src.count(old)} times: {old[:60]!r}"
        src = src.replace(old, new)
    return src


if __name__ == "__main__":
    import sys
    v = sys.argv[1] if len(sys.argv) > 1 else "B"
    print(stance_block(v))

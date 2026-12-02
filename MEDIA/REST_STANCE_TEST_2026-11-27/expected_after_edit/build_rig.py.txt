"""HIHO MOCAP — build a FreeMoCap-style armature from the captured empties.

1:1 with ajc27_freemocap_blender_addon's BY_BONE path. We replicate ajc27's
full 63-bone topology (15 body + 8 leg + 40 finger) + T/A-pose orientation +
bone-length measurement so the rig matches what FreeMoCap exports.

Bone-length measurement: median of per-frame distance between the head and
tail source empties. Robust to NaN / dropped frames.

Topology + T-pose values lifted verbatim from:
- ajc27/data_models/armatures/freemocap_armature_definition.py
- ajc27/data_models/poses/freemocap_tpose.py
- ajc27/data_models/bones/bone_definitions.py (head/tail mapping)

See HAND_BONES_DESIGN.md for the full cross-reference + scope notes.
"""

import math
from typing import Dict, Optional, Tuple

import bpy
import mathutils
import numpy as np

from .loader import load_aligned_data
from .topology import BONE_HEAD_TAIL_MAP


# ---- ajc27 topology ---------------------------------------------------------
# Field order matches insertion order — parent bones must come before children
# so edit_bones.new() can resolve the parent reference at creation time.

def _finger_chain_armature(side: str) -> Dict[str, Dict]:
    """Per-side finger bone armature entries. Side is 'R' or 'L'.

    Branching pattern: hand → {thumb.carpal, palm.01, palm.02, palm.03, palm.04}
    each anchored at hand's head (not tail), then 3 distal phalanges connected
    in sequence. Verbatim from ajc27 freemocap_armature_definition.py.
    """
    return {
        f"thumb.carpal.{side}": {"parent": f"hand.{side}",       "connected": False, "parent_position": "head"},
        f"thumb.01.{side}":     {"parent": f"thumb.carpal.{side}","connected": True,  "parent_position": "tail"},
        f"thumb.02.{side}":     {"parent": f"thumb.01.{side}",   "connected": True,  "parent_position": "tail"},
        f"thumb.03.{side}":     {"parent": f"thumb.02.{side}",   "connected": True,  "parent_position": "tail"},
        f"palm.01.{side}":      {"parent": f"hand.{side}",       "connected": False, "parent_position": "head"},
        f"f_index.01.{side}":   {"parent": f"palm.01.{side}",    "connected": True,  "parent_position": "tail"},
        f"f_index.02.{side}":   {"parent": f"f_index.01.{side}", "connected": True,  "parent_position": "tail"},
        f"f_index.03.{side}":   {"parent": f"f_index.02.{side}", "connected": True,  "parent_position": "tail"},
        f"palm.02.{side}":      {"parent": f"hand.{side}",       "connected": False, "parent_position": "head"},
        f"f_middle.01.{side}":  {"parent": f"palm.02.{side}",    "connected": True,  "parent_position": "tail"},
        f"f_middle.02.{side}":  {"parent": f"f_middle.01.{side}","connected": True,  "parent_position": "tail"},
        f"f_middle.03.{side}":  {"parent": f"f_middle.02.{side}","connected": True,  "parent_position": "tail"},
        f"palm.03.{side}":      {"parent": f"hand.{side}",       "connected": False, "parent_position": "head"},
        f"f_ring.01.{side}":    {"parent": f"palm.03.{side}",    "connected": True,  "parent_position": "tail"},
        f"f_ring.02.{side}":    {"parent": f"f_ring.01.{side}",  "connected": True,  "parent_position": "tail"},
        f"f_ring.03.{side}":    {"parent": f"f_ring.02.{side}",  "connected": True,  "parent_position": "tail"},
        f"palm.04.{side}":      {"parent": f"hand.{side}",       "connected": False, "parent_position": "head"},
        f"f_pinky.01.{side}":   {"parent": f"palm.04.{side}",    "connected": True,  "parent_position": "tail"},
        f"f_pinky.02.{side}":   {"parent": f"f_pinky.01.{side}", "connected": True,  "parent_position": "tail"},
        f"f_pinky.03.{side}":   {"parent": f"f_pinky.02.{side}", "connected": True,  "parent_position": "tail"},
    }


_ARMATURE_DEFINITION: Dict[str, Dict] = {
    "pelvis":      {"parent": None,         "connected": False, "parent_position": "head", "default_length": 0.05},
    "pelvis.R":    {"parent": "pelvis",     "connected": False, "parent_position": "head"},
    "pelvis.L":    {"parent": "pelvis",     "connected": False, "parent_position": "head"},
    "spine":       {"parent": "pelvis",     "connected": False, "parent_position": "head"},
    "spine.001":   {"parent": "spine",      "connected": True,  "parent_position": "tail"},
    "neck":        {"parent": "spine.001",  "connected": True,  "parent_position": "tail"},
    "face":        {"parent": "neck",       "connected": True,  "parent_position": "tail", "default_length": 0.1},
    "shoulder.R":  {"parent": "spine.001",  "connected": True,  "parent_position": "tail"},
    "shoulder.L":  {"parent": "spine.001",  "connected": True,  "parent_position": "tail"},
    "upper_arm.R": {"parent": "shoulder.R", "connected": True,  "parent_position": "tail"},
    "upper_arm.L": {"parent": "shoulder.L", "connected": True,  "parent_position": "tail"},
    "forearm.R":   {"parent": "upper_arm.R","connected": True,  "parent_position": "tail"},
    "forearm.L":   {"parent": "upper_arm.L","connected": True,  "parent_position": "tail"},
    "hand.R":      {"parent": "forearm.R",  "connected": True,  "parent_position": "tail"},
    "hand.L":      {"parent": "forearm.L",  "connected": True,  "parent_position": "tail"},
    **_finger_chain_armature("R"),
    **_finger_chain_armature("L"),
    "thigh.R":     {"parent": "pelvis.R",   "connected": True,  "parent_position": "tail"},
    "thigh.L":     {"parent": "pelvis.L",   "connected": True,  "parent_position": "tail"},
    "shin.R":      {"parent": "thigh.R",    "connected": True,  "parent_position": "tail"},
    "shin.L":      {"parent": "thigh.L",    "connected": True,  "parent_position": "tail"},
    "foot.R":      {"parent": "shin.R",     "connected": True,  "parent_position": "tail"},
    "foot.L":      {"parent": "shin.L",     "connected": True,  "parent_position": "tail"},
    "heel.02.R":   {"parent": "shin.R",     "connected": True,  "parent_position": "tail"},
    "heel.02.L":   {"parent": "shin.L",     "connected": True,  "parent_position": "tail"},
}


# Bone head/tail mapping lives in core/topology.py — shared with
# enforce_rigid_bodies so both paths see the same definitions.
_BONE_TO_EMPTIES = BONE_HEAD_TAIL_MAP


def _finger_chain_pose(side: str, arm_y_deg: float = 90) -> Dict[str, Tuple[Tuple[float, float, float], float]]:
    """Per-side finger rest rotations. Side is 'R' or 'L'.

    All finger bones rotate around Y to align with the arm direction (90° in
    the T-pose, 135° in the A-pose). Palm bones add a small Z offset so the
    fingers fan out naturally; thumb bones add a 45° Z rotation for thumb
    opposition. Verbatim from ajc27 freemocap_tpose.py / freemocap_apose.py.
    """
    y = math.radians(-arm_y_deg if side == "R" else arm_y_deg)
    z_sign = 1 if side == "R" else -1
    thumb_z = math.radians(45 * z_sign)
    palm1_z = math.radians(17 * z_sign)
    palm2_z = math.radians(5.5 * z_sign)
    palm3_z = math.radians(-7.3 * z_sign)
    palm4_z = math.radians(-19 * z_sign)
    return {
        f"thumb.carpal.{side}": ((0, y, thumb_z), 0.0),
        f"thumb.01.{side}":     ((0, y, thumb_z), 0.0),
        f"thumb.02.{side}":     ((0, y, thumb_z), 0.0),
        f"thumb.03.{side}":     ((0, y, thumb_z), 0.0),
        f"palm.01.{side}":      ((0, y, palm1_z), 0.0),
        f"f_index.01.{side}":   ((0, y, 0), 0.0),
        f"f_index.02.{side}":   ((0, y, 0), 0.0),
        f"f_index.03.{side}":   ((0, y, 0), 0.0),
        f"palm.02.{side}":      ((0, y, palm2_z), 0.0),
        f"f_middle.01.{side}":  ((0, y, 0), 0.0),
        f"f_middle.02.{side}":  ((0, y, 0), 0.0),
        f"f_middle.03.{side}":  ((0, y, 0), 0.0),
        f"palm.03.{side}":      ((0, y, palm3_z), 0.0),
        f"f_ring.01.{side}":    ((0, y, 0), 0.0),
        f"f_ring.02.{side}":    ((0, y, 0), 0.0),
        f"f_ring.03.{side}":    ((0, y, 0), 0.0),
        f"palm.04.{side}":      ((0, y, palm4_z), 0.0),
        f"f_pinky.01.{side}":   ((0, y, 0), 0.0),
        f"f_pinky.02.{side}":   ((0, y, 0), 0.0),
        f"f_pinky.03.{side}":   ((0, y, 0), 0.0),
    }


# T-pose rotation (Euler XYZ radians) + roll per bone. Verbatim from ajc27.
_TPOSE: Dict[str, Tuple[Tuple[float, float, float], float]] = {
    "pelvis":      ((math.radians(-90), 0, 0), 0.0),
    "pelvis.R":    ((0, math.radians(-90), 0), 0.0),
    "pelvis.L":    ((0, math.radians(90), 0), 0.0),
    "spine":       ((0, 0, 0), 0.0),
    "spine.001":   ((0, 0, 0), 0.0),
    "neck":        ((0, 0, 0), 0.0),
    "face":        ((math.radians(110), 0, 0), 0.0),
    "shoulder.R":  ((0, math.radians(-90), 0), 0.0),
    "shoulder.L":  ((0, math.radians(90), 0), 0.0),
    "upper_arm.R": ((0, math.radians(-90), 0), math.radians(-90)),
    "upper_arm.L": ((0, math.radians(90), 0), math.radians(90)),
    "forearm.R":   ((0, math.radians(-90), math.radians(1)), math.radians(-90)),
    "forearm.L":   ((0, math.radians(90), math.radians(-1)), math.radians(90)),
    "hand.R":      ((0, math.radians(-90), 0), math.radians(-90)),
    "hand.L":      ((0, math.radians(90), 0), math.radians(90)),
    **_finger_chain_pose("R"),
    **_finger_chain_pose("L"),
    "thigh.R":     ((math.radians(1), math.radians(180), 0), 0.0),
    "thigh.L":     ((math.radians(1), math.radians(180), 0), 0.0),
    "shin.R":      ((math.radians(-1), math.radians(180), 0), 0.0),
    "shin.L":      ((math.radians(-1), math.radians(180), 0), 0.0),
    "foot.R":      ((math.radians(113), 0, 0), 0.0),
    "foot.L":      ((math.radians(113), 0, 0), 0.0),
    "heel.02.R":   ((math.radians(195), 0, 0), 0.0),
    "heel.02.L":   ((math.radians(195), 0, 0), 0.0),
}


# Upstream's A-pose: the arm chain swings 45° down from the T-pose, the wrist
# roll goes to 0, everything else is identical. Verbatim from ajc27
# freemocap_apose.py (the rest pose upstream's 2.0 GUI offers since 2026-09-24,
# addon PR #77). Not in the menu since 1.5.12: the HIHO stance below took its
# place. Kept as the record of what 1.5.8 to 1.5.11 built, as the base the
# stance table starts from, and for diagnostics that compare against it.
_APOSE_UPSTREAM: Dict[str, Tuple[Tuple[float, float, float], float]] = {
    **_TPOSE,
    "upper_arm.R": ((0, math.radians(-135), 0), math.radians(-135)),
    "upper_arm.L": ((0, math.radians(135), 0), math.radians(135)),
    "forearm.R":   ((0, math.radians(-135), math.radians(1)), math.radians(-135)),
    "forearm.L":   ((0, math.radians(135), math.radians(-1)), math.radians(135)),
    "hand.R":      ((0, math.radians(-135), 0), 0.0),
    "hand.L":      ((0, math.radians(135), 0), 0.0),
    **_finger_chain_pose("R", 135),
    **_finger_chain_pose("L", 135),
}

# The HIHO stance (1.5.12): Auto-Rig Pro's articulation on HIHO's own bones.
# Arms 21° below horizontal, elbows bent 12°, knees 7°, hands flat, fingers
# gently curled. The menu calls it "A-pose" and the stored identifier stays
# "APOSE", so every machine that saved "A-pose" builds the stance by itself.
# RIGHT side only, in DEGREES: ((Euler X, Y, Z), roll). The left side is the
# exact mirror (Euler Y, Euler Z and the roll change sign). Bones not listed
# keep upstream's entry. 27 right-side bones = 54 bones changed.
# How the numbers were made and proven: REST_STANCE_DESIGN_2026-11-27.md.
# Generated from the table file; do not edit by hand.
_STANCE_RIGHT_DEG: Dict[str, Tuple[Tuple[float, float, float], float]] = {
    "upper_arm.R":    ((-8.981, -111.419, 3.357), -110.16),
    "forearm.R":      ((7.827, -111.032, -1.987), -112.235),
    "hand.R":         ((19.944, -89.621, -20.258), -90.034),
    "thumb.carpal.R": ((87.505, -91.198, -39.62), -0.134),
    "thumb.01.R":     ((-24.597, -110.873, 54.58), -34.021),
    "thumb.02.R":     ((-61.675, -114.773, 65.773), -16.389),
    "thumb.03.R":     ((97.193, -69.456, -96.93), -3.558),
    "palm.01.R":      ((22.278, -87.15, -8.04), 3.454),
    "f_index.01.R":   ((16.805, -94.483, -13.935), -4.406),
    "f_index.02.R":   ((13.368, -100.366, -8.588), -10.555),
    "f_index.03.R":   ((0.274, -106.177, -0.134), -16.197),
    "palm.02.R":      ((16.142, -83.882, -15.331), 6.205),
    "f_middle.01.R":  ((8.858, -97.978, -6.312), -8.07),
    "f_middle.02.R":  ((-2.519, -100.138, 1.631), -10.049),
    "f_middle.03.R":  ((-0.643, -107.102, 0.3), -17.048),
    "palm.03.R":      ((34.322, -88.246, -44.085), 1.252),
    "f_ring.01.R":    ((-24.556, -95.382, 19.661), -4.699),
    "f_ring.02.R":    ((-3.575, -101.908, 2.137), -11.734),
    "f_ring.03.R":    ((7.878, -108.592, -3.42), -19.227),
    "palm.04.R":      ((-14.304, -93.638, -6.716), -2.484),
    "f_pinky.01.R":   ((-9.353, -101.507, 5.701), -11.002),
    "f_pinky.02.R":   ((-3.883, -106.794, 1.843), -16.454),
    "f_pinky.03.R":   ((-2.34, -115.02, 0.708), -24.633),
    "thigh.R":        ((3.478, -169.985, -0.393), 10.426),
    "shin.R":         ((-3.559, -171.353, 0.345), 8.326),
    "foot.R":         ((106.213, 0, 0), 0),
    "heel.02.R":      ((-140, 0, 0), 0),
}


def _stance_table() -> Dict[str, Tuple[Tuple[float, float, float], float]]:
    table = dict(_APOSE_UPSTREAM)
    for name, ((x, y, z), roll) in _STANCE_RIGHT_DEG.items():
        table[name] = (
            (math.radians(x), math.radians(y), math.radians(z)), math.radians(roll))
        table[name[:-1] + "L"] = (
            (math.radians(x), math.radians(-y), math.radians(-z)), math.radians(-roll))
    return table


_STANCE = _stance_table()

_REST_POSES = {"APOSE": _STANCE, "TPOSE": _TPOSE}


def rest_pose_table() -> Dict[str, Tuple[Tuple[float, float, float], float]]:
    """The rest pose the preferences ask for: the A-pose (since 1.5.12 the
    HIHO stance) unless switched to T."""
    choice = "APOSE"
    try:
        addon_id = __package__.rsplit(".", 1)[0]
        choice = bpy.context.preferences.addons[addon_id].preferences.rest_pose
    except (KeyError, AttributeError):
        pass
    return _REST_POSES.get(choice, _STANCE)


def _standing_height(rest_pose, bone_lengths: Dict[str, float]) -> float:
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

def measure_bone_lengths(recording_folder: str) -> Dict[str, float]:
    """Median bone length (meters) per bone.

    Reads the unified positions dict from load_aligned_data — already aligned,
    fix_hand_data'd, and (since enforce_rigid_bodies is wired in) clamped to
    per-bone medians. After enforce, every frame's length equals the median
    so this is technically redundant for the post-enforce pass — but it's
    still the function build_freemocap_armature uses to set rest-pose bone
    lengths.
    """
    data = load_aligned_data(recording_folder)
    positions = data["positions"]

    lengths: Dict[str, float] = {}
    for bone, (head_name, tail_name) in _BONE_TO_EMPTIES.items():
        head_traj = positions.get(head_name)
        tail_traj = positions.get(tail_name)
        if head_traj is None or tail_traj is None:
            continue
        dists = np.linalg.norm(head_traj - tail_traj, axis=1)
        valid = dists[~np.isnan(dists)]
        if len(valid) > 0:
            lengths[bone] = float(np.median(valid))
    return lengths


def build_freemocap_armature(
    recording_folder: str,
    rig_name: str,
    parent_object: Optional[bpy.types.Object] = None,
) -> bpy.types.Object:
    """Build a freemocap-style armature at world origin, in the rest pose the
    preferences name (A-pose by default, T-pose optional).

    Bone lengths measured from the recording. Returns the rig object.
    If parent_object is given, the rig is parented to it (typically the
    HIHO_MOCAP_Skelly empty so the rig + mocap empties move as a unit).
    """
    bone_lengths = measure_bone_lengths(recording_folder)
    rest_pose = rest_pose_table()

    # Pelvis sits at standing height = avg foot projection + avg shin + avg thigh,
    # using a 23° foot-declination assumption (ajc27 convention).
    avg_ankle_proj = math.sin(math.radians(23)) * (
        bone_lengths.get("foot.R", 0.2) + bone_lengths.get("foot.L", 0.2)
    ) / 2.0
    avg_shin = (bone_lengths.get("shin.R", 0.4) + bone_lengths.get("shin.L", 0.4)) / 2.0
    avg_thigh = (bone_lengths.get("thigh.R", 0.4) + bone_lengths.get("thigh.L", 0.4)) / 2.0
    pelvis_z = avg_ankle_proj + avg_shin + avg_thigh
    # The lines above are upstream's straight-leg sum and stay as they are for
    # upstream's T-pose (1:1). Any other rest pose bends or angles the legs, so
    # its hip height comes from the table's own angles instead.
    if rest_pose is not _TPOSE:
        pelvis_z = _standing_height(rest_pose, bone_lengths)

    bpy.ops.object.armature_add(enter_editmode=False, align="WORLD", location=(0, 0, 0))
    rig = bpy.context.active_object
    rig.name = rig_name
    rig.data.name = f"{rig_name}_data"

    bpy.ops.object.mode_set(mode="EDIT")

    # Remove the default bone Blender creates with armature_add.
    for default in list(rig.data.edit_bones):
        rig.data.edit_bones.remove(default)

    for bone_name, info in _ARMATURE_DEFINITION.items():
        edit_bone = rig.data.edit_bones.new(bone_name)

        if bone_name == "pelvis":
            edit_bone.head = mathutils.Vector((0.0, 0.0, pelvis_z))
        else:
            parent_eb = rig.data.edit_bones[info["parent"]]
            edit_bone.head = (
                parent_eb.head if info["parent_position"] == "head" else parent_eb.tail
            )

        length = bone_lengths.get(bone_name, info.get("default_length", 0.05))
        bone_vector = mathutils.Vector((0.0, 0.0, length))
        rotation, roll = rest_pose[bone_name]
        rot_matrix = mathutils.Euler(rotation, "XYZ").to_matrix()
        edit_bone.tail = edit_bone.head + rot_matrix @ bone_vector
        edit_bone.roll = roll

        if info["parent"] is not None:
            edit_bone.parent = rig.data.edit_bones[info["parent"]]
            edit_bone.use_connect = info["connected"]

    bpy.ops.object.mode_set(mode="OBJECT")

    if parent_object is not None:
        rig.parent = parent_object

    return rig

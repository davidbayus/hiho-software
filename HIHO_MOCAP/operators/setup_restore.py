"""Fill a new file's blank Cameras + Calibration boxes from the remembered setup.

Runs on every file load (load_post) and once shortly after the add-on registers.
A .blend that already has its own setup keeps it: Cameras fills only when blank;
the calibration group fills only when all four of its boxes are blank, so a file
never gets a mix of its own calibration and the remembered one.
Design: REMEMBER_SETUP_DESIGN_2026-11-19.md + its work order.
"""
import os

import bpy

from . import STATE
from .calibration import _take_from_toml_name
from ..core import setup_memory

# At a Finder start both the startup file's load_post and the register timer
# fire; the second pass would replace the first pass's status message.
_loaded_since_register = False


def _calibration_blank(s) -> bool:
    return not (s.calibration_toml_path or s.calibration_take_path
                or s.calibration_verdict or s.groundplane_status)


def _fill_calibration(s, calib: dict) -> None:
    take = calib["take"]
    s.calibration_toml_path = calib["toml"]
    if take and os.path.isdir(os.path.expanduser(take)):
        s.calibration_take_path = take
    s.groundplane_status = calib["floor"]
    s.groundplane_badge_take = os.path.basename(os.path.normpath(take)) if take else ""
    if calib["verdict"]:
        s.calibration_verdict = calib["verdict"]
        s.calibration_quality_px = calib["px"]
        s.calibration_badge_take = _take_from_toml_name(calib["toml"])


def fill_blank_scenes() -> None:
    data = setup_memory.load()
    csv = setup_memory.remembered_cameras(data)
    calib = setup_memory.remembered_calibration(data)
    toml_found = bool(calib) and os.path.isfile(os.path.expanduser(calib["toml"]))
    cameras_filled = toml_missing = False

    for scene in bpy.data.scenes:
        s = getattr(scene, "hiho_mocap", None)
        if s is None:
            continue
        if csv and not s.camera_ids.strip():
            s.camera_ids = csv
            cameras_filled = True
        if calib and _calibration_blank(s):
            if toml_found:
                _fill_calibration(s, calib)
            else:
                toml_missing = True

    # The status line is shared with running jobs: never talk over one.
    if STATE["capture"] is not None or STATE["processor"] is not None:
        return
    if setup_memory.last_load_was_broken():
        STATE["status_text"] = ("The remembered setup file could not be read, "
                                "so nothing was filled in.")
    elif cameras_filled and csv != STATE.get("ring_seen_csv", ""):
        STATE["status_text"] = (f"Cameras {csv} remembered from last time. "
                                "Open Show Cameras to check them.")
    elif toml_missing:
        STATE["status_text"] = ("The remembered calibration file was not found. "
                                "Calibrate again (step 2).")


@bpy.app.handlers.persistent
def _on_load_post(*_args) -> None:
    global _loaded_since_register
    _loaded_since_register = True
    try:
        fill_blank_scenes()
    except Exception as exc:
        print(f"HIHO MOCAP: setup restore skipped: {exc!r}")


def _fill_after_register():
    if _loaded_since_register:
        return None
    try:
        fill_blank_scenes()
    except Exception as exc:
        print(f"HIHO MOCAP: setup restore skipped: {exc!r}")
    return None


def register_handlers() -> None:
    global _loaded_since_register
    _loaded_since_register = False
    if _on_load_post not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(_on_load_post)
    # bpy.data can be restricted during register and no file may be loaded yet,
    # so the first fill waits a moment.
    bpy.app.timers.register(_fill_after_register, first_interval=0.2)


def unregister_handlers() -> None:
    if _on_load_post in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_on_load_post)
    if bpy.app.timers.is_registered(_fill_after_register):
        bpy.app.timers.unregister(_fill_after_register)

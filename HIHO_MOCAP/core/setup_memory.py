"""HIHO MOCAP: remember the setup per computer (REMEMBER_SETUP_DESIGN_2026-11-19).

The last ring (Cameras box) and the last solved calibration live in
~/.hiho_mocap/current_setup.json, next to camera_rotations.json, so Blender 5.2
and 5.3 share them. A new file fills its blank boxes from here.

No bpy imports: testable standalone. Nothing here ever raises.
"""
import json
import os
import re
import tempfile
from datetime import datetime
from pathlib import Path

ENV_VAR = "HIHO_SETUP_MEMORY_FILE"
CAMERAS_RE = re.compile(r"^\d+(,\d+)*$")
QUALITY_KEYS = ("quality_verdict", "quality_px")

_last_load_broken = False


def memory_path() -> Path:
    """The memory file. The env var keeps tests off the real file."""
    override = os.environ.get(ENV_VAR, "")
    if override:
        return Path(override)
    return Path.home() / ".hiho_mocap" / "current_setup.json"


def _read() -> tuple:
    """(data, broken). Missing file = ({}, False)."""
    path = memory_path()
    if not path.exists():
        return {}, False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}, True
    if not isinstance(data, dict):
        return {}, True
    return data, False


def load() -> dict:
    global _last_load_broken
    try:
        data, _last_load_broken = _read()
    except Exception:
        data, _last_load_broken = {}, True
    return data


def last_load_was_broken() -> bool:
    return _last_load_broken


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _norm(p: str) -> str:
    return os.path.normpath(os.path.expanduser(p))


def _same_path(a: str, b) -> bool:
    if not isinstance(b, str) or not a or not b:
        return False
    return _norm(a) == _norm(b)


def _write(data: dict) -> bool:
    """Atomic write (temp file + os.replace). Two Blenders can share the file;
    last writer wins. A broken file is set aside as .broken, never deleted."""
    path = memory_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and _read()[1]:
            os.replace(path, path.with_name(path.name + ".broken"))
        fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".current_setup_")
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
        os.replace(tmp, path)
        return True
    except (OSError, ValueError, TypeError):
        return False


def _merge(updates: dict, drop=()) -> bool:
    try:
        data = _read()[0]
        for key in drop:
            data.pop(key, None)
        data.update(updates)
        return _write(data)
    except Exception:
        return False


def save_cameras(csv: str) -> bool:
    if not isinstance(csv, str) or not CAMERAS_RE.match(csv):
        return False
    return _merge({"cameras": csv, "cameras_saved": _now()})


def save_calibration(toml: str, take: str, floor_status: str) -> bool:
    """A fresh solve has no quality yet, so the old verdict is cleared."""
    if not toml:
        return False
    return _merge({"calibration_toml": str(toml), "calibration_take": str(take or ""),
                   "floor_status": str(floor_status or ""), "calibration_saved": _now()},
                  drop=QUALITY_KEYS)


def save_quality(toml: str, verdict: str, px: float) -> bool:
    """Only for the remembered calibration: a badge must never describe a
    different calibration than the one it sits next to."""
    try:
        if not _same_path(toml, _read()[0].get("calibration_toml")):
            return False
        return _merge({"quality_verdict": str(verdict), "quality_px": float(px)})
    except Exception:
        return False


def clear_quality(toml: str) -> bool:
    try:
        if not _same_path(toml, _read()[0].get("calibration_toml")):
            return False
        return _merge({}, drop=QUALITY_KEYS)
    except Exception:
        return False


def remembered_cameras(data: dict) -> str:
    csv = data.get("cameras") if isinstance(data, dict) else None
    return csv if isinstance(csv, str) and CAMERAS_RE.match(csv) else ""


def remembered_calibration(data: dict):
    """{toml, take, floor, verdict, px} or None. Bad types = the group is ignored;
    a bad quality pair drops only the quality."""
    if not isinstance(data, dict):
        return None
    toml, take, floor = (data.get(k) for k in ("calibration_toml", "calibration_take",
                                                "floor_status"))
    if not isinstance(toml, str) or not toml:
        return None
    if not isinstance(take, str) or not isinstance(floor, str):
        return None
    verdict, px = data.get("quality_verdict"), data.get("quality_px")
    if not (isinstance(verdict, str) and verdict and isinstance(px, (int, float))
            and not isinstance(px, bool)):
        verdict, px = "", -1.0
    return {"toml": toml, "take": take, "floor": floor, "verdict": verdict, "px": float(px)}

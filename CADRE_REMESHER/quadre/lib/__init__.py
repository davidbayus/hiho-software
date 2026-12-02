"""
QUADRE — Native library wrapper for QuadWild-BiMDF.

This is the low-level interface to the pre-compiled QuadWild libraries.
Based on QRemeshify by ksami (GPL-3.0), which wraps QuadWild-BiMDF.
"""

import platform
from ctypes import *
from os import path
from .data import Parameters, QRParameters, create_string, create_default_QRParameters

flow_config_files = {
    "SIMPLE": "config/main_config/flow_virtual_simple.json",
    "HALF": "config/main_config/flow_virtual_half.json",
}

satsuma_config_files = {
    "DEFAULT": "config/satsuma/default.json",
    "MST": "config/satsuma/approx-mst.json",
    "ROUND2EVEN": "config/satsuma/approx-round2even.json",
    "SYMMDC": "config/satsuma/approx-symmdc.json",
    "EDGETHRU": "config/satsuma/edgethru.json",
    "LEMON": "config/satsuma/lemon.json",
    "NODETHRU": "config/satsuma/nodethru.json",
}


class QuadreException(Exception):
    pass


def native_dir(folder: str) -> str:
    """A spelling of an existing folder that the engine's C code can open.

    The engine reads file paths as plain bytes. On Windows that fails for a
    folder with accented or non-Latin letters in it (a user name), so there
    the folder is swapped for Windows' own short plain spelling of it where
    one exists. Everywhere else, and whenever that is not possible, the
    folder comes back unchanged.
    """
    if platform.system() != "Windows" or folder.isascii():
        return folder
    try:
        import ctypes
        buffer = ctypes.create_unicode_buffer(32768)
        length = ctypes.windll.kernel32.GetShortPathNameW(folder, buffer, len(buffer))
        if 0 < length < len(buffer) and buffer.value.isascii():
            return buffer.value
    except Exception:
        pass
    return folder


class EngineLoadError(QuadreException):
    """The native engine libraries could not be loaded at all.

    Callers show str(error) to the student verbatim — the message must be
    a complete plain-English sentence, not a code detail.
    """
    pass


class Quadwild():
    def __init__(self, mesh_path: str) -> None:
        if mesh_path is None or len(mesh_path) == 0:
            raise QuadreException("mesh_path is empty")

        system = platform.system()
        if system == "Windows":
            quadwild_lib_filename = 'lib_quadwild.dll'
            quadpatches_lib_filename = 'lib_quadpatches.dll'
        elif system == "Darwin":
            quadwild_lib_filename = 'liblib_quadwild.dylib'
            quadpatches_lib_filename = 'liblib_quadpatches.dylib'
        else:
            quadwild_lib_filename = 'liblib_quadwild.so'
            quadpatches_lib_filename = 'liblib_quadpatches.so'

        quadwild_lib_path = path.join(path.dirname(path.abspath(__file__)), quadwild_lib_filename)
        quadpatches_lib_path = path.join(path.dirname(path.abspath(__file__)), quadpatches_lib_filename)

        if not path.exists(quadwild_lib_path) or not path.exists(quadpatches_lib_path):
            raise EngineLoadError(
                "QUADRE's engine isn't included for this computer's operating "
                "system yet — sorry! Use Blender's built-in Remesh → Quad for now"
            )

        try:
            self.quadwild = cdll.LoadLibrary(quadwild_lib_path)
            self.quadpatches = cdll.LoadLibrary(quadpatches_lib_path)
        except OSError as e:
            if system == "Darwin":
                raise EngineLoadError(
                    "QUADRE's engine was blocked by macOS — follow the 30-second "
                    "fix in the Mac Setup Guide (QUADRE_SETUP_MAC.md), then "
                    "restart Blender"
                ) from e
            raise EngineLoadError(
                "QUADRE's engine could not start — try reinstalling QUADRE "
                "from the zip, then restart Blender"
            ) from e

        self.quadwild.remeshAndField2.argtypes = [POINTER(Parameters), c_char_p, c_char_p, c_char_p]
        self.quadwild.remeshAndField2.restype = None

        self.quadwild.trace2.argtypes = [c_char_p]
        self.quadwild.trace2.restype = c_bool

        self.quadpatches.quadPatches.argtypes = [c_char_p, POINTER(QRParameters), c_float, c_int, c_bool]
        self.quadpatches.quadPatches.restype = c_int

        self.mesh_path = mesh_path
        self.mesh_path_without_ext, _ = path.splitext(mesh_path)
        self.sharp_path = f'{self.mesh_path_without_ext}_rem.sharp'
        self.field_path = f'{self.mesh_path_without_ext}_rem.rosy'
        self.remeshed_path = f'{self.mesh_path_without_ext}_rem.obj'
        self.traced_path = f'{self.mesh_path_without_ext}_rem_p0.obj'
        self.output_path = f'{self.mesh_path_without_ext}_rem_p0_0_quadrangulation.obj'
        self.output_smoothed_path = f'{self.mesh_path_without_ext}_rem_p0_0_quadrangulation_smooth.obj'

    def remeshAndField(self, remesh: bool, enableSharp: bool, sharpAngle: float) -> None:
        params = Parameters(
            remesh=remesh,
            sharpAngle=sharpAngle if enableSharp else -1,
            hasFeature=enableSharp,
            hasField=False,
            alpha=0.01,
            scaleFact=1,
        )
        mesh_filename_c = create_string(self.mesh_path)
        sharp_filename_c = create_string(self.sharp_path)
        field_filename_c = create_string(self.field_path)
        try:
            self.quadwild.remeshAndField2(byref(params), mesh_filename_c, sharp_filename_c, field_filename_c)
        except Exception as e:
            raise QuadreException("remeshAndField failed") from e

    def trace(self) -> bool:
        remeshed_path_without_ext, _ = path.splitext(self.remeshed_path)
        filename_prefix_c = create_string(remeshed_path_without_ext)
        try:
            return self.quadwild.trace2(filename_prefix_c)
        except Exception as e:
            raise QuadreException("trace failed") from e

    def quadrangulate(self, params: QRParameters, scaleFact: float,
                      fixedChartClusters: int, enableSmoothing: bool) -> int:
        mesh_path_c = self.traced_path.encode()
        try:
            return self.quadpatches.quadPatches(
                mesh_path_c, byref(params), scaleFact,
                fixedChartClusters, enableSmoothing
            )
        except Exception as e:
            raise QuadreException("quadrangulate failed") from e

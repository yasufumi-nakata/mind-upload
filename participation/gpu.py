"""OpenCL GPU implementation of the synthetic NeuroCore participant task."""

import ctypes as ct
from ctypes.util import find_library
from functools import lru_cache
import sys

from .tasks import CASES, FIRST_SEEDS, valid_seed


class GPUUnavailable(RuntimeError):
    """The requested GPU backend could not execute the task."""


_UINT = ct.c_uint32
_INT = ct.c_int32
_ULONG = ct.c_uint64
_SIZE = ct.c_size_t
_PTR = ct.c_void_p
_P = ct.POINTER
_GPU = 1 << 2
# Like tasks._neurocore: the base formula repeats every 1,224 cases, and each later cycle
# adds one window per participant.
_CYCLE = 1224
_KERNEL = b"""
__kernel void classify(int index, __global int *counts) {
    int p = get_global_id(0);
    int seed = index % 1224, cycle = index / 1224;
    int group = (5*p + seed) % 24;
    int windows = 16 + cycle + (p + seed) % 9, accepted = 0, correct = 0;
    int bias = (7*p + 3*seed) % 9 - 4;
    for (int w = 0; w < windows; ++w) {
        int truth = (p + w + seed/4) % 2;
        int amplitude = (2*truth - 1) * (1 + (p + 3*w + seed) % 4);
        int score = 0;
        for (int t = 0; t < 32; ++t) {
            int basis = t%4 < 2 ? 1 : -1;
            int noise = (19*p + 7*w + 13*t + seed*(t%5 + 1)) % 17 - 8;
            int sample = (amplitude + bias)*basis + noise;
            score += sample*basis;
        }
        if (abs(score) > 16) {
            ++accepted;
            correct += (score > 0) == truth;
        }
    }
    counts[4*p] = group < 9 ? 0 : (group < 15 ? 1 : 2);
    counts[4*p+1] = windows;
    counts[4*p+2] = accepted;
    counts[4*p+3] = correct;
}
"""


def _check(code, operation):
    if code:
        raise GPUUnavailable(f"{operation} (OpenCL {code})")


@lru_cache(maxsize=1)
def _opencl():
    # OpenCL 1.2 C API. Load the platform's installed ICD, never a working-directory DLL.
    try:
        if sys.platform == "win32":
            lib = ct.WinDLL("OpenCL.dll", winmode=0x800)  # LOAD_LIBRARY_SEARCH_SYSTEM32
        else:
            name = find_library("OpenCL")
            if not name:
                raise GPUUnavailable("OpenCL runtime unavailable")
            lib = ct.CDLL(name)
        functions = {
            "clGetPlatformIDs": (_INT, _UINT, _P(_PTR), _P(_UINT)),
            "clGetDeviceIDs": (_INT, _PTR, _ULONG, _UINT, _P(_PTR), _P(_UINT)),
            "clGetDeviceInfo": (_INT, _PTR, _UINT, _SIZE, _PTR, _P(_SIZE)),
            "clCreateContext": (_PTR, _PTR, _UINT, _P(_PTR), _PTR, _PTR, _P(_INT)),
            "clCreateCommandQueue": (_PTR, _PTR, _PTR, _ULONG, _P(_INT)),
            "clCreateProgramWithSource": (_PTR, _PTR, _UINT, _P(ct.c_char_p), _P(_SIZE), _P(_INT)),
            "clBuildProgram": (_INT, _PTR, _UINT, _P(_PTR), ct.c_char_p, _PTR, _PTR),
            "clCreateKernel": (_PTR, _PTR, ct.c_char_p, _P(_INT)),
            "clCreateBuffer": (_PTR, _PTR, _ULONG, _SIZE, _PTR, _P(_INT)),
            "clSetKernelArg": (_INT, _PTR, _UINT, _SIZE, _PTR),
            "clEnqueueNDRangeKernel": (_INT, _PTR, _PTR, _UINT, _P(_SIZE), _P(_SIZE), _P(_SIZE), _UINT, _PTR, _PTR),
            "clEnqueueReadBuffer": (_INT, _PTR, _PTR, _UINT, _SIZE, _SIZE, _PTR, _UINT, _PTR, _PTR),
        }
        for suffix in ("Context", "CommandQueue", "Program", "Kernel", "MemObject"):
            functions["clRelease" + suffix] = (_INT, _PTR)
        for name, (result, *args) in functions.items():
            function = getattr(lib, name)
            function.restype, function.argtypes = result, args
        return lib
    except (OSError, AttributeError) as error:
        raise GPUUnavailable("OpenCL 1.2 runtime unavailable") from error


def _first_gpu(lib):
    platforms_count = _UINT()
    _check(lib.clGetPlatformIDs(0, None, ct.byref(platforms_count)), "clGetPlatformIDs")
    if platforms_count.value:
        platforms = (_PTR * platforms_count.value)()
        _check(lib.clGetPlatformIDs(len(platforms), platforms, None), "clGetPlatformIDs")
        for platform in platforms:
            device = _PTR()
            status = lib.clGetDeviceIDs(platform, _GPU, 1, ct.byref(device), None)
            if status == 0:
                return device
            if status != -1:  # CL_DEVICE_NOT_FOUND means try the next platform.
                _check(status, "clGetDeviceIDs")
    raise GPUUnavailable("No OpenCL GPU device available")


def gpu_name():
    """Return the name of the GPU selected for this opt-in backend."""
    lib = _opencl()
    device = _first_gpu(lib)
    size = _SIZE()
    _check(lib.clGetDeviceInfo(device, 0x102B, 0, None, ct.byref(size)), "CL_DEVICE_NAME")
    name = ct.create_string_buffer(size.value)
    _check(lib.clGetDeviceInfo(device, 0x102B, len(name), name, None), "CL_DEVICE_NAME")
    return name.value.decode("utf-8", errors="replace")


def solve_gpu(seed: int) -> dict:
    """Calculate the fixed integer EEG task on a GPU and pool its 24 participant rows."""
    if not valid_seed("neurocore", seed):
        raise ValueError("seed is outside the catalogue range for neurocore")
    return _classify(FIRST_SEEDS["neurocore"] + seed)


def _classify(index: int) -> dict:
    """Run one case of the NeuroCore space on the first OpenCL GPU."""
    if type(index) is not int or not 0 <= index < CASES["neurocore"]:
        raise ValueError("case is outside the NeuroCore cases")
    lib = _opencl()
    device = _first_gpu(lib)
    status = _INT()
    resources = []

    def acquire(kind, creator, *args):
        pointer = creator(*args, ct.byref(status))
        _check(status.value, creator.__name__)
        resources.append((getattr(lib, "clRelease" + kind), pointer))
        return _PTR(pointer)

    try:
        context = acquire("Context", lib.clCreateContext, None, 1, ct.byref(device), None, None)
        queue = acquire("CommandQueue", lib.clCreateCommandQueue, context, device, 0)
        source = ct.c_char_p(_KERNEL)
        program = acquire("Program", lib.clCreateProgramWithSource, context, 1, ct.byref(source), None)
        _check(lib.clBuildProgram(program, 1, ct.byref(device), None, None, None), "clBuildProgram")
        kernel = acquire("Kernel", lib.clCreateKernel, program, b"classify")
        rows = (_INT * (24 * 4))()
        output = acquire("MemObject", lib.clCreateBuffer, context, 2, ct.sizeof(rows), None)
        value = _INT(index)
        _check(lib.clSetKernelArg(kernel, 0, ct.sizeof(value), ct.byref(value)), "clSetKernelArg")
        _check(lib.clSetKernelArg(kernel, 1, ct.sizeof(output), ct.byref(output)), "clSetKernelArg")
        size = _SIZE(24)
        _check(lib.clEnqueueNDRangeKernel(queue, kernel, 1, None, ct.byref(size), None, 0, None, None), "GPU dispatch")
        _check(lib.clEnqueueReadBuffer(queue, output, 1, 0, ct.sizeof(rows), rows, 0, None, None), "GPU readback")
    finally:
        for release, pointer in reversed(resources):
            release(pointer)

    totals = {"train_overlap": [0] * 4, "validation_only": [0] * 4, "unseen": [0] * 4}
    names = tuple(totals)
    cycle = index // _CYCLE
    for i in range(0, len(rows), 4):
        group, windows, accepted, correct = rows[i:i + 4]
        if group not in (0, 1, 2) or not 0 <= correct <= accepted <= windows <= 24 + cycle or windows < 16 + cycle:
            raise GPUUnavailable("Invalid OpenCL result")
        bucket = totals[names[group]]
        for column, count in enumerate((1, windows, accepted, correct)):
            bucket[column] += count
    return totals

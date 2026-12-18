"""Enumerate the DXGI adapters in DirectML device_id order."""
import ctypes as c
import platform
import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class Adapter:
    index: int
    name: str
    vram: int


class Description(c.Structure):
    _fields_ = [
        ("name", c.c_wchar * 128), ("vendor", c.c_uint), ("device", c.c_uint),
        ("subsystem", c.c_uint), ("revision", c.c_uint),
        ("vram", c.c_size_t), ("system", c.c_size_t), ("shared", c.c_size_t),
        ("luid", c.c_uint32 * 2),
    ]


def cpu_name():
    try:
        import winreg
        key = r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as handle:
            return winreg.QueryValueEx(handle, "ProcessorNameString")[0].strip()
    except (ImportError, OSError):
        return platform.processor() or platform.machine() or "CPU"


def adapters():
    if platform.system() != "Windows":
        return []
    ptr = c.c_void_p

    def method(obj, index, *args):
        address = c.cast(obj, c.POINTER(c.POINTER(ptr))).contents[index]
        return c.WINFUNCTYPE(c.c_long, ptr, *args)(address)

    factory = ptr()
    iid = uuid.UUID("7b7166ec-21c7-44ae-b21a-c9ae321ae369").bytes_le
    if c.windll.dxgi.CreateDXGIFactory(iid, c.byref(factory)) != 0 or not factory:
        return []
    result = []
    try:
        for index in range(64):
            adapter = ptr()
            if method(factory, 7, c.c_uint, ptr)(factory, index, c.byref(adapter)) != 0:
                break
            try:
                desc = Description()
                if method(adapter, 8, ptr)(adapter, c.byref(desc)) == 0 and desc.vendor != 0x1414:
                    result.append(Adapter(index, desc.name, desc.vram))
            finally:
                method(adapter, 2)(adapter)
    finally:
        method(factory, 2)(factory)
    return sorted(result, key=lambda a: -a.vram)

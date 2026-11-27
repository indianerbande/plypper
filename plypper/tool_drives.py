"""Read-only storage device queries for CA-Clipper Tools."""

from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys
from uuid import UUID


SEM_FAILCRITICALERRORS = 0x0001
CM_GET_DEVICE_INTERFACE_LIST_PRESENT = 0
CR_BUFFER_SMALL = 0x1A
GUID_DEVINTERFACE_DISK = UUID("53f56307-b6bf-11d0-94f2-00a0c91efb8b")
GUID_DEVINTERFACE_FLOPPY = UUID("53f56311-b6bf-11d0-94f2-00a0c91efb8b")
IOCTL_DISK_GET_DRIVE_GEOMETRY = 0x00070000
IOCTL_DISK_IS_WRITABLE = 0x00070024
IOCTL_DISK_GET_MEDIA_TYPES = 0x00070C00
IOCTL_STORAGE_GET_MEDIA_TYPES = 0x002D0C00
OPEN_EXISTING = 3
FILE_SHARE_READ_WRITE = 3
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

# Windows MEDIA_TYPE values mapped to (Clipper drive class, FAT media byte).
FLOPPY_MEDIA = {
    1: (2, 0xF9),  # 5.25 in, 1.2 MB
    2: (4, 0xF0),  # 3.5 in, 1.44 MB
    3: (0, 0xF0),  # 3.5 in, 2.88 MB
    5: (3, 0xF9),  # 3.5 in, 720 KB
    6: (1, 0xFD),  # 5.25 in, 360 KB
    7: (1, 0xFF),  # 5.25 in, 320 KB
    9: (1, 0xFC),  # 5.25 in, 180 KB
    10: (1, 0xFE),  # 5.25 in, 160 KB
}


class DiskGeometry(ctypes.Structure):
    _fields_ = [
        ("cylinders", ctypes.c_int64),
        ("media_type", ctypes.c_uint32),
        ("tracks_per_cylinder", ctypes.c_uint32),
        ("sectors_per_track", ctypes.c_uint32),
        ("bytes_per_sector", ctypes.c_uint32),
    ]


@contextmanager
def disk_errors_as_return_values():
    if os.name != "nt":
        yield
        return
    kernel = ctypes.windll.kernel32
    mode = kernel.GetThreadErrorMode()
    changed = kernel.SetThreadErrorMode(mode | SEM_FAILCRITICALERRORS, None)
    try:
        yield
    finally:
        if changed:
            kernel.SetThreadErrorMode(mode, None)


def volume_control(drive, command, output=None):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.restype = wintypes.HANDLE
    with disk_errors_as_return_values():
        handle = kernel.CreateFileW(
            ctypes.c_wchar_p("\\\\.\\" + drive), 0, FILE_SHARE_READ_WRITE, None, OPEN_EXISTING, 0, None,
        )
        if handle == INVALID_HANDLE_VALUE:
            return 0, ctypes.get_last_error()
        handle = wintypes.HANDLE(handle)
        try:
            size = wintypes.DWORD()
            success = kernel.DeviceIoControl(
                handle, command, None, 0, output, ctypes.sizeof(output) if output is not None else 0,
                ctypes.byref(size), None,
            )
            return (size.value, 0) if success else (0, ctypes.get_last_error())
        finally:
            kernel.CloseHandle(handle)


def floppy_formats(drive):
    geometries = (DiskGeometry * 32)()
    for command in (IOCTL_STORAGE_GET_MEDIA_TYPES, IOCTL_DISK_GET_MEDIA_TYPES):
        size, error = volume_control(drive, command, geometries)
        if not error:
            return tuple(entry.media_type for entry in geometries[:size // ctypes.sizeof(DiskGeometry)])
    return ()


def inserted_floppy(drive):
    geometry = (DiskGeometry * 1)()
    size, error = volume_control(drive, IOCTL_DISK_GET_DRIVE_GEOMETRY, geometry)
    if size >= ctypes.sizeof(DiskGeometry):
        return geometry[0].media_type, 0
    return 0, error


def windows_device_count(interface):
    cfg = ctypes.windll.cfgmgr32
    guid = (ctypes.c_ubyte * 16).from_buffer_copy(interface.bytes_le)
    flags = CM_GET_DEVICE_INTERFACE_LIST_PRESENT
    for _ in range(3):
        size = wintypes.ULONG()
        if cfg.CM_Get_Device_Interface_List_SizeW(ctypes.byref(size), guid, None, flags) or not size.value:
            return 0
        names = ctypes.create_unicode_buffer(size.value)
        status = cfg.CM_Get_Device_Interface_ListW(guid, None, names, size.value, flags)
        if status == 0:
            return len({name.casefold() for name in names[:size.value].split("\0") if name})
        if status != CR_BUFFER_SMALL:
            break
    return 0


def physical_disks(*, floppy=False):
    if os.name == "nt":
        return windows_device_count(GUID_DEVINTERFACE_FLOPPY if floppy else GUID_DEVINTERFACE_DISK)
    if sys.platform.startswith("linux"):
        devices = Path("/sys/block")
        if floppy:
            return sum(path.is_block_device() for path in Path("/dev").glob("fd[0-9]"))
        count = 0
        for path in devices.glob("*"):
            if not (path / "device").exists() or path.name.startswith(("fd", "sr")):
                continue
            count += 1
        return count
    if sys.platform == "darwin" and not floppy:
        try:
            result = subprocess.run(
                ["/usr/sbin/diskutil", "list", "-plist", "physical"],
                capture_output=True, check=True, timeout=5,
            )
            return len(plistlib.loads(result.stdout).get("WholeDisks", ()))
        except (OSError, subprocess.SubprocessError, plistlib.InvalidFileException):
            return 0
    return 0

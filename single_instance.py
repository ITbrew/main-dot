"""Keep one companion per data folder; later launches request its chat window."""
import ctypes
import hashlib
import uuid
from pathlib import Path
from ctypes import wintypes

_handle=None

def acquire_or_request(folder):
    global _handle
    folder=Path(folder)
    name='Local\\MainDot-'+hashlib.sha256(str(folder.resolve()).lower().encode()).hexdigest()[:24]
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateMutexW.argtypes=[ctypes.c_void_p,wintypes.BOOL,wintypes.LPCWSTR]
    kernel.CreateMutexW.restype=wintypes.HANDLE
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    handle=kernel.CreateMutexW(None,False,name)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error()==183:
        kernel.CloseHandle(handle)
        (folder/'open-chat.request').write_text(uuid.uuid4().hex,encoding='ascii')
        return False
    _handle=handle
    return True


def release():
    """Release ownership before a deliberate companion restart."""
    global _handle
    if _handle is not None:
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.CloseHandle.argtypes=[wintypes.HANDLE]
        kernel.CloseHandle(_handle)
        _handle=None

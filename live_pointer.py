"""Capture only the latest mouse-down coordinate; never intercept input."""
import ctypes
from ctypes import wintypes as wt
import threading

class PressPoint:
    def __init__(self):
        self.point=None
        self.owner_pid=None
        self.thread_id=None
        self.thread=threading.Thread(target=self.run,daemon=True)
        self.thread.start()

    def run(self):
        u=ctypes.WinDLL('user32',use_last_error=True)
        k=ctypes.WinDLL('kernel32',use_last_error=True)
        callback_type=ctypes.WINFUNCTYPE(ctypes.c_ssize_t,ctypes.c_int,wt.WPARAM,wt.LPARAM)
        u.SetWindowsHookExW.argtypes=[ctypes.c_int,callback_type,wt.HINSTANCE,wt.DWORD]
        u.SetWindowsHookExW.restype=wt.HANDLE
        u.CallNextHookEx.argtypes=[wt.HANDLE,ctypes.c_int,wt.WPARAM,wt.LPARAM]
        u.CallNextHookEx.restype=ctypes.c_ssize_t
        u.UnhookWindowsHookEx.argtypes=[wt.HANDLE]
        u.WindowFromPoint.argtypes=[wt.POINT]
        u.WindowFromPoint.restype=wt.HWND
        u.GetWindowThreadProcessId.argtypes=[wt.HWND,ctypes.POINTER(wt.DWORD)]
        @callback_type
        def callback(code,message,data):
            if code>=0 and message==0x201:
                p=ctypes.cast(data,ctypes.POINTER(wt.POINT)).contents
                pid=wt.DWORD()
                handle=u.WindowFromPoint(p)
                u.GetWindowThreadProcessId(handle,ctypes.byref(pid))
                self.owner_pid=pid.value or None
                self.point=(p.x,p.y)
            return u.CallNextHookEx(None,code,message,data)
        self.thread_id=k.GetCurrentThreadId()
        handle=u.SetWindowsHookExW(14,callback,None,0)
        if not handle:
            return
        try:
            msg=wt.MSG()
            while u.GetMessageW(ctypes.byref(msg),None,0,0)>0:
                u.TranslateMessage(ctypes.byref(msg))
                u.DispatchMessageW(ctypes.byref(msg))
        finally:
            u.UnhookWindowsHookEx(handle)

    def close(self):
        if self.thread_id:
            ctypes.windll.user32.PostThreadMessageW(self.thread_id,0x12,0,0)

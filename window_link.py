"""Window-following support for the companion, selected by its user's pointer."""
import ctypes
import ntpath
from ctypes import wintypes as wt

u = ctypes.WinDLL('user32', use_last_error=True)
u.GetAncestor.argtypes = [wt.HWND, wt.UINT]
u.GetAncestor.restype = wt.HWND
u.WindowFromPoint.argtypes = [wt.POINT]
u.WindowFromPoint.restype = wt.HWND
u.GetCursorPos.argtypes = [ctypes.POINTER(wt.POINT)]
u.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
u.IsWindow.argtypes = [wt.HWND]
u.IsWindowVisible.argtypes = [wt.HWND]
u.IsIconic.argtypes = [wt.HWND]
u.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
u.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int,
                           ctypes.c_int, ctypes.c_int, wt.UINT]
u.MonitorFromWindow.argtypes = [wt.HWND, wt.DWORD]
u.MonitorFromWindow.restype = wt.HANDLE

class MonitorInfo(ctypes.Structure):
    _fields_ = [('cbSize', wt.DWORD), ('rcMonitor', wt.RECT),
                ('rcWork', wt.RECT), ('dwFlags', wt.DWORD)]

u.GetMonitorInfoW.argtypes = [wt.HANDLE, ctypes.POINTER(MonitorInfo)]
k = ctypes.WinDLL('kernel32', use_last_error=True)
k.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k.OpenProcess.restype = wt.HANDLE
k.QueryFullProcessImageNameW.argtypes = [wt.HANDLE, wt.DWORD, wt.LPWSTR, ctypes.POINTER(wt.DWORD)]
k.CloseHandle.argtypes = [wt.HANDLE]
ENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
last_selection = {}
u.EnumWindows.argtypes = [ENUMPROC, wt.LPARAM]
u.EnumChildWindows.argtypes = [wt.HWND, ENUMPROC, wt.LPARAM]

def pet_process(pid):
    process = k.OpenProcess(0x1000,False,pid)
    if not process:
        return False
    try:
        path = ctypes.create_unicode_buffer(32768)
        size = wt.DWORD(len(path))
        if not k.QueryFullProcessImageNameW(process,0,path,ctypes.byref(size)):
            return False
        name = path.value.lower()
        return (ntpath.basename(name) in ('codex.exe','chatgpt.exe') or
                '\\openai.codex_' in name or '\\openai.chatgpt_' in name)
    finally:
        k.CloseHandle(process)

def select_pet_candidate(point, candidates):
    x,y = point
    eligible = []
    for handle,rect in candidates:
        left,top,right,bottom = rect
        width,height = right-left,bottom-top
        if left <= x < right and top <= y < bottom and 24 <= width <= 800 and 24 <= height <= 900:
            eligible.append((width*height,handle))
    return min(eligible)[1] if eligible else None

def root_window(handle):
    return int(u.GetAncestor(handle, 2) or handle)

def under_pointer():
    global last_selection
    point = wt.POINT()
    if not u.GetCursorPos(ctypes.byref(point)):
        raise OSError('Pointer position unavailable')
    # WindowFromPoint can skip click-through pet overlays and return the desktop.
    # Inspect visible window bounds, including compact children of large overlays.
    # This runs only when the user explicitly presses Attach to pet.
    candidates=[]
    last_selection={'pointer':[point.x,point.y],'windows_at_pointer':[]}
    known_processes={}
    seen=set()
    @ENUMPROC
    def collect(handle,param):
        if handle in seen:
            return True
        seen.add(handle)
        if visible(handle):
            pid=identity(handle)
            if pid not in known_processes:
                known_processes[pid]=pet_process(pid)
            rect=rectangle(handle)
            if rect and rect[0] <= point.x < rect[2] and rect[1] <= point.y < rect[3]:
                last_selection['windows_at_pointer'].append({
                    'handle':int(handle),'pid':pid,'rect':list(rect),
                    'recognized_pet_app':known_processes[pid]})
            if known_processes[pid]:
                if rect:
                    candidates.append((int(handle),rect))
                u.EnumChildWindows(handle,collect,0)
        return True
    u.EnumWindows(collect,0)
    selected=select_pet_candidate((point.x,point.y),candidates)
    last_selection['selected']=selected
    if selected:
        return selected
    if any(item['recognized_pet_app'] for item in last_selection['windows_at_pointer']):
        raise ValueError('Following unavailable: Dot is inside a large app overlay, not a movable pet window.')
    raise ValueError('No compact pet window found here. Hover over Dot’s face and retry.')

def identity(handle):
    pid = wt.DWORD()
    u.GetWindowThreadProcessId(handle, ctypes.byref(pid))
    return pid.value

def rectangle(handle):
    rect = wt.RECT()
    if not u.IsWindow(handle) or not u.GetWindowRect(handle, ctypes.byref(rect)):
        return None
    return rect.left, rect.top, rect.right, rect.bottom

def available(handle, pid):
    return bool(u.IsWindow(handle) and identity(handle) == pid)

def visible(handle):
    return bool(u.IsWindowVisible(handle) and not u.IsIconic(handle))

def work_area(handle):
    info = MonitorInfo()
    info.cbSize = ctypes.sizeof(info)
    if not u.GetMonitorInfoW(u.MonitorFromWindow(handle, 2), ctypes.byref(info)):
        raise OSError('Monitor unavailable')
    r = info.rcWork
    return r.left, r.top, r.right, r.bottom

def fit_position(x, y, width, height, area):
    left, top, right, bottom = area
    return max(left, min(x, right-width)), max(top, min(y, bottom-height))

def move_companion(handle, x, y):
    # Only called with the companion's own window handle. Never moves the pet.
    u.SetWindowPos(handle, None, int(x), int(y), 0, 0, 0x0015)


def pet_anchor(rect):
    # The activity stack can expand upwards; the pet's lower edge stays put.
    return (rect[0]+rect[2])//2, rect[3]


def activity_bounds(handle):
    """Conservative bounds of the selected pet and nearby same-app activity windows."""
    pet = rectangle(handle)
    if not pet:
        return None
    pid = identity(handle)
    boxes = [pet]
    callback_type = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    @callback_type
    def collect(candidate, param):
        if candidate == handle or not visible(candidate) or identity(candidate) != pid:
            return True
        r = rectangle(candidate)
        if r:
            w, h = r[2]-r[0], r[3]-r[1]
            center = (r[0]+r[2])//2
            anchor_x, anchor_y = pet_anchor(pet)
            if 30 <= w <= 650 and 15 <= h <= 650 and abs(center-anchor_x) < 220 and (
                    anchor_y-900 < r[3] <= anchor_y+80):
                boxes.append(r)
        return True
    u.EnumWindows.argtypes = [callback_type, wt.LPARAM]
    u.EnumWindows(collect, 0)
    # Leave a full tray-width lane even when the current stack is collapsed.
    cx, bottom = pet_anchor(pet)
    return (min(min(r[0] for r in boxes),cx-185),
            min(r[1] for r in boxes),
            max(max(r[2] for r in boxes),cx+185),
            max(r[3] for r in boxes))


def dialogue_position(preferred, size, area, occupied):
    """Keep the preferred height, with left/right lanes clear of pet activity."""
    width,height = size
    x,y = fit_position(*preferred,width,height,area)
    if not occupied:
        return x,y
    left,top,right,bottom = occupied
    if x+width+10 <= left or x >= right+10 or y+height+10 <= top or y >= bottom+10:
        return x,y
    # Evaluate every clear lane before choosing. A fixed left/right priority
    # could send the chat across the pet when a small vertical move sufficed.
    candidates = []
    if left-width-12 >= area[0]:
        candidates.append((left-width-12,y))
    if right+width+12 <= area[2]:
        candidates.append((right+12,y))
    if bottom+height+12 <= area[3]:
        candidates.append((x,bottom+12))
    if top-height-12 >= area[1]:
        candidates.append((x,top-height-12))
    if candidates:
        return min(candidates,key=lambda p: (p[0]-x)**2+(p[1]-y)**2)
    return x,y  # No non-overlapping rectangle fits on this monitor.


def drag_pointer():
    point=wt.POINT()
    if not u.GetCursorPos(ctypes.byref(point)):
        return (0,0),False
    return (point.x,point.y),bool(u.GetAsyncKeyState(1)&0x8000)


def pointer_work_area(point, full_display=False):
    u.MonitorFromPoint.argtypes=[wt.POINT,wt.DWORD]
    u.MonitorFromPoint.restype=wt.HANDLE
    handle=u.MonitorFromPoint(wt.POINT(*point),2)
    info=MonitorInfo()
    info.cbSize=ctypes.sizeof(info)
    if u.GetMonitorInfoW(handle,ctypes.byref(info)):
        r=info.rcMonitor if full_display else info.rcWork
        return (r.left,r.top,r.right,r.bottom)


def enable_per_monitor_dpi():
    """Use physical pixels for both Tk and Win32 positioning across displays."""
    try:
        u.SetProcessDpiAwarenessContext.argtypes=[wt.HANDLE]
        u.SetProcessDpiAwarenessContext.restype=wt.BOOL
        return bool(u.SetProcessDpiAwarenessContext(wt.HANDLE(-4)))
    except AttributeError:
        return False


def decorative_window(handle):
    """Make only our noninteractive decoration windows ignore mouse/focus."""
    import os
    if identity(handle)!=os.getpid():
        raise ValueError('Decoration styles may only be applied to our own windows')
    get_style=u.GetWindowLongPtrW
    set_style=u.SetWindowLongPtrW
    get_style.argtypes=[wt.HWND,ctypes.c_int]
    get_style.restype=ctypes.c_ssize_t
    set_style.argtypes=[wt.HWND,ctypes.c_int,ctypes.c_ssize_t]
    set_style.restype=ctypes.c_ssize_t
    style=get_style(handle,-20)
    set_style(handle,-20,style|0x08000000|0x20|0x80000)
    if not style&0x80000:
        u.SetLayeredWindowAttributes.argtypes=[wt.HWND,wt.DWORD,ctypes.c_ubyte,wt.DWORD]
        u.SetLayeredWindowAttributes(handle,0,255,2)

"""Use native pixels for both windows, keeping the saved position in system DPI units."""
import ctypes as c
from ctypes.wintypes import POINT, RECT

u=c.windll.user32
u.MonitorFromPoint.restype=c.c_void_p
u.SetThreadDpiAwarenessContext.restype=c.c_void_p

class Info(c.Structure):
    _fields_=[('size',c.c_ulong),('monitor',RECT),('work',RECT),('flags',c.c_ulong)]

def monitor(x,y):
    return c.c_void_p(u.MonitorFromPoint(POINT(x,y),2))

def info(handle):
    data=Info()
    data.size=c.sizeof(data)
    if not u.GetMonitorInfoW(handle,c.byref(data)):raise c.WinError()
    return data

def area(x,y):
    return info(monitor(x,y)).work

def density(handle):
    dx,dy=c.c_uint(),c.c_uint()
    if c.windll.shcore.GetDpiForMonitor(handle,0,c.byref(dx),c.byref(dy))!=0:
        return u.GetDpiForSystem()/96
    return dx.value/96

def position(x,y,*,restore=False):
    # The same monitor can have different origins in the two coordinate spaces.
    if not restore:handle=monitor(x,y)
    previous=u.SetThreadDpiAwarenessContext(c.c_void_p(-2))
    try:
        if restore:handle=monitor(x,y)
        logical=info(handle).monitor
    finally:
        u.SetThreadDpiAwarenessContext(c.c_void_p(previous))
    native=info(handle).monitor
    ratio=density(handle)*96/u.GetDpiForSystem()
    src,dst,factor=(logical,native,ratio) if restore else (native,logical,1/ratio)
    return [dst.left+round((x-src.left)*factor),dst.top+round((y-src.top)*factor)]

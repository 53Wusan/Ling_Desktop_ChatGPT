"""Sample only the test pet rectangle over a solid backdrop, once per compositor refresh."""
import ctypes as c, time
from ctypes.wintypes import RECT
from PIL import Image
from pathlib import Path
import subprocess,sys,tkinter as tk

u=c.windll.user32
g=c.windll.gdi32
u.SetProcessDPIAware()
def check():
    root=tk.Tk()
    root.overrideredirect(True)
    root.geometry('200x200+470+150')
    root.config(bg='#73c5a4')
    root.attributes('-topmost',True)
    root.update()
    p=subprocess.Popen([sys.executable,'ling.pyw','--preview','--flicker'])
    dc=u.GetDC(0)
    mem=g.CreateCompatibleDC(dc)
    bmp=g.CreateCompatibleBitmap(dc,144,144)
    old=g.SelectObject(mem,bmp)
    buf=c.create_string_buffer(144*144*4)
    start=time.perf_counter()
    errors=0; seen=0; peak=0; distinct=set()
    try:
        while p.poll() is None and time.perf_counter()-start<12:
            root.update()
            c.windll.dwmapi.DwmFlush()
            g.BitBlt(mem,0,0,144,144,dc,500,180,0x40cc0020)
            g.SelectObject(mem,old)
            g.GetBitmapBits(bmp,len(buf),buf)
            g.SelectObject(mem,bmp)
            im=Image.frombytes('RGB',(144,144),buf.raw,'raw','BGRX')
            if im.getpixel((72,60))==(115,197,164):continue
            seen+=1
            distinct.add(hash(im.tobytes()))
            n=sum(im.convert('L').histogram()[:12])
            peak=max(n,peak)
            if n>100:
                errors+=1
        print('samples',seen,'distinct',len(distinct),'black',errors,'peak black pixels',peak)
        assert p.wait(timeout=3)==0 and seen>50 and len(distinct)>=6 and not errors
    finally:
        root.destroy()
        g.SelectObject(mem,old);g.DeleteObject(bmp);g.DeleteDC(mem);u.ReleaseDC(0,dc)
if __name__=='__main__':check()


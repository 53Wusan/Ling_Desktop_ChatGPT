"""Autumn Post cel timing, and Windows per-pixel alpha for the floating pet."""
import ctypes as c
from ctypes.wintypes import POINT, SIZE
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw
import struct

sheets={i:Image.open(Path(__file__).with_name(name+'.png'))
        for i,name in enumerate(('autumn','winter','spring','summer','daily-knit','home'),5)}

@lru_cache(64)
def rounded(w,h,r,color):
    # Area coverage keeps the outermost transparent pixels click-through.
    factor=8
    mask=Image.new('L',(w*factor,h*factor))
    d=ImageDraw.Draw(mask)
    d.rounded_rectangle((0,0,mask.width-1,mask.height-1),min(r,w/2,h/2)*factor,fill=255)
    tile=Image.new('RGBA',(w,h),color)
    tile.putalpha(mask.resize((w,h),Image.Resampling.BOX))
    return tile

@lru_cache(16)
def ledge(size,style):
    # A fixed ledge behind the moving legs, with a darker lip on bright desktops.
    base=Image.new('RGBA',(432,432))
    d=ImageDraw.Draw(base)
    y=round(432*{5:.742,6:.736,7:.754,8:.738,9:.728,10:.731}[style])
    d.rounded_rectangle((24,y-2,408,y+7),4,fill='#403853ba')
    d.rounded_rectangle((25,y-3,407,y+1),2,fill='#f5f2ffff')
    d.ellipse((95,y-5,343,y+5),fill='#50435ea0')
    return base.resize((size,size),Image.Resampling.LANCZOS)

def cel(mood,k):
    if mood in ('pat','done','wave'):
        return (4,5,6,7,7,7,7,7,6,7,7,7,7,6,5,4,3,2,1,0,0,1,2,3)[k%24]
    if mood=='sleep':return 5 if k%48 in (0,1,46,47) else 6
    seq=(0,0,1,2,3,4,4,4,3,2,1,0,0,1,2,3,4,5,6,5,4,3,2,1)
    return seq[k%24]

gestures=Image.open(Path(__file__).with_name("home-motion.png"))

@lru_cache(64)
def frame(index,size,style=5):
    source=gestures if style==10 and index>=8 else sheets[style]
    index%=8
    w,h=source.width//4,source.height//2
    x,y=index%4*w,index//4*h
    src=source.crop((x,y,x+w,y+h))
    # Keep the transparent margin between cells. The second row is one pixel lower.
    canvas=Image.new('RGBA',(h,h))
    canvas.paste(src,((h-w)//2,-(index//4)))
    return canvas.resize((size,size),Image.Resampling.LANCZOS)

@lru_cache(12)
def badge(kind,size):
    icon=Image.new('RGBA',(144,144))
    d=ImageDraw.Draw(icon)
    if kind=='heart':
        d.polygon([(72,43),(96,19),(118,18),(132,32),(134,56),(72,114),
                   (10,56),(12,32),(26,18),(48,19)],fill='#ff7994',outline='#883758',width=5)
    else:
        d.ellipse((27,27,117,117),fill='#ff846f',outline='#62203b',width=5)
        d.rounded_rectangle((66,45,78,77),6,fill='white')
        d.ellipse((65,85,79,99),fill='white')
    return icon.resize((size,size),Image.Resampling.LANCZOS)

def paint(mood,k,size,style=5):
    if style==10 and mood=='gesture':return frame(k,size,10)
    if style==10 and mood in ('idle','think','work'):
        return frame((0,0,1,2,3,4,4,4,3,2,1,0,0,1,2,3,4,5,5,4,4,3,2,1)[k%24],size,10)
    tile=frame(cel(mood,k),size,style)
    if mood in ('pat','done','wave') and 2<=k%24<=13:
        kind,x,y='heart',114,45-(k%24-2)*2
    elif mood in ('ask','oops'):
        kind,x,y=mood,117.5,20.5
    else:return tile
    out=tile.copy()
    n=round(size/5)
    out.alpha_composite(badge(kind,n),(round(x*size/144-n/2),round(y*size/144-n/2)))
    return out

u=c.windll.user32
g=c.windll.gdi32
class Surface:
    def __init__(self,hwnd):
        self.hwnd=hwnd
        self.active=False
        self.fade=1.
        self.opacity=1.
        self.last=None
        self.count=0
        self.dc=None
        self.size=None
    def reset(self):
        style=u.GetWindowLongW(self.hwnd,-20)
        u.SetWindowLongW(self.hwnd,-20,style & ~0x80000)
        u.SetWindowLongW(self.hwnd,-20,style | 0x80000)
        self.last=None
    def release(self):
        if self.dc:
            g.SelectObject(self.dc,self.old)
            g.DeleteObject(self.bmp)
            g.DeleteDC(self.dc)
            self.dc=None
            self.size=None
    def allocate(self,size):
        if size==self.size:return
        self.release()
        w,h=size
        header=struct.pack('<IiiHHIIiiII',40,w,-h,1,32,0,w*h*4,0,0,0,0)
        self.bits=c.c_void_p()
        dc=g.CreateCompatibleDC(0)
        bmp=g.CreateDIBSection(dc,header,0,c.byref(self.bits),0,0)
        if not bmp or not self.bits.value:
            g.DeleteDC(dc)
            raise c.WinError()
        self.dc,self.bmp,self.size=dc,bmp,size
        self.old=g.SelectObject(dc,bmp)
    def leave(self,opacity):
        self.release()
        self.reset()
        u.SetLayeredWindowAttributes(self.hwnd,0x030201,round(opacity*255),3)
        self.active=False
    destination=None
    def present(self,im,opacity=1):
        # UpdateLayeredWindow takes premultiplied BGRA, not straight RGBA.
        raw=im.convert('RGBa').tobytes('raw','BGRa')
        self.allocate(im.size)
        c.memmove(self.bits,raw,len(raw))
        if not self.active:
            self.reset()
            self.active=True
        self.opacity=opacity
        self.upload()

    def upload(self):
        blend=c.c_uint32(0x01000000 | (round(self.opacity*self.fade*255)<<16))
        dst=c.byref(POINT(*self.destination)) if self.destination is not None else None
        if not u.UpdateLayeredWindow(self.hwnd,0,dst,c.byref(SIZE(*self.size)),self.dc,c.byref(POINT()),0,c.byref(blend),2):
            raise c.WinError()
        self.destination=None
        self.count+=1

class Layer(Surface):
    def show(self,mood,k,size,style=5,gaze=(0,0),lid=0,scale=1):
        key=style,mood,k,size,gaze,lid,scale
        if self.last==key:return
        from wardrobe import render
        pose=render(style,mood,k,size,gaze,lid)
        im=Image.alpha_composite(ledge(size,style),pose) if style in sheets else pose.copy()
        self.present(im)
        self.last=key

if __name__=='__main__':
    from monitor import DATA
    frames=[]
    for i in range(48):
        m='idle' if i<24 else 'pat'
        im=Image.new('RGB',(520,264),'#1b2032')
        ImageDraw.Draw(im).rectangle((260,0,519,263),fill='#faf2e5')
        a=paint(m,i,252)
        for x in (4,264):im.paste(a,(x,6),a)
        frames.append(im)
    frames[0].save(DATA/'autumn-demo.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
    frames[0].save(DATA/'autumn-demo.png')


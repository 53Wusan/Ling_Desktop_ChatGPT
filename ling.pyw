import ctypes as ct, tkinter as tk, time, threading, os, json, sys, collections
from PIL import Image,ImageDraw,ImageTk,ImageFont
from functools import lru_cache
from monitor import DATA,scan,probe,limits
from screens import monitor,area,position,density
u=ct.windll.user32
if not u.SetProcessDpiAwarenessContext(ct.c_void_p(-4)):
    u.SetThreadDpiAwarenessContext(ct.c_void_p(-4))
mutex=ct.windll.kernel32.CreateMutexW(None,False,'Local\\LingDesktop')
if ct.windll.kernel32.GetLastError()==183 and '--preview' not in sys.argv:
    (DATA/'show').touch()
    sys.exit()
bg='#111825'; ink='#f3f6ff'; dim='#a4b2c9'; mint='#64e5c2'; gold='#ffbd75'; violet='#b4a3ff'; red='#ff868e'
from wardrobe import render,NAMES,ORDER,DEFAULT
from autumn import Layer,Surface,rounded
from butterfly import FPS,DURATION,visit_frame
testing='--preview' in sys.argv

root=tk.Tk();root.withdraw();root.title('Ling Desktop');root.overrideredirect(True)
key='#010203';root.configure(bg=key);root.attributes('-transparentcolor',key)
pet=tk.Canvas(root,bg=key,highlightthickness=0);pet.pack(fill='both',expand=True)
pref=DATA/'settings.json'
try: opts=json.loads(pref.read_text())
except Exception: opts={}
from focus import Timer
from pathlib import Path
import tempfile
if testing: sandbox=tempfile.TemporaryDirectory()
timer=Timer(Path(sandbox.name)/'focus.json' if testing else DATA/'focus.json')
opacity=opts.get('opacity',85)
sound=opts.get('sound',True)
white=ink
celebrate=0
scale=max(1,u.GetDpiForSystem()/96)
outfit=opts.get('outfit',DEFAULT)
if outfit not in NAMES:outfit=DEFAULT
if not testing:render(outfit,'idle',0,144).save(DATA/'ling.ico')

pet_size=opts.get('pet_size',144)
visible=bool(opts.get('mode',1));top=opts.get('top',True)
root.attributes('-topmost',top)
from ctypes.wintypes import RECT,POINT
a=area(0,0)
x,y=position(*opts['pos'],restore=True) if 'pos' in opts else (a.right-int(330*scale),a.bottom-int(200*scale))
if testing:
    x,y=500,180
    if '--flicker' in sys.argv:
        outfit,visible,pet_size,top=5,False,144,True
scale=density(monitor(x,y))
state=None;history=collections.deque(maxlen=120);wake=threading.Event()
def reader():
    global state
    while True:
        try: state=scan()
        except Exception: state=None
        time.sleep(4)
def network():
    while True:
        n,ms=probe()
        history.append((time.time(),n,ms))
        wake.wait(300);wake.clear()
if testing:
    state=([],[],[],(0,{}),None)
else:
    for job in [reader,network]: threading.Thread(target=job,daemon=True).start()
def rect(x,y,w,h,c,r=0):
    a,b,z,t=[round(v*scale) for v in (x,y,x+w,y+h)]
    if w==h==2*r:
        z,t=a+round(w*scale),b+round(h*scale)
    if z<=a or t<=b:return
    if r:
        panel_image.alpha_composite(rounded(z-a,t-b,r*scale,c),(a,b))
    else:panel_image.paste(c,(a,b,z,t))

@lru_cache(24)
def typeface(size,bold):
    name='msyhbd.ttc' if bold else 'msyh.ttc'
    return ImageFont.truetype('C:/Windows/Fonts/'+name,round(size*scale))

def label(x,y,s,size=12,color=ink,bold=False,anchor='w',width=0):
    font=typeface(size,bold)
    if width and font.getlength(s)>width*scale:
        while s and font.getlength(s+'…')>width*scale:s=s[:-1]
        s+='…'
    align={'w':'lm','e':'rm','center':'mm'}[anchor]
    ImageDraw.Draw(panel_image).text((round(x*scale),round(y*scale)),s,font=font,fill=color,anchor=align)
def clock(t):return time.strftime('%H:%M',time.localtime(t))
def elapsed(r):
    sec=max(0,int((r['end'] or time.time())-r['start']))
    return f'{sec//60:02}:{sec%60:02}'
def fallback_photo(image):
    image=image.copy()
    image.putalpha(image.getchannel('A').point(lambda a:255 if a>115 else 0))
    return ImageTk.PhotoImage(image)

import subprocess,shutil
startup=DATA.parent.parent/'Roaming'/'Microsoft'/'Windows'/'Start Menu'/'Programs'/'Startup'/'Ling.lnk'
panel=tk.Toplevel(root)
panel.withdraw()
panel.title('Ling · 信息窗')
panel.overrideredirect(True)
panel.configure(bg=key)
panel.attributes('-topmost',top)
canvas=tk.Canvas(panel,bg=key,highlightthickness=0)
canvas.pack(fill='both',expand=True)
page='main' if visible else ''
sizes={'main':(196,110),'menu':(188,92),'focus':(254,150),'closet':(354,278)}
buttons=[]
hot=''
W,H=sizes.get(page,(0,0))
origin=None
tap=None
hint=''
hint_until=0
def save():
    if testing:return
    opts.update(outfit=outfit,mode=int(visible),pos=position(x,y),top=top)
    pref.write_text(json.dumps(opts))

def locate():
    if not page:return
    r=area(x+20,y+20)
    w,h=round(W*scale),round(H*scale)
    right=x+int((pet_size-6)*scale)
    left=x+int(6*scale)-w
    px=right if right+w<=r.right else left
    py=y+int((pet_size-H)*scale/2)
    px=max(r.left,min(px,r.right-w))
    py=max(r.top,min(py,r.bottom-h))
    u.SetWindowPos(panel_id,0,px,py,w,h,0x14)

def place():
    global x,y,scale
    offset=round(pet_size*scale/2)
    r=area(x+offset,y+offset)
    new_scale=density(monitor(x+offset,y+offset))
    changed=scale!=new_scale
    if changed:
        scale=new_scale
        typeface.cache_clear()
        glyph.cache_clear()
        x+=offset-round(pet_size*scale/2)
        y+=offset-round(pet_size*scale/2)
    n=int(pet_size*scale)
    x=max(r.left,min(x,r.right-n));y=max(r.top,min(y,r.bottom-n))
    u.SetWindowPos(hwnd,0,x,y,n,n,0x14)
    locate()
    if changed:draw()

def show(which):
    global page,W,H,hot,visible,hint_until,tools_open
    hint_until=0
    page=which;hot=''
    if which=='main':
        tools_open=True;delay_hide()
    if which in ('main',''):visible=bool(which)
    if not which:
        panel.withdraw()
        draw()
    else:
        W,H=sizes[which]
        panel.geometry(f'{round(W*scale)}x{round(H*scale)}')
        panel.update_idletasks()
        locate()
        draw()
        panel.deiconify()
        panel.update_idletasks()
        locate()
    save()
def home():
    show('main' if visible else '')
def toggle():
    show('' if visible else 'main')
def menu(e=None):
    if page=='menu':home()
    else:show('menu')
def pin():
    global top
    top=not top
    for h in [hwnd,panel_id]:u.SetWindowPos(h,-1 if top else -2,0,0,0,0,0x13)
    save();draw()
def autostart():
    if startup.exists():startup.unlink()
    else:shutil.copyfile(DATA/'Ling.lnk',startup)
    draw()
def open_codex():
    subprocess.Popen(['explorer.exe',r'shell:AppsFolder\OpenAI.Codex_2p2nqsd0c76g0!App'])
def wear(index):
    global outfit
    outfit=index
    if not testing:render(outfit,'idle',0,144).save(DATA/'ling.ico')
    if page=='closet':home()
    else:save();draw()
def press(e):
    global origin
    origin=e.x_root,e.y_root,x,y
def move(e):
    global x,y
    if not origin:return
    dx,dy=e.x_root-origin[0],e.y_root-origin[1]
    if abs(dx)+abs(dy)<5:return
    x,y=origin[2]+dx,origin[3]+dy
    u.SetWindowPos(hwnd,0,x,y,0,0,0x15)
    locate()
def release(e):
    global origin,tap
    if not origin:return
    start=origin;origin=None
    if abs(e.x_root-start[0])+abs(e.y_root-start[1])>4:
        tap=None;place();save();return
    if e.widget==pet:
        if page=='menu':home();return
        now=time.monotonic()
        if tap and now-tap[0]<u.GetDoubleClickTime()/1000 and abs(tap[1]-e.x)+abs(tap[2]-e.y)<14:
            tap=None;toggle()
        else:
            tap=(now,e.x,e.y);pat()
    else:
        tap=None
        b=target(e.x/scale,e.y/scale)
        if b:b[4]()
tools_open=False
hide_job=None
def reveal(event=None):
    global tools_open,hide_job
    if page!='main':return
    if hide_job:
        root.after_cancel(hide_job)
        hide_job=None
    if not tools_open:
        tools_open=True
        draw()
def hide_tools():
    global tools_open,hide_job,hot
    hide_job=None
    if page=='main':
        tools_open=False
        hot=''
        draw()
def delay_hide(event=None):
    global hide_job
    if hide_job:root.after_cancel(hide_job)
    hide_job=root.after(850,hide_tools)
def hover(e):
    reveal()

    global hot
    b=target(e.x/scale,e.y/scale)
    name=b[5] if b else ''
    if hot!=name:hot=name;draw()
    canvas.configure(cursor='hand2' if b else 'fleur')
def unhover(e):
    delay_hide()
    global hot
    if hot:hot='';draw()
def cycle(e):
    global selected
    if e.widget==pet:
        wear(ORDER[(ORDER.index(outfit)+(1 if e.delta<0 else -1))%len(ORDER)]);return
    if page=='main' and state and state[0]:
        ids=[r['id'] for r in sorted(state[0],key=lambda r:r['start'])]
        selected=ids[((ids.index(selected) if selected in ids else 0)+(1 if e.delta<0 else -1))%len(ids)]
        draw()
def pat():
    global touch_until,idle_since,last_pose,visitor
    visitor=None
    last_pose=None;idle_since=time.monotonic();touch_until=idle_since+2.5;draw()
    root.after(2510,draw)

def invite(event=None):
    global visitor,last_pose,touch_until
    visitor=time.perf_counter()
    last_pose=None
    touch_until=0
    draw()

def button(X,Y,w,h,fn,tip=''):
    buttons.append((X,Y,w,h,fn,tip))
def target(X,Y):
    return next((b for b in reversed(buttons) if b[0]<=X<b[0]+b[2] and b[1]<=Y<b[1]+b[3]),None)
def act(cmd):
    timer.action(cmd);draw()
def notify(text):
    global hint,hint_until
    hint=text;hint_until=time.monotonic()+1.5;draw()
def recheck():
    wake.set();notify('正在探测网络…')
def quick():
    act('toggle')
    notify('倒计时已暂停' if timer.start is None else '倒计时已开始')
def close_icon():
    label(W-18,17,'×',19,dim,False,'center')
    button(W-36,0,36,34,lambda:show('') if page=='main' else home(),'关闭')
def switch(y0,name,flag,fn):
    label(17,y0,name,13,ink)
    rect(W-53,y0-9,35,18,mint if flag else '#48516b',9)
    rect(W-33 if flag else W-50,y0-6,12,12,bg if flag else white,6)
    button(0,y0-20,W,40,fn)
def focus_view():
    close_icon()
    label(16,19,'专注统计',13,ink,True)
    running=timer.start is not None
    fresh=not running and timer.left==timer.duration
    label(15,55,timer_text(),20,mint,True)
    length=fresh and timer.phase=='focus'
    for j,(name,cmd) in enumerate([('暂停' if running else '继续' if not fresh else '开始','toggle'),('换时长' if length else '跳过' if fresh else '结束','length' if length else 'end')]):
        rect(90+76*j,40,68,30,'#29334c',9)
        label(124+76*j,55,name,12,ink,True,'center')
        button(90+76*j,40,68,30,lambda cmd=cmd:act(cmd))
    for j,(sec,num) in enumerate(timer.totals()):
        label(17,92+j*30,['今日','累计'][j],12,dim)
        label(234,92+j*30,f'{duration(sec)}   ·   {num} 轮',13,ink,True,'e')

@lru_cache(32)
def glyph(kind,color):
    im=Image.new('RGBA',(110,110))
    d=ImageDraw.Draw(im)
    def line(*pts):
        d.line([(55+x*5,55+y*5) for x,y in zip(pts[::2],pts[1::2])],fill=color,width=8,joint='curve')
    if kind=='shirt':
        line(-3,-7,-9,-4,-7,0,-5,-1,-5,7,5,7,5,-1,7,0,9,-4,3,-7,1,-4,-1,-4,-3,-7)
    elif kind=='check':
        line(-5,0,-1,4,6,-4)
    elif kind=='net':
        for r in (25,45,65):d.arc((55-r,95-r,55+r,95+r),228,312,fill=color,width=9)
        d.ellipse((47,83,63,99),fill=color)
    elif kind=='codex':
        d.rounded_rectangle((6,14,104,96),22,outline=color,width=8)
        line(-5,-3,-2,0,-5,3);line(0,3,5,3)
    elif kind=='pause':
        for x0 in (29,64):d.rounded_rectangle((x0,18,x0+16,94),5,fill=color)
    else:
        d.ellipse((14,20,96,102),outline=color,width=8)
        line(-2,-9,2,-9);line(0,-3,0,1,3,3)
    return im.resize((round(22*scale),)*2,Image.Resampling.LANCZOS)
def main_view(main,stage,active,stale,data,stamp,hist,err):
    label(12,15,clock(time.time()),14,ink,True)
    label(64,15,stage,11,mint,True)
    if main and main not in stale:label(163,15,elapsed(main),11,dim,False,'e',42)
    label(181,15,'×',16,dim,False,'center')
    button(166,0,30,30,lambda:show(''),'关闭')
    name=main['name'] if main else '暂无进行中的任务' if state else '正在读取任务'
    if len(active)>1:name=f'{active.index(main)+1}/{len(active)}  '+name
    label(12,36,name,13,ink,True,width=173)
    for i,(v,reset) in enumerate(data):
        X=12+92*i
        c=gold if v!=None and v<=10 else [mint,violet][i]
        label(X,56,['5h 剩余','周剩余'][i],10,dim)
        label(X+80,56,'—' if v==None else f'{v:g}%',12,c,True,'e')
        rect(X,66,80,3,'#343c53',1)
        if v:rect(X,66,v*.8,3,c,1)
        button(X,46,83,26,lambda:None,reset+'后重置' if v!=None else '额度待更新')
    running=timer.start is not None
    text=timer.notice or ('暂停' if running else '继续' if timer.left!=timer.duration else '开始专注' if timer.phase=='focus' else '开始休息')
    tools=[('pause' if running else 'clock','#ff9da9',quick,text),('shirt',violet,lambda:show('closet'),'换肤'),('net',net_color,recheck,'网络检测'),('codex',ink,open_codex,'启动 Codex')]
    keep_timer=running or timer.notice or timer.left!=timer.duration
    for X,(kind,color,fn,tip) in zip((16,96,137,178),tools):
        is_timer=kind in ('clock','pause')
        if not tools_open and not (is_timer and keep_timer):continue
        if kind=='net' and hist:
            ts,nic,ms=hist[-1]
            tip=(f'{ms} ms' if ms is not None else nic)+' · 重测'
        base='#354358' if hot==tip else bg
        rect(X-14,80,72 if is_timer else 28,28,base,14)
        panel_image.alpha_composite(glyph(kind,color),(round((X-11)*scale),round(83*scale)))
        button(X-14,80,28,28,fn,tip)
    if tools_open or keep_timer:
        label(50,94,timer.notice or timer_text(),10 if timer.notice else 12,'#ffb5c1',True,'center',46)
        button(30,80,44,28,lambda:show('focus'),'统计与时长')
    msg=hint if time.monotonic()<hint_until else hot
    if msg and msg!='关闭':
        rect(61,5,103,20,bg)
        label(64,15,msg,11,mint,False,'w',99)

def draw_closet():
    rect(0,0,W,H,'#48425f',18);rect(1,1,W-2,H-2,bg,17)
    label(17,25,'凌的衣柜',16,ink,True)
    label(332,24,'×',23,dim,False,'center')
    button(296,0,58,46,home)
    for slot,i in enumerate(ORDER):
        X=12+112*(slot%3);Y=46+112*(slot//3)
        rect(X,Y,106,106,mint if i==outfit else '#3a3a50',12)
        rect(X+1,Y+1,104,104,'#20323f' if i==outfit else '#242438',11)
        tile=render(i,'idle',2,round(80*scale))
        panel_image.alpha_composite(tile,(round((X+13)*scale),round((Y+1)*scale)))
        label(X+53,Y+92,NAMES[i],11,mint if i==outfit else ink,True,'center')
        if i==outfit:panel_image.alpha_composite(glyph('check',mint),(round((X+4)*scale),round((Y+4)*scale)))
        button(X,Y,106,106,lambda i=i:wear(i))

selected=None
idle_since=time.monotonic()
touch_until=0
visitor=None
scene=None

epoch=time.perf_counter()
deadline=epoch
last_pose=None
frames=[]
def current_picture(now):
    global epoch,last_pose,visitor
    mood,size,resting=scene
    pose=(outfit,mood,resting)
    if pose!=last_pose:
        last_pose=pose
        epoch=now
    elapsed=now-epoch
    if visitor is not None:
        if now-visitor<DURATION and mood!='ask':
            return display_frame('butterfly',int((now-visitor)*FPS),size)
        visitor=None
    if resting:
        k=visit_frame(elapsed)
        if k is not None:return display_frame('butterfly',k,size)
    if outfit!=4:
        k=int(elapsed*10)%(24 if mood in ('pat','done','wave') else 48)
        return display_frame(mood,k,size)
    return display_frame(mood,int(elapsed*8)%24,size)

layer_failed=False
panel_failed=False
net_color=gold
def display_frame(mood,k,size,gaze=(0,0),lid=0):
    global layer_failed
    if layer_failed:return fallback_photo(render(outfit,mood,k,size,gaze,lid))
    try:
        caption=''
        if not visible and (timer.start is not None or timer.notice or timer.left!=timer.duration):
            caption=timer.notice or (('休 ' if timer.phase=='break' else '')+timer_text())
        layer.show(mood,k,size,caption,outfit,gaze,lid,scale)
    except Exception as exc:
        layer_failed=True
        layer.leave(1)
        (DATA/'alpha-error.txt').write_text(repr(exc))
        root.after_idle(draw)
        return fallback_photo(render(outfit,mood,k,size,gaze,lid))

def animate():
    global deadline
    now=time.perf_counter()
    if scene:
        photo=current_picture(now)
        if photo is not None:
            pet.itemconfigure('ling',image=photo)
            pet.photo=photo
        if testing:frames.append(now)
    period=1/(FPS if outfit!=4 else 8)
    deadline=max(deadline+period,now+.004)
    root.after(max(1,round((deadline-time.perf_counter())*1000)),animate)



def present_panel():
    global panel_failed
    if not panel_failed:
        try:
            panel_layer.present(panel_image,opacity/100)
            return
        except Exception as exc:
            panel_failed=True
            panel_layer.leave(opacity/100)
            panel.attributes('-transparentcolor',key,'-alpha',opacity/100)
            (DATA/'panel-error.txt').write_text(repr(exc))
    canvas.delete('all')
    canvas.photo=fallback_photo(panel_image)
    canvas.create_image(0,0,anchor='nw',image=canvas.photo)

def draw():
    global scene,selected,idle_since,net_color,panel_image
    buttons.clear()
    now=time.monotonic()
    active,recent,stale,(stamp,q),err=state or ([],[],[],(0,{}),None)
    active=sorted(active,key=lambda r:r['start'])
    rows=active+recent+stale
    main=next((r for r in active if r['id']==selected),rows[0] if rows else None)
    if active:selected=main['id']

    hist=[p for p in list(history) if 0<=time.time()-p[0]<1800]
    _,nic,ms=hist[-1] if hist else (0,'探测中',None)
    issue=err and err[1] and time.time()-err[1]<90
    color=red if hist and ms is None else gold if issue or ms is None or ms>1500 else mint
    net_color=red if issue or (hist and ms is None) else mint if hist else dim
    data=limits(q)
    stage=main['stage'] if main else ('待命中' if state else '读取中')
    if main: idle_since=now
    nap=now-idle_since>120
    mood='sleep' if nap else 'idle'

    if active:
        mood={'思考中':'think','等你确认':'ask'}.get(stage,'work')
    elif stage=='已完成':
        mood='done' if time.time()-main['end']<6 else 'wave'

    if len(hist)>=2 and all(h[2] is None for h in hist[-2:]) and mood not in ('ask','done'):
        mood='oops'
    if timer.start is not None and mood!='ask':
        if timer.phase=='focus':
            mood='focus'
        else:
            mood='tea'
    if timer.notice:
        if now<celebrate:mood='done'
        elif timer.phase=='break':mood='tea'

    if now<touch_until:
        mood='pat'

    resting=not main and not nap and timer.start is None and mood in ('idle','tea')
    scene=mood,int(pet_size*scale),resting
    photo=current_picture(time.perf_counter())
    if photo is not None:
        pet.delete('all');pet.photo=photo
        pet.create_image(scene[1]//2,scene[1]//2,image=photo,tags='ling')
    if not page:return
    panel_image=Image.new('RGBA',(round(W*scale),round(H*scale)))
    height=74 if page=='main' else H
    if page!='closet':
        rect(0,0,W,height,'#474c66',12);rect(1,1,W-2,height-2,bg,11)
    if page=='menu':
        switch(25,'窗口置顶',top,pin)
        rect(16,46,W-32,1,'#323950')
        switch(67,'登录自启',startup.exists(),autostart)
    elif page=='closet':draw_closet()
    elif page=='focus':focus_view()
    else:main_view(main,stage,active,stale,data,stamp,hist,err)
    present_panel()

def timer_text():
    n=timer.remaining()
    return f'{n//60:02}:{n%60:02}'

def duration(seconds):
    m=int(seconds//60)
    return f'{m//60}时{m%60:02}分' if m>=60 else f'{m}分' if m else f'{int(seconds)}秒'

def check_timer():
    global celebrate
    if timer.update():
        celebrate=time.monotonic()+8
        if sound and not testing:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONASTERISK)


def tick():
    check_timer()
    if not testing and (DATA/'show').exists():
        (DATA/'show').unlink(missing_ok=True)
        show('main');root.lift();panel.lift()
    draw();root.after(1000,tick)
for widget in (pet,canvas):
    for event,fn in [('<MouseWheel>',cycle),('<Button-1>',press),('<B1-Motion>',move),('<ButtonRelease-1>',release),('<Button-3>',menu)]:
        widget.bind(event,fn)
canvas.bind('<Motion>',hover)
canvas.bind('<Enter>',reveal)
pet.bind('<Enter>',reveal)
pet.bind('<Leave>',delay_hide)
pet.bind('<Button-2>',invite)
canvas.bind('<Leave>',unhover)
pet.config(cursor='hand2')
n=int(pet_size*scale)
root.geometry(f'{n}x{n}+{x}+{y}')
root.update_idletasks()
hwnd=u.GetParent(root.winfo_id())
panel_id=u.GetParent(panel.winfo_id())
for handle in (hwnd,panel_id):
    u.SetWindowLongW(handle,-20,u.GetWindowLongW(handle,-20)|0x08000000|0x80)
layer=Layer(hwnd)
panel_layer=Surface(panel_id)
root.deiconify();place();tick();show(page);animate()
if testing:
    def test():
        show('main')
        orig=(x,y)
        def click(widget,X,Y):
            for event in ('<ButtonPress-1>','<ButtonRelease-1>'):
                widget.event_generate(event,x=round(X*scale),y=round(Y*scale))
        root.update()
        click(canvas,181,15)
        assert not page and layer.active and not panel.winfo_ismapped()
        click(pet,65,52);click(pet,65,52)
        assert page=='main' and orig==(x,y)
        pet.event_generate('<Button-2>',x=70,y=60)
        assert layer.last[1]=='butterfly'
        pat()
        assert layer.last[1]=='pat'
        click(canvas,16,94);assert timer.start is not None
        click(canvas,16,94);assert timer.start is None
        click(canvas,50,94);assert page=='focus'
        click(canvas,235,18);assert page=='main'
        click(canvas,96,94);assert page=='closet'
        for j,expected in enumerate(ORDER):
            if j:click(canvas,96,94)
            click(canvas, 60+112*(j%3),80+112*(j//3))
            assert outfit==expected and page=='main'
        wear(DEFAULT)
        from types import SimpleNamespace
        for delta in (-120,120):
            visited=set()
            for _ in ORDER:
                cycle(SimpleNamespace(widget=pet,delta=delta))
                visited.add(outfit)
            assert visited==set(ORDER) and outfit==DEFAULT
        pet.event_generate('<Button-3>',x=70,y=60)
        assert page=='menu' and len(buttons)==2
        flag=top
        click(canvas,155,25);assert top!=flag
        click(canvas,155,25);assert top==flag
        assert layer.count>0 and not layer_failed
        assert panel_layer.count>0 and not panel_failed
        print('PASS',panel_id,hwnd,layer.count)
        root.after(350,snap)
    def snap():
        timer.action('end');home();reveal()
        root.after(250,check_surface)
    def owns(px,py):
        r=RECT();u.GetWindowRect(panel_id,ct.byref(r))
        point=POINT(r.left+round(px*scale),r.top+round(py*scale))
        return u.GetAncestor(u.WindowFromPoint(point),2)==panel_id
    def check_surface():
        assert owns(96,94) and not owns(116,94)
        assert not owns(82,80)
        alpha=panel_image.getchannel('A').crop(tuple(round(v*scale) for v in (82,80,110,108)))
        assert len(alpha.getcolors())>2
        delay_hide()
        root.after(1100,finish)
    def finish():
        assert not owns(96,94) and owns(30,30)
        print('PASS transparent hit testing')
        root.destroy()
    if '--flicker' in sys.argv:
        root.after(2400,pat)
        for i,j in enumerate(ORDER):root.after(5100+i*180,lambda j=j:wear(j))
        for ms in (850,1800,3850):
            root.after(ms,lambda:show('main'))
            root.after(ms+160,lambda:show(''))
        root.after(7200,root.destroy)
    else:root.after(1300,test)
    root.after(8500,root.destroy)
try:root.mainloop()
finally:
    panel_layer.release()
    layer.release()


"""Ling's 48 px sprite. Motion is keyed in eighths of a second."""
from PIL import Image, ImageDraw
from functools import lru_cache

ink='#292340'
hair='#ab91f5'
shade='#785bc4'
shine='#d8c5ff'
mint='#61e6c7'
pink='#ff96ae'
skin='#ffdfc9'
white='#fff9f5'
gold='#ffda75'

@lru_cache(maxsize=256)
def sprite(mood, t):
    im=Image.new('RGBA',(48,48))
    d=ImageDraw.Draw(im)
    sleep=mood=='sleep'
    work=mood in ('focus','work')
    yay=mood in ('done','pat')
    wave=mood in ('wave','ask')
    worry=mood=='oops'
    think=mood=='think'
    hop=[0,1,3,4,4,3,1,0][t%8] if yay else 0
    breath=int(4<=t%12<=8)
    dy=-hop
    def box(x,y,w,h,c):
        d.rectangle((x,y+dy,x+w-1,y+dy+h-1),fill=c)
    def poly(c,*p):
        d.polygon([(x,y+dy) for x,y in p],c)
    def star(x,y,c):
        box(x-2,y,5,1,c);box(x,y-2,1,5,c);box(x,y,1,1,white)
    d.ellipse((8,41,39,45),'#403861')
    box(8,40,32,2,shade);box(10,40,28,1,shine)
    for j,x in enumerate((16,26)):
        k=0 if sleep or work else [0,1,2,2,1,0,-1,-1][(t//2+j*4)%8]
        dx=(-1 if j==0 else 1)*k
        box(x,38,6,6,ink);box(x+1,39,4,4,white)
        box(x+dx,42-max(0,k),6,5,ink);box(x+dx+1,42-max(0,k),4,3,shade)
        box(x+dx+1,44-max(0,k),4,1,mint)
    box(13,29,22,12,ink);box(14,30,20,9,shade)
    box(17,30,14,8,white);box(21,31,6,4,mint)
    box(23,34,2,3,'#329d9d')
    for j,x in enumerate((10,32)):
        up=yay or (wave and j)
        h=24+(t//2)%2 if up else 34
        X=x+(2*j-1)*(6 if up else 0)
        if up: box(X if not j else 32,31,12,4,shade)
        box(X,h,7,39-h if not up else 11,ink)
        box(X+1,h+1,5,8 if up else 3,hair)
        box(X+1,h+1,5,2,mint)
        if up:
            a=X+(2*j-1)*([0,1,2,1][t%4] if wave else 1)
            box(a,h-4,6,5,ink);box(a+1,h-3,4,3,skin)
        else: box(X+2,37,3,2,skin)
    body=dy
    dy+=breath+(3 if sleep else 1 if worry else 0)
    for flip in [False,True]:
        def side(c,*pts): poly(c,*[(47-x if flip else x,y) for x,y in pts])
        ear=int(t%24 in (3,4) and flip)*2
        side(ink,(9,17),(10,5+ear),(12,5+ear),(20,12))
        side(shade,(10,15),(11,6+ear),(18,12))
        side(pink,(12,13),(12,9+ear),(16,13))
    poly(ink,(8,15),(15,9),(20,7),(28,7),(36,11),(39,16),(39,26),(41,30),(36,32),(30,31),(26,33),(19,32),(13,31),(7,32),(8,27))
    poly(shade,(9,16),(15,11),(32,10),(38,16),(38,27),(39,30),(34,29),(35,31),(30,29),(14,29),(10,31),(11,28),(9,29))
    box(12,17,24,11,ink);box(15,25,18,6,ink);box(19,30,10,2,ink)
    box(13,17,22,10,skin);box(16,26,16,4,skin);box(19,29,10,2,skin)
    poly(hair,(9,16),(16,10),(21,8),(28,8),(35,12),(38,16),(37,26),(34,23),(33,18),(32,21),(27,17),(28,20),(23,17),(18,20),(19,17),(14,21),(12,26),(10,23))
    poly(shine,(12,14),(18,10),(23,9),(29,10),(20,11),(18,13))
    box(13,15,3,1,white);box(17,14,2,1,shine)
    box(31,14,6,2,ink);box(33,12,2,6,ink);star(34,15,mint);box(30,14,2,1,mint)
    for j,x in enumerate([16,28]):
        box(x-2+j*3,26,3,1,pink)
        if sleep or t==21:
            box(x,24,4,1,ink);box(x-1,23,1,1,ink)
        elif yay or wave:
            box(x,22,3,1,ink);box(x-1,23,1,1,ink);box(x+3,23,1,1,ink)
        else:
            a=x+(1 if think or (mood=='idle' and t<5) else 0)
            box(a-1,21,5,1,ink);box(a,21,4,5,ink);box(a+1,24,2,2,'#229b99')
            box(a+1,25,2,1,mint);box(a,22,2,1,white)
            if worry:box(x+3-j*4,20,2,1,ink)
    box(22,27,4,1,ink)
    if yay or wave:box(23,28,2,1,pink)
    if worry:
        box(21,28,1,1,ink);box(26,28,1,1,ink)
        h=15+t%6
        poly('#65d5ff',(41,h),(39,h+4),(40,h+5),(42,h+5),(43,h+4))
        box(40,h+3,1,2,white)
    dy=body
    if not hop:
        for j,x in enumerate((16,26)):
            k=0 if sleep or work else [0,1,2,2,1,0,-1,-1][(t//2+j*4)%8]
            dx=(-1 if j==0 else 1)*k
            box(x+1,40,4,2,white)
            box(x+dx+1,43-max(0,k),4,2,shade)
            box(x+dx+1,45-max(0,k),4,1,mint)
    if work:
        box(10,37,28,5,ink);box(11,38,26,3,'#939bc8')
        for x in range(12,37,4):box(x,39,3,1,white)
        for j,x in enumerate([14,28]):
            a=33+(t+j)%2*2
            box(x-1,a-1,8,5,ink);box(x,a,6,3,mint);box(x+1,a+2,4,2,skin)
        star(42,31-(t%4),gold)
    if think:
        box(16,30,7,8,ink);box(17,31,5,3,skin);box(17,34,5,3,mint)
        for i in range(1+t//3%3):box(38+3*i,7,2,2,shine)
    if sleep:
        for i in range(2):
            y=9-t//4%4+i*6
            a=42-i*4
            box(a,y,4,1,shine);box(a,y+3,4,1,shine)
            box(a+2,y+1,1,1,shine);box(a+1,y+2,1,1,shine)
    if yay:
        star(4,12+breath,gold);star(43,18-breath,mint)
        if mood=='pat':
            dy=0
            poly(pink,(20,2),(22,0),(24,2),(26,0),(28,2),(24,6))
    if mood=='ask':
        box(42,6,2,6,gold);box(42,14,2,2,gold)
    # The new outer canvas leaves room for the swinging tail and headphones.
    out=Image.new('RGBA',(56,56))
    a=ImageDraw.Draw(out)
    sway=[0,1,2,3,3,2,1,0,-1,-2,-2,-1][t//2]
    tail=[(37,43),(44,45),(49,43),(51,39),(51+sway,35),(49+sway,33)]
    for width,c in [(7,ink),(5,shade),(3,hair)]:
        a.line(tail,fill=c,width=width,joint='curve')
    a.rectangle((47+sway,31,51+sway,34),fill=mint)
    a.rectangle((48+sway,31,50+sway,32),fill=white)
    a.ellipse((5,44,49,51),fill=ink)
    a.ellipse((6,43,48,49),fill=shade)
    a.line((9,45,45,45),fill=shine,width=2)
    out.alpha_composite(im,(4,5))
    off=breath+(3 if sleep else 1 if worry else 0)-hop
    def tile(x,y,w,h,c):
        a.rectangle((x,y,x+w-1,y+h-1),fill=c)
    # Matching earpieces, a crescent pin and the tiny bell at the collar.
    for x in (10,41):
        tile(x,24+off,5,9,ink);tile(x+1,24+off,3,8,shade)
        tile(x+1,25+off,3,5,mint);tile(x+1,25+off,2,2,white)
        tile(x+2,33+off,1,2,gold)
    tile(18,21+off,1,2,shine);tile(19,22+off,2,1,shine)
    tile(22,14+off,4,1,white)
    if not sleep:
        tile(26,37-hop,4,3,'#b26b60');tile(26,37-hop,4,2,gold);tile(27,37-hop,1,1,white)
    if mood=='focus':
        h=6+breath
        tile(39,h+1,10,7,ink);tile(40,h,8,9,ink)
        tile(40,h+2,8,5,'#ff596d');tile(41,h+1,6,7,'#ff7581')
        tile(41,h+3,2,2,white);tile(41,h,6,1,mint);tile(44,h-2,2,3,mint)
    if mood=='tea':
        tile(30,40,5,5,white);tile(31,41,3,3,shade)
        tile(22,39,10,7,ink);tile(23,39,8,6,mint)
        tile(23,39,8,1,white);tile(24,40,6,1,'#af664b')
        tile(25,42,2,2,white)
        for j in range(3):tile(26+(j+t//3)%2,37-j*2,1,2,white)
    return out

if __name__=='__main__':
    from monitor import DATA
    frames=[]
    for i in range(24):
        frame=Image.new('RGB',(1008,192),'#151929')
        for j,m in enumerate(['idle','focus','tea','pat','sleep','done']):
            a=sprite(m,i).resize((168,168),0)
            frame.paste(a,(168*j,12),a)
        frames.append(frame)
    frames[0].save(DATA/'ling.gif',save_all=True,append_images=frames[1:],duration=125,loop=0)
    frames[3].save(DATA/'strip.png')


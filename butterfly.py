"""A six-second visit, timed at 20 frames per second."""
from math import cos, sin, pi
from PIL import Image, ImageDraw

FPS=20
DURATION=6
SHOE={10:(35,101),9:(35,100),7:(37,102),8:(35,103),5:(36,103),6:(37,103)}

def visit_frame(elapsed):
    # Sync entry and exit to the extended foot in the 2.4 s idle loop.
    k=(int(elapsed*FPS)-192)%(60*FPS)
    return k if k<DURATION*FPS else None

def pose(k):
    for end,index in ((3,0),(5,1),(7,2),(9,3),(15,4),(17,5),(19,6),(21,5),
                      (27,4),(30,3),(33,2),(36,1),(78,0),(81,1),(84,2),(87,3),
                      (90,4),(92,5),(94,6),(105,7),(107,6),(109,5),(112,4),
                      (114,3),(116,2),(118,1)):
        if k<end:return index
    return 0

def curve(t,a,b,c,d):
    u=1-t
    return tuple(u**3*i+3*u*u*t*j+3*u*t*t*l+t**3*m for i,j,l,m in zip(a,b,c,d))

def flight(k,perch):
    x,y=perch
    if k<18:
        return curve(k/18,(12,82),(13,68),(34,61),(27,47))
    if k<48:
        return curve((k-18)/30,(27,47),(19,31),(11,y-9),(x,y))
    if k<76:return perch
    if k<100:
        return curve((k-76)/24,perch,(x-18,y-26),(13,62),(26,50))
    return curve((k-100)/19,(26,50),(39,38),(14,33),(15,13))

def butterfly(tile,k,style):
    x,y=SHOE[style]
    x,y=flight(k,(x,y-5))
    landed=48<=k<76
    wave=k if k<48 else k-76
    spread=.76+.24*cos((k-48)*pi/14) if landed else .64+.36*cos(wave*pi/4)
    angle=.32*sin(k*.21-1)*min(1,max(48-k,k-76,0)/5)
    fade=min(1,k/8,(119-k)/8)
    if fade<=0:return tile

    stamp=Image.new('RGBA',(160,160))
    d=ImageDraw.Draw(stamp)
    def point(a,b):
        return (round(80+5*(a*cos(angle)-b*sin(angle))),round(80+5*(b*cos(angle)+a*sin(angle))))
    def shape(color,coords,edge=None):
        pts=[point(a,b) for a,b in coords]
        d.polygon(pts,fill=color)
        if edge:d.line(pts+[pts[0]],fill=edge,width=5,joint='curve')
    ink='#333356'
    for side in (-1,1):
        w=side*spread
        d.line([point(0,-1),point(1.2*side,-3.8),point(2.6*side,-4.6)],ink,4)
        shape('#52c9bf',[(0,0),(5*w,-1),(7*w,2),(6*w,5),(4*w,6),(2*w,5)],ink)
        shape('#92f3da',[(0,1),(2*w,-4),(7*w,-8),(10*w,-8),(10*w,-5),(9*w,-1),(6*w,1)],ink)
        shape('#39aaaf',[(1*w,0),(8*w,-5),(6*w,-1)])
        shape('#fff9d0',[(6*w,-5),(8*w,-7),(9*w,-6),(8*w,-4)])
        shape('#fcf3a7',[(3*w,3),(4*w,2),(5*w,3),(4*w,4)])
    shape('#ffcf7e',[(-1,-2),(0,-3),(1,-2),(.65,3),(0,5),(-.65,3)],ink)
    scale=tile.width/144
    n=round(32*scale)
    stamp=stamp.resize((n,n),Image.Resampling.LANCZOS)
    if fade<1:stamp.putalpha(stamp.getchannel('A').point(lambda a:round(a*fade)))
    out=tile.copy()
    out.alpha_composite(stamp,(round(x*scale-n/2),round(y*scale-n/2)))
    return out

def pixel_visit(k):
    from sprite import sprite
    t=k*8//FPS%24
    tile=sprite('idle',t).copy()
    # The pixel outfit sits upright. Land on the ear as it moves with the head.
    x,y=flight(k,(37,20+2.5*int(4<=t%12<=8)))
    x,y=round(x*56/144),round(y*56/144)
    if 2<=k<118:
        d=ImageDraw.Draw(tile)
        for side in (-1,1):
            w=3 if 48<=k<76 or k%8<5 else 1
            d.line([(x+side,y),(x+side*w,y-2)],'#70ebcb',width=2)
            d.point((x+side*w,y-2),'#ffffcd')
            d.line([(x+side,y+1),(x+side*2,y+1)],'#36b5b6')
        d.line([(x,y-1),(x,y+2)],'#36354d')
        d.point((x,y),'#ffd16f')
    return tile

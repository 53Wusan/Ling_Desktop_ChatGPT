"""Stable outfit numbers keep existing local settings usable."""
from functools import lru_cache
from autumn import frame,paint
from butterfly import butterfly,pose,pixel_visit
from sprite import sprite

DEFAULT=9
NAMES={10:'星眠 · 居家服',9:'凌 · 常服',7:'花信 · 春装',8:'海盐 · 夏装',5:'秋邮 · 秋装',6:'初雪 · 冬装',4:'初见 · 像素原版'}
ORDER=tuple(NAMES)

@lru_cache(96)
def render(outfit,mood,t,size,gaze=(0,0),blink=0):
    if mood=='butterfly':
        if outfit==4:return pixel_visit(t).resize((size,size),0)
        return butterfly(frame(pose(t),size,outfit),t,outfit)
    if outfit==4:
        return sprite(mood,int(t)).resize((size,size),0)
    return paint(mood,int(t),size,outfit)

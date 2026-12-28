from PIL import Image
from monitor import DATA
from companion import gesture
from wardrobe import render
from autumn import ledge

def demo():
    frames=[]
    for name,steps in [('hello',16),('snuggle',24),('yawn',40),('stretch',38)]:
        for k in range(steps):
            index=gesture(name,k*.1)
            tile=render(10,'gesture',index,288)
            base=Image.new('RGB',(320,308),'#26283e')
            a=Image.alpha_composite(ledge(288,10),tile)
            base.paste(a,(16,10),a)
            frames.append(base)
    frames[0].save(DATA/'star-pillow.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
    frames[6].save(DATA/'star-pillow.png')

if __name__=='__main__':demo()

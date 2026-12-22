from monitor import DATA
from autumn import ledge
from wardrobe import render,DEFAULT
from PIL import Image

def preview():
    frames=[]
    for i in range(48):
        out=Image.new('RGB',(328,320),'#ede9e5')
        pose=render(DEFAULT,'idle' if i<24 else 'pat',i%24,300)
        tile=Image.alpha_composite(ledge(300,DEFAULT),pose)
        out.paste(tile,(14,10),tile)
        frames.append(out)
    frames[0].save(DATA/'ling-daily.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
    frames[0].save(DATA/'ling-daily.png')
if __name__=='__main__':preview()

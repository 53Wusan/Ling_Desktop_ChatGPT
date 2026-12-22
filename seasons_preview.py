from PIL import Image
from monitor import DATA
from autumn import paint,ledge

def preview():
    frames=[]
    for i in range(48):
        out=Image.new('RGB',(464,240),'#faf5eb')
        out.paste('#202a42',(232,0,464,240))
        for j in range(2):
            pose=paint('idle' if i<24 else 'pat',i%24,220,7+j)
            out.paste(tile:=Image.alpha_composite(ledge(220,7+j),pose),(6+232*j,10),tile)
        frames.append(out)
    frames[0].save(DATA/'spring-summer.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
    frames[0].save(DATA/'spring-summer.png')
if __name__=='__main__':preview()


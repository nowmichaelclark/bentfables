from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from pathlib import Path
R0=Path(__file__).resolve().parents[4]
im=Image.open(R0/'assets/owl-print/parts/body.png').convert('RGBA')
FAN=[(690,690),(700,620),(790,560),(850,470),(880,380),(850,300),(830,200),(840,120),(960,95),(1130,110),(1200,190),(1200,330),(1130,430),(1080,540),(1010,640),(900,705),(780,715)]
BODY=[(600,430),(640,395),(700,400),(745,440),(765,500),(750,560),(700,600),(640,600),(598,560),(585,490)]
def cut(P,bl=14):
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).polygon(P,fill=255);m=m.filter(ImageFilter.GaussianBlur(bl));a=np.asarray(im).copy();a[...,3]=(a[...,3]*(np.asarray(m)/255.)).astype(np.uint8);return Image.fromarray(a)
if __name__=='__main__':
    W=Image.new('L',(1300,1300),216)
    f=cut(FAN);b=cut(BODY);g=.42
    def put(I,flipy,dx,dy,rot,g,soft=1.6):
        if flipy:I=I.transpose(Image.FLIP_TOP_BOTTOM)
        C=Image.new('RGBA',(1300,1300));C.paste(I,(dx,dy));C=C.rotate(rot,center=(650,650));a=np.asarray(C.filter(ImageFilter.GaussianBlur(soft))).astype(float)
        w=np.asarray(W).astype(float);al=a[...,3]/255*g;W.paste(Image.fromarray((w*(1-al)+a[...,0]*al).astype(np.uint8)))
    # wing up: root (690,690) at (640,600); mirrored: root at (640,700)
    put(f,False,-50,-105,0,g);put(f,True,-60,700-(880-690)+10,5,g)
    put(b,False,650-690,650-500,0,g*.7)
    W.rotate(180).resize((900,900)).save(R0/'out/look.png')

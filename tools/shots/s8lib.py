"""Helpers of s8: small dim rooms, a straight rope from the rope photo, library backgrounds as they are."""
from PIL import ImageChops
from s6lib import *
_one=one;_seen={}
def one(s,name,im,pt,X,Y,k,**a):
    """Like one of s6lib, but the same picture in one shot is saved only once."""
    q=(s.name,hash(im.tobytes()),im.size,tuple(pt));r=_seen.get(q)
    if not r:_seen[q]=f'shots/{s.name}-{name}.rig.json';return _one(s,name,im,pt,X,Y,k,**a)
    s.put(r,0,0,1,name=name,**{'pivot':None,**a});return fix(s,pt,X,Y,k)
def dimbg(s,n,gain=.6,con=1,k=1,x=0,y=0,rot=0,z=-50,name='room',floor=None,fy=1760,holes=(),light=(.5,.45,.5,.8),blur=.5,W=960,H=720,w=None):
    """A darker copy of a background at 960 x 720 (about 0.3 MB). k: 1 = the whole photo. holes, fy in stage px."""
    def tex(n,k,x,y,rot):return fit(np.asarray(Image.fromarray((src(n)*255).astype('uint8')).resize((960,720),Image.LANCZOS)).astype(float)/255 if k<=1.01 else src(n),W,H,k if k<=1.01 else k/3,rot,x,y)
    a=tone(tex(n,k,x,y,rot),gain,con);S=3.15;q=lambda p:((p[0]-1440)/S+W/2,(p[1]-1080)/S+H/2)
    if floor:
        r=int(q((0,fy))[1]);f=tone(tex(floor,1,0,0,0),gain*.95);a[r:]=f[r:]*np.linspace(.6,1,H-r)[:,None];a[r-14:r]*=1.25;a[r-16:r-13]*=.4;a[r-1:r+2]*=.3
    a=a*vig(W,H,*light);im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(blur));v=np.clip(np.asarray(im)/255*50+np.random.default_rng(1).uniform(-.5,.5,(H,W)),0,50).round()/50
    m=Image.new('L',(W,H),255);d=ImageDraw.Draw(m)
    for h in holes:d.polygon([q(p) for p in h],fill=0)
    one(s,name,grey(v,m),(W/2,H/2),1440,1080,S,z=z)
def asis(s,n,x=1440,y=1080,k=1.06,z=-50,name=None,**a):s.put(f'../assets/bg-{n}/bg-{n}.rig.json',0,0,1,pivot=None,z=z,name=name or n,**a);return fix(s,(1440,1080),x,y,k)
def ropepic():
    im=flat('rope-length');im=im.rotate(31.5,expand=True,resample=Image.BICUBIC);b=im.getchannel('A').point(lambda v:255*(v>90)).getbbox();cy=(b[1]+b[3])//2;return im.crop((b[0]+60,cy-26,b[2]-60,cy+26))
def rope(s,name,A,B,z=3,th=.7,show=lambda t:True,rate=30):
    """A rope between the points A(t) and B(t)."""
    im=ropepic();L=im.width
    def f(t):
        a,b=A(t),B(t);d=math.hypot(b[0]-a[0],b[1]-a[1]);return D(x=a[0],y=a[1],turn=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),sx=max(.01,d/L)/th,show=show(t))
    one(s,name,im,(0,26),0,0,th,f=f,z=z,rate=rate)
def pt(fig,p,x,y,h):
    """Where the pixel p of a figure is when it stands at x,y with the height h (not turned)."""
    b=mask(fig);k=h/(b[3]-b[1]);return x+(p[0]-(b[0]+b[2])/2)*k,y+(p[1]-b[3])*k,k
beat=lambda t,q,d=.24:max([0]+[sin(pi*lin(a,a+d,t)) for a in q])
def hop(t,a,b,x0,x1,y0,y1,h):u=lin(a,b,t);return mix(x0,x1,u),mix(y0,y1,u)+(arc(u,h) if 0<u<1 else 0)
def droppic(g=None):
    """One long drop, cut from the photo of a water drop."""
    im=flat('water-drop-column').crop((500,10,690,470)).resize((95,230),Image.LANCZOS);im.putalpha(ImageChops.multiply(im.getchannel('A'),Image.fromarray(np.tile(np.clip(np.linspace(1.5,0,230),0,1)[:,None]*255,(1,95)).astype('uint8'))))
    im=im.transpose(Image.FLIP_TOP_BOTTOM);return ink(im,g) if g is not None else im
def drops(s,name,n,f,k=.6,z=5,g=None):
    """n drops; f(i,t) gives the move of each."""
    im=droppic(g)
    for i in range(n):one(s,f'{name}{i}',im,(47,200),0,0,k,f=(lambda i:lambda t:f(i,t))(i),z=z,rate=30)
def own(s,name,im,h,x,y,pivot='foot',f=None,z=0,flip=False,rate=30):
    """A changed copy of a figure (whole, no parts), put like s.put does."""
    b=im.getchannel('A').point(lambda v:255*(v>127)).getbbox();k=h/(b[3]-b[1])
    v={'foot':((b[0]+b[2])/2,b[3]),'mid':((b[0]+b[2])/2,(b[1]+b[3])/2),'top':((b[0]+b[2])/2,b[1])}.get(pivot) or (b[0]+(b[2]-b[0])*pivot[0],b[1]+(b[3]-b[1])*pivot[1])
    return one(s,name,im,v,x,y,k,f=f,z=z,rate=rate,**({'flip':True} if flip else {}))
def small(im,k):return im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
def rolld(s,n,X,gain,z=-50,W=960,H=720):
    """A dark background that runs past, mirrored copies side by side."""
    a=tone(fit(np.asarray(Image.fromarray((src(n)*255).astype('uint8')).resize((W,H),Image.LANCZOS)).astype(float)/255,W,H,1,0,0,0),gain,1.05)*np.linspace(.7,1.15,H)[:,None];im=grey(np.clip(a+np.random.default_rng(2).uniform(-.005,.005,a.shape),0,1));w=W*3.12
    c=math.ceil((abs(X(s.L))+3400)/w)+1
    for i in range(c):one(s,f'run{i}',im,(W/2,H/2),0,1080,3.13,f=(lambda i:lambda t:D(x=1440+i*w+X(t)))(i),z=z,rate=30,**({'flip':True} if i%2 else {}))
def shade(im,g):
    """The same picture, all greys times g."""
    a=im.getchannel('A');o=im.convert('L').point(lambda v:int(v*g)).convert('RGBA');o.putalpha(a);return o
def lightroom(s,wall='old-paper',gain=.86,floor='boards',fy=1760,con=.9,**k):dimbg(s,wall,gain,con,floor=floor,fy=fy,light=(.5,.45,.82,.95),**k)
def photo(n,w,h,k=.4,x=0,y=0,gain=1,con=1,rot=0):
    """A w x h piece of a background photo as a picture."""
    return grey(tone(fit(src(n),w,h,k,rot,x,y),gain,con))
def ragged(im,sides='LRTB',a=10,seed=1,edge=9):
    """Torn paper: ragged sides with a white edge."""
    w,h=im.size;r=random.Random(seed);wob=lambda n:[sum(r.uniform(-1,1) for _ in range(2)) for _ in range(n)]
    def prof(n):
        p=wob(n//14+3);return [mix(p[i//14],p[i//14+1],(i%14)/14)*a/2+a+r.uniform(-1,1) for i in range(n)]
    m=np.ones((h,w));e=np.zeros((h,w));Y,X=np.mgrid[0:h,0:w]
    for c,d,n in(('L',X,h),('R',w-1-X,h),('T',Y,w),('B',h-1-Y,w)):
        if c not in sides:continue
        p=np.array(prof(n));p=p[:,None] if c in 'LR' else p[None,:];m[d<p]=0;e[d<p+edge]=1
    g=np.asarray(im.convert('L')).astype(float)/255;g=np.where(e>0,.95,g);return grey(g,m*np.asarray(im.getchannel('A'))/255.)

"""Helpers of s6: rooms made from library photos (wall + floor, with holes for doors and frames), and figures placed by a pixel."""
from s4lib import *
D=dict
def dust(s,t0,x,y,h=200,w=1,z=7,n=2):
    for i in range(n):s.put('photo-smoke-low',x+(i-(n-1)/2)*180*w,y,h,'foot',f=(lambda d:lambda t:(lambda u:dict(x=d*420*w*u,s=(.45+1.0*u)*(1 if u<.7 else max(.05,(1.1-u)/.4)),show=0<u<1.1))(max(0,t-t0)))(-1 if i<n/2 else 1),z=z,rate=30,flip=bool(i%2))
def fix(s,pt,X,Y,k):m=s.cast[-1];q=list(m['_']);q[0]=X;q[1]=Y;q[2]=k;q[3]=pt;m['_']=tuple(q);return m['name']
def at(s,fig,pt,X,Y,k,**a):
    """A library figure: its pixel pt lies at X,Y; it turns and grows round that pixel."""
    s.put(fig,0,0,**a);return fix(s,pt,X,Y,k)
def pc(s,name,cuts,pt,X,Y,k,**a):pic(s,name,cuts,x=0,y=0,**a);return fix(s,pt,X,Y,k)
def one(s,name,im,pt,X,Y,k,**a):return pc(s,name,[('p',im,pt,0)],pt,X,Y,k,**a)
def src(n,quiet=False):return np.asarray(bgpic(n,quiet).convert('L')).astype(float)/255
def tone(a,gain=1,con=1,mid=.5):return np.clip((mid+(a-mid)*con)*gain,0,1)
def fit(a,w,h,k=1,rot=0,x=0,y=0):
    """A w x h piece of the photo a (it repeats as a mirror), k = its scale."""
    if rot:a=np.rot90(a)
    im=Image.fromarray((a*255).astype('uint8')).resize((max(1,int(a.shape[1]*k)),max(1,int(a.shape[0]*k))),Image.LANCZOS);a=np.asarray(im)/255.
    def ix(n,m,o):q=(np.arange(m)+o)%(2*n);return np.where(q<n,q,2*n-1-q)
    return a[ix(a.shape[0],h,y)][:,ix(a.shape[1],w,x)]
def vig(w,h,cx=.5,cy=.45,lo=.45,r=.75):
    y,x=np.mgrid[0:h,0:w];d=np.hypot((x/w-cx),(y/h-cy)*h/w*1.1)/r;return 1-(1-lo)*np.clip(d,0,1)**1.8
def grey(a,alpha=None):
    v=(np.clip(a,0,1)*63).round()/63*255;im=Image.fromarray(v.astype('uint8')).convert('RGBA')
    if alpha is not None:im.putalpha(alpha if isinstance(alpha,Image.Image) else Image.fromarray((np.clip(alpha,0,1)*255).astype('uint8')))
    return im
K=2.12
def room(s,wall,floor=None,fy=1760,holes=(),z=2,light=(.5,.45,.45,.75),name='room',cam=None):
    """wall, floor: arrays of 1440 x 1080 (fit(...)). holes: polygons in stage px."""
    a=wall.copy();q=lambda p:((p[0]-1440)/K+720,(p[1]-1080)/K+540)
    if floor is not None:
        r=int(q((0,fy))[1]);a[r:]=floor[r:]*np.linspace(.55,1,1080-r)[:,None];a[r-22:r]*=1.25;a[r-24:r-21]*=.4;a[r-2:r+3]*=.3
    a=a*vig(1440,1080,*light);m=Image.new('L',(1440,1080),255);d=ImageDraw.Draw(m)
    for h in holes:d.polygon([q(p) for p in h],fill=0)
    one(s,name,grey(a,m),(720,540),1440,1080,K,z=z)
def fade(im,a,b,ax='x'):
    """See-through at a, full at b (pixels)."""
    w,h=im.size;r=np.clip((np.arange(w if ax=='x' else h)-a)/(b-a),0,1);r=r[None,:].repeat(h,0) if ax=='x' else r[:,None].repeat(w,1)
    o=im.copy();o.putalpha(Image.fromarray((np.asarray(im.getchannel('A'))*r).astype('uint8')));return o
def ink(im,g=.05,al=1):
    """The figure as a flat shadow."""
    a=im.getchannel('A').point(lambda v:int(v*al));o=Image.new('RGBA',im.size,(int(g*255),)*3+(255,));o.putalpha(a);return o
def disc(im,c,r,ry=None):
    ry=ry or r;m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).ellipse([2*(c[0]-r),2*(c[1]-ry),2*(c[0]+r),2*(c[1]+ry)],fill=255);m=m.resize(im.size,Image.LANCZOS)
    o=im.copy();o.putalpha(ImageChops.multiply(im.getchannel('A'),m));return o
def arc(u,h):return -h*4*u*(1-u)
def sq(v):return D(sy=1-v,sx=1+.55*v)
def land(t,t0,d=6,f=2.4):return 0 if t<t0 else math.exp(-d*(t-t0))*cos(2*pi*f*(t-t0))
def on(t,a,b):return a<=t<b
def shake(*q,n=16):
    def c(t):v=sum(pulse(t,a,6)*b for a,b in q);return n*v*sin(t*71),n*v*sin(t*59+1)
    return c
def roll(s,which,X,quiet=False,depth=.6,scale=1.12,y=0):
    """A tracking background: X(t) = how far it has gone (stage px, + goes right)."""
    n0=len(s.cast);far=max(abs(X(0)),abs(X(s.L)));s.scroll(which,(1 if X(s.L)>0 else -1)*far/s.L,quiet=quiet,depth=depth,scale=scale,y=y)
    for m in s.cast[n0:]:a=list(m['_']);a[4]=lambda t:dict(x=X(t));m['_']=tuple(a)
def lit(im,g):
    """The same picture, lighter."""
    a=im.getchannel('A');o=im.convert('L').point(lambda v:min(250,int(255*(v/255)**(1/g)))).convert('RGBA');o.putalpha(a);return o
def trim(im,dx,dy):
    """Take away the paper edge on one side: the outline is moved by dx, dy and both must agree."""
    a=im.getchannel('A');b=Image.new('L',im.size,0);b.paste(a,(dx,dy));o=im.copy();o.putalpha(ImageChops.multiply(a,b));return o
def halo(im,n):
    """A white paper edge round the figure, as if it was cut out by hand."""
    a=im.getchannel('A').filter(ImageFilter.GaussianBlur(n/2)).point(lambda v:255 if v>18 else 0).filter(ImageFilter.GaussianBlur(1));o=Image.new('RGBA',im.size,(242,242,242,255));o.putalpha(a);o.alpha_composite(im);return o

# the hits of the picture on the half beats of the sound: mybeats.json has the times of the hits, as beat.py saw them before
try:MYBEATS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mybeats.json')))
except FileNotFoundError:MYBEATS={}
import shot as _shot
_save=_shot.Shot.save
def _beatsave(s):
    if MYBEATS.get(s.name):onbeat(s,*MYBEATS[s.name])
    return _save(s)
_shot.Shot.save=_beatsave

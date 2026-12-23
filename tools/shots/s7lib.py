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

# ---- s7
SH=Shot
def ru(k,a,b):return a+(b-a)*random.Random(k*7919+13).random()
def tn(im,lo,hi,g=1):
    """The figure with other tones: black -> lo, white -> hi."""
    a=np.asarray(im.convert('L')).astype(float)/255;v=lo+(hi-lo)*a**g;o=Image.fromarray((v*255).astype('uint8')).convert('RGBA');o.putalpha(im.getchannel('A'));return o
def fig(s,name,im,x,y,h,pivot='mid',**k):return pic(s,name,[('p',im,(im.width/2,im.height/2),0)],x=x,y=y,h=h,pivot=pivot,**k)
def crop(im):return im.crop(im.getchannel('A').getbbox())
def plate(s,name,a,x,y,w,h,z=-50,depth=1,f=None,flip=False,**k):
    """A flat piece of photo (array) as w x h stage px, centre x,y."""
    im=grey(a);s_=s.put;pic(s,name,[('p',im,(im.width/2,im.height/2),0)],x=x,y=y,h=h,pivot='mid',z=z,depth=depth,f=f,flip=flip,**k);return name
def rope(s,name,x,y,w,h,z=0,f=None,rate=30,lo=0,hi=1):
    """The rope photo, straight and level, w long and h thick, centre x,y."""
    im=tn(flat('rope-length'),lo,hi).rotate(32,expand=True,resample=Image.BICUBIC);b=im.getchannel('A').getbbox();im=im.crop(b);c=im.height//2;im=im.crop((60,c-34,im.width-60,c+34));n=max(1,round(w/h*68/im.width));o=Image.new('RGBA',(im.width*n,68))
    for i in range(n):o.paste(im if i%2==0 else im.transpose(Image.FLIP_LEFT_RIGHT),(i*im.width,0))
    pic(s,name,[('p',o,(o.width/2,34),0)],x=x,y=y,h=h,pivot='mid',z=z,f=f,rate=rate);return name
def slab(s,which,top,z,scale=1.3,quiet=False,x=1440,f=None,name=None,depth=1):
    s.bg(which,quiet,depth,scale);m=s.cast[-1];q=list(m['_']);q[0]=x;q[1]=top+1080*scale;q[4]=f or(lambda t:{});m['_']=tuple(q);m['z']=z;n=name or which
    while any(c['name']==n for c in s.cast[:-1]):n+='_'
    m['name']=n
def fly(lo=8,w=40,a='lwing',b='rwing'):return {a:dict(f=lambda t:lo*sin(t*w),rate=30),b:dict(f=lambda t:-lo*sin(t*w),rate=30)}
def P30(**k):return {n:dict(f=f,rate=30) for n,f in k.items()}
def pop(t,a,d=.18):return ss(a,a+d,t)+.12*spring(t-a-d*.6,3,6)
W.clear()
def vis(f):
    """A part that is there only while f(t) is true (by size: show keys get lost in thin)."""
    return dict(f=lambda t:dict(scale=(1,1) if f(t) else (.001,.001)),rate=30)
def setf(s,**k):
    m=s.cast[-1];q=list(m['_'])
    for a,b in k.items():q['x y k v f parts flip depth rate'.split().index(a)]=b
    m['_']=tuple(q)
def rain(s,z,f=None,v=5200,seed=1,n=46,g=.85,name='rain',slant=9,size=(150,420)):
    """Rain: thin streaks cut from the flame photo, on one sheet that runs past."""
    r=random.Random(seed);W_,H_=1500,1400;o=Image.new('RGBA',(W_,H_));p=tn(flat('photo-flame-blue'),.55,1);p=p.crop(p.getchannel('A').getbbox())
    for i in range(n):
        h=r.randint(*size)//2;q=p.resize((max(3,h//42+2),h),Image.LANCZOS);q.putalpha(q.getchannel('A').point(lambda v:int(v*g)));x,y=r.randint(0,W_-9),r.randint(0,H_)
        o.alpha_composite(q,(x,y)) if y+h<H_ else (o.alpha_composite(q.crop((0,0,q.width,H_-y)),(x,y)),o.alpha_composite(q.crop((0,H_-y,q.width,h)),(x,0)))
    # corners, so that the box of the sheet is always whole
    for c in((0,0),(W_-1,H_-1)):o.putpixel(c,(200,200,200,3))
    K_=2.6;P_=H_*K_/v
    for j in(0,1):
        a=math.radians(slant)
        def ff(t,j=j):
            q=(t/P_)%1+j-1;d=q*H_*K_;g_=f(t) if f else {};return dict(x=-d*sin(a),y=d*cos(a),turn=slant,**g_)
        pic(s,f'{name}{j}',[('p',o,(W_/2,H_/2),0)],x=1440,y=1080,h=H_*K_,pivot='mid',f=ff,z=z,rate=30,depth=0)
def swing(t,a,A=12,f=.8,d=1):return A*math.exp(-d*(t-a))*cos(2*pi*f*(t-a)) if t>=a else A
def zi(s):
    for m in s.cast:m['z']=round(m['z']*2)
    s.save()
_pic=pic
def pic(s,name,cuts,**k):
    """As s4lib.pic, but each picture file stays below about 680 KB (fewer greys when it is too big)."""
    r_=_pic(s,name,cuts,**k)
    for p in cuts:
        fn=f'{R}scenes/shots/{s.name}-{name}-{p[0]}.png'
        for n in(40,24,16,10,7,5):
            if os.path.getsize(fn)<680000:break
            im=Image.open(fn).convert('RGBA');a=np.asarray(im).astype(float);v=np.round(a[...,0]/255*(n-1))/(n-1)*255;v[a[...,3]==0]=0;q=np.round(a[...,3]/255*15)/15*255
            if n==40:src_=im.copy()
            o=Image.fromarray(np.dstack([v,v,v,q]).astype('uint8'),'RGBA');o.save(fn,optimize=True)
    return r_
def headless(s,name,figure,part,x,y,h,pivot,f,hf,z=2,flip=False,body={},rate=30):
    """A library figure whose head can turn round: hf(t) = dict(turn, sx). Gives t -> (X, Y, scale, turn, sx) of the neck."""
    n=s.put(figure,x,y,h,pivot,f=f,parts={part:vis(lambda t:False),**body},z=z,rate=rate,name=name)
    g=att(x,y,h,pivot,figure,part,f);p=next(p for p in rigof(figure) if p['name']==part);im=Image.open(f"{A}{figure}/{p['file']}").convert('RGBA');b=im.getchannel('A').getbbox()
    def q(t):X,Y,k_,a=g(t);d=hf(t);return X+d.get('x',0),Y+d.get('y',0),k_,a+d.get('turn',0),d.get('sx',1)
    pic(s,name+'-head',[(part,im,tuple(p['pin']),0)],x=0,y=0,h=b[3]-b[1],pivot=((p['pin'][0]-b[0])/(b[2]-b[0]),(p['pin'][1]-b[1])/(b[3]-b[1])),z=z+1,rate=rate,f=lambda t:(lambda q:dict(x=q[0],y=q[1],sx=q[2]*q[4],sy=q[2],turn=q[3]))(q(t)))
    def on(dx,dy):   # a place on the head, in px of the head picture from its pin
        def w(t):X,Y,k_,a,sx=q(t);r=math.radians(a);vx,vy=dx*k_*sx,dy*k_;return X+vx*cos(r)-vy*sin(r),Y+vx*sin(r)+vy*cos(r),a,sx
        return w
    on.box=(b[0]-p['pin'][0],b[1]-p['pin'][1],b[2]-p['pin'][0],b[3]-p['pin'][1]);return on
def about(t,*q,d=.12):
    """1, and -1 after each odd time of q: a figure that turns round, thin in the middle."""
    a=sum(ss(x-d,x+d,t) for x in q);c=cos(pi*a);return c if abs(c)>.08 else (.08 if c>=0 else -.08)
from s4lib import onbeat
@shot
def grebe_lake():
    s=Shot('grebe-lake',11,.6,(71,72));b=60/72
    s.bg('marsh',quiet=False,depth=.2,scale=1.14)
    wl=1560
    # a small grebe, a man in a boat
    def small(t):
        d=ss(3.0,3.35,t);return D(x=-330*lin(0,3,t),y=8*sin(t*2.4)-60*sin(pi*lin(2.75,3.1,t))+520*ss(3.05,3.5,t),turn=-62*ss(2.95,3.35,t),show=t<3.6)
    s.put('grebe',1180,wl+70,430,f=small,parts=D(head=lambda t:6*sin(t*2.1)),z=-4,rate=30)
    splash(s,'splash-open-crown',800,wl+30,260,3.25,z=-3,L=.8)
    up0,up1=5.0,6.3;R0=lambda t:ss(up0,up1,t);dn=lambda t:ss(9.3,10.2,t)
    look=lambda t:6*sin((t-6.6)*1.9)*ss(6.6,7,t)
    def big(t):
        r=R0(t);return D(y=2050*(1-r)-34*spring(t-up1,.9,1.7)+10*sin(t*1.6)*r+1350*dn(t),turn=2*sin(t*1.3)*r)
ONB={
    'quilt-chase':(0.87, 1.6, 1.8, 2.4, 2.87, 3.37, 3.87, 4.17, 5.13, 7.6, 8.1, 8.63),
    'own-snow':(4.37, 7.33),
    'fair-prize':(0.4, 0.97, 1.47, 2.33, 3.73, 5.8, 7.67),
    'two-lights':(3.13, 6.2, 6.47),
    'tent-shadows':(1.73, 4.5, 6.03, 8.23),
    'cock-sun':(1.13, 5.0, 5.4, 6.73),
    'pecan-bank':(2.5, 3.33, 4.2, 5.13, 8.1),
    'cotton-beast':(0.6, 1.63, 2.37, 2.87, 3.23, 6.23),
    'long-legs':(0.4, 1.1, 1.73, 2.3, 3.0, 3.43, 7.97),
    'fox-hat':(2.27, 3.83, 4.73, 5.97),
    'cat-moons':(3.5, 7.83),
    'snail-fast':(0.5, 1.07, 3.63, 4.2, 4.5, 5.3),
    'snake-strike':(4.23, 5.77),
    'frog-tongue':(6.0, 7.37),
    'cuckoo-house':(1.37, 2.83, 4.03, 7.33),
    'bird-watcher':(1.43, 2.97, 3.9, 4.37, 6.1, 7.1, 7.63, 8.07),
    'woodpecker-peck':(2.5, 4.2, 4.8, 6.6, 8.3, 8.43),
    'bat-wire':(1.17, 1.67, 2.17, 2.87, 6.4),
    'mosquito-melon':(0.17, 0.97, 1.63, 2.03, 2.47, 2.9, 3.63, 4.5, 6.57, 7.2, 7.4, 8.13),
    'lightning-photo':(1.17, 1.53, 2.0, 2.53, 2.8, 3.33, 3.7, 4.0, 4.6, 7.0),
    'owl-screw':(0.6, 1.07, 1.47, 1.87, 2.27, 3.53, 6.1),
    'periscope-bird':(4.7, 6.2),
    'jelly-cancan':(3.03, 5.97, 6.47),
    'cloud-wring':(0.63, 4.2, 5.3, 6.1),
    'mole-express':(2.5, 2.8, 3.73, 4.1, 4.97, 5.07, 6.07),
    'apple-house':(1.0, 1.4, 3.7, 4.33, 4.67, 5.27),
    'long-catch':(1.0, 1.17, 3.13, 3.63, 4.13, 4.63, 5.13, 5.63, 6.13, 6.93),
    'leaf-return':(3.0, 3.9, 5.3, 6.43, 7.17, 7.33),
    }   # shot name -> times (as the shot is written) of the hits that go onto the beat
import shot as _sh
if not hasattr(_sh.Shot,'_save0'):
    _sh.Shot._save0=_sh.Shot.save
    def _sv(s,*a,**k):
        if s.name in ONB:onbeat(s,*ONB[s.name])
        return _sh.Shot._save0(s,*a,**k)
    _sh.Shot.save=_sv
def dk2(s,which,g=.5,con=1.1,depth=.3,scale=1.25,x=1440,y=1080,name='back',f=None,z=-50,mid=.5):
    """The WHOLE background, darker or lighter (dk in s9.py shows only its top left quarter)."""
    plate(s,name,tone(fit(src(which),1440,1080,.5),g,con,mid),x,y,2880*scale,2160*scale,z=z,depth=depth,f=f)
def edge(im,r=9,v=250):
    """A white paper edge round a cut picture."""
    p=Image.new('RGBA',(im.width+4*r,im.height+4*r));p.paste(im,(2*r,2*r));a=p.getchannel('A').filter(ImageFilter.MaxFilter(2*r+1));o=Image.new('RGBA',p.size,(v,v,v,255));o.putalpha(a);o.alpha_composite(p);return o

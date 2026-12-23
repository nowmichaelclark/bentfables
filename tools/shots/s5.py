from a import *
from e import wide
W.clear()
wg=lambda d,a=22,w=14:dict(f=lambda t:d*a*sin(t*w),rate=30)
def dec(t,a,k=4):return math.exp(-k*(t-a)) if t>=a else 0
def arc(u,h):return -4*h*u*(1-u)
def land(t,a,k=6,f=2.6):return math.exp(-k*(t-a))*cos(2*pi*f*(t-a)) if t>=a else 0
def u_(t,a,d):return (t-a)/d
def sq(v,k=.6):return dict(sy=1-v,sx=1+k*v)
def dust(s,x,y,t0,h=420,z=8,d=.75,dx=500):
    for sd in(-1,1):s.put('photo-cloud-big',x,y,h,'mid',f=(lambda sd:lambda t:(lambda u:dict(x=sd*dx*(.35+u),y=-90*u,s=.35+.75*u**.5*(1-.5*u*u),turn=sd*30*u,show=0<=u<1))((t-t0)/d))(sd),z=z,flip=sd<0,rate=30)
def puff(s,x,y,t0,h=260,z=8,d=.8,dx=0,dy=-120,g=1.6):
    s.put('photo-cloud-big',x,y,h*1.5,'mid',f=lambda t:(lambda u:dict(x=dx*u,y=dy*u,s=(.35+g*.6*u)*(1-.6*u**4),turn=25*u,show=0<=u<1))((t-t0)/d),z=z,rate=30)
SF=['snowflake-3','snowflake-4','snowflake-5','snowflake-6','snowflake-8']
def snow(s,n,t0=0,t1=99,v=700,h=(60,190),z=(-3,9),dx=-200,seed=1,x=(-200,3300)):
    r=random.Random(seed)
    for i in range(n):
        a,p,H,w=r.uniform(*x),r.uniform(0,1),r.uniform(*h),r.uniform(-90,90);P=2600/(v*(.6+H/300))
        s.put(SF[(0,2,3)[i%3]],a,-200,H,'mid',f=lambda t,p=p,P=P,w=w,H=H,i=i:(lambda q:dict(x=dx*q+60*sin(t*2+i),y=2560*q,turn=w*t,show=t0+p*P<t<t1 and (t-t0-p*P)%P<P-.07))(((t-t0-p*P)%P)/P if t>t0+p*P else 0),z=z[i%2],rate=30)

RA=math.degrees(math.atan2(649,1016))
def rope(s,P,n,z,w=1.12,name='rope',till=99):
    """A rope of pictures along P(u,t): n pieces, each turned and sized to its own place."""
    d=lambda p,q:math.hypot(p[0]-q[0],p[1]-q[1])
    for i in range(n):
        L0=max(60,d(P(i/n,0),P((i+1)/n,0)))
        def f(t,i=i,L0=L0):
            a,b=P(i/n,t),P((i+1)/n,t);return dict(x=(a[0]+b[0])/2,y=(a[1]+b[1])/2,s=max(.03,d(a,b)/L0),turn=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))-RA,show=t<till)
        s.put('rope-length',0,0,649*L0*w/1206,'mid',f=f,z=z,rate=30,name=f'{name}{i}')
def at(x0,y0,h,w,g,u,v,pv=(.5,1)):
    """Where the point (u,v) of a figure is, when g moves it about its pivot pv."""
    a=math.radians(g.get('turn',0));dx=(u-pv[0])*w*g.get('sx',1)*g.get('s',1);dy=(v-pv[1])*h*g.get('sy',1)*g.get('s',1);return x0+g.get('x',0)+dx*cos(a)-dy*sin(a),y0+g.get('y',0)+dx*sin(a)+dy*cos(a)
hopu=lambda t,q,d,h:(lambda u:arc(u,h) if 0<u<1 else 0)((t-q)/d)

def onbeat(s,*hits):
    """Bend the clock of the shot a little, so that each hit (its time as seen now) comes on the nearest half beat of the sound. The first beat sounds at 0.085 s."""
    h=30/float(s.d['music']['request'].split('=')[1]);P=[(0,0)]
    for t in hits:
        n=.085+round((t-.085)/h)*h;a,b=P[-1]
        if n>a+.05 and .7<(t-b)/(n-a)<1.45:P.append((n,t))
    def g(t):
        for (a,b),(c,d) in zip(P,P[1:]):
            if t<=c:return b+(d-b)*(t-a)/(c-a)
        return P[-1][1]+t-P[-1][0]
    sh=lambda f:(lambda t:f(g(t)))
    for m in s.cast:
        a=list(m['_']);a[4]=sh(a[4]);a[5]={k:({**v,'f':sh(v['f'])} if isinstance(v,dict) and 'f' in v else sh(v) if callable(v) else v) for k,v in a[5].items()};m['_']=tuple(a)
    s.cam=sh(s.cam);Q=[(b,a) for a,b in P]
    s.cuts=[next((a+(c-a)*(q-b)/(d-b) for (b,a),(d,c) in zip(Q,Q[1:]) if q<=d),q-Q[-1][0]+Q[-1][1]) for q in s.cuts]
@shot
def snow_gears():
    s=Shot('snow-gears',7.2,.2,(301,120));b=.5;s.bg('leaves-ground',quiet=True,depth=1,scale=1.15);C=(1440,1080)
    jam=5.2
    def ang(t):   # clockwork: a tick on each half beat, then faster
        if t<1.5:return 0
        q=min(t,jam)-1.5;n=q/(b/2);k=int(n);f=n-k;base=20*(k+ss(0,.45,f));fast=max(0,min(t,jam)-2.9);return base+330*fast*fast*.55
    A=ang(jam);j=lambda t:7*dec(t,jam,4)*sin((t-jam)*50)
    P=[(0,0,980,1)]+[(760*cos(math.radians(a)),640*sin(math.radians(a)),900,-1) for a in(42,138,222,318)]
    for i,(x,y,h,d) in enumerate(P):
        t0=.05+i*.25
        def f(t,x=x,y=y,d=d,i=i,t0=t0):
            u=lin(t0,t0+.45,t);v=max(0,t-jam-.12-.05*i) if i else 0;m=1+3.4*v
            return dict(x=x*m,y=y*m,s=mix(2.6,1,u*u)*(1+.10*spring(t-t0-.45,3,6)),turn=(1-u)*160+d*(ang(t))+(30 if i else 0)+j(t)+d*560*v,show=t>=t0)
        s.put(SF[(i*2)%5],*C,h,'mid',f=f,z=1 if i else 2,rate=30)
    on=2.6;off=4.35
    def frog(t):
        if t<on:u=lin(on-.6,on,t);return dict(x=mix(-1900,0,u),y=mix(900,0,u),s=1+.5*sin(pi*u),turn=65)
        if t<off:a=65+ang(t)-ang(on);return dict(turn=a,s=1-.12*land(t,on),x=0)
        q=t-off;return dict(x=2500*q,y=-1500*q,turn=65+ang(off)-ang(on)+900*q,s=1+1.2*q,show=q<1.2)
    sp=lambda t:clamp((t-2.9)/1.2)*(t<jam)
    s.put('frog-seen-from-above',*C,640,'mid',f=frog,parts=dict(lfore=lambda t:8*sp(t),rfore=lambda t:-8*sp(t),lhind=lambda t:-8*sp(t),rhind=lambda t:8*sp(t)),z=5,rate=30)
    def toad(t):
        u=lin(jam-.5,jam,t);w=lin(6.3,6.45,t);return dict(x=mix(300,0,u),y=mix(1900,0,u),s=mix(1.9,1,u)*(1-.14*land(t,jam,5,2.4))-.0,turn=-10*(1-u)+4*sin(t*3)*(t>jam+.6),sx=1+.06*sin(t*9)*(t>jam+.5),show=t>jam-.5)
    s.put('toad-from-above',*C,1150,'mid',f=toad,parts=dict(lfore=lambda t:6*sin(t*4),rfore=lambda t:-6*sin(t*4)),z=6,rate=30)
    lf=5.95;s.put('snowflake-6',C[0]-10,C[1]+20,1300,'mid',f=lambda t:(lambda u:dict(s=mix(2.6,1,u*u)*(1+.1*spring(t-lf,3,5)),turn=300*(1-u)+(0 if t<lf else 420*(t-lf)**1.3),show=t>lf-.45))(lin(lf-.45,lf,t)),z=7,rate=30)
    for q,(bk,hh,tt) in enumerate(((6.45,470,-12),)):s.put('frog-seen-from-above',C[0],C[1]+40,hh,'mid',f=(lambda bk,tt:lambda t:(lambda u:dict(x=mix(1900,0,u),y=mix(-1300,0,u),s=(1+.6*sin(pi*u))*(1-.14*land(t,bk)),turn=mix(-400,tt,u)+(420*(max(0,t-lf)**1.3-(bk-lf)**1.3) if t>bk else 0),show=t>bk-.5))(lin(bk-.5,bk,t)))(bk,tt),z=8,rate=30)
    s.cam=lambda t:(1440+14*dec(t,jam,5)*sin(t*70),1080,mix(1.0,1.12,ss(2,5,t))-.1*ss(jam,jam+.4,t));s.save()

@shot
def mask_crab():
    s=Shot('mask-crab',7.6,.4,(302,132));b=60/132;s.bg('boards-slant',quiet=False,depth=1,scale=1.2)
    up=b*2;t2=b*7;off=b*13.5
    def walk(t):   # jerks to the side
        n=(t-up-b)/(b/2)
        if n<0:return 0,0
        k=int(n);f=ss(0,.6,n-k);X=[0,-160,-330,-130,120,330,160,-60,-230,-90,60,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0];return mix(X[min(k,25)],X[min(k+1,26)],f),(k+f)
    leg=lambda sg,p:dict(f=lambda t:sg*5*sin(t*26+p),rate=30)
    lg=dict(lfront=leg(1,0),lrear=leg(1,2),lback=leg(1,4),rfront=leg(-1,1),rrear=leg(-1,3),rback=leg(-1,5))
    base=lambda t:dict(x=walk(t)[0]-420*ss(t2,t2+.8,t),y=-40*abs(sin(walk(t)[1]*pi)),turn=5*sin(walk(t)[1]*pi)+4*spring(t-up,3,3))
    s.put('crab-long-legs',1440,1130,1750,'mid',f=lambda t:{**base(t),'s':max(.05,.34+.66*ss(up,up+.16,t)+.16*spring(t-up-.12,2.6,5)),'show':t>up-.02},parts=lg,z=2,rate=30)
    def mk(t):
        g=base(t);q=t-off
        g.update(s=1+.05*sin(t*30)*ss(up-.55,up-.1,t)*(t<up)+.12*spring(t-up,3,5))
        if t<up:g['turn']=4*sin(t*44)*ss(up-.6,up-.1,t);g['y']=-60*ss(up-.2,up,t)
        if q>0:g.update(x=g['x']-1100*q,y=-1900*q+1500*q*q,turn=-500*q,s=1+.8*q)
        return g
    s.put('party-mask',1440,1010,960,'mid',f=mk,z=4,rate=30)
    # under the mask: a smaller mask
    s.put('party-mask',1440,960,400,'mid',f=lambda t:{**base(t),'s':1+.25*spring(t-off,3,4),'show':t>off-.1},z=3,rate=30,name='small')
    # a partner comes: a lobster in a royal crown
    def lob(t):
        u=ss(t2-.1,t2+.8,t);w=t-t2-.8;return dict(x=mix(1900,0,u)+60*sin(t*2*pi/(2*b)),y=-50*abs(sin(t*2*pi/(2*b))),turn=(mix(-50,0,u)+13*sin(t*2*pi/(2*b))-9*spring(t-off,2,2)))
    s.put('spiny-lobster',2230,1180,1750,'mid',f=lob,parts=dict(tail=lambda t:4*sin(t*9)),z=5,rate=30)
    s.put('grape-branch' if 0 else 'royal-crown',2230,1180,520,'mid',f=lambda t:(lambda g:(lambda a:dict(x=g['x']+640*sin(a),y=g['y']-640*cos(a)-430*sin(pi*lin(off,off+.6,t)),turn=g['turn']+360*ss(off,off+.6,t)))(math.radians(g['turn'])))(lob(t)),z=6,rate=30)
    for i,(x,y,a) in enumerate(((330,300,-30),(2600,330,40),(420,1880,70),(2560,1900,200),(1440,170,10))):leaf(s,LV[7+i],x,y,430,(lambda a,i:lambda t:dict(turn=a+5*spring(t-up,2,2)+6*sin(t*1.5+i)))(a,i),z=0)
    s.cam=lambda t:(1440+16*dec(t,up,6)*sin(t*70),1080,mix(1.25,1,ss(up-.05,up+.3,t))+.05*sin(t));onbeat(s,0.93,1.53,1.87,2.33,2.80,5.80,6.20,7.17);s.save()

@shot
def rake_face():
    s=Shot('rake-face',7.6,.3,(303,112));b=60/112;s.bg('leaves-ground',quiet=False,depth=1,scale=1.15);r=random.Random(6)
    ST=[(b*.4,430),(b*2.2,1060),(b*4,1700)];D=b*1.4;tick=b*7.4;gig=tick+b*.9;fl=b*12
    rx=lambda t,a:mix(-350,3700,(lambda u:u*u*(3-2*u))(lin(a,a+D,t)))
    lau=lambda t:t>=gig
    fac=lambda t:dict(y=-26*abs(sin(t*20))*lau(t),turn=2.5*sin(t*13)*lau(t)+2*sin(t*2),**sq(.11*ss(gig-.22,gig-.02,t)*(not lau(t))-.12*land(t,gig,5,2.4)+.10*land(t,fl,6,2.6)))
    s.put('grinning-head',1440,1090,1950,'mid',f=lambda t:{**fac(t),'show':not lau(t)},parts=dict(jaw=lambda t:-2+3*sin(t*3)*ss(b*5.6,b*6,t)),z=1,rate=30)
    s.put('laughing-head',1440,1060,2150,'mid',f=lambda t:{**fac(t),'show':lau(t)},z=1,rate=30)
    # last: the biggest leaf comes down flat on his face, and he laughs on under it
    leaf(s,LV[8],1440,1230,1500,lambda t:(lambda u:dict(x=520*sin(5*(1-u))*(1-u)+14*sin(t*31)*(u>=1),y=-2300*(1-u**1.6)-46*abs(sin(t*20))*(u>=1),turn=50*(1-u)+5*sin(t*13)*(u>=1),show=t>fl-.75,**sq(.18*land(t,fl,6,2.6))))(lin(fl-.75,fl,t)),z=12)
    k=0
    for row,(a,yy) in enumerate(ST):
        for i in range(44):
            x=r.uniform(560,2320) if i>9 else r.uniform(-50,2900);y=yy+r.uniform(-360,360);tr=r.uniform(0,360);L=(7,8,9,10,11,7,8)[k%7];k+=1
            def f(t,x=x,y=y,a=a,tr=tr,i=i,row=row):
                R=rx(t,a)+60*sin(i*2.1);hit=t>=a and R>x-30;X=max(x,R+20) if hit else x;m=X-x
                # at the end the laugh calls the leaves back over him
                return dict(x=X,y=y+m*.03*sin(i)-40*abs(sin(m/200)),turn=tr+m*.14*(1 if i%2 else -1)+3*sin(t*2+i)*0,s=1+.12*min(1,m/200))
            leaf(s,LV[L],0,0,r.uniform(520,700),f,z=2+k%4)
    for q,(a,yy) in enumerate(ST):
        s.put('garden-rake',0,yy-180,430,(.1,.6),f=lambda t,a=a:dict(x=rx(t,a),y=20*sin(t*20),turn=-3,show=a<t<a+D),z=8,rate=30,name=f'rake{q}')
    def tk(t):
        x,y=path([(tick-.7,3000,900),(tick-.05,1640,1120),(tick+.2,1500,1080)],t);return dict(x=x+90*sin((t-tick)*17)*(t>tick),y=y+50*sin((t-tick)*17+1)*(t>tick),turn=-14+7*sin((t-tick)*17)*(t>tick),show=t>tick-.7)
    s.put('garden-rake',0,0,380,(.1,.6),f=tk,z=9,rate=30)
    for i in range(26):   # the laugh blows leaves out of his mouth
        t0=gig+.25+.1*i;a=r.uniform(-pi,0) if i%4 else r.uniform(0,pi);v=r.uniform(1500,2400);leaf(s,LV[7+i%5],1440,1330,420,(lambda t0,a,v,i:lambda t:(lambda q:dict(x=v*cos(a)*q,y=v*sin(a)*q+500*q*q,turn=600*q+i*40,s=.25+1.3*q,show=0<=q<1.6))(t-t0))(t0,a,v,i),z=6)
    s.cam=lambda t:(1440,1080,1+.10*ss(b*5,tick,t)-.03*ss(gig,gig+.15,t));onbeat(s,4.50);s.save()

@shot
def clown_face():
    s=Shot('clown-face',7.6,.1,(304,126));b=60/126;s.bg('stage',quiet=False,depth=.15,scale=1.4)
    T=[b*1.2,b*2.9,b*4.6,b*6.1];peek=b*8.2;honk=b*11
    jolt=lambda t:sum(land(t,q,7,3) for q in T)
    lau=lambda t:t>=honk
    H=lambda t:dict(y=26*jolt(t)-30*abs(sin(t*20))*lau(t),turn=2*sin(t*1.7)+3*spring(t-T[1],2,3)-7*ss(peek,peek+.3,t)*(1-ss(honk-.1,honk,t)),**sq(.035*jolt(t)))
    s.put('grinning-head',1440,2210,2020,f=H,parts=dict(jaw=lambda t:4*sin(t*12)*ss(T[3]+.1,T[3]+.3,t)*(1-ss(peek-.1,peek,t))+4*sin(t*26)*lau(t)),z=2,rate=30)
    def on(px,py,t):   # a point of the face, moved with it
        g=H(t);a=math.radians(g['turn']);x,y=(px-1440)*g['sx'],(py-2210)*g['sy'];return 1440+x*cos(a)-y*sin(a),2210+x*sin(a)+y*cos(a)+g['y']
    def nose(t):
        x,y=on(1470,1250,t);u=lin(T[0]-.45,T[0],t);q=t-honk;g=dict(x=mix(3300,x,u),y=mix(500,y,u)-300*sin(pi*u),turn=500*(1-u),s=1-.0,**sq(.35*land(t,T[0],7,3)+.4*ss(honk-.18,honk-.04,t)*(t<honk)))
        if q>0:g.update(x=x-300*q,y=y-900*q+2600*q*q,turn=-600*q,sx=1,sy=1)
        return g
    s.put('apple',0,0,430,'mid',f=nose,z=6,rate=30)
    for sd in(-1,1):
        for i in range(5):
            def f(t,sd=sd,i=i):
                a=-.9+i*.42;px,py=1440+sd*(640+170*cos(a)),900+300*sin(a)*1.3;x,y=on(px,py,t);t0=T[1]+.035*i;u=lin(t0-.4,t0,t);q=max(0,t-honk);return dict(x=mix(1440+sd*2600,x,u)+sd*1500*q,y=mix(300+i*200,y,u)-500*q*(1.5-i*.4)+1500*q*q,turn=sd*(62+i*22)+300*(1-u)*sd+6*spring(t-t0,3,4)+500*q*sd,s=1+.0*u)
            leaf(s,LV[7+i],0,0,760,f,z=1)
    ln=honk+1.55;CL=lambda t:dict(x=mix(1500,60,ss(peek-.25,peek+.15,t))-330*ss(honk-.35,honk-.1,t)+230*ss(honk,honk+.3,t),turn=-14+4*spring(t-peek-.1,2,3)-8*ss(honk-.35,honk-.1,t)-5*spring(t-ln,2.4,3),y=-40*abs(sin(t*20))*lau(t)*(t<ln-.3)+60*land(t,honk+.75,6,2.6)+50*land(t,ln,6,2.6))
    clown=lambda t:dict(x=CL(t)['x']+40,y=CL(t)['y'])
    # the nose comes down again: on him
    s.put('apple',0,0,250,'mid',f=lambda t:(lambda u,c:dict(x=mix(900,1880,u)+c['x'],y=mix(-300,1345,u*u)+c['y'],turn=700*(1-u),show=t>ln-.45,**sq(.35*land(t,ln,7,3))))(lin(ln-.45,ln,t),clown(t)),z=9,rate=30,name='own')
    def hat(t):
        x,y=on(1500,240,t);u=lin(T[2]-.4,T[2],t);q=max(0,t-honk);v=clamp(q/.75);c=clown(t);return dict(x=mix(x,2110+c['x'],v),y=mix(mix(-700,y,u*u),790+c['y'],v)+arc(v,900),turn=mix(9,372,v)+3*spring(t-T[2],3,3),**sq(.25*land(t,T[2],6,3)+.3*land(t,honk+.75,6,3)))
    s.put('pot-pie',0,0,430,(.5,1),f=hat,z=9,rate=30)
    def bow(t):
        x,y=on(1450,2090,t);u=ss(T[3]-.9,T[3],t);q=max(0,t-honk);return dict(x=mix(-500,x,u)-500*q,y=mix(700,y,u)+120*sin(t*9)*(1-u)-1300*q-60*sin(q*9),turn=20*(1-u)*sin(t*7)-14*(q>0))
    fl=lambda sg:dict(f=lambda t:dict(scale=(1 if T[3]<t<honk else .35+.65*abs(sin(t*17)),1)),rate=30)
    s.put('butterfly-dark',0,0,620,'mid',f=bow,parts=dict(lwing=fl(1),rwing=fl(-1)),z=6,rate=30)
    # the real clown looks in from the side, and squeezes the nose
    s.put('clown',2700,2500,1900,f=CL,parts=dict(head=lambda t:-7*ss(peek,peek+.2,t)+4*sin(t*11)*lau(t)*(t<honk+.6)),z=8,rate=30)
    s.cam=lambda t:(1440,1090,.90+.05*ss(0,peek,t)-.05*ss(peek,peek+.4,t));onbeat(s,0.60,1.40,2.20,2.93,4.00,4.97,5.27,6.80);s.save()

@shot
def skull_flats():
    s=Shot('skull-flats',8,.1,(305,138));b=60/138;s.bg('night-stars',quiet=False,depth=.2,scale=1.2)
    H=2750;w=H*1134/1239;X0=1440-w*.515;Y0=1200-H*.60;pt=lambda u,v:(X0+w*u,Y0+H*v)
    L=pt(.335,.60);R=pt(.69,.60);N=pt(.525,.735)
    play=b*1.4;yell=b*4;boot=b*6.6;stop=b*7.5;bl=b*9.4;b2=b*13.4;h2=b2+.3;tb=h2+.75
    note=lambda t:(play<t<stop)*abs(sin(t*pi/b*2))
    jaw=lambda t:dict(turn=1.2*sin(t*2*pi/(2*b))*(play<t<stop)+3*spring(t-stop,3,3)+2.5*spring(t-bl,4,2.5)-4*spring(t-h2,3,3)+3*spring(t-tb,3,3),y=20*note(t)-60*dec(t,bl,4)*abs(sin(t*30)))
    s.put('crowned-skull',X0+w/2,Y0+H/2,H,'mid',f=jaw,z=1,rate=30)
    def tr(t):
        u=ss(play-.35,play,t);d=ss(stop,stop+.18,t);k=u*(1-d);return dict(s=max(.02,k)*(1+.10*note(t)),turn=-8*note(t)+18*d,x=-260*(1-k),show=play-.35<t<stop+.18)
    s.put('trombone-man',R[0]-330,R[1]+130,640,(.05,.8),f=tr,z=3,rate=30)
    def an(t):
        u=ss(yell-.25,yell,t);d=ss(boot+.9,boot+1.1,t);k=u*(1-d)*(1+.12*spring(t-yell,3,4));return dict(s=max(.02,k),y=-50*abs(sin(t*15))*(t>yell),turn=-6+6*sin(t*15),show=yell-.25<t<boot+1.1)
    s.put('angry-man',L[0]-40,L[1]+330,980,(.5,.95),f=an,parts=dict(arm_left=wg(1,12,24),arm_right=wg(-1,12,24),head=wg(1,6,19)),z=3,rate=30)
    bt=lambda t:lin(boot,stop,t)
    s.put('old-boots',0,0,560,'mid',f=lambda t:(lambda u,q:dict(x=mix(L[0]+120,R[0]+40,u)-500*q,y=mix(L[1]-250,R[1]-40,u)-380*sin(pi*u)-300*q+2600*q*q,turn=720*u-300*q,show=boot<=t<stop+1.2))(bt(t),max(0,t-stop)),z=6,rate=30)
    a2=bl+b*1.6
    s.put('old-boots',0,0,560,'mid',f=lambda t:(lambda u,q:dict(x=mix(R[0]+60,N[0]+420,u)+300*q,y=mix(R[1]-250,N[1]-40,u)-330*sin(pi*u)-500*q+2600*q*q,turn=540*u+300*q,show=b2<=t<h2+1.2))(lin(b2,h2,t),max(0,t-h2)),z=7,rate=30,name='boots2')
    # quiet for a moment; then the trombone is back, in the other eye
    s.put('trombone-man',L[0]+330,L[1]+130,640,(.05,.8),flip=True,f=lambda t:(lambda k:dict(s=max(.02,k*(1+.12*abs(sin((t-tb)*pi/b*2)))),turn=8*abs(sin((t-tb)*pi/b*2)),show=t>tb-.2))(ss(tb-.2,tb,t)+.2*spring(t-tb,3,4)),z=5,rate=30,name='back')
    for i in range(3):s.put('star-shaded',L[0]-330,L[1]-90,230,'mid',f=(lambda t0,i:lambda t:(lambda q:dict(x=-420*q,y=-(600+130*i)*q,turn=-260*q,s=.3+.8*q,show=0<=q<.9))(t-t0))(tb+.05+i*b*.5,i),z=6,rate=30)
    s.put('angry-man',R[0]+40,R[1]+330,980,(.5,.95),f=lambda t:dict(s=max(.02,ss(a2-.2,a2,t)*(1+.14*spring(t-a2,3,4))),y=-70*abs(sin(t*15))*(1-ss(h2,h2+.2,t)*(1-ss(tb,tb+.1,t)))-190*abs(sin((t-tb)*13))*(t>tb),turn=6+7*sin(t*15)*(1-ss(h2,h2+.2,t)*(1-ss(tb,tb+.1,t))),show=t>a2-.2),parts=dict(arm_left=wg(1,12,24),arm_right=wg(-1,12,24),head=wg(1,6,19)),z=3,rate=30)
    # the horn comes back, from the nose
    nb=lambda t:clamp((t-bl)/.12)
    s.put('trumpet-long',N[0],N[1],420,(0,.5),f=lambda t:(lambda k:dict(s=max(.02,k*(1+.14*abs(sin(t*pi/b*2)))),turn=14+5*sin(t*22)*(t<h2)+420*max(0,t-h2),x=900*max(0,t-h2),y=-500*max(0,t-h2)+3000*max(0,t-h2)**2,show=t>bl-.3))(ss(bl-.3,bl,t)+.25*spring(t-bl,3,3)),z=5,rate=30)
    for i in range(3):
        t0=bl+.1+b*i*1.1;s.put('star-shaded',N[0]+1150,N[1]+200,330,'mid',f=(lambda t0,i:lambda t:(lambda q:dict(x=(150+160*i)*q,y=-1000*q+200*q*q,turn=300*q,s=.3+q,show=0<=q<1.4))(t-t0))(t0,i),z=6,rate=30)
    for i,(p,t0) in enumerate(((R,play+.05),(R,play+b),(R,play+2*b),(R,play+3*b),(R,play+4.2*b),(R,play+5.2*b))):
        s.put('star-shaded',R[0]+330,R[1]-90,230,'mid',f=(lambda t0,i:lambda t:(lambda q:dict(x=520*q+60*sin(q*9),y=-(600+130*(i%3))*q,turn=260*q,s=.3+.8*q,show=0<=q<.9))(t-t0))(t0,i),z=4,rate=30)
    s.cam=lambda t:(1440+30*sin(t*.9),1200,1.0+.12*ss(yell,boot,t)-.10*ss(bl-.2,bl+.1,t)+.02*0);onbeat(s,0.63,3.33,6.17);s.save()

@shot
def flea_strong():
    s=Shot('flea-strong',8,.1,(306,100));b=.6;s.bg('stage',quiet=False,depth=.3,scale=1.35)
    G=1640;cat=b*3;tos=b*6;c2=b*7.6;bow=b*9.4;fall=b*11.4
    hits=[cat,c2]
    dr=lambda t:sum(.10*land(t,q,6,2.6) for q in hits)+.3*land(t,fall+.33,5,2.4)*(t<9)
    s.put('drum',1440,3050,1650,(.55,1),f=lambda t:sq(dr(t),.5),z=1,rate=30)
    strain=lambda t:(cat<t<tos)*sin(t*46)+(c2<t<bow)*sin(t*40)
    def fl(t):
        g=dict(y=0,x=8*strain(t),**sq(.05*sin(t*5)+sum(.3*land(t,q,5,2.4) for q in hits)-.16*ss(tos-.06,tos+.05,t)*(1-ss(tos+.2,tos+.4,t))))
        if t<b*1:u=lin(0,b,t);g.update(x=mix(1900,0,u),y=arc(u,900))
        q=t-bow
        if q>0:u=clamp(q/.5);g.update(x=mix(0,-820,u),y=arc(u,420)-90*abs(sin(t*9))*0,turn=-16*ss(.6,.75,q)*(1-ss(1.05,1.25,q)))
        return g
    s.put('flea',1440,G,620,(.5,1),f=fl,parts=dict(head=lambda t:5*sin(t*13)),z=4,rate=30)
    top=G-590
    def el(t):
        if t<tos:u=lin(cat-.55,cat,t);y=mix(-1500,0,u*u)+26*strain(t)*.5;g=dict(y=y+60*land(t,cat,5,2.4),turn=3*sin(t*11)*(t>cat))
        elif t<c2:u=lin(tos,c2,t);g=dict(y=arc(u,900),turn=360*ss(0,1,u))
        elif t<fall:g=dict(y=60*land(t,c2,5,2.4),turn=4*sin(t*9)*(1-ss(bow,bow+.1,t)))
        else:q=t-fall;yy=min(620,3300*q*q*1.7);g=dict(y=yy,turn=0,**sq(.25*land(t,fall+.33,5,2.4)))
        g['show']=t>cat-.6;return g
    kick=lambda t,p:dict()
    s.put('elephant',1440,top+20,1080,(.55,1),f=el,parts=dict(trunk=lambda t:7*sin(t*(12 if t<bow else 3)),tail=lambda t:6*sin(t*15),leg=lambda t:4*sin(t*18)*(t<bow),leg_far=lambda t:-4*sin(t*18)*(t<bow),head=lambda t:4*sin(t*4) if t<bow else 4*ss(bow+.6,bow+.8,t)*(1 if int((t-bow)*3)%2 else -1)),z=3,rate=30)
    dust(s,1440,1650,fall+.33,460,6,.7,650)
    s.put('flea',1440-820,G,620,(.5,1),f=lambda t:dict(show=False),z=0)
    s.cam=lambda t:(1440+20*dec(t,fall+.33,4)*sin(t*70),mix(1130,1010,ss(cat-.4,cat,t)),1.12-.14*ss(cat-.5,cat,t)+.08*ss(bow+.4,fall,t)-.06*ss(fall,fall+.3,t));s.save()

@shot
def high_striker():
    s=Shot('high-striker',7.6,.7,(307,120));b=.5;s.bg('sky-dusk',quiet=False,depth=0,scale=1.12)
    hit=b*4;bell=hit+1.25;fall=bell+.55;clk=fall+1.05;BY=-3350;wk=clk+1.25;hd=.36
    # the bell gets up and walks, with the man inside and the rider on top
    hp=lambda t:(lambda n:(int(n),n-int(n)))(max(0,t-wk)/hd)
    wx=lambda t:-250*(hp(t)[0]+ss(.1,.9,hp(t)[1]));wy=lambda t:-170*sin(pi*hp(t)[1]);wr=lambda t:(7*sin(pi*hp(t)[1])*(-1)**hp(t)[0]);wq=lambda t:.10*ss(wk-.25,wk-.03,t)*(t<wk)+(.10*(1-ss(0,.25,hp(t)[1])) if t>wk+hd else 0)
    s.put('clock-tower',860,2500,6300,z=-3)
    # hammer
    def hm(t):
        a=16*ss(b,hit-.35,t)-84*ss(hit-.2,hit,t)+10*spring(t-hit,3,3)+68*ss(hit+.45,hit+1,t);return dict(turn=a,y=30*land(t,hit,6),show=t<clk+.03)
    s.put('hammer-man',2140,2420,1500,(.6,1),f=hm,parts=dict(head=lambda t:6*ss(clk-1.2,clk-.9,t)*-1),z=3,rate=30)
    s.put('drum',930,2560,760,(.55,1),f=lambda t:sq(.35*land(t,hit,6,3)),z=2,rate=30)
    def gp(t):
        if t<hit:return dict(turn=2*sin(t*20)*(t>b*2),y=0)
        if t<bell:u=(t-hit)/(bell-hit);return dict(y=mix(0,BY-1330,1-(1-u)**1.6),turn=-90+8*sin(t*30),**dict(sx=1.25-.25*u,sy=.8+.2*u))
        q=t-bell;land_=clk+.55
        if t<land_:u=q/(land_-bell);return dict(x=mix(0,1180,u),y=mix(BY-1330,-1000+60,u)+arc(u,900),turn=-90+810*u)
        return dict(x=1180+wx(t)-wr(t)*18,y=-1000+60+wy(t)+130*wq(t)-(90*sin(pi*hp(t)[1])*(t>wk)),turn=wr(t)*.6,**sq(.3*land(t,land_,6,2.6)))
    s.put('guinea-pig',900,1840,330,(.5,1),f=gp,parts=dict(head=lambda t:5*sin(t*9),leg=wg(1,8,22),leg_far=wg(-1,8,22)),z=6,rate=30)
    s.put('church-bell',0,0,1330,'top',f=lambda t:(lambda q:dict(x=mix(930,2080,clamp(q/1.05))+wx(t) if t>fall else 930,y=BY-1000+(mix(0,2500-1330*1.27-(BY-1000),min(1,q/1.05)**2) if t>fall else 0)-90*dec(t,clk,5)*abs(sin((t-clk)*16))+wy(t)+1600*wq(t),s=1+.27*clamp(q/1.05),turn=22*spring(t-bell,2,1.2)*(t<fall)+8*sin(q*6)*(0<q<1.05)+5*spring(t-clk,3,3)+wr(t),**sq(.12*land(t,clk,6,3)+wq(t))))(t-fall),z=5,rate=30)
    puff(s,930,1900,hit,260,7,.5);dust(s,2080,2050,clk,460,7,.8,800)
    for i in range(5):s.put('star-shaded',930,BY+100,360,'mid',f=(lambda i:lambda t:(lambda q:dict(x=1100*q*cos(i*1.257),y=1100*q*sin(i*1.257),turn=300*q,s=1-q*.8,show=0<=q<.6))(t-bell))(i),z=6,rate=30)
    s.put('cloud-hollar',2300,-700,420,'mid',f=lambda t:dict(x=-50*t),z=-4);s.put('cloud-hollar',300,-1900,520,'mid',f=lambda t:dict(x=50*t),z=4);s.put('photo-cloud-big',2300,-2900,900,'mid',f=lambda t:dict(x=-30*t),z=-4)
    def cam(t):
        y=1150
        if t>hit:y=mix(1150,BY-150,ss(hit+.02,bell+.05,t))
        if t>fall:y=mix(BY-150,1150,(lambda u:u*u*(3-2*u))(lin(fall+.05,clk,t)))
        return 1440,y+22*dec(t,clk,5)*sin(t*60)+18*dec(t,hit,6)*sin(t*60),1.0
    s.cam=cam;s.save()

@shot
def robot_key():
    s=Shot('robot-key',8,.15,(308,120));b=.5;s.bg('city-dusk',quiet=False,depth=.4,scale=1.25)
    ST=[b*(1+i) for i in range(5)];die=b*6;key=b*8.2;go=b*11;fly=b*13.4;foot=lambda t:sum(ss(q-.28,q,t) for q in ST)
    z=lambda t:.34+.133*foot(t)
    def rb(t):
        n=foot(t);d=ss(die,die+.7,t)*(1-ss(go-.1,go,t));g=dict(x=0,y=-90*sum(sin(pi*lin(q-.28,q,t)) for q in ST)*z(t)+(1-n/5)*-430,turn=6*sin(pi*n)*0+7*sin(n*pi+pi/2)*(t<die)*(1 if n<5 else -1)*.9+9*d+2*spring(t-die-.6,2,2),s=z(t))
        v=(go<t<fly);w=ss(key+.5,key+.7,t)*(1-ss(go-.2,go,t));g['turn']+=11*sin(t*26)*v+1.2*w*sin(t*60);g['y']-=130*abs(sin(t*21))*v
        k=.10*sum(land(t,q,8,3) for q in ST)+.06*d-.25*ss(fly-.05,fly+.1,t)+.2*ss(fly-.3,fly-.06,t)*(t<fly-.05);g.update(sy=1-k,sx=1+.5*k)
        if t>fly:q=t-fly;g['y']-=5200*q*q+900*q
        return g
    s.put('toy-robot',900,2330,2350,f=rb,z=2,rate=30)
    # the key is a side view, as long as he is wide; a squirrel runs on top of it and rolls it round
    KX,KY,KH=1210,1240,640;KW=KH*1239/451
    roll=lambda t:(max(0,min(t,go)-key-.3)*7 if t<go else (go-key-.3)*7+(t-go)*15)
    def kk(t):
        u=ss(key-.7,key,t);q=max(0,t-fly);c=cos(roll(t));return dict(x=mix(1900,0,u)+9*sin(t*40)*(go<t<fly),y=-60*spring(q,2,2)*(q>0),turn=1.5*sin(t*13)*(key<t<go),sy=c if abs(c)>.18 else .18*(1 if c>=0 else -1),show=t>key-.72)
    s.put('old-key',KX,KY,KH,(0,.38),f=kk,z=1,rate=30)
    s.put('photo-ground-squirrel',KX+KW*.84,KY-KH*.30,760,f=lambda t:(lambda g:dict(x=g['x'],y=-70*abs(sin(t*13))*(key+.2<t<fly)-(90*abs(sin(roll(t)/1)) if False else 0)+(1500*(t-fly-.55)**2*3 if t>fly+.55 else 0),turn=9*sin(t*13)*(key<t<fly),show=g['show']))(kk(t)),parts=dict(head=lambda t:9*sin(t*6)+(-14*ss(fly+.1,fly+.25,t))),z=4,flip=True,rate=30)
    for i,(d,n) in enumerate(((0,'running-man'),(.35,'hurry-man'))):
        s.put(n,500 if i else 900,2080,560,f=(lambda d:lambda t:dict(x=-300+1500*(t-d-.2),y=-110*abs(sin((t-d)*11)),turn=5*sin((t-d)*11),show=t<2.6))(d),z=3 if i==0 else 1,rate=30)
    for q in ST[2:]:puff(s,900,2150,q,230,1,.6,g=2.2)
    puff(s,900,1000,die+.3,240,5,1.0,dx=-300,dy=-700,g=1.4);puff(s,900,2100,fly,420,5,.9,g=2.2)
    s.cam=lambda t:(1440+sum(16*dec(t,q,8)*sin((t-q)*70) for q in ST),mix(1200,1080,ss(0,3,t))+sum(26*dec(t,q,8)*sin((t-q)*60) for q in ST),1.0);s.save()

@shot
def trapeze_hippo():
    s=Shot('trapeze-hippo',8,.3,(309,96));b=.625;s.bg('sky-cloud',quiet=False,depth=.15,scale=1.25);wide(s,'town-roofs',3500,1240,z=1,depth=1)
    w=2*pi/(b*4);cat=b*4;go=b*6;land_=b*7.4;up=b*9;big=b*11
    FX,FY,FH=880,-560,2050;fw=FH*502/1200
    fa=lambda t:20*cos(w*t)+3*spring(t-cat,2,2)   # at 4b on the left, at 6b on the right
    s.put('trapeze-flyer',FX,FY,FH,(.5,0),f=lambda t:dict(turn=fa(t),sy=1+.07*(cat<t<go)+.05*spring(t-go,2.4,3)),parts=dict(torso=lambda t:5*sin(w*t+1),arm=lambda t:8*sin(w*t+2)),z=5,rate=30)
    GX,GY,GH=2160,-190,1700
    dip=lambda t:520*ss(land_,land_+.18,t)*(1-ss(up,up+.1,t))+150*spring(t-up-.1,2,2)+60*spring(t-land_-.2,2.4,2)*(t<up)
    ga=lambda t:-14*cos(w*t)*(1-ss(land_-.5,land_,t))+4*sin(t*5)*(land_<t<up)+16*spring(t-up,1,.5)
    s.put('trapeze-girl',GX,GY,GH,(.5,0),f=lambda t:dict(y=dip(t),turn=ga(t),sy=1+.0*t),parts=dict(head=lambda t:5*sin(t*(16 if land_<t<up else 4))),z=4,rate=30)
    hand=lambda t:at(FX,FY,FH,fw,dict(turn=fa(t),sy=1.07),.62,1.0,(.5,0))
    lap=lambda t:(GX+30,GY+GH-560+dip(t))
    def hp(t):
        if t<cat:u=lin(cat-1.0,cat,t);x,y=hand(cat);return dict(x=mix(2300,x,u),y=mix(2700,y+260,u)+arc(u,900),turn=560*(1-u)+0-80*u,show=u>0)
        if t<go:x,y=hand(t);return dict(x=x,y=y+260,turn=-80+fa(t)+6*sin(t*9))
        if t<land_:u=lin(go,land_,t);x,y=hand(go);X,Y=lap(land_);return dict(x=mix(x,X,u),y=mix(y+260,Y,u)+arc(u,820),turn=mix(-80,-360,u))
        if t<up+.1:x,y=lap(t);return dict(x=x,y=y,turn=ga(t),**sq(.25*land(t,land_,5,2.4)))
        q=t-up-.1
        if t<big:return dict(x=GX-900*q,y=lap(up+.1)[1]-4200*q,turn=-500*q,show=q<.8)
        # he comes down again, close to us
        q=t-big;return dict(x=1500-200*q,y=mix(-1900,3900,lin(0,.75,q)),turn=170+80*q,s=2.3)
    s.put('hippopotamus',0,0,820,'mid',f=hp,parts=dict(head=lambda t:3*sin(t*9)),z=6,rate=30)
    dust(s,1500,1900,big+.62,900,9,.75,1000)
    s.cam=lambda t:(1440,1060+40*dec(t,big+.6,4)*sin(t*66),1.0+.06*sin(pi*lin(cat-.6,go+.5,t)));s.save()

@shot
def sky_traffic():
    s=Shot('sky-traffic',8,.1,(310,144));b=60/144*2;s.bg('night-stars',quiet=False,depth=.1,scale=1.15)
    go1=b*2.2;hon=b*4;cr=b*5.6
    hitx=1500
    def cop(t):
        q=t-cr;g=dict(x=0,y=18*sin(t*2),turn=2*sin(t*3)-9*spring(t-b*1,2,3)+0)
        if q>0:g.update(x=-2700*q,y=-520*min(1,q*4)-70*abs(sin(t*9)),turn=14*sin(t*9)+(-20)*min(1,q*4)+90*0,)
        return g
    s.put('conductor-point',1440,1700,1050,f=cop,parts=dict(arms=lambda t:7*sin(t*(3 if t<go1 else 12)),head=lambda t:-6*ss(hon,hon+.2,t)),z=5,rate=30)
    s.put('cloud-hollar',1440,1800,520,'mid',f=lambda t:dict(y=18*sin(t*2)+90*spring(t-cr,1.5,1.5),turn=3*spring(t-cr,1.5,1.5)),z=6,rate=30)
    s.put('photo-moon-full',2330,900,1000,'mid',f=lambda t:dict(turn=2*t),z=-20,depth=.1)
    # a witch waits on the right, then goes
    def wi(t):
        u=ss(0,b*1,t);x=mix(1500,0,u);q=t-go1;g=dict(x=x,y=26*sin(t*3.3),turn=-12*(1-u)+10*spring(t-b*.9,2,3)+3*sin(t*9)*(b<t<go1))
        if q>0:g.update(x=-3600*q*q-500*q+150*sin(pi*min(1,q*4)),y=g['y']-700*q,turn=10)
        return g
    s.put('witch-and-cat',2330,1130,1050,'mid',f=wi,parts=dict(cat_tail=lambda t:18*sin(t*8)),z=4,rate=30)
    s.put('biplane-side',0,330,430,'mid',f=lambda t:dict(x=3300-1500*max(0,t-1.0) if t<go1+.5 else 3300-1500*(go1-.5)-2300*(t-go1-.5),y=30*sin(t*2.4),turn=3*sin(t*2)),z=1,rate=30)
    # winter does not stop
    X=lambda t:3150-2700*(t-cr)
    gal=lambda t,p:dict(y=-70*abs(sin(t*9+p)),turn=5*sin(t*9+p))
    s.put('sleigh',0,1800,1250,(.3,1),f=lambda t:dict(x=X(t)+650,y=-60*abs(sin(t*9)),turn=2*sin(t*9)),z=7,rate=30)
    for i in range(3):s.put('reindeer',0,1780-i*40,860,f=(lambda i:lambda t:dict(x=X(t)-420-620*i,**gal(t,i*1.1)))(i),parts=dict(head=lambda t:4*sin(t*18)),z=6.0 and 7,rate=30)
    snow(s,34,cr-.5,99,1500,(90,260),(3,9),-1500,5,(600,4300))
    # a witch in a white dress takes the post, and sweeps them on
    nw=b*7.9
    s.put('witch-old',1500,1690,1250,f=lambda t:(lambda u:dict(x=mix(300,0,u)+45*sin(t*9)*(t>nw+.15),y=mix(-2100,0,u*u)+18*sin(t*2),turn=9*spring(t-nw,2,3)+7*sin(t*9+1)*(t>nw+.15),show=t>nw-.5,**sq(.2*land(t,nw,6,2.6))))(lin(nw-.5,nw,t)),z=8,rate=30)
    s.put('biplane-side',0,620,430,'mid',f=lambda t:dict(x=4200-2600*(t-nw),y=60*sin(t*6),turn=6*sin(t*8),show=t>nw),z=4,rate=30,name='late')
    s.cam=lambda t:(1440+20*dec(t,cr,4)*sin(t*70),1080,1+.10*ss(0,cr,t)-.10*ss(cr,cr+.4,t));s.save()

@shot
def skate_stack():
    s=Shot('skate-stack',8,.7,(311,132));b=60/132*2;V=1350;s.scroll('ga-cotton',V*.8,depth=1,y=-40,scale=1.2)
    B=[b*2,b*3.6,b*5.2,b*7]
    hit=lambda t:sum(land(t,q,5,2.4) for q in B if q<t)
    sk=lambda t:dict(x=40*sin(t*1.7),y=-10*abs(sin(t*23))-(0),turn=1.2*sin(t*21)+5*sum(sin(2*pi*lin(q,q+.42,t)) for q in B))
    def hop_(t,q,d,h):
        u=(t-q)/d;return arc(u,h) if 0<u<1 else 0
    def y0(t):return sum(hop_(t,q,.42,190+90*i) for i,q in enumerate(B))
    sk=lambda t:dict(x=40*sin(t*1.7),y=-10*abs(sin(t*23))+y0(t),turn=1.2*sin(t*21)+5*sum(sin(2*pi*lin(q,q+.42,t)) for q in B))
    GY=2070;s.put('roller-skate',1500,GY,1150,f=sk,z=3,flip=True,rate=30)
    # who stands on what: feet height over the ground when at rest
    cast=[('polar-bear',1560,1330,760,-1,dict(head=lambda t:4*sin(t*6))),('goat' if 0 else 'llama',1600,1330-690,640,0,{}),('goose',1560,640-590,560,1,dict(head=lambda t:9*sin(t*9))),]
    seat=1430;hs=[760,620,520]
    names=[('polar-bear',760,dict(head=lambda t:4*sin(t*6))),('ram',560,{}),('goose',520,dict(head=lambda t:9*sin(t*9),tail=lambda t:6*sin(t*14)))]
    base=0
    for i,(n,h,pt) in enumerate(names):
        t0=0 if i==0 else B[i-1]+.72;hgt=seat-base;base+=h*.86
        def f(t,i=i,t0=t0,hgt=hgt):
            g=sk(t);lag=sk(max(0,t-.04*(i+1)));up=sum(hop_(t,q+.03,.55+.06*i,300+110*k+120*i) for k,q in enumerate(B) if q>=t0);y=min(lag['y'],up)
            o=dict(x=lag['x']+lag['turn']*4*(i+1),y=y,turn=lag['turn']*.9+3*sin(t*5+i),**sq(.07*hit(t)))
            if i and t<t0:u=lin(t0-.7,t0,t);o.update(x=mix(-2000,0,u),y=mix(300,0,u)+arc(u,900),turn=360*(1-u),show=t>t0-.7)
            elif i:o['sy']=1-.25*land(t,t0,6,2.6);o['sx']=1+.15*land(t,t0,6,2.6)
            q=t-B[3]-.05
            if q>0 and i<2:o.update(x=(1300 if i else 1900)*q,y=-1500*q+(1500 if i else 1900)*q*q,turn=(500 if i else 380)*q)
            if q>0 and i==2:v=lin(0,.85,q);o.update(y=mix(0,base-520*.86-400,v)+arc(v,500)+(sk(t)['y'] if v>=1 else 0),turn=8*sin(t*6),x=lag['x'],**sq(.25*land(t,B[3]+.9,6,2.6)))
            return o
        s.put(n,1500,hgt,h,f=f,parts=pt,z=4+i,rate=30)
    for q in B:   # the bumps in the road
        s.put('persimmon' if 0 else 'photo-pumpkin-little',0,2160,250,(.5,1),f=(lambda q:lambda t:dict(x=1150+V*1.0*(t-q),turn=300*(t-q),y=0,sy=1-.3*dec(t,q,5)))(q),z=2,rate=30)
    for i in range(3):s.put('hay-rack' if 0 else 'photo-cotton-open',0,2420,620,'mid',f=(lambda i:lambda t:dict(x=-900+((V*1.7*t+i*1500)%4500),turn=i*60))(i),z=9,rate=30)
    snow(s,20,b*4,99,900,(170,330),(1,9),1700,9,(-2200,2600))
    s.cam=lambda t:(1440,mix(1200,1080,ss(b*2,b*4,t))-50*ss(b*3.6,b*5,t),mix(1.12,.87,ss(b*2,b*5,t)));s.save()

@shot
def stroller_chase():
    s=Shot('stroller-chase',8,.8,(312,140));b=60/140*2
    pop=b*3.1;turn=b*4.0;meet=b*7.2
    d=lambda t:(-1500*t if t<pop else -1500*pop-1500*(t-pop)+0) if t<turn-.2 else -1500*(turn-.2)+(lambda q:1700*(q-.35*(1-math.exp(-q/.35))))(t-turn+.2)
    w=2880*1.25
    for i in range(-1,5):
        s.bg('ga-church' if 0 else 'corn-stalks',False,1,1.25);m=s.cast[-1];a=list(m['_']);m['name']=f'bg{i}';a[0]=1440+i*(w-4);a[1]=1000;a[4]=lambda t:dict(x=.8*d(t));a[6]=bool(i%2);a[8]=30;m['_']=tuple(a)
    GY=2050
    sx=lambda t:mix(1960,2020,ss(0,pop,t))+30*sin(t*2)
    s.put('stroller',0,GY,1280,(.45,1),f=lambda t:dict(x=sx(t) if t<turn else mix(sx(turn),1900,ss(turn,turn+.6,t))+50*sin(t*3)+(120*spring(t-meet,2,2)),y=-26*abs(sin(t*17)),turn=2*sin(t*17)-9*spring(t-pop,2,3)-7*ss(turn,turn+.4,t)),parts=dict(wheel_front=dict(f=lambda t:(lambda a:(a+180)%360-180)(d(t)/170*-57.3),rate=30),wheel_back=dict(f=lambda t:(lambda a:(a+180)%360-180)(d(t)/170*-57.3),rate=30)),z=4,rate=30)
    def ga(t):
        u=ss(pop-.12,pop+.05,t);k=.12*spring(t-pop,3,3);X=sx(t) if t<turn else mix(sx(turn),1900,ss(turn,turn+.6,t))+50*sin(t*3)+120*spring(t-meet,2,2);return dict(x=X+10,y=mix(260,0,u)-26*abs(sin(t*17)),turn=mix(40,4,u)+8*sin(t*13)*(t>turn),s=.3+.7*u+k,show=t>pop-.12)
    s.put('walrus',0,1560,860,(.5,.8),f=ga,z=3,flip=True,rate=30)
    def mn(t):
        R=lambda:dict(y=-130*abs(sin(t*10)),turn=5*sin(t*10))
        if t<pop:g=R();g['x']=mix(300,900,ss(0,pop,t));return g
        if t<turn:q=t-pop;return dict(x=900-160*ss(0,.3,q),y=-330*abs(sin(pi*min(1,q/.45))),turn=-14*ss(0,.2,q)+3*sin(t*40),sx=1-.0,**{})
        g=R();v=ss(turn,turn+.25,t);g['x']=mix(740,560,v)+60*sin(t*3);g['sx']=1-2*v if abs(1-2*v)>.08 else .08
        if t>meet:q=t-meet;g.update(y=-2600*q+900*q*q,turn=-60*q+12*sin(t*30))
        return g
    s.put('running-man',0,GY,900,f=mn,parts=dict(arm=wg(1,8,20)),z=5,rate=30)
    # another one comes the other way
    s2=lambda t:mix(-1500,560,ss(meet-.55,meet+.1,t))-60*spring(t-meet,2,2)
    s.put('stroller',0,GY,1280,(.45,1),f=lambda t:dict(x=s2(t),y=-20*abs(sin(t*17)),turn=9*spring(t-meet,2,2),show=t>meet-.6),z=6,rate=30,flip=False)
    s.put('kangaroo',0,1600,1000,(.5,.75),f=lambda t:dict(x=s2(t)+20,turn=8*sin(t*13),y=-20*abs(sin(t*17)),show=t>meet-.6),z=5,flip=True,rate=30)
    s.cam=lambda t:(1440,1130,1.0+.08*ss(pop-.3,pop,t)-.08*ss(turn,turn+.5,t));onbeat(s,2.70,3.43);s.save()

@shot
def dunce_rocket():
    s=Shot('dunce-rocket',7.8,.6,(313,120));b=.5;up=b*4.6;c1=b*5.9;c2=b*9.8;pl=c2+.5;tp=pl+1.75
    # classroom
    r1=lambda t:t<c1 or t>=c2
    s.bg('schoolroom',quiet=False,depth=.4,scale=1.2);m=s.cast[-1];a=list(m['_']);a[4]=lambda t:dict(show=r1(t));m['_']=tuple(a);m['name']='room'
    s.bg('night-stars',quiet=False,depth=0,scale=1.12);m=s.cast[-1];a=list(m['_']);a[4]=lambda t:dict(show=not r1(t));m['_']=tuple(a);m['name']='sky';m['z']=-49
    s.put('side-chair',1480,2330,1050,f=lambda t:dict(show=r1(t),x=7*sin(t*55)*ss(b*2,up,t)*(t<up+.1)+40*spring(t-up-.1,2,3),turn=4*spring(t-up-.1,2,3)+3*spring(t-pl,3,3)+4*spring(t-tp,3,3)),z=2,rate=30)
    def by(t):
        k=ss(b*2,up,t);g=dict(x=9*sin(t*60)*k,y=0,turn=1.5*sin(t*47)*k,**sq(.09*ss(up-.35,up-.05,t)))
        if t>up:q=t-up;g.update(y=-700*q-6500*q*q,sy=1.12,sx=.95)
        if t<b*2:g['turn']=2*sin(t*2)
        g['show']=t<c1;return g
    s.put('dunce-boy',1400,1790,1350,f=by,parts=dict(head=lambda t:5*sin(t*2.5) if t<b*2 else -4),z=3,rate=30)
    for i in range(9):
        t0=b*2+i*.17;puff(s,1400+(i%3-1)*120,1790 if i<5 else 1900,t0,150+34*i,4 if i%2 else 1,.7,dx=(i%3-1)*600,dy=60,g=1.8)
    for i in range(3):puff(s,1400,1900,up+.03+i*.12,600,5,.65,dx=(i-1)*500,g=1.6)
    # out in the sky, over the moon
    s.put('photo-moon-full',2160,560,760,'mid',f=lambda t:dict(show=c1<=t<c2,turn=30*spring(t-9,1,1)),z=-20,depth=0,rate=30)
    fp=lambda t:path([(c1,300,2500),(c1+1.0,1250,1250),(c2,2560,-1100)],t)
    s.put('dunce-boy',0,0,1500,(.5,.6),f=lambda t:(lambda p:dict(x=p[0]+12*sin(t*50),y=p[1],turn=38+4*sin(t*9),show=c1<=t<c2))(fp(t)),parts=dict(head=lambda t:-5),z=3,rate=30,name='flying')
    for i in range(16):
        t0=c1+.13*i;p=fp(t0);s.put('photo-smoke-low',p[0]-430,p[1]+560,330,'mid',f=(lambda t0,i:lambda t:(lambda q:dict(y=160*q,x=-60*q,s=.35+.9*q,turn=-50+20*sin(i),show=0<=q<1.1 and t<c2))(t-t0))(t0,i),z=2,rate=30)
    s.put('witch-flying',2950,1500,620,'mid',f=lambda t:(lambda q:dict(x=-900*q,y=-60*sin(q*4),turn=720*ss(.95,2.0,q),show=c1<=t<c2))(t-c1),z=4,rate=30)
    # and back, hat first
    def dn(t):
        u=lin(pl-.3,pl,t);q=t-pl;return dict(y=mix(-2600,0,u),turn=180+16*spring(q,2.6,1.7)*(q>0)+(3*sin(t*8)*(1-ss(tp-.5,tp-.3,t)) if q>.5 else 0)-7*ss(tp-.6,tp-.4,t)*(1-ss(tp-.4,tp-.2,t))+54*lin(tp-.45,tp,t)**2-9*dec(t,tp,4)*abs(sin((t-tp)*12)),sy=1-.12*land(t,pl,6,3),show=t>=c2)
    s.put('dunce-boy',760,2090,1500,(.1,0),f=dn,parts=dict(head=lambda t:5*sin(t*9)*(t>pl)),z=6,rate=30,name='down')
    puff(s,760,2080,pl,330,7,.8,g=2.2)
    s.put('photo-moon-crescent',1500,1560,760,'mid',f=lambda t:(lambda u:dict(y=mix(-2300,-60,u*u)-120*dec(t,pl+.75,4)*abs(sin((t-pl-.75)*11))-(3400*(t-tp)-900*(t-tp)**2)*(t>tp),turn=-300*max(0,t-tp)+200*(1-u)+(6*sin(t*5) if u>=1 else 0),show=t>=c2+.2))(lin(pl+.45,pl+.75,t)),z=4,rate=30)
    A=lambda t:(1440,1130+18*dec(t,up,4)*sin(t*70),1.0+.10*ss(0,up,t));Z=lambda t:(1440,1080,1);D=lambda t:(1300,1130+30*dec(t,pl,5)*sin(t*70),1.05)
    s.cut([(0,A),(c1,Z),(c2,D)]);onbeat(s,2.97,4.90);s.save()

@shot
def rabbit_trick():
    s=Shot('rabbit-trick',8,.1,(314,112));b=60/112;s.bg('stage',quiet=False,depth=.3,scale=1.25)
    G=2060;tap=[b*2,b*2.5,b*3];out=b*3.7;low=b*8;small=b*9.3;fin=b*10
    sh=lambda t:ss(b*3,b*3.5,t)*(t<out)
    HX,HY=1020,G
    s.put('top-hat',HX,HY-430,960,'mid',f=lambda t:dict(turn=180+5*sin(t*50)*sh(t)+5*spring(t-out,3,3)+2.5*sum(spring(t-q,4,8) for q in tap),x=0,y=-30*sh(t)*abs(sin(t*40)),**sq(.12*land(t,out,6,3)+.10*sh(t))),z=4,rate=30)
    def mg(t):
        u=ss(out-.02,out+.2,t);d=.0;bow=ss(b*5.5,b*5.9,t)*(1-ss(b*6.6,b*7,t));dn=ss(fin-.15,fin,t);return dict(y=mix(1300,0,u)-110*spring(t-out-.1,2.2,3.4)+1500*dn,turn=3*sin(t*3)-15*bow,show=out-.03<t<fin+.05)
    s.put('ring-magician',HX+40,1500,1330,(.6,1),f=mg,parts=dict(arm=lambda t:8*sin(t*7),head=lambda t:6*sin(t*4)),z=3,rate=30)
    # the rabbit: taps with the wand arm he does not have, by a hop and his ears
    rh=lambda t:sum(arc(clamp((t-q+.22)/.22),150) for q in tap)
    s.put('photo-white-rabbit',2060,G+30,1050,f=lambda t:dict(x=-130*ss(b*1,b*1.6,t)-330*ss(fin-.4,fin-.1,t)*0,y=rh(t)-190*abs(sin(t*10))*(b*4.3<t<b*5.4),turn=-9*ss(b*5.6,b*6,t)*(1-ss(b*6.6,b*7,t))-3*sum(spring(t-q,3,5) for q in tap),**sq(.12*sum(land(t,q,8,3) for q in tap))),parts=dict(ear_l=lambda t:-6+12*sin(t*6),ear_r=lambda t:6+12*sin(t*6+1)),z=6,rate=30)
    for i in range(8):s.put('star-shaded',HX,HY-900,230,'mid',f=(lambda i:lambda t:(lambda q:dict(x=1100*q*cos(-pi*(i+.5)/8),y=1300*q*sin(-pi*(i+.5)/8)+900*q*q,turn=400*q,s=1-.4*q,show=0<=q<1.1))(t-out))(i),z=5,rate=30)
    # a bouquet for the rabbit, then he goes back down, and the rabbit's own trick
    s.put('dove' if 0 else 'photo-cotton-open',HX,1000,420,'mid',f=lambda t:(lambda u,q:dict(x=mix(250,900,u),y=mix(0,330,u)+arc(u,400)+1500*q*q,turn=500*u,show=b*7<t<fin+1))(lin(b*7,b*8,t),0),z=5,rate=30)
    dust(s,HX,HY-880,fin,380,7,.6,300)
    j=lambda k:fin+.35+k*.33
    for k,(n,h) in enumerate((('goose',900),('photo-white-rabbit',700),('guinea-pig',420),('squab',560))):
        s.put(n,HX,HY-850,h,'mid',f=(lambda k:lambda t:(lambda q:dict(x=(-1 if k%2 else 1)*(500+90*k)*q,y=-1900*q+2300*q*q,turn=(-1)**k*330*q,s=min(1,.3+4*q),show=q>=0))(t-j(k)))(k),z=3 if k%2 else 5,rate=30,name=f'pop{k}')
    s.cam=lambda t:(mix(1440,1360,ss(0,out,t)),1080+16*dec(t,out,5)*sin(t*60),1.0+.06*ss(b*3,out,t));onbeat(s,2.33);s.save()

@shot
def pie_face():
    s=Shot('pie-face',8,.6,(315,128));b=60/128;s.bg('kitchen',quiet=False,depth=.3,scale=1.3)
    H1,H2,duck,H3=b*2.5,b*5,b*7.5,b*11.4;peep=H3+b*1.5;H4=b*15.4
    imp=lambda t:land(t,H1,6,2.6)+land(t,H2,6,2.6)
    def ch(t):
        g=dict(y=-20*abs(sin(t*3))+930*ss(duck-.4,duck-.15,t)*(1-ss(duck+.45,duck+.7,t)),x=26*(land(t,H1,5,2)-land(t,H2,5,2)),turn=4*spring(t-H1,2,3)-4*spring(t-H2,2,3)+2.5*sin(t*13)*(b*9.6<t<H3),**sq(.10*imp(t)+.05*ss(H3-.45,H3-.1,t)))
        if t>H3:g['y']=1700*ss(H3,H3+.1,t);g['show']=t<H3+.1
        return g
    s.put('chef-tray',1440,2330,2080,f=ch,parts=dict(head=lambda t:5*sin(t*3)+5*sin(t*14)*(b*9.6<t<H3)-13*land(t,H1,4,1.8)+13*land(t,H2,4,1.8)),z=2,rate=30)
    FX,FY=1435,700
    def pie(t0,sd,n,h):
        def f(t):
            u=lin(t0-.5,t0,t);q=t-t0;g=ch(t)
            if q<0:return dict(x=mix(sd*2300,0,u),y=mix(300,0,u)+arc(u,500),turn=-sd*400*(1-u),show=u>0)
            sl=max(0,q-.45);return dict(x=g['x']+30*sin(q*5)*(sl>0),y=g['y']+90*sl+2600*sl*sl,turn=sd*8*sl+sd*30*sl*sl,**sq(.35*land(t,t0,7,3)))
        s.put(n,FX,FY,h,'mid',f=f,z=4,rate=30)
    pie(H1,1,'pot-pie',430);pie(H2,-1,'pie-slice',520)
    for t0 in(H1,H2):
        for i in range(7):s.put('photo-cotton-open',FX,FY,170,'mid',f=(lambda t0,i:lambda t:(lambda q:dict(x=1300*q*cos(i*.9),y=1300*q*sin(i*.9)+1500*q*q,turn=500*q,s=1-.3*q,show=0<=q<1.1))(t-t0))(t0,i),z=5,rate=30)
    # he ducks: four pies cross over his head
    for i in range(4):s.put(('pot-pie','pie-slice')[i%2],0,520+i*90,360,'mid',f=(lambda i:lambda t:(lambda q:dict(x=3300-3700*q if i%2==0 else -400+3700*q,y=arc(clamp(q),300)+200,turn=(-1)**i*500*q,show=0<q<1.1))((t-duck+.28-.12*i)/.75))(i),z=5,rate=30)
    # and the big one, from above
    s.put('cake-and-pie',1440,2230,1230,(.5,1),f=lambda t:(lambda u:dict(y=mix(-2900,0,u*u),turn=3*spring(t-H3,3,3),show=t>H3-.35,**sq(.25*land(t,H3,5,2.4))))(lin(H3-.35,H3,t)),z=6,rate=30)
    s.put('chef-tray',1180,1840,1500,f=lambda t:(lambda u:dict(y=mix(1300,240,u)-60*spring(t-peep-.1,2,3)+900*lin(H4+.35,H4+.95,t)**1.7,turn=4*sin(t*4)*(t<H4)-6*land(t,H4,4,1.8),**sq(.10*land(t,H4,6,2.6)),show=t>peep-.1))(ss(peep-.05,peep+.18,t)),parts=dict(head=lambda t:5*sin(t*12)),z=5,rate=30,name='again')
    dust(s,1440,2050,H3,520,8,.7,900)
    s.put('pot-pie',1176,904,330,'mid',f=lambda t:(lambda u:dict(x=mix(2300,0,u),y=mix(300,0,u)+arc(u,400)+900*lin(H4+.35,H4+.95,t)**1.7,turn=-400*(1-u),show=t>H4-.45,**sq(.35*land(t,H4,7,3))))(lin(H4-.45,H4,t)),z=5,rate=30,name='last')
    for i in range(7):s.put('photo-cotton-open',1176,904,140,'mid',f=(lambda i:lambda t:(lambda q:dict(x=1200*q*cos(i*.9),y=1200*q*sin(i*.9)+1500*q*q,turn=500*q,s=1-.3*q,show=0<=q<1))(t-H4))(i),z=7,rate=30)
    s.cam=lambda t:(1440+18*imp(t),1080+34*dec(t,H3,5)*sin(t*66),1.10-.10*ss(H3-.5,H3,t)+.06*ss(b*9.6,H3-.5,t)*(1-ss(H3-.5,H3,t)));s.save()

@shot
def string_up():
    s=Shot('string-up',7.6,.1,(316,104));b=60/104;s.bg('stage',quiet=False,depth=0,scale=1.15)
    c1=b*2;a1=c1+.7;c2=b*4.6;a2=c2+.8;cut_=b*8.4;gone=b*11.7;w=2*pi/(2*b)
    fq=lambda t:max(0,t-cut_);dwn=lambda t:6800*fq(t)**2;TOP=-3800
    rise=lambda t:(TOP-2050)*(lambda v:v*v*(3-2*v))(lin(cut_+.35,cut_+1.15,t))-260*spring(t-cut_-1.15,1.8,2.2)-90*ss(gone-.25,gone,t)+6200*max(0,t-gone)**2
    dn=lambda t,p,k:dict(turn=k*sin(t*w+p),y=-70*abs(sin(t*w+p)))
    ad=lambda g,v:{**g,'y':g['y']+v}
    A=lambda t:ad(dn(t,0,9),rise(t));Q=lambda t:ad(dn(t,1,6),rise(t));U=lambda t:ad(dn(t,2,5),dwn(t))
    pw=lambda h:h*935/1584
    s.put('pierrot',1440,2050,1500,f=A,parts=dict(arm=lambda t:3*sin(t*pi/b)),z=3,rate=30)
    s.put('photo-squirrel-front',1400,-900,1500,f=Q,parts=dict(tail=lambda t:9*sin(t*7)),z=4,rate=30)
    s.put('pierrot',1560,-3600,2300,f=U,parts=dict(arm=lambda t:3*sin(t*pi/b)),z=5,rate=30,name='upper')
    h1=lambda t:at(1440,2050,1500,pw(1500),A(t),.04,.03);paw=lambda t:at(1400,-900,1500,1051,Q(t),.5,.56)
    h2=lambda t:at(1560,-3600,2300,pw(2300),U(t),.60,.30);h3=lambda t:at(1560,-3600,2300,pw(2300),U(t),.04,.03)
    L=lambda p,q:lambda u,t:(lambda a,c:(mix(a[0],c[0],u)+26*sin(pi*u)*sin(t*7),mix(a[1],c[1],u)))(p(t),q(t))
    rope(s,L(h1,paw),4,4.0 and 6,name='low');rope(s,L(paw,h2),4,6,name='mid',till=cut_);rope(s,L(h3,lambda t:(h3(t)[0]+40,h3(t)[1]-2400)),4,6,name='top')
    for i,p in enumerate((h1,paw,h2)):s.put('rope-hitch',0,0,(120,190,190)[i],'mid',f=(lambda p:lambda t:dict(x=p(t)[0],y=p(t)[1]))(p),z=7,rate=30)
    s.cam=lambda t:(1440,mix(mix(1080,-1650,ss(c1,a1,t)),-4650,ss(c2,a2,t)),1);s.save()
@shot
def hole_dive():
    s=Shot('hole-dive',8,.2,(317,126));b=60/126;s.bg('leaves-ground',quiet=False,depth=1,scale=1.2);C=(1440,1080)
    T=[b*2.5,b*4.5];el=b*7.5;pop=b*11.5
    k=lambda t:sum(land(t,q+.8,7,3) for q in T)
    plug=lambda t:land(t,el+.55,5,2.4)
    s.put('hole-torn',*C,1500,'mid',f=lambda t:dict(s=max(.02,ss(.15,.35,t)+.2*spring(t-.35,3,5))*(1+.07*k(t)+.06*plug(t))),z=1,rate=30)
    r=random.Random(5)   # leaves lie on the rim, so only the dark shows
    for i in range(34):
        a=2*pi*i/34;leaf(s,LV[7+i%5],C[0]+1010*cos(a)*r.uniform(.84,1.0),C[1]+670*sin(a)*r.uniform(.86,1.04),r.uniform(520,640),(lambda i,a:lambda t:dict(turn=i*67+5*k(t)*sin(i),s=max(.02,ss(.05,.3,t))*(1+.05*plug(t)),x=2600*cos(a)*max(0,t-pop)*(i%3==0),y=2000*sin(a)*max(0,t-pop)*(i%3==0)))(i,a),z=2)
    def fall(t0,n,h,dx,dy,a0,z=3):
        s.put(n,*C,h,'mid',f=lambda t:(lambda u:dict(x=mix(dx,10,u),y=mix(dy,40,u),s=mix(2.4,.10,1-max(0,1-u)**1.7),turn=a0+(120 if dx>0 else -120)*u,show=0<=u<1))((t-t0)/.85),z=z,rate=30)
        for i in range(8):s.put('confetti-dot' if i%2 else 'confetti-curl',*C,110,'mid',f=(lambda i:lambda t:(lambda q:dict(x=1700*q*cos(i*.8),y=1500*q*sin(i*.8),turn=500*q,s=.6+1.5*q,show=0<=q<1))(t-t0-.8))(i),z=4,rate=30)
    fall(T[0],'header-diver',1100,-1300,-900,0);fall(T[1],'plunging-diver',800,1400,-800,0)
    # the elephant does not fit
    def e(t):
        u=lin(el,el+.55,t);q=t-pop-.05;g=dict(x=mix(300,0,u),y=mix(-1200,-30,u),s=mix(2.6,1,1-(1-u)**1.5)*(1-.14*plug(t)),turn=40*(1-u)+4*sin(t*11)*(u>=1)*(t<pop),show=t>el)
        if t>pop-.7:g['s']*=1+.10*ss(pop-.7,pop,t)*(1+.4*sin(t*50))
        if q>0:g.update(x=-3600*q,y=-2300*q,s=1.1+1.3*q,turn=-260*q,show=q<1.3)
        return g
    s.put('elephant-on-ball',*C,1250,'mid',f=e,parts=dict(trunk=lambda t:5*sin(t*9),tail=lambda t:8*sin(t*12)),z=6,rate=30)
    # what was under him comes up after him
    for i,(n,h,a) in enumerate((('header-diver',700,-2.3),('plunging-diver',480,.5),('salmon-leaping',560,2.4),('starfish',300,-.6),('perch',330,1.4))):
        s.put(n,*C,h,'mid',f=(lambda i,a:lambda t:(lambda q:dict(x=1050*q*cos(a),y=850*q*sin(a),s=.12+1.5*q,turn=(-1)**i*300*q,show=0<=q<1.6))(t-pop-.15-.3*i))(i,a),z=5 if i<2 else 4,rate=30,name=f'up{i}')
    s.cam=lambda t:(1440+18*(plug(t)+dec(t,pop,4))*sin(t*70),1080,1+.10*ss(0,el,t)-.10*ss(el+.4,el+.8,t));s.save()

@shot
def web_net():
    s=Shot('web-net',8,.2,(318,112));b=60/112;s.bg('old-paper',quiet=True,depth=1,scale=1.25);C=(1440,1080)
    H=[b*2,b*4,b*6.5];end=b*10.2   # each time he goes higher, so he is bigger
    TT=[0]+H+[end]
    def hgt(t):
        if t<H[0]:u=lin(H[0]-.7,H[0],t);return 1.6*(1-u*u)
        for a,c,h in zip(H,H[1:]+[end],(.55,1.15,2.2)):
            if t<c:return -arc((t-a)/(c-a),h)
        return 0
    hit=lambda t:sum(land(t,q,5,2.2) for q in H)
    s.put('spider-web',*C,2350,'mid',f=lambda t:dict(s=1-.09*hit(t)-.05*spring(t-end,3,3),turn=3*sin(t*1.3)+3*spring(t-H[1],2,3)),z=1,rate=30)
    s.put('chimpanzee',*C,760,'mid',f=lambda t:dict(s=1-.18*hit(t)+1.0*hgt(t),x=(60*sin(t*2)-260*0),y=40*sin(t*2.6),turn=(-360*(lambda a,c:(t-a)/(c-a))(*[(a,c) for a,c in zip(TT,TT[1:]) if t<c][0]) if t<end else 10*sin(t*20)),show=H[0]-.7<t),parts=dict(head=lambda t:6*sin(t*11),arm=lambda t:5*sin(t*13)),z=6,rate=30)
    leg=lambda i,sg:dict(f=lambda t:sg*7*sin(t*24+i*1.7),rate=30)
    P=dict(leg_a_left=leg(0,1),leg_b_left=leg(1,1),leg_c_left=leg(2,1),leg_d_left=leg(3,1),leg_a_right=leg(1,-1),leg_b_right=leg(2,-1),leg_c_right=leg(3,-1),leg_d_right=leg(0,-1))
    # the owner comes; his jump is too late; then they jump together
    def sp(t):
        a=H[1]+.25;u=ss(a,H[2]-.25,t)
        if t<H[2]-.25:return dict(x=mix(1900,430,u),y=mix(-1300,-280,u),turn=-125+8*sin(t*14),show=t>a)
        q=(t-H[2])/(end-H[2])
        if t<H[2]:return dict(x=430,y=-280,turn=-125,s=1-.15*ss(H[2]-.25,H[2],t))
        if t<end:return dict(x=mix(430,-330,ss(0,1,q)),y=mix(-280,200,ss(0,1,q)),turn=-125+500*ss(0,1,q),s=1-arc(q,1.5))
        return dict(x=-330,y=200,turn=375+8*sin(t*12),s=1-.2*land(t,end,6,2.6))
    s.put('bird-spider',*C,1050,'mid',f=sp,parts=P,z=7,rate=30)
    # last: he shoots straight at us with the clown on his back
    s.cam=lambda t:(1440,1080,1+.10*ss(0,H[2],t)-.12*ss(H[2],H[2]+.4,t)+.35*ss(end+.3,s.L,t));s.save()

@shot
def ring_bugs():
    s=Shot('ring-bugs',7,.8,(319,138));b=60/138;s.bg('boards',quiet=True,depth=1,scale=1.25);C=(1440,1080)
    vi=b*6;tie=b*9.5;pull=b*11
    K=lambda t:1-.60*ss(tie,tie+.3,t)
    off=lambda t:-400*max(0,t-pull)*(.5+.5*min(1,(t-pull)*2))-60*abs(sin((t-pull)*9))*(t>pull)
    s.put('rope-ring',*C,1750,'mid',f=lambda t:dict(s=(.02+.98*ss(0,.3,t)+.1*spring(t-.3,3,5))*K(t),x=off(t),turn=5*sin(t*30)*(tie-.1<t<pull)),z=3,rate=30)
    lg=lambda i,n:{p:dict(f=(lambda j:lambda t:(1 if 'l'==p_[j][0] else -1)*6*sin(t*26+j*2+i))(j),rate=30) for j,p_ in [(j,n) for j in range(len(n))] for p in [n[j]]}
    N1=['lfore','rfore','lmid','rmid','lhind','rhind'];N2=['lfore','rfore'];n=7
    for i in range(n):
        rose=i%2==0
        def f(t,i=i):
            a=2*pi*i/n+t*1.9;R=690*(1-.0*t);x,y=R*1.24*cos(a),R*.92*sin(a);tu=math.degrees(math.atan2(.92*cos(a),-1.24*sin(a)))+90
            esc=ss(vi-.1+.04*i,vi+.5+.04*i,t);x*=1+.62*esc;y*=1+.30*esc
            u=ss(tie-.3,pull-.1,t);X,Y=-820-300*(i//2),(-230+460*(i%2))*(1 if i<6 else 0)+0;x,y=mix(x,X,u),mix(y,Y,u);d=((-90-tu+180)%360)-180
            return dict(x=x+off(t),y=y+16*sin(t*24+i),turn=tu+d*u,s=ss(.2+.07*i,.5+.07*i,t)+.01)
        s.put('rose-beetle' if rose else 'burying-beetle',*C,500,'mid',f=f,parts=lg(i,N1 if rose else N2),z=5,rate=30,name=f'bug{i}')
    s.put('starfish',*C,560,'mid',f=lambda t:dict(s=(.01+ss(.5,.8,t))*(1+.10*sin(t*2*pi/b)),turn=120*t,x=2600*max(0,t-vi)**1.4,y=-900*max(0,t-vi),show=t<vi+1.2),z=4,rate=30)
    s.put('horned-viper',*C,1150,'mid',f=lambda t:(lambda u:dict(x=mix(2700,0,u)+off(t)+(40*sin(t*9) if u<1 else 0),turn=8*sin(t*8)*(1-ss(tie,tie+.3,t))+9*sin(t*31)*(t>tie)*(t<pull),s=1-.16*ss(tie,tie+.3,t),sx=1+.07*sin(t*13),show=t>vi-.6))(ss(vi-.6,vi+.5,t)),z=2,rate=30)
    # last: a frog takes a seat on the load
    fj=b*12.8;s.put('frog-seen-from-above',*C,520,'mid',f=lambda t:(lambda u:dict(x=mix(1800,60,u)+off(t),y=mix(-1300,-30,u),s=(1+.7*sin(pi*u))*(1-.16*land(t,fj)),turn=mix(200,-90,u)+7*sin(t*9)*(u>=1),show=t>fj-.5))(lin(fj-.5,fj,t)),parts=dict(lfore=lambda t:8*sin(t*14),rfore=lambda t:-8*sin(t*14)),z=6,rate=30)
    s.cam=lambda t:(1440,1080,1+.05*ss(0,vi,t)-.05*ss(vi,vi+.4,t));s.save()

@shot
def paper_lion():
    s=Shot('paper-lion',7.8,.8,(320,100));b=.6;s.bg('old-paper',quiet=False,depth=.8,scale=1.25);C=(1330,1010)
    B=b*.9;r1=b*1.9;r2=b*3.3;kt=b*4.9;mew=b*6.1;shy=b*7.1;m2=b*9.2;pk=b*10.7;m3=b*12
    roar=lambda t:sum(ss(q,q+.08,t)*(1-ss(q+.55,q+.75,t)) for q in(r1,r2));me=lambda t:sum(ss(q,q+.06,t)*(1-ss(q+.6,q+.8,t)) for q in(mew,m2,m3))
    s.put('hole-torn',*C,2050,'mid',f=lambda t:dict(s=max(.02,0+.78*ss(B-.03,B+.09,t)+.10*spring(t-B-.09,3,5)),turn=4,show=t>B-.03),z=1,rate=30)
    def li(t):
        u=ss(B,B+.15,t);d=ss(shy,shy+.9,t)+.75*ss(m2,m2+.3,t)-.6*ss(pk,pk+.18,t)+.65*ss(m3,m3+.12,t);an=ss(r1-.3,r1-.05,t)*(t<r1)+ss(r2-.3,r2-.05,t)*(t<r2);return dict(s=max(.05,u*(1+.30*roar(t)-.09*an+.12*spring(t-B-.1,2.4,4))*(1-.55*d)),x=16*sin(t*70)*roar(t)-60*me(t),y=14*sin(t*61)*roar(t)+130*d,turn=5*sin(t*2)*(t<kt)-9*ss(kt+.2,kt+.5,t)+3*sin(t*60)*roar(t)+4*sin(t*45)*(pk<t<m3),sy=1+.10*roar(t)-.04*an,show=t>B)
    er=lambda sg:lambda t:sg*(6*roar(t)*sin(t*40)-6*ss(mew,mew+.1,t)+3*sin(t*5)*(t<mew))
    s.put('lion-face',*C,1620,'mid',f=li,parts=dict(ear=er(1),farear=er(-1)),z=3,rate=30)
    r=random.Random(4)
    # something pushes at the paper from behind: scraps jump off before he is through
    for i in range(5):
        a=-2.6+i*1.1;s.put('torn-paper',C[0]+120*i-240,C[1]+90*(i%2),260,'mid',f=(lambda a,i:lambda t:(lambda p:dict(x=1500*p*cos(a),y=1300*p*sin(a)+900*p*p,turn=500*p,s=.4+p,show=0<=p<1))(t-.12-.1*i))(a,i),z=7,rate=30,name='scrap')
    for c,n,rx,ry_,h,t0,z in((C,20,1330,900,760,B,2),((2390,1640),11,480,330,330,kt,5)):
        for i in range(n):
            a=2*pi*(i+.5)/n;s.put('torn-paper',*c,h*r.uniform(.85,1.15),'mid',f=(lambda a,rx,ry_,t0,w:lambda t:(lambda u:dict(x=rx*u*cos(a),y=ry_*u*sin(a),turn=math.degrees(a)+w+3*roar(t)*sin(t*50+a),s=.25+.75*u,show=t>t0))(ss(t0-.03,t0+.12,t)+.08*spring(t-t0-.1,3,5)))(a,rx,ry_,t0,r.uniform(60,120)),z=z,rate=30,name='flap')
    for q,(t0,n,c) in enumerate(((B,12,C),(kt,6,(2390,1640)))):
        for i in range(n):
            a=2*pi*i/n+r.uniform(-.2,.2);v=r.uniform(1300,2300);s.put('torn-paper' if i%2 else 'torn-paper-corner',*c,r.uniform(150,330),'mid',f=(lambda t0,a,v,i:lambda t:(lambda p:dict(x=v*p*cos(a),y=v*p*sin(a)+900*p*p,turn=400*p*(-1)**i,s=.5+p,show=0<=p<1.3))(t-t0))(t0,a,v,i),z=7,rate=30)
    # beside him a small hole, and a small one who is louder
    s.put('hole-torn',2390,1640,760,'mid',f=lambda t:dict(s=max(.02,ss(kt-.03,kt+.09,t)+.15*spring(t-kt-.09,3,5)),show=t>kt-.03),z=4,rate=30,name='hole2')
    s.put('kitten-standing',2400,1890,620,f=lambda t:dict(s=max(.05,ss(kt,kt+.15,t))*(1+.55*me(t)),turn=6*sin(t*50)*me(t),show=t>kt),parts=dict(head=lambda t:6*sin(t*5),tail=lambda t:10*sin(t*8)),z=6,rate=30)
    s.cam=lambda t:(1440+(26*roar(t)+60*me(t))*sin(t*83),1080+(20*roar(t)+46*me(t))*sin(t*71),1.0+.05*ss(0,B,t)-.05*ss(B,B+.2,t));onbeat(s,0.63,1.20,2.03,3.73,5.60,7.27);s.save()

@shot
def trunk_sneeze():
    s=Shot('trunk-sneeze',7.4,.6,(321,108));b=60/108;s.bg('kitchen',quiet=False,depth=.3,scale=1.35)
    H=2500;W_=H*640/1125;X0,Y0=2130,-330;tilt=b*1.2;ah=b*3;ch=b*5.6;ah2=b*8.6;ch2=b*10.2
    AH=lambda t:ss(ah,ch-.12,t)*(t<ch)+ss(ah2,ch2-.12,t)*(ch+.5<t<ch2)
    CH=lambda t:dec(t,ch,4)*(t<ah2)+dec(t,ch2,4)
    def hd(t):
        a=AH(t);return dict(x=170*a-420*CH(t)+9*a*sin(t*60),y=-190*a+90*CH(t),turn=13*a-22*CH(t)+1.5*sin(t*2),**sq(-.06*a+.08*(land(t,ch,5,2.6)*(t<ah2)+land(t,ch2,5,2.6))))
    TP=lambda t:at(X0,Y0,H,W_,hd(t),.13,.73,(.5,0))
    s.put('elephant-head',X0,Y0,H,(.5,0),f=hd,parts=dict(trunk=lambda t:5*sin(t*6)*(t<ah)-5*AH(t)+5*CH(t)),z=4,rate=30)
    # the pepper pot tips itself under his nose
    def fly(x0,y0,vx,vy,w,k=0):
        return lambda t:(lambda q:dict(x=vx*q-300*q*q,y=-vy*q+1500*q*q,turn=w*q,s=1+.5*q,show=q<1.6) if q>0 else dict(turn=k*sin(t*50)*AH(t),y=-10*abs(sin(t*40))*AH(t)))(t-ch-(1700-x0)/9000)
    J=fly(620,0,-1500,1500,-700)
    s.put('mason-jar',760,2120,760,(.7,1),f=lambda t:J(t) if t>ch else dict(turn=62*ss(tilt-.3,tilt,t)+7*sin(t*36)*(tilt<t<ah)-62*ss(ah,ah+.3,t)+3*sin(t*50)*AH(t)),z=5,rate=30)
    r=random.Random(7)
    for i in range(44):
        t0=tilt+.02*i;w=r.uniform(26,62);ox,oy=r.uniform(-150,150),r.uniform(-90,90)
        s.put('peppercorn' if 0 else 'seed-pine',1300,1700,w,'mid',f=(lambda t0,ox,oy:lambda t:(lambda u:(lambda T:dict(x=mix(ox,T[0]-1300,u*u),y=mix(oy,T[1]-1700,u*u)-160*sin(pi*u)+oy*(1-u),turn=700*u,show=0<=u<1))(TP(t)))((t-t0)/.55))(t0,ox,oy),z=6,rate=30)
    # all that stands in the kitchen goes with the sneeze
    for i,(n,x,y,h,vx,vy) in enumerate((('cat-lying',330,2120,560,-900,2100),('kettle',1270,2130,430,-2300,1500),('stock-pot',1010,2160,420,-1900,2300),('eggs-in-bowl',260,1330,330,-1000,900),('waffle-iron',1560,2150,330,-2600,1100))):
        s.put(n,x,y,h,f=fly(x,y,vx,vy,(-1)**i*620,3),z=(3,6,5,3,7)[i],rate=30)
    for q in(ch,ch2):
        for k in range(3):s.put('photo-steam-ball',0,0,640,'mid',f=(lambda q,k:lambda t:(lambda p:dict(x=TP(q)[0]-(1700+500*k)*p,y=TP(q)[1]+(k-1)*500*p,s=.25+2.2*p,turn=-90*p*(k-1),show=0<=p<.6))(t-q))(q,k),z=6,rate=30)
        for i in range(24):
            a=pi+r.uniform(-.7,.7);v=r.uniform(1500,3300);s.put('seed-pine',0,0,r.uniform(50,110),'mid',f=(lambda q,a,v:lambda t:(lambda p:dict(x=TP(q)[0]+v*p*cos(a),y=TP(q)[1]+v*p*sin(a)+500*p*p,turn=900*p,show=0<=p<1.2))(t-q))(q,a,v),z=7,rate=30)
    # it all comes down again, and the pot lands on his nose; the second sneeze shoots it at us
    pt=ch+1.0
    def pot(t):
        u=lin(pt-.45,pt,t);x,y=TP(t)
        if t<ch2:return dict(x=mix(900,x-10,u),y=mix(-600,y+20,u*u),turn=540*(1-u)-78+6*spring(t-pt,3,3),show=t>pt-.45,**sq(.2*land(t,pt,6,3)))
        q=t-ch2;x,y=TP(ch2);return dict(x=mix(x,1250,min(1,q*2)),y=mix(y,1080,min(1,q*2)),turn=-78-420*q,s=1+4.2*q,show=q<.9)
    s.put('saucepan',0,0,560,(.4,.5),f=pot,z=8,rate=30)
    # last: the cat was still up there
    cd=ch2+.85
    s.put('cat-lying',0,0,760,'mid',f=lambda t:(lambda u:dict(x=TP(t)[0]+30,y=mix(-500,TP(t)[1]-250,u*u),turn=(1-u)*200+7*spring(t-cd,3,3),show=t>cd-.4,**sq(.25*land(t,cd,6,2.6))))(lin(cd-.4,cd,t)),parts=dict(head=lambda t:7*sin(t*8)),z=9,rate=30,name='cat back')
    s.cam=lambda t:(1440+34*CH(t)*sin(t*70),1100+20*CH(t)*sin(t*61),1.0+.09*AH(t));s.save()

@shot
def jack_dive():
    s=Shot('jack-dive',6.6,.2,(322,120));b=.5;s.bg('pumpkin-patch-night',quiet=False,depth=.3,scale=1.4)
    H=1660;D=[b*1.5,b*3.5,b*5.5];FL=.85;blow=b*9.7;hold=b*7.4
    g_=lambda t:sum(land(t,q+FL,6,2.6) for q in D);full=lambda t:ss(hold,blow-.1,t)*(t<blow)
    jk=lambda t:dict(y=0,turn=2*sin(t*2)+(3*sin(t*45)*full(t)),**sq(.12*g_(t)-.13*full(t)+.2*land(t,blow,5,2.4)-.05*sum(ss(q+.35,q+FL-.05,t)*(t<q+FL) for q in D),.8))
    s.put('jack-lantern-goofy',1440,2260,H,f=jk,z=2,rate=30)
    MY=2260-H*.24
    for i,(n,h,q,a0,a1) in enumerate((('header-diver',780,D[0],-130,32),('feet-first-diver',780,D[1],-190,-20),('sitting-jumper',820,D[2],0,360))):
        def f(t,q=q,a0=a0,a1=a1,i=i):
            u=lin(q,q+FL,t);v=u*u*.4+.6*u;r=ss(q-.55,q-.2,t);sd=(-1,1,-1)[i]
            if t<q:return dict(x=sd*(1-r)*1900+sd*40,y=-330*r*0-hopu(t,q-.55,.35,-200)*-1+(-60+60*r),turn=a0*0+(0 if i<2 else 0),show=t>q-.55,sy=1-.12*ss(q-.2,q-.03,t))
            return dict(x=sd*40+sd*330*sin(pi*u),y=mix(0,MY-560,v)+arc(u,700),turn=mix(0,(46 if i<2 else 360),ss(.1,.8,u)),s=mix(1,.42,u**2),show=u<1)
        s.put(n,1440,560,h,'mid',f=f,z=4,rate=30)
        for k in range(5):s.put('splash-crown' if k==0 else 'photo-bubble',1440,MY,(420 if k==0 else 120),'mid',f=(lambda q,k:lambda t:(lambda p:dict(x=(k-2.5)*260*p*(k>0),y=-600*p*(k>0)+(700*p*p if k else -90),s=.4+1.2*p,show=0<=p<.55))(t-q-FL))(q,k),z=5,rate=30)
    # he holds it, and then all of it comes back
    s.put('photo-steam-ball',1440,MY,900,'mid',f=lambda t:(lambda q:dict(s=.3+3*q,y=100*q,show=0<=q<.4))(t-blow),z=5,rate=30)
    for i,(n,h,x,y) in enumerate((('header-diver',900,-1500,-700),('feet-first-diver',900,1500,-900),('sitting-jumper',900,150,-300),('perch',420,-1300,500),('trout',330,1400,400),('starfish',330,600,-1300),('perch',360,-500,-1300))):
        s.put(n,1440,MY,h,'mid',f=(lambda i,x,y:lambda t:(lambda q:dict(x=x*q,y=y*q+500*q*q*(i!=2),s=.25+1.9*q,turn=(-1)**i*260*q*(i!=2),show=q>=0))(t-blow-.05*i))(i,x,y),z=7,rate=30,name=f'out{i}')
    s.cam=lambda t:(1440+28*dec(t,blow,4)*sin(t*70),1090,.96+.10*ss(hold,blow,t)-.10*ss(blow,blow+.2,t));s.save()

@shot
def roof_rope():
    s=Shot('roof-rope',8,.3,(323,92));b=60/92;s.bg('sky-dusk',quiet=False,depth=.1,scale=1.25);wide(s,'roofs-paris',3500,1330,z=-5,depth=.9)
    for x in(130,2790):s.put('chimney-stone',x,2650,1450,z=6)
    cr=[b*1.4,b*3];el=b*5.4;boing=b*8.2;AIR=1.8;e2=boing+AIR
    wt=lambda t:ss(el,el+.5,t)
    wx=lambda t:mix(2350,1250,ss(0,el,t))-120*ss(el,boing,t)
    ex=lambda t:mix(3500,2130,ss(el-.7,boing-.5,t))
    def ry(x,t):
        base=1330-190*(x-130)/2660;a=wx(t);sag=90*min(1,max(0,1-abs(x-a)/1500))
        e=ex(t);return base+sag+470*(1-math.exp(-14*max(0,t-e2)))*max(0,1-abs(x-2130)/1500)+wt(t)*420*max(0,1-abs(x-e)/1300)*(1-ss(boing,boing+.1,t))+(-330*sin(pi*lin(boing,boing+.35,t))+80*spring(t-boing-.35,2.4,2))*max(0,1-abs(x-1500)/1500)
    rope(s,lambda u,t:(mix(130,2790,u),ry(mix(130,2790,u),t)),7,2,1.25)
    def wk(t):
        x=wx(t);til=6*sum(ss(q,q+.15,t)*(1-ss(q+.9,q+1.2,t))*(-1)**i for i,q in enumerate(cr));g=dict(x=x,y=ry(x,t)+18-16*abs(sin(t*6))*(t<el),turn=5*sin(t*3)+til+3*sin(t*17)*ss(el,el+.3,t))
        q=t-boing-.1
        if q>0:g.update(y=ry(x,boing)-3400*q+3600*q*q if q<.86 else ry(x,t)+18-60*dec(t,boing+.96,4)*abs(sin(t*12)),turn=-360*ss(0,.86,q)+4*sin(t*5)+16*ss(boing+1.2,boing+1.5,t)*(1-ss(e2,e2+.1,t)))
        if t>e2+.08:g.update(y=g['y']-4200*(t-e2-.08),turn=g['turn']-300*(t-e2-.08))
        return g
    s.put('tightrope-walker',0,0,1050,f=wk,parts=dict(torso=lambda t:4*sin(t*3+1),head=lambda t:5*sin(t*2)-5*ss(el,el+.3,t)),z=4,rate=30)
    ww=1050*935/929
    for i,q in enumerate(cr):
        uv=((.04,.53),(.86,.20))[i]
        def f(t,q=q,i=i,uv=uv):
            x,y=at(0,0,1050,ww,wk(t),*uv);sd=-1 if i==0 else 1
            if t<q:u=lin(q-.7,q,t);return dict(x=x+sd*1500*(1-u),y=y-900*(1-u)**1.5,turn=0,show=t>q-.7)
            z=t-boing-.1
            if z>0:return dict(x=x+sd*1700*z,y=y-900*z,turn=20*sin(t*20))
            return dict(x=x,y=y,sy=1-.15*land(t,q,6,2.6))
        s.put('crow-perched' if i else 'swallow',0,0,360,(.5,.97),f=f,parts=dict(head=lambda t:6*sin(t*5)),z=5,rate=30)
    def ep(t):
        x=ex(t);q=t-boing
        if q>0:return dict(x=x,y=ry(x,boing)+18-4300*q+4300/AIR*q*q,turn=-360*ss(.1,AIR-.1,q)) if q<AIR else dict(x=x,y=ry(x,t)+18,turn=5*spring(q-AIR,2,3),**sq(.16*land(t,e2,6,2.6)))
        return dict(x=x,y=ry(x,t)+18,turn=4*sin(t*6),show=t>el-.75)
    s.put('elephant-on-ball',0,0,1180,f=ep,parts=dict(trunk=lambda t:5*sin(t*6),tail=lambda t:8*sin(t*8)),z=3,rate=30)
    s.cam=lambda t:(1440,1080-60*ss(boing,boing+.3,t),1.0);onbeat(s,5.40);s.save()

@shot
def moon_tower():
    s=Shot('moon-tower',8,.1,(324,84));b=60/84;s.bg('night-stars',quiet=False,depth=0,scale=1.15)
    z1=b*1.9;z2=b*4.6;end=b*7.4
    # the whole tower turns about the foot of the stool: a shake when the goose sits, then it goes over
    lw=lambda t:2.6*spring(t-end-.5,1.3,1.6)-24*lin(end+1.35,s.L+.1,t)**2.2
    def tw(X,Y,g):
        def f(t):
            q=dict(g(t));a=math.radians(lw(t));dx,dy=X+q.get('x',0)-1450,Y+q.get('y',0)-14050
            q.update(x=1450+dx*cos(a)-dy*sin(a)-X,y=14050+dx*sin(a)+dy*cos(a)-Y,turn=q.get('turn',0)+lw(t));return q
        return f
    sw=lambda t,k,p=0:k*sin(t*2*pi/(b*4)+p)
    lean=lambda t:sw(t,3)
    E1=lambda t:dict(turn=sw(t,5,1)+9*spring(t-.25,1.6,2.2),**sq(.16*land(t,end+.5,5,2.4)),y=-30*abs(sin(t*pi/b)))
    T=lambda t:-90*abs(sin(t*pi/b))*0
    # from the top: elephant, the moon, elephant, and under them all a poodle on a stool
    s.put('elephant-on-ball',1440,1790,1300,f=tw(1440,1790,E1),parts=dict(trunk=lambda t:5*sin(t*3),tail=lambda t:8*sin(t*5)),z=5,rate=30)
    s.put('photo-moon-full',1440,3020,2520,'mid',f=tw(1440,3020,lambda t:dict(turn=sw(t,24,.4),x=sw(t,30,1))),z=4,rate=30)
    s.put('elephant-on-ball',1500,9150,5000,f=tw(1500,9150,lambda t:dict(turn=sw(t,2.2,2),**sq(.05*land(t,end+.62,5,2.2)))),parts=dict(trunk=lambda t:5*sin(t*2),tail=lambda t:8*sin(t*3)),z=3,rate=30,name='big')
    s.put('poodle-on-stool',1450,14050,5000,f=tw(1450,14050,lambda t:dict(**sq(.02*sin(t*2*pi/b)+.10*land(t,end+.75,5,2.2)))),parts=dict(head=lambda t:4*sin(t*3)-6*ss(end+1.0,end+1.3,t)),z=2,rate=30)
    s.put('astronaut',0,0,3300,'mid',f=lambda t:dict(x=mix(9500,-4500,lin(z1,s.L,t)),y=mix(2500,5600,lin(z1,s.L,t)),turn=-50*t),z=1,rate=30)
    # last: a flea of a bird sits down on the top, and all of it shakes
    k=lambda t:dec(t,end+.5,1.2)*(1 if t>end+.5 else 0)
    s.put('goose',1330,560,2300,f=tw(1330,560,lambda t:(lambda u:dict(x=mix(9000,0,u),y=mix(-4200,0,u),turn=-14*(1-u),show=t>end-.6,**sq(.15*land(t,end+.5,5,2.4))))(ss(end-.6,end+.5,t))),z=6,rate=30)
    def cam(t):
        q=ss(z1,z1+.9,t);r=ss(z2,z2+.9,t);zz=math.exp(mix(mix(0,math.log(.34),q),math.log(.124),r));cy=mix(mix(1130,3300,q),5950,r);return 1440+160*k(t)*sin(t*40),cy+120*k(t)*sin(t*47),zz
    s.cam=cam;onbeat(s,0.30,1.47,3.40);s.save()

@shot
def wire_kick():
    s=Shot('wire-kick',8,.4,(325,132));b=60/132*2;s.bg('field-storm',quiet=False,depth=.1,scale=1.5);m=s.cast[-1];a=list(m['_']);a[1]=1420;m['_']=tuple(a)
    KS=[b*1,b*2,b*3];K4=b*4.4;peck=b*5.9;X=[1800,1400,1000];bx=[1460,1060,660];cond=330
    wy=lambda x,t:1430+90*sin(pi*x/2880)+28*sum(spring(t-q,3,3) for q in KS+[K4])*sin(pi*x/2880)+(-150*spring(t-peck-.1,2,1.6))*sin(pi*clamp(x/2880))
    rope(s,lambda u,t:(-60+3000*u,wy(-60+3000*u,t)),7,2,1.3)
    def dx(t):
        x=2150
        for q,a in zip(KS+[K4],X+[760]):x=mix(x,a,ss(q-.42,q-.1,t))
        return x
    def dn(t):
        x=dx(t);k=sum(ss(q-.12,q,t)*(1-ss(q+.12,q+.35,t)) for q in KS+[K4]);h=sum(hopu(t,q-.42,.32,230) for q in KS+[K4]);g=dict(x=x,y=wy(x,t)+12+h,turn=4*sin(t*4)*0+17*k+(9*spring(t-K4,4,3)*2),sx=-1+0*k)
        if t>peck:q=t-peck;g.update(x=x+500*q,y=wy(x,peck)-700*q+3600*q*q,turn=300*q)
        return g
    s.put('high-kick-dancer',0,0,1330,(.62,.99),f=dn,parts=dict(head=lambda t:5*sin(t*6),arm=lambda t:8*sin(t*8),fararm=lambda t:-6*sin(t*8)),z=4,rate=30)
    for i,(n,q,fl) in enumerate(zip(('crow-perched','redwing','swallow'),KS,(True,False,False))):
        def f(t,i=i,q=q):
            x=bx[i];p=t-q
            if p<0:return dict(x=x,y=wy(x,t)+8-14*abs(sin(t*7+i))*0,turn=3*sin(t*5+i),sy=1+.03*sin(t*9+i))
            if p<1.6:return dict(x=x-2100*p,y=wy(x,q)-1500*p+500*p*p,turn=-900*p)
            r=peck+.6+.16*i;u=ss(r-.5,r,t);X_=(1900,1500,1100)[i];return dict(x=mix(X_+(900 if i%2 else -700),X_,u),y=mix(-600,wy(X_,t)+8,u),turn=0,show=t>r-.5,sy=1-.2*land(t,r,6,2.6))
        s.put(n,0,0,(560,470,520)[i],(.5,.97),f=f,parts=dict(head=(lambda i:lambda t:6*sin(t*6+i))(i)),z=3,flip=fl,rate=30)
    s.put('condor-perched',cond,0,1230,(.5,.97),f=lambda t:dict(y=wy(cond,t)+14,turn=4*spring(t-K4,2,4)+26*ss(peck-.14,peck,t)*(1-ss(peck+.15,peck+.5,t))-9*ss(K4+.3,K4+.7,t)*(1-ss(peck-.2,peck-.1,t))),parts=dict(head=lambda t:-5*ss(K4+.3,K4+.6,t)*(t<peck-.1)+5*sin(t*3)*(t>peck+.6)),z=5,rate=30)
    s.cam=lambda t:(1440,1080+0*t,mix(1.0,1.10,ss(K4,peck,t))-.10*ss(peck,peck+.3,t));onbeat(s,0.53,1.10,1.43,2.03,2.37,2.93,3.63,4.03,5.50);s.save()

@shot
def bull_run():
    s=Shot('bull-run',8,.7,(326,144));b=60/144*2;V=1500;stop=b*4.9;herd=b*7.0
    vel=lambda t:V*(1-ss(stop,stop+.25,t))+V*1.2*ss(herd,herd+.2,t)
    N=240;ds=[0]
    for i in range(N):ds.append(ds[-1]+vel((i+.5)*8/N)*8/N)
    dist=lambda t:ds[min(N,int(t/8*N+.5))]
    w=2880*1.2
    s.bg('field-clouds',False,.05,1.3);m=s.cast[-1];a=list(m['_']);a[1]=960;a[4]=lambda t:dict(x=.035*dist(t)-170);a[8]=30;m['_']=tuple(a)
    for i in range(5):s.put('meadow-photo-long',900-i*3560,2420,1000,f=lambda t:dict(x=.95*dist(t)),z=-30,rate=30,flip=bool(i%2),name=f'grass{i}')
    for i in range(7):bw=mask('fence-wire');s.put('fence-wire',300-i*1690,2330,840,f=lambda t:dict(x=1.35*dist(t)),z=12,rate=30,flip=bool(i%2),name=f'fence{i}')
    G=2010;run=lambda t,p,h=80,k=5,f=9:dict(y=-h*abs(sin(t*f+p)),turn=k*sin(t*f+p))
    see=b*2.6
    def bu(t):
        x=1500-60*sin(t*1.5)-260*ss(see,b*4.3,t);g=run(t,0,60,3) if t<see else run(t,0,120,7,13);g['x']=x
        if see-.05<t<see+.3:g['y']-=0+190*sin(pi*(t-see+.05)/.35)
        if stop<t<herd:g=dict(x=x+0,y=0,turn=-5*spring(t-stop,2,3),sy=1+.035*sin(t*11))
        if t>herd:q=t-herd;u=ss(0,.25,q);g=dict(x=x+80*u-200*q,y=-640*u-90*abs(sin(t*11)),turn=9*sin(t*11)-6)
        return g
    s.put('bull-costume',0,G,1180,f=bu,parts=dict(tail=lambda t:12*sin(t*9),foreleg=lambda t:7*sin(t*18)*(not stop+.2<t<herd),midleg=lambda t:-7*sin(t*18)*(not stop+.2<t<herd),hindlegs=lambda t:7*sin(t*18)*(not stop+.2<t<herd),head=lambda t:4*sin(t*7)),z=5,rate=30)
    lg=lambda p:dict(front_leg=wg(1,13,19),front_leg_far=wg(-1,13,19),hind_leg=wg(-1,9,19),tail=lambda t:9*sin(t*9),head=lambda t:7*sin(t*9+p))
    s.put('guernsey-cow',0,G-20,1050,f=lambda t:dict(x=path([(0,4200),(b*1.5,4200),(b*3.2,2750),(stop,2330),(stop+.75,-1700),(9,-1800)],t)[0],**run(t,1,130,5,10)),parts=lg(0),z=4,rate=30)
    for i,(n,x,h,dy) in enumerate((('guernsey-cow',900,860,-40),('bison',1900,900,30),('guernsey-cow',2800,900,60),('bison',3500,800,-20))):
        s.put(n,0,G+dy,h,f=(lambda i,x:lambda t:dict(x=x-300+3300*(1-ss(herd-.45,herd+.15,t))-130*max(0,t-herd)+40*sin(t*5+i),show=t>herd-.5,**run(t,i*1.3,110,5,11)))(i,x),parts=lg(i) if n[0]=='g' else dict(leg=wg(1,6,20),leg_far=wg(-1,6,20),hind_leg=wg(-1,6,20),tail=wg(1,9,8)),z=6 if dy>0 else 4,rate=30,name=f'herd{i}')
    for i in range(4):dust(s,2100-i*300,2040,herd+.1+.25*i,360,7,.6,300)
    s.cam=lambda t:(1440,1080+14*(t>herd)*sin(t*40),1.0);s.save()

@shot
def odd_flock():
    s=Shot('odd-flock',8,.4,(327,116));b=60/116;s.scroll('sky-dusk',900,quiet=False,depth=1,scale=1.25)
    fy=lambda i:-1 if i%2 else 1
    beat=lambda t,p=0:sin(t*2*pi/b+p)
    # cranes in a line; at each bar the next one is less of a bird
    XY=[(620,560),(1130,900),(1640,1240),(2150,1560)]
    for i,(x,y) in enumerate(XY[:2]):s.put('crane-flying',x,y,760,'mid',f=(lambda i:lambda t:dict(x=60*sin(t*1.2+i),y=45*beat(t,i*.6),turn=3*beat(t,i)))(i),parts=dict(wing=dict(f=(lambda i:lambda t:12*beat(t,i*.6))(i),rate=30),wing_far=dict(f=(lambda i:lambda t:-12*beat(t,i*.6))(i),rate=30)),z=3+i,rate=30,name=f'crane{i}')
    def inn(t0,x,y,g):
        def f(t):
            u=ss(t0-.7,t0,t);q=g(t);q['x']=q.get('x',0)+mix(2700,0,u);q['y']=q.get('y',0)+mix(500,0,u);q['show']=t>t0-.75;return q
        return f
    s.put('winged-flyer',1640,1130,740,'mid',f=inn(b*2.4,0,0,lambda t:dict(y=60*beat(t),turn=4*beat(t))),parts=dict(wing=dict(f=lambda t:12*beat(t),rate=30),arm=lambda t:8*beat(t,1),fararm=lambda t:-8*beat(t,1),legs=lambda t:4*beat(t,2)),z=6,rate=30)
    s.put('plunging-diver',2170,1500,620,'mid',f=inn(b*4.4,0,0,lambda t:dict(y=60*beat(t,1),turn=33+9*beat(t,1))),parts=dict(arms=lambda t:5*sin(t*14),legs=lambda t:5*sin(t*20)),z=7,rate=30)
    hp=b*7;fal=b*11.4
    # the last one is a hippo, with two fans
    def h(t):
        g=dict(y=80*beat(t,2),turn=6*beat(t,2),**sq(.04*beat(t,1)));q=t-fal
        if q>0:g=dict(y=2600*q*q,x=500*q,turn=-120*q*q)
        return g
    HX,HY=1500,1590
    s.put('hippopotamus',HX,HY,800,'mid',f=inn(hp,0,0,h),parts=dict(head=lambda t:3*beat(t)),z=9,flip=True,rate=30)
    fw=lambda sg:lambda t:(lambda g:dict(x=g.get('x',0)*1+(q_(t)*sg*700),y=g.get('y',0)*(t<fal)-q_(t)*200,turn=-20+sg*8+(46*sin(t*21) if t<fal else 300*q_(t)*sg)))(h(t) if t<fal else {})
    q_=lambda t:max(0,t-fal)
    s.put('feather-ostrich',HX+60,HY-230,400,(.5,.95),f=inn(hp,0,0,fw(-1)),z=8,rate=30);s.put('feather-ostrich',HX+160,HY-200,400,(.5,.95),f=inn(hp,0,0,fw(1)),z=10,rate=30,name='fan2')
    for i in range(5):s.put('puff-ink',0,0,760+90*(i%3),'mid',f=(lambda i:lambda t:dict(x=-700+(1900*t+i*1300)%5200,y=2150-60*(i%2)))(i),z=12 if i%2 else -3,rate=30,name=f'cl{i}')
    s.cam=lambda t:(mix(1250,1440,ss(b*2,hp,t)),mix(960,1080,ss(b*2,hp,t)),mix(1.22,1,ss(b*2,hp,t)));onbeat(s,1.00,1.77,3.30);s.save()

@shot
def reef_hoop():
    s=Shot('reef-hoop',8,.3,(328,104));b=60/104;s.bg('reef-light',quiet=False,depth=.3,scale=1.3)
    G=2100;RX,RY=1330,1180;P=[b*2,b*3.5,b*5];sh=b*7.4;back=b*10.6
    pl=lambda t:max(0,t-sh);tow=lambda t:-2100*pl(t)-300*(1-math.exp(-6*pl(t)))
    lift=lambda t:-130*ss(sh,sh+.4,t)
    def be(t):
        if t<back:return dict(x=tow(t),y=lift(t)-24*abs(sin(t*pi/b)),turn=3*sin(t*2*pi/(2*b))-34*ss(sh,sh+.3,t))
        q=t-back;return dict(x=-1600+2300*q,y=-330+50*sin(t*9),turn=-42+6*sin(t*11),sx=1)
    s.put('bear-dancing',640,G,1500,f=be,parts=dict(head=lambda t:4*sin(t*5),arm=lambda t:5*sin(t*pi/b)),z=4,rate=30)
    def rg(t):
        if t<back:return dict(x=tow(t),y=lift(t)*.5-18*abs(sin(t*pi/b)),turn=6*sin(t*4)*(t<sh),sx=.42+.03*sin(t*3),s=1+.12*sum(spring(t-q,3,4) for q in P)-.2*ss(sh,sh+.2,t))
        q=t-back;return dict(x=-1600+2300*q+800,y=-420+30*sin(t*9),sx=.42,s=.8)
    s.put('rope-ring',RX,RY,1000,'mid',f=rg,z=6,rate=30)
    for i,(n,h,q) in enumerate((('perch',470,P[0]),('trout',380,P[1]),('sunfish',760,P[2]))):
        s.put(n,RX,RY,h,'mid',f=(lambda q,i:lambda t:(lambda p:dict(x=-1500*p-300*p*abs(p)*(p>0),y=520*p*p if p<0 else 200*p*p,turn=-26*p*2 if abs(p)<.8 else -42*(1 if p>0 else -1),show=abs(p)<2))(t-q))(q,i),parts=dict(tail=wg(1,15,18)) if i<2 else dict(fin_top=wg(1,14,13),fin_low=wg(-1,14,13)),z=5,rate=30)
    def sk(t):
        if t<sh:p=t-sh;return dict(x=-2700*p+620,y=60*sin(t*3),show=p>-1.1)
        if t<back:return dict(x=620+tow(t),y=20*sin(t*9))
        q=t-back;return dict(x=-1600+2300*q+1000,y=-420+30*sin(t*9),turn=0,sx=-1)
    s.put('shark',RX,RY,980,'mid',f=sk,parts=dict(tail=wg(1,20,13),fin=wg(1,10,9)),z=5.0 and 5,rate=30)
    s.put('helmet-diver',2500,G+60,1050,f=lambda t:dict(y=-hopu(t,back+.2,.8,-260)*-1 if back+.2<t<back+1 else -10*abs(sin(t*pi/b)),turn=3*sin(t*2)-10*ss(sh,sh+.3,t)*(1-ss(back,back+.3,t))),parts=dict(helmet=lambda t:4*sin(t*2)),z=3,flip=True,rate=30)
    r=random.Random(3)
    for i in range(16):
        x0=(2430,690)[i%2]+r.uniform(-60,60);t0=r.uniform(-1,7);s.put('photo-bubble',x0,1050,r.uniform(60,150),'mid',f=(lambda t0,i:lambda t:(lambda q:dict(x=60*sin(q*5+i),y=-700*q,show=0<=q<1.9))(t-t0))(t0,i),z=7,rate=30,name=f'bub{i}')
    s.cam=lambda t:(1440+14*dec(t,sh,5)*sin(t*60),1080,1.06-.06*ss(b*5,sh,t));s.save()

@shot
def sword_carve():
    s=Shot('sword-carve',7.5,.2,(329,128));b=60/128;s.bg('pumpkin-patch-night',quiet=False,depth=.35,scale=1.3)
    G=2080;S=[b*1.4,b*2.4,b*3.4];ta=b*4.6;gr=b*5.6;jump=b*7.1;on=jump+.45;gu=b*12.4;ge=gu+.32
    PX=2070;cut_=S[2]+.05
    sl=lambda t:sum(ss(q-.10,q+.03,t)*(1-ss(q+.12,q+.32,t)) for q in S)
    up=lambda t:sum(ss(q-.38,q-.14,t)*(1-ss(q-.10,q+.03,t)) for q in S)
    def cl(t):
        run_=max(0,t-on);g=dict(x=260*ss(S[0]-.4,S[0]-.1,t)-90*up(t)+150*sl(t)-210*ss(gr,gr+.5,t),y=-hopu(t,0,.01,0),turn=-9*up(t)+15*sl(t)-9*ss(gr,gr+.4,t),**sq(.18*land(t,on,6,2.6)*(t>on)))
        if run_:n=min(run_,gu-.3-on)/.3;k=int(n);f=n-k;st=lambda i:(0,230,460,690,460,230,460,460,460)[i];g.update(x=g['x']+mix(st(k),st(k+1),ss(.12,.88,f)),y=-150*sin(pi*f),turn=9*sin(pi*f)*(-1)**k,show=t<ge,**sq(.10*(1-ss(0,.2,f))+.62*lin(gu,ge,t)**1.5+.18*land(t,on,6,2.6)))
        return g
    s.put('clown-sword',760,G,1560,f=cl,parts=dict(sword=dict(f=lambda t:-8*up(t)+8*sl(t)+(8*sin(t*30) if t>gr else 0),rate=30),head=lambda t:5*sin(t*4)),z=4,rate=30)
    s.put('photo-pumpkin-round',PX,G+40,1020,f=lambda t:dict(turn=5*sum(spring(t-q,3,4) for q in S),show=t<cut_),z=3,rate=30)
    def jk(t):
        k=ss(gr,gr+.4,t);g=dict(turn=5*spring(t-cut_,3,4)+8*sin(t*17)*k*(t<jump),s=1+.22*k,y=-120*abs(sin(t*9))*k*(t<jump-.1),show=cut_<=t)
        if t>jump:
            u=lin(jump,on,t);c=cl(max(t,on));HX,HY=760+c['x']-190,G+c['y']-1560*.70+240
            g.update(x=mix(0,HX-PX,u),y=mix(0,HY-(G+40),u)+arc(u,600),turn=mix(0,-14,u)+c['turn']*u,s=mix(1.22,.80,u)*(1-.16*land(t,on,6,2.6)))
            if t>gu-.3:v=lin(gu,ge,t)**1.6;h=max(0,t-ge-.35)/.33;f=h-int(h);g.update(x=mix(g['x'],1330-PX,v)+190*(int(h)+ss(.1,.9,f)),y=mix(g['y'],0,v)-150*ss(gu-.3,gu,t)*(1-v)-230*sin(pi*f),turn=mix(g['turn'],0,v)+9*sin(pi*f)*(-1)**int(h),s=mix(.80,1.34,ss(gu+.04,ge,t)),**sq(.22*land(t,ge,6,2.6)+(.12*(1-ss(0,.22,f)) if h>1 else 0)))
        return g
    s.put('photo-jack-yell',PX,G+40,1040,f=jk,z=6,rate=30)
    for i,q in enumerate(S):
        s.put('star-burst',PX-60+90*i,1500+70*i,900,'mid',f=(lambda q:lambda t:dict(s=.6+4*(t-q),turn=40,show=0<=t-q<.13))(q),z=7,rate=30,name=f'flash{i}')
        for k in range(6):s.put('confetti-square' if k%2 else 'confetti-long',PX,1560,150,'mid',f=(lambda q,k:lambda t:(lambda p:dict(x=1400*p*cos(k+i),y=-900*p-300*(k%3)*p+2600*p*p,turn=600*p,show=0<=p<1.1))(t-q))(q,k),z=5,rate=30)
    for i,(x,h) in enumerate(((330,430),(1480,330),(2700,500))):s.put('jack-lantern-ink',x,G+90+20*i,h,f=(lambda i:lambda t:dict(y=-(190*abs(sin((t-on)*8+i)) if t>on+.1 else 0),turn=6*sin(t*8+i)*(t>on)))(i),z=8 if i!=1 else 2,rate=30,name=f'crowd{i}')
    s.cam=lambda t:(1440+16*sum(dec(t,q,8) for q in S)*sin(t*70),1130,1.04+.08*ss(gr,jump,t)-.10*ss(jump,on,t));onbeat(s,0.63,1.30,1.60,3.37,6.13);s.save()

@shot
def chimney_dive():
    s=Shot('chimney-dive',8,.4,(330,120));b=.5;s.bg('sky-cloud',quiet=False,depth=.1,scale=1.3);wide(s,'town-roofs',3600,1130,z=-4,depth=.9)
    A,B=840,2130;TA,TB=1080,1200;D=[b*2,b*4,b*6.4];swl=b*7;blow=b*11
    full=lambda t:ss(swl,blow-.05,t)*(t<blow)
    ga=lambda t:dict(**sq(.03*sum(land(t,q,6,3) for q in D)));gb=lambda t:dict(turn=2.5*sin(t*45)*full(t),sx=1+.22*full(t)*(1+.2*sin(t*30)),sy=1-.05*full(t)+.12*spring(t-blow,2.4,3))
    s.put('chimney-stone-wide',A,TA+1500,1500,f=lambda t:{**ga(t),'turn':1.5*sin(t*40)*full(t)},z=5,rate=30);s.put('chimney-stone-wide',B,TB+1500,1500,f=gb,z=5,rate=30)
    for i,(n,h,sx_,a1) in enumerate((('header-diver',900,-1,42),('plunging-diver',600,1,-60))):
        s.put(n,A,TA,h,'mid',f=(lambda q,sx_,a1:lambda t:(lambda u,p:dict(x=sx_*(1500 if sx_<0 else 1900)*(1-u),y=mix(-500,0,u)+arc(u,560) if p<0 else 2600*p,turn=mix(-60*-sx_*-1 if False else (-50 if sx_<0 else 40),a1,ss(0,1,u)),show=u>0 and p<.3))(lin(q-.75,q,t),t-q))(D[i],sx_,a1),z=4,rate=30)
    # the third one sits, and he is a cork
    s.put('sitting-jumper',A,TA,1050,(.5,.62),f=lambda t:(lambda u,p:dict(y=mix(-2300,0,u*u)+(0 if t<blow else 1300*(t-blow-.0)**1.5),turn=5*sin(t*13)*(p>.2)*(t<blow),show=u>0 and t<blow+.9,**sq(.2*land(t,D[2],6,2.6))))(lin(D[2]-.5,D[2],t),t-D[2]),parts=dict(head=lambda t:4*sin(t*9)),z=4,rate=30)
    for q in D[:2]:
        s.put('splash-crown',A,TA+60,560,f=(lambda q:lambda t:(lambda p:dict(sy=max(.02,1.2*sin(pi*min(1,p/.6))),sx=.8+.5*p,show=0<=p<.6))(t-q-.06))(q),z=6,rate=30)
    s.put('photo-dust-tall',B,TB+200,1900,f=lambda t:(lambda p:dict(sy=max(.02,ss(0,.15,p)*(1-ss(1.6,2.4,p))*(1+.05*sin(t*30))),sx=.8+.1*sin(t*23),show=p>=0))(t-blow),z=4,rate=30)
    for i,(n,h,vx,a) in enumerate((('header-diver',820,-900,-150),('plunging-diver',560,500,120),('salmon-leaping',480,-450,-60),('perch',330,800,200),('cat-crouching',420,-1100,160),('starfish',280,250,300))):
        s.put(n,B,TB,h,'mid',f=(lambda i,vx,a:lambda t:(lambda q:dict(x=vx*q,y=-2500*q+1900*q*q,turn=a*q*2,show=q>=0))(t-blow-.02-.13*i))(i,vx,a),z=4 if i%2 else 7,rate=30,name=f'out{i}')
    s.cam=lambda t:(1440+22*dec(t,blow,3)*sin(t*66),1080,1.06-.06*ss(swl,blow,t));onbeat(s,3.23,5.60);s.save()

if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

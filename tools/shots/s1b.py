"""New ideas for the weakest shots of s1, s3 and s4 (round six). T(k) is the time when beat k sounds."""
from s4lib import *
from s4lib import puff as billow
W.clear()
D=dict
def dec(t,a,k=4):return math.exp(-k*(t-a)) if t>=a else 0
def arc(u,h):return -4*h*u*(1-u)
def land(t,a,k=6,f=2.6):return math.exp(-k*(t-a))*cos(2*pi*f*(t-a)) if t>=a else 0
def sq(v,k=.6):return dict(sy=1-v,sx=1+k*v)
def beat(bpm):return lambda k:.085+k*60/bpm
def dust(s,x,y,t0,h=420,z=8,d=.75,dx=500):
    for sd in(-1,1):s.put('photo-cloud-big',x,y,h,'mid',f=(lambda sd:lambda t:(lambda u:dict(x=sd*dx*(.35+u),y=-90*u,s=.35+.75*u**.5*(1-.5*u*u),turn=sd*30*u,show=0<=u<1))((t-t0)/d))(sd),z=z,flip=sd<0,rate=30)
def splash(s,n,x,y,h,t0,z=0,flip=False,L=.9,dx=0):
    def f(t):
        u=max(0,t-t0);return D(sy=max(.02,1.2*sin(pi*min(1,u/L))**.6),sx=.75+.5*u,x=dx*u,show=0<=t-t0<L)
    s.put(n,x,y,h,f=f,z=z,flip=flip,rate=30)
def at(x0,y0,h,w,g,u,v,pv=(.5,1)):
    """Where the point (u,v) of a figure is, when g moves it about its pivot pv."""
    a=math.radians(g.get('turn',0));dx=(u-pv[0])*w*g.get('sx',1)*g.get('s',1);dy=(v-pv[1])*h*g.get('sy',1)*g.get('s',1);return x0+g.get('x',0)+dx*cos(a)-dy*sin(a),y0+g.get('y',0)+dx*sin(a)+dy*cos(a)
def asp(n):b=mask(n);return (b[2]-b[0])/(b[3]-b[1])
def sea(s,y0,n=3,z=(-3,4,8),bpm=100,w=4300,turn=None):
    for i in range(n):
        g=lambda t,i=i:D(x=(40+20*i)*sin(t*pi*bpm/240+i*1.7),y=(9+6*i)*sin(t*pi*bpm/120+i*1.3))
        wide(s,('photo-sea-waves','photo-sea-gale','photo-sea-waves')[i%3],w,y0+210*i,f=g,z=z[i],rate=30)
wig=lambda a,w,p=0:dict(f=lambda t:a*sin(t*w+p),rate=30)

@shot
def biplane_loop():
    s=Shot('biplane-loop',8.2,.7,(32,132));T=beat(132);b=60/132;s.bg('sky-cloud',quiet=False,depth=.25,scale=1.2)
    X,TIP=1400,760;up=T(1);fl=T(11);back=T(14)
    fy=lambda t:1900*(1-ss(up-.35,up,t))-60*spring(t-up,2.4,3)
    hand=lambda t:D(x=26*sin(6.2*(t-up))*(up<t<fl),y=fy(t)+70*ss(fl-.4,fl-.06,t)*(1-ss(fl-.06,fl+.04,t))-90*dec(t,fl,5),turn=(3*sin(t*9)*(up+.3<t<fl))-17*ss(fl-.4,fl-.06,t)*(1-ss(fl-.06,fl+.04,t))+24*spring(t-fl,2.2,3.2)+(5*sin(t*15)*(t>back)))
    s.put('hand-two-fingers',X+20,2700,2000,(.45,1),f=hand,z=2,rate=30)
    # n turns round the fingers, faster and faster; the far half of a turn is behind them
    def orb(t,a0,ph,R,h):
        q=max(0,t-a0);a=ph+3.2*q+1.15*q*q;return R*cos(a),h*sin(a),a
    def pl(front,a0,out,ph,R,yo,ent):
        def f(t):
            if t<a0:
                u=lin(a0-ent,a0,t);x0,y0,_=orb(a0,a0,ph,R,150);return D(x=mix(2650 if ent>1 else 2900,x0,u),y=mix(40 if ent>1 else -420,y0+yo,ss(0,1,u))-60*sin(u*5),turn=-5+5*sin(t*6),show=front and u>0)
            if t>=out:
                q=t-out;return D(x=-300-3300*q,y=yo-900*q+900*q*q,turn=-500*q,s=1+.6*q,show=front and q<1.3)
            x,y,a=orb(t,a0,ph,R,150);v=sin(a);fr=sin(a)>=0   # near half: sin>0, and the plane flies to the left there
            k=v if abs(v)>.14 else .14*(1 if v>=0 else -1);return D(x=x+hand(t)['x'],y=y+yo+10*sin(t*20),sx=abs(k)**.5*(1 if k>0 else -1),s=1+.22*v,turn=8*cos(a),show=fr==front)
        return f
    for fr,z in((True,4),(False,1)):
        s.put('bi-plane',X,TIP,400,'mid',f=pl(fr,T(4),fl,.0,760,0,1.85),z=z,rate=30,name='plane'+str(z))
    # he is back, with three friends: all want a turn
    for i in range(4):
        for fr,z in((True,4),(False,1)):s.put('bi-plane' if i%2==0 else 'biplane-side',X,TIP,(300,260)[i%2],'mid',f=pl(fr,back+.24*i,99,0,820-70*i,(-190,60,250,-60)[i],.8),z=z,rate=30,name=f'p{i}{z}')
    for i in range(8):billow(s,'photo-smoke-billow',fl+.045*i,X-300-150*i,TIP-45*i+12*i*i*.4,200+24*(i%3),-420+60*(i%3),(-1)**i*70,.55+.07*i,1.7,z=3,spin=150*(-1)**i)
    for i,(x,y,h,z) in enumerate(((560,2240,900,6),(2650,2280,1000,7))):s.put('photo-cloud-big',x if i else 250,y,h,'mid',flip=i==0,name=f'cl{i}',f=lambda t,x=x:D(x=30*sin(t*.8+x)),z=z,depth=1.1)
    s.cam=lambda t:(1440+18*dec(t,fl,4)*sin(t*70),1080+16*dec(t,up,5)*sin(t*66),1+.06*ss(T(5),fl,t)-.06*ss(fl,fl+.2,t));s.save()

@shot
def storm_organ():
    s=Shot('storm-organ',8.6,.5,(41,120));T=beat(120);s.bg('field-storm',quiet=False,depth=.4,scale=1.15);G=2010
    h1,h2,h3,h4=T(4),T(7),T(11),T(15);hits=(h1,h2,h3,h4)
    tq=lambda t:sin(t*2*pi*2)
    man=lambda t:D(turn=1.6*tq(t)*(t<h3-.7)-3*ss(h3-.6,h3-.4,t)*(t<h3)+4*spring(t-h4,2.5,3),y=-14*abs(sin(t*2*pi)),show=t<h3 or t>=h4,**sq(.12*land(t,h4,6)*(t>h4)))
    s.put('organ-grinder',1440,G+60,1560,f=man,parts=D(head=lambda t:5*sin(t*4)*(t<h2)-11*ss(h2+.3,h2+.55,t)*(t<h3)+8*sin(t*9)*(t>h4+.2),monkey_head=lambda t:9*sin(t*12.6)),z=4,rate=30)
    for (a,c,x,h,hh,q,fl) in(('photo-turkey','roast-turkey',520,820,520,h1,False),('hog','ham',2360,700,500,h2,False)):
        s.put(a,x,G,h,f=(lambda q:lambda t:D(y=-26*abs(sin(t*2*pi)),turn=2*sin(t*6.3),show=t<q))(q),parts=D(head=lambda t:7*sin(t*6.3)),z=3,flip=fl,rate=30)
        s.put(c,x,G+30,hh,f=(lambda q:lambda t:D(y=-150*abs(sin((t-q)*8))*dec(t,q,3.2),show=t>=q,**sq(.35*land(t,q+.06,6))))(q),z=3,rate=30)
    # the third bolt is for him: the bones go on with the dance
    sk=lambda t:D(x=-60*sin((t-h3)*2*pi),y=-110*abs(sin((t-h3)*2*pi)),turn=7*sin((t-h3)*2*pi),show=h3<=t<h4)
    s.put('skeleton',1500,G+60,1480,f=sk,parts=D(head=wig(9,12.6),arm_l=wig(26,12.6),arm_r=wig(-26,12.6,.6),leg_l=wig(16,12.6),leg_r=wig(16,12.6,1.5)),z=4,rate=30)
    for i,(q,x) in enumerate(zip(hits,(520,2360,1470,1470))):
        for j,(d0,d1) in enumerate(((-.03,.07),(.13,.2))):
            s.put('photo-lightning' if j==0 else 'photo-lightning-tree',x,G-60,2300,(.12 if j==0 else .5,1),f=(lambda q,d0,d1:lambda t:D(show=q+d0<=t<q+d1,sx=1.5))(q,d0,d1),z=6,rate=30,flip=bool(i%2),name=f'bolt{i}{j}')
        s.put('star-burst',x,G-420,1100,'mid',f=(lambda q:lambda t:D(s=.5+4*(t-q),turn=30,show=0<=t-q<.1))(q),z=5,rate=30,name=f'burst{i}')
        for k in range(2):billow(s,'photo-smoke-billow',q+.05+.08*k,x+(-1)**k*110,G-240,430,(-1)**k*230,-520,1.3,1.5,z=6)
    for i,(x,y,h) in enumerate(((250,90,900),(1200,10,820),(2050,60,900),(2850,120,820))):
        s.put('photo-cloud-big',x,y,h,'mid',f=(lambda i:lambda t:D(turn=180,y=-1100*(1-ss(T(i*.75),T(i*.75)+.35,t))+22*spring(t-T(i*.75)-.3,2,3),x=26*sin(t*1.3+i)))(i),z=7,rate=30,flip=i>0,name=f'cl{i}')
    s.cam=lambda t:(1440+20*sum(dec(t,q,6) for q in hits)*sin(t*75),1080+20*sum(dec(t,q,6) for q in hits)*sin(t*63),1.02+.10*ss(h2,h3,t)-.08*ss(h3,h3+.15,t));s.save()

@shot
def sky_whale():
    s=Shot('sky-whale',8.6,.3,(46,108));T=beat(108);b=60/108;s.bg('sky-dusk',quiet=False,depth=.2,scale=1.25)
    Y=960;k1,k2=T(4),T(7);go=T(9)
    nose=lambda t:-90*ss(k1,k1+.35,t)+90*ss(k2-.45,k2,t)-50*ss(k2+.3,k2+.6,t)      # how far each one is from the kiss
    bob=lambda t:26*sin(t*2.3)
    a=lambda t:(lambda u:u)(1-(1-lin(0,k1,t))**1.6)
    def ship(t):
        x=mix(-1250,0,a(t))+nose(t);v=ss(go,go+1.9,t);return D(x=x+3600*v*v,y=bob(t)-330*v,turn=-6*sin(pi*v)-3*spring(t-k1,2.4,3)+2*sin(t*1.7),**sq(.0+.10*land(t,k1,6)*0,1),)|D(sx=1-.09*land(t,k1,6)-.05*land(t,k2,6),sy=1+.07*land(t,k1,6)+.04*land(t,k2,6))
    s.put('dirigible',1390,Y,390,(1,.5),f=ship,z=3,rate=30)
    def wh(t):
        x=mix(1150,0,a(t))-nose(t);v=ss(go,go+1.9,t);tn=ss(go-.35,go-.05,t);k=1-2*tn;k=k if abs(k)>.1 else .1
        return D(x=x+900*tn+3400*v*v,y=bob(t)+30-60*tn-330*v,sx=k*(1-.07*land(t,k1,6)),sy=1+.06*land(t,k1,6),turn=3*spring(t-k1,2.4,3)+3*sin(t*2)*(1-tn)-6*sin(pi*v))
    s.put('sperm-whale',1490,Y,820,(0,.36),f=wh,parts=D(tail=lambda t:11*sin(t*(4 if t<k1 else 6)),fin=lambda t:12*sin(t*5),jaw=lambda t:5*sin(t*3)),z=2,rate=30)
    for i in range(5):s.put('star-shaded',1440,Y-60,190,'mid',f=(lambda i:lambda t:(lambda q:D(x=900*q*cos(-pi*(i+.5)/5),y=900*q*sin(-pi*(i+.5)/5),turn=300*q,s=max(.02,1-1.5*q),show=0<=q<.62))(t-(k2)))(i),z=5,rate=30)
    # and some time later: the children take after both
    for i,(n,h,w) in enumerate((('sperm-whale',420,1),('dirigible',190,0),('sperm-whale',300,1),('dirigible',130,0))):
        t0=go+.95+.40*i
        s.put(n,-300,Y+330+(-1)**i*70,h,'mid',f=(lambda t0,i:lambda t:D(x=-300+1750*max(0,t-t0),y=-90*abs(sin((t-t0)*pi/b+i))-260*ss(t0,t0+2.2,t),turn=9*sin((t-t0)*2*pi/b),show=t>t0))(t0,i),parts=D(tail=lambda t:14*sin(t*13)) if w else {},flip=bool(w),z=6,rate=30,name=f'kid{i}')
    for i,(x,y,h,z,v) in enumerate(((260,2120,900,8,-25),(2600,2180,950,8,-25))):s.put('photo-cloud-big',x,y,h,'mid',flip=i==0,name=f'cl{i}',f=(lambda v:lambda t:D(x=v*t))(v),z=z,rate=30)
    s.cam=lambda t:(1440+14*dec(t,k1,5)*sin(t*60),1080,1.0+.09*ss(k1,k2,t)-.09*ss(go,go+.8,t));s.save()

@shot
def nose_diver():
    s=Shot('nose-diver',8.6,.5,(96,112));T=beat(112);b=60/112;s.bg('sky-dusk',quiet=False,depth=.2,scale=1.25)
    J=[T(2),T(3),T(4)];K=[T(6),T(7)];el=T(9.5);off=el+.42
    h=1500;w=h*asp('narwhal');PV=(.45,.55);X0,Y0=1130,1330
    dip=lambda t:sum(8*spring(t-q,2.3,3.4) for q in J+K)
    def nw(t):
        u=max(0,t-off);return D(y=16*sin(t*2)+(-3700*u+3300*u*u),x=300*u,turn=-33+dip(t)+44*ss(el,el+.16,t)*(1-ss(off,off+.1,t))-520*u,show=u<1.25)
    s.put('narwhal',X0,Y0,h,PV,f=nw,parts=D(tail=lambda t:7*sin(t*4)),z=2,rate=30)
    tip=lambda t:at(X0,Y0,h,w,nw(t),.93,.90,PV)
    def jumper(q,tl):
        def f(t):
            if t<q[0]:u=lin(q[0]-.55,q[0],t);p=tip(q[0]);return D(x=p[0]-900*(1-u),y=p[1]-1500*(1-u*u),turn=0,show=u>0)
            if t>=q[-1]:return D(show=False)
            i=0 if t<q[1] else 1
            if len(q)==2:i=0
            u=lin(q[i],q[i+1],t);p=tip(q[i]);p2=tip(q[i+1]);return D(x=mix(p[0],p2[0],u),y=mix(p[1],p2[1],u)+arc(u,430+260*i),turn=(360*ss(.1,.9,u) if i==len(q)-2 else 0),**sq(.2*land(t,q[i],7)))
        return f
    def dive(q):
        def f(t):
            u=(t-q)/.80;p=tip(q);return D(x=p[0]+760*u,y=p[1]+arc(clamp(u,0,1.2),760)+520*u,turn=-95+100*u,show=0<=u<1.0)
        return f
    for i,(q,n) in enumerate(((J,'sitting-jumper'),(K,'sitting-jumper'))):
        s.put(n,0,0,560,(.5,1),f=jumper(q,0),z=4,rate=30,name=f'j{i}');s.put('header-diver',0,0,640,'mid',f=dive(q[-1]),z=3,rate=30,name=f'd{i}')
        p=(2380+90*i);splash(s,'splash-crown',p,1830,620,q[-1]+.74,z=5);splash(s,'splash-wing',p+300,1830,380,q[-1]+.8,z=5,dx=200)
    # and one more guest
    def eph(t):
        p=tip(el)
        if t<el:u=lin(el-.42,el,t);return D(x=p[0]-150,y=p[1]-2300*(1-u*u),turn=-6*(1-u),show=u>0,sy=1.06)
        q=t-el;r=max(0,t-off);p=tip(min(t,off));return D(x=p[0]-150+60*r,y=p[1]+20+1700*r,turn=20*q,show=q<.95,**sq(.12*land(t,el,7)))
    s.put('elephant',0,0,1150,f=eph,parts=D(trunk=lambda t:-16*ss(el-.4,el,t),leg=wig(9,22)),z=3,rate=30)
    for n,x,hh,d in(('splash-crown',2050,1250,.10),('splash-wing',2600,800,.13),('splash-burst',1550,800,.13)):splash(s,n,x,1900,hh,el+d,z=6,L=1.1)
    # the narwhal comes home, nose first, and stays so
    hm=T(14)
    s.put('narwhal',1200,1640,1300,(.93,.90),f=lambda t:D(y=mix(-2700,330,lin(hm-.34,hm,t)**1.5),turn=52+9*spring(t-hm,2.2,1.6),show=t>hm-.34),parts=D(tail=lambda t:14*sin(t*11)),z=2,rate=30,name='home')
    splash(s,'splash-open-crown',1200,1840,560,hm,z=5)
    sea(s,1480,3,(1,7,9),112)
    s.cam=lambda t:(1440+20*dec(t,el,4)*sin(t*66),1080+16*dec(t,hm,5)*sin(t*66),1.0);s.save()

@shot
def drum_bounce():
    s=Shot('drum-bounce',8.4,.8,(76,120));T=beat(120);b=.5;s.bg('orchard',quiet=False,depth=.4,scale=1.2);X,G=1440,2090;H=1250
    el=T(9);up=T(11);top=G-1073
    F=[T(k) for k in(1,2,3,4,5,6,7,8,9)];P=[T(k) for k in(4.5,5.5,6.5,7.5,8.5)]
    thump=lambda t:.16*sum(land(t,q,9,3) for q in F[1:-1])+.22*sum(land(t,q,8,3) for q in P)+.20*land(t,el,5,2.6)
    wk=lambda t:max(0,t-up-.35);stp=lambda t:abs(sin(wk(t)*pi/b));wx=lambda t:-520*max(0,wk(t))
    lift=lambda t:-430*ss(up,up+.28,t)-34*spring(t-up-.28,2.5,3)
    fd=flat('drum');K=2.41;cv=[(x*K,y*K) for x,y in((95,0),(440,0),(425,62),(410,78),(350,95),(270,101),(200,98),(150,88),(128,66),(95,45))];fr_=cutpoly(fd,cv,True)
    gd=lambda t:D(x=wx(t),y=-60*stp(t),turn=3*sin(t*50)*dec(t,el,4)+5*sin(wk(t)*pi/b)*(wk(t)>0),**sq(thump(t),.5))
    for nm,im,z in(('back',fd,3),('front',fr_,5)):
        bb=im.getbbox();pic(s,'drum'+nm,[('d',im,(603,1204),0)],x=X,y=G,h=(bb[3]-bb[1])*1.049,pivot=((603-bb[0])/(bb[2]-bb[0]),(1204-bb[1])/(bb[3]-bb[1])),f=gd,z=z,rate=30)
    def bounce(B,x,hh,fromx):
        def f(t):
            if t<B[0]:u=lin(B[0]-.6,B[0],t);return D(x=x+fromx*(1-u),y=arc(u,500)+(G-top)*(1-u),turn=0,show=u>0)
            if t>=el:
                q=t-el;return D(x=x+(1 if fromx>0 else -1)*900*q,y=-2900*q+2900*q*q,turn=(1 if fromx>0 else -1)*500*q,show=q<1.3)
            i=max(j for j,q in enumerate(B) if t>=q);n=B[i+1] if i+1<len(B) else B[i]+b;u=lin(B[i],n,t);return D(x=x,y=arc(u,hh+22*i)+110*land(t,B[i],9,3)*.6,turn=(360*ss(.05,.95,u) if i%2 else 0),**sq(.25*land(t,B[i],9,3)))
        return f
    s.put('frog',X,top,430,f=bounce(F,-190,360,-1500),parts=D(hind_leg=wig(12,12)),z=6,rate=30)
    s.put('pig',X,top,560,f=bounce(P,240,300,1700),parts=D(front_leg=wig(14,20),hind_leg=wig(-14,20)),z=5,rate=30)
    E=1000;IN=-713
    def eph(t):
        if t<el:u=lin(el-.45,el,t);return D(y=mix(-3300,-1073,u*u),turn=-4*(1-u),show=u>0,sy=1.05)
        d=ss(el+.02,el+.12,t);return D(x=wx(t),y=mix(-1073,IN,d)-60*stp(t)+30*land(t,el+.12,5),turn=3*sin(t*50)*dec(t,el,4)+5*sin(wk(t)*pi/b)*(wk(t)>0),**sq(.14*land(t,el+.10,6)))
    ep=D(trunk=lambda t:8*sin(t*4)-14*ss(el+.4,el+.6,t),tail=wig(12,7),head=lambda t:5*sin(t*5)*(t>el+.5),leg=lambda t:14*sin(wk(t)*pi/b)*(wk(t)>0))
    s.put('elephant',X-30,G,E,f=lambda t:{**eph(t),'show':el-.45<t<el+.08},parts=ep,z=7,rate=30)
    s.put('elephant',X-30,G,E,f=lambda t:{**eph(t),'show':t>=el+.08},parts=ep,z=4,rate=30,name='in')
    dust(s,X,G-20,el+.05,560,8,.8,900)
    # the frog comes down again and finds his drum
    fr=T(13)
    s.put('frog',X,0,330,f=lambda t:(lambda u:D(x=wx(max(t,fr))+130,y=mix(-500,G+IN-E*.95,u*u)-50*stp(t)*(t>fr),show=t>fr-.4,**sq(.3*land(t,fr,7))))(lin(fr-.4,fr,t)),z=6,rate=30,name='rider')
    s.cam=lambda t:(1440+18*dec(t,el,4)*sin(t*66),1080-60*ss(T(5),T(7),t)+60*ss(el-.2,el,t)+22*dec(t,el,5)*sin(t*60),1.0);s.save()

@shot
def whack_gopher():
    s=Shot('whack-gopher',8.4,.8,(171,120));T=beat(120);s.bg('pumpkin-patch',quiet=False,depth=.4,scale=1.2);HX,HY=930,1760
    w1,w2,on,big=T(4),T(7),T(9),T(13);hits=(w1,w2)
    s.put('hole-crater',HX,HY,300,'mid',f=lambda t:D(s=1+.10*sum(land(t,q,7) for q in hits)+1.1*ss(big-.1,big+.1,t)),z=1,rate=30)
    def go(p,q):
        def f(t):
            u=ss(p-.12,p+.03,t);d=ss(q-.09,q-.02,t);k=u*(1-d);return D(s=max(.03,k*(1+.14*spring(t-p,3,4))),turn=6*sin(t*9),x=14*sin(t*12),show=p-.12<t<q-.02)
        return f
    for i,(p,q) in enumerate(((T(1),w1),(T(5),w2))):s.put('gopher',HX,HY+30,700,f=go(p,q),z=2,rate=30,name=f'g{i}')
    # the man with the hammer
    def hm(t):
        a=0
        for q in hits:a+=17*ss(q-.75,q-.22,t)*(1-ss(q-.13,q,t))-55*ss(q-.13,q,t)*(1-ss(q+.28,q+.75,t))
        v=max(0,t-big);return D(turn=a+9*sum(spring(t-q,3,4) for q in hits)+3*sin(t*3)*(t>on)-260*v,y=30*sum(land(t,q,6) for q in hits)+24*land(t,on,7)-3000*v+1500*v*v,x=1500*v,show=v<1.3)
    s.put('hammer-man',2280,2420,1560,(.6,1),f=hm,parts=D(head=lambda t:-9*sin((t-on)*3.2)*(t>on)),z=4,rate=30)
    # and the gopher comes up on his head
    s.put('gopher',2590,1310,430,f=lambda t:D(s=max(.03,ss(on-.12,on+.05,t)*(1+.2*spring(t-on,3,4))),turn=7*sin(t*8),x=1500*max(0,t-big),y=24*land(t,on,7)-3400*max(0,t-big)+1500*max(0,t-big)**2,show=on-.12<t<big+1),z=3,rate=30,name='hat')
    for i,q in enumerate(hits):
        dust(s,HX,HY,q,430,6,.7,700);s.put('star-burst',HX,HY-60,820,'mid',f=(lambda q:lambda t:D(s=.6+4*(t-q),turn=20,show=0<=t-q<.1))(q),z=7,rate=30,name=f'fl{i}')
        for j in range(5):leaf(s,LV[7+j],HX,HY-40,330,(lambda q,j:lambda t:(lambda u:D(x=(j-2)*620*u,y=-1500*u+2600*u*u,turn=500*u,show=0<=u<1))(t-q))(q,j),z=7)
    # his mother
    s.put('gopher',HX+260,HY+420,2150,f=lambda t:D(s=max(.03,ss(big-.12,big+.10,t)*(1+.10*spring(t-big-.05,2.4,3))),turn=2.5*sin(t*12)*(t>big+.3),x=10*sin(t*40)*(T(10)<t<big),show=t>big-.12),z=8,rate=30,name='mother')
    dust(s,HX+200,HY+260,big,900,9,.9,1300)
    s.cam=lambda t:(1440+(18*sum(dec(t,q,6) for q in hits)+30*dec(t,big,4)+7*ss(T(11),big,t)*(t<big))*sin(t*70),1080+(16*sum(dec(t,q,6) for q in hits)+26*dec(t,big,4))*sin(t*61),1.0);s.save()

@shot
def octopus_juggle():
    s=Shot('octopus-juggle',8.4,.4,(28,116));T=beat(116);b=60/116;s.bg('deep-water',quiet=False,depth=.2,scale=1.3)
    X,Y=1440,2230;H=1700;L=(700,1010);Rr=(2180,1010);ink=T(13);dv=T(5)
    body=lambda t:D(y=-24*abs(sin((t-.085)*pi/b)),turn=3*sin((t-.085)*pi/b),**sq(.03*cos((t-.085)*2*pi/b)))
    s.put('octopus-arms-spread',X,Y,H,f=lambda t:{**body(t),'show':t<ink+.10,'s':1-.12*ss(ink-.3,ink,t)},parts=D(armlu=lambda t:14*sin((t-.085)*pi/b),armru=lambda t:-14*sin((t-.085)*pi/b)) if any(p['name']=='armru' for p in rigof('octopus-arms-spread')) else D(armlu=lambda t:14*sin((t-.085)*pi/b)),z=3,rate=30)
    # each thing goes from hand to hand in two beats, high and low; it is caught on the beat
    def jug(i,h0,n0=0):
        def pos(t):
            q=(t-.085)/b+i*1.0;k=math.floor(q/2);u=q/2-k;g=k%2==0;a,c=(L,Rr) if g else (Rr,L);return mix(a[0],c[0],u),mix(a[1],c[1],u)+arc(u,860 if g else 420),k
        return pos
    def fall(t,p,t0,i):
        q=t-t0;return D(x=p[0]+(i-1.5)*120*q,y=p[1]+260*q+620*q*q,turn=90*q*(-1)**i)
    for i,(n,h) in enumerate((('teapot',330),('pumpkin',330),('lobster',300))):
        P=jug(i,(900,560,730)[i])
        s.put(n,0,0,h,'mid',f=(lambda P,i:lambda t:(lambda p:D(x=p[0],y=p[1],turn=300*t*(-1)**i,**sq(0)))(P(t)) if t<ink else fall(t,P(ink),ink,i))(P,i),z=4+i,rate=30)
    P3=jug(3,820)
    def div(t):
        p=P3(max(t,dv))
        if t<dv:u=ss(dv-2.3,dv,t);return D(x=mix(3500,p[0],u),y=mix(620,p[1],u)+30*sin(t*4),turn=-6+4*sin(t*5))
        if t<ink:return D(x=p[0],y=p[1],turn=-430*(t-dv))
        p=P3(ink);u=ss(ink+.55,s.L+.5,t);return D(x=p[0]-40*sin(t*3)*(1-u)-2600*u*u,y=p[1]+120*ss(ink,ink+.5,t)-200*u,turn=mix(-430*(ink-dv)%360-360,0,ss(ink,ink+.6,t)))
    s.put('scuba-diver',0,0,330,'mid',f=div,parts=D(legs=lambda t:9*sin(t*14)),z=8,rate=30)
    for i in range(9):s.put('photo-bubble',0,0,(60,90,45)[i%3],'mid',f=(lambda i:lambda t:(lambda q,p:D(x=p[0]+30*sin(6*q+i),y=p[1]-80-700*q,s=.5+.5*min(1,3*q),show=0<=q<1.3))(t-.4-.62*i,(div(.4+.62*i)['x'],div(.4+.62*i)['y'])))(i),z=7,rate=30)
    # he drops them all, and goes the way of his kind
    for i in range(8):
        a=i*pi/4+.3;s.put('puff-ink',X,1330,900,'mid',f=(lambda a,i:lambda t:(lambda q:D(x=820*cos(a)*(1-math.exp(-4*q)),y=620*sin(a)*(1-math.exp(-4*q))-60*q,s=(.25+1.0*(1-math.exp(-5*q)))*max(.02,1-ss(1.0,1.9,q)),turn=40*q*(-1)**i,show=0<=q<1.9))(t-ink+.05))(a,i),z=9 if i%2 else 5,rate=30,flip=bool(i%2))
    for i in range(2):s.put('puff-ink',X,1330,1000,'mid',f=(lambda i:lambda t:(lambda q:D(s=(.3+1.0*(1-math.exp(-5*q)))*max(.02,1-ss(.8,1.6,q)),turn=(90*i)+30*q,show=0<=q<1.6))(t-ink+.05))(i),z=9,rate=30,name=f'mid{i}')
    s.put('sedges',120,2330,1200,f=lambda t:D(turn=6*sin(t*1.3)),z=10);s.put('sedges',2790,2350,1000,f=lambda t:D(turn=6*sin(t*1.3+1)),z=10,flip=True)
    s.cam=lambda t:(1440,1080+14*dec(t,ink,4)*sin(t*60),1.0+.05*ss(T(6),ink,t)-.05*ss(ink,ink+.2,t));s.save()

@shot
def turtle_above():
    s=Shot('turtle-above',8.8,.2,(37,100));T=beat(100);s.bg('night-stars',quiet=False,depth=.1,scale=1.7);bgmove(s,900,560)
    f=flat('sea-turtle');K=1920/620;c=lambda P:cutpoly(f,[(x*K,y*K) for x,y in P])
    shell=c([(185,128),(262,97),(330,96),(420,122),(482,165),(537,228),(560,300),(579,335),(555,378),(500,400),(420,419),(340,411),(270,387),(205,347),(160,300),(143,245),(155,185)])
    head=c([(0,40),(80,45),(185,130),(215,160),(175,250),(125,225),(60,178),(0,115)]);fu=c([(176,140),(178,95),(200,55),(270,12),(435,0),(432,32),(300,90),(330,110),(262,140),(200,170)])
    fl=c([(55,300),(65,232),(128,226),(200,280),(200,340),(168,335),(170,492),(130,480),(55,400)]);hu=c([(520,205),(620,205),(620,300),(550,310),(500,260)]);hl=c([(425,385),(530,370),(540,490),(425,490)])
    bang=T(4);out=T(7);go=T(10)
    pull=lambda t:ss(bang+.02,bang+.16,t)      # everything goes in, at once
    sw=lambda t:(1-pull(t))*sin(t*2.6)
    p=lambda x,y:(x*K,y*K);inn=lambda dx,dy,a=0,w=1:dict(f=lambda t:dict(move=(dx*K*pull(t),dy*K*pull(t)),turn=a*sw(t)*w+0*t),rate=30)
    X,Y=1500,1500
    g=lambda t:D(x=40*sin(t*.9)-26*dec(t,bang,3)*sin(t*30)-420*ss(go,go+2.2,t)*0,y=26*sin(t*1.7)+60*land(t,bang,3,1.6)*(t>bang)+500*max(0,t-go-.1)**1.5,turn=3*sin(t*1.3)+(5*sin(t*38)*dec(t,bang,3))-14*max(0,t-go))
    pic(s,'turtle',[('shell',shell,p(360,260),5),('head',head,p(175,180),2,'shell'),('fu',fu,p(215,130),1,'shell'),('fl',fl,p(165,270),3,'shell'),('hu',hu,p(545,255),1,'shell'),('hl',hl,p(480,395),1,'shell')],x=X,y=Y,h=1500,pivot='mid',f=g,parts=D(head=inn(190,110,7),fu=inn(60,150,16),fl=inn(150,-60,16,-1),hu=inn(-130,20,12),hl=inn(-60,-120,12,-1)),z=3,rate=30)
    # the house stands on the shell until go
    def ho(t):
        v=max(0,t-go);q=g(min(t,go));return D(x=q['x']-(330*v+20*v*v),y=q['y']-90*v-60*v*ss(0,.5,v)+(-26*abs(sin(v*7)))*(v>0)-46*dec(t,out,5)*abs(sin((t-out)*16)),turn=q['turn']*.5-9*ss(go,go+.4,t)+4*sin(v*9),**sq(.12*land(t,bang+.05,6)+.08*land(t,out,6)*(t>out)+.10*ss(go-.3,go-.04,t)*(t<go)))
    HX,HY,HH=1580,1150,760;hw=HH*asp('photo-stone-house');q_=lambda t,u,v:at(HX,HY,HH,hw,ho(t),u,v)
    s.put('photo-stone-house',HX,HY,HH,f=ho,z=6,rate=30)
    # who lives there? the head comes out of the chimney, the feet out of the walls
    ch=lambda t:ss(out-.12,out+.05,t)*(1+.12*spring(t-out,2.6,3))
    def limb(nm,im,pin,h,u,v,a0,t0,z,w,amp):
        bb=im.getbbox();e=lambda t:ss(t0-.1,t0+.06,t);pic(s,nm,[('p',im,pin,0)],x=0,y=0,h=h,pivot=((pin[0]-bb[0])/(bb[2]-bb[0]),(pin[1]-bb[1])/(bb[3]-bb[1])),f=lambda t:D(x=q_(t,u,v)[0],y=q_(t,u,v)[1],s=max(.03,e(t)),turn=a0+ho(t)['turn']+amp*sin(t*w)+10*spring(t-t0,2.6,3),show=t>t0-.1),z=z,rate=30)
    limb('h2',head,p(165,180),440,.88,.05,18,out,5,3.1,6);T2=T(8);T3=T(8.5)
    limb('f2',fl,p(120,240),620,.08,.78,24,T2,5,7,16);limb('f3',hl,p(480,395),330,.62,.97,-8,T3,5,7,-16);limb('f4',hu,p(545,255),330,.95,.70,10,T3,5,7,14)
    # the stone that began it
    s.put('lunar-rocks' if 0 else 'photo-comet',0,0,420,'mid',f=lambda t:(lambda u:D(x=mix(-700,900,u),y=mix(-300,1150,u),show=0<u<1))(lin(bang-.45,bang,t)),z=7,rate=30)
    s.put('star-burst',900,1180,700,'mid',f=lambda t:D(s=.6+4*(t-bang),turn=25,show=0<=t-bang<.1),z=8,rate=30)
    for i in range(6):s.put('star-shaded',900,1180,150,'mid',f=(lambda i:lambda t:(lambda q:D(x=1000*q*cos(i*1.05),y=1000*q*sin(i*1.05),turn=400*q,s=max(.02,1-1.4*q),show=0<=q<.68))(t-bang))(i),z=8,rate=30)
    for i in range(6):billow(s,'photo-smoke-billow',.2+i*.42,q_(0,.88,0)[0]+10,q_(0,.88,0)[1]-20,200,90,-330,1.2,1.4,z=5)
    s.put('photo-moon-gibbous',520,430,360,'mid',z=-9,depth=.3)
    s.cam=lambda t:(mix(1500,1400,ss(0,3,t))+18*dec(t,bang,4)*sin(t*70)-160*ss(go,go+1.5,t),mix(1000,1120,ss(0,2,t))-130*ss(go,go+1,t),mix(1.45,1.0,ss(.1,2.2,t)));s.save()

@shot
def creek_catfish():
    s=Shot('creek-catfish',8.6,.2,(31,112));T=beat(112);b=60/112;r=random.Random(4)
    s.bg('deep-water',quiet=False,depth=.2,scale=1.3);dk=bgpic('deep-water').convert('L').point(lambda v:int(v*.42)).convert('RGBA');pic(s,'dark',[('b',dk,(dk.width/2,dk.height/2),0)],x=1440,y=1080,h=2160*1.3,pivot='mid',z=-40,depth=.2,rate=15)
    frm=T(4);snap=[T(7),T(8),T(9)];scat=T(12)
    # a shark made of small fish: points inside the outline of the real one
    m=Image.open(f'{A}shark/mask.png').convert('L');bb=mask('shark');W0,H0=bb[2]-bb[0],bb[3]-bb[1];SW=2300;k=SW/W0;pts=[]
    dx,dy=112,50
    for j in range(int(H0*k/dy)+1):
        for i in range(int(SW/dx)+1):
            x=(i+.5*(j%2))*dx+r.uniform(-9,9);y=j*dy+r.uniform(-5,5)
            if x<SW and y<H0*k and m.getpixel((min(m.width-1,int(bb[0]+x/k)),min(m.height-1,int(bb[1]+y/k))))>127 and not((x-.135*SW)**2+(y-.42*H0*k)**2<70**2):pts.append((x-SW/2,y-H0*k/2))
    CX,CY=1800,1000;n=len(pts)
    push=lambda t:sum(-240*ss(q-.1,q,t) for q in snap)*(t<99)+240*ss(snap[0]-.5,snap[0]-.15,t)
    gape=lambda t:sum(ss(q-.42,q-.12,t)*(1-ss(q-.05,q,t)) for q in snap)
    for i,(px,py) in enumerate(pts):
        a=r.uniform(-.5,.5);d=r.uniform(0,.5);ph=r.uniform(0,6)
        def f(t,px=px,py=py,a=a,d=d,ph=ph):
            u=ss(frm-1.3+d,frm-.15+d*.3,t);fx=max(0,(-px-560)/600);jw=gape(t)*fx*(210 if py>40 else -60)
            wv=26*sin(t*5-px*.0035)*max(0,(px+300)/1400)
            q=max(0,t-scat);an=math.atan2(py,px)+a;return D(x=mix(3400+px*.6,CX+px,u)+push(t)+3600*q*cos(an),y=mix(CY+py*1.6+600*a,CY+py+jw+wv,u)+3600*q*sin(an),turn=5*sin(t*4+ph)+(math.degrees(an)-180 if q>0 else 0),show=u>0 and q<.9)
        s.put('whitefish',0,0,66,'mid',f=f,z=3,rate=15,name=f'w{i}')
    s.put('photo-bubble',0,0,120,'mid',f=lambda t:(lambda u,q:D(x=CX-SW*.365+push(t)-300*q,y=mix(-300,CY-.08*H0*k,u)-900*q,s=max(.02,u)*(1+.3*spring(t-frm-.3,3,4)),show=u>0))(ss(frm-.2,frm+.3,t),max(0,t-scat)),z=5,rate=30,name='eye')
    # the catfish runs after one small fish, until the small fish has friends
    tail=snap[0]
    sm=lambda t:D(x=path([(0,900),(2.0,2300),(2.6,3300)],t)[0],y=1050+60*sin(t*5),turn=8*sin(t*5+1),show=t<2.7)
    s.put('whitefish',0,0,130,'mid',f=sm,flip=True,z=4,rate=30,name='one')
    def cat(t):
        tn=ss(snap[0]-.12,snap[0]+.06,t);kk=1-2*tn;x=path([(0,-300),(1.6,900),(2.3,1000),(tail,760),(tail+.1,740),(tail+1.0,-900)],t)[0]
        return D(x=x,y=1080+26*sin(t*4)*(t<frm)+(8*sin(t*45) if frm+.2<t<tail else 0),sx=kk if abs(kk)>.1 else .1,turn=4*sin(t*4)*(t<frm)+8*spring(t-frm,2,2.5),**{'sy':1+.10*spring(t-frm,3,3)})
    s.put('bullhead',0,0,480,'mid',f=cat,parts=D(tail=lambda t:13*sin(t*(13 if t<2 or t>tail else 4)),fin=lambda t:12*sin(t*6)),z=6,rate=30)
    # the one who scares them all
    s.put('shark',0,0,1000,'mid',f=lambda t:D(x=mix(4700,1750,1-(1-lin(scat-.35,scat+.5,t))**2.4),y=1080+20*sin(t*2.4),turn=2*sin(t*2)+4*spring(t-scat-.3,1.8,2),show=t>scat-.35),parts=D(tail=lambda t:8*sin(t*7)),z=2,rate=30)
    for x,h,fl in((130,1250,False),(2780,1050,True)):s.put('sedges',x,2330,h,f=lambda t,x=x:D(turn=6*sin(t*1.3+x)),z=8,flip=fl,depth=1.2)
    s.cam=lambda t:(1440+14*sum(dec(t,q,7) for q in snap)*sin(t*70),1080,1.0);s.save()

@shot
def dolphin_leap():
    s=Shot('dolphin-leap',9.4,.4,(47,104));T=beat(104);b=60/104;s.bg('night-lake',quiet=False,depth=.12,scale=1.25);bgmove(s,0,-120)
    K=[T(2),T(5),T(8)];xs=[1000,1900,1380];big=T(10.5);SEA=1640
    def moon(t):
        if t<K[0]:return D(x=xs[0],y=640+16*sin(t*3))
        for i in(0,1):
            if t<K[i+1]:u=lin(K[i],K[i+1],t);return D(x=mix(xs[i],xs[i+1],u),y=640+arc(u,(300,430)[i]),turn=(-1)**i*300*u,**sq(.16*land(t,K[i],8)))
        q=t-K[2]
        if t<big-.55:return D(x=xs[2],y=640-3600*q,turn=300*q,show=q<.6)
        if t<big+.12:return D(x=1440,y=mix(-700,SEA+320,lin(big-.55,big+.05,t)**1.8),turn=60*t)
        u=ss(big+1.05,big+1.6,t);return D(x=1440+30*sin(t*2.4)*u,y=SEA+620-560*u-60*spring(t-big-1.6,1.4,2),turn=9*sin(t*2.4)*u,show=t>big+1.0)
    s.put('photo-moon-full',0,0,560,'mid',f=moon,z=-2,rate=30)
    def dol(q,x,fl):
        d=1 if fl else -1        # the figure looks to the left
        def f(t):
            u=(t-q+.52)/1.04;return D(x=x+d*mix(-700,700,u),y=SEA+260+arc(clamp(u),1150),turn=d*mix(-46,52,ss(0,1,u)),show=0<=u<=1)
        return f
    for i,q in enumerate(K):
        fl=i%2==0;s.put('dolphin',0,0,560,'mid',f=dol(q,xs[i],fl),parts=D(rear=lambda t:9*sin(t*12),flipper=lambda t:10*sin(t*10)),z=-1,flip=fl,rate=30,name=f'd{i}')
        d=1 if fl else -1
        for sx_,dt in((-620,-.44),(620,.44)):splash(s,'splash-wing',xs[i]+d*sx_,SEA+110,460,q+dt,z=2,flip=(d*sx_>0),L=.7)
    for n,x,h,dt in(('splash-crown',1440,1500,.0),('splash-wing',560,1000,.07),('splash-burst',2330,1000,.07),('splash-open-crown',1440,560,1.2)):splash(s,n,x,SEA+170,h,big+dt,z=2,L=1.15 if dt<1 else .8)
    # all of it comes down again as rain; then he sits on it
    r=random.Random(3)
    for i in range(14):
        x=r.uniform(100,2800);t0=big+.5+r.uniform(0,.5);s.put('water-drop-column' if 0 else 'photo-bubble',x,-150,r.uniform(50,110),'mid',f=(lambda t0:lambda t:(lambda q:D(y=2400*q*q+500*q,sy=1.5,show=0<=q<.75))(t-t0))(t0),z=4,rate=30)
    s.put('dolphin',1440,SEA-190,640,(.45,.95),f=lambda t:(lambda m,u:D(x=m['x']-1440+ (1-u)*-900,y=m['y']-(SEA+60)+(1-u)*900+arc(u,900),turn=m.get('turn',0)*1.3-30*(1-u)+5*spring(t-T(14),2.4,3),show=t>T(12.9),**sq(.12*land(t,T(14),7))))(moon(t),lin(T(12.9),T(14),t)),parts=D(rear=lambda t:8*sin(t*8),flipper=lambda t:14*sin(t*9)),z=0,flip=False,rate=30,name='rider')
    sea(s,SEA,3,(1,5,7),104)
    s.cam=lambda t:(1440+24*dec(t,big,4)*sin(t*60),1080+24*dec(t,big,4)*sin(t*66),1.0);s.save()

@shot
def fish_spout():
    s=Shot('fish-spout',9.6,.5,(56,138));T=beat(138);b=60/138;s.bg('sky-dusk',quiet=False,depth=.2,scale=1.25);SEA=1560
    up=T(5);off=T(10);rain=[T(k) for k in(11,12,13,14)];home=T(16);big=T(18)
    sx_=lambda t:path([(0,4000),(up,1500),(off,1380),(off+1.1,-1600)],t)[0]
    s.put('waterspout',0,SEA+420,2450,(.55,1),f=lambda t:D(x=sx_(t),turn=5*sin(t*5),sx=(1+.12*sin(t*13)),sy=1+.05*sin(t*9),show=sx_(t)>-1500),z=2,rate=30)
    w=900
    BX=1440
    def boat(t):
        if t<up:n=ss(1.0,up,t);return D(x=BX+26*n*sin(t*23),y=SEA+150-14*sin(t*5),turn=3*sin(t*5)+4*n*sin(t*19))
        if t<home:
            q=t-up;a=q*7;return D(x=sx_(min(t,off))+430*sin(a)*min(1,q*2),y=SEA+150-1500*ss(up,up+1.3,t)-1300*ss(off-.35,off,t),turn=300*q,show=t<off+.05 or t>home-.35) if t<home-.35 else D(x=BX,y=mix(-900,SEA+150,lin(home-.35,home,t)**1.7),turn=0)
        k=ss(big,big+.5,t);return D(x=BX,y=SEA+150-14*sin(t*5)+90*land(t,home,5,2)+520*k,turn=6*spring(t-home,2,2.4)-9*k,**sq(.18*land(t,home,7)))
    s.put('dory-boat',0,0,400,(.5,.8),f=boat,parts=D(head=lambda t:-9*ss(.8,1.1,t)*(t<up)+7*sin(t*4)-10*(home+.3<t<big)),z=4,rate=30)
    # up go the fish, round and round
    N=('trout','smelt','perch','shad','mackerel','tarpon');N=[n for n in N if os.path.exists(f'{A}{n}/mask.png')]
    for i in range(9):
        t0=up-1.0+.24*i
        def f(t,t0=t0,i=i):
            q=t-t0;a=q*6.5+i;return D(x=sx_(t)+(330+30*(i%4))*sin(a),y=SEA+100-900*q,turn=60*sin(a),sx=(1 if cos(a)>0 else -1)*max(.15,abs(cos(a))),show=0<=q<2.3)
        s.put(N[i%len(N)],0,0,150+20*(i%3),'mid',f=f,z=3 if i%2 else 1,rate=30,name=f'fi{i}')
    # quiet. then what went up comes down, one on each beat
    for i,q in enumerate(rain):
        x=(520,2380,900,2050)[i];s.put(N[(i+1)%len(N)],x,SEA+60,230,'mid',f=(lambda q:lambda t:(lambda u:D(y=mix(-2100,0,u*u),turn=-70+20*sin(t*20),show=0<u<1))(lin(q-.45,q,t)))(q),z=3,rate=30,name=f'ra{i}');splash(s,'splash-crown',x,SEA+170,430,q,z=5,L=.6)
    splash(s,'splash-wing',900,SEA+190,560,home,z=5,flip=False);splash(s,'splash-wing',1980,SEA+190,560,home,z=5,flip=True)
    s.put('sperm-whale',BX,SEA+60,900,(.5,.75),f=lambda t:(lambda u:D(y=mix(-2600,0,u*u)+430*ss(big+.05,big+.6,t),turn=-5+4*spring(t-big,2,3),show=u>0,**sq(.14*land(t,big,6))))(lin(big-.4,big,t)),parts=D(tail=lambda t:14*sin(t*9)),z=5,rate=30)
    for n,x,h in(('splash-crown',1440,950),('splash-wing',420,900),('splash-burst',2500,900)):splash(s,n,x,SEA+260,h,big+.02,z=6)
    sea(s,SEA,3,(0,7,9),138)
    for i,(x,y,h) in enumerate(((300,60,800),(1300,-20,760),(2300,50,820))):s.put('photo-cloud-big',x,y,h,'mid',f=lambda t,i=i:D(turn=180,x=60*sin(t*.6+i)),z=8,rate=30,flip=i>0,name=f'cl{i}')
    s.cam=lambda t:(1440+24*dec(t,big,4)*sin(t*66)+8*dec(t,home,5)*sin(t*66),1080+(26*dec(t,big,4)+16*dec(t,home,5))*sin(t*61),1.0);s.save()

@shot
def sky_wheel():
    s=Shot('sky-wheel',7.8,.5,(58,100));T=beat(100);b=.6;CX,CY=1440,1000
    k1,k2,k3,fly=T(2),T(4.5),T(7),T(9)
    # the wheel turns the whole world
    A_=lambda t:path([(k1-.12,0),(k1+.35,-13),(k2-.1,-13),(k2+.4,15),(k3-.1,15),(k3+.45,-24),(fly-.1,-24),(fly+.7,0)],t)[0]+2.2*spring(t-k1-.35,1.6,2)-2.2*spring(t-k2-.4,1.6,2)+3*spring(t-k3-.45,1.6,2)-4*spring(t-fly-.6,1.4,1.6)
    def rot(X,Y,g=lambda t:{}):
        def f(t):
            q=dict(g(t));a=math.radians(A_(t));dx,dy=X+q.get('x',0)-CX,Y+q.get('y',0)-CY;q.update(x=CX+dx*cos(a)-dy*sin(a)-X,y=CY+dx*sin(a)+dy*cos(a)-Y,turn=q.get('turn',0)+A_(t));return q
        return f
    s.bg('sky-cloud',quiet=False,depth=1,scale=1.85);m=s.cast[-1];q=list(m['_']);q[1]=700;q[4]=rot(1440,700);q[8]=30;m['_']=tuple(q)
    SEA=1130
    for i,(n,y,z) in enumerate((('photo-sea-waves',SEA,1),('photo-sea-gale',SEA+260,3),('photo-sea-gale',SEA+900,4),('photo-sea-waves',SEA+1500,5))):
        w=6400;h=w/asp(n);s.put(n,1440,y+h/2,h,'mid',f=rot(1440,y+h/2,lambda t,i=i:D(x=60*sin(t*1.7+i),y=10*sin(t*3+i))),z=z,rate=30,name=f'sea{i}')
    # the ship slides to the low side, and the third time over the edge
    sl=lambda t:path([(k1+.05,0),(k1+1.2,-560),(k2+.1,-560),(k2+1.35,640),(k3+.1,640),(k3+1.35,-2900)],t)[0]
    s.put('steamship',1440,SEA+130,700,f=rot(1440,SEA+130,lambda t:D(x=sl(t),y=10*sin(t*3),turn=3*sin(t*3)+6*spring(t-k1-1.2,2,3)-6*spring(t-k2-1.35,2,3),show=t<k3+1.3)),z=2,rate=30)
    for i in range(10):
        t0=.1+.42*i;billow(s,'photo-smoke-billow',t0,1400+sl(t0),SEA-620,260,150,-330,1.2,1.5,z=0) if t0<k3 else None
    wt=lambda t:2.0*A_(t)
    def wh(t):
        v=max(0,t-fly);return D(turn=wt(min(t,fly))-560*v,y=-1500*v+2100*v*v,x=900*v,show=v<1.5)
    s.put('ships-wheel',1440,2010,1500,'mid',f=wh,z=7,rate=30)
    # the hand holds one spoke; at the end it holds only the spoke
    def hd(t):
        a=math.radians(wt(min(t,fly)));v=max(0,t-fly);return D(x=620*sin(a)*(1-ss(fly,fly+.5,t)),y=-620*cos(a)+490+40*spring(t-fly,2.4,2.4)-120*ss(fly,fly+.3,t),turn=math.degrees(a)*.6*(1-ss(fly,fly+.5,t))+5*sin(t*14)*ss(fly+.7,fly+.9,t))
    s.put('hand-grip-up',1440,2900,1560,(.5,1),f=hd,z=8,rate=30)
    # the ship comes back, from the wrong side
    bk=T(10.5)
    s.put('steamship',1440,SEA+130,700,f=lambda t:(lambda u:D(x=mix(2600,360,1-(1-u)**2),y=arc(u,500)*(u<1)+10*sin(t*3),turn=mix(26,0,ss(.2,1,u))+5*spring(t-bk-.05,2,2.4),show=u>0,**sq(.12*land(t,bk,6))))(lin(bk-.7,bk,t)),z=2,rate=30,name='again')
    splash(s,'splash-wing',1230,SEA+190,430,bk,z=3);splash(s,'splash-wing',2360,SEA+190,430,bk,z=3,flip=True)
    s.cam=lambda t:(1440+12*dec(t,fly,4)*sin(t*66),1080+12*dec(t,fly,4)*sin(t*60),1.0);s.save()

@shot
def beetle_march():
    s=Shot('beetle-march',8.6,.3,(69,120));T=beat(120);b=.5;s.bg('moss',quiet=False,depth=1,scale=1.15)
    st=lambda t:(lambda n:math.floor(n)+ss(0,.55,n-math.floor(n)))(max(0,(t-.085)/b));bang=T(6);lift=T(9);X,Y=1440,1150
    adv=lambda t:-215*min(st(t),6)
    sway=lambda t,i:(7*sin((t-.085)*2*pi*1+i*pi)) if t<bang else 0
    legs=lambda i:{f'leg_{k}':(lambda k:lambda t:(16*sin((t-.085)*2*pi*2+k*2.1+i) if t<bang or t>lift else 0))(k) for k in range(2,7)}
    up=lambda t:st(t)-st(lift)                 # steps of the boots, when the beetles have them
    bx=lambda t:0;by=lambda t:(-190*max(0,up(t)-1) if t>lift+b else 0)
    n=0
    for c in(-1,0,1):
        for r_ in range(4):
            x=X+c*500;y=Y+60+r_*500-600+215*6;i=n;n+=1
            def f(t,x=x,y=y,i=i,c=c,r_=r_):
                e=lin(bang,bang+.05,t);return D(y=adv(t)+by(t),turn=sway(t,i)+(9*sin(t*30+i) if bang<t<bang+.35 else 0),**sq(-.10*land(t,bang,6)*(t>bang)*0,1))
            s.put('beetle',x,y,460,'mid',f=f,parts={k:v for k,v in legs(i).items() if k in [p['name'] for p in rigof('beetle')]},z=2,rate=30,name=f'be{i}')
    # out of the sky: a pair of boots
    def bt(t):
        u=lin(bang-.4,bang,t);q=t-lift;k=up(t) if q>0 else 0;f=k-math.floor(k)
        return D(s=mix(2.6,1,u*u),x=mix(500,0,u),y=mix(-2600,0,u*u)+by(t)-60*ss(lift,lift+.2,t)-60*sin(pi*f)*(q>0),turn=mix(-20,0,u)+(3*sin(t*50)*ss(lift-.8,lift-.1,t)*(t<lift))+7*sin(pi*f)*(-1)**math.floor(k)*(q>0),show=u>0,**sq(.16*land(t,bang,7)))
    s.put('giant-hand',X-60,Y,2750,(.42,.40),f=lambda t:{**bt(t),'turn':180+bt(t).get('turn',0)},z=5,rate=30)
    dust(s,X,Y+760,bang,700,6,.8,1100)
    for i in range(8):
        a=i*pi/4+.2;s.put('photo-smoke-low',X,Y+500,260,'mid',f=(lambda a:lambda t:(lambda q:D(x=1300*cos(a)*q**.6,y=900*sin(a)*q**.6,s=.4+1.1*q,turn=math.degrees(a),show=0<=q<.6))(t-bang))(a),z=6,rate=30)
    # one late beetle runs after them
    late=T(13)
    s.put('beetle',X+760,2500,460,'mid',f=lambda t:D(y=-1250*max(0,t-late)+(0 if t>late else 300),turn=10*sin(t*26),show=t>late-.05),parts={k:v for k,v in {f'leg_{k}':wig(18,34,k) for k in range(2,7)}.items() if k in [p['name'] for p in rigof('beetle')]},z=4,rate=30,name='late')
    s.cam=lambda t:(1440+26*dec(t,bang,5)*sin(t*70),1080+26*dec(t,bang,5)*sin(t*61),1.0);s.save()

@shot
def skull_wren():
    s=Shot('skull-wren',8.4,.55,(72,108));T=beat(108);b=60/108;s.bg('sand-surf',quiet=False,depth=.5,scale=1.15);G=2080
    P=[T(2),T(4),T(6)];head=T(8);see=T(10);fly=T(12);SX,SH=2060,1380;TX,TY=1385,1440;RH=690;rw=RH*asp('robin')
    pulls=lambda t:sum(ss(q,q+.16,t) for q in P)
    br=lambda t:sum(ss(q-.4,q-.08,t)*(1-ss(q-.08,q+.02,t)) for q in P)
    back=lambda t:ss(fly+.02,fly+.18,t)
    s.put('skull',SX,G,SH,f=lambda t:D(turn=-3.6*sum(spring(t-q,2.4,3) for q in P)+5*spring(t-fly-.15,2.4,3)-3*br(t),x=-18*sum(spring(t-q,3,4) for q in P)),z=5,rate=30)
    # something long and thin sticks out of the nose
    tx=lambda t:-205*pulls(t)-22*br(t)+1100*back(t)
    s.put('black-snake-wavy',TX,TY,800,(.985,.99),flip=True,f=lambda t:D(x=tx(t),turn=30-3*pulls(t)+2.5*sin(t*8)*(t<head)+7*sum(spring(t-q,3,4) for q in P),show=t<fly+.3),z=3,rate=30)
    # the robin takes it for a worm
    X0=TX-(.97-.6)*rw+10;h0=T(1)
    def rb(t):
        if t<h0:u=lin(-.35,h0,t);return D(x=-1100*(1-u),y=arc((u*2)%1,190))
        v=max(0,t-fly);return D(x=tx(min(t,fly))-20*br(t)-1500*v*(1+v),y=-70*sum(sin(pi*lin(q,q+.2,t)) for q in P)-1900*v,turn=-12*br(t)+5*sum(spring(t-q,3,4) for q in P)-14*ss(see,see+.12,t)*(t<fly)+8*sin(v*30)*(v>0),sy=1+.16*spring(t-see,3,3)-.06*br(t),sx=1-.10*spring(t-see,3,3)+.05*br(t))
    s.put('robin',X0,G+60,RH,(.6,1),f=rb,parts=D(tail=lambda t:10*sin(t*7)+14*br(t)-16*dec(t,see,3),head=lambda t:5*sin(t*30)*br(t)-16*ss(see,see+.12,t)*(t<fly)),z=6,rate=30)
    # the other end comes up to see who it is
    s.put('black-snake-wavy',1560,600,900,(.05,.2),f=lambda t:(lambda u,v:D(y=900*(1-u)-50*spring(t-head,1.8,2.6)+70*ss(see-.45,see,t)+190*v,x=230*(1-u)-190*ss(see-.45,see,t)-330*v,turn=40+7*sin(t*2.2)*u-10*ss(see-.45,see,t)-6*v+9*sin(t*14)*(t>fly+.8),show=u>0))(ss(head-.3,head+.05,t),ss(fly+.02,fly+.2,t)*(1-ss(fly+.4,fly+.8,t))),z=4,rate=30,name='face')
    for i in range(7):s.put('feather',560,G-420,300,'mid',f=(lambda i:lambda t:(lambda q:D(x=(i-2)*210*q**.6+60*sin(4*q+i),y=-560*q+560*q*q,turn=200*q*(-1)**i+i*50,show=0<=q<2))(t-fly-.03*i))(i),z=7,rate=30)
    s.cam=lambda t:(1440+10*sum(dec(t,q,7) for q in P)*sin(t*66),1080,1.0);s.save()

def cityline(s):
    """The city at dusk in two layers: the sky, and the skyline in front of what comes up."""
    lift=lambda im:im.convert('L').point(lambda v:int(min(255,34+232*(v/255)**.62))).convert('RGBA');c=lift(bgpic('city-dusk'));w,h=c.size;k=w/800
    pic(s,'back',[('b',c,(w/2,h/2),0)],x=1440,y=1080,h=2160*1.15,pivot='mid',z=-49,depth=.5,rate=15)
    sky=[(0,0),(0,232),(80,245),(84,198),(108,196),(110,124),(148,124),(149,222),(188,220),(189,262),(225,234),(250,232),(249,118),(258,95),(272,95),(288,120),(289,270),(308,268),(308,134),(335,134),(336,296),(344,296),(344,200),(372,200),(400,215),(430,200),(456,200),(456,262),(472,262),(474,195),(498,193),(503,206),(522,206),(522,139),(565,139),(566,186),(600,195),(604,108),(618,90),(629,72),(641,90),(656,108),(658,252),(685,238),(720,228),(755,236),(788,236),(789,210),(800,209),(800,0)]
    fr=c.convert('L').point(lambda v:int(255*clamp((v/255-.30)*1.75))).convert('RGBA');return cutpoly(fr,[(x*k,y*k) for x,y in sky],True),w,h
@shot
def city_octopus():
    s=Shot('city-octopus',8.6,.5,(29,100));T=beat(100);s.bg('city-dusk',quiet=False,depth=.5,scale=1.15);front,w,h=cityline(s)
    R_=[T(1),T(2),T(3)];gr=T(5);sq1,sq2=T(6),T(7);go=T(8);hit=T(12.5)
    pic(s,'skyline',[('city',front,(w/2,h),0)],x=1440,y=1080+(h/2)*1.15*(2880/w),h=(front.getbbox()[3]-front.getbbox()[1])*1.15*2880/w,pivot='foot',f=lambda t:dict(sy=1-.05*sum(land(t,q,6) for q in R_)),z=4,depth=.5,rate=30)
    Y=lambda t:path([(0,1300),(R_[0]-.25,1300),(R_[0],820),(R_[1]-.25,820),(R_[1],560),(R_[2]-.25,560),(R_[2],230)],t)[0]
    ot=lambda t:D(y=Y(t)+40*sum(spring(t-q,2,3) for q in R_)+16*sin(t*2),turn=3*sin(t*1.7)+5*spring(t-gr,2,3)+(7*sin(t*20) if hit<t else 0)*dec(t,hit,1.5),**sq(.06*(land(t,sq1,6)+land(t,sq2,6))+.10*land(t,hit,5)*(t>hit)))
    s.put('octopus',1500,1500,1750,f=lambda t:ot(t),parts={f'arm_{i}':(lambda i:lambda t:9*sin(t*2.6+i*1.1)+(8*(land(t,sq1,6)+land(t,sq2,6))*(-1)**i))(i) for i in range(1,9)},z=1,depth=.6,rate=30)
    # the ship of the air is pressed like a toy, and flies like a balloon with no knot
    fl=[(go,1500,780),(go+.35,2350,240),(go+.75,2500,900),(go+1.15,1300,330),(go+1.55,420,700),(go+1.95,900,1150),(go+2.35,2300,620),(go+2.8,3500,300)]
    def ship(t):
        if t<gr:u=ss(0,gr,t);return D(x=mix(-1300,1500,u),y=740+26*sin(t*2)+40*u,turn=-2+2*sin(t*2))
        if t<go:p=land(t,sq1,5)+land(t,sq2,5);return D(x=1500+14*sin(t*30)*ss(sq2,go,t),y=780+20*sin(t*3),turn=3*sin(t*17)*ss(gr,go,t),sx=1-.20*p-.20*ss(go-.35,go-.03,t),sy=1+.30*p-.35*ss(go-.35,go-.03,t))
        if t<go+2.8:p=path(fl,t);p2=path(fl,t+.03);a=math.degrees(math.atan2(p2[2-1]-p[1],p2[0]-p[0]));s_=1-.22*(t-go)/2.8;return D(x=p[0],y=p[1],turn=a+8*sin(t*40),s=s_,sy=1-.3*(t-go)/2.8)
        u=lin(go+2.85,hit,t);q=max(0,t-hit);return D(x=mix(3500,1690,u)+500*q,y=mix(300,560,u)-560*q+1900*q*q,turn=180+90*q*4,s=.78,sy=.7,show=t>go+2.85)
    s.put('dirigible',0,0,420,'mid',f=ship,z=5,rate=30)
    for i in range(14):
        t0=go+.03+.18*i;p=path(fl,t0);p0=path(fl,max(go,t0-.12));billow(s,'photo-smoke-billow',t0,p0[0],p0[1],250,-.25*(p[0]-p0[0]),60,.8,1.2,z=5,spin=60)
    # two arms in front hold it
    ap=next(p for p in rigof('octopus') if p['name']=='arm_3');ai=Image.open(f"{A}octopus/{ap['file']}").convert('RGBA')
    hold=lambda t:ss(gr-.45,gr,t)*(1-ss(go,go+.25,t));ps=lambda t:land(t,sq1,5)+land(t,sq2,5)+ss(go-.35,go-.03,t)
    for j,(x,fl_) in enumerate(((1060,True),(1960,False))):
        d=-1 if fl_ else 1;s.put('octopus-curling' if 0 else 'octopus-round',x,1500,1,'mid',f=lambda t:D(show=False)) if 0 else None
        bb=ai.getbbox();pic(s,f'hold{j}',[('a',ai,(115,205),0)],x=x,y=1500,h=1500,pivot='mid',f=(lambda d:lambda t:D(x=d*(200+700*(1-hold(t))-70*ps(t)),y=1100*(1-hold(t))+16*sin(t*3),turn=d*(40*(1-hold(t))+5*sin(t*3)),show=hold(t)>.02))(d),flip=fl_,z=6,rate=30)
    s.put('star-burst',1720,560,620,'mid',f=lambda t:D(s=.6+4*(t-hit),turn=20,show=0<=t-hit<.1),z=7,rate=30)
    for i in range(6):s.put('star-shaded',1600,620,150,'mid',f=(lambda i:lambda t:(lambda q:D(x=900*q*cos(-.3-i*.5),y=900*q*sin(-.3-i*.5)+500*q*q,turn=400*q,show=0<=q<1))(t-hit))(i),z=6,rate=30)
    s.cam=lambda t:(1440+(12*sum(dec(t,q,6) for q in R_)+16*dec(t,hit,5))*sin(t*70),1080+(14*sum(dec(t,q,6) for q in R_)+12*dec(t,hit,5))*sin(t*61),1.0+.08*ss(T(4),go,t)-.08*ss(go,go+.3,t));s.save()

@shot
def trombone_moon():
    s=Shot('trombone-moon',8.8,.14,(66,100));T=beat(100);b=.6;s.bg('night-stars',quiet=False,depth=.15,scale=1.2)
    f=flat('trombone-man');cut=[(492,185),(960,185),(960,300),(492,300)];sl=cutpoly(f,cut);bd=cutpoly(f,cut,True);bb=f.getbbox();k=1150/(bb[3]-bb[1]);bw=1150*(bb[2]-bb[0])/(bb[3]-bb[1])
    H_=[(T(1),130),(T(2.5),330),(T(4),640)];last=T(6);dn=T(7.5);hd=T(9.5);E=1080
    ext=lambda t:sum(d*(ss(a-.1,a,t)-ss(a+.45,a+.75,t)) for a,d in H_)+E*(ss(last-.1,last,t)-ss(hd+.1,hd+.5,t))+90*sum(sin(pi*lin(q-.08,q+.3,t)) for q in(T(11),T(12),T(13)))
    sag=lambda t:ss(hd+.12,hd+.4,t)*(1-ss(T(10.6),T(11)-.04,t))
    fm=lambda t:dict(turn=-17-3*ext(t)/1300+5*spring(t-hd,2.2,3)+17*sag(t)+3*sin(t*34)*sag(t)*ss(T(10.1),T(10.4),t)-7*ss(T(12.6),T(13)-.05,t),y=-14*abs(sin((t-.085)*pi/b))-16*ext(t)/1300,sy=1+.03*sin(pi*(t-.085)/b)-.16*land(t,hd,6)*(t>hd))
    mv=lambda r:dict(f=lambda t:dict(move=(ext(t)/k*r,ext(t)/k*r*.095)),rate=30)
    pic(s,'man',[('body',bd,(200,480),4),('tube',sl,(492,240),0,'body'),('slide',sl,(492,240),1,'body'),('mid',sl,(492,240),2,'body'),('near',sl,(492,240),3,'body')],x=560,y=2200,h=1150,pivot=(.18,1),f=fm,parts=dict(tube=lambda t:0,slide=mv(1),mid=mv(.66),near=mv(.33)),z=5,rate=30)
    pt=lambda t,px,py:at(560,2200,1150,bw,fm(t),(px-bb[0])/bw*(1150/k/ (bb[3]-bb[1]))*k if 0 else (px-bb[0])/(bb[2]-bb[0]),(py-bb[1])/(bb[3]-bb[1]),(.18,1))
    RR=290;M0=(2370,560)
    hdp=lambda t:(lambda p:(p[0],p[1]-RR+26))(pt(t,(bb[0]+.20*(bb[2]-bb[0])),bb[1]))
    def mo(t):
        if t<last:return D(x=M0[0],y=M0[1]+14*sin(t*1.7),turn=4*sin(t)) if t<last-.0 else 0
        on_=lambda px:(lambda p:(p[0]-RR*.29,p[1]-RR*.93))(pt(t,px,222+.095*(px-492)))
        if t<dn:
            u=lin(last,dn,t);e=on_(930+E/k*.93);return D(x=mix(M0[0]+90*sin(pi*u),e[0],ss(.2,1,u)),y=mix(M0[1],e[1],u*u)-190*sin(pi*u),turn=160*u)
        if t<hd:
            u=lin(dn,hd,t);v=u*u*.75+.25*u;px=mix(930+E/k*.93,455,v);e=on_(px);h=hdp(t);w_=ss(.86,1,u);return D(x=mix(e[0],h[0],w_),y=mix(e[1],h[1],w_)-60*sin(pi*w_),turn=160-760*v)
        q=t-hd;h=hdp(t);jump=sum(sin(pi*lin(a,a+.42,t))*(190,330,0)[i] for i,a in enumerate((T(11),T(12),T(13))))+900*sin(pi*lin(T(13),T(13)+.72,t));return D(x=h[0],y=h[1]-240*abs(sin(5.2*q))*math.exp(-2.6*q)*(q<1.3)-jump,turn=-600+6*sin(t*3)+100*(1-math.exp(-3*q)),**sq(.18*land(t,hd,7)))
    s.put('photo-moon-full',0,0,2*RR,'mid',f=mo,z=6,rate=30)
    s.put('star-burst',2090,790,520,'mid',f=lambda t:D(s=.5+4*(t-last),turn=20,show=0<=t-last<.1),z=7,rate=30)
    for i in range(8):s.put('star-shaded',2100,760,130,'mid',f=(lambda i:lambda t:(lambda u:dict(x=900*cos(i*.78)*u,y=900*sin(i*.78)*u+500*u*u,turn=300*u,s=1-.4*u,show=t>last and u<1.2))(max(0,t-last)))(i),z=4,rate=30)
    for j,a in enumerate([q for q,_ in H_]+[last,T(11),T(12),T(13)]):
        for i in range(2):s.put(('music-scrap','music-scrap-two')[i%2],1420,1230,230,'mid',f=(lambda a,i:lambda t:(lambda u:dict(x=(60+190*i)*u,y=-620*u+40*sin(6*u+i),turn=-20+20*i+15*sin(5*u),s=min(1,.1+3*u)*(1-ss(1.0,1.4,u))+.01,show=0<=t-a<1.4))(max(0,t-a)))(a+.08*i,i),z=3,rate=30)
    for i in range(5):s.put('star-shaded',0,0,150,'mid',f=(lambda i:lambda t:(lambda h:D(x=h[0]+330*cos(t*5+i*1.257),y=h[1]+RR-10+70*sin(t*5+i*1.257),turn=200*t,s=max(.02,ss(hd,hd+.15,t)*(1-ss(T(10.8),T(11),t))),show=hd<t<T(11)))(hdp(t)))(i),z=7,rate=30,name=f'daze{i}')
    s.cam=lambda t:(1440+12*dec(t,hd,5)*sin(t*66),1080+12*dec(t,hd,5)*sin(t*60),1.0);s.save()

@shot
def gramophone_gulp():
    s=Shot('gramophone-gulp',8.6,.6,(33,112));T=beat(112);b=60/112;s.bg('hay-field',quiet=False,depth=.4,scale=1.2);G=2030
    song=[T(k) for k in(1,2,3,4,5)];lean=T(5.5);gulp=T(7);chew=[T(8.5),T(9),T(9.5)];pop=T(12)
    bump=lambda t:sum(land(t,q,8,3) for q in song)
    def gm(t):
        l=ss(lean,lean+.4,t)*(1-ss(gulp-.18,gulp,t));g=ss(gulp-.18,gulp,t)*(1-ss(gulp+.28,gulp+.7,t));c=sum(land(t,q,5,3) for q in chew)
        return D(x=170*l-820*g,y=150*g-30*abs(sin((t-.085)*pi/b))*(t<lean),turn=5*l-13*g+4*spring(t-gulp-.7,2,3)-9*ss(pop-.5,pop-.1,t)*(1-ss(pop-.1,pop,t))*-1+4*spring(t-pop,2.6,3),sx=1-.05*bump(t)+.24*c+.05*l-.12*ss(pop-.5,pop-.1,t)*(1-ss(pop-.1,pop,t)),sy=1+.05*bump(t)-.28*c+.10*ss(pop-.5,pop-.1,t)*(1-ss(pop-.1,pop,t))-.10*land(t,pop,6)*(t>pop))
    gh=1500;gw=gh*asp('gramophone')
    s.put('gramophone',1930,G,gh,f=gm,parts=D(horn=lambda t:3*bump(t)+9*sum(land(t,q,6,2.5) for q in chew)+(2.5*sin(t*30) if t>pop else 0)),z=5,rate=30)
    s.put('basset-hound',560,G+10,820,f=lambda t:D(x=26*ss(T(3),T(3)+.4,t)-90*ss(lean+.1,lean+.5,t),sy=1-.05*ss(lean+.1,lean+.5,t),turn=-3*ss(lean+.1,lean+.5,t),show=t<gulp+.02),parts=D(head=lambda t:9*sin((t-.085)*pi/b)*(t<lean)-11*ss(lean+.1,lean+.4,t),tail=lambda t:12*sin(t*12)*(t<lean)),z=3,rate=30)
    dust(s,560,G-20,gulp,420,6,.7,600)
    # what is left of him: the voice
    mouth=lambda t:at(1930,G,gh,gw,gm(t),.30,.43)
    s.put('basset-hound',0,0,620,(.62,.62),flip=True,f=lambda t:(lambda e,p:D(x=p[0]-60*e,y=p[1]+40,s=max(.03,e*(1+.14*spring(t-pop,3,3.5))),turn=16*abs(sin((t-pop)*pi/b)),show=t>pop-.1))(ss(pop-.1,pop+.05,t),mouth(t)),parts=D(head=lambda t:-12*abs(sin((t-pop)*pi/b)),tail=wig(14,14)),z=6,rate=30,name='voice')
    for j,a in enumerate(song+[pop,pop+b,pop+2*b,pop+3*b]):
        for i in range(2):s.put(('music-scrap','music-scrap-two','music-strip')[(i+j)%3],1150,1050,250 if j<5 else 330,'mid',f=(lambda a,i:lambda t:(lambda u:D(x=-(700+260*i)*u,y=-(360+330*i)*u+50*sin(6*u+i),turn=-20+30*i+20*sin(5*u),s=min(1,.1+3*u)*(1-ss(.9,1.3,u))+.01,show=0<=t-a<1.3))(max(0,t-a)))(a+.07*i,i),z=7,rate=30)
    s.cam=lambda t:(1440+20*dec(t,gulp,5)*sin(t*66),1080+18*dec(t,gulp,5)*sin(t*60),1.0+.06*ss(lean,gulp-.1,t)-.06*ss(gulp,gulp+.4,t));s.save()

@shot
def book_whale():
    s=Shot('book-whale',8.8,.6,(39,96));T=beat(96);b=60/96;s.bg('parlor',quiet=False,depth=.4,scale=1.25);G=2070
    F1,F2=T(1),T(3);wh=T(5);gone=T(9);drop=T(10.5)
    X=1900;H=1560;w=H*asp('armchair-reader')
    shk=lambda t:ss(T(3.8),wh-.05,t)*(t<wh)
    rd=lambda t:D(turn=1.5*sin(t*2)+3*sin(t*45)*shk(t)+5*spring(t-wh,2.2,3),sy=1+.02*sin(t*5)-.07*land(t,wh,6)*(t>wh),show=t<gone)
    s.put('armchair-reader',X,G,H,f=rd,z=3,rate=30)
    bk=lambda t:at(X,G,H,w,rd(t),.60,.24)
    for i,(q,n) in enumerate(((F1,'trout'),(F2,'flying-fish'))):
        s.put(n,0,0,190+60*i,'mid',f=(lambda q,i:lambda t:(lambda u:D(x=bk(q)[0]-1250*u,y=bk(q)[1]+arc(clamp(u,0,1.3),620)+900*u*u,turn=50-110*u,s=.3+.8*min(1,2*u),show=0<=u<1.25))((t-q)/.8))(q,i),z=2,rate=30)
        splash(s,'splash-open-crown',bk(q)[0],bk(q)[1]+70,330,q-.03,z=4,L=.6)
        s.put(n,bk(q)[0]-1250,G+40,190+60*i,'mid',f=(lambda q,i:lambda t:(lambda u:D(x=-190*u*(1 if u<9 else 1),y=-120*abs(sin(u*9))*math.exp(-.5*u),turn=16*sin(u*18),show=0<=u and t<gone+1))(t-q-1.0))(q,i),z=6,rate=30,name=f'floor{i}')
    # the big one: out of the page, over the room, and out of the frame
    def wa(t):
        q=t-wh;u=lin(0,1.35,q);return D(x=mix(bk(wh)[0],-1700,u),y=mix(bk(wh)[1]+40,1250,u)+arc(u,620),s=.10+.95*ss(0,.55,u),turn=mix(42,-26,ss(0,1,u)),show=0<=q<1.4)
    s.put('sperm-whale',0,0,1250,'mid',f=wa,parts=D(tail=lambda t:12*sin(t*10),fin=wig(14,9)),z=7,rate=30)
    p=bk(wh)
    for n,dx,h in(('splash-crown',0,900),('splash-wing',-380,600),('splash-burst',330,600)):splash(s,n,p[0]+dx,p[1]+170,h,wh,z=6)
    # it turns round out there, comes back, and takes the reader
    def wb(t):
        u=lin(gone-.75,gone+.75,t);return D(x=mix(-2300,5200,u),y=1330-90*sin(pi*u*2),turn=-4+8*u+4*spring(t-gone,2.4,3),show=0<u<1,**sq(.08*land(t,gone,7)))
    s.put('sperm-whale',0,0,1500,'mid',flip=True,f=wb,parts=D(tail=lambda t:14*sin(t*13),jaw=lambda t:-26*ss(gone-.7,gone-.3,t)*(1-ss(gone-.06,gone+.04,t))),z=8,rate=30,name='back')
    # the book falls down; it has one drop of sea left
    s.put('open-book',X-60,G+60,560,f=lambda t:(lambda u,q:D(y=mix(-2300,0,u*u)-70*abs(sin(q*9))*math.exp(-4*q)*(q>0),turn=mix(-70,0,u)+4*spring(q,3,4),show=u>0,sy=(.62)*(1-.2*land(t,drop,7))))(lin(drop-.45,drop,t),max(0,t-drop)),z=5,rate=30)
    dust(s,X-60,G+20,drop,300,6,.6,500)
    sp=T(12)
    splash(s,'splash-column',X-60,G-120,760,sp,z=6,L=1.3)
    s.put('sperm-whale',X-60,G-150,330,(.6,.5),f=lambda t:(lambda q:D(y=-330*sin(pi*clamp(q/1.1)),turn=mix(38,-34,clamp(q/1.1)),show=0<q<1.1))(t-sp-.12),parts=D(tail=wig(14,12)),z=5,rate=30,name='small')
    s.put('open-book',X-60,G+60,1,f=lambda t:D(show=False)) if 0 else None
    s.cam=lambda t:(1440+(20*dec(t,wh,4)+18*dec(t,gone,5))*sin(t*66),1080+(20*dec(t,wh,4)+18*dec(t,gone,5)+8*dec(t,drop,6))*sin(t*60),1.0+.08*ss(T(3),wh,t)-.08*ss(wh,wh+.25,t));s.save()

@shot
def conductor_storm():
    s=Shot('conductor-storm',8.8,.5,(41,116));T=beat(116);b=60/116;s.bg('field-storm',quiet=False,depth=.3,scale=1.2);G=2040;X=1440
    stop=T(12);late=T(15)
    # poses change on the beat
    PS=[(0,'conductor-high'),(1,'conductor-point'),(3,'conductor-reach'),(5,'conductor-high'),(6,'conductor-bend'),(7,'conductor-point'),(8,'conductor-reach'),(9,'conductor-high'),(9.5,'conductor-bend'),(10,'conductor-reach'),(10.5,'conductor-point'),(11,'conductor-high'),(12,'conductor-bend'),(13,'conductor-point')]
    for j,n in enumerate(('conductor-high','conductor-point','conductor-reach','conductor-bend')):
        iv=[(T(k) if k else -1,T(PS[i+1][0]) if i+1<len(PS) else 99) for i,(k,m) in enumerate(PS) if m==n];hh=(1560,1500,1560,1500)[j]
        def f(t,iv=iv,n=n):
            a=next((a for a,c in iv if a<=t<c),None)
            if a is None:return D(show=False)
            return D(y=-60*abs(sin((t-a)*7))*dec(t,a,3)*(t<stop),turn=(3*sin(t*6) if t<stop else 0)-7*ss(late+.05,late+.25,t)*(n=='conductor-point'),**sq(-.09*land(t,a,7)))
        s.put(n,X,G-150,hh,f=f,z=5,rate=30)
    s.put('crate',X,G+110,300,f=lambda t:sq(.05*land(t,stop,6)*(t>stop)),z=4,rate=30)
    on_=lambda t:t<stop
    # left: lightning. right: the waterspout. high: the clouds. then all of them
    L_=[T(1),T(7),T(9.5),T(10.5)]
    for i,q in enumerate(L_):
        for j,(d0,d1) in enumerate(((-.02,.08),(.14,.21))):s.put(('photo-lightning-tree','photo-lightning')[i%2],480+170*(i%3)-60*j,G-250,2000,(.4,1),f=(lambda q,d0,d1:lambda t:D(show=q+d0<=t<q+d1,sx=1.5))(q,d0,d1),z=2,rate=30,flip=bool((i+j)%2),name=f'bo{i}{j}')
    sp=T(3);dr=lambda t:ss(sp-.15,sp+.3,t)
    s.put('waterspout',2320,G-60,1800,(.55,1),f=lambda t:D(sy=max(.03,dr(t))*(1+.06*sin(t*8)),sx=.55+.45*dr(t)+.12*sin(t*13)+.25*sum(land(t,q,7) for q in(T(8),T(10))),turn=5*sin(t*4),show=t>sp-.15 and on_(t)),z=2,rate=30)
    for i in range(7):
        a=sp+.1*i;s.put('photo-cloud-big',2320,G-20,380,'mid',f=(lambda i:lambda t:D(x=-830+240*i+50*sin(t*9+i*2),y=30*sin(t*12+i),s=.7+.25*sin(t*7+i*1.7),turn=20*sin(t*5+i),show=t>sp and t<stop))(i),z=3,rate=30,name=f'foam{i}')
    ck=T(5)
    for i,(x,y,h) in enumerate(((250,150,1000),(1050,40,900),(1850,60,900),(2650,150,1000))):s.put('photo-cloud-big',x,y,h,'mid',f=(lambda i:lambda t:D(turn=180,y=-1200*(1-ss(ck-.2,ck,t))+36*sum(land(t,q,6) for q in(T(5),T(9),T(11))),x=30*sin(t*3+i),show=on_(t)))(i),z=3,rate=30,flip=i>0,name=f'c{i}')
    cw=T(6)
    for i,(n,h,y) in enumerate((('guernsey-cow',430,1050),('hog',300,650),('hen',230,1350),('guernsey-cow',330,420))):
        s.put(n,1440,y,h,'mid',f=(lambda i:lambda t:(lambda q:D(x=1500*cos(3.2-1.9*q-i*1.5)*1.0,y=130*sin(q*3+i),turn=150*q*(-1)**i,s=min(1,.2+2*q),show=q>0 and on_(t)))(t-cw-.12*i))(i),z=(6,2,6,2)[i],rate=30,name=f'fly{i}')
    # he shuts his hand: silence. but one of the cows did not look at him
    s.put('guernsey-cow',2280,G+30,640,f=lambda t:(lambda u:D(y=mix(-2900,0,u*u),turn=mix(-200,0,u) if u<1 else 4*spring(t-late,2.4,3),show=u>0,**sq(.3*land(t,late,6))))(lin(late-.45,late,t)),z=4,rate=30,name='lastcow')
    dust(s,2280,G,late,460,6,.8,700)
    S_=[T(k) for k in(1,3,5,6,7,8,9,9.5,10,10.5,11)]
    s.cam=lambda t:(1440+(15*sum(dec(t,q,7) for q in S_)*(t<stop)+20*dec(t,late,5))*sin(t*70),1080+(15*sum(dec(t,q,7) for q in S_)*(t<stop)+20*dec(t,late,5))*sin(t*61),1.0+.07*ss(T(6),T(11),t)*(t<stop));s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

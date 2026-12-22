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
    s.cam=lambda t:(1440+16*dec(t,up,6)*sin(t*70),1080,mix(1.25,1,ss(up-.05,up+.3,t))+.05*sin(t));s.save()

@shot
def rake_face():
    s=Shot('rake-face',8,.3,(303,112));b=60/112;s.bg('leaves-ground',quiet=False,depth=1,scale=1.15);r=random.Random(6)
    ST=[(b*1,430),(b*3.1,1060),(b*5.2,1700)];D=b*1.5;tick=b*9;gig=tick+b*.9
    rx=lambda t,a:mix(-350,3700,(lambda u:u*u*(3-2*u))(lin(a,a+D,t)))
    lau=lambda t:t>=gig
    fac=lambda t:dict(y=-26*abs(sin(t*20))*lau(t),turn=2.5*sin(t*13)*lau(t)+2*sin(t*2),**sq(.05*spring(t-gig,3,4)))
    s.put('grinning-head',1440,1090,1950,'mid',f=lambda t:{**fac(t),'show':not lau(t)},parts=dict(jaw=lambda t:-2+3*sin(t*3)*ss(b*7,b*7.5,t)),z=1,rate=30)
    s.put('laughing-head',1440,1060,2150,'mid',f=lambda t:{**fac(t),'show':lau(t)},z=1,rate=30)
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
    s.cam=lambda t:(1440,1080,1+.10*ss(b*6.5,tick,t)-.02*lau(t));s.save()

@shot
def clown_face():
    s=Shot('clown-face',8,.1,(304,126));b=60/126;s.bg('stage',quiet=False,depth=.15,scale=1.4)
    T=[b*2,b*4,b*6,b*7.5];peek=b*10;honk=b*13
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
    def hat(t):
        x,y=on(1500,240,t);u=lin(T[2]-.4,T[2],t);q=max(0,t-honk);v=clamp(q/.75);return dict(x=mix(x,2720,v),y=mix(mix(-700,y,u*u),800,v)+arc(v,900),turn=mix(9,372,v)+3*spring(t-T[2],3,3),**sq(.25*land(t,T[2],6,3)+.3*land(t,honk+.75,6,3)))
    s.put('pot-pie',0,0,430,(.5,1),f=hat,z=9,rate=30)
    def bow(t):
        x,y=on(1450,2090,t);u=ss(T[3]-.9,T[3],t);q=max(0,t-honk);return dict(x=mix(-500,x,u)-500*q,y=mix(700,y,u)+120*sin(t*9)*(1-u)-1300*q-60*sin(q*9),turn=20*(1-u)*sin(t*7)-14*(q>0))
    fl=lambda sg:dict(f=lambda t:dict(scale=(1 if T[3]<t<honk else .35+.65*abs(sin(t*17)),1)),rate=30)
    s.put('butterfly-dark',0,0,620,'mid',f=bow,parts=dict(lwing=fl(1),rwing=fl(-1)),z=6,rate=30)
    # the real clown looks in from the side, and squeezes the nose
    s.put('clown',2700,2500,1900,f=lambda t:dict(x=mix(1500,60,ss(peek-.25,peek+.15,t))-330*ss(honk-.35,honk-.1,t)+230*ss(honk,honk+.3,t),turn=-14+4*spring(t-peek-.1,2,3)-8*ss(honk-.35,honk-.1,t),y=-40*abs(sin(t*20))*lau(t)),parts=dict(head=lambda t:-7*ss(peek,peek+.2,t)+7*sin(t*11)*lau(t)),z=8,rate=30)
    s.cam=lambda t:(1440,1090,.90+.05*ss(0,peek,t)-.05*ss(peek,peek+.4,t));s.save()

@shot
def skull_flats():
    s=Shot('skull-flats',8,.1,(305,138));b=60/138;s.bg('night-stars',quiet=False,depth=.2,scale=1.2)
    H=2750;w=H*1134/1239;X0=1440-w*.515;Y0=1200-H*.60;pt=lambda u,v:(X0+w*u,Y0+H*v)
    L=pt(.335,.60);R=pt(.69,.60);N=pt(.525,.735)
    play=b*2;yell=b*5;boot=b*8;stop=b*8.9;bl=b*12
    note=lambda t:(play<t<stop)*abs(sin(t*pi/b*2))
    jaw=lambda t:dict(turn=1.2*sin(t*2*pi/(2*b))*(play<t<stop)+3*spring(t-stop,3,3)+2.5*spring(t-bl,4,2.5),y=20*note(t)-60*dec(t,bl,4)*abs(sin(t*30)))
    s.put('crowned-skull',X0+w/2,Y0+H/2,H,'mid',f=jaw,z=1,rate=30)
    def tr(t):
        u=ss(play-.35,play,t);d=ss(stop,stop+.18,t);k=u*(1-d);return dict(s=max(.02,k)*(1+.10*note(t)),turn=-8*note(t)+18*d,x=-260*(1-k),show=play-.35<t<stop+.18)
    s.put('trombone-man',R[0]-330,R[1]+130,640,(.05,.8),f=tr,z=3,rate=30)
    def an(t):
        u=ss(yell-.25,yell,t);d=ss(boot+.9,boot+1.1,t);k=u*(1-d)*(1+.12*spring(t-yell,3,4));return dict(s=max(.02,k),y=-50*abs(sin(t*15))*(t>yell),turn=-6+6*sin(t*15),show=yell-.25<t<boot+1.1)
    s.put('angry-man',L[0]-40,L[1]+330,980,(.5,.95),f=an,parts=dict(arm_left=wg(1,12,24),arm_right=wg(-1,12,24),head=wg(1,6,19)),z=3,rate=30)
    bt=lambda t:lin(boot,stop,t)
    s.put('old-boots',0,0,430,'mid',f=lambda t:(lambda u,q:dict(x=mix(L[0]+120,R[0]+40,u)-500*q,y=mix(L[1]-250,R[1]-40,u)-380*sin(pi*u)-300*q+2600*q*q,turn=720*u-300*q,show=boot<=t<stop+1.2))(bt(t),max(0,t-stop)),z=6,rate=30)
    a2=bl+b*1.6
    s.put('angry-man',R[0]+40,R[1]+330,980,(.5,.95),f=lambda t:dict(s=max(.02,ss(a2-.2,a2,t)*(1+.14*spring(t-a2,3,4))),y=-70*abs(sin(t*15)),turn=6+7*sin(t*15),show=t>a2-.2),parts=dict(arm_left=wg(1,12,24),arm_right=wg(-1,12,24),head=wg(1,6,19)),z=3,rate=30)
    # the horn comes back, from the nose
    nb=lambda t:clamp((t-bl)/.12)
    s.put('trumpet-long',N[0],N[1],420,(0,.5),f=lambda t:(lambda k:dict(s=max(.02,k*(1+.14*abs(sin(t*pi/b*2)))),turn=14+5*sin(t*22),show=t>bl-.3))(ss(bl-.3,bl,t)+.25*spring(t-bl,3,3)),z=5,rate=30)
    for i in range(3):
        t0=bl+.1+b*i;s.put('star-shaded',N[0]+1150,N[1]+200,330,'mid',f=(lambda t0,i:lambda t:(lambda q:dict(x=(150+160*i)*q,y=-1000*q+200*q*q,turn=300*q,s=.3+q,show=0<=q<1.4))(t-t0))(t0,i),z=6,rate=30)
    for i,(p,t0) in enumerate(((R,play+.05),(R,play+b),(R,play+2*b),(R,play+3*b),(R,play+4.2*b),(R,play+5.2*b))):
        s.put('star-shaded',R[0]+330,R[1]-90,230,'mid',f=(lambda t0,i:lambda t:(lambda q:dict(x=520*q+60*sin(q*9),y=-(600+130*(i%3))*q,turn=260*q,s=.3+.8*q,show=0<=q<.9))(t-t0))(t0,i),z=4,rate=30)
    s.cam=lambda t:(1440+30*sin(t*.9),1200,1.0+.12*ss(yell,boot,t)-.10*ss(bl-.2,bl+.1,t)+.02*0);s.save()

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
    s=Shot('high-striker',8,.7,(307,120));b=.5;s.bg('sky-dusk',quiet=False,depth=0,scale=1.12)
    hit=b*4;bell=hit+1.25;fall=bell+.55;clk=fall+1.05;BY=-3350
    s.put('clock-tower',860,2500,6300,z=-3)
    # hammer
    def hm(t):
        a=16*ss(b,hit-.35,t)-84*ss(hit-.2,hit,t)+10*spring(t-hit,3,3)+68*ss(hit+.45,hit+1,t);return dict(turn=a,y=30*land(t,hit,6),**sq(.4*land(t,clk,5,2.4)*(t>clk)))
    s.put('hammer-man',2140,2420,1500,(.6,1),f=hm,parts=dict(head=lambda t:6*ss(clk-1.2,clk-.9,t)*-1),z=3,rate=30)
    s.put('drum',930,2560,760,(.55,1),f=lambda t:sq(.35*land(t,hit,6,3)),z=2,rate=30)
    def gp(t):
        if t<hit:return dict(turn=2*sin(t*20)*(t>b*2),y=0)
        if t<bell:u=(t-hit)/(bell-hit);return dict(y=mix(0,BY-1330,1-(1-u)**1.6),turn=-90+8*sin(t*30),**dict(sx=1.25-.25*u,sy=.8+.2*u))
        q=t-bell;land_=clk+.55
        if t<land_:u=q/(land_-bell);return dict(x=mix(0,1180,u),y=mix(BY-1330,-1000+60,u)+arc(u,900),turn=-90+810*u)
        return dict(x=1180,y=-1000+60,turn=0,**sq(.3*land(t,land_,6,2.6)))
    s.put('guinea-pig',900,1840,330,(.5,1),f=gp,parts=dict(head=lambda t:5*sin(t*9),leg=wg(1,8,22),leg_far=wg(-1,8,22)),z=6,rate=30)
    s.put('church-bell',0,0,1330,'top',f=lambda t:(lambda q:dict(x=mix(930,2080,clamp(q/1.05)) if t>fall else 930,y=BY-1000+(mix(0,2500-1330*1.27-(BY-1000),min(1,q/1.05)**2) if t>fall else 0)-90*dec(t,clk,5)*abs(sin((t-clk)*16)),s=1+.27*clamp(q/1.05),turn=22*spring(t-bell,2,1.2)*(t<fall)+8*sin(q*6)*(0<q<1.05)+5*spring(t-clk,3,3),**sq(.12*land(t,clk,6,3))))(t-fall),z=5,rate=30)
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
    s=Shot('robot-key',8,.15,(308,120));b=.5;s.bg('main-street-night',quiet=False,depth=.4,scale=1.3)
    ST=[b*(1+i) for i in range(5)];die=b*6;key=b*8.2;go=b*11;fly=b*13.4;foot=lambda t:sum(ss(q-.28,q,t) for q in ST)
    z=lambda t:.34+.133*foot(t)
    def rb(t):
        n=foot(t);d=ss(die,die+.7,t)*(1-ss(go-.1,go,t));g=dict(x=0,y=-90*sum(sin(pi*lin(q-.28,q,t)) for q in ST)*z(t)+(1-n/5)*-430,turn=6*sin(pi*n)*0+7*sin(n*pi+pi/2)*(t<die)*(1 if n<5 else -1)*.9+9*d+2*spring(t-die-.6,2,2),s=z(t))
        v=(go<t<fly);w=ss(key+.5,key+.7,t)*(1-ss(go-.2,go,t));g['turn']+=11*sin(t*26)*v+1.2*w*sin(t*60);g['y']-=130*abs(sin(t*21))*v
        k=.10*sum(land(t,q,8,3) for q in ST)+.06*d-.25*ss(fly-.05,fly+.1,t)+.2*ss(fly-.3,fly-.06,t)*(t<fly-.05);g.update(sy=1-k,sx=1+.5*k)
        if t>fly:q=t-fly;g['y']-=5200*q*q+900*q
        return g
    s.put('toy-robot',1150,2330,2500,f=rb,z=2,rate=30)
    # a squirrel comes along the key and winds it
    kx,ky=1500,1290
    def ky_(t):
        u=ss(key-.7,key,t);q=max(0,t-fly);sp=(t-key-.3)*8 if t>key+.3 else 0;return dict(x=mix(1500,0,u)+9*sin(t*40)*(go<t<fly),y=(1300*(q-.45)**2 if q>.45 else 0)-40*spring(q,2,2)*(q>0),sy=(cos(sp) if abs(cos(sp))>.1 else .1),turn=0,show=t>key-.72)
    s.put('old-key',kx,ky,560,(0,.3),f=lambda t:{**ky_(t),'sy':ky_(t)['sy'] if t<go else cos(t*17)},z=1.5 and 1,rate=30)
    s.put('photo-ground-squirrel',kx+1170,ky+640,1150,f=lambda t:(lambda g:dict(x=g['x'],y=g['y']-60*abs(sin(t*13))*(key+.3<t<go)-(110*abs(sin(t*20)) if go<t<fly else 0),turn=(9*sin(t*13) if key<t<go else 14*sin(t*30)*(go<t<fly))+0*g['turn'],show=g['show']))(ky_(t)),parts=dict(head=lambda t:(9*sin(t*6) if t<fly else -10*ss(fly+.1,fly+.25,t)+20*ss(fly+.45,fly+.6,t))),z=4,flip=True,rate=30)
    for i,(d,n) in enumerate(((0,'running-man'),(.35,'hurry-man'))):
        s.put(n,500 if i else 900,2080,560,f=(lambda d:lambda t:dict(x=-300+1500*(t-d-.2),y=-110*abs(sin((t-d)*11)),turn=5*sin((t-d)*11),show=t<2.6))(d),z=3 if i==0 else 1,rate=30)
    for q in ST[2:]:puff(s,1150,2150,q,230,1,.6,g=2.2)
    puff(s,1150,1000,die+.3,240,5,1.0,dx=-300,dy=-700,g=1.4);puff(s,1150,2100,fly,420,5,.9,g=2.2)
    s.cam=lambda t:(1440+sum(16*dec(t,q,8)*sin((t-q)*70) for q in ST),mix(1200,1080,ss(0,3,t))+sum(26*dec(t,q,8)*sin((t-q)*60) for q in ST),1.0);s.save()

@shot
def trapeze_hippo():
    s=Shot('trapeze-hippo',8,.1,(309,96));b=.625;s.bg('stage',quiet=False,depth=.15,scale=1.3)
    P=[(640,-900),(2240,-900)];LN=1700;w=2*pi/(b*4)
    rel=b*2;cat=b*3;hl=b*5;hc=b*6.2;out=b*8.2;back=b*9.6
    th=lambda i,t:(-26*sin(w*t-pi/2) if i==0 else 26*sin(w*t-pi))
    # both swing to the middle together at b*2, b*6, b*10
    def ang(i,t):
        a=th(i,t)
        if i==1 and t>hc:a=a*(1-ss(hc,hc+.4,t))+5*sin(t*4)
        return a
    st=lambda i,t:(1 if i==0 or t<hc else 1+.16*ss(hc,hc+.25,t)*(1-ss(out,out+.12,t))+.10*spring(t-hc-.25,2.4,2)*(t<out))
    def tip(i,t,l=LN):
        a=math.radians(ang(i,t));L=l*st(i,t);return P[i][0]-L*sin(a),P[i][1]+L*cos(a)
    for i in(0,1):
        s.rig(f'bar{i}',[('l',rect(14,LN),.85,(-190,0),(7,0),0),('r',rect(14,LN),.85,(190,0),(7,0),0),('b',rect(470,34),.95,(0,LN),(235,17),1)],x=P[i][0],y=P[i][1],z=2,f=(lambda i:lambda t:dict(turn=ang(i,t),sy=st(i,t)))(i),rate=30)
    HP=(.25,.985)
    def ac(t):
        if t<rel:x,y=tip(0,t);return dict(x=x,y=y,turn=180+ang(0,t))
        if t<cat:
            u=lin(rel,cat,t);x0,y0=tip(0,rel);x1,y1=tip(1,cat);e=u;return dict(x=mix(x0,x1,e),y=mix(y0,y1,e)+arc(u,420),turn=180+mix(ang(0,rel),ang(1,cat),u)-360*ss(0,1,u))
        x,y=tip(1,t);g=dict(x=x,y=y,turn=180+ang(1,t)*1.1,sy=1+.32*ss(hc,hc+.25,t)*(1-ss(out,out+.15,t)))
        if t>out:q=t-out;g['turn']+=540*ss(0,.8,q);
        return g
    s.put('handstand',0,0,900,HP,f=ac,parts=dict(shin=lambda t:11*sin(t*9),shin_far=lambda t:-11*sin(t*9),hips=lambda t:-3+12*sin(t*5)),z=4,rate=30)
    def hp(t):
        ax,ay=tip(1,t);
        if t<hc:u=lin(hl,hc,t);return dict(x=mix(-900,ax+60,u),y=mix(700,ay+1050,u)+arc(u,700),turn=-360*(1-u)-70*u,show=t>hl)
        if t<out:return dict(x=ax+60+40*sin(t*4),y=ay+1130+60*spring(t-hc,2.4,2),turn=-70+7*sin(t*4),show=True)
        q=t-out
        # shot up by the ropes, he comes down on the other bar, sitting
        if t<back:u=q/(back-out);x,y=tip(0,back);return dict(x=mix(ax+60,x,u),y=mix(ay+1130,y-10-330,u)+arc(u,1900),turn=mix(-70,-360,u))
        x,y=tip(0,t);a=math.radians(ang(0,t));return dict(x=x+340*sin(a),y=y-340*cos(a)+0,turn=ang(0,t),**sq(.25*land(t,back,5,2.4)))
    s.put('hippopotamus',0,0,700,'mid',f=hp,parts=dict(head=lambda t:3*sin(t*8)),z=3,rate=30)
    s.cam=lambda t:(mix(1230,1440,ss(0,1.5,t))-330*ss(out+.3,back+.3,t),1010+260*ss(hc-.3,hc+.2,t)*(1-ss(out+.3,out+.8,t)),.94-.10*ss(hc-.3,hc+.2,t)*(1-ss(out+.3,out+.8,t)));s.save()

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
    # the witch comes back and takes the job
    s.put('witch-flying',2300,1150,900,'mid',f=lambda t:(lambda u:dict(x=mix(1500,-1080,u)+0,y=mix(-700,-20,u)+18*sin(t*2)+40*spring(t-b*8.2,1.5,2),turn=-16*(1-u)+6*spring(t-b*8.2,2,2)+5*sin(t*9)*(u>=1),show=t>b*7.2))(ss(b*7.2,b*8.2,t)),z=8,rate=30)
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
    s.cam=lambda t:(1440,mix(1200,1080,ss(b*2,b*4,t))-60*ss(b*3.6,b*5,t),mix(1.12,.92,ss(b*2,b*5,t)));s.save()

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
    s.cam=lambda t:(1440,1130,1.0+.08*ss(pop-.3,pop,t)-.08*ss(turn,turn+.5,t));s.save()

@shot
def dunce_rocket():
    s=Shot('dunce-rocket',8,.6,(313,120));b=.5;up=b*5;c1=b*6.2;c2=b*11;pl=c2+.55
    # classroom
    r1=lambda t:t<c1 or t>=c2
    s.bg('schoolroom',quiet=False,depth=.4,scale=1.2);m=s.cast[-1];a=list(m['_']);a[4]=lambda t:dict(show=r1(t));m['_']=tuple(a);m['name']='room'
    s.bg('night-stars',quiet=False,depth=0,scale=1.12);m=s.cast[-1];a=list(m['_']);a[4]=lambda t:dict(show=not r1(t));m['_']=tuple(a);m['name']='sky';m['z']=-49
    s.put('side-chair',1480,2330,1050,f=lambda t:dict(show=r1(t),x=7*sin(t*55)*ss(b*2,up,t)*(t<up+.1)+40*spring(t-up-.1,2,3),turn=4*spring(t-up-.1,2,3)+3*spring(t-pl,3,3)),z=2,rate=30)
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
        u=lin(pl-.3,pl,t);q=t-pl;return dict(y=mix(-2600,0,u),turn=180+16*spring(q,2.6,1.7)*(q>0)+(3*sin(t*8) if q>.5 else 0),sy=1-.12*land(t,pl,6,3),show=t>=c2)
    s.put('dunce-boy',760,2090,1500,(.1,0),f=dn,parts=dict(head=lambda t:5*sin(t*9)*(t>pl)),z=6,rate=30,name='down')
    puff(s,760,2080,pl,330,7,.8,g=2.2)
    s.put('photo-moon-crescent',1480,1700,520,'mid',f=lambda t:(lambda u:dict(y=mix(-2300,-60,u*u)-120*dec(t,pl+.75,4)*abs(sin((t-pl-.75)*11)),turn=200*(1-u)+(6*sin(t*5) if u>=1 else 0),show=t>=c2+.2))(lin(pl+.45,pl+.75,t)),z=4,rate=30)
    A=lambda t:(1440,1130+18*dec(t,up,4)*sin(t*70),1.0+.10*ss(0,up,t));Z=lambda t:(1440,1080,1);D=lambda t:(1300,1130+30*dec(t,pl,5)*sin(t*70),1.05)
    s.cut([(0,A),(c1,Z),(c2,D)]);s.save()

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
    s.cam=lambda t:(mix(1440,1360,ss(0,out,t)),1080+16*dec(t,out,5)*sin(t*60),1.0+.06*ss(b*3,out,t));s.save()

@shot
def pie_face():
    s=Shot('pie-face',8,.6,(315,128));b=60/128;s.bg('kitchen',quiet=False,depth=.3,scale=1.3)
    H1,H2,duck,H3=b*2.5,b*5,b*7.5,b*12;peep=H3+b*1.6
    imp=lambda t:land(t,H1,6,2.6)+land(t,H2,6,2.6)
    def ch(t):
        g=dict(y=-20*abs(sin(t*3))+930*ss(duck-.4,duck-.15,t)*(1-ss(duck+.45,duck+.7,t)),x=26*(land(t,H1,5,2)-land(t,H2,5,2)),turn=4*spring(t-H1,2,3)-4*spring(t-H2,2,3)+2.5*sin(t*13)*(b*9.6<t<H3),**sq(.05*imp(t)))
        if t>H3:g['y']=1700*ss(H3,H3+.1,t);g['show']=t<H3+.1
        return g
    s.put('chef-tray',1440,2330,2080,f=ch,parts=dict(head=lambda t:5*sin(t*3)+5*sin(t*14)*(b*9.6<t<H3)),z=2,rate=30)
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
    s.put('chef-tray',1180,1840,1500,f=lambda t:(lambda u:dict(y=mix(1300,240,u)-60*spring(t-peep-.1,2,3),turn=4*sin(t*4),show=t>peep-.1))(ss(peep-.05,peep+.18,t)),parts=dict(head=lambda t:5*sin(t*12)),z=5,rate=30,name='again')
    dust(s,1440,2050,H3,520,8,.7,900)
    s.cam=lambda t:(1440+18*imp(t),1080+34*dec(t,H3,5)*sin(t*66),1.10-.10*ss(H3-.5,H3,t)+.06*ss(b*9.6,H3-.5,t)*(1-ss(H3-.5,H3,t)));s.save()

@shot
def string_up():
    s=Shot('string-up',8,.1,(316,104));b=60/104;s.bg('stage',quiet=False,depth=0,scale=1.15)
    c1=b*3.2;a1=c1+.8;c2=b*6.2;a2=c2+.9;cut_=b*10.6
    Y=[2050,-900,-4100]
    fq=lambda t:max(0,t-cut_);dwn=lambda t:5200*fq(t)**2*1.3
    TOP=Y[2]+300;rise=lambda t:(TOP-Y[0])*(lambda v:v*v*(3-2*v))(lin(cut_+.35,cut_+1.15,t))-260*spring(t-cut_-1.15,1.8,2.2)
    ad=lambda f,g:(lambda t:(lambda q:{**q,'y':q.get('y',0)+g(t)})(f(t)))
    dance=lambda t,p,k:dict(turn=k*sin(t*2*pi/(2*b)+p),y=-70*abs(sin(t*2*pi/(2*b)+p)))
    def st(n,x0,y0,x1,y1,z,f):
        s.rig(n,[('t',rect(9,abs(y1-y0)),.92,(0,0),(4,0),0)],x=x0,y=y0,z=z,f=ad(f,dwn if n[1]=='c' else rise),rate=30)
    s.put('pierrot',1440,Y[0],1500,f=ad(lambda t:dance(t,0,9),rise),parts=dict(arm=lambda t:8*sin(t*2*pi/b),head=lambda t:4*sin(t*2*pi/b+1)),z=3,rate=30)
    for i,(dx,yy) in enumerate(((-640,Y[0]-1400),(-60,Y[0]-1330),(420,Y[0]-900))):st(f'sa{i}',1440+dx,-1050,0,yy,2,(lambda i:lambda t:dict(y=60*sin(t*2*pi/b+i*2),turn=1.5*sin(t*2*pi/(2*b)+i),x=30*sin(t*2*pi/(2*b)+i)))(i))
    s.put('photo-squirrel-front',1400,Y[1],1500,f=ad(lambda t:dance(t,1,7),rise),parts=dict(tail=lambda t:9*sin(t*7)),z=4,rate=30)
    for i,dx in enumerate((-330,0,330)):st(f'sb{i}',1400+dx,-4500,0,Y[1]-(1000 if dx else 1420),3,(lambda i:lambda t:dict(y=60*sin(t*2*pi/b+i*2),turn=1.0*sin(t*2*pi/(2*b)+i),x=30*sin(t*2*pi/(2*b)+i)))(i))
    s.put('pierrot',1560,Y[2]+500,2300,f=ad(lambda t:dance(t,2,5),dwn),parts=dict(arm=lambda t:8*sin(t*2*pi/b),head=lambda t:4*sin(t*2*pi/b+1)),z=5,rate=30,name='upper')
    # last: strings on him too, and a mouse runs down one
    for i,dx in enumerate((-900,-60,560)):st(f'sc{i}',1560+dx,-7600,0,Y[2]-1500 if dx else 0,4,(lambda i:lambda t:dict(y=60*sin(t*2*pi/b+i*2),x=30*sin(t*2*pi/(2*b)+i)))(i))
    def cam(t):
        y=mix(1080,-1650,ss(c1,a1,t));y=mix(y,-4650,ss(c2,a2,t));return 1440,y,mix(1,1.0,t/8)
    s.cam=cam;s.save()

if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

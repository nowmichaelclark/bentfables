from s8lib import *
import s8lib

@shot
def book_flamingo():
    s=Shot('book-flamingo',8.0,.7,(1001,96));dimbg(s,'boards',.72,1,light=(.5,.5,.8,.95));k=2.26;C=(608,487);X0,Y0=1440,1090;P=lambda x,y:(X0+(x-C[0])*k,Y0+(y-C[1])*k)
    B=shade(flat('open-book'),.86);gx=X0;sh=5.35;fl=lambda t:ss(sh,sh+.4,t)
    one(s,'left',cutpoly(B,[(0,0),(607,0),(607,974),(0,974)]),(607,487),*P(607,487),k,f=lambda t:D(sx=1,y=-12*pulse(t,sh+.4,6),x=gx(t),show=t<sh+.45),z=0,rate=30)
    turn=lambda t:cos(pi*fl(t))
    one(s,'right',cutpoly(B,[(607,0),(1217,0),(1217,974),(607,974)]),(607,487),*P(607,487),k,f=lambda t:D(sx=max(.02,turn(t)),show=turn(t)>0),z=1,rate=30)
    one(s,'pic',photo('ga-lake',480,840,.42,x=330,gain=1.05),(-28,420),*P(607,440),2.0,f=lambda t:D(sx=max(.02,turn(t)),show=turn(t)>0),z=2,rate=30)
    cov=photo('cloth-check',610,974,.35,gain=.62);d=ImageDraw.Draw(cov);fr=cutpoly(B,[(607,0),(1217,0),(1217,974),(607,974)])
    a=np.asarray(cov.convert('L')).astype(float)/255;a[:26]*=.5;a[-26:]*=.5;a[:,:26]*=.5;a[:,-26:]*=.5;a[60:66,60:-60]=.85;a[-66:-60,60:-60]=.85;a[60:-60,60:66]=.85;a[60:-60,-66:-60]=.85
    gx=lambda t:690*ss(sh+.25,sh+.65,t)
    bump=lambda t:sum(pulse(t,q,7) for q in(6.0,6.5,6.95))
    one(s,'cover',grey(a),(605,487),*P(607,487),k,f=lambda t:D(x=gx(t),sx=max(.02,-turn(t))*(1+.03*bump(t)),sy=1+.03*bump(t),turn=1.5*sin(t*40)*bump(t),show=turn(t)<=0),z=9,rate=30)
    dips=(1.85,3.45);LX,LY=2020,1560
    def fm(t):
        st=ss(.75,1.25,t);u=ss(1.7,1.95,t)*(1-ss(2.35,2.55,t));v=ss(3.3,3.5,t);w=lin(3.95,4.4,t);x=mix(800,1190,st)
        return D(x=x+80*v+(LX-1270)*w,y=2060-70*abs(sin(st*pi*2))+30*sin(t*37)*on(t,3.5,3.95)*.6-420*sin(pi*w*.6)+60*w,turn=15*u+17*v+3*sin(t*3)*(t<1.6)-10*ss(1.45,1.7,t)*(1-ss(1.7,1.8,t))+95*w,s=1-.86*w,show=w<1)
    s.put('flamingo',0,0,1500,f=fm,parts=D(head=lambda t:7*ss(1.7,1.95,t)*(1-ss(2.35,2.55,t))-7*ss(2.6,2.8,t)*(1-ss(3.1,3.3,t))+3*sin(t*5),legs=lambda t:3*sin(t*12)*on(t,.7,1.3)),z=6,rate=30)
    s.put('garfish',0,0,330,(.55,.05),f=lambda t:(lambda q:D(x=q['x']+720,y=q['y']-640-900*ss(2.95,3.1,t)*0,turn=70+16*sin(t*21),s=1-ss(2.95,3.2,t),show=on(t,2.38,3.18)))(fm(t)),parts=D(tail=lambda t:8*sin(t*25)),z=7,rate=30)
    s.put('flamingo',LX+60,LY+30,300,f=lambda t:D(x=26*sin(t*2.4),y=8*sin(t*7),turn=4*sin(t*6),show=4.55<t<sh+.02),z=3,rate=30,name='inside')
    for q,h in((1.95,150),(2.2,110),(3.5,150),(3.75,110),(4.36,210),(4.6,170),(4.85,130)):s.put('water-ripple',LX,LY+70,h,'mid',f=(lambda q:lambda t:(lambda u:D(s=.25+1.0*u,sx=1,show=0<u<1))((t-q)/.55))(q),z=3,rate=30)
    drops(s,'sp',12,lambda i,t:(lambda u:D(x=LX+(i%6-2.5)*150*u*1.6,y=LY+60-(700+90*(i%3))*u+2300*u*u,turn=(i%6-2.5)*-14,show=0<u<.42))(t-(3.5,4.38)[i//6]),.6,z=4)
    drops(s,'dr',10,lambda i,t:(lambda q:(lambda u:D(x=(X0-1330+1360*((i*37)%10)/10 if i%2 else X0-1360-400*u)+690,y=2150+500*u*0-(1500 if 0 else 0)+700*u*u-260*u if i%2 else 700+130*i+800*u*u-300*u,turn=0 if i%2 else 30,show=0<u<.8))(t-q))((6.0,6.5,6.95)[i%3]),.8,z=10)
    s.put('garfish',150,1300,520,'mid',f=lambda t:D(x=-420*(1-ss(6.95,7.15,t))+0,turn=10*sin(t*13),show=False),z=8) if 0 else None
    s.put('flamingo',2130,1180,1500,(.98,.6),f=lambda t:(lambda u:D(x=-90+500*u,y=0,turn=5*sin(t*9),show=t>6.95))(ss(6.95,7.15,t)),parts=D(head=lambda t:7*sin(t*8)),z=8,rate=30,name='out')
    h=shake((sh+.4,1.4),(6.5,.4),(6.95,.6));s.cam=lambda t:(1440+h(t)[0]+60*ss(1,3,t)*(1-ss(5,5.6,t)),1080+h(t)[1],1.0+.04*ss(1,4,t)*(1-ss(5,5.4,t)));s.save()

@shot
def globe_kick():
    s=Shot('globe-kick',8.0,.8,(1002,120));asis(s,'schoolroom',k=1.12);k0=1.33
    W=1.5;kick=1.35
    def ga(t):
        if t<kick:return 0
        if t<4.2:u=lin(kick,4.2,t);return 1980*(1-(1-u)**1.9)
        return 1980+180*ss(6.35,6.7,t)+10*spring(t-6.7,2,3)+8*spring(t-4.2,1.6,3)
    ng=dimbg(s,'schoolroom',.26,1,k=1,z=-40,name='dark',light=(.5,.5,.8,.9));m=s.cast[-1];q=list(m['_']);q[4]=lambda t:D(show=cos(math.radians(ga(t)))<-.02,s=1.12*0+1.1);m['_']=tuple(q)
    G=flat('globe-man');GX,GY,k=1830,2110,1.36;hd=disc(G,(420,428),405);import PIL
    bd=cutpoly(G,[(0,836),(330,836),(420,846),(520,836),(841,836),(841,1340),(0,1340)]);HX,HY=GX+(420-420)*k,GY-(1320-428)*k
    wob=lambda t:5*sin(t*31)*on(t,kick,3.6)
    one(s,'body',bd,(430,1320),GX,GY,k,f=lambda t:D(turn=wob(t)*.4,sy=1-.12*pulse(t,kick,6),x=60*ss(kick,kick+.1,t)*(1-ss(1.6,2,t))),z=3,rate=30)
    one(s,'head',hd,(420,428),0,0,k,f=lambda t:D(x=HX+60*ss(kick,kick+.1,t)*(1-ss(1.6,2,t))+wob(t)*2,y=HY+30*pulse(t,kick,6)-150*sin(pi*lin(kick,kick+.5,t))-14*abs(sin(t*4))*(t>4.2),turn=ga(t),s=1+.05*pulse(t,kick,5)),z=4,rate=30)
    oa=lambda t:(t-4.35)*2*pi/1.5
    hit=5.85
    for nm,z,fr in(('front',6,1),('back',2,-1)):
        s.put('moon',0,0,240,'mid',f=(lambda fr:lambda t:(lambda a:D(x=HX+780*sin(a),y=HY-40-190*cos(a)*-1*-1+0+90*sin(a*.5),s=(.35+.65*ss(4.3,4.7,t))*(1+.35*cos(a)),turn=-60*t,show=t>4.3 and cos(a)*fr>=0))(oa(t)))(fr),z=z,rate=30,name='moon'+nm)
    bt=[4.35+1.5*(.75+i) for i in range(3)]
    def boy(t):
        ks=ss(.9,1.15,t)*(1-ss(kick-.05,kick+.05,t));ko=ss(kick-.05,kick+.05,t)*(1-ss(1.7,2.0,t));d=ss(bt[0],bt[0]+.12,t)*(1-ss(6.4,6.6,t));d2=ss(bt[1],bt[1]+.12,t)
        return D(x=-70*ks+90*ko-120*d-140*d2,turn=-13*ks+12*ko-26*d-26*d2+3*sin(t*4),y=-100*sin(pi*lin(1.9,2.15,t))-70*sin(pi*lin(3,3.2,t))-26*abs(sin(t*9))*on(t,2.2,4.1),sy=1-.12*pulse(t,bt[0],6)-.12*pulse(t,bt[1],6))
    s.put('kicking-boy',760,2120,1350,f=boy,parts=D(),z=5,flip=True,rate=30)
    h=shake((kick,1.0),(bt[0],.8),(bt[1],.8));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.02);s.save()

@shot
def gnat_scale():
    s=Shot('gnat-scale',8.0,.85,(1003,108));dimbg(s,'kitchen',1.0,.8,light=(.5,.5,.85,.95));cy=1930;k=1.05;cr=4.55
    F=flat('shop-scales').copy();d=ImageDraw.Draw(F);d.ellipse((232,470,540,905),fill=(250,250,250,255));d.ellipse((364,540,410,960),fill=(250,250,250,255))
    top=cutpoly(F,[(0,0),(1093,0),(1093,130),(700,175),(350,165),(0,130)]);bod=cutpoly(F,[(0,130),(350,165),(700,175),(1093,130),(1093,1340),(0,1340)])
    SX=1440;pr=lambda t:26*(ss(.95,1.0,t)*(1-ss(2.35,2.45,t)))*.4+46*ss(3.3,4.4,t)
    up=6.15
    def sc(t):
        if t<cr:return D(x=9*sin(t*47)*ss(3.35,3.6,t),y=0,turn=1.5*sin(t*41)*ss(3.4,3.7,t))
        if t<up:u=t-cr;return D(y=min(1900,900*u+4200*u*u),turn=7*u*3)
        u=t-up;return D(y=1900-1900*ss(0,.9,u)-330*ss(.5,1.6,u)-20*sin(u*9),turn=7*sin(u*4))
    def pin(im,nm,z,off=lambda t:0):one(s,nm,im,(545,1300),SX,cy+40,k,f=lambda t:{**sc(t),'y':sc(t)['y']+off(t)},z=z,rate=30)
    pin(bod,'body',3);pin(top,'plate',4,pr)
    nd=lambda t:(-8*spring(t-1.0,3,4)*0+3*sin(t*30)*on(t,1.0,1.3)+10*spring(t-1,3,3))*(t<3)+(0 if t<3.3 else 1500*(t-3.3)**1.5 if t<cr else 1500*(cr-3.3)**1.5+300*(t-cr))
    hb=mask('clock-hand-long')
    def hand(t):
        q=sc(t);A_=math.radians(q['turn']);dx,dy=(387-545)*k,(690-1300)*k;return D(x=SX+q.get('x',0)+dx*cos(A_)-dy*sin(A_),y=cy+40+q['y']+dx*sin(A_)+dy*cos(A_),turn=nd(t)+q['turn']-104)
    s.put('clock-hand-long',0,0,165,(.115,.38),f=hand,z=5,rate=30)
    # the counter
    a=tone(fit(src('boards'),960,150,.33,1),.62,1);a[:8]*=1.4;a[8:12]*=.4;Lc=grey(np.clip(a,0,1));o=lambda t:ss(cr+.03,cr+.12,t)
    for sd in(-1,1):one(s,'top'+('l' if sd<0 else 'r'),Lc.crop((0,0,480,150)) if sd<0 else Lc.crop((480,0,960,150)),(0,0) if sd<0 else (480,0),1440+sd*1560,cy,3.25,f=(lambda sd:lambda t:D(turn=-sd*(13*o(t)-4*ss(up,up+.4,t))+sd*2*spring(t-cr-.1,3,3)))(sd),z=6,rate=30)
    yt=cy+40-(1300-62)*k
    s.put('capybara',SX,yt,600,f=lambda t:(lambda a_,b_:D(x=-1300*(1-a_)+1500*b_ if t<3 else 1010-200*ss(5.05,5.3,t),y=(-430*sin(pi*a_)*(a_<1)-300*sin(pi*b_)+ (cy-yt)*0 if t<3 else cy-yt-70*sin(pi*lin(5.05,5.3,t)))+pr(t)*(t<2.45)+(mix(cy-yt,0,a_) if a_<1 else 0)+(mix(0,cy-yt,b_) if t<3 else 0),turn=(12*ss(5.2,5.5,t)-26*ss(6.2,6.5,t))*(1 if t<3 else -1)+3*sin(t*5),sy=1-.12*land(t,1.0,7),sx=-1 if t<3 else 1))(lin(.45,1.0,t),lin(2.3,2.75,t)),parts=D(head=lambda t:5*sin(t*4),fore=lambda t:6*sin(t*14)*on(t,.2,1)),z=7,rate=30)
    def fly(t):
        q=sc(t);p=path([(2.4,-1500,-900),(2.9,-500,-300),(3.25,0,-10),(99,0,-10)],t) if t<cr else (0,-10)
        return D(x=p[0]+q.get('x',0)-(1238*k)*sin(math.radians(-q['turn']))*(t>up),y=p[1]+q['y']+pr(t)-20*abs(sin(t*30))*(t<3.25),turn=5*sin(t*30)*(t<3.25 or t>up),show=t>2.4)
    s.put('horsefly',SX,yt+10,400,f=fly,parts={},z=8,rate=30)
    dust(s,cr+.05,SX,cy,230,1.3,z=9)
    h=shake((1.0,.7),(cr+.03,1.7));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1]-40*ss(up,8,t),1.0);s.save()

@shot
def stairs_sink():
    s=Shot('stairs-sink',8.0,.85,(1004,132));dimbg(s,'old-paper',.9,.9,light=(.5,.4,.85,.95));n=8;w=380;x0=60;base=1980;st=150
    T0=.35;dt=.42;N=5;y0=lambda i:base-st*i;fl=base-st
    tk=lambda i:T0+dt*i   # he steps on the step i at tk(i)
    jump=4.35;tall=1010;dr=[5.5+.09*i for i in range(n)]
    lv=1980-0
    def top(i,t):
        y=mix(y0(i),fl,ss(tk(i),tk(i)+.2,t)) if 1<=i<=N+0 else (y0(0) if i==0 else y0(i))
        if t>3.0 and i>N:y=mix(y,fl,ss(3.0+.12*(i-N),3.2+.12*(i-N),t))
        if i==0:y=mix(y0(0),fl,ss(3.0,3.2,t))
        if i==N:
            y=mix(y,tall,ss(jump,jump+.16,t))+30*spring(t-jump-.16,3,4);y=mix(y,1750,ss(6.75,6.9,t))
        else:y-=230*sin(pi*lin(dr[i],dr[i]+.5,t))+170*sin(pi*lin(dr[i]+.6,dr[i]+1.1,t))
        return y
    im=tone(fit(src('boards'),190,820,.5),.52,1.1);im[:14]=np.clip(im[:14]*1.5,0,1);im[14:22]*=.35;im[:,:4]*=.55;im[:,-3:]*=.6;im=grey(np.clip(im,0,1))
    for i in range(n):one(s,f'step{i}',im,(95,0),x0+w*i+w/2-60,0,2.0,f=(lambda i:lambda t:D(y=top(i,t)))(i),z=1,rate=30)
    X=lambda i:x0+w*i+w/2-60
    def man(t):
        if t<tk(N)+.3:
            i=max(0,min(N,int((t-T0)//dt)+1 if t>T0 else 0));t0=T0+dt*(i-0)-dt*.0;u=lin(tk(i)-dt*.75,tk(i),t) if i else 1
            ya=top(i-1,t) if i else y0(0);yb=top(i,t);return D(x=mix(X(i-1) if i else X(0),X(i),u),y=mix(ya,yb,u)-90*sin(pi*u)*(u<1),turn=6*sin(pi*u)*(u<1))
        a=ss(2.75,2.85,t)*(1-ss(3.7,3.8,t));y=top(N,t);ai=0
        if t>6.75:u=t-6.95;yf=mix(tall,1750,lin(6.95,7.25,t)**2);y=yf if t>6.95 else tall
        return D(x=X(N),y=y-90*sin(pi*lin(3.95,4.15,t))*(t<jump)-150*sin(pi*lin(jump+.14,jump+.55,t)),sx=1-2*a if abs(1-2*a)>.05 else .05,sy=1-.14*land(t,4.15,8)-.2*land(t,jump+.55,7)-.25*land(t,7.25,6)+.1*on(t,6.8,6.95),turn=9*spring(t-jump-.55,1.6,2)+4*sin(t*30)*on(t,6.78,7.0))
    s.put('cigar-walker',0,0,960,f=man,parts=D(arm=lambda t:10*sin(t*8)),z=3,flip=True,rate=30)
    s.put('bird' if 0 else 'starling',X(N)+30,0,230,f=lambda t:D(y=top(N,t),show=False),z=2) if 0 else None
    dust(s,7.25,X(N),1750,170,1.0,z=4)
    h=shake((4.15,.5),(jump+.1,1.0),(7.25,1.1));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.0);s.save()

@shot
def phone_swan():
    s=Shot('phone-swan',8.0,.85,(1005,126));dimbg(s,'old-paper',.8,.95,floor='boards',fy=1850,light=(.45,.45,.85,.95));T=flat('old-telephone');k=1.0;PX,PY=960,2030
    hp=[(172,0),(1621,0),(1621,330),(930,330),(930,120),(900,150),(480,162),(440,120),(440,590),(262,590),(262,330),(172,300)]
    ring=lambda t:on(t,.3,.75)+on(t,1.0,1.45);pk,hg=1.75,6.35
    op=lambda t:ss(pk,pk+.2,t)*(1-ss(hg,hg+.12,t));pv=(230,120)
    one(s,'base',cutpoly(T,hp,True),(640,1060),PX,PY,k,f=lambda t:D(turn=1.6*sin(t*60)*ring(t),y=-18*abs(sin(t*30))*ring(t),sy=1-.05*pulse(t,hg+.12,7)),z=3,rate=30)
    A_=lambda t:-15*op(t)+3*spring(t-pk-.2,2.5,3)*(t<hg)+2.5*sin(t*55)*ring(t);px,py=PX+(pv[0]-640)*k,PY+(pv[1]-1060)*k
    one(s,'set',cutpoly(T,hp),pv,px,py,k,f=lambda t:D(turn=A_(t),y=-40*abs(sin(t*30))*ring(t)-60*op(t)),z=5,rate=30)
    def bell(t):a=math.radians(A_(t));dx,dy=(1100-pv[0])*k,(230-pv[1])*k;return px+dx*cos(a)-dy*sin(a),py-60*op(t)+dx*sin(a)+dy*cos(a)
    nk=cutpoly(flat('swan'),[(1340,0),(1920,0),(1920,420),(1500,420),(1490,700),(1560,870),(1360,870),(1330,640)]);nk=small(nk.crop((1300,0,1920,900)),.8)
    g=lambda t:ss(2.0,2.5,t)*(1-.93*ss(hg-.1,hg+.1,t))
    st=lambda t:ss(3.0,3.2,t)*(1-ss(3.45,3.75,t));bk=lambda t:ss(3.45,3.75,t)
    one(s,'neck',nk,(130,690),0,0,1.12,f=lambda t:D(x=bell(t)[0]-10,y=bell(t)[1]+30,s=max(.05,g(t)),turn=30*st(t)-9*bk(t)+(4+6*bk(t))*sin(t*4)-6*ss(2.45,2.6,t)*(1-ss(2.9,3.0,t))+5*sin(t*28)*on(t,2.5,2.9),show=2.0<t<hg+.08),z=4,rate=30)
    s.put('old-man-pointing',2350,2130,1500,f=lambda t:D(x=600*(1-ss(.9,1.6,t))-110*ss(2.0,2.3,t)*(1-ss(2.6,2.75,t))+90*ss(2.55,2.7,t)+0,y=-30*abs(sin(t*9))*on(t,.9,1.6)-60*abs(sin(t*10))*on(t,4.4,5.8)-90*sin(pi*lin(2.55,2.8,t))-60*sin(pi*lin(3.25,3.45,t)),turn=-7*ss(2.0,2.3,t)*(1-ss(2.55,2.7,t))+6*ss(2.55,2.7,t)*(1-ss(4.0,4.4,t))-8*ss(5.9,6.1,t)*(1-ss(hg+.1,hg+.3,t))),parts=D(arm=lambda t:9*sin(t*8)*on(t,3.6,5.8)-8*ss(5.9,6.2,t)),z=6,rate=30)
    for i in range(9):puff(s,'photo-smoke-billow',3.9+.27*i,1700,560,190+20*(i%3),70*(-1)**i,-430,1.1,1.5,z=7,flip=i%2==0)
    for i in range(5):puff(s,'photo-smoke-billow',hg+.25+.25*i,PX+420,PY-1050,240,60*(-1)**i,-420,1.0,1.4,z=2,flip=i%2==0)
    s.put('swan' if 0 else 'feather-owl',PX+500,PY-1050,190,'mid',f=lambda t:(lambda u:D(y=-500*min(1,3*u)+260*u,x=120*sin(u*4),turn=60*sin(u*4),show=u>0))(t-hg-.1),z=7,rate=30)
    h=shake((hg+.12,1.2));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.02);s.save()

@shot
def map_spill():
    s=Shot('map-spill',8.0,.7,(1006,104));dimbg(s,'boards-slant',.7,1,light=(.5,.5,.82,.95));mw,mh=700,520;a=tone(fit(src('sand-surf'),mw,mh,.36,0,120,20),1.1,1.1)
    paper=np.full((mh+70,mw+70),.93);paper[35:-35,35:-35]=a
    blank=np.full((mh+70,mw+70),.93)+np.random.default_rng(3).uniform(-.02,.02,(mh+70,mw+70))
    for p in(paper,blank):
        for j in range(1,4):x=j*(mw+70)//4;p[:,x-3:x]*=.72;p[:,x:x+3]=np.clip(p[:,x:x+3]*1.12,0,1);p[:,x:x+60]*=np.linspace(.9,1,60)
        y=(mh+70)//2;p[y-2:y]*=.75;p[y:y+2]=np.clip(p[y:y+2]*1.1,0,1)
    sp,bk=2.55,5.75;MX,MY=1000,960;tl=-5
    w=lambda t:ss(sp,sp+1.0,t)*(1-ss(bk,bk+.45,t))
    one(s,'shadow',Image.new('RGBA',(770,590),(25,25,25,255)),(385,295),MX+30,MY+36,2.3,f=lambda t:D(turn=tl),z=0)
    one(s,'map',ragged(grey(paper),a=3,seed=2,edge=2),(385,295),MX,MY,2.3,f=lambda t:D(turn=tl+.6*sin(t*20)*on(t,1.9,sp),show=t<bk+.4),z=1,rate=30)
    one(s,'blank',ragged(grey(np.clip(blank,0,1)),a=3,seed=2,edge=2),(385,295),MX,MY,2.3,f=lambda t:D(turn=tl+2*spring(t-bk-.4,3,3),show=t>=bk+.4),z=1,rate=30)
    # the water on the table
    W,H=760,560;Y,X_=np.mgrid[0:H,0:W];th=np.arctan2(Y-H/2,X_-W/2);rr=np.hypot((X_-W/2)/(W/2),(Y-H/2)/(H/2));ed=.86+.06*np.sin(th*3+1)+.03*np.sin(th*8)+.018*np.sin(th*17+2)+.01*np.sin(th*31)
    wa=tone(fit(src('sand-surf'),W,H,.4,0,100,-10),1.05,1.1);wa=fit(np.asarray(Image.fromarray((src('sand-surf')[:700]*255).astype('uint8'))).astype(float)/255,W,H,.5);wa=np.where(rr>ed-.016,.96,wa);sea=grey(np.clip(wa,0,1),(rr<ed)*1.0)
    one(s,'sea',sea,(W/2-200,H/2),MX+560,MY+330,3.3,f=lambda t:D(s=max(.02,w(t)),turn=6*sin(t*1.7),sx=1+.02*sin(t*5),sy=1-.02*sin(t*5),show=w(t)>.01),z=2,rate=30)
    sx=lambda t:path([(0,430,800),(1.9,1330,900),(2.55,1700,1020),(3.6,1880,1330),(5.75,2330,1500),(6.15,1250,930)],t)
    s.put('sternwheeler',0,0,400,f=lambda t:(lambda p:D(x=p[0],y=p[1]+14*sin(t*6),s=1+1.1*ss(sp,sp+.9,t)*(1-ss(bk,bk+.35,t)),turn=4*sin(t*5)-14*pulse(t,sp,2),show=t<bk+.4))(sx(t)),z=4,rate=30)
    for i in range(16):puff(s,'photo-smoke-billow',.2+.36*i,sx(.2+.36*i)[0]+40,sx(.2+.36*i)[1]-(230 if i<7 else 430),110 if i<7 else 200,-160,-190,1.0,1.4,z=5,flip=i%2==0)
    lp=4.0
    def gr(t):u=lin(lp,lp+1.0,t);return D(x=mix(2650,1250,u),y=mix(1750,1800,u)-1150*sin(pi*u),turn=mix(48,-62,u),show=0<u<1)
    s.put('grampus',0,0,560,'mid',f=gr,parts=D(),z=6,rate=30)
    for q,x,y in((lp,2560,1780),(lp+.93,1330,1830)):s.put('splash-open-crown',x,y,520,f=(lambda q:lambda t:(lambda u:D(s=max(.05,sin(pi*min(1,.15+.85*u))),show=0<=t-q<.5))(lin(q,q+.5,t)))(q),z=7,rate=30)
    fp=6.2
    s.put('grampus',2050,1500,560,'mid',f=lambda t:(lambda u:D(y=-150*abs(sin(u*7)),x=60*u,turn=(-1)**int(u*7/pi)*13,sy=1-.1*abs(cos(u*7)),show=t>fp,s=min(1,.4+4*u)))(t-fp),z=6,rate=30,name='dry')
    drops(s,'dr',8,lambda i,t:(lambda u:D(x=2050+(i-3.5)*170*u*2,y=1450-900*u+2400*u*u,turn=(i-3.5)*-20,show=0<u<.6))(t-fp-.03*i),.7,z=7)
    h=shake((fp+.4,.5));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.0);s.save()

@shot
def lighthouse_hat():
    s=Shot('lighthouse-hat',8.0,.9,(1007,92));asis(s,'beach-waves',k=1.12);L=flat('lighthouse');k=1.62;LX,LY=640,2200
    cap=cutpoly(L,[(0,0),(563,0),(563,262),(0,262)]);low=cutpoly(L,[(0,262),(563,262),(563,1264),(0,1264)])
    S_=flat('steamship');fu=[(322,266),(322,205),(300,180),(400,180),(398,205),(420,190),(490,182),(492,266)];F1=[(342,190),(402,186),(402,262),(352,262)];F2=[(428,205),(440,180),(500,175),(502,255),(450,262),(434,240)];fun=cutpoly(S_,F1);fun.alpha_composite(cutpoly(S_,F2));hul=cutpoly(cutpoly(S_,F1,True),F2,True);ks=1.75;SY=1560
    X=lambda t:path([(0,-900),(2.0,1560),(5.6,1640),(8,2750)],t)[0];bob=lambda t:16*sin(t*2.6)
    one(s,'hull',hul,(490,480),0,SY,ks,f=lambda t:D(x=X(t),y=bob(t),turn=1.6*sin(t*2.6+1)),z=2,rate=30)
    sw,se=4.35,5.2
    base=lambda t:(X(t)+(406-490)*ks,SY+bob(t)+(262-480)*ks);tw=lambda t:(LX+8*sin(t*2),LY-(1252-258)*k)
    ln=lambda t:4*sin(t*2.0)*0+1.2*sin(t*2)+3.5*ss(3.0,3.2,t)*(1-ss(3.7,3.9,t))
    one(s,'tower',low,(280,1252),LX,LY,k,f=lambda t:D(turn=ln(t)*.6,sy=1-.03*land(t,3.75,7)-.04*land(t,se,7)),z=4,rate=30)
    def fn(t):
        g=lin(sw,se,t);up=230*(sin(pi*lin(2.2,2.6,t))+sin(pi*lin(2.62,2.95,t)));b=base(t);e=tw(t)
        return D(x=mix(b[0],e[0],g),y=mix(b[1],e[1]+14,g)-up-560*sin(pi*g),turn=10*sin(pi*lin(2.2,2.95,t))-360*ss(0,1,g)+6*spring(t-se,2,3),s=1+.25*g)
    def cp(t):
        g=lin(sw,se,t);up=360*ss(3.0,3.2,t)*(1-ss(3.55,3.75,t));b=base(t);e=tw(t)
        return D(x=mix(e[0],b[0],g)+110*ss(3.0,3.2,t)*(1-ss(3.55,3.75,t)),y=mix(e[1],b[1]+10,g)-up-200*sin(pi*g),turn=20*ss(3.0,3.2,t)*(1-ss(3.55,3.75,t))+360*ss(0,1,g)+6*spring(t-se,2,3),s=1-.42*g)
    one(s,'fun',fun,(406,266),0,0,ks,f=fn,z=5,rate=30);one(s,'cap',cap,(270,262),0,0,k,f=cp,z=6,rate=30)
    s.put('tern-standing',LX-10,tw(0)[1]+10,250,f=lambda t:D(y=-14*abs(sin(t*14)),turn=6*sin(t*9),show=2.98<t<3.72 or sw+.02<t<se-.05,sy=1+.1*sin(t*22)),parts={},z=5,rate=30)
    for i in range(24):
        t0=.1+.33*i;late=t0>=se-.2;p=tw(t0) if late else base(t0)
        if late or t0<sw:puff(s,'photo-smoke-billow',t0,p[0],p[1]-(170 if not late else 230),230,-240,-260,1.2,1.7,z=3 if not late else 3,flip=i%2==0)
    s.put('gannet',2300,2120,520,f=lambda t:D(y=-60*beat(t,(2.7,3.35,5.3),.3),turn=4*sin(t*3)-7*ss(5.6,6.0,t)),parts=D(head=lambda t:6*sin(t*4)),z=7,rate=30)
    h=shake((se,.7));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.02);s.save()

@shot
def peacock_frame():
    s=Shot('peacock-frame',8.0,.9,(1008,88));dimbg(s,'old-paper',.74,1,floor='boards',fy=1890,light=(.5,.4,.85,.95));PX,PY=1500,1130
    P=flat('peacock');bp=[(428,370),(485,370),(492,480),(500,600),(415,600),(425,480)];bird=cutpoly(P,bp);fan=P;pin=(456,598)
    g=lambda t:path([(0,.0),(1.0,.0),(1.35,.66),(2.3,.62),(2.75,1.5),(3.3,2.9),(5.2,3.0),(5.5,0)],t)[0]
    bs=lambda t:1.15+1.0*ss(2.3,3.2,t)*(1-ss(5.2,5.5,t));fy=lambda t:PY+330+420*ss(2.4,3.3,t)
    one(s,'back',ink(disc(Image.new('RGBA',(700,1000),(0,0,0,255)),(350,500),300,440),.22),(350,500),PX,PY,1.08,f=lambda t:D(show=t<2.75),z=1)
    one(s,'fan',fan,pin,PX,0,1,f=lambda t:D(y=fy(t),s=max(.01,g(t)),turn=1.6*sin(t*33)*on(t,3.2,5.1)+2*sin(t*3),show=.01<g(t)),z=3,rate=30)
    s.put('peahen',PX,0,560,f=lambda t:D(y=fy(t),turn=3*sin(t*4)+4*sin(t*45)*on(t,.9,1.2),s=1.25 if t>5 else 1,show=g(t)<.12,x=0 if t<5.7 else -420*(t-5.7)**1.2,sx=1 if t<5.7 else -1),parts={},z=4,rate=30)
    F=flat('oval-frame');kf=1.15;brk=2.72;c=(523,624)
    for i,(poly,vx,vy) in enumerate((([(0,0),(523,0),(523,624),(0,624)],-900,-700),([(523,0),(1047,0),(1047,624),(523,624)],900,-760),([(0,624),(523,624),(523,1248),(0,1248)],-760,-200),([(523,624),(1047,624),(1047,1248),(523,1248)],820,-160))):
        one(s,f'q{i}',cutpoly(F,poly),((261 if i%2==0 else 785),(312 if i<2 else 936)),PX+((261 if i%2==0 else 785)-523)*kf,PY+((312 if i<2 else 936)-624)*kf,kf,f=(lambda vx,vy:lambda t:(lambda u:D(x=vx*u+(5*sin(t*50)*on(t,1.0,1.4)+9*sin(t*50)*on(t,2.3,brk)) ,y=vy*u+2300*u*u,turn=vx*.28*u,s=1+.0*u,show=u<1.4))(max(0,t-brk)))(vx,vy),z=6,rate=30)
    for i,(x,n,h) in enumerate(((430,'toucan',560),(2560,'parrot',560))):
        d=-1 if i==0 else 1;hit=3.0
        def ff(t,d=d):u=max(0,t-hit);w=max(0,t-3.75);return D(x=d*150*ss(hit,hit+.15,t)+0,y=2600*w*w,turn=d*(38*ss(hit,hit+.12,t)+10*spring(t-hit-.12,2.4,2))+d*90*w,show=w<.8)
        one(s,f'mb{i}',ink(disc(Image.new('RGBA',(500,700),(0,0,0,255)),(250,350),215,290),.3),(250,-150),x,900-500,1.25,f=ff,z=1,rate=30)
        nf=flat(n);b_=nf.getbbox();one(s,f'pt{i}',small(nf,.55),((b_[0]+b_[2])*.275,(b_[1]+b_[3])*.275-(500/ (h/((b_[3]-b_[1])*.55)))),x,400,h/((b_[3]-b_[1])*.55),f=ff,z=2,rate=30)
        one(s,f'mf{i}',small(flat('ornate-mirror'),.7),(357,442-500/1.12),x,400,1.12,f=ff,z=3-1+1,rate=30)
    VX=lambda t:path([(0,3300),(1.5,2330),(2.6,2330),(3.0,2480),(5.6,2480),(6.0,2330),(8,1900)],t)[0]
    s.put('walking-gentleman',0,2150,1230,f=lambda t:D(x=VX(t),y=-30*abs(sin(t*8))*(on(t,0,1.5) or t>5.7)-120*sin(pi*lin(2.75,3.0,t)),turn=3*sin(t*8)*(on(t,0,1.5) or t>5.7)+8*ss(2.8,3.0,t)*(1-ss(5.3,5.6,t))),parts=D(head=lambda t:-5*ss(1.6,1.8,t)*(1-ss(2.6,2.8,t))+5*sin(t*3)),z=8,rate=30)
    s.put('peacock',0,0,1000,(.48,.97),f=lambda t:(lambda u:D(x=VX(t),y=1950,s=max(.02,u+.06*spring(t-6.85,2.4,3)),turn=2*sin(t*20)*on(t,6.8,7.3),show=t>6.6))(ss(6.6,6.85,t)),z=7,rate=30,name='own')
    h=shake((brk,1.0),(3.0,.8));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.02);s.save()

@shot
def hat_crush():
    s=Shot('hat-crush',7.8,.85,(1009,112));asis(s,'depot',k=1.15);MX,MY,MH=1400,2110,1620;H=flat('top-hat').rotate(0);kh=1.2
    F=flat('bowlegged-man');hit=1.25;dn=2.0;po=5.75
    hy=lambda t:path([(.6,-500),(hit,560),(hit+.05,600),(1.75,650),(dn,1880),(99,1880)],t,False)[0] if t<po else 1880
    q=lambda t:1-.80*ss(1.75,dn,t)*(1-ss(po,po+.14,t))+.12*spring(t-po-.14,2.2,3)
    wk=lambda t:ss(3.3,3.4,t)*(1-ss(5.45,5.6,t));wx=lambda t:path([(3.3,0),(4.0,-620),(4.5,-620),(5.5,560)],t)[0]
    s.put('bowlegged-man',MX,MY,MH,f=lambda t:D(x=wx(t)+30*sin(t*2.5)*(t<1),sy=q(t),y=0,turn=4*sin(t*3)*(t<1.1)+5*sin(t*4)*(t>6)-10*beat(t,(.35,),.6)),parts=D(head=lambda t:5*sin(t*4)),z=3,rate=30)
    def hat(t):
        if t<po:w=wk(t);return D(x=MX+wx(t)+(12*sin(t*50)*on(t,1.4,1.75)),y=hy(t)-60*abs(sin(t*13))*w,turn=(mix(-120,0,lin(.6,hit,t)) if t<hit else 0)+7*sin(t*13)*w+6*sin(t*19)*on(t,2.4,3.1),sy=1-.12*pulse(t,hit,7)-.18*pulse(t,dn,7)+.05*sin(t*26)*w)
        u=t-po;return D(x=MX+560+900*u,y=1880-3300*u+2300*u*u,turn=430*u,show=True)
    b=mask('top-hat');one(s,'hat',H,(640,900),0,0,kh,f=hat,z=4,rate=30)
    one(s,'feet',cutpoly(F,[(0,1120),(649,1120),(649,1340),(0,1340)]),(324,1320),MX,MY,MH/1300,f=lambda t:D(x=wx(t),y=-70*abs(sin(t*13))*wk(t),turn=6*sin(t*13)*wk(t),show=dn-.1<t<po),z=5,rate=30)
    s.put('ape-sitting' if 0 else 'duck',MX+wx(8),0,430,f=lambda t:D(y=MY-MH*1.0*q(t)+40-12*abs(sin(t*8)),turn=5*sin(t*6),show=t>po+.03),parts=D(head=lambda t:10*sin(t*9)),z=2+4,rate=30)
    s.put('irish-terrier',2560,2110,620,f=lambda t:D(x=700*(1-ss(2.5,3.0,t))-900*0+0,y=-70*abs(sin(t*12))*(on(t,2.5,3.0) or on(t,4.5,5.5)),turn=-6*beat(t,(3.2,3.55,5.9,6.3),.2),sx=-1),z=6,rate=30)
    dust(s,dn,MX,2100,200,1.2,z=6)
    h=shake((hit,.6),(dn,1.3),(po+.1,.8));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.0);s.save()

@shot
def sew_mountain():
    s=Shot('sew-mountain',8.0,.9,(1010,84));dimbg(s,'old-paper',.42,1,light=(.5,.5,.5,.6));a=tone(fit(src('ga-mountains'),900,680,.3125),1.05,1.05)
    r=random.Random(4);st=[1.0,1.9,2.8,3.7];SY=[430,850,1270,1690]
    gap=lambda t:400-sum(ss(q+.42,q+.62,t)*94 for q in st)+560*ss(6.0,6.15,t)+16*spring(t-6.15,2.4,3)
    pts=[(450+r.uniform(-34,34),y) for y in range(0,700,34)]
    for d,nm in((-1,'L'),(1,'R')):
        im=grey(a);poly=pts+([(0,680),(0,0)] if d<0 else [(900,680),(900,0)]);m=Image.new('L',(900,680),0);ImageDraw.Draw(m).polygon(poly,fill=255);w=m.filter(ImageFilter.MinFilter(11));g=np.where(np.asarray(w)>0,a,.96);im=grey(g,np.asarray(m)/255.)
        one(s,'half'+nm,im,(450,680),1440,2200,3.3,f=(lambda d:lambda t:D(x=d*gap(t)*.5,turn=d*gap(t)*.016))(d),z=3,rate=30)
    pk=lambda t:ss(.2,.5,t)*(1-ss(1.3,1.5,t))
    at(s,'cougar',(395,300),1450,1000,2.0,f=lambda t:D(x=14*sin(t*5),y=700*(1-pk(t)) if t<5 else 700*(1-ss(6.05,6.25,t)),turn=3*sin(t*4),s=1+.22*ss(6.1,6.3,t)+.05*spring(t-6.3,2.4,3)),parts=D(head=lambda t:5*sin(t*6)),z=2,rate=30)
    for i,(q,y) in enumerate(zip(st,SY)):
        pop=6.0+.03*i
        for j,(dy1,dy2) in enumerate(((-70,70),(70,-70))):
            rope(s,f's{i}{j}',(lambda y,dy1:lambda t:(1440-gap(t)*.5-110,y+dy1))(y,dy1),(lambda y,dy2,q,j,pop:lambda t:(lambda A,B,u:(mix(A[0],B[0],u),mix(A[1],B[1],u)))((1440-gap(t)*.5-110,y-dy2),(1440+gap(t)*.5+110,y+dy2),ss(q+.16*j,q+.16+.16*j,t)))(y,dy2,q,j,pop),z=4,th=1.1,show=(lambda q,j,pop:lambda t:q+.16*j<t<pop)(q,j,pop))
        for j in(0,1):one(s,f'cut{i}{j}',ropepic().crop((0,0,150,52)),(75,26),1440,y,1.6,f=(lambda i,j,pop:lambda t:(lambda u:D(x=(-1)**j*(200+700*u),y=-500*u+2000*u*u+(j*2-1)*50,turn=(-1)**j*500*u+30,show=0<u<1.2))(t-pop))(i,j,pop),z=6,rate=30)
    def hn(t):
        p=path([(0,1500,-900),(.7,1500,-300),(1.0,1500,SY[0]),(1.5,1500,SY[0]+40),(1.9,1500,SY[1]),(2.4,1500,SY[1]+40),(2.8,1500,SY[2]),(3.3,1500,SY[2]+40),(3.7,1500,SY[3]),(4.3,1500,SY[3]),(4.9,1500,900),(5.8,1500,850),(6.05,1500,850),(6.35,1500,-1500)],t)
        w=sum(on(t,q,q+.36)*sin((t-q)*2*pi/.36) for q in st);pl=sum(sin(pi*lin(q+.4,q+.66,t)) for q in st);pat=on(t,4.9,5.6)
        return D(x=p[0]+90*w,y=p[1]-60*pl-70*abs(sin(t*9))*pat+30*sin(t*30)*on(t,5.75,6.05),turn=7*w-5*pl+3*sin(t*3))
    H=flat('sewing-hands');H=cutpoly(H,[(625,235),(700,235),(745,360),(850,440),(930,520),(930,670),(280,670),(330,470),(470,330)],True)
    one(s,'hands',H.rotate(180,expand=True),(690,640),0,0,1.45,f=hn,z=7,rate=30)
    h=shake((6.05,1.6));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03);s.save()

@shot
def queen_card():
    s=Shot('queen-card',8.0,.6,(1011,100));dimbg(s,'cloth-check',.95,.9,light=(.5,.5,.8,.95));k=1.72;C=(495,575);X0,Y0=1440,1000;Hn=flat('hand-holding-card')
    card=[(222,172),(778,172),(778,985),(222,985)]
    tl=lambda t:-3+3*sin(t*1.5)+2*sin(t*40)*on(t,1.2,1.5)+3*spring(t-3.9,2,3)
    one(s,'hand',shade(Hn,.92),C,X0,Y0,k,f=lambda t:D(turn=tl(t)),z=1,rate=30)
    Q=flat('queen');half=cutpoly(Q,[(150,0),(860,0),(860,640),(150,640)]);half=small(half,.8);cr_=cutpoly(Q,[(330,0),(780,0),(780,170),(720,200),(400,200),(330,170)]);bare=cutpoly(Q,[(0,0),(960,0),(960,640),(0,640)]);bare=small(cutpoly(bare,[(330,0),(780,0),(780,170),(720,200),(400,200),(330,170)],True),.8);cr_=small(cr_,.8);qk=1.72;pin=(384,512)
    full=small(cutpoly(Q,[(110,0),(880,0),(880,1000),(110,1000)]),.8)
    sh1,sh2,out=1.25,2.35,3.55
    yy=lambda t:-190*ss(sh1,sh1+.12,t)*(1-ss(sh2,sh2+.12,t))+150*ss(sh2,sh2+.12,t)*(1-ss(3.0,3.15,t))-260*ss(3.15,3.3,t)
    def tp(t):
        if t<out:return D(x=X0,y=Y0+yy(t)+6*sin(t*9),turn=tl(t)+4*sin(t*4)*(t<1.2),sx=-1 if on(t,.6,.95) or on(t,1.7,2.1) else 1,sy=1+.05*pulse(t,sh1+.12,6)-.16*pulse(t,sh2+.12,6))
        u=t-out;return D(x=X0+330*u,y=Y0+yy(3.5)-1500*u+3000*u*u,turn=250*u,show=u<1.3)
    one(s,'top',half,pin,0,0,qk*.8,f=lambda t:{**tp(t),'show':t<out},z=3,rate=30);one(s,'fall',bare,pin,0,0,qk*.8,f=lambda t:{**tp(t),'show':out<=t<out+1.2},z=6,rate=30)
    tr=4.35
    one(s,'twin',half,pin,0,0,qk*.8,f=lambda t:D(x=X0,y=Y0+yy(t)*(.9 if t<out else 0)-30*sin(pi*lin(4,4.3,t)),turn=180+tl(t)+4*sin(t*5)*(t<3),sy=1-.12*pulse(t,sh2+.12,6)+.05*pulse(t,sh1,5),show=t<tr),z=2,rate=30)
    one(s,'win',full,(384,800),0,0,1,f=lambda t:(lambda u:D(x=X0,y=Y0+680-120*sin(pi*u),turn=180*(1-u)+tl(t)+4*sin(t*4)*(t>5),s=mix(.9,1.28,u)+.03*spring(t-tr-.35,2.5,3),show=t>=tr,sy=1-.1*pulse(t,6.02,7)))(ss(tr,tr+.35,t)),z=4,rate=30)
    def crn(t):
        u=t-out
        if u<1.5:return D(x=X0+80+40*u,y=Y0-1000-1500*u+1100*u*u if 0 else mix(330,-700,min(1,u*1.6)),turn=300*u)
        v=lin(5.55,6.0,t);w=t-6.0;return D(x=X0+80+tl(t)*8*(w>0),y=mix(-500,735,v*v)-60*max(0,sin(pi*lin(6.0,6.25,t))),turn=mix(-200,8,v)+tl(t)*(w>0)+4*sin(t*4)*(w>0),show=t>5.5)
    one(s,'crown',cr_,(444,160),0,0,1.25,f=lambda t:{**crn(t),'show':t>out and crn(t).get('show',True)},z=7,rate=30)
    s.put('queen',2560,0,900,f=lambda t:(lambda u:D(y=3100-760*u,turn=-14-5*sin(t*11),show=False))(ss(6.7,6.95,t)),z=8)
    one(s,'angry',bare,(384,512),2470,0,1.25,f=lambda t:(lambda u:D(y=3000-860*u,turn=-12+6*sin(t*17)*on(t,6.9,7.7),sx=-1,show=t>6.5))(ss(6.55,6.8,t)),z=8,rate=30)
    h=shake((sh2+.12,.8),(6.0,.6));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.0+.03*ss(1,3,t));s.save()

@shot
def squash_date():
    s=Shot('squash-date',8.0,.85,(1012,110));asis(s,'pumpkin-patch',k=1.15,y=900);SQ=flat('squash');E_=flat('emu');gy=2080
    l1=halo(cutpoly(E_,[(270,665),(375,665),(420,1149),(260,1149)]),14);l2=halo(cutpoly(E_,[(400,650),(490,650),(640,1149),(410,1149)]),14)
    up=lambda t:ss(2.75,3.0,t)+.1*spring(t-3.0,2.4,3);SX=1830
    def sq1(t):
        u=max(0,t-3.75);return D(x=SX+1500*u**1.25,y=gy-430*up(t)-50*abs(sin(t*15))*(u>0),turn=8*sin(t*38)*on(t,2.35,2.75)+5*sin(t*15)*(u>0)-12*ss(3.3,3.5,t)*(1-ss(3.7,3.8,t)))
    def grp(nm,f,k,z,lf,shw,ph=0):
        one(s,nm,SQ,(470,540),0,0,k,f=lambda t:{**f(t),'show':shw(t)},z=z,rate=30)
        for j,(im,p,dx) in enumerate(((l1,(330,680),-120),(l2,(450,665),60))):
            one(s,f'{nm}l{j}',im,p,0,0,k*.98,f=(lambda j,dx:lambda t:(lambda q:D(x=q['x']+dx*k,y=q['y']-40*k,sy=max(.02,lf(t)),turn=34*sin(t*15+ph+pi*j)*(1 if abs(f(t+.02)['x']-f(t-.02)['x'])>6 else 0),show=shw(t) and lf(t)>.03))(f(t)))(j,dx),z=z-1,rate=30)
    grp('sq',sq1,1.12,4,up,lambda t:t<5.4)
    pe=(1.35,1.75,2.15)
    def kw(t):
        w=ss(0,1.1,t);u=max(0,t-4.0);x=mix(-500,830,w)+110*beat(t,pe,.3)-190*ss(2.8,2.95,t)*(1-ss(3.6,3.9,t))+1350*u**1.2
        if t>5.6:v=t-5.6;x=3300-1080*v;return D(x=x,y=gy-46*abs(sin(t*14)),turn=-5*sin(t*14),sx=-1)
        return D(x=x,y=gy-46*abs(sin(t*13))*((t<1.1) or u>0)-190*sin(pi*lin(2.8,3.1,t)),turn=11*beat(t,pe,.3)+5*sin(t*13)*((t<1.1) or u>0)-8*ss(2.8,2.95,t)*(1-ss(3.6,3.9,t)))
    s.put('kiwi',0,0,1020,f=kw,parts=D(head=lambda t:7*beat(t,pe,.3)-6*ss(3.2,3.4,t)*(1-ss(3.7,3.9,t))),z=6,rate=30)
    for i in range(3):grp(f'b{i}',(lambda i:lambda t:(lambda v:D(x=3750+430*i-1080*v,y=gy-150-60*abs(sin(t*17+i*2)),turn=-5*sin(t*17+i),sx=-1))(t-5.6))(i),.55,8,lambda t:1,lambda t:t>5.6,ph=i*2)
    for i in range(6):s.put('photo-smoke-billow',SX-100+0,gy,190,f=(lambda i:lambda t:(lambda u:D(x=300*(i-2.5)*u*1.3,y=-150*u,s=.4+u,show=0<u<1))(lin(2.75,3.4,t)))(i),z=7,rate=30)
    s.cam=lambda t:(1440+30*ss(2.7,3.4,t),1080,1.02);s.save()

@shot
def family_flash():
    s=Shot('family-flash',8.0,.85,(1013,90));dimbg(s,'parlor',1.0,.72,light=(.5,.5,.85,.95));G,B,E_=flat('walking-gentleman'),flat('belle'),flat('emu')
    cu=dict(g=(G,[(180,0),(395,0),(395,215),(340,300),(235,300),(180,215)],(288,285),1.36,(700,2060),(288,1320),1.0),b=(B,[(310,20),(490,20),(490,185),(440,203),(352,203),(310,170)],(398,195),1.62,(1490,2140),(480,805),1.0),e=(E_,[(640,0),(930,0),(930,140),(815,260),(690,250),(660,200)],(752,245),1.42,(2060,2060),(430,1113),1.0))
    FL=(1.35,2.95,4.55,6.25);own_=[dict(g='g',b='b',e='e'),dict(g='e',b='g',e='b'),dict(g='b',b='e',e='g'),dict(g='g',b='b',e='e')]
    who=lambda t:sum(t>=q+.03 for q in FL)
    def sway(b,t):
        n=who(t);q=FL[n-1] if 0<n<4 else -9;j=pulse(t,q+.45,2.6) if n else 0;return 2.2*sin(t*2.2+dict(g=0,b=2,e=4)[b])+5*j*sin(t*30),-70*sin(pi*lin(q+.45,q+.7,t)) if 0<n<4 else 0
    zb=dict(g=2,b=5,e=3)
    for b,(im,poly,neck,k,(X,Y),foot,_) in cu.items():
        one(s,'body'+b,cutpoly(im,poly,True),foot,X,Y,k,f=(lambda b:lambda t:D(turn=sway(b,t)[0]*.5,y=sway(b,t)[1]))(b),z=zb[b],rate=30)
        def npos(t,b=b,neck=neck,foot=foot,k=k,X=X,Y=Y):a=math.radians(sway(b,t)[0]*.5);dx,dy=(neck[0]-foot[0])*k,(neck[1]-foot[1])*k;return X+dx*cos(a)-dy*sin(a),Y+sway(b,t)[1]+dx*sin(a)+dy*cos(a)
        for h_,(im2,poly2,neck2,k2,_,_,_) in cu.items():
            if h_!=b and all(o[b]!=h_ for o in own_):continue
            ks=dict(g=1.45,b=2.1,e=1.55)[h_]*(1 if b!='b' else .9)
            one(s,f'hd{b}{h_}',cutpoly(im2,poly2),neck2,0,0,ks if h_!=b else k2,f=(lambda b,h_,npos:lambda t:(lambda n:D(x=npos(t)[0],y=npos(t)[1]+6,turn=sway(b,t)[0]*1.6+9*(ss(FL[n-1]+.25,FL[n-1]+.4,t)-2*ss(FL[n-1]+.6,FL[n-1]+.75,t)+ss(FL[n-1]+1.0,FL[n-1]+1.15,t) if 0<n<4 else 0),sx=-1 if (h_=='g')*0 else 1,show=(own_[n%4 if n<4 else 0][b]==h_)))(who(t)))(b,h_,npos),z=zb[b]+1,rate=30)
    wh=Image.new('RGBA',(8,6),(250,250,250,255))
    for i,q in enumerate(FL):one(s,f'fl{i}',wh,(4,3),1440,1080,400,f=(lambda q:lambda t:D(show=q<=t<q+.1))(q),z=20,rate=30)
    s.put('magic-lantern',2700,2200,900,f=lambda t:D(sy=1-.06*sum(pulse(t,q,7) for q in FL),sx=-1),z=9,rate=30)
    for i,q in enumerate(FL):puff(s,'photo-smoke-billow',q+.1,2790,1330,330,-90,-380,1.2,1.6,z=10,flip=i%2==0)
    s.put('sparrow-singing' if 0 else 'canada-goose',2060,0,480,f=lambda t:D(y=-1500,show=False),z=0) if 0 else None
    em=cu['e'];one(s,'out',cutpoly(E_,em[1]),em[2],2060+(752-430)*1.42,2060+(245-1113)*1.42+6,em[3],f=lambda t:D(x=60*ss(7.1,7.25,t),turn=5*sin(t*9)+14*spring(t-7.25,2.4,3),show=t>7.1),z=13,rate=30)
    # the last picture is not like the others
    fr=flat('frame-rococo');fr=small(fr,.62);one(s,'frame',fr,(fr.width/2,fr.height/2),1400,0,1,f=lambda t:(lambda v:D(y=mix(-1500,1130,v*v)-50*max(0,sin(pi*lin(7.0,7.2,t))),s=2.65,sx=1.04,turn=2.5*spring(t-7.0,2,3),show=t>6.55))(lin(6.55,7.0,t)),z=12,rate=30)
    s.put('chick-hatching',1500,0,330,f=lambda t:D(y=1000,show=False),z=0) if 0 else None
    h=shake(*[(q,.35) for q in FL],(7.0,1.0));s.cam=lambda t:(1420+h(t)[0],1080+h(t)[1],1.0);s.save()

@shot
def telescope_loop():
    s=Shot('telescope-loop',8.0,.8,(1014,116));dimbg(s,'boards',.95,.95,rot=1,floor='boards',fy=1850,light=(.5,.45,.85,.95))
    wh=flat('ships-wheel');ringc=(667,668);ring=disc(wh,ringc,478);ri=np.asarray(ring.getchannel('A')).copy();Y,X_=np.mgrid[0:ri.shape[0],0:ri.shape[1]];ri[np.hypot(X_-667,Y-668)<262]=0;ring.putalpha(Image.fromarray(ri));ring=small(ring,.7)
    PL,PR=(420,800),(2420,800);kr=.92
    for i,(x,y) in enumerate((PL,PR)):
        sea=disc(photo('beach-waves',480,480,.45,x=200*i+100,y=-20,gain=1.0),(240,240),228);one(s,f'sea{i}',sea,(240,240),x,y,1.2,z=0)
        one(s,f'ring{i}',ring,(667*.7,668*.7),x,y,kr/.7,f=lambda t:D(turn=0),z=7)
    LX,LY,LH=1330,2130,1650;k=LH/1300;T=flat('telescope-lady');tp=[(500,60),(796,60),(796,200),(500,200)];tube=cutpoly(T,[(560,60),(796,60),(796,195),(560,195)]);lady=cutpoly(T,[(585,60),(796,60),(796,195),(585,195)],True)
    e1,e2,tap,tu,sq=1.0,2.1,3.2,4.0,6.0
    out=lambda t:ss(e1,e1+.7,t)*(1-ss(7.3,7.8,t)*0);ly=LY-LH+(128-20)*k
    face=lambda t:-1 if t>tu else 1
    s_=lambda t:path([(tu-.12,1),(tu,.05),(tu+.12,-1)],t)[0] if tu-.12<t<tu+.12 else face(t)
    jp=lambda t:-90*sin(pi*lin(tap,tap+.3,t))-60*sin(pi*lin(tap+.45,tap+.7,t))
    lt=lambda t:2*sin(t*2.5)+14*ss(sq,sq+.1,t)*(1-ss(7.0,7.4,t))-5*ss(tap,tap+.1,t)*(1-ss(tap+.5,tap+.7,t))
    one(s,'lady',lady,(397,1320),LX,LY,k,f=lambda t:D(sx=s_(t),y=jp(t),turn=lt(t),x=70*ss(sq,sq+.1,t)),z=5,rate=30)
    def eye(t):A_=math.radians(lt(t));dx,dy=(575-397)*k*s_(t),(128-1320)*k;return LX+70*ss(sq,sq+.1,t)+dx*cos(A_)-dy*sin(A_),LY+jp(t)+dx*sin(A_)+dy*cos(A_)
    ex=LX+(575-397)*k
    L0=(775-565)*k
    # the tube that goes into the right window, and comes out of the left one
    one(s,'tube',tube,(565,128),0,0,k,f=lambda t:D(x=eye(t)[0],y=eye(t)[1],turn=lt(t) if t>tu-.1 else math.degrees(math.atan2(PR[1]-20-eye(t)[1],PR[0]-eye(t)[0]))*ss(e1,e1+.7,t)+lt(t)*(1-ss(e1,e1+.7,t)),sx=s_(t)*(1+ (PR[0]-eye(t)[0]-L0+60)/L0*out(t)*(t<tu-.1)*1.0+(0 if t<tu else .0))),z=4,rate=30)
    le=lambda t:path([(0,0),(e2,0),(2.8,620),(tap,470),(tap+.1,700),(tap+.35,560),(tap+.5,700),(4.4,560),(5.2,360),(7.9,380)],t)[0]
    one(s,'tube2',tube,(565,128),0,0,k*1.05,f=lambda t:D(x=PL[0]-80,y=PL[1]+(ly-PL[1])*.7*ss(e2,2.8,t),sx=max(.02,le(t)/(L0*1.05)*1.0+.0),turn=3*sin(t*4),show=t>e2),z=6,rate=30)
    lens=lambda t:(PL[0]-80+max(20,le(t)),PL[1]+(ly-PL[1])*.7)
    drops(s,'dr',14,lambda i,t:(lambda u:D(x=lens(t)[0]+(700+60*(i%5))*u,y=lens(t)[1]-120*(i%3)*u+900*u*u,turn=-80+50*u,show=0<u<.55 and t<7.6))(((t-sq-.04*i)%.55) if t>sq+.04*i else -1),.85,z=8)
    s.put('sprat' if 0 else 'smelt',0,0,150,'mid',f=lambda t:(lambda u:D(x=lens(t)[0]+1050*u,y=lens(t)[1]-300*u+1500*u*u,turn=70*u,sx=-1,show=0<u<1.1))(t-6.55),z=9,rate=30)
    h=shake((tap+.1,.4),(sq,.5));s.cam=lambda t:(1430+h(t)[0],1080+h(t)[1],1.0);s.save()

@shot
def iron_capybara():
    s=Shot('iron-capybara',7.8,.9,(1015,94));dimbg(s,'kitchen',1.05,.7,light=(.5,.5,.85,.95),x=60);ty=1760
    a=tone(fit(src('cloth-stripes'),960,170,.3),.9,.8);a[:10]=.95;a[10:14]*=.4;one(s,'board',grey(np.clip(a,0,1)),(480,0),1440,ty,3.2,z=1)
    CX=1330;p1,p2=1.5,2.9;pop=5.9
    ix=lambda t:path([(0,3500),(.7,3100),(1.2,2700),(2.2,250),(2.75,250),(3.65,2560),(4.2,2560),(5.0,2450),(pop,2450),(pop+.35,3700)],t)[0]
    fl=lambda t:1-.60*ss(1.42,1.95,t)-.28*ss(2.95,3.35,t)
    def cap(t):
        q=fl(t);inf=ss(pop-.02,pop+.16,t)*1.4+.12*spring(t-pop-.16,2.2,2.6);hc=sum(sin(pi*lin(b,b+.22,t)) for b in(4.4,4.85,5.25,5.6));yy=q+.42*hc*(t<pop)+inf*1.0
        return D(sy=max(.05,yy),sx=(1+.95*(1-q))*(1-.42*ss(pop-.02,pop+.16,t))+.05*sin(t*28)*on(t,1.0,1.4),x=-60*ss(1.4,2,t)*(1-ss(3,3.5,t)),y=-120*sin(pi*lin(pop+.05,pop+.4,t)),turn=2*sin(t*31)*on(t,.8,1.35)+3*sin(t*5)*(t>pop+.4))
    s.put('capybara',CX,ty+8,640,f=cap,parts=D(head=lambda t:5*sin(t*4)*(t<1.2 or t>pop+.2)),z=3,rate=30)
    lift=lambda t:640*fl(t)*max(0,1-abs(ix(t)-CX)/900)
    def ir(t):
        u=max(0,t-pop);ov=min(1,max(0,1-(abs(ix(t)-CX)/1000)**3));return D(x=ix(t)+400*u,y=ty+12-640*fl(t)*ov*(t<4.0)-900*u+1500*u*u,turn=(9*ov*(t<2.3)-6*ov*(2.7<t<4))+500*u*.6+2*sin(t*24)*(on(t,1.3,2.2) or on(t,2.9,3.6)),show=t<pop+1.2)
    s.put('flat-iron-electric',0,0,860,f=ir,z=5,rate=30)
    for i,q in enumerate((1.45,1.6,1.75,1.9,2.05,3.0,3.15,3.3,3.45)):puff(s,'photo-smoke-billow',q,ix(q),ty-60,260,300*(1 if i<5 else -1),-420,.9,1.4,z=6,flip=i%2==0)
    s.put('goldfinch',2150,ty,250,f=lambda t:D(x=0,y=-70*beat(t,(4.45,4.9,5.3),.25)-1500*max(0,t-pop),turn=5*sin(t*6)-30*max(0,t-pop),show=on(t,3.95,6.9),s=1),z=4,rate=30) if 0 else None
    h=shake((pop,1.3));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.02);s.save()

@shot
def chess_horse():
    s=Shot('chess-horse',8.0,.5,(1016,128));q=740;ox,oy=330,340
    Lt=photo('boards',120,120,.3,gain=.86,con=.7);Dk=photo('boards',120,120,.3,x=60,gain=.3)
    cen=lambda c,r:(ox+q*c,oy+q*r)
    hole={(2,0):3.35};
    for r in range(3):
        for c in range(4):
            f=(lambda c,r:lambda t:(lambda u:D(s=max(.02,1-ss(0,.35,u)*.98) if u>0 else 1,turn=60*max(0,min(u,.4)),show=u<.4))(t-hole[(c,r)] if (c,r) in hole else -1))(c,r)
            one(s,f'sq{c}{r}',(Lt if (c+r)%2==0 else Dk),(60,60),*cen(c,r),q/120,f=f,z=1,rate=30)
    one(s,'under',Image.new('RGBA',(16,12),(8,8,8,255)),(8,6),1440,1080,200,z=0)
    def lp(t,a,b,A,B,h=380):u=lin(a,b,t);return mix(A[0],B[0],ss(0,1,u)),mix(A[1],B[1],ss(0,1,u))-h*sin(pi*u)*(0<u<1)
    G=335
    def hs(t):
        # an L each time: (1,3) to (2,1), to (4,2)
        A,B,C_=cen(0,2),cen(1,0),cen(3,1)
        if t<2.2:p=lp(t,1.0,1.5,A,B)
        else:p=lp(t,4.9,5.4,B,C_)
        return D(x=p[0],y=p[1]+G,turn=-8*beat(t,(1.0,4.9),.5)+2*sin(t*3)+4*sin(t*26)*on(t,.6,1.0),sy=1-.16*land(t,1.5,7)-.16*land(t,5.4,7))
    s.put('horse-foot-raised',0,0,880,f=hs,z=5,rate=30)
    def ft(t):
        u=lin(1.45,1.95,t);A=cen(1,0);return D(x=A[0]+1500*u,y=A[1]+G-700*sin(pi*u*.7)-300*u,turn=500*u,show=u<1)
    s.put('bullfrog',0,0,560,f=ft,z=6,rate=30)
    def qn(t):
        A,B=cen(3,0),cen(2,0);u=ss(2.7,3.1,t);w=max(0,t-3.5);return D(x=mix(A[0],B[0],u),y=mix(A[1],B[1],u)+310,s=max(.03,1-1.6*w**.9) if w else 1,turn=5*sin(t*3)*(w==0)+400*w,show=w<.6,sy=1+.1*on(t,3.36,3.5))
    s.put('queen',0,0,800,f=qn,parts={},z=4,rate=30)
    s.put('belfry',*[v+(320 if i else 0) for i,v in enumerate(cen(3,1))],820,f=lambda t:(lambda u:D(turn=86*ss(0,.3,u)+1.5*sin(t*30)*on(t,4.9,5.4),x=230*ss(0,.3,u)+1500*max(0,u-.45),y=-40*ss(0,.3,u),show=u<1.3))(t-5.4),z=4,rate=30)
    # the small one goes all the way and gets the crown
    hop=(1.9,2.6,3.9,4.5)
    def pn(t):
        p=cen(1,2);y=p[1]
        for i,a in enumerate((2.1,5.75)):y-=q*ss(0,1,lin(a,a+.3,t))
        z_=sum(sin(pi*lin(a,a+.3,t)) for a in(2.1,5.75));return D(x=p[0],y=y+250-200*z_,sy=1-.2*sum(land(t,a+.3,7) for a in(2.1,5.75))+.05*sin(t*8),turn=3*sin(t*4))
    s.put('frog',0,0,580,f=pn,z=6,rate=30)
    s.put('royal-crown',0,0,380,f=lambda t:(lambda v,g:D(x=cen(1,0)[0]+0,y=mix(-700,cen(1,0)[1]-110,v*v),turn=mix(-90,0,v)+8*sin(t*21)*(t>7.0),show=t>6.2,sy=1-.2*land(t,6.65,6)))(lin(6.25,6.65,t),0),z=7,rate=30)
    dust(s,3.4,*cen(2,0),170,1.0,z=3)
    h=shake((1.5,.8),(3.4,.7),(5.4,1.0),(6.65,.6));s.cam=lambda t:(1440+h(t)[0]-0,1080+h(t)[1],1.0);s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:
        try:W[n]()
        except Exception as e:import traceback;print('FAIL',n);traceback.print_exc(limit=-2)

from s6lib import *

@shot
def door_eye():
    s=Shot('door-eye',7.2,.03,(611,100));k=1.36;ox,oy=1500-626*k,2030-1438*k;X=lambda p:ox+p*k;Y=lambda p:oy+p*k
    room(s,tone(fit(src('leaves-ground'),1440,1080,.5),.62,.8),tone(fit(src('boards-slant'),1440,1080,.6),.62),fy=1840,holes=[[(X(390),Y(455)),(X(882),Y(455)),(X(882),Y(1435)),(X(390),Y(1435))]],light=(.5,.5,.5,.75))
    at(s,'door-frame',(626,1438),1500,2030,k,z=3)
    kn=(.45,.75,1.05);o1,c1,o2,c2,o3,c3=1.45,3.35,4.15,5.35,6.0,6.45
    op=lambda t:max((ss(a,a+.22,t)*(1-ss(b-.12,b,t)))*m for a,b,m in((o1,c1,1),(o2,c2,1),(o3,c3,.55)))+.03*spring(t-o1-.22,3,5)
    hit=shake((c1,1.3),(c2,1.6),(c3,.8),*[(q,.15) for q in kn])
    at(s,'door-leaf',(502,484),X(879),Y(927),k,f=lambda t:D(sx=1-.86*op(t),x=hit(t)[0]*.3),z=4,rate=30)
    look=lambda t:path([(o1,210),(1.9,210),(2.1,-230),(2.45,-230),(2.6,-60),(3.3,-60)],t)[0]
    bl=lambda t:1-.93*(sin(pi*lin(2.78,2.98,t))+sin(pi*lin(3.04,3.2,t)))
    s.put('eye-round',X(640),Y(900),600*k*.62,'mid',f=lambda t:D(x=look(t),y=20*sin(t*3)+30*ss(2.45,2.6,t),sy=bl(t),s=1+.12*ss(2.45,2.6,t),show=on(t,o1-.05,c1)),z=1,rate=30)
    tg=flat('tongue');b=tg.getbbox();tg=fade(cutpoly(tg,[(0,400),(637,400),(637,1118),(0,1118)]),400,620,'y')
    L=lambda t:ss(4.45,4.75,t)*(1-ss(4.98,5.25,t));tip=lambda t:X(760)-L(t)*1500
    one(s,'tongue',tg,(318,430),X(800),Y(1010),1.9,f=lambda t:D(turn=90+7*sin(t*22)*(1-ss(4.7,4.8,t)),sy=.05+1.13*L(t),sx=.8+.25*L(t),show=on(t,4.4,5.3)),z=6,rate=30)
    lean=lambda t:sum(9*pulse(t,q,11) for q in kn)
    def man(t):
        g=D(turn=lean(t)-9*ss(1.55,1.7,t)*(1-ss(2.6,2.9,t))+3*sin(t*24)*on(t,2.5,3.3),x=-150*ss(1.6,1.8,t)+110*ss(3.6,3.95,t),y=-150*sin(pi*lin(1.58,1.82,t))-14*abs(sin(t*20))*on(t,3.6,3.95),**sq(.12*land(t,1.82,8)))
        if t>4.75:
            u=ss(4.98,5.25,t);g.update(x=mix(g['x'],820,u),y=-260*ss(4.75,4.98,t)-300*u,turn=-20-70*u,s=1-.35*u,show=t<5.24)
        return g
    s.put('preacher',620,2070,1080,f=man,parts=D(arm=lambda t:-10*sum(pulse(t,q,11) for q in kn)),z=7,rate=30)
    s.put('old-boots',X(640),2070,330,f=lambda t:(lambda u:D(x=-800*u,y=arc(u,520)-300*(1-u),turn=-720*u if u<1 else 12*abs(sin((t-6.75)*13))*on(t,6.75,7.2),show=t>6.12,**sq(.25*land(t,6.6,7))))(lin(6.12,6.6,t)),z=8,rate=30)
    dust(s,c1,X(640),2060,170,1.2);dust(s,c2,X(640),2060,200,1.5);dust(s,6.6,X(640)-800,2080,120,.7,z=9)
    s.cam=lambda t:(1440+hit(t)[0],1080+hit(t)[1],1.05+.09*ss(1.5,2.6,t)*(1-ss(c1-.1,c1,t)));s.save()

@shot
def coffin_oven():
    s=Shot('coffin-oven',7.6,.1,(666,120));s.bg('graveyard-night',quiet=False,depth=.5,scale=1.25);k=1.62;X0,Y0=330,1010
    c=flat('coffin');lid=[(0,0),(1400,0),(1400,295),(1120,378),(0,222)];o=1.7;cl=6.1
    up=lambda t:.06*abs(sin(t*19))*(on(t,.35,.8)+on(t,1.05,1.5))+ss(o,o+.3,t)*(1-ss(cl-.14,cl,t))+.08*spring(t-o-.3,2.4,3)+.3*sin(pi*lin(6.95,7.35,t))
    hit=shake((cl,1.6),(o+.2,.5),(7.35,.4))
    fx=lambda x:X0+x*k;fy=lambda y:Y0+y*k
    one(s,'box',cutpoly(c,lid,True),(20,430),fx(20),fy(430),k,z=4,rate=30)
    one(s,'lid',cutpoly(c,lid),(20,200),fx(20),fy(200),k,f=lambda t:D(turn=-36*up(t),y=-40*min(1,up(t))),z=1,rate=30)
    one(s,'inside',ink(cutpoly(c,[(30,215),(1120,372),(1390,290),(1390,340),(1120,430),(30,290)]),.03),(20,200),fx(20),fy(200),k,f=lambda t:D(show=t>.3),z=0)
    rise=lambda t:ss(o+.2,o+.75,t)*(1-ss(cl-.4,cl-.08,t))+.06*spring(t-o-.75,2,3)
    s.put('chef-tray',1500,1610,1350,f=lambda t:D(sy=max(.05,rise(t)),turn=3*sin(t*5)*rise(t),show=on(t,o+.1,cl)),parts=D(head=lambda t:5*sin(t*5+1)),z=3,rate=30)
    H=(('hand-grip-up',560,2.7,900,False),('hand-two-fingers',2560,3.0,880,True),('hand-grip-up',2050,3.3,760,True),('hand-two-fingers',1080,3.55,720,False))
    for i,(n,x,t0,h,fl) in enumerate(H):
        got=4.35+.33*i
        s.put(n,x,2240,h,f=(lambda i,t0,got,h:lambda t:D(y=h*(1-ss(t0,t0+.25,t))-70*spring(t-got,2,4)+h*ss(cl+.35+.1*i,cl+.8+.1*i,t),turn=8*sin(t*7+i)*on(t,t0,got)+3*sin(t*3+i),show=t>t0))(i,t0,got,h),z=8+i%2,flip=fl,rate=30)
        def bun(t,i=i,x=x,h=h,got=got):
            u=lin(got-.45,got,t);tx,ty=x+(30 if i%2 else 60)*(1 if i in(0,3) else -1),2240-h-40
            return D(x=mix(1500,tx,u),y=mix(1150,ty,u)+arc(u,420)-70*spring(t-got,2,4)+h*ss(cl+.35+.1*i,cl+.8+.1*i,t),turn=360*u*(1 if i%2 else -1),show=t>got-.45)
        s.put('bread-loaf',0,0,190,'mid',f=bun,z=11,rate=30)
    for i in range(7):puff(s,'photo-smoke-billow',o+.15+i*.5,1300+(i*173)%500,900,260,(-1)**i*160,-420,1.4,1.4,z=2,flip=i%2==0)
    dust(s,cl,1500,2080,260,2.2,z=9)
    s.put('bread-loaf',0,0,200,'mid',f=lambda t:(lambda u:D(x=mix(1500,2350,u),y=mix(1300,2000,u)+arc(u,650),turn=500*u if u<1 else 500,show=t>7.0))(lin(7.0,7.6,t)),z=11,rate=30,name='last')
    s.cam=lambda t:(1440+hit(t)[0],1080+hit(t)[1]+30*ss(o,o+.5,t)*0,1.03+.05*ss(0,1.6,t)-.05*ss(o,o+.4,t));s.save()

@shot
def hand_dog():
    s=Shot('hand-dog',7.8,.05,(618,110));k=1.2;ox,oy=1440-1276*k,2260-2475*k;C=(1440,1010)
    a=tone(fit(src('old-paper'),1400,1400,.6),1.0,.9)*vig(1400,1400,.5,.5,.6,.75);b=tone(fit(src('boards-slant'),1440,1080,.7),.22)*vig(1440,1080,.5,.5,.3,.7)
    one(s,'back',grey(b),(720,540),1440,1080,K,z=0)
    fl=lambda t:1+.004*sin(t*31)
    one(s,'light',disc(grey(a),(700,700),690),(700,700),*C,1.16,f=lambda t:D(s=fl(t)),z=1)
    h=flat('hand-fingers-up');jaw=[(780,520),(900,560),(1010,640),(1120,745),(1200,790),(1180,880),(900,880),(700,760)]
    h1=2.75;out=4.35;gz=4.9;bk=(.55,.95,1.35,2.15,2.4)
    op=lambda t:max(sin(pi*lin(q,q+.24,t)) for q in bk)
    pc(s,'dog',[('up',ink(cutpoly(h,jaw,True)),(300,560),1),('jaw',ink(cutpoly(h,jaw)),(800,600),0,'up')],(100,900),760,1840,1.2,f=lambda t:D(x=-900*(1-ss(0,.35,t))-1300*ss(h1-.15,h1+.1,t),y=-40*op(t),turn=-6*op(t)+2*sin(t*4),show=t<h1+.1),parts=D(jaw=lambda t:22*op(t)),z=2,rate=30)
    bird=ink(flat('hands-open'))
    fly=lambda t:path([(h1,1440,1500),(3.2,1440,1050),(3.6,1440,980),(out,2300,420),(gz,3500,-300)],t)
    one(s,'bird',bird,(640,560),0,0,1.0,f=lambda t:D(x=fly(t)[0],y=fly(t)[1]+50*sin(t*15),sx=.78+.26*sin(t*15),turn=6*sin(t*4)+14*ss(3.6,out,t),show=on(t,h1,gz)),z=2.5 and 3,rate=30)
    B=4.95;s.put('grizzly-bear',C[0],C[1],10,'mid',f=lambda t:D(show=False)) if 0 else None
    big=ink(flat('scotch-terrier').transpose(Image.FLIP_LEFT_RIGHT));ear=ss
    at(s,'theatre-front',(1276,2475),1440,2260,k,z=6)
    lf=ink(flat('elephant').transpose(Image.FLIP_LEFT_RIGHT));w,q=lf.size;bb=lf.getbbox();kk=1500/(bb[2]-bb[0])
    one(s,'beast',lf,((bb[0]+bb[2])/2,bb[3]),1440,1760,kk,f=lambda t:D(y=1500*(1-ss(B,B+.7,t)),turn=5*sin(t*4)*ss(B,B+.5,t),show=on(t,B,7.0),x=0),z=2,rate=30)
    dg=lambda t:path([(1.5,3300),(1.95,2150),(out-.3,2150),(out+.2,2330),(B+.55,2330),(B+.95,3700)],t)[0]
    db=(2.6,3.0,3.35)
    s.put('scotch-terrier',0,2085,620,f=lambda t:D(x=dg(t),y=-60*abs(sin(t*16))*(on(t,1.5,1.95)+on(t,B+.55,B+1))-240*sin(pi*lin(out-.25,out+.2,t))-50*max(sin(pi*lin(q,q+.2,t)) for q in db),turn=-10*max(sin(pi*lin(q,q+.2,t)) for q in db)+2.5*sin(t*40)*on(t,B+.1,B+.55),sx=1 if t<B+.5 else -1),parts=D(tail=lambda t:9*sin(t*22),head=lambda t:-7*max(sin(pi*lin(q,q+.2,t)) for q in db)-7*ss(3.4,out,t)*(t<B+.5)),z=8,flip=True,rate=30)
    for d in(-1,1):s.put('hand-fingers-up',1440+d*680,2700,980,f=(lambda d:lambda t:D(y=-560*ss(6.55,6.85,t)-40*abs(sin((t-6.9)*9))*(t>6.9),turn=-d*6*sin((t-6.9)*9)*(t>6.9),show=t>6.5))(d),z=9,flip=d>0,rate=30)
    s.cam=lambda t:(1440,1080,1.02+.03*ss(0,2,t)+.03*ss(B,B+.6,t));s.save()

@shot
def frame_tilt():
    s=Shot('frame-tilt',7.4,.2,(605,96));k=.98;C=(1300,1000);P=(866,930)
    room(s,tone(fit(src('cloth-stripes'),1440,1080,.42,1),.55,.45,.42),tone(fit(src('boards-slant'),1440,1080,.6),.5),fy=1880,light=(.45,.42,.45,.8))
    t0=2.75;tilt=lambda t:-3-0*t+19*ss(t0,t0+.18,t)+3*spring(t-t0-.18,2,2.6)+(1.2*sin(t*8)*on(t,2.2,t0))
    def loc(px,py,t):a=math.radians(tilt(t));dx,dy=(px-P[0])*k,(py-P[1])*k;return C[0]+dx*cos(a)-dy*sin(a),C[1]+dx*sin(a)+dy*cos(a)
    sea=grey(tone(src('beach-waves')[330:1190,300:1600],1.05));S=lambda t:D(turn=tilt(t))
    one(s,'sea',sea,(sea.width/2,sea.height/2),C[0]+0,loc(866,1018,0)[1],k*.98,f=lambda t:D(turn=tilt(t),x=loc(866,1018,t)[0]-C[0],y=loc(866,1018,t)[1]-loc(866,1018,0)[1]),z=3)
    at(s,'frame-rococo',P,*C,k,f=S,z=5,rate=30)
    drop=3.45;fl=4.15
    def ship(t):
        px=mix(560,820,lin(0,t0,t));u=lin(t0+.1,drop,t)**2;x,y=loc(px+760*u,1070+12*sin(t*5),t);r=tilt(t)
        if t>=drop:v=lin(drop,fl,t);x,y=mix(x,2380,v),mix(y,1890,v*v);r=mix(r,55,sin(pi*min(1,v*.9)))
        if t>fl:g=t-fl;x=2380-1250*ss(fl+.3,7.4,t);y=1890+26*sin(t*5);r=6*sin(t*4)+14*spring(g,1.3,2)
        return D(x=x,y=y,turn=r,s=1+.75*ss(drop,fl,t)+.35*ss(fl+.3,7.2,t),sx=1 if t<fl+.35 else -1)
    s.put('passenger-liner',0,0,430,(.5,.93),f=ship,z=4,rate=30)
    n=s.cast[-1]['name'];q=s.cast[-1]['_'];s.cast[-1]['_']=q[:4]+((lambda f:lambda t:{**f(t),'show':t<t0+.25})(ship),)+q[5:]
    s.put('passenger-liner',0,0,430,(.5,.93),f=lambda t:{**ship(t),'show':t>=t0+.25},z=7,rate=30,name='ship2')
    corner=lambda t:loc(1440,1420,t)
    s.put('photo-waterfall',0,0,1250,(.12,.0),f=lambda t:D(x=corner(t)[0]-330,y=corner(t)[1]-170,sy=ss(t0+.2,t0+.75,t),sx=1.1+.06*sin(t*23),turn=8,show=t>t0+.2,s=1),z=6,rate=30)
    lev=lambda t:620*(1-ss(t0+.7,4.6,t))-60*ss(4.6,7.4,t)
    for i,(n,z,y,h) in enumerate((('photo-sea-gale',6,1770,620),('photo-sea-swell',8,1960,560))):
        for j in range(3):s.put(n,1440+(j-1)*(1480 if i==0 else 1500),y,h if 0 else None,'top',f=(lambda i,j:lambda t:D(y=lev(t)+22*sin(t*2.4+i*2),x=(60 if i else -60)*sin(t*1.2+i)))(i,j),z=z,flip=j==1);m=s.cast[-1];q=list(m['_']);b=mask(n);q[2]=1520/(b[2]-b[0]);m['_']=tuple(q)
    s.put('splash-open-crown',2380,1960,620,f=lambda t:D(s=.3+1*lin(fl,fl+.2,t),y=500*lin(fl+.3,fl+.7,t),show=on(t,fl,fl+.7)),z=9,rate=30)
    s.put('hand-pinch-cuff',0,0,900,(.98,.42),f=lambda t:(lambda p:D(x=p[0],y=p[1],turn=-10+14*ss(t0,t0+.18,t)-10*ss(4.8,5.0,t)*0,show=t>1.4))((lambda w,q:(mix(q[0]+1500,q[0],w),mix(q[1]-500,q[1],w)))(ss(1.5,2.2,t)*(1-ss(t0+.5,t0+1.0,t)),loc(1690,560,min(t,t0+.5)))),z=9,flip=True,rate=30)
    s.cam=lambda t:(1440+60*ss(0,2,t)*(1-ss(3,4,t)),1080,1.04+.05*ss(0,2.4,t)*(1-ss(3,3.8,t)));s.save()

@shot
def frame_crow():
    s=Shot('frame-crow',7.4,.05,(647,104));room(s,tone(fit(src('cloth-check'),1440,1080,.55),.8,.9),tone(fit(src('boards-slant'),1440,1080,.6),.6),fy=1890,light=(.5,.45,.4,.75))
    k=1.02;A0=(820,930);L=lambda px,py:(A0[0]+(px-696)*k,A0[1]+(py-844)*k)
    r0=2.0;g=2.75;bk=3.35;sl=5.0;sw=lambda t:-26*math.exp(-1.5*max(0,t-sl))*sin(8.4*max(0,t-sl)) if t>sl else 0
    piv=(A0[0],A0[1]-900)
    def hang(x,y,t):a=math.radians(sw(t));dx,dy=x-piv[0],y-piv[1];return piv[0]+dx*cos(a)-dy*sin(a),piv[1]+dx*sin(a)+dy*cos(a)
    def ride(X,Y):return lambda t:D(x=hang(X,Y,t)[0]-X,y=hang(X,Y,t)[1]-Y,turn=sw(t))
    bw,bh=1000,1260;pb=tone(fit(src('sky-dusk'),bw,bh,.7),1.25)*np.linspace(.12,1.1,bw)[None,:]
    one(s,'night',grey(pb),(500,630),*A0,k,f=ride(*A0),z=3,rate=30);at(s,'frame-leaves',(696,844),*A0,k,f=ride(*A0),z=4,rate=30)
    B0=(2130,1000);kb=1.22
    one(s,'still',disc(grey(tone(fit(src('old-paper'),900,640,.4),.55)),(450,320),420,300),(450,320),*B0,kb*.98,z=3)
    at(s,'frame-oval',(672,495),*B0,kb,f=lambda t:D(turn=4*spring(t-g,3,3)),z=6,rate=30)
    ck=flat('cake-and-pie');cp=[(0,0),(668,0),(668,330),(600,420),(560,573),(0,573)];kc=.62;P0=(B0[0]-20,B0[1]+20)
    one(s,'pie',cutpoly(ck,cp,True),(632,286),*P0,kc,z=5)
    # crow: head, and a neck made of its own feathers
    cr=flat('crow-face');kn=1.12;J=[(300,430),(620,440),(1164,330),(1164,480),(300,560)]
    nn=cr.crop((90,60,230,600)).resize((900,540),Image.LANCZOS)
    ex=lambda t:ss(r0,g,t)*(1-ss(g+.12,bk+.2,t));beak=lambda t:14*(ss(r0+.2,g-.1,t)*(1-ss(g-.04,g+.03,t)))+8*max(0,sin(t*17))*on(t,bk+.4,4.7)
    hx=lambda t:(A0[0]-120+640*ex(t)-60*ss(1.2,r0,t)*(1-ss(r0,r0+.2,t)),A0[1]+20*sin(t*3)-60*sin(pi*ex(t)))
    def crow(t):
        x,y=hx(t);q=hang(x,y,t);return D(x=q[0],y=q[1],turn=sw(t)+(5*sin(t*3) if t<r0 else 0)+8*spring(t-g-.1,3,4)+20*ss(6.4,6.7,t))
    Lx=L(218,0)[0]
    s.put('crow-face',0,0,609*kn*.9,(.3,.55),f=crow,parts=D(jaw=beak),z=5,rate=30)
    W0=560
    def neck(t):
        x,y=hx(t);w=max(20,x-190-Lx);q=hang(Lx+w/2,y,t);return D(x=q[0],y=q[1],sx=1,turn=sw(t))
    ns=fade(nn.crop((0,0,900,540)),0,260);one(s,'neck',ns,(900,270),0,0,1,f=lambda t:(lambda x,y,q:D(x=q[0],y=q[1],sx=max(.02,(x-150-Lx-10)/900),sy=.98,turn=sw(t)))(*hx(t),hang(hx(t)[0]-150,hx(t)[1],t)),z=5,rate=30)
    def cake(t):
        if t<g:return D(x=P0[0],y=P0[1])
        c=crow(t);a=math.radians(c['turn']);u=lin(bk+.4,4.7,t)
        if t<sl+.05:return D(x=c['x']+430*cos(a),y=c['y']+430*sin(a)+60,turn=c['turn']-12,s=1)
        v=t-sl-.05;fy=min(900*v+2300*v*v*.9,1990-crow(sl)['y']-60);return D(x=c['x']*0+crow(sl)['x']+430+260*min(v,.6),y=crow(sl)['y']+60+fy,turn=-12-0*v)
    one(s,'cake',cutpoly(ck,cp),(330,260),0,0,kc,f=cake,z=7,rate=30)
    am=flat('arm-reaching');am=fade(am,1552,1150,'y')
    wd=lambda t:ss(4.0,4.4,t);sp=lambda t:-62*ss(sl-.12,sl,t)+34*ss(4.4,4.75,t)*1.0
    one(s,'arm',am,(300,1500),B0[0]-60,B0[1]+230,.88,f=lambda t:D(y=900*(1-wd(t))*0,sy=.05+.95*wd(t)*(1-ss(5.7,6.2,t)),sx=.6+.4*wd(t),turn=sp(t)+(5*sin(t*14) if on(t,5.4,5.8) else 0),show=on(t,4.0,6.2)),z=8,rate=30)
    dust(s,5.6,1650,2060,130,.8,z=9)
    hit=shake((sl,1.0),(5.6,.6))
    s.cam=lambda t:(1440+hit(t)[0],1080+hit(t)[1],1.03);s.save()

@shot
def lips_stage():
    s=Shot('lips-stage',7.6,.03,(659,112));f0=flat('stone-lips');k=2.3;X,Y=1440,1010;pt=(660,712)
    line=[(402,712),(470,712),(560,703),(620,700),(700,712),(780,712),(860,722),(950,752)]
    jawp=line+[(950,1206),(402,1206)]
    o1,c1=.9,3.15;ch=(3.6,3.95,4.3);o2=4.9
    op=lambda t:ss(o1,o1+.35,t)*(1-ss(c1-.1,c1,t))+sum(.16*sin(pi*lin(q,q+.3,t)) for q in ch)+.95*ss(o2,o2+.1,t)*(1-ss(5.75,6.0,t))+.05*spring(t-o1-.35,2,3)+ss(6.2,6.5,t)
    sm=lambda t:ss(6.1,6.4,t)
    b=tone(fit(src('sky-dusk'),1440,1080,.6),.3)
    one(s,'night',grey(b*vig(1440,1080,.5,.5,.4,.7)),(720,540),1440,1080,K,z=0)
    one(s,'throat',ink(cutpoly(f0,[(395,690),(960,690),(960,1100),(395,1100)]),.03),pt,X,Y,k,z=1)
    hit=shake((c1,1.5),*[(q+.3,.4) for q in ch])
    ref=lambda t:D(turn=1.2*sin(t*1.3)-3*sm(t),y=-26*pulse(t,c1,6)+10*op(t))
    one(s,'face',cutpoly(f0,jawp,True),pt,X,Y,k,f=lambda t:D(y=-26*pulse(t,c1,6)),z=2,rate=30)
    one(s,'jaw',cutpoly(f0,jawp),pt,X,Y,k,f=lambda t:D(y=440*op(t)-26*pulse(t,c1,6)),z=5,rate=30)
    bow=lambda t:ss(1.95,2.2,t)*(1-ss(2.6,2.85,t))
    s.put('pierrot',X+10,Y+490,620,f=lambda t:D(y=560*(1-ss(o1+.2,o1+.7,t))-0*t+420*(1-op(t))*(t>c1-.2),turn=26*bow(t)+3*sin(t*5),sy=1-.12*bow(t),show=on(t,o1+.1,c1)),parts=D(arm=lambda t:8*sin(t*12)*on(t,1.4,1.95)+8*bow(t)),z=4,rate=30)
    def out(t):
        u=lin(o2+.05,5.75,t);return D(x=mix(X,1700,u),y=mix(Y+200,1150,u)+arc(u,260),s=.25+2.6*u*u,turn=-380*u,show=on(t,o2+.05,5.75))
    s.put('pierrot',0,0,620,'mid',f=out,z=8,rate=30,name='out')
    for i in range(5):puff(s,'photo-smoke-billow',o2+.02+.05*i,X-200+100*i,Y+260,300,(i-2)*420,-160+90*i,.9,1.3,z=6,flip=i%2==0)
    s.put('hoop-skirt',X,Y+500,560,f=lambda t:D(y=560*(1-ss(6.4,6.75,t)),turn=5*sin(t*7),show=t>6.3),z=4)
    s.cam=lambda t:(1440+hit(t)[0],1080+hit(t)[1]+60*ss(o1,o1+.4,t),1.02+.05*ss(1.2,3,t)*(1-ss(c1,c1+.1,t)));s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

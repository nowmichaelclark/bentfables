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
    tg=trim(flat('tongue'),-34,-10);b=tg.getbbox();tg=fade(cutpoly(tg,[(0,400),(637,400),(637,1118),(0,1118)]),400,620,'y')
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
            return D(x=mix(1500,tx,u),y=mix(1150,ty,u)+arc(u,420)-70*spring(t-got,2,4)+h*ss(cl+.35+.1*i,cl+.8+.1*i,t),turn=360*u*(1 if i%2 else -1),show=on(t,got-.45,cl+.62+.1*i))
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
    bw,bh=1000,1260;pb=tone(fit(src('old-paper'),bw,bh,.7),.86)*vig(bw,bh,.5,.42,.5,.8)
    one(s,'night',grey(pb),(500,630),*A0,k,f=ride(*A0),z=3,rate=30);at(s,'frame-leaves',(696,844),*A0,k,f=ride(*A0),z=4,rate=30)
    B0=(2130,1000);kb=1.22
    one(s,'still',disc(grey(tone(fit(src('old-paper'),900,640,.4),.55)),(450,320),420,300),(450,320),*B0,kb*.98,z=3)
    at(s,'frame-oval',(672,495),*B0,kb,f=lambda t:D(turn=4*spring(t-g,3,3)),z=6,rate=30)
    ck=flat('cake-and-pie');cp=[(0,0),(668,0),(668,330),(600,420),(560,573),(0,573)];kc=.62;P0=(B0[0]-20,B0[1]+20)
    one(s,'pie',cutpoly(ck,cp,True),(632,286),*P0,kc,z=5)
    F0=(920,1410);F1=(1560,1450);kr=.98;h1,h2,b1,b2=1.7,2.15,2.75,3.25;bkx,bky=349*kr,-510*kr
    def feet(t):
        u=lin(h1,h2,t)-lin(b1,b2,t);return mix(F0[0],F1[0],u),mix(F0[1],F1[1],u)+(arc(u,330) if 0<u<1 else 0)
    def crow(t):
        x,y=feet(t);x,y=hang(x,y,t) if t>sl else (x,y);cr=.16*sin(pi*lin(h1-.35,h1,t))+.14*land(t,h2,8)+.14*land(t,b2,8)
        pk=16*ss(h2+.1,g-.05,t)*(1-ss(g+.05,b1,t));return D(x=x,y=y,turn=sw(t)+pk+8*sin(pi*(lin(h1,h2,t)-lin(b1,b2,t)))*(1 if t<g else -1)-6*sin(t*15)*on(t,3.6,4.3)+18*ss(6.4,6.65,t),sy=1-cr,sx=1+.4*cr)
    s.put('raven-perched',0,0,10,f=crow,parts=D(head=lambda t:-(7*sin(t*2.2)*(t<1.3)+6*sin(t*15)*on(t,3.6,4.3)+7*ss(6.4,6.6,t))),z=7,flip=True,rate=30);fix(s,(369,640),0,0,kr)
    def cake(t):
        if t<g:return D(x=P0[0]-302*kc,y=P0[1]-16)
        def held(t):c=crow(t);a=math.radians(c['turn']);dx,dy=bkx+120,bky*c['sy']+70;return c['x']+dx*cos(a)-dy*sin(a),c['y']+dx*sin(a)+dy*cos(a),c['turn']
        x,y,a=held(min(t,sl+.05))
        if t<sl+.05:return D(x=x,y=y,turn=a*.6)
        v=t-sl-.05;return D(x=x+260*min(v,.6),y=min(y+900*v+2300*v*v*.9,1930),turn=a*.6)
    one(s,'cake',cutpoly(ck,cp),(330,260),0,0,kc,f=cake,z=8,rate=30)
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
    jawp=[(-20,560),(90,585),(200,618),(300,660),(360,694)]+line+[(1020,742),(1110,712),(1264,660),(1264,1216),(-20,1216)]
    o1,c1=.9,3.15;ch=(3.6,3.95,4.3);o2=4.9
    op=lambda t:ss(o1,o1+.35,t)*(1-ss(c1-.1,c1,t))+sum(.16*sin(pi*lin(q,q+.3,t)) for q in ch)+.95*ss(o2,o2+.1,t)*(1-ss(5.75,6.0,t))+.05*spring(t-o1-.35,2,3)+ss(6.2,6.5,t)
    sm=lambda t:ss(6.1,6.4,t)
    b=tone(fit(src('sky-dusk'),1440,1080,.6),.3)
    one(s,'night',grey(b*vig(1440,1080,.5,.5,.4,.7)),(720,540),1440,1080,K,z=0)
    one(s,'throat',ink(cutpoly(f0,[(0,500),(1244,500),(1244,900),(0,900)]),.03),pt,X,Y,k,z=1)
    hit=shake((c1,1.5),*[(q+.3,.4) for q in ch])
    ref=lambda t:D(turn=1.2*sin(t*1.3)-3*sm(t),y=-26*pulse(t,c1,6)+10*op(t))
    one(s,'face',cutpoly(f0,jawp,True),pt,X,Y,k,f=lambda t:D(y=-26*pulse(t,c1,6)),z=2,rate=30)
    one(s,'jaw',cutpoly(f0,jawp),pt,X,Y,k,f=lambda t:D(y=440*op(t)-26*pulse(t,c1,6),turn=-2.5*op(t)),z=5,rate=30)
    bow=lambda t:ss(1.95,2.2,t)*(1-ss(2.6,2.85,t))
    s.put('pierrot',X+10,Y+490,620,f=lambda t:D(y=560*(1-ss(o1+.2,o1+.7,t))-0*t+420*(1-op(t))*(t>c1-.2),turn=26*bow(t)+3*sin(t*5),sy=1-.12*bow(t),show=on(t,o1+.1,c1)),parts=D(arm=lambda t:8*sin(t*12)*on(t,1.4,1.95)+8*bow(t)),z=4,rate=30)
    def out(t):
        u=lin(o2+.05,5.75,t);return D(x=mix(X,1700,u),y=mix(Y+200,1150,u)+arc(u,260),s=.25+2.6*u*u,turn=-380*u,show=on(t,o2+.05,5.75))
    s.put('pierrot',0,0,620,'mid',f=out,z=8,rate=30,name='out')
    s.put('hoop-skirt',X,Y+500,560,f=lambda t:D(y=560*(1-ss(6.4,6.75,t)),turn=5*sin(t*7),show=t>6.3),z=4)
    s.cam=lambda t:(1440+hit(t)[0],1080+hit(t)[1]+60*ss(o1,o1+.4,t),1.02+.05*ss(1.2,3,t)*(1-ss(c1,c1+.1,t)));s.save()
def sky(s,a,z=0,name='sky',**k):one(s,name,grey(a),(720,540),1440,1080,K,z=z,**k)

@shot
def bed_skates():
    s=Shot('bed-skates',7.6,.1,(603,132));b=60/132;V=1500
    def X(t):return -(V*t+ (900*(t-5.4)**2/2 if t>5.4 else 0))
    roll(s,'corn-stalks-night',X,depth=1,scale=1.25,y=-120)
    k=1.56;fy=1990;sl=4*b*2+.36;pz=5.0
    bob=lambda t,ph=0:12*sin(t*2*pi/b+ph)
    bx=lambda t:1560+60*sin(t*1.1)+330*ss(1.8,2.6,t)*(1-ss(sl,sl+1,t))+120*ss(pz+.3,pz+1.4,t)
    ln=lambda t:-3.5*ss(1.7,2.1,t)*(1-ss(sl,sl+.5,t))-7*ss(pz,pz+.3,t)+1.6*sin(t*2*pi/b)
    def bed(px,py,t):a=math.radians(ln(t));dx,dy=(px-560)*k,(py-767)*k;return bx(t)+dx*cos(a)-dy*sin(a),fy-205+bob(t)+dx*sin(a)+dy*cos(a)
    at(s,'bed-iron-sleeper',(560,767),0,0,k,f=lambda t:D(x=bx(t),y=fy-205+bob(t),turn=ln(t)),parts=D(head=lambda t:4*sin(t*9)),z=5,rate=30)
    sk0=halo(flat('roller-skate'),10);bs=mask('roller-skate')
    for i,(px,py,z) in enumerate(((45,752,6),(969,762,7),(1201,585,4))):
        one(s,f'skate{i}',sk0,(bs[0]+(bs[2]-bs[0])*.33,bs[1]+(bs[3]-bs[1])*.42),0,0,(470 if i<2 else 360)/(bs[3]-bs[1]),f=(lambda px,py,i:lambda t:(lambda p:D(x=p[0],y=p[1],turn=ln(t)+3*sin(t*23+i)))(bed(px,py,t)))(px,py,i),z=z,rate=30)
    # the clock
    hop=lambda t:abs(sin(pi*t/b));cx=lambda t:path([(1.0,-500),(1.9,330),(2.8,470),(sl,520)],t)[0]
    def clock(t):
        if t<sl:return D(x=cx(t),y=fy-230*hop(t),turn=9*sin(t*62)+5*sin(pi*t/b),sy=1-.14*max(0,1-4*hop(t)),show=t>1.0)
        u=t-sl;return D(x=cx(sl)-900*u,y=fy-300-2900*u+1500*u*u,turn=-700*u,s=1-.35*u,show=u<1.2)
    s.put('alarm-clock',0,0,760,f=clock,z=8,rate=30)
    am=flat('arm-reaching');am=fade(am,1552,1250,'y');up=lambda t:ss(sl-.95,sl-.6,t)*(1-ss(sl+.45,sl+.8,t))
    one(s,'arm',am,(260,1540),0,0,1.0,f=lambda t:(lambda p:D(x=p[0],y=p[1]+60,sy=max(.03,up(t)),turn=ln(t)+34*ss(sl-.45,sl-.14,t)-98*ss(sl-.12,sl+.02,t)+30*ss(sl+.1,sl+.4,t),show=up(t)>.02))(bed(330,430,t)),z=5.5 and 6,rate=30)
    s.put('star-shaded',cx(sl)+150,1300,520,'mid',f=lambda t:D(s=.4+1.1*lin(sl,sl+.14,t),turn=200*(t-sl),show=on(t,sl,sl+.2)),z=9,rate=30)
    gx=lambda t:path([(pz,-700),(6.3,520),(7.6,760)],t)[0]
    one(s,'skate9',sk0,(478,450),0,0,.95,f=lambda t:D(x=gx(t),y=fy-40-10*abs(sin(t*21)),turn=2*sin(t*23),show=t>pz),z=9,rate=30)
    at(s,'alarm-clock',(496,1235),0,0,.72,f=lambda t:D(x=gx(t)-20,y=fy-150-10*abs(sin(t*21)),turn=7*sin(t*62)-6*(1-ss(6.2,6.6,t)),show=t>pz),z=10,rate=30,name='back')
    q=lambda t:3*ss(pz+.2,pz+1,t)
    s.cam=lambda t:(1440+26*pulse(t,sl,6)*sin(t*70)+q(t)*sin(t*50),1080+26*pulse(t,sl,6)*sin(t*60)+q(t)*sin(t*61),1.03);s.save()

@shot
def bed_under():
    s=Shot('bed-under',7.6,.05,(613,92));k=3.3;X0,Y0=170,1870;L=lambda px,py:(X0+(px-45)*k,Y0+(py-758)*k)
    room(s,tone(fit(src('leaves-ground'),1440,1080,.35),.34,.7),tone(fit(src('boards-slant'),1440,1080,.75),.6),fy=1760,light=(.55,.6,.35,.75),z=0)
    g=2.55;sk=lambda t:on(t,3.2,4.35)*sin(pi*lin(3.2,4.35,t));bd=lambda t:-46*abs(sin(t*17))*sk(t)
    at(s,'bed-iron-sleeper',(45,758),X0,Y0,k,f=lambda t:D(y=bd(t),turn=.9*sin(t*17)*sk(t)),parts=D(head=lambda t:3*sin(t*2)+4*sin(t*20)*sk(t)),z=5,rate=30)
    one(s,'dark',grey(np.full((300,1500),.03),fade(Image.new('RGBA',(1500,300),(0,0,0,255)),0,60,'y').getchannel('A')),(750,0),1500,1240,1.9,z=1)
    fl=4.45;eo=lambda t:ss(.6,.75,t)*(1-.95*sin(pi*lin(1.0,1.16,t)))*(1-ss(3.0,3.1,t))+ss(4.7,4.8,t)
    lx=lambda t:110*ss(1.2,1.35,t)-260*0
    ex=lambda t:2600*max(0,t-5.05)**1.5*1.6
    for i,x in enumerate((740,1400)):
        s.put('eye-round',x,1570,265,'mid',f=(lambda i:lambda t:D(x=lx(t)*(t<4)+ex(t)+(14*sin(t*40) if t>4.7 else 0),y=(150 if t>5.05 else 0)*lin(5.05,5.2,t)-60*abs(sin(t*18))*(t>5.1),sy=max(.03,eo(t)),s=1+.18*(t>4.7),show=(.6<t<3.12 or t>4.7) and ex(t)<2600))(i),z=2 if 1 else 0,flip=bool(i),rate=30)
        q=s.cast[-1];q['z']=2
    hd=lit(flat('hand-hanging'),1.7);hd=fade(hd,60,420)
    def hand(t):
        if t<g:x=path([(1.45,-1100),(1.8,-640),(1.95,-640),(2.2,-230),(2.3,-230),(g,30)],t)[0]
        else:x=30-1500*ss(g+.1,3.0,t)
        return D(x=x,y=-26*abs(sin(t*22))*on(t,1.5,g),turn=5*sin(t*22)*on(t,1.5,g),show=on(t,1.45,3.0))
    one(s,'hand',hd,(1344,640),1960,1960,1.05,f=hand,z=6,rate=30)
    def run(t):
        u=max(0,t-fl);return D(x=600+2900*u**1.25,y=-120*abs(sin(u*19)),turn=12*sin(u*19),show=on(t,fl,fl+1.0))
    one(s,'flee',lit(flat('hand-hanging'),1.7),(690,690),600,2060,1.15,f=run,z=9,rate=30)
    def doll(t):
        if t<g+.1:return D(turn=3*sin(t*2)+10*spring(t-2.4,4,5),sy=1-.02*sin(t*4))
        if t<3.05:u=lin(g+.1,3.0,t)**1.4;return D(x=-1500*u,y=-30+-180*u,turn=-80*ss(0,.25,u),s=1-.4*u)
        u=lin(5.5,6.5,t);return D(x=-1300*(1-u),y=-70*abs(sin(u*4*pi))-60*(1-u),turn=10*sin(u*4*pi)+(6*sin((t-6.6)*7) if t>6.6 else 0),s=1.0+.0*u,show=t>5.45)
    s.put('rag-doll',2300,2100,860,f=doll,parts=D(head=lambda t:-8*ss(6.7,6.8,t)*(1-ss(7.2,7.3,t)),arm_right=lambda t:-30*abs(sin((t-6.7)*9))*(t>6.7),leg_left=lambda t:9*sin(t*12)*on(t,5.5,6.5),leg_right=lambda t:-9*sin(t*12)*on(t,5.5,6.5)),z=8,rate=30)
    dust(s,3.3,900,2010,140,1);dust(s,3.9,1900,2010,140,1)
    s.cam=lambda t:(1440+10*sk(t)*sin(t*60),1080+12*sk(t)*sin(t*50),1.03+.05*ss(.8,2.4,t)*(1-ss(4.3,4.7,t)));s.save()

@shot
def ring_dunk():
    s=Shot('ring-dunk',8.0,.4,(619,124));s.bg('sky-dusk',quiet=False,depth=.25,scale=1.35)
    gy=2120;A=flat('basketball-player');bc,br=(178,265),163;ball=disc(A,bc,br-4);kp=.66;pl=cutpoly(A,[(bc[0]+br*1.0*cos(i*pi/30),bc[1]+br*1.0*sin(i*pi/30)) for i in range(60)],True)
    kh=1.95;H=(1240,700);j=1.35;th=1.75;ring=2.45;gb=3.15;hit=4.35;top=5.15;fall=6.35
    dip=lambda t:90*spring(t-ring,2.4,4)+230*ss(top,top+.12,t)+30*spring(t-top-.12,3,4)+2600*ss(fall,fall+.45,t)**1.5
    at(s,'hand-ring-fingers',(325,170),*H,kh,f=lambda t:D(y=dip(t)+14*sin(t*1.7),turn=-2*sin(t*1.3)-6*ss(top,top+.12,t)-14*sin(t*30)*0+1.6*sin(t*45)*on(t,top+.3,fall)),z=5,rate=30)
    def man(t):
        J=lin(j,j+.85,t);sqh=.2*sin(pi*lin(j-.35,j,t))+.18*land(t,j+.85,7);y=arc(J,760)
        if t>=7.05:u=lin(7.05,7.5,t);return D(x=-60*u,y=arc(u,950)-215*u,turn=-272*u if t<7.5 else 88+5*sin((t-7.5)*16)*math.exp(-1.5*(t-7.5)),sy=1-.12*land(t,7.5,8))
        if t>=hit:return D(x=0,y=0,sy=max(.07,.07+.93*ss(5.9,6.05,t)+.25*spring(t-6.05,2.4,3.5)),sx=1.9-.9*ss(5.9,6.05,t))
        cel=on(t,2.75,4.1)*abs(sin((t-2.75)*7));return D(y=y-150*cel,turn=-6*sin(pi*J)+6*sin((t-2.75)*7)*on(t,2.75,4.1),sy=1-sqh,sx=1+.4*sqh)
    pc(s,'man',[('p',pl,(420,1320),0)],(420,1320),470,gy,kp,f=man,z=7,flip=True,rate=30)
    def b1(t):
        if t<th:m=man(t);return D(x=470+242*kp,y=gy+m['y']-1055*kp*m.get('sy',1))
        S=(470+242*kp,gy+arc(lin(j,j+.85,th),760)-1055*kp)
        if t<ring:u=lin(th,ring,t);return D(x=mix(S[0],H[0]+10,u),y=mix(S[1],H[1]-20,u)+arc(u,480),turn=300*u,s=1-.1*u)
        u=lin(ring,gb,t);x=H[0]+10+60*u;y=H[1]-20+(gy-80-H[1])*u*u
        if t>gb:q=t-gb;x+=520*q;y=gy-80-260*abs(sin(q*7))*math.exp(-1.3*q)
        return D(x=x,y=y,turn=300+260*(t-ring),s=.9)
    for z,a,c in((8,0,ring),(4,ring,9)):one(s,f'ball{z}',ball,bc,0,0,kp*.95,f=(lambda a,c:lambda t:{**b1(t),'show':a<=t<c})(a,c),z=z,rate=30)
    RB=560
    def big(t):
        if t<hit:return D(x=520,y=mix(-900,gy-RB,lin(hit-.4,hit,t)**1.6),show=t>hit-.4,turn=40*t)
        u=lin(hit,top,t);sit=H[1]-235*0-150-RB+130
        if t<top:return D(x=mix(520,1780,u),y=mix(gy-RB,sit,u)+arc(u,350),turn=40*hit+200*u,sy=1-.22*pulse(t,hit,14),sx=1+.18*pulse(t,hit,14))
        return D(x=1780,y=sit+dip(t),turn=40*hit+200+8*sin(t*5),sy=1-.1*land(t,top,5))
    one(s,'big',ball,bc,0,0,RB/br,f=big,z=6,rate=30)
    b=mask('grass-photo-long');s.put('grass-photo-long',1440,1960,None,'top',z=9);q=list(s.cast[-1]['_']);q[2]=3300/(b[2]-b[0]);s.cast[-1]['_']=tuple(q)
    dust(s,hit,520,2110,240,1.8,z=8)
    s.put('hand-two-fingers',2050,2700,1750,f=lambda t:D(y=1500*(1-ss(6.75,6.95,t))-90*spring(t-6.95,2.5,4),turn=7*sin((t-6.9)*11)*on(t,6.95,7.5)+16*ss(7.6,7.8,t),show=t>6.7),z=8,rate=30)
    h=shake((hit,1.8),(top+.1,.8));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03);s.save()

@shot
def eye_pool():
    s=Shot('eye-pool',7.6,.5,(620,98));sk_=tone(fit(src('old-paper'),1440,1080,.62),.72,1.35)*vig(1440,1080,.5,.55,.35,.8);sky(s,sk_,z=-1,name='skin')
    e=flat('eye-round');k=2.05;C=(1440,1230);ic=(673,290);d1,d2=1.45,2.55;el=6.0
    hitw=lambda t:pulse(t,d1,3)*sin((t-d1)*20)+1.5*pulse(t,d2,3)*sin((t-d2)*20)
    at(s,'eye-round',(655,312),*C,k,f=lambda t:D(sx=1+.008*hitw(t),sy=1+.03*hitw(t)),z=1,rate=30)
    IR=(C[0]+(ic[0]-655)*k,C[1]+(ic[1]-312)*k)
    for i,(t0,w) in enumerate(((d1,.7),(d1+.25,.7),(d2,.95),(d2+.22,.95))):
        s.put('water-ripple',IR[0],IR[1],330,'mid',f=(lambda t0,w:lambda t:(lambda u:D(s=max(.05,w*1.5*u),sy=1.0,show=0<u<1))(lin(t0,t0+.75,t)))(t0,w),z=2+i%2,rate=30)
    bl=(3.45,3.75);shut=5.85
    lid=lambda t:max(max(sin(pi*lin(q,q+.24,t)) for q in bl),ss(shut,shut+.12,t))
    LW,LH=1360,640;q_=[(700+690*x/50,350-330*(1-(x/50)**2)) for x in range(-50,51)]+[(700+690*x/50,350+330*(1-(x/50)**2)) for x in range(50,-51,-1)]
    sh=tone(fit(src('old-paper'),1400,700,.5,0,300,500),.68,1.35)*np.linspace(1.02,.62,700)[:,None];yy,xx=np.mgrid[0:700,0:1400]
    for off,w,dd in((-150,9,.45),(-95,6,.25),(300,16,.5)):cy_=350+off*(1-((xx-700)/690)**2);sh=sh*(1-dd*np.exp(-((yy-cy_)/w)**2))
    m=Image.new('L',(1400,700),0);ImageDraw.Draw(m).polygon(q_,fill=255);L=grey(sh,m);kl=2.1;LC=(C[0],C[1]-10)
    lsq=lambda t:.10*land(t,el+.05,4,2)
    one(s,'lid',L,(700,20),LC[0],LC[1]-330*kl,kl,f=lambda t:D(sy=max(.03,lid(t))*(1-lsq(t)),show=lid(t)>.02),z=6,rate=30)
    lash=flat('feather-flight')
    for i in range(11):
        w=(i-5)/5.6;ya=-330*kl*(1-w*w);X_=LC[0]+w*690*kl
        def lf(t,w=w,ya=ya):
            u=lid(t);yb=-ya*(1-2*lsq(t));return D(y=mix(ya*.8,yb*.96,u),turn=mix(90+38*w,-90-34*w,u)+4*sin(t*3+w*4))
        if i==0:one(s,'lash',lash,(930,95),X_,LC[1],.46,f=lf,z=0,rate=30)
        else:s.put('shots/eye-pool-lash.rig.json',0,0,1,pivot=None,f=lf,z=0,rate=30,name=f'lash{i}');fix(s,(930,95),X_,LC[1],.46-.08*abs(w))
    br=lambda t:-90*ss(d1,d1+.12,t)*(1-ss(d1+.5,d1+.9,t))-130*ss(d2,d2+.12,t)*(1-ss(d2+.4,d2+.8,t))+120*max(sin(pi*lin(q,q+.24,t)) for q in bl)-150*ss(5.45,5.6,t)*(1-ss(shut,shut+.1,t))+170*ss(shut,shut+.12,t)
    s.put('feather-ostrich',1440,330,620,'mid',f=lambda t:D(y=br(t),turn=-3+2*sin(t*2)+.03*br(t)),z=7,rate=30)
    def drop(n,t0,h,tr,x0,z):
        s.put(n,0,0,h,'mid',f=lambda t:(lambda u:D(x=mix(x0,IR[0],u),y=mix(-500,IR[1]-60,u*u if u<1 else 1)+0*t,turn=tr+(0 if n!='sitting-jumper' else 200*(u-1)),s=1-.45*u*u-.5*lin(t0-.02,t0+.12,t),show=on(t,t0-.75,t0+.12)))(lin(t0-.75,t0,t)),z=z,rate=30)
    drop('header-diver',d1,900,41,1250,5);drop('sitting-jumper',d2,760,0,1640,5)
    for t0,h in((d1,520),(d2,820)):s.put('splash-open-crown',IR[0],IR[1]+130,h,f=(lambda t0:lambda t:(lambda u:D(s=max(.05,sin(pi*min(1,.18+u*.82))),sy=.5+.8*u,show=0<=t-t0<.5))(lin(t0,t0+.5,t)))(t0),z=4,rate=30)
    # the tear
    g0,g1=3.95,4.75;T=lambda t:(mix(2120,2230,ss(g0,g1,t)),1560+90*ss(g0,g1,t)+2600*max(0,t-g1)**2)
    s.put('photo-bubble',0,0,680,'mid',f=lambda t:D(x=T(t)[0],y=T(t)[1],s=.05+.95*ss(g0,g1-.15,t),sx=1-.1*ss(g1,g1+.2,t),sy=1+.12*ss(g1,g1+.2,t),turn=6*sin(t*6),show=on(t,g0,5.5)),z=8,rate=30)
    s.put('sitting-jumper',0,0,520,'mid',f=lambda t:D(x=T(t)[0],y=T(t)[1],s=.05+.95*ss(g0,g1-.15,t),turn=14*sin(t*7),show=on(t,g0,5.5)),z=9,rate=30,name='wet')
    def ele(t):
        u=lin(el-.6,el,t);y0=C[1]+40
        if t<el:return D(y=mix(-700,y0,u*u),turn=-14*(1-u),show=u>0)
        q=t-el;B=[(0,.5,330),(.5,.86,130)];y=y0
        for a,c,h in B:
            if a<=q<c:y=y0+arc((q-a)/(c-a),h)
        return D(y=y,turn=8*sin(q*6)*math.exp(-q),**sq(.28*(pulse(t,el,12)+.7*pulse(t,el+.5,12)*(q>.5)+.4*pulse(t,el+.86,10)*(q>.86))))
    s.put('elephant',1440,0,1000,f=ele,parts=D(trunk=lambda t:7*sin(t*8)),z=8,rate=30)
    h=shake((el,1.3));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03+.05*ss(0,1.3,t)*(1-ss(5.3,5.8,t)));s.save()

@shot
def floor_doors():
    s=Shot('floor-doors',7.4,.4,(621,108));A=(2130,1080);B=(720,1080);ka,kb=.98,1.38
    ra=[(A[0]-272,A[1]-685),(A[0]+272,A[1]-685),(A[0]+272,A[1]+685),(A[0]-272,A[1]+685)];rb=[(B[0]-333,B[1]-655),(B[0]+333,B[1]-655),(B[0]+333,B[1]+655),(B[0]-333,B[1]+655)]
    at(s,'../assets/bg-sky-cloud/bg-sky-cloud.rig.json',(1440,1080),1440,1000,1.25,f=lambda t:D(x=-60*t,y=14*t),z=0,name='heaven') if 0 else sky(s,tone(fit(src('sky-cloud'),1440,1080,.55),1.1),z=0,f=lambda t:D(x=-30*t,s=1.12))
    room(s,tone(fit(src('boards'),1440,1080,.62,1),.43),holes=[ra,rb],z=2,light=(.5,.5,.55,.8))
    a1,a2,b1,b2,a3,a4,b3=1.55,2.45,2.75,4.0,4.5,5.95,6.3
    pa=lambda t:ss(a1,a1+.14,t)*(1-ss(a2,a2+.14,t))+ss(a3,a3+.16,t)*(1-ss(a4,a4+.12,t));pb=lambda t:ss(b1,b1+.16,t)*(1-ss(b2,b2+.14,t))+.62*ss(b3,b3+.2,t)
    at(s,'door-carved',(571,715),A[0]+275,A[1],ka,f=lambda t:D(sx=1-.86*pa(t)),z=3,rate=30);at(s,'door-leaf',(12,490),B[0]-338,B[1],kb,f=lambda t:D(sx=1-.86*pb(t)),z=3,rate=30)
    wig=lambda t:t*13
    def newt(t):
        if t<a1+.1:return D(x=mix(3400,A[0]-20,lin(0,a1-.1,t)),y=1080,turn=4*sin(wig(t)))
        if t<2.4:u=lin(a1+.1,2.35,t);return D(x=A[0]-20,y=1080+60*u,turn=-420*u*u,s=max(.05,1-.95*u**.7),show=t<2.35)
        if t<3.9:u=lin(3.1,3.75,t);return D(x=mix(B[0],1400,u),y=1080+arc(u,120),turn=-360*(1-u),s=.08+1.05*u,show=t>=3.1)
        if t<4.95:return D(x=1400+10*sin(t*40)*(t>4.55),y=1080,turn=16*spring(t-3.9,2,3)-0*t,s=1.13)
        if t<6.3:u=ss(4.98,5.75,t);return D(x=mix(1400,A[0],u),y=1080,turn=20*sin(t*30)*(1-u),s=1.13*(1-.55*u),show=t<5.8)
        u=ss(6.45,6.75,t);return D(x=B[0]+190-90*u,y=1000+20*sin(t*3),turn=-6*sin(t*6),s=.35+.75*u)
    pts=D(hind_leg=lambda t:14*sin(wig(t)),hind_leg_far=lambda t:-14*sin(wig(t)),tail=lambda t:11*sin(wig(t)*.6),head=lambda t:7*sin(wig(t)*.5)+0)
    s.put('newt',0,0,520,'mid',f=lambda t:{**newt(t),'show':newt(t).get('show',True) and t<6.3},parts=pts,z=6,rate=30)
    s.put('newt',0,0,520,'mid',f=lambda t:{**newt(t),'show':t>=6.4},parts=pts,z=2 and 6,rate=30,name='newt2')
    s.put('swift-gliding',0,0,1100,'mid',f=lambda t:(lambda u:D(x=mix(B[0],1500,u),y=mix(1080,-900,u*u),turn=60+10*sin(t*3),s=.06+1.2*u,show=on(t,2.8,3.8)))(lin(2.8,3.8,t)),parts=D(wing=lambda t:7*sin(t*18),wing_far=lambda t:-7*sin(t*18)),z=8,rate=30)
    sq_=lambda t:ss(4.6,4.95,t)*(1-ss(5.0,5.8,t))
    s.put('squid-above',0,0,1500,(.5,.03),f=lambda t:D(x=mix(A[0]+30,1560,sq_(t)),y=1080+12*sin(t*9),turn=-90+4*sin(t*8),s=.12+.88*sq_(t),show=on(t,4.6,5.82)),parts=D(ltent=lambda t:3*sin(t*14),rtent=lambda t:-3*sin(t*14)),z=5,rate=30)
    h=shake((a2+.14,.8),(b2+.14,.8),(a4+.12,1.2));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03);s.save()

@shot
def comb_eyes():
    s=Shot('comb-eyes',7.6,.1,(622,116));k=3.05;im=flat('honeycomb-sheet').crop((14,500,954,1214)).convert('L').filter(ImageFilter.GaussianBlur(.8));v=np.asarray(im)/255.
    one(s,'comb',grey(tone(v,.8)*vig(940,714,.5,.5,.5,.8)),(470,357),1440,1080,k*1.02,z=0)
    cells=[(73,44),(76,146),(161,102),(88,250),(175,210),(266,166),(350,114),(98,350),(185,310),(273,266),(377,217),(183,408),(284,360),(385,322),(474,264),(577,220),(285,464),(379,414),(476,364),(577,316),(390,512),(488,468),(572,414),(683,368),(778,306),(884,264),(576,513),(684,468),(786,415),(882,356),(394,612),(484,562),(681,562),(776,513),(884,460),(585,626),(772,612),(686,658)]
    P_=[(1440+(x-14-470)*k*1.02,1080+(y-4-357)*k*1.02) for x,y in cells]
    ball=disc(grey(tone(fit(src('old-paper'),280,280,.4),1.12)*vig(280,280,.45,.4,.35,.62)),(140,140),134);e=flat('eye-round');iris=disc(e,(673,290),262,255)
    ld=3.05;tk=5.35;gone=5.75
    wp=[(0,3300,500),(.6,2500,560),(1.15,800,480),(1.7,560,1500),(2.25,2250,1600),(2.65,2000,800),(ld,1330,1130),(9,1330,1130)]
    W=lambda t:path(wp,t)
    main=min(range(len(P_)),key=lambda i:math.hypot(P_[i][0]-1950,P_[i][1]-1080))
    def opn(i,t):
        x,y=P_[i];r=random.Random(i);d=math.hypot(x-1330,y-1130)/2000;a=.25+r.random()*.7
        o=ss(a,a+.12,t);bl=sin(pi*lin(1.3+r.random(),1.45+r.random(),t)) if 0 else 0
        o*=1-ss(ld-.12+d*.35,ld-.02+d*.35,t);b=gone+.15+d*.35
        if i in(3,20,28):o=max(o,ss(4.0,4.1,t)*(1-ss(4.55,4.62,t)))
        o=max(o,ss(b,b+.12,t)*(1-.55*ss(6.5,6.6,t))*(1-.95*sin(pi*lin(6.95,7.15,t))));return max(.02,o)
    for i,(x,y) in enumerate(P_):
        if i==main:continue
        one(s,f'b{i}',ball,(140,140),x,y,1.0,f=(lambda i:lambda t:D(sy=opn(i,t),show=opn(i,t)>.03))(i),z=1)
        def ir(t,i=i,x=x,y=y):
            w=W(t) if t<gone else P_[main];a=math.atan2(w[1]-y,w[0]-x);return D(x=62*cos(a),y=62*sin(a)*opn(i,t),sy=opn(i,t),show=opn(i,t)>.03)
        one(s,f'i{i}',iris,(673,290),x,y,.265,f=ir,z=2,rate=30)
    fz=lambda t:1 if t<ld else .12
    tx,ty=P_[main];TL=lambda t:ss(tk,tk+.1,t)*(1-ss(tk+.2,gone,t));dd=(1330+120-tx,1130-ty);dist=math.hypot(*dd);ang=math.degrees(math.atan2(-dd[0],dd[1]))
    def wasp(t):
        w=W(t);a=W(t+.05);tr=0 if t>ld-.05 else clamp((a[0]-w[0])*.35,-40,40)
        g=D(x=w[0]+18*sin(t*9)*fz(t),y=w[1]+26*sin(t*12)*fz(t),turn=tr+22*(ss(3.7,3.85,t)-2*ss(4.25,4.4,t)+ss(4.75,4.9,t)),s=1.15-.15*ss(2.6,ld,t))
        if t>tk+.1:u=1-TL(t);g.update(x=mix(w[0],tx,u),y=mix(w[1],ty,u),s=1-.85*u,turn=200*u,show=t<gone)
        return g
    s.put('mason-wasp',0,0,760,'mid',f=wasp,parts=D(wing=lambda t:8*sin(t*80)*fz(t),wing_far=lambda t:-8*sin(t*80)*fz(t),abdomen=lambda t:5*sin(t*8)),z=5,rate=30)
    tg=trim(flat('tongue'),-34,-10);tg=fade(cutpoly(tg,[(0,420),(637,420),(637,1118),(0,1118)]),420,560,'y')
    one(s,'tongue',tg,(318,430),tx,ty,.62,f=lambda t:D(turn=ang,sy=max(.03,TL(t)*dist/(660*.62)),sx=.85,show=on(t,tk,gone)),z=6,rate=30)
    s.cam=lambda t:(1440+8*pulse(t,tk+.1,5)*sin(t*70),1080,1.03+.05*ss(3,5.2,t)*(1-ss(gone,6.2,t)));s.save()

@shot
def window_hands():
    s=Shot('window-hands',7.6,.2,(623,112));room(s,tone(fit(src('brick-wall'),1440,1080,.52),.5),light=(.5,.5,.45,.8),z=0)
    kw=.98;W1=(2210,640);W2=(590,1590);g=flat('window-carved-frame');gl=ink(cutpoly(g,[(178,250),(560,250),(560,960),(178,960)]),.05)
    for i,w in enumerate((W1,W2)):at(s,'window-carved-frame',(375,614),*w,kw,z=1+i);one(s,f'hole{i}',gl,(375,614),*w,kw,z=3)
    p1,p2=2.2,5.0;pal=lambda t:ss(.3,.5,t)*(1-ss(3.2,3.38,t))
    ph=fade(lit(flat('hand-palm-up'),1.35),150,330);wet=lambda t:ss(p1+.3,p1+.4,t)*(1-ss(3.0,3.1,t))
    one(s,'palm',ph,(150,470),W2[0]-60,W2[1]+10,.98,f=lambda t:D(s=max(.12,pal(t)),y=-22*sin(t*8)*on(t,.7,1.5)+60*wet(t)+14*sin(t*60)*wet(t),turn=-4+3*sin(t*5)+7*wet(t),show=on(t,.35,3.38)),z=5,rate=30)
    la=lambda t:ss(1.3,1.75,t);hd=flat('hand-lady-lace');tip=(1130,150)
    pour=lambda t:ss(p1-.25,p1,t)*(1-ss(p1+.65,p1+.95,t))+1.15*ss(p2-.3,p2,t)*(1-ss(5.8,6.1,t));shk=lambda t:16*sin(t*30)*on(t,p2-.05,p2+.0)
    LX=lambda t:W1[0]+1500*0+0;hk=.86
    def lady(t):return D(sx=max(.05,la(t)),turn=8*sin(t*2)*.4+5*pour(t),y=10*sin(t*2.3),show=t>1.3)
    one(s,'lady',fade(hd,20,150),(150,330),W1[0]+40,W1[1]+60,hk,f=lady,z=7,flip=True,rate=30)
    hx=lambda t:(W1[0]+40-(tip[0]-150)*hk*la(t),W1[1]+60+(tip[1]-330)*hk+10*sin(t*2.3)+20*pour(t))
    at(s,'pitcher-jug',(850,230),0,0,.62,f=lambda t:D(x=hx(t)[0]+50,y=hx(t)[1],turn=-74*pour(t)+4*sin(t*3)+shk(t),show=t>1.35,s=la(t)),z=6,rate=30)
    def spout(t):a=math.radians(-74);dx,dy=(30-850)*.62,(90-230)*.62;return hx(t)[0]+50+dx*cos(a)-dy*sin(a),hx(t)[1]+dx*sin(a)+dy*cos(a)
    SX=spout(3)[0];print('spout',spout(3))
    wf=flat('photo-waterfall');wb=wf.getbbox();col=wf.crop((int(wb[0]+(wb[2]-wb[0])*.30),int(wb[1]+(wb[3]-wb[1])*.32),int(wb[0]+(wb[2]-wb[0])*.48),int(wb[1]+(wb[3]-wb[1])*.62)));col=lit(col.resize((150,900)),2.2);ed=np.clip(np.minimum(np.arange(150),np.arange(150)[::-1])/22,0,1)[None,:].repeat(900,0);col.putalpha(Image.fromarray((np.asarray(col.getchannel('A'))*ed).astype('uint8')))
    SY=spout(3)[1]-130;hitY=W2[1]-70
    for z,a,yb in((6,p1,hitY),):
        one(s,'water',col,(75,0),SX+10,SY,1.0,f=lambda t:(lambda u,v:D(y=(yb-SY)*v,sy=max(.02,(yb-SY)/900*(u-v)),sx=1.25+.15*sin(t*37),show=on(t,p1,p1+.95)))(lin(p1,p1+.28,t)**1.5,lin(p1+.7,p1+1.0,t)**1.5),z=5 and 8,rate=30)
    s.cast[-1]['z']=5
    for i in range(3):s.put('splash-open-crown',SX+10,hitY+90,430,f=(lambda i:lambda t:(lambda u:D(s=max(.05,.5+.6*sin(pi*u)),sy=.6+.7*sin(pi*u),show=0<=u<1 and p1+.25<t<p1+.85))(((t-p1)/.27+i/3)%1))(i),z=9 if i==0 else 4,rate=30,flip=i==1)
    pn=lambda t:ss(3.95,4.2,t)*(1-ss(6.1,6.4,t));fd=p2+.45
    PX=SX-10;py=lambda t:W2[1]-150+90*spring(t-fd,2.2,4)
    pan=flat('saucepan')
    def pf(t):return D(x=-560*(1-pn(t)),y=py(t),turn=6*spring(t-fd,2,4)+2*sin(t*4),sx=1,show=on(t,3.97,6.38),s=.3+.7*pn(t))
    s.put('saucepan',PX-60,0,560,(.44,.25),f=pf,z=6 and 7,flip=True,rate=30)
    def fish(t):
        u=lin(p2,fd,t);
        if t<fd:return D(x=SX+10,y=mix(SY,W2[1]-170,u*u),turn=-86,show=t>p2,s=.7+.3*u)
        p=pf(t);return D(x=PX+20+p['x'],y=p['y']-60,turn=-86+9*sin(t*22),s=p['s'],show=t<6.38)
    s.put('tautog',0,0,340,'mid',f=fish,parts=D(tail=lambda t:12*sin(t*30)),z=6,rate=30)
    v=lambda t:ss(6.55,6.75,t)
    one(s,'thanks',fade(flat('hand-two-fingers'),1347,1080,'y'),(340,1330),W2[0]+30,W2[1]+130,.86,f=lambda t:D(sy=max(.05,v(t)+.08*spring(t-6.75,3,4)),turn=16+7*sin((t-6.55)*9),show=t>6.55),z=5,rate=30)
    s.cam=lambda t:(1440,mix(1160,1060,ss(.8,2.2,t)),1.1);s.save()

@shot
def door_chase():
    s=Shot('door-chase',8.0,.1,(624,140));v=1050;st=6.3
    c=lambda t:v*t if t<st else v*st+v*.35*(1-math.exp(-(t-st)/.35))
    w=tone(fit(src('cloth-stripes'),1440,1080,.36,1),.62,.5,.45);f_=tone(fit(src('boards-slant'),1440,1080,.6),.55);r=850;w=w.copy();w[r:]=f_[r:];w[r-24:r]*=1.3;w[r-26:r-22]*=.35;w[r-1:r+4]*=.3
    W0=1440*K-6
    one(s,'wall',grey(w),(720,540),1440,1080,K,z=0,rate=30);rg='shots/door-chase-wall.rig.json';q0=s.cast[-1]['_'][3]
    for i in range(1,5):s.put(rg,0,0,1,pivot=None,z=0,name=f'wall{i}',flip=bool(i%2),rate=30);fix(s,q0,1440+i*W0,1080,K)
    fy=1080+(r-540)*K+30
    inA,inB=2.15,3.0;oB1,oB2=3.7,4.4;DA=c(inA)+1850;DB=c(oB1)+1900;DC=c(5.3)+3300
    def door(nm,n,x,op,kk):
        b=mask(n);one(s,nm+'hole',ink(flat(n),.03),((b[0]+b[2])/2,b[3]),x,fy,kk,z=1,rate=30)
        at(s,n,(b[0],b[3]),x-(b[2]-b[0])/2*kk,fy,kk,f=lambda t:D(sx=1-.84*op(t)),z=2,name=nm,rate=30)
    door('d0','door-carved',900,lambda t:0,1.16)
    door('dA','door-gothic',DA,lambda t:ss(inA-.3,inA-.1,t)*(1-ss(inB+.12,inB+.24,t)),1.28)
    door('dB','door-carved',DB,lambda t:ss(oB1-.12,oB1,t)*(1-ss(oB2+.5,oB2+.62,t)),1.2)
    door('dC','door-gothic',DC,lambda t:0,1.28)
    gy=2060
    step=lambda t,p=0:abs(sin(t*11+p))
    # the man: screen x, then through the doors
    def man(t):
        if t<inA+.2:
            u=ss(inA-.05,inA+.2,t);return D(x=c(t)+path([(0,1500),(1.2,1760),(inA,1850)],t)[0] if t<inA else DA,y=gy-170*step(t)-150*u,turn=5*sin(t*11),sx=max(.06,1-.94*u),s=1-.15*u,show=t<inA+.19)
        if t<oB2:return D(x=DB,y=gy-150,sx=.06,show=False)
        u=ss(oB2,oB2+.2,t);sx=path([(oB2,DB-c(oB2)),(5.2,820),(st,780),(6.75,760)],t)[0]
        if t<6.95:return D(x=c(t)+sx,y=gy-170*step(t)*(1-ss(6.7,6.8,t)),turn=5*sin(t*11),sx=max(.06,u),s=.85+.15*u)
        q=t-6.95;return D(x=c(t)+760-1600*q,y=gy-150-2600*q+900*q*q,turn=-900*q,s=1-.3*q,show=q<1)
    s.put('running-man',0,0,820,f=man,parts=D(arm=lambda t:8*sin(t*22)),z=6,rate=30)
    ax=lambda t:t>oB2+.2
    def axe(t):
        m=man(max(t,oB2+.21));a=math.radians(m['turn']);dx,dy=560*m.get('sx',1),-570
        return D(x=m['x']+dx*cos(a)-dy*sin(a)*1,y=m['y']+dx*sin(a)+dy*cos(a),turn=m['turn']+100+24*sin(t*11),show=ax(t) and m.get('show',True),s=m.get('s',1))
    b=mask('axe');s.put('axe',0,0,400,(.97,.1),f=axe,z=7,rate=30)
    def hand(t):
        if t<inB+.2:
            u=ss(inB-.02,inB+.2,t);x=c(t)+path([(0,-300),(.9,620),(inB,DA-c(inB))],t)[0] if t<inB else DA
            return D(x=x,y=gy+30-210*step(t,.8)-120*u,turn=-14*sin(t*11+.8)+8,sx=max(.05,1-.95*u),show=t<inB+.19)
        if t<oB1:return D(x=DB,y=gy,sx=.05,show=False)
        u=ss(oB1,oB1+.2,t);x=c(t)+path([(oB1,DB-c(oB1)),(4.5,2160),(st,2260),(6.6,2330)],t)[0]
        return D(x=x,y=gy+30-210*step(t,.8)*(t<st+.1),turn=-14*sin(t*11+.8)*(t<st+.1)+8,sx=max(.05,u),show=t<6.62)
    s.put('hand-stone-grab',0,0,1150,f=hand,z=5,flip=True,rate=30)
    # it turns round and flicks him
    fk=6.95
    s.put('hand-ring-fingers',0,0,1180,(.95,.6),f=lambda t:D(x=c(t)+3060+1200*(1-ss(6.5,6.7,t))-260*ss(6.72,6.88,t)*0-170*ss(fk-.06,fk,t)*(1-ss(fk+.1,fk+.4,t)),y=1560,turn=10*ss(6.7,6.88,t)-26*ss(fk-.06,fk,t)*(1-ss(fk+.15,fk+.5,t))+6*sin((t-7.4)*14)*(t>7.4),sx=1,show=t>6.5),z=8,rate=30)
    s.put('star-shaded',0,0,560,'mid',f=lambda t:D(x=c(t)+900,y=1500,s=.4+lin(fk,fk+.14,t),turn=150*(t-fk),show=on(t,fk,fk+.2)),z=9,rate=30)
    h=shake((inB+.24,.5),(fk,1.2));s.cam=lambda t:(1440+c(t)+h(t)[0],1080+h(t)[1],1.02);s.save()

@shot
def crown_fit():
    s=Shot('crown-fit',7.8,.8,(625,88));s.bg('field-clouds',quiet=False,depth=.3,scale=1.5);bgmove(s,0,150)
    k=1.72;G=2150;S=G-(1252-778)*k-10;cx=1500;ko=.86
    at(s,'throne',(385,1252),cx,G+40,k,z=2);at(s,'step-ladder',(420,1252),560,G+30,.98,f=lambda t:D(turn=1.5*spring(t-.7,4,4)+1.5*spring(t-1.2,4,4)),z=3)
    pts=[(.15,.55,300,G,430,1800),(.75,1.05,430,1800,520,1430),(1.25,1.5,520,1430,560,1090),(1.7,2.1,560,1090,cx-20,S)]
    dn,rl=3.35,3.6;jp=5.0;ld=5.4
    def man(t):
        x,y=300,G;q=0
        for a,b,x0,y0,x1,y1 in pts:
            if a<=t<b:u=(t-a)/(b-a);return D(x=mix(x0,x1,u),y=mix(y0,y1,u)+arc(u,190),turn=8*sin(pi*u),show=True)
            if t>=b:x,y=x1,y1;q=.16*land(t,b,8)
        return D(x=x,y=y,show=t<dn+.02,**sq(q+.25*ss(2.95,dn,t)))
    s.put('crowned-man',0,0,640,f=man,parts=D(hand_left=lambda t:12*sin(t*9)*on(t,2.2,2.9),hand_right=lambda t:-12*sin(t*9)*on(t,2.2,2.9),head=lambda t:6*sin(t*4)*on(t,2.2,2.9)),z=4,rate=30)
    W=[4.0,4.35,4.65]
    def crown(t):
        if t<dn:u=ss(2.35,dn,t);return D(x=cx-10,y=mix(-300,S+30,u),turn=5*sin(t*4)*(1-u),show=t>2.3)
        if t<jp:
            h=sum(sin(pi*lin(a,a+.24,t)) for a in W);x=cx-10+sum(110*ss(a,a+.24,t) for a in W);return D(x=x,y=S+30-120*h,turn=9*sin(t*19)*on(t,3.75,4.0)+7*h*sin(t*3),sy=1-.12*land(t,dn,6)-.08*sum(pulse(t,a+.24,10) for a in W))
        x0=cx-10+330
        if t<ld:u=(t-jp)/(ld-jp);return D(x=mix(x0,2270,u),y=mix(S+30,G,u*u)-120*sin(pi*u),turn=22*sin(pi*u))
        q=t-ld;run=max(0,t-5.8);return D(x=2270+1500*run**1.3,y=G-70*abs(sin(run*17)),turn=7*sin(run*17),sy=1-.25*land(t,ld,7),sx=1+.12*land(t,ld,7),show=run<1.1)
    s.put('royal-crown',0,0,800,f=crown,z=6,rate=30)
    hb=lambda t:(lambda c:D(x=c['x'],y=c['y']-760))(crown(t)) if t<rl else D(x=cx-10,y=S+30-760-1700*ss(rl,rl+.6,t))
    at(s,'hand-reach-down',(300,560),0,0,1.15,f=lambda t:D(**{**hb(min(t,9)),'turn':-38,'show':on(t,2.3,4.3)}),z=7,flip=False,rate=30)
    m0,m1,cr=5.75,6.25,7.0
    def shrew(t):
        u=lin(m0,m1,t);return D(x=mix(380,cx-10,u),y=mix(1090,S+20,u)+arc(u,260),turn=-14+28*u if u<1 else 0,show=t>m0,**sq(.2*land(t,m1,8)+.3*land(t,cr,7)))
    s.put('kitten-playing',0,0,330,f=shrew,z=5,rate=30)
    s.put('royal-crown',0,0,210,f=lambda t:D(x=cx-150,y=mix(-200,S-225,ss(6.35,cr,t))+20*land(t,cr,8),turn=4*sin(t*5)*(t<cr)+9*ss(cr,cr+.1,t),show=t>6.3),z=8,rate=30,name='little')
    at(s,'hand-reach-down',(300,560),0,0,1.15,f=lambda t:D(x=cx-150,y=mix(-200,S-225,ss(6.35,cr,t))-190-1500*ss(cr+.12,7.8,t),turn=-38,show=t>6.3),z=9,rate=30,name='again')
    dust(s,dn,cx,S+70,130,1.1);dust(s,ld,2270,G+10,200,1.4)
    h=shake((dn,.8),(ld,1.4));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1]-40*ss(1.5,2.6,t),1.04);s.save()

@shot
def spider_ring():
    s=Shot('spider-ring',7.6,.3,(626,104));sky(s,tone(fit(src('cloth-check'),1440,1080,.62),.85,1.2)*vig(1440,1080,.55,.5,.6,.8),name='quilt')
    k=1.95;R0=(-80,1430);px0=(30,360);rg=(1010,95);tug=(2.35,3.45);sl=(3.75,4.3,4.85);fin=6.1
    def ht(t):
        a=-3*sin(t*1.1)*(t<3.4)+2.2*sin(t*26)*on(t,2.6,3.45)
        for q,b in zip(sl,(-2,9,-9)):a+=-24*ss(q-.32,q-.12,t)*(1-ss(q-.08,q,t))
        base=path([(3.45,0),(sl[0],0),(sl[0]+.2,0),(sl[1],11),(sl[1]+.2,11),(sl[2],-7),(5.3,-7),(5.6,0)],t)[0];return a+base
    lift=lambda t:sum(ss(q-.32,q-.12,t)*(1-ss(q-.08,q,t)) for q in sl)
    def P_(p,t):a=math.radians(ht(t));z=k*(1+.07*lift(t));dx,dy=(p[0]-px0[0])*z,(p[1]-px0[1])*z;return R0[0]+dx*cos(a)-dy*sin(a),R0[1]+dx*sin(a)+dy*cos(a)
    H=lambda t:D(turn=ht(t),s=1+.07*lift(t))
    one(s,'shade',ink(flat('hand-lady-lace'),.02,.42),px0,R0[0]+40,R0[1]+60,k,f=lambda t:D(turn=ht(t),x=130*lift(t),y=150*lift(t)),z=1,rate=30)
    at(s,'hand-lady-lace',px0,*R0,k,f=H,z=3,rate=30)
    rx,ry=P_(rg,2.4);sit=(560,160)
    sp=[(0,3000,-250),(.5,2620,260),(.75,2620,260),(1.25,2330,520),(1.5,2330,520),(2.1,rx+190,ry-190),(2.35,rx+190,ry-190)]
    def spider(t):
        if t<2.35:x,y=path(sp,t);mv=on(t,0,.5) or on(t,.75,1.25) or on(t,1.5,2.1);return D(x=x,y=y,turn=-135+180-0+6*sin(t*30)*mv+180,s=1)
        if t<3.45:w=P_(rg,t);return D(x=w[0]+190+26*sin(t*26),y=w[1]-190-26*sin(t*26),turn=225+5*sin(t*26))
        J=[(3.45,rx+190,ry-190,225),(sl[0]-.05,2520,420,250),(sl[1]-.2,2520,420,250),(sl[1]+.02,2450,1000,200),(sl[2]-.2,2450,1000,200),(sl[2]+.02,2250,1900,330)]
        if t<5.2:
            x,y,a=path(J,t);h=0
            for p,q in zip(J,J[1:]):
                if p[0]<=t<q[0] and p[1]!=q[1]:h=sin(pi*(t-p[0])/(q[0]-p[0]))
            return D(x=x,y=y-60*h,turn=a+4*sin(t*31),s=1+.35*h)
        u=lin(5.2,5.55,t);e=P_(sit,t)
        if t<fin-.12:return D(x=mix(2250,e[0],u),y=mix(1900,e[1],u)-60*sin(pi*u),turn=mix(330,380,u),s=1+.4*sin(pi*u))
        u=lin(fin-.12,fin+.3,t);return D(x=mix(e[0],e[0]+140,u),y=mix(e[1],e[1]-420,u),turn=380+360*u,s=1+.8*sin(pi*u))
    lg=lambda i:lambda t:7*sin(t*(24 if (t<2.35 or 3.45<t<5.2) else 5)+i*1.7)
    s.put('bird-spider',0,0,960,(.5,.45),f=spider,parts={f'leg_{a}_{b}':lg(i+j*.9) for i,a in enumerate('abcd') for j,b in enumerate(('left','right'))},z=7,rate=30)
    s.put('hand-stone-grab',0,0,1500,(.5,.9),f=lambda t:(lambda e,u:D(x=e[0]+60,y=mix(-700,e[1]+330,u*u),s=1.25-.25*u,turn=14-6*u,sy=1-.06*land(t,fin,8),show=t>fin-.3))(P_(sit,fin),lin(fin-.3,fin,t)),z=6,rate=30)
    s.put('star-shaded',rx-10,ry,300,'mid',f=lambda t:D(s=.55+.4*sin(t*9),turn=60*t,show=on(t,.9,1.0) or on(t,1.35,1.5) or on(t,2.1,2.3)),z=4,rate=30)
    dust(s,fin,1000,1500,260,1.7,z=8)
    h=shake(*[(q,.9) for q in sl],(fin,2));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03);s.save()

if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

from s8lib import *

@shot
def kitchen_weather():
    s=Shot('kitchen-weather',7.8,.3,(801,104));dimbg(s,'kitchen',.62)
    sx,sy,sh=800,2090,1300;lt=3.75;bk=5.0
    j=lambda t:2.4*sin(t*47)*(ss(5.95,6.1,t)+ss(.2,1.2,t)*(1-ss(2.6,3,t))+on(t,lt,lt+.35)*2)
    s.put('cook-stove',sx,sy,sh,f=lambda t:D(turn=.25*j(t)),z=1,rate=30)
    kx,ky=sx+80,sy-sh*.70
    lid=lambda t:on(t,bk+.9,bk+1.15)
    s.put('dragon-kettle',kx,ky,620,f=lambda t:D(turn=j(t),y=-14*abs(sin(t*23))*ss(.3,1.2,t)*(1-ss(2.6,3,t)),**sq(-.10*ss(bk+.2,bk+.8,t)*(1-ss(bk+.95,bk+1.1,t))+.12*land(t,bk+1.05,7))),z=2,rate=30)
    sp=(kx-265,ky-330);C=lambda t:path([(0,900,500),(2.3,1900,430),(bk,1960,430),(bk+1.0,sp[0],sp[1]-40),(9,sp[0],sp[1]-40)],t)
    for i in range(9):
        t0=.35+i*.24;s.put('photo-smoke-billow',0,0,300,'mid',f=(lambda t0,i:lambda t:(lambda u:D(x=mix(sp[0],C(t)[0]-150+37*i,u)-120*sin(pi*u),y=mix(sp[1],C(t)[1],u**.7),s=.2+1.0*u,turn=60*u*(-1)**i,show=0<=t-t0<1.0))(lin(t0,t0+1.0,t)))(t0,i),z=3,flip=i%2==0,rate=30)
    s.put('photo-cloud-big',0,0,760,'mid',f=lambda t:D(x=C(t)[0]+16*sin(t*2),y=C(t)[1]+10*sin(t*3)+20*pulse(t,lt,6)*sin(t*60),s=max(.03,ss(.8,2.4,t)*(1-.97*ss(bk+.1,bk+1.0,t)))*(1+.12*pulse(t,lt,5)),show=on(t,.8,bk+1.0)),z=6,rate=30)
    r0,r1=2.45,4.6
    def rn(i,t):u=((t-r0)*2.3+i*.618)%1;return D(x=C(t)[0]-330+(i*151)%680-40*u,y=C(t)[1]+190+900*u,turn=3,s=.7+.5*((i*7)%5)/5,show=r0+.1*(i%4)<t<r1)
    drops(s,'rain',16,rn,1.35,z=5)
    BX,BY,BH=2130,2120,1330
    s.put('baker-table',BX,BY,BH,f=lambda t:D(y=-40*sin(pi*lin(r0+.1,r0+.35,t))-70*sin(pi*lin(lt+.03,lt+.3,t)),turn=.8*sin(t*36)*on(t,r0,lt)),parts=D(head=lambda t:7*ss(r0-.3,r0,t)*(1-ss(4.9,5.1,t))-6*ss(5.3,5.5,t)+2*sin(t*5)),z=4,rate=30)
    s.put('photo-lightning-tree',BX-250,430,900,'top',f=lambda t:D(show=on(t,lt,lt+.07) or on(t,lt+.12,lt+.3),sx=1 if t<lt+.1 else -1.1),z=7,rate=30)
    top=BY-BH*.485
    for i in range(4):puff(s,'photo-smoke-billow',lt+.06+.03*i,BX-250,top-60,330,(i-1.5)*420,-180-60*(i%2),1.0,1.4,z=9)
    s.put('cake-and-pie',BX-60,top+95,350,f=lambda t:D(s=max(.05,ss(lt+.08,lt+.3,t)+.35*spring(t-lt-.3,2.4,4)),y=-7*abs(sin(t*6)),show=t>lt+.08),z=8,rate=30)
    r=random.Random(3)
    for i in range(16):
        n=('snowflake-1','snowflake-3','snowflake-6')[i%3];x=BX-60+r.uniform(-480,480);t0=5.95+.075*i;h=r.uniform(140,240)
        own(s,f'snow{i}',ink(small(flat(n),.4),.97),h,0,0,'mid',f=(lambda t0,x,i:lambda t:(lambda u:D(x=mix(sp[0],x,min(1,u)),y=mix(sp[1],top-150+45*sin(i*2.1),min(1,u)**2)-900*min(1,u)*(1-min(1,u)),s=.3+.7*min(1,u*2),turn=170*min(u,1.05)+i*20,show=u>0))((t-t0)*1.25))(t0,x,i),z=10)
    h=shake((lt,1.4));s.cam=lambda t:(1440+h(t)[0]+40*ss(4,5.5,t),1080+h(t)[1],1.03+.05*ss(5.0,6.5,t));s.save()

@shot
def hare_barrel():
    s=Shot('hare-barrel',7.6,.6,(802,126));dimbg(s,'porch',.42,1.05)
    BX,BY,BH=1180,2110,820;p1,dv,p2=1.65,3.65,4.8
    rum=lambda t:on(t,.4,1.5)*(.4+.6*lin(.4,1.5,t))+on(t,dv+.35,p2)*1.5
    ex=6.1;wk=lambda t:max(0,t-ex);bx=lambda t:-520*wk(t)**1.3;by=lambda t:-70*abs(sin(wk(t)*13))-26*abs(sin(t*21))*rum(t)
    s.put('barrel-oak',BX,BY,BH,f=lambda t:D(x=bx(t)+5*sin(t*40)*rum(t),y=by(t),turn=3.2*sin(t*26)*rum(t)+6*sin(wk(t)*13),sy=1-.05*pulse(t,p1,7)-.08*pulse(t,p2,6)-.06*pulse(t,dv+.3,8)),z=4,rate=30)
    up=lambda t:ss(p1,p1+.16,t)*(1-ss(2.75,3.0,t))+ss(p2,p2+.18,t)+.12*spring(t-p1-.16,2.2,3.4)*(t<2.75)+.12*spring(t-p2-.18,2.2,3)
    s.put('donkey-rearing',BX-10,BY-330,1100,f=lambda t:D(x=bx(t),y=by(t)+1000*(1-up(t)),turn=4*sin(t*4),show=t>p1-.05 and (up(t)>.02)),parts=D(head=lambda t:5*sin(t*6),forelegs=lambda t:7*sin(t*11)),z=2,rate=30)
    HX=2240
    def hare(t):
        if t<dv+.4:
            sc=ss(p1,p1+.12,t);x=130*sc*(1-ss(3.05,3.35,t))-470*ss(3.05,3.35,t);y=-190*sin(pi*lin(p1+.02,p1+.32,t))-60*abs(sin(t*18))*on(t,3.05,3.35)
            return D(x=x,y=y,turn=-9*sc*(1-ss(2.7,3,t))-12*ss(3.35,3.5,t),sy=1-.16*sin(pi*lin(dv-.2,dv,t)),show=t<dv)
        return D(show=False)
    ear=D(ear=lambda t:6*sin(t*17)*(t<3.4),farear=lambda t:-6*sin(t*15)*(t<3.4),head=lambda t:4*sin(t*3))
    s.put('hare-porter',HX,2120,1250,f=hare,parts=ear,z=6,rate=30)
    def div(t):u=lin(dv,dv+.45,t);return D(x=mix(HX-470,BX,ss(0,.8,u)),y=1495-760*sin(pi*min(u/.9,1)*.62)+1500*max(0,u-.55)**1.3*1.9,turn=-175*ss(.1,.75,u),s=1-.3*u)
    for nm,z_,a_,b_ in(('diva',6,dv,dv+.24),('divb',3,dv+.24,dv+.45)):s.put('hare-porter',0,0,1250,'mid',f=(lambda a_,b_:lambda t:{**div(t),'show':a_<=t<b_})(a_,b_),parts=ear,z=z_,rate=30,name=nm)
    s.put('hare-porter',BX+50,0,640,f=lambda t:D(x=bx(t),y=BY-330-1050+by(t)+1000*(1-up(t))+14*sin(t*8),turn=7*sin(t*8),show=t>p2,sy=1-.12*pulse(t,p2+.2,6)),parts=ear,z=3,rate=30,name='rider')
    for q,n in((p1,3),(p2,5)):
        for i in range(n):puff(s,'photo-smoke-billow',q+.02*i,BX-150+100*i,BY-BH+60,230,(i-n/2)*380,-330,.9,1.3,z=5,flip=i%2==0)
    h=shake((p1,.5),(p2,.8));s.cam=lambda t:(1440-60*ss(3.2,5,t)+h(t)[0],1080-60*ss(p2,p2+.4,t)+h(t)[1],1.04);s.save()

@shot
def llama_barber():
    s=Shot('llama-barber',7.8,.75,(803,96));asis(s,'hay-fog',k=1.15)
    PX,PY,PH=1080,2130,1720;hx,hy,k=pt('poodle-sitting',(478,60),PX,PY,PH);B=(1.55,2.35,3.1);nod=lambda t:6*beat(t,B,.3)
    s.put('poodle-sitting',PX,PY,PH,f=lambda t:D(sy=1+.008*sin(t*3)),parts=D(tail=lambda t:6*sin(t*9),head=lambda t:2*sin(t*2)+nod(t)*.5-5*ss(4.0,4.2,t)*(1-ss(5.2,5.5,t))),z=3,rate=30)
    sz=lambda t:1-.26*ss(B[0]+.1,B[0]+.2,t)-.30*ss(B[1]+.1,B[1]+.2,t)-.5*ss(B[2]+.1,B[2]+.2,t)
    s.put('haycock',hx+10,hy+230,800,f=lambda t:D(s=max(.05,sz(t)+.05*spring(t-B[0]-.2,3,5)+.05*spring(t-B[1]-.2,3,5)),x=-120*(1-sz(t)),turn=nod(t)+2*sin(t*2),show=t<B[2]+.2),z=5,rate=30)
    LX,LY,LH=2330,2170,1850
    pull=6.0
    def ll(t):
        w=1-ss(.2,1.1,t);bi=beat(t,B,.4)+.55*sin(pi*lin(6.5,7.0,t));return D(x=900*w-230*bi+(260*ss(4.55,4.65,t))*(1-ss(5.0,5.4,t)),y=-40*abs(sin(t*11))*w,turn=-11*bi+9*ss(4.55,4.65,t)*(1-ss(5.0,5.4,t))+1.5*sin(t*13)*on(t,1.9,4.2))
    s.put('llama',LX,LY,LH,f=ll,z=6,rate=30)
    r=random.Random(5)
    for q in B:
        for i in range(5):s.put('haycock',hx+150,hy+60,120,'mid',f=(lambda q,vx,vy,w:lambda t:(lambda u:D(x=vx*u,y=vy*u+1500*u*u,turn=w*u,show=0<=u<1.2))(t-q-.1))(q,r.uniform(-300,420),r.uniform(-700,-200),r.uniform(-400,400)),z=7,rate=30)
    s.put('bird-nest',hx+20,hy+190,470,f=lambda t:(lambda q:D(turn=2*sin(t*5)*(t>3.3)+20*q,x=260*q,y=60*q,s=(.6+.4*ss(B[2]+.1,B[2]+.25,t))*(1-.35*q),show=t>B[2]+.1))(ss(6.75,6.95,t)),z=9,rate=30)
    lt=lambda t:ll(t);pk=4.5
    def bird(t):
        u=ss(3.5,3.7,t);x=hx+20;y=hy-130+240*(1-u)
        if t<5.6:v=sin(pi*lin(pk,pk+.22,t));return D(x=x+330*v,y=y-60*v-12*abs(sin(t*12)),turn=14*v+7*sin(t*12),show=t>3.45)
        q=lin(5.6,6.1,t);tx,ty=1830,455;return D(x=mix(x,tx,q),y=mix(y,ty,q)+arc(q,330)-12*abs(sin(t*12))*(q>=1)+(ll(t)['y'] if q>=1 else 0),turn=10*sin(t*14))
    s.put('sparrow-singing',0,0,330,f=bird,z=8,rate=30)
    s.cam=lambda t:(1440+110*ss(4.6,6,t),1080-20*ss(1,3,t),1.03);s.save()

@shot
def door_dentist():
    s=Shot('door-dentist',7.8,.05,(804,112));dimbg(s,'old-paper',.62,.9,floor='boards-slant',fy=1800,light=(.45,.5,.45,.8))
    DX,DY,DH=2290,1880,1650;b=mask('door-gothic');k=DH/(b[3]-b[1]);hw=(b[2]-b[0])*k/2;sl,fly,ld=1.45,1.55,2.05;NX,NY=1530,2010
    one(s,'hole',ink(flat('door-gothic'),.04),((b[0]+b[2])/2,b[3]),DX,DY,k*1.02,z=0)
    s.put('bulldog-sitting',640,2100,1280,f=lambda t:D(sy=1+.01*sin(t*4),x=-40*pulse(t,sl,6),turn=-3*pulse(t,sl,5),**{}) if t<5.35 else (lambda u:D(x=(NX-640)*u,y=-90*abs(sin(u*9.4))-60*u,sx=1-.9*ss(.8,1,u),s=1-.25*u,show=u<1))(lin(5.35,6.0,t)),parts=D(head=lambda t:3*sin(t*2.5)-5*ss(3.7,3.9,t)*(1-ss(4.8,5,t))),z=5,rate=30)
    M=pt('bulldog-sitting',(865,195),640,2100,1280)
    def pos(t):
        if t<fly:return DX,DY,0
        u=lin(fly,ld,t);wk=max(0,t-6.35);return mix(DX,NX,u)-900*wk**1.4,mix(DY,NY,u)+arc(u,380)-60*abs(sin(wk*14)),-360*u if u<1 else 5*sin(wk*14)+4*sin(t*34)*on(t,2.75,3.1)
    op=lambda t:(1-ss(sl-.12,sl,t))*.8+.85*(ss(3.2,3.45,t)*(1-ss(6.0,6.15,t)))
    def leaf_(t):x,y,a=pos(t);T=math.radians(a);cx,cy=x,y-DH/2;dx,dy=-hw,DH/2;return D(x=cx+dx*cos(T)-dy*sin(T),y=cy+dx*sin(T)+dy*cos(T),turn=a,sx=1-op(t),sy=1-.05*land(t,ld,6))
    one(s,'back',ink(flat('door-gothic'),.04),((b[0]+b[2])/2,b[3]),0,0,k,f=lambda t:D(x=pos(t)[0],y=pos(t)[1],show=ld<=t<6.2,turn=pos(t)[2]),z=3,rate=30)
    at(s,'door-gothic',(b[0],b[3]),0,0,k,f=leaf_,z=6,rate=30)
    def knob(t):
        x,y,a=pos(t);w=2*hw*(1-op(t));T=math.radians(a);dx,dy=-hw+w*.9,DH*.06;return x+dx*cos(T)-dy*sin(T),y-DH/2+dx*sin(T)+dy*cos(T)
    def mouth(t):return M[0]-40*pulse(t,sl,6),M[1]+3*sin(t*2.5)
    rope(s,'rope',mouth,knob,z=7,show=lambda t:t<fly+.32)
    # the man who shuts the door
    GX=2030
    def man(t):
        if t<6.2:push=ss(.9,1.2,t)*(1-ss(sl-.15,sl,t));return D(x=-150*push+110*ss(sl-.12,sl,t),y=-130*sin(pi*lin(fly,fly+.3,t)),turn=-8*push+9*ss(sl-.1,sl,t)*(1-ss(2.1,2.4,t))+3*sin(t*3))
        u=lin(6.2,6.9,t);return D(x=110+(DX-GX-110)*u,y=-190*u+arc(u,160),turn=26*u,s=1-.35*u,sx=1-.9*ss(.8,1,u),show=u<1)
    s.put('grand-gentleman',GX,2150,1250,f=man,parts=D(head=lambda t:-5*ss(2.3,2.5,t)*(1-ss(4,4.2,t))+5*ss(4.3,4.5,t)),z=8,rate=30)
    def hoo(t):
        if t<5.9:u=ss(3.4,3.95,t);bw=beat(t,(4.1,),.5);return D(x=-330*u,y=70*u-50*abs(sin(u*9)),s=.75+.25*u,sx=.1+.9*ss(0,.25,u),turn=-22*bw-14*ss(4.75,4.95,t)*(1-ss(5.15,5.3,t)),show=t>3.4)
        return D(x=-330-900*max(0,t-6.35)**1.4,y=70-60*abs(sin(max(0,t-6.35)*14+1)),turn=5*sin(t*9))
    s.put('hoopoe-dandy',NX,2010,1130,f=hoo,parts=D(head=lambda t:4*sin(t*7)),z=7,rate=30)
    dust(s,ld,NX,2030,190,1.5,z=8)
    h=shake((sl,1.0),(ld,1.2));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03);s.save()

@shot
def train_scenery():
    s=Shot('train-scenery',8.0,.2,(805,150));k=1.34;C=(1440,800);b=mask('window-leaded');W_=(b[2]-b[0])*k;H_=(b[3]-b[1])*k;x0,x1,y0,y1=C[0]-W_/2+30,C[0]+W_/2-30,C[1]-H_/2+30,C[1]+H_/2-30
    asis(s,'brick-wall',1440,800,.78,z=0);tw=2880*.74;v=1050
    day=lambda t:x0-60+v*max(t-1.75,-99);jog=lambda t:9*sin(t*17)*on(t,0,9)
    for i in range(3):asis(s,'ga-mountains',0,810,.74,z=1,name=f'day{i}',f=(lambda i:lambda t:D(x=day(t)+tw*(i+.5)-2*i,y=5*sin(t*13)))(i),flip=i==1,rate=30)
    for i in range(5):s.put('summer-tree',0,1650,1050,f=(lambda i:lambda t:D(x=day(t)+200+i*760+(1.0-1)*0+260*(t-1.75)*1.0,y=6*sin(t*13+i)))(i),z=2,flip=i%2==0,rate=30)
    p0=2.95;px=lambda t:x0-450+v*(t-p0)
    s.put('shetland-pony',0,1560,1080,f=lambda t:D(x=px(t)+(0 if t<5.4 else 0),y=-46*abs(sin(t*12)),turn=2.5*sin(t*12),show=t>p0-.1),parts=D(head=lambda t:4*sin(t*12)),z=5,rate=30)
    ne=lambda t:px(t)-1350
    rope(s,'tow',lambda t:(ne(t)-20,1050),lambda t:(px(t)-130,1040-46*abs(sin(t*12))),z=4,th=.8,show=lambda t:t>p0)
    for i in range(2):asis(s,'night-lake',0,810,.74,z=3,name=f'night{i}',f=(lambda i:lambda t:D(x=ne(t)-tw*(i+.5)+2*i,y=5*sin(t*13),show=t>p0))(i),flip=i==1,rate=30)
    dimbg(s,'boards',.42,1,holes=[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],z=6,light=(.5,.45,.5,.8),name='wall')
    w=flat('window-leaded').resize((767,592),Image.LANCZOS);a=np.asarray(w.convert('L')).astype(float);yy=np.mgrid[0:592,0:767][0];al=np.asarray(w.getchannel('A')).astype(float);al=np.where((a>120)&(yy<170),0,al)
    for p0_,p1_ in((24,145),(189,358),(402,574),(617,740)):al[165:565,p0_:p1_]=0
    w=grey(a/255*1.0,al/255);one(s,'win',w,(383,296),*C,k*2,z=7)
    mt=lambda t:1500-430*ss(6.1,6.45,t)-330*ss(6.7,7.0,t)-200*ss(7.25,7.5,t)+40*spring(t-6.45,2.5,3)+40*spring(t-7.0,2.5,3)
    s.put('moon',1770,0,360,'mid',f=lambda t:D(y=mt(t),turn=6*sin(t*5),show=t>6.0),z=4,rate=30);rope(s,'mr',lambda t:(1770,60),lambda t:(1770,mt(t)-150),z=4,show=lambda t:t>6.0)
    zz=lambda t:ss(6.5,7.1,t);sw=lambda t,p=0:2.2*sin(t*8.5+p)
    s.put('muff-lady',560,2560,1750,f=lambda t:D(turn=sw(t)+9*zz(t),y=10*abs(sin(t*8.5))),parts=D(head=lambda t:5*ss(2.3,2.6,t)*(1-ss(3.6,3.9,t))-5*ss(4.1,4.4,t)*(1-zz(t))+5*zz(t)),z=9,rate=30)
    s.put('dapper-man',2230,2330,1330,f=lambda t:D(turn=sw(t,1)-7*zz(t),y=10*abs(sin(t*8.5+1))-120*sin(pi*lin(2.75,3.0,t))),parts=D(head=lambda t:-6*ss(2.4,2.7,t)*(1-ss(3.7,4.0,t))+6*ss(4.2,4.5,t)*(1-zz(t))-6*zz(t)),z=9,rate=30)
    s.cam=lambda t:(1440,1080+5*sin(t*17),1.03+.03*ss(0,3,t));s.save()

@shot
def bell_sloth():
    s=Shot('bell-sloth',7.8,.3,(806,100));b_=60/100;dimbg(s,'field-storm',.75,1.1,light=(.5,.6,.6,.8))
    AX,AY,AH=1440,2210,2280;b=mask('bell-arch');k=AH/(b[3]-b[1]);P=lambda p:(AX+(p[0]-(b[0]+b[2])/2)*k,AY+(p[1]-b[3])*k)
    BL,BR=P((478,300)),P((748,300));pu=[.6+b_*i for i in range(6)];fall=4.35;lnd=4.75
    dn=lambda t:beat(t,pu,.42)*(t<fall);sl=6.35
    s.put('bell-arch',AX,AY,AH,parts=D(bell_left=lambda t:D(turn=24*sin((t-.6)*2*pi/b_/1)*ss(.6,1,t),show=t<fall),bell_right=lambda t:25*spring(t-sl,1.5,.8)),f=lambda t:D(turn=.5*sin(t*2*pi/b_)*ss(.6,1,t)),z=1,rate=30)
    ry=lambda t:1240+330*dn(t)
    rope(s,'rl',lambda t:(BL[0]+20*sin(t*9),BL[1]+90),lambda t:(BL[0]+10,ry(t)-10),z=2,show=lambda t:t<fall)
    rope(s,'rr',lambda t:(BR[0],BR[1]+90),lambda t:(BR[0]+130+30*sin(t*1.3),1210+90*ss(5.6,sl,t)-40*spring(t-sl,1.5,2)),z=2)
    b2=mask('rope-climber')
    s.put('rope-climber',BL[0]+10,0,1040,(.36,0),f=lambda t:D(y=ry(t)-60+(0 if t<fall else 1700*(t-fall)**2*1.2 if t<lnd-.08 else 330),turn=8*sin(t*10)*(t<fall),show=t<lnd),flip=True,parts=D(legs=lambda t:4*sin(t*21),head=lambda t:5*sin(t*10)),z=4,rate=30)
    s.put('church-bell',BL[0]+60,0,1150,f=lambda t:(lambda u,w:D(y=mix(BL[1]+300,2120,u*u)-55*abs(sin(w*12)),x=-560*w**1.3,s=.38+.62*u,turn=(5*sin(w*12) if w>0 else 9*spring(t-lnd,3,3)),show=t>=fall+.02,sy=1-.12*land(t,lnd,7)))(lin(fall,lnd,t),max(0,t-6.0)),z=6,rate=30)
    s.put('sloth',BR[0]+130,0,640,(.60,.03),f=lambda t:D(x=30*sin(t*1.3),y=1190+90*ss(5.6,sl,t)-40*spring(t-sl,1.5,2),turn=5*sin(t*1.3)-14*pulse(t,sl,1.5)),z=5,rate=30)
    dust(s,lnd,BL[0]+60,2140,220,1.5,z=7)
    h=shake((lnd,1.6));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03+.03*ss(5,6.3,t));s.save()

@shot
def ink_rooster():
    s=Shot('ink-rooster',7.6,.3,(807,118));dimbg(s,'old-paper',.5,.9,floor='boards',fy=1700,light=(.45,.5,.5,.8))
    q=flat('inkwell-quill');wp=[(0,560),(150,560),(270,570),(300,620),(300,902),(0,902)];k=2.05;X,Y=960,2130
    out,ld=1.75,2.55;yl=Y-(890-600)*k
    one(s,'well',cutpoly(q,wp),(145,890),X,Y,k*1.15,f=lambda t:D(turn=3*sin(t*34)*on(t,.9,out)+6*spring(t-out-.1,2.5,3),sy=1-.1*pulse(t,out,6)-.1*land(t,6.0,7)),z=5,rate=30)
    pl=cutpoly(q,wp,True);TK=(912,655)
    sc=lambda t:.35+.65*ss(out,ld,t)
    GX,GH=1810,1560;kg=GH/(mask('game-cock')[3]-mask('game-cock')[1])
    def cock(t):
        u=lin(out,ld,t);st=beat(t,(3.0,3.4,3.8),.3);cr=ss(4.35,4.55,t)*(1-ss(5.5,5.7,t));x=mix(X+20,GX,u)+90*(ss(3,3.3,t)+ss(3.4,3.7,t)+ss(3.8,4.1,t))*.55;y=mix(yl+330,2120,u)+arc(u,900)-50*st
        return D(x=x,y=y,s=sc(t),turn=(30*sin(pi*u) if u<1 else 0)+7*cr+4*sin(t*9)*on(t,3,4.2)+3*sin(t*50)*cr,sy=1-.15*land(t,ld,7)+.06*cr,show=t>out)
    s.put('game-cock',0,0,GH,f=cock,parts=D(head=lambda t:7*ss(4.35,4.5,t)*(1-ss(5.5,5.7,t))-7*beat(t,(3.0,3.4,3.8),.3),tail=lambda t:5*sin(t*8)),z=4,flip=True,rate=30)
    s.cast[-1]['z']=6
    def plume(t):
        if t<out:w=ss(.8,1.0,t);return D(x=X+30,y=yl-26+20*sin(t*30)*w*.5,turn=5*sin(t*2)*(1-w)+9*sin(t*27)*w,s=1.12)
        c=cock(t);a=math.radians(c['turn']);b=mask('game-cock');dx=-(TK[0]-90-(b[0]+b[2])/2)*kg*c['s'];dy=(TK[1]-60-b[3])*kg*c['s']*c['sy'];u=lin(out,ld,t)
        return D(x=c['x']+dx*cos(a)-dy*sin(a),y=c['y']+dx*sin(a)+dy*cos(a),turn=-20*u+c['turn']+5*sin(t*8+.6),sx=mix(1,-1,ss(.15,.5,u)),s=1.12*mix(1,.88,u))
    one(s,'plume',pl,(165,585),0,0,k*.95,f=plume,z=3,rate=30)
    r=random.Random(2)
    ab=[(r.uniform(-1000,1000),r.uniform(-1900,-900)) for _ in range(12)]
    drops(s,'ink',12,lambda i,t:(lambda u:D(x=X+ab[i][0]*u,y=yl+ab[i][1]*u+3200*u*u,turn=math.degrees(math.atan2(-ab[i][0],ab[i][1]+6400*u)),show=0<u<1.1))(t-out),.6,z=7,g=.02)
    e=6.0;own(s,'chick',halo(flat('chick-hatching'),6),760,X+10,yl+130,f=lambda t:(lambda u:D(y=700*(1-u)-40*spring(t-e-.2,2.5,3),show=t>e-.05,turn=6*sin(t*14)))(ss(e-.05,e+.2,t)),z=4)
    s.cam=lambda t:(1440+60*ss(2,3,t)*(1-ss(5.8,6.2,t)),1080,1.03+.05*ss(4.2,4.6,t)*(1-ss(5.6,6.1,t)));s.save()

@shot
def sea_laundry():
    s=Shot('sea-laundry',8.0,.4,(808,92));dimbg(s,'ga-cabin',.36,1.05);g0=2.6
    line=lambda x,t:470+130*(1-((x-1440)/1700)**2)+14*sin(t*2+x*.004)-60*ss(5.3,5.6,t)+50*spring(t-5.4,2.4,2.5)
    P=[(-300+i*435,) for i in range(9)]
    for i in range(8):rope(s,f'l{i}',(lambda i:lambda t:(P[i][0]-3,line(P[i][0],t)))(i),(lambda i:lambda t:(P[i+1][0]+3,line(P[i+1][0],t)))(i),z=2,th=.8,rate=15)
    it=[('manta-ray',480,1050,180,.96,3.55),('sculpin',-900,500,0,.5,0),('octopus-curling',1330,980,180,.97,0),('flatfish',2080,1050,0,.03,4.15)]
    gust=lambda t:ss(g0,g0+.35,t)*(1-ss(3.3,3.8,t))
    fig={}
    for i,(n,x,h,tr,py,go) in enumerate(it):
        px=.5 if n!='stingray' else .02
        if n=='flatfish':px=.86
        def f(t,i=i,x=x,go=go,n=n,tr=tr):
            sw=5*sin(t*2.1+i*.9)+gust(t)*(-46+22*sin(t*15+i))
            if go and t>go:
                q=t-go;return D(x=x-700*q-500*q*q,y=line(x,t)-260*q-520*q*q+70*sin(q*12),turn=tr+sw*(1-ss(0,.4,q))+(-40*ss(0,.5,q) if n!='stingray' else 70*ss(0,.5,q)),sx=1-.28*max(0,sin(q*12)) if n!='stingray' else 1,sy=1 if n!='stingray' else 1-.3*max(0,sin(q*12)))
            if n=='octopus-curling' and t>5.35:q=t-5.35;u=lin(5.35,5.95,t);return D(x=mix(x,1700+ (0),u),y=mix(line(x,5.35),880,u*u),turn=tr,s=1-.2*u,sy=1-.2*land(t,5.95,6),show=True)
            return D(x=x,y=line(x,t),turn=tr+sw)
        pr={'manta-ray':D(tail=lambda t:9*sin(t*6),wing=lambda t:6*sin(t*12),wing_far=lambda t:-6*sin(t*12)),'stingray':D(tail=lambda t:8*sin(t*5)),'octopus-curling':D(left=lambda t:4*sin(t*4),right=lambda t:-4*sin(t*4)),'flatfish':D(tail=lambda t:6*sin(t*9)),'sculpin':{}}[n]
        s.put(n,0,0,h,(px,py),f=f,parts=pr,z=4 if n!='octopus-curling' else 7,rate=30)
    bd=[('finch',330,3.0,True),('junco',560,3.3,False),('indigo-bunting',1060,3.55,False),('tanager',1560,5.15,True),('vireo',1850,5.3,False),('phoebe',2430,3.8,False)]
    for j,(n,x,go,fl) in enumerate(bd):
        s.put(n,0,0,240,(.5,.86),f=(lambda x,go,j:lambda t:(lambda q:D(x=x+(-1)**j*500*q+200*q,y=line(x,t)-14*beat(t,(.5+.37*j,1.6+.21*j),.2)-900*q-500*q*q+60*sin(q*20),turn=8*sin(t*3+j)+20*q*(-1)**j,sx=1 if q==0 else .6+.4*abs(cos(q*18)),show=q<1.3))(max(0,t-go)))(x,go,j),z=6,flip=fl,rate=30)
    r=random.Random(8)
    dp=[(r.choice((480,1330,2080))+r.uniform(-220,220),r.uniform(0,1.3)) for _ in range(12)]
    drops(s,'drip',12,lambda i,t:(lambda u:D(x=dp[i][0],y=1300+1500*u*u,show=0<u<.75))(((t-dp[i][1])%1.3) if dp[i][1]<t<3 else -1),.55,z=5)
    s.put('old-woman-cane',2020,2190,1330,f=lambda t:D(x=(900-420*ss(.3,2.4,t)-800*ss(4.2,5.3,t)),y=-24*abs(sin(t*7))*(on(t,.3,2.4) or on(t,4.4,5.3)),turn=2.5*sin(t*7)*(on(t,.3,2.4) or on(t,4.4,5.3))+6*gust(t)+5*ss(6.6,6.8,t)*sin(t*10),sy=1-.14*land(t,5.95,6)),z=6,rate=30)
    for i in range(9):leaf(s,LV[(i*7)%len(LV)],0,0,150,f=(lambda i:lambda t:(lambda q:D(x=3300-3600*q-120*i,y=500+170*i-300*q+110*sin(q*9+i),turn=500*q+40*i,show=0<q<1.15))((t-g0+.15-.05*i)*.85))(i),z=9)
    s.cam=lambda t:(1440+60*ss(4.5,5.8,t)-60*gust(t),1080+30*ss(5.3,6,t),1.04);s.save()

@shot
def bath_diver():
    s=Shot('bath-diver',7.8,.1,(809,86));dimbg(s,'attic-room',1.15,1,light=(.5,.5,.6,.85));TX,TY,TH=1440,2140,1000;tb=mask('bathtub');k=TH/(tb[3]-tb[1]);rim=TY-TH+70
    tug,dv,sk,sh=1.75,2.75,4.35,5.15;h_=lambda t:9*abs(sin(t*30))*on(t,sh-.35,sh+1.2)
    go=lambda t:900*ss(6.75,8.3,t)-60*sin(pi*lin(6.4,6.85,t));bob=lambda t:1.6*sin(t*7)*ss(6.6,6.9,t)
    s.put('bathtub',TX,TY,TH,f=lambda t:D(x=go(t),sy=1-.03*pulse(t,tug,7)-.04*pulse(t,dv,6),turn=.7*sin(t*33)*on(t,sh-.35,sh+1.0)+bob(t),y=-h_(t)),z=5,rate=30)
    dk=lambda t:path([(0,300),(1.0,-120),(1.7,-60),(9,-60)],t)[0]
    def duck_(t):
        if t<dv:return D(x=dk(t),y=26*sin(t*4)+900*ss(tug,tug+.18,t)+40*beat(t,(1.35,),.2),turn=4*sin(t*4)-20*ss(tug,tug+.18,t),show=t<tug+.18)
        return D(show=False)
    s.put('duck',TX,rim+190,760,f=duck_,parts=D(head=lambda t:7*sin(t*5),tail=lambda t:8*sin(t*9)),z=3,rate=30)
    for q,h in((tug,560),(dv,900),(sk+.4,700),(sh,980)):
        for j,d in enumerate((-330,330)):s.put('splash-open-crown',TX+d*(1 if h>600 else .3),rim+130,h*.75,f=(lambda q:lambda t:(lambda u:D(s=max(.05,sin(pi*min(1,.15+.85*u))),sy=.5+.8*u,show=0<=t-q<.55))(lin(q,q+.55,t)))(q),z=4,flip=j==1,rate=30)
    r=random.Random(1)
    for i in range(9):x=r.uniform(-260,260);t0=1.95+i*.09;s.put('photo-bubble',TX+x,rim+60,90+90*r.random(),'mid',f=(lambda t0,i:lambda t:(lambda u:D(y=-330*u,x=40*sin(u*7+i),s=.3+.8*u,show=0<u<.75))(t-t0))(t0,i),z=4,rate=30)
    up=lambda t:ss(dv,dv+.35,t)*(1-ss(sk,sk+.45,t))
    hd=lambda t:rim+800-710*up(t)+30*spring(t-dv-.35,2,3)
    hb=mask('helmet-diver');hc=flat('helmet-diver');own(s,'diver',cutpoly(hc,[(0,0),(1240,0),(1240,670),(0,670)]),950,TX-10,0,f=lambda t:D(y=hd(t),s=.78+.22*up(t),turn=4*sin(t*3),show=on(t,dv,sk+.45)),z=2)
    s.put('duck',TX-110,0,400,f=lambda t:D(y=hd(t)-770*(.78+.22*up(t))-10*abs(sin(t*9)),turn=6*sin(t*3+1),show=on(t,dv,sk+.45)),parts=D(head=lambda t:9*sin(t*8)),z=3,rate=30,name='rider')
    u2=lambda t:ss(sh,sh+1.5,t);sy_=lambda t:rim+110+560*(1-u2(t))+20*sin(t*3)*u2(t)
    s.put('schooner',TX,0,1000,f=lambda t:D(x=go(t),y=sy_(t),turn=3*sin(t*2.2)+5*(1-u2(t)),s=.5+.5*u2(t),show=t>sh),z=2,rate=30)
    s.put('duck',TX+60,0,330,f=lambda t:D(x=go(t),y=sy_(t)-880*(.5+.5*u2(t)),turn=5*sin(t*3),show=t>sh),parts=D(head=lambda t:9*sin(t*7)),z=3,rate=30,name='top')
    h=shake((sh,.5));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1]-90*ss(dv,dv+.6,t)*(1-ss(sk,sk+.5,t))-60*ss(sh+.4,sh+1.4,t),1.05);s.save()

@shot
def beetle_buttons():
    s=Shot('beetle-buttons',7.8,.05,(810,120));o,c=2.55,5.35
    op=lambda t:ss(o,o+.55,t)*(1-ss(c,c+.4,t))+.06*spring(t-o-.55,2,3)
    th=lambda t:.012*sin(t*2*pi*1.2)
    dimbg(s,'brick-wall',.35,1,light=(.5,.6,.3,.55),z=-20)
    s.put('stone-fireplace',1440,1850,1130,z=0)
    for i in range(6):s.put('photo-candle-flame',1235+80*i,1700,620,f=(lambda i:lambda t:D(sy=.75+.35*noise(t,i,.12)+.2*(i%2),sx=1.6,turn=9*noise(t,i+9,.2)))(i),z=1,rate=30)
    own(s,'crick',halo(lit(flat('cricket'),1.6),6),520,1500,2040,f=lambda t:D(y=-60*abs(sin((t-3.2)*2*pi))*on(t,3.2,5.2),turn=6*sin(t*21)*on(t,3.2,5.2)),z=2)
    a=tone(fit(src('cloth-stripes'),620,900,.42,1),.62,.8,.6)
    sh=np.clip(np.linspace(1.0,1.0,620),0,1)
    for d,nm in((-1,'L'),(1,'R')):
        b=a if d<0 else a[:,::-1];e=np.ones(620);e[-10:]*=.35;e[-60:-54]*=.5
        im=grey((b*e[None,:])[::1] if d<0 else (b*e[None,::-1]));one(s,'cloth'+nm,im,((620,450) if d<0 else (0,450)),1440-d*0+(70 if d<0 else -20),1080,2.6,f=(lambda d:lambda t:D(x=d*820*op(t),turn=d*7*op(t),s=1+th(t)))(d),z=4 if d<0 else 3,rate=30)
    F=('rose-beetle','burying-beetle')
    for i in range(4):
        y=290+i*530;d=-1 if i%2 else 1;t0=.95+i*.27;b0=c+.35+.17*(3-i)
        def f(t,i=i,y=y,d=d,t0=t0,b0=b0):
            sl=(4 if i==2 else i);yy=y
            if t<t0:return D(x=1450,y=yy,turn=9*sin(t*3+i)+20*beat(t,(t0-.25,),.25),s=1+th(t))
            if t<b0:u=ss(t0,t0+.75,t);return D(x=1450+d*2050*u,y=yy-150*u+20*sin(t*30),turn=d*(100-15*0)*ss(0,.2,u)+7*sin(t*34),show=u<1)
            u=ss(b0,b0+.45,t);w=0 if i!=2 else 260;return D(x=mix(1450+d*2050,1450+w,u),y=yy+20*sin(t*30)*(1-u),turn=-d*90*(1-ss(.75,1,u))+(35*ss(.8,1,u) if i==2 else 0)+7*sin(t*34)*(u<1)+9*sin(t*9)*(i==2 and t>6.9),s=1+th(t))
        lg=lambda q:(lambda t:6*sin(t*33+q))
        n=F[i%2];own(s,f'b{i}',halo(lit(small(flat(n),.75),1.5),7),560,0,0,'mid',f=f,z=6)
    # the cricket comes to the collar
    own(s,'crick2',halo(lit(flat('cricket'),1.6),6),520,1440,0,f=lambda t:(lambda u:D(y=2300-330*u-60*abs(sin(t*9))*u,turn=6*sin(t*20),show=t>6.75,x=-520))(ss(6.8,7.05,t)),z=7)
    s.cam=lambda t:(1440,1080+30*sin(t*.8),1.03+.05*ss(3,4.6,t)*(1-ss(c-.2,c+.2,t)));s.save()

@shot
def doctor_snake():
    s=Shot('doctor-snake',7.8,.08,(811,94));dimbg(s,'parlor',.36,1);BX,BY,BH=1910,2110,980;mx,my,kb=pt('sleeper-small-bed',(452,140),BX,BY,BH)
    sick=lambda t:1-ss(4.0,4.2,t)
    s.put('sleeper-small-bed',BX,BY,BH,f=lambda t:D(sy=1+.02*sin(t*5)*sick(t)+.012*sin(t*2.5)-.05*pulse(t,4.0,5),turn=.8*sin(t*23)*sick(t)*on(t,.0,1.0)+1.0*sin(t*30)*on(t,3.0,4.0)),parts=D(head=lambda t:4*sin(t*9)*sick(t)+4*sin(t*2)*(1-sick(t)),),z=3,rate=30)
    F=lit(flat('secretary-bird'),1.7);cutp=[(700,232),(745,222),(775,215),(840,225),(840,540),(690,540)];bare=cutpoly(F,cutp,True)
    SX,SY,SK=640,2130,1.5;ft=(560,1070);bk=(770,205)
    def bird(t):
        w=1-ss(0,1.0,t);li=ss(1.25,1.5,t)*(1-ss(2.2,2.4,t));pe=ss(2.7,2.85,t)*(1-ss(3.0,3.2,t));pl=ss(3.05,3.3,t)*(1-ss(4.1,4.3,t));hc=beat(t,(5.55,6.0),.18);st=ss(6.75,6.95,t)
        return D(x=SX-900*w-90*pl-120*pulse(t,4.0,4)*0+70*st,y=SY-34*abs(sin(t*11))*(w>0)-90*hc,turn=33*li+27*pe-15*pl+3*sin(t*7)*on(t,3.2,4.0)-9*beat(t,(4.45,),.35)+16*st,sy=1-.06*hc)
    for nm,im,a,b_ in(('bare',bare,0,4.45),('full',F,4.45,5.1),('bare2',bare,5.1,99)):one(s,nm,small(im,.7),(ft[0]*.7,ft[1]*.7),0,0,SK/.7,f=(lambda a,b_:lambda t:{**bird(t),'show':a<=t<b_})(a,b_),z=5,rate=30)
    def beak(t):g=bird(t);a=math.radians(g['turn']);dx,dy=(bk[0]-ft[0])*SK,(bk[1]-ft[1])*SK*g['sy'];return g['x']+dx*cos(a)-dy*sin(a),g['y']+dx*sin(a)+dy*cos(a)
    sb=mask('black-snake-wavy');SL=sb[2]-sb[0]
    fr=4.0
    def snake(t):
        A_=beak(t);M_=(mx,my)
        if t<fr:
            d=math.hypot(M_[0]-A_[0],M_[1]-A_[1])+90;an=math.degrees(math.atan2(M_[1]-A_[1],M_[0]-A_[0]));return D(x=A_[0],y=A_[1],turn=an-24*0+3*sin(t*30),sx=max(.05,d/(SL*1.05)),sy=.55+.2*sin(t*31),show=t>3.02)
        u=lin(fr,4.45,t);return D(x=A_[0],y=A_[1],turn=mix(0,250,u)+20*sin(t*40),sx=1-.7*u,sy=.8-.45*u,show=t<4.45)
    SN=halo(lit(flat('black-snake-wavy'),3.2),10);own(s,'snake',SN,(sb[3]-sb[1])*1.05,0,0,(0,.22),f=snake,z=6)
    # the second one looks out
    own(s,'two',SN,560,mx,my,(.97,.95),f=lambda t:(lambda u:D(s=1,sx=.1+.9*u,sy=.4+.6*u,turn=22+9*sin(t*9),show=t>6.45))(ss(6.45,6.75,t)),z=4)
    s.cam=lambda t:(1440,1080,1.03+.06*ss(1,2.8,t)*(1-ss(4,4.5,t)));s.save()

@shot
def rocker_derby():
    s=Shot('rocker-derby',7.8,.6,(812,138));b=60/138;V=1250;rolld(s,'ga-cotton',lambda t:-V*t,.55)
    R=[('rocker-ladder-back','opossum',1380,1900,1100,2,True,520,.47),('rocker-spindle','cat-tabby-sitting',700,2060,1120,4,False,780,.50),('rocking-chair','dog-black-sitting',2050,2150,1200,6,False,800,.50)]
    lane=[lambda t:path([(0,1380),(2,2250),(4,1500),(5.3,1520),(7.8,1250)],t)[0],lambda t:path([(0,640),(2,1350),(4,2300),(5.3,900),(7.8,560)],t)[0],lambda t:path([(0,2200),(2,620),(4,700),(5.3,2200),(7.8,2420)],t)[0]]
    ov=5.0;stp=lambda t:ss(6.6,7.0,t)
    for i,(c,a,_,y,h,z,fl,ah,sf) in enumerate(R):
        def f(t,i=i,y=y):
            p=t*2*pi/b/1.0+i*1.4;am=1-.35*stp(t);return D(x=lane[i](t)+55*sin(p),y=y-90*max(0,sin(p))*am,turn=15*sin(p+.6)*am)
        s.put(c,0,0,h,(.5,.97),f=f,z=z,rate=30)
        def g(t,i=i,y=y,h=h,sf=sf,f=f):
            q=f(t);a_=math.radians(q['turn']);dy=-h*sf-55*max(0,sin(t*2*pi/b+i*1.4-.5));return D(x=q['x']-dy*sin(a_),y=q['y']+dy*cos(a_),turn=q['turn']*.6+4*sin(t*9+i)+(14*sin(t*18) if on(t,ov,ov+.6) else 0))
        pr={'cat-tabby-sitting':{},'dog-black-sitting':{},'opossum':D(tail=lambda t:18*sin(t*8),head=lambda t:9*sin(t*7)),'x':{}}[a]
        s.put(a,0,0,ah,f=g,parts=pr,z=z+1,flip=fl,rate=30)
    # the sofa wins
    sx=lambda t:path([(ov-.2,-1500),(6.2,1300),(7.8,1950)],t)[0]
    so=lambda t:D(x=sx(t)+60*sin(t*2*pi/b),y=2300-120*abs(sin(t*2*pi/b/2)),turn=7*sin(t*2*pi/b/1),show=t>ov-.2)
    s.put('sofa',0,0,1000,f=so,z=9,rate=30)
    s.put('donkey',0,0,1250,f=lambda t:(lambda q:D(x=q['x']+30,y=q['y']-330-50*abs(sin(t*2*pi/b/2+.5)),turn=q['turn']*.7,show=q['show']))(so(t)),parts=D(head=lambda t:9*sin(t*9),tail=lambda t:12*sin(t*12),front_leg=lambda t:14*sin(t*14),hind_leg=lambda t:-14*sin(t*14),front_leg_far=lambda t:-14*sin(t*14),hind_leg_far=lambda t:14*sin(t*14)),z=10,rate=30)
    for i in range(14):puff(s,'photo-smoke-billow',.2+i*.52,700+(i*577)%1300,2090,170,-900,-160,.7,1.2,z=1,flip=i%2==0)
    s.cam=lambda t:(1440,1080+8*sin(t*2*pi/b),1.03);s.save()

@shot
def goose_choir():
    s=Shot('goose-choir',8.0,.4,(813,100));b=.6;dimbg(s,'ga-church',.5,1.05);PW=1690
    im=Image.fromarray((tone(np.rot90(src('boards'))[300:560,0:1500],.62)*255).astype('uint8')).resize((1000,173)).convert('RGBA')
    one(s,'pew',grey(np.asarray(im.convert('L'))/255*np.concatenate([np.full(14,1.5),np.full(6,.4),np.linspace(1,.55,153)])[:,None]),(500,0),1440,PW,3.1,z=6)
    B=[('canada-goose',850,900,False),('gannet',1210,1180,False),('teal-drake',1640,1050,False),('loon',1960,1250,True),('swan',2560,1500,True)];by=(1880,2060,2060,2080,2250)
    dk=4.75;note=[(.4,0),(.7,1),(1.0,2),(1.3,3),(1.6,4),(2.2,4),(2.5,3),(2.8,2),(3.1,1),(3.4,0),(3.9,9),(4.2,9)]
    fl_=[x[3] for x in B]
    for i,(n,x,h,fl) in enumerate(B):
        q=[a for a,k in note if k==i or k==9]
        def f(t,i=i,q=q):
            u=beat(t,q,.32);fr=max(0,t-dk-.02*i);d=-1 if i<2 else 1
            if i==3 and t>6.5:v=ss(6.55,6.8,t);return D(x=500,y=900*(1-v),sy=1+.12*beat(t,(6.95,7.4),.3),turn=3*sin(t*6))
            return D(y=-70*u+8*sin(t*3+i)-1500*fr+2300*fr*fr,x=d*1000*fr,turn=-3*u+d*260*fr,sy=1+.14*u,sx=1-.05*u,show=fr<1.15)
        s.put(n,x,by[i],h,f=f,parts=D(head=(lambda q:lambda t:8*beat(t,q,.32)-3)(q)),z=5 if i==3 else (3+i%2),flip=fl,rate=30)
    dn=lambda t:ss(dk,dk+.14,t)+.1*spring(t-dk-.14,2.4,3)
    hee=lambda t:beat(t,(5.15,5.55,5.95),.32)
    s.put('donkey',1330,2740,1950,f=lambda t:D(y=1250*(1-dn(t)),turn=-9*hee(t)+2*sin(t*4),sy=1+.05*hee(t),show=t>dk-.02),parts=D(head=lambda t:-10*hee(t)+7*ss(6.6,6.8,t)),z=4,rate=30)
    r=random.Random(4)
    for i in range(12):
        n=('feather-flight','feather-heron','feather-owl')[i%3];x=r.uniform(300,2600);y=r.uniform(500,1200);s.put(n,x,y,70 if i%3==0 else 120,'mid',f=(lambda i,w:lambda t:(lambda u:D(x=130*sin(u*3+i),y=-300*min(1,u*3)+330*u,turn=60*sin(u*3+i)+i*40,show=u>0))(t-dk-.05))(i,0),z=8,rate=30)
    s.put('drum-major',400,2150,1330,f=lambda t:D(x=-140,turn=5*sin(t*2*pi/b/2)*(t<dk)-12*ss(dk,dk+.12,t)*(1-ss(6.3,6.6,t)),y=-120*sin(pi*lin(dk,dk+.3,t)),sy=1-.05*ss(5.1,5.3,t)*(1-ss(6.3,6.5,t))),parts=D(baton_arm=lambda t:16*sin(t*2*pi/b)*(t<dk or t>6.7)-18*on(t,dk,6.7),head=lambda t:5*sin(t*5)),z=9,rate=30)
    h=shake((dk+.05,1.1));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.04);s.save()

@shot
def leaf_drop():
    s=Shot('leaf-drop',7.8,.7,(814,90));asis(s,'pond-fall',k=1.15,y=900);TX,TY=1330,2090;th=2.55;ld=2.9;up=4.95;ag=6.75
    dimbg(s,'pond-fall',.55,1,light=(.45,.45,.6,.85),z=-49);s.cast=[c for c in s.cast if c['name']!='pond-fall']
    sh=lambda t:(on(t,3.4,4.8)*sin(t*38)+on(t,ag+.3,7.8)*sin(t*38))
    wt=lit(flat('winter-tree'),1.5);wb=wt.getbbox();one(s,'bare',halo(lit(flat('winter-tree'),1.3),2),((wb[0]+wb[2])/2,wb[3]),TX,TY,1800/(wb[3]-wb[1]),f=lambda t:D(show=fall(t)>.12,turn=.8*sh(t)+3*spring(t-ld,2,3)+1*sin(t),sx=1.05-.03*abs(sh(t))),z=1,rate=30)
    bt=flat('beech-tree');k=2100/1096;bt=bt.copy();crown=cutpoly(bt,[(0,0),(960,0),(960,960),(520,960),(500,985),(455,985),(430,960),(0,960)]);trunk=cutpoly(bt,[(0,960),(430,960),(455,985),(500,985),(520,960),(960,960),(960,1200),(0,1200)])
    one(s,'trunk',trunk,(478,1140),TX,TY+20,k,z=0)
    fall=lambda t:lin(th,ld,t)**2*(1-ss(up,up+.35,t))+.55*lin(ag,ag+.2,t)**2-.08*spring(t-ag-.2,2,3)
    def cr(t):
        q=fall(t);sq_=.62*ss(.75,1,q);return D(y=380*q,sy=1-sq_-.06*land(t,ld,6)+.10*spring(t-up-.35,2.4,3)*(t<ag),sx=1+.28*ss(.75,1,q)+.02*sin(t*3)*(q<.1),turn=1.0*sin(t*1.6)*(q<.1)+5*ss(up+.2,up+.4,t)*(1-ss(5.7,5.9,t))-6*ss(ag,ag+.2,t),x=8*sin(t*41)*on(t,4.55,up))
    one(s,'crown',crown,(478,960),TX,TY-(1140-960)*k+20,k,f=cr,z=3,rate=30)
    r=random.Random(6)
    leaf(s,LV[3],0,0,230,f=lambda t:(lambda u:D(x=1900+300*sin(u*8)*(1-u*.4),y=mix(820,1990,u),turn=70*sin(u*8+1),show=t>.35))(lin(.35,2.0,t)),z=6)
    for i in range(22):
        x=r.uniform(-900,900);a=r.uniform(-700,700);w=r.uniform(-1100,-300);leaf(s,LV[(i*11)%len(LV)],TX+x,1960,r.uniform(110,210),f=(lambda a,w,i:lambda t:(lambda u:D(x=a*min(u,1.1)+60*sin(u*5+i),y=min(120,w*u+1050*u*u),turn=300*min(u,1.2)+i*30+4*sin(t*4+i),show=u>0 and t<up+.1+.01*i))(t-ld))(a,w,i),z=5 if i%2 else 2)
    DX=2330
    s.put('doe',DX,2110,1000,f=lambda t:D(x=60*ss(1.4,1.9,t)*-1+190*ss(ld,ld+.2,t),y=-230*sin(pi*lin(ld,ld+.32,t))-90*sin(pi*lin(ag+.2,ag+.45,t)),turn=-6*ss(1.8,2.1,t)*(1-ss(th,th+.1,t)),sx=1 if not on(t,3.75,5.6) else -1),parts=D(head=lambda t:-11*ss(1.7,2.0,t)*(1-ss(th,th+.1,t))+5*sin(t*4),tail=lambda t:9*sin(t*13),front_leg=lambda t:5*sin(t*3)),z=7,rate=30)
    dust(s,ld,TX,2110,170,1.9,z=4)
    h=shake((ld,1.2),(ag+.2,.5));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03);s.save()

@shot
def zebu_pump():
    s=Shot('zebu-pump',8.0,.7,(815,108));dimbg(s,'gas-road',.42,1.05);S=[1.7,2.45,3.2,3.95];fl=4.7
    ZX,ZY,ZH=1010,2090,900;zf=flat('zebu');b=mask('zebu');k=ZH/(b[3]-b[1]);hp=[(573+80*cos(i*pi/20),96+56*sin(i*pi/20)) for i in range(40)];hump=cutpoly(zf,hp)
    g=lambda t:sum(ss(a+.18,a+.42,t)*w for a,w in zip(S,(.6,.9,1.1,1.2)))+sum(.18*spring(t-a-.42,2.6,4) for a in S)
    def zz(t):
        w=1-ss(0,1.2,t);u=max(0,t-fl);return D(x=ZX-1300*w+60*sin(u*2)+240*u,y=ZY-26*abs(sin(t*9))*(w>0)-90*u-260*u*u,turn=1.5*sin(t*3)-9*ss(fl-.25,fl+.3,t)+5*sin(u*3),sy=1-.05*beat(t,[a+.15 for a in S],.3))
    s.put('zebu',0,0,ZH,f=zz,parts=D(head=lambda t:5*beat(t,S,.5)-6*(1-ss(1.0,1.3,t)),tail=lambda t:5*sin(t*8),leg=lambda t:4*sin(t*9),hind_leg_far=lambda t:-4*sin(t*9)),z=4,rate=30)
    def hm(t):q=zz(t);a=math.radians(q['turn']);dx,dy=(573-(b[0]+b[2])/2)*k,(120-b[3])*k*q['sy'];return D(x=q['x']+dx*cos(a)-dy*sin(a),y=q['y']+dx*sin(a)+dy*cos(a),turn=q['turn']+2*sin(t*5),s=1+g(t))
    one(s,'hump',hump,(573,120),0,0,k,f=hm,z=5,rate=30)
    PX,PY,PK=2130,2110,1.0;pf=flat('yard-pump').transpose(Image.FLIP_LEFT_RIGHT);w=pf.width;X=lambda x:w-x
    hd=[(X(0),0),(X(655),0),(X(655),60),(X(610),110),(X(470),250),(X(380),420),(X(200),1100),(X(0),1100)]
    pc(s,'pump',[('body',cutpoly(pf,hd,True),(X(630),1250),0),('arm',cutpoly(pf,hd),(X(600),80),1,'body')],(X(630),1250),PX,PY,PK,f=lambda t:D(turn=1.2*sin(t*30)*beat(t,S,.4)),parts=D(arm=lambda t:-24*beat(t,S,.45)),z=6,rate=30)
    # who works the pump
    def rac(t):
        u=beat(t,S,.45);w_=ss(.3,1.2,t);j=ss(1.2,1.5,t);x=mix(3300,PX+590,w_);y=mix(2110,1880,j)-arc(j,300)*-1 if 0 else mix(2110,1840,j)+(arc(j,260) if 0<j<1 else 0)
        r_=max(0,t-fl-.4);return D(x=x-60*u,y=y+190*u-20*abs(sin(t*13))*(w_<1),turn=-8*u+4*sin(t*4),sy=1-.12*u,sx=1)
    s.put('raccoon-walking',0,0,470,f=rac,z=7,flip=True,rate=30)
    s.put('water-ripple',PX-560,2110,110,'mid',f=lambda t:(lambda u:D(s=.3+u,show=0<u<1))((t*1.6)%1 if t<fl else -1),z=3,rate=30)
    for i,q in enumerate(S):s.put('splash-swoop',PX-470,1560,260,f=(lambda q:lambda t:(lambda u:D(s=max(.05,sin(pi*u)),y=220*u,x=-60*u,show=0<u<1))(lin(q+.1,q+.5,t)))(q),z=5,rate=30)
    # the next customer
    tx=lambda t:path([(5.1,-600),(7.0,1330),(8,1400)],t)[0]
    s.put('box-turtle',0,2110,520,f=lambda t:D(x=tx(t),y=-22*abs(sin(t*17))*on(t,5.1,6.9),turn=2.5*sin(t*17)*on(t,5.1,6.9)-5*ss(6.9,7.1,t)),parts=D(head=lambda t:-8*ss(6.8,7,t)+5*sin(t*6),front_leg=lambda t:13*sin(t*17)*on(t,5.1,6.9),hind_leg=lambda t:-11*sin(t*17)*on(t,5.1,6.9)),z=8,rate=30)
    s.cam=lambda t:(1440,1080-50*ss(fl,fl+.8,t)*(1-ss(6,7,t)),1.03);s.save()

@shot
def fish_dinner():
    s=Shot('fish-dinner',7.8,.08,(816,84));dimbg(s,'parlor',.45,1,y=0);TX,TY,TH=1440,2190,1120;tt=TY-TH*.80
    ol,cs,yk,cl=1.75,4.15,4.75,5.35
    s.put('banquet-table',TX,TY,TH,f=lambda t:D(sy=1-.03*pulse(t,cl,6)-.02*pulse(t,ol,6)),z=5,rate=30)
    P=flat('stock-pot');lp=[(0,0),(1640,0),(1640,300),(1130,300),(1060,345),(640,385),(230,345),(150,300),(0,300)];kp=.62;PX,PY=1440,tt+190
    pb=P.getbbox();print('pot',pb)
    one(s,'pot',cutpoly(P,lp,True),(632,950),PX,PY,kp,f=lambda t:D(turn=1.6*sin(t*34)*(on(t,.9,ol)+on(t,cl,cl+.7)),sy=1-.07*pulse(t,cl,6)),z=7,rate=30)
    lu=lambda t:ss(ol,ol+.25,t)*(1-ss(cl-.12,cl,t))
    one(s,'lid',cutpoly(P,lp),(632,330),PX,PY-(950-330)*kp,kp,f=lambda t:D(x=560*lu(t)*1.0,y=-520*sin(pi*.5*min(1,lu(t)*1.0))-10*abs(sin(t*30))*on(t,.9,ol),turn=38*lu(t)+2.5*sin(t*31)*on(t,.9,ol)),z=8,rate=30)
    up=lambda t:ss(ol+.05,ol+.35,t)*(1-ss(cl-.35,cl-.1,t))+.07*spring(t-ol-.35,2.2,3)
    fk=.8;FH=950
    s.put('fisherman',PX+10,PY-90,FH,f=lambda t:D(sy=max(.05,up(t)),turn=4*sin(t*3)-14*ss(cs-.3,cs-.05,t)*(1-ss(cs,cs+.15,t))+9*ss(yk-.1,yk,t),show=t>ol),parts=D(rod_arm=lambda t:-15*ss(cs-.3,cs-.05,t)+27*ss(cs,cs+.12,t)-20*ss(yk-.1,yk,t),head=lambda t:7*sin(t*6),net_arm=lambda t:8*sin(t*5)),z=6,rate=30)
    joy=lambda t:abs(sin(t*9))*on(t,ol+.2,3.4)
    # guests
    gl=(560,1700);gr=(2330,1700)
    def left(t):
        if t<yk:return D(x=gl[0]+40*ss(2,2.5,t),y=gl[1]-80*joy(t),turn=-56+5*sin(t*4)+10*ss(2.0,2.4,t))
        u=lin(yk,cl-.05,t);return D(x=mix(gl[0]+40,PX,u),y=mix(gl[1],PY-420,u)+arc(u,620),turn=-46+230*u,s=1-.55*u,show=u<1)
    s.put('scup',0,0,900,(.45,.5),f=left,parts=D(tail=lambda t:11*sin(t*10),fin=lambda t:9*sin(t*13)),z=3,rate=30)
    s.put('sheepshead',0,0,980,(.55,.5),f=lambda t:D(x=gr[0]-40*ss(2,2.5,t)+210*ss(cl,cl+.15,t)-120*ss(6.6,6.9,t),y=gr[1]-80*joy(t+.17)-160*sin(pi*lin(cl,cl+.3,t))+60*ss(6.0,6.5,t),turn=54-5*sin(t*4)-8*ss(2.0,2.4,t)*(1-ss(4.6,4.8,t))+12*ss(cl,cl+.15,t)+3*sin(t*40)*on(t,5.7,7.8)),parts=D(tail=lambda t:9*sin(t*10),fin=lambda t:9*sin(t*13)),z=3,rate=30)
    def tip(t,p,h,L,f):q=f(t);a=math.radians(q['turn']+p);return q['x']+L*cos(a),q['y']+L*sin(a),q
    s.put('top-hat',0,0,330,f=lambda t:(lambda q:D(x=q['x']+330,y=q['y']-560,turn=12+4*sin(t*4),show=t<yk) if t<yk else (lambda u:D(x=gl[0]+370+60*u,y=gl[1]-560+min(980,2300*u*u-300*u),turn=12+110*min(1,u*1.5)))(t-yk))(left(min(t,yk-.001))),z=4,rate=30)
    s.put('kerchief' if 0 else 'scroll-ribbon',0,0,10,f=lambda t:D(show=False),z=0) if 0 else None
    # the line of the rod
    def rodtip(t):return PX+(-260 if t<cs else -430)+(330*ss(yk-.1,yk,t)),PY-90-FH*.97*up(t)
    rope(s,'line',lambda t:rodtip(t),lambda t:(lambda q:(mix(rodtip(t)[0],q['x']+330,lin(cs,cs+.2,t)),mix(rodtip(t)[1],q['y']-330,lin(cs,cs+.2,t))))(left(min(t,cl-.06))),z=9,th=.22,show=lambda t:on(t,cs,cl-.12))
    for q in(cl,):s.put('splash-open-crown',PX,PY-330,620,f=(lambda q:lambda t:(lambda u:D(s=max(.05,sin(pi*min(1,.2+.8*u))),show=0<=t-q<.45))(lin(q,q+.45,t)))(cl-.12),z=6,rate=30)
    for i in range(5):puff(s,'photo-smoke-billow',5.8+.35*i,PX+60*(i%3-1),PY-400,200,(-1)**i*120,-430,1.2,1.3,z=6,flip=i%2==0)
    h=shake((cl,.8));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03+.04*ss(2,4,t)*(1-ss(cl,cl+.2,t)));s.save()

@shot
def hourglass_camel():
    s=Shot('hourglass-camel',8.0,.05,(817,80));dimbg(s,'cloth-check',.5,1.1,light=(.5,.5,.4,.7));k=1.72;C=(1440,1085);H=flat('hourglass');mid=(440,600)
    H=cutpoly(H,[(0,0),(1136,0),(1136,1175),(880,1185),(880,1266),(0,1266)]) if 0 else cutpoly(H,[(0,0),(1136,0),(1136,1020),(812,1020)]+[(434+378*cos(a_*pi/20),1121+98*sin(a_*pi/20)) for a_ in range(21)]+[(56,1020),(0,1020)])
    f1,f2=4.2,4.95;rot=lambda t:180*ss(f1,f2,t)+7*spring(t-f2,1.8,3)
    one(s,'glass',H,mid,*C,k,f=lambda t:D(turn=rot(t),x=6*sin(t*40)*on(t,f1-.35,f1)),z=1,rate=30)
    up=C[1]-(600-432)*k*1.0;lo=C[1]+(925-600)*k;nk=C[1]
    def fallin(t,a,b,c,x0,wlk,hsc):
        """stands on the upper sand, sinks at a, is in the neck at b, lands at c"""
        if t<a:return D(x=C[0]+x0+wlk(t),y=up-12*abs(sin(t*8)),show=True)
        if t<b:u=lin(a,b,t);return D(x=mix(C[0]+x0+wlk(a),C[0],ss(0,.8,u)),y=mix(up,nk+110,u),sx=1-.78*ss(.35,.9,u),sy=1+.25*ss(.4,.9,u),turn=8*sin(t*17)*(1-u))
        u=lin(b,c,t);return D(x=C[0]+hsc*ss(0,1,u),y=mix(nk+110,lo,u*u),sx=.22+.78*u,sy=1.25-.25*u,turn=0)
    pr=lambda i:D(head=lambda t:7*sin(t*3+i),tail=lambda t:8*sin(t*7),leg=lambda t:5*sin(t*8)*(t<1.7),hind_leg=lambda t:-5*sin(t*8)*(t<1.7))
    CH=430
    def c1(t):
        if t<f1:
            g=fallin(t,1.75,2.75,3.1,0,lambda t:80-130*lin(0,1.7,t),0);g['sy']=g.get('sy',1)*(1-.25*land(t,3.1,7));return g
        # the glass turns over with him in it
        a=math.radians(rot(t));u=ss(f1,f2,t);
        if t<f2:r=(925-600)*k;return D(x=C[0]-r*sin(a)*1.0,y=C[1]+r*cos(a),turn=rot(t))
        q=lin(f2,f2+.3,t);yt=C[1]-(925-600)*k
        if t<f2+.3:return D(x=C[0],y=mix(yt,up-30,q*q),turn=180-180*q)
        g=fallin(t,5.5,6.1,6.4,0,lambda t:0,-230);return g
    s.put('dromedary',0,0,CH,f=c1,parts=pr(0),z=3,rate=30)
    for i,(t0,x,n,h) in enumerate(((6.55,-20,'dromedary',CH),(7.05,205,'palm-tree',640))):
        s.put(n,0,0,h,f=(lambda t0,x:lambda t:(lambda u:D(x=C[0]+x*u,y=mix(nk+110,lo+12*(x>0),u*u),sx=.22+.78*u,sy=(1.25-.25*u)*(1-.25*land(t,t0+.3,7)),turn=2*sin(t*5)*(u>=1),show=t>t0))(lin(t0,t0+.3,t)))(t0,x),parts=pr(2) if n=='dromedary' else {},z=2+i%2,rate=30,name=f'next{i}')
    s.cam=lambda t:(1440,1080+110*ss(2.5,3.1,t)*(1-ss(f1,f2,t))+100*ss(5.9,6.4,t),1.12+.03*sin(t*.7));s.save()
@shot
def swing_porch():
    s=Shot('swing-porch',8.0,.05,(818,102));P=(1440,250);L=1130;b=mask('porch-swing');k=1180/(b[2]-b[0]);cx,cy=(b[0]+b[2])/2,420
    up,rs=3.35,4.75
    def ang(t):
        a=20*sin(2*pi*(t-.1)/1.5)*(1-ss(1.3,1.7,t))*ss(0,.4,t)
        if t<up:return path([(1.35,0),(1.7,-34),(2.35,62),(3.0,-88),(3.35,-80)],t)[0]*(t>1.35)+a
        if t<4.45:u=lin(up,4.45,t);return mix(-80,360,u*u*(1.6-.6*u))
        return 360+16*spring(t-4.45,1.3,2.2)
    def rm(t):
        if t<rs:return 0
        return path([(rs,0),(5.15,-28),(5.6,62),(6.05,-40),(6.65,180)],t)[0]+7*spring(t-6.65,2,3)
    a=tone(fit(src('porch'),1300,1100,.62),.55,1.1)*vig(1300,1100,.5,.5,.45,.85);im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.5));v=(np.asarray(im)/255*50).round()/50
    one(s,'house',grey(v),(650,550),1440,1080,2.75,f=lambda t:D(turn=rm(t),s=1+.28*ss(rs,5.3,t)*(1-ss(6.4,6.7,t))),z=-50,rate=30)
    def rot(t,dx,dy):A_=math.radians(ang(t));return P[0]+dx*cos(A_)-dy*sin(A_),P[1]+dx*sin(A_)+dy*cos(A_)
    loc=lambda t,p:rot(t,(p[0]-cx)*k,L+(p[1]-cy)*k)
    for nm,d,p in(('l',-90,(190,212)),('r',90,(612,196))):
        rope(s,'rope'+nm,(lambda d:lambda t:rot(t,d,0))(d),(lambda p:lambda t:loc(t,p))(p),z=2,th=.75)
        rope(s,'top'+nm,(lambda d:lambda t:(P[0]+d*.6,-250))(d),(lambda d:lambda t:rot(t,d,0))(d),z=2,th=.75)
    at(s,'porch-swing',(cx,cy),0,0,k,f=lambda t:D(x=loc(t,(cx,cy))[0],y=loc(t,(cx,cy))[1],turn=ang(t)),parts=D(leg=lambda t:6*sin(t*9),leg_far=lambda t:-6*sin(t*9),head=lambda t:5*sin(t*3)),z=3,rate=30)
    fl=lambda t,q,y0,y1:mix(y0,y1,lin(q,q+.38,t)**2)
    s.put('cat-tabby-sitting',430,0,720,f=lambda t:D(y=fl(t,6.7,-100,2090)-60*max(0,sin(pi*lin(7.08,7.3,t))),turn=mix(-200,0,ss(6.7,7.08,t))+3*sin(t*5),sy=1-.2*land(t,7.08,7),show=t>6.7),z=5,rate=30)
    s.put('rocking-chair',2470,0,1000,'mid',f=lambda t:D(y=fl(t,6.95,-600,1640),turn=mix(40,180,ss(6.95,7.33,t))+14*spring(t-7.33,2,3),show=t>6.95),z=5,rate=30)
    dust(s,7.33,2470,2080,150,1.0,z=6)
    h=shake((6.65,1.0),(7.33,.6));s.cam=lambda t:(1440+h(t)[0],1080+h(t)[1],1.03);s.save()

if __name__=='__main__':
    for n in sys.argv[1:] or W:
        try:W[n]()
        except Exception as e:import traceback;print('FAIL',n);traceback.print_exc(limit=-2)

@shot
def nest_emu():
    s=Shot('nest-emu',8.8,.1,(908,108));dk(s,'pond-fall',.5,1.2,depth=.3)
    im=flat('bird-nest');b=mask('bird-nest');P=lambda u,v:(b[0]+u*(b[2]-b[0]),b[1]+v*(b[3]-b[1]))
    fr=cutpoly(im,[P(-.02,.42),P(.27,.40),P(.40,.46),P(.55,.475),P(.70,.44),P(.80,.36),P(1.02,.30),P(1.02,1.02),P(-.02,1.02)])
    NX,NY,NH=1500,2420,1950;k=NH/(b[3]-b[1]);c=P(.5,1);sn=7.75
    sag=lambda t:10*ss(3.0,6,t)+3*sum(spring(t-q,2,3) for q in(1.0,2.4,3.2,4.0,5.7))
    N=lambda t:dict(turn=.35*sag(t)*.5,y=6*sag(t)+(0 if t<sn else 4200*(t-sn)**2))
    one(s,'nest',im,c,NX,NY,k,z=1,f=N,rate=30);one(s,'rim',fr,c,NX,NY,k,z=4,f=N,rate=30)
    up=lambda t:path([(0,0),(0.1,0),(2.2,0),(2.5,.13),(3.1,.13),(3.35,.26),(3.9,.26),(4.3,.38),(9,.38)],t)[0]
    e0=mask('emu')
    s.put('emu',NX+70,NY-130,2500,(.72,1),flip=True,f=lambda t:dict(s=.47+up(t),y=6*sag(t)+(0 if t<sn else 4200*(t-sn)**2),turn=2*sin(t*2)*(t>2.4)-9*ss(5.0,5.45,t)*(1-ss(5.8,6.1,t)),sy=1+.03*sum(spring(t-q,2.4,4) for q in(2.5,3.35,4.3))),z=2,rate=30)
    PX,PY=560,1690
    def oi(t):
        u=ss(-.1,.8,t);g=dict(x=-900*(1-u),y=-700*(1-u)**1.5,turn=0,sy=1-.1*spring(t-1.0,2.6,4))
        if t>1:g['turn']=14*ss(1.3,1.5,t)*(1-ss(2.25,2.35,t))-9*ss(2.4,2.5,t)-7*ss(3.2,3.35,t)-9*ss(4.0,4.3,t)+9*ss(6.2,6.4,t)
        g['y']+=6*sag(t)*.3 if t<sn else 0
        if t>sn+.1:v=t-sn-.1;g['y']+=(-260*sin(pi*min(1,v/.4)))
        return g
    s.put('baltimore-oriole',PX,PY,470,(.55,.92),f=oi,parts=P30(head=lambda t:6*sin(t*3)) if any(p['name']=='head' for p in rigof('baltimore-oriole')) else {},z=6,rate=30)
    s.put('earthworm',PX+260,PY-330,60,'mid',f=lambda t:(lambda o:dict(x=o['x'],y=o['y'],turn=20+16*sin(t*17),s=1,show=t<5.5))(oi(t)),z=7,rate=30)
    for i in range(14):leaf(s,LV[i%14],NX,1500,150,(lambda i:lambda t:(lambda u:dict(x=(i-6.5)*170*u,y=-700*u+1500*u*u,turn=300*u+i*30,show=0<u<1.2))(t-(2.45 if i<7 else 4.25)))(i),z=5)
    s.put('evergreen',9999,9999,10) if 0 else None
    s.cam=lambda t:(mix(1330,1440,ss(2.9,4.4,t)),mix(1500,1080,ss(2.6,4.4,t)),mix(1.55,1.0,ss(2.4,4.4,t))+.05*ss(6,7.6,t));s.save()

@shot
def long_catch():
    s=Shot('long-catch',9,.1,(909,120));b=.5;WL=1640;dk(s,'ga-lake',.7,1.15,depth=.3,scale=1.3)
    BX,BH=760,1050;J=[1.2+.5*i for i in range(12)]
    pull=lambda t:sum(ss(q,q+.22,t)*430 for q in J if q<6.6)
    tug=lambda t:sum(sin(pi*lin(q-.12,q+.3,t)) for q in J if q<6.6)
    w=BH*1047/850
    bf=lambda t:dict(turn=-9*tug(t)+2*sin(t*40)*(0.8<t<1.2),sy=1-.04*tug(t))
    s.put('photo-sea-rock',BX-40,WL-90,760,(.5,0),z=3);setf(s,k=1700/(mask('photo-sea-rock')[2]-mask('photo-sea-rock')[0]))
    s.put('fishing-boy',BX,WL+20,BH,(.5,1),f=bf,parts=P30(head=lambda t:5*tug(t)+6*ss(7.2,7.4,t)),z=5,rate=30)
    def tip(t):a=math.radians(bf(t)['turn']);vx,vy=.485*w,-BH*.985;return BX+vx*cos(a)-vy*sin(a),WL+20+vx*sin(a)+vy*cos(a)
    LX=1900;IT=[('pollock',330,90,(.02,.5),760),('tuba',760,0,(.62,.0),720),('holstein',800,-78,(.98,.25),1050),('church-bell',620,0,(.5,.0),600),('sturgeon',300,90,(.02,.5),1230)]
    im=tn(flat('rope-length'),.6,1).rotate(32,expand=True,resample=Image.BICUBIC);B=im.getchannel('A').getbbox();im=im.crop(B);c=im.height//2;im=im.crop((80,c-26,im.width-80,c+26))
    def seg(t):x,y=tip(t);return x,y
    fig(s,'line-a',im,0,0,16,(0,.5),f=lambda t:(lambda p:dict(x=p[0],y=p[1],sx=math.hypot(LX-p[0],-300-p[1])/(16*im.width/im.height),turn=math.degrees(math.atan2(-300-p[1],LX-p[0]))))(tip(t)),z=4,rate=30)
    sw=lambda t:30*sin(t*2.4)
    fig(s,'line-b',im,LX,0,16,(0,.5),f=lambda t:dict(x=sw(t),y=-320,sx=(WL+500)/(16*im.width/im.height) if t<1.3 else max(.01,(WL+330-pull(t)+430)/(16*im.width/im.height)),turn=90),z=2,rate=30)
    y0=WL+140
    for i,(n,h,tu,pv,ln) in enumerate(IT):
        off=y0+sum(q[4] for q in IT[:i])
        s.put(n,LX,0,h,pv,f=(lambda off,tu,i:lambda t:dict(x=sw(t)*(1-.1*i)+10*tug(t)*sin(t*40),y=off-pull(t)*(1),turn=tu+6*sin(t*3-i)+7*tug(t)*(-1)**i,show=-1500<off-pull(t)<WL+1300))(off,tu,i),z=2+(i%2),rate=30)
    # at the end of the line: the one who fishes from below
    end=y0+sum(q[4] for q in IT)
    s.put('fishing-boy',LX+120,0,980,(.5,.0),flip=True,f=lambda t:dict(x=sw(t),y=mix(2600,WL-690,ss(6.7,7.0,t))+40*spring(t-7.0,2,2.5),turn=5*sin(t*3)*(t>7)-8*sin(pi*lin(8.0,8.4,t)),show=t>6.7),parts=P30(head=lambda t:-6*ss(7.2,7.4,t)),z=3,rate=30,name='other')
    wat(s,WL,6)
    for i,q in enumerate(J[:11]):s.put('splash-fan',LX,WL+90,380,(.5,1),f=(lambda q:lambda t:(lambda u:dict(sx=.7+.6*u,sy=max(.03,1.1*max(0,sin(pi*clamp(u/.42)))**.6),show=0<=u<.42))(t-q))(q),z=5,rate=30,name=f'sp{i}')
    s.cam=lambda t:(1440,1060,mix(1.16,1.0,ss(1.2,2.4,t))+.07*ss(7,8.6,t));s.save()

@shot
def tent_shadows():
    s=Shot('tent-shadows',9,.05,(910,96));dk(s,'ga-woods',.24,1.3,depth=.35);G=1960
    TX,TH=1560,1500;tw=TH*1239/734
    s.put('pup-tent',TX,G,TH,(.5,.93),f=lambda t:dict(sy=1+.05*spring(t-4.7,2,2.4),sx=1+.008*sin(t*31)*(4.4<t<6)),z=1,rate=30)
    gx,gy=TX-.17*tw,G-.50*TH   # the middle of the bright side
    grey_=.30
    def shp(n):return tn(flat(n),.10,.50)
    def on_(a,c,t):return a<=t<c
    fig(s,'sh-bird',shp('hands-open'),gx,gy,560,f=lambda t:dict(x=60*sin(t*2),y=30*sin(t*5),sx=1+.16*sin(t*11),sy=.9+.18*sin(t*11+.6),turn=-8,show=on_(.3,1.75,t)),z=2,rate=30)
    fig(s,'sh-dog',shp('hand-pinch-cuff'),gx,gy+20,620,f=lambda t:dict(x=-50+30*sin(t*3),turn=8*sin(t*13)-4,sy=1+.05*sin(t*26),show=on_(1.95,3.5,t)),z=2,rate=30)
    fig(s,'sh-dragon',shp('dragon'),gx,gy+20,470,f=lambda t:dict(s=.45+.9*ss(3.7,4.7,t),turn=4*sin(t*5),y=-10*sin(t*4),show=on_(3.7,6.2,t)),z=2,rate=30)
    # the public
    run=4.85
    def aud(n,x,h,fl,d,i):
        def f(t):
            clap=abs(sin(t*9+i))*(t<1.7 or 2.2<t<3.4);g=dict(y=-26*clap+90,turn=3*sin(t*3+i));fr=ss(3.8,4.0,t);g['sy']=1-.12*fr*(t<run)
            g['x']=9*sin(t*47)*fr*(t<run)
            if t>run+.07*i:u=t-run-.07*i;g.update(x=d*(400*u+4200*u*u),y=90-230*abs(sin(u*13)),sx=-1 if (d>0)==fl else 1,show=u<1.2)
            return g
        s.put(n,x,G+120,h,(.5,1),flip=fl,f=f,z=8,rate=30)
    aud('bobcat',430,760,False,-1,0);aud('woodchuck',1010,560,True,-1,1);aud('raccoon' if 0 else 'badger',2420,430,True,1,2)
    # who did it
    dx=TX+.17*tw
    def art(t):
        u=ss(6.3,6.8,t);bow=sin(pi*lin(7.0,7.5,t));return dict(x=260*u-60*(1-u),y=60*u-40*abs(sin(t*14))*(6.3<t<6.8),turn=22*bow,s=.7+.3*u,show=t>6.3)
    s.put('letter-carrier-rat' if 0 else 'marten',dx,G+20,430,(.5,1),flip=True,f=art,z=6,rate=30)
    def dr(t):u=ss(7.5,7.8,t);return dict(x=-420*(1-u)+90*0,y=0,turn=5*sin(t*6),sx=max(.05,u),show=t>7.5)
    s.put('dragon',dx+30,G-420,470,(.95,.5),f=lambda t:dict(dr(t),x=620*0),z=5,rate=30)
    s.put('photo-fire-ball',dx-560,G-540,330,(1,.6),f=lambda t:(lambda u:dict(sx=.3+1.0*ss(0,.12,u)+.1*sin(t*40),sy=1+.15*sin(t*31),show=0<u<.6))(t-8.15),z=7,rate=30)
    s.put('campfire-wood',2640,G+60,430,(.5,1),z=7);
    for i in(0,1,2):s.put('photo-fire-ball',2640+(i-1)*60,G-20,330,(.1,.5),f=(lambda i:lambda t:dict(turn=-90+9*sin(t*9+i*2),sx=1+.2*sin(t*13+i*2),sy=.55))(i),z=6,rate=30,name=f'fl{i}')
    s.cam=lambda t:(mix(1330,1440,ss(4.4,5,t))+130*ss(6.2,7,t),mix(1230,1130,ss(4.4,5,t)),mix(1.25,1.06,ss(4.3,4.9,t))+.10*ss(6.2,7.0,t));s.save()

@shot
def quilt_chase():
    s=Shot('quilt-chase',9,.75,(911,120));b=.5;nx,ny=5,4;PW,PH=590,560
    B_=['cloth-check','moss','boards','leaves-ground','cloth-stripes','pebbles','brick-wall','ga-cotton'];ctr=lambda c:(1440+(c[0]-2)*PW,1080+(c[1]-1.5)*PH)
    lt=lambda c:(c[0]+c[1])%2==0
    route=[(0,1),(1,1),(1,0),(2,0),(2,1),(2,2),(3,2),(3,1),(4,1),(4,2),(3,3),(2,3),(1,3),(1,2),(2,2)];t0=1.0
    def at_(k_):return ctr(route[max(0,min(len(route)-1,k_))])
    beat=lambda t:max(0,(t-t0)/(b*.8));last=len(route)-1
    def runner(t,lag):
        q=beat(t)-lag;q=max(0,min(last if lag==0 else last,q));n=int(q);f=q-n;u=ss(0,.62,f);(x0,y0),(x1,y1)=at_(n),at_(n+1);return mix(x0,x1,u),mix(y0,y1,u),sin(pi*u),(x1-x0),n,f
    heave=6.55
    def wave(t,c):   # the sleeper under the quilt turns over
        u=t-heave-.10*c[0];return sin(pi*clamp(u/.7))
    hits=[(t0+(i+.62)*b*.8,route[i+1]) for i in range(last)]+[(t0+(i+1.62)*b*.8,route[i+1]) for i in range(last)]
    r_=random.Random(9)
    for i in range(nx):
        for j in range(ny):
            c=(i,j);n=B_[(i*3+j*5)%8];a=fit(src(n),300,285,r_.uniform(.32,.5),x=r_.randint(0,300),y=r_.randint(0,200));a=tone(a/ max(.05,a.mean())*(.72 if lt(c) else .26),1,.55,.72 if lt(c) else .26)
            m=np.ones(a.shape);q=np.arange(300)%22<13;m2=a.copy()
            for e in(9,10):m2[e,:][q]=.98 if not lt(c) else .05;m2[-e,:][q]=.98 if not lt(c) else .05
            q=np.arange(285)%22<13
            for e in(9,10):m2[:,e][q]=.98 if not lt(c) else .05;m2[:,-e][q]=.98 if not lt(c) else .05
            x,y=ctr(c);my=[h for h,cc in hits if cc==c]
            fig(s,f'p{i}{j}',grey(m2),x,y,PH+6,f=(lambda c,my:lambda t:(lambda w:dict(s=1-.05*sum(spring(t-h,3,6) for h in my)+.16*w,y=-70*w,turn=5*w*(c[1]-1.5)*.5))(wave(t,c)))(c,my),z=1+(j%2),rate=30)
    AP=[('hare-leaping',(4,0)),('stag',(0,3)),('rose-beetle',(4,3)),('photo-turkey',(3,0)),('bittersweet',(0,0)),('acorn',(0,2)),('hickory-nuts',(1,2) if 0 else (0,1)),('pecan',(4,1)),('stoat',(2,1) if 0 else (3,3))]
    for n,c in AP:
        if n=='hickory-nuts':continue
        x,y=ctr(c);bb=mask(n);k=min(430/(bb[2]-bb[0]),430/(bb[3]-bb[1]));im=tn(flat(n),.0,.45) if lt(c) else tn(flat(n),.55,1)
        fig(s,'ap-'+n,im,x,y,k*(bb[3]-bb[1]),f=(lambda c:lambda t:(lambda w:dict(y=-70*w,s=1+.16*w,turn=7*w+(8*sin(t*9) if any(abs(beat(t)-i)<1.2 and abs(r[0]-c[0])+abs(r[1]-c[1])==1 for i,r in enumerate(route)) and t>t0 else 0)))(wave(t,c)))(c),z=4,rate=30)
    bed=(2,2)
    def goose(t):
        x,y,j_,dx,n,f=runner(t,0);w=wave(t,bed) if t>heave else 0;d=1
        for k_ in range(min(n,last-1)+1):
            e=at_(k_+1)[0]-at_(k_)[0]
            if e:d=-1 if e>0 else 1
        z=ss(7.7,8.1,t);return dict(x=x+(6*sin(t*14) if t<t0 else 0)-190*ss(7.3,7.7,t),y=y-190*j_-90*w+40*z,sx=d,s=1+.3*j_,turn=10*j_*-d+3*sin(t*3)*z)
    fig(s,'goose',tn(flat('canada-goose'),.12,1,.65),0,0,300,f=goose,z=7,rate=30)
    def fox(t):
        x,y,j_,dx,n,f=runner(t,1.0);d=1
        for k_ in range(min(n,last-1)+1):
            e=at_(k_+1)[0]-at_(k_)[0]
            if e:d=1 if e>0 else -1
        if t<t0:x,y=-500+0*t,at_(0)[1];
        u=lin(t0-.6,t0+.1,t);
        if t<t0+b*.8:x=mix(-500,at_(0)[0],u)
        w=wave(t,bed) if t>heave else 0;z=ss(7.7,8.1,t);return dict(x=x+170*ss(7.3,7.7,t),y=y-190*j_-90*w+30*z+40*ss(7.3,7.7,t),sx=d,s=1+.3*j_,turn=-9*j_*d+82*0*z,sy=1-.30*z)
    fig(s,'fox',tn(flat('photo-red-fox'),.0,1.0,.7),0,0,250,f=fox,z=8,rate=30)
    s.cam=lambda t:(mix(900,1440,ss(1.4,2.6,t)),1080,mix(1.45,1.02,ss(1.4,2.8,t))+.55*ss(7.4,8.7,t));s.save()

@shot
def fair_prize():
    s=Shot('fair-prize',9,.1,(912,108));dk(s,'ga-barn',.5,1.15,depth=.3);TB=1560
    slab(s,'cloth-check',TB,5,scale=1.05)
    s.put('photo-pumpkin-round',560,TB+150,820,(.5,1),f=lambda t:dict(turn=3*spring(t-1.5,2,3)+(4*sin(t*20) if 7.4<t<7.8 else 0),x=-1500*ss(7.8,8.8,t)*0),z=6,rate=30)
    s.put('gourds',1330,TB+190,700,(.5,1),f=lambda t:dict(sy=1-.05*spring(t-2.9,2.5,4)),z=6,rate=30)
    s.put('squash',2560,TB+230,420,(.5,1),z=8)
    s.put('pie-slice',1800,TB+430,440,(.5,1),f=lambda t:dict(x=250*ss(7.75,8.0,t),s=1-.97*ss(8.05,8.2,t),show=t<8.2),z=9,rate=30)
    win=4.3
    s.put('photo-opossum',2090,TB+220,830,(.5,1),f=lambda t:dict(sy=1+.008*sin(t*2)-.06*spring(t-win,2.5,4)+.05*sum(spring(t-q,3,6) for q in(8.2,8.5)),x=0),parts=P30(head=lambda t:7*ss(6.9,7.2,t)-9*sin(pi*lin(7.75,8.2,t))+4*sin(t*22)*(8.25<t<8.9)),z=7,rate=30)
    s.put('hickory-nuts',2190,TB-560,430,(.5,1),f=lambda t:dict(turn=8*sin(t*1.7)+10*spring(t-win,2,2)),z=6,rate=30)
    X=lambda t:path([(0,-700),(.9,620),(1.9,620),(2.4,1360),(3.2,1360),(3.8,1900),(6.1,1900),(7.0,3700),(9,3700)],t)[0]
    look=[(1.1,1.9),(2.55,3.2),(3.95,5.6)]
    def jd(t):
        ln=sum(ss(a,a+.2,t)*(1-ss(c-.2,c,t)) for a,c in look);mv=abs(X(t+.03)-X(t-.03))>3;sh=sin(t*17)*(1.45<t<1.85 or 2.85<t<3.15);return dict(x=X(t),y=40*ln-45*abs(sin(t*9))*mv-60*abs(sin(t*9))*(win+.1<t<5.4),turn=9*sin(t*9)*mv*.4+5*sh+6*ln*(t<win),sy=1-.03*ln)
    s.put('butcher',0,TB+210,1500,(.5,1),f=jd,parts=P30(head=lambda t:5*sin(t*17)*(1.45<t<1.85 or 2.85<t<3.15)+4*ss(3.9,4.1,t)),z=3,rate=30)
    def rb(t):
        u=lin(win-.3,win,t);return dict(x=mix(2700,2140,u),y=mix(300,TB-60,u*u),turn=mix(60,-6,u)+9*spring(t-win,2.4,3),s=mix(1.8,1,u)+.06*spring(t-win,3,4),show=t>win-.3)
    s.put('scroll-ribbon',0,0,270,'mid',f=rb,z=10,rate=30)
    for i in range(22):
        s.put(['confetti-diamond','confetti-square','confetti-dot','confetti-curl'][i%4],2100,TB-300,60+20*(i%3),'mid',f=(lambda i:lambda t:(lambda u:dict(x=(ru(i,-1,1))*1100*u,y=-ru(i+30,700,1500)*u+1250*u*u,turn=400*u*(1 if i%2 else -1),show=0<u<1.5))(t-win-.02*i))(i),z=11,rate=30,name=f'c{i}')
    s.cam=lambda t:(*path([(0,1150,1130),(2,1150,1130),(3.9,1750,1130),(6.2,1750,1130),(7.4,1950,1330),(9,2000,1350)],t),path([(0,1.15),(3.6,1.15),(5.5,1.12),(7.4,1.4),(9,1.5)],t)[0]);s.save()

@shot
def leaf_return():
    s=Shot('leaf-return',9,.8,(913,112));G=1950
    s.bg('orchard',quiet=True,depth=.3,scale=1.25);slab(s,'hay-field',5000,-20) if 0 else None
    TX,TH=850,1950;fig(s,'tree',tn(flat('winter-tree'),.0,.6),TX,G+40,TH,(.5,1),f=lambda t:dict(turn=.8*sin(t*1.2)+1.2*spring(t-6.9,2.5,3)),z=2,rate=30)
    slab(s,'leaves-ground',G-60,1,scale=1.2)
    look=[(3.0,3.9),(5.3,6.2)];n=46;trap=6.9
    # clock of the leaves: it stops while he looks
    def lk(t):return sum(max(0,min(t,c)-a) for a,c in look)
    away=lambda t:not any(a<=t<c for a,c in look)
    r_=random.Random(3);TGT=[]
    for i in range(n):a=r_.uniform(0,2*pi);q=r_.random()**.5;TGT.append((TX+560*q*cos(a),G-1330+480*q*sin(a)))
    PX=1330;MX0=2050
    for i in range(n):
        x0=PX+r_.uniform(-330,330)*(1-.3*(i%3)/3);y0=G+20-r_.uniform(0,1)*230*(1-abs(x0-PX)/430);st=1.0+.085*i;sz=ru(i+3,190,270)
        def f(t,i=i,x0=x0,y0=y0,st=st):
            c=t-lk(t);u=ss(0,.9,(c-st)/1.0);tx,ty=TGT[i];w=0 if not away(t) else 1
            x=mix(x0,tx,u)+110*sin(u*6+i)*sin(pi*u);y=mix(y0,ty,u);tu=i*47+260*u
            if 0<u<1 and not away(t):   # caught in the air: they try to look like nothing
                e=[a for a,cc in look if a<=t<cc][0];x+=2.5*sin(t*50+i)
            if t>trap+.012*i:v=t-trap-.012*i;T=.55;q=min(1,v/T);bx=MX0-150+ru(i+7,-430,430);by=G+40-ru(i+17,0,820)*(1-abs(bx-MX0+150)/560);x=mix(tx,bx,q);y=mix(ty,by,q*q)-420*sin(pi*q);tu+=400*q
            return dict(x=x,y=y,turn=tu)
        leaf(s,LV[i%14],0,0,sz,f,z=7 if i%3 else 3)
    def man(t):
        d=about(t,*[q for a,c in look for q in(a,c)],d=.06);x=path([(0,1650),(.9,2050),(9,2050)],t)[0]
        g=dict(x=x,sx=d,y=-40*abs(sin(t*8))*(t<.9),turn=4*sin(t*8)*(t<.9)+3*sin(t*5)*(t>.9 and away(t) and t<6.2),sy=1+.05*sum(spring(t-a,3,5) for a,_ in look))
        if t>6.2:g.update(sx=about(t,3.0,3.9,5.3,6.2,6.45,d=.06),y=-90*abs(sin((t-6.45)*20))*(6.45<t<trap+.2));
        if t>trap+.35:g['sy']=1-.35*ss(trap+.35,trap+.6,t)
        return g
    s.put('irate-gent',0,G+30,1150,(.5,1),f=man,parts=P30(arm=lambda t:9*sin(t*19)*(6.4<t<7.3),leg=lambda t:7*sin(t*8)*(t<.9)),z=5,rate=30)
    s.put('photo-squirrel',TX-160,G-330,1) if 0 else None
    # one leaf comes last, and sits down on top
    leaf(s,LV[2],0,0,300,lambda t:(lambda u:dict(x=mix(TX+200,MX0-150,u)+260*sin(u*9)*(1-u),y=mix(300,G-860,u),turn=60*sin(u*9)*(1-u)+20,show=t>7.4))(lin(7.4,8.5,t)),z=9)
    s.cam=lambda t:(1440+90*ss(7.2,8.5,t),1090,1.02+.09*ss(7.2,8.6,t));s.save()

@shot
def pecan_bank():
    s=Shot('pecan-bank',8.8,.05,(914,120));dk(s,'trail-leaves',.36,1.2,depth=.35);G=2060
    s.put('trunk-fir',1560,G+260,3000,(.5,1),z=0);setf(s,k=2400/1057)
    DX,DY,DH=1560,1650,1150
    P=rigof('iron-bound-door');im=flat('iron-bound-door');bb=mask('iron-bound-door');q=next(p for p in P if p['name']=='door');bd=next(p for p in P if p['name']=='body')
    ox,oy=bd['at'][0]-bd['pin'][0]+q['at'][0]-q['pin'][0],bd['at'][1]-bd['pin'][1]+q['at'][1]-q['pin'][1];dim=Image.open(A+'iron-bound-door/'+q['file']).convert('RGBA');l=Image.new('RGBA',im.size);l.paste(dim,(round(ox),round(oy)));db=l.getchannel('A').getbbox();k=DH/(bb[3]-bb[1]);c=((bb[0]+bb[2])/2,bb[3])
    one(s,'frame',im,c,DX,DY,k,z=2);W2=lambda px,py:(DX+(px-c[0])*k,DY+(py-c[1])*k)
    one(s,'dark',ink(l,.03),c,DX,DY,k,z=3)
    boom=5.0
    str_=lambda t:sin(t*48)*(ss(3.7,boom,t)*(t<boom))
    op=lambda t:ss(1.0,1.3,t)*(1-ss(2.55,2.75,t))+ss(boom,boom+.06,t)
    hx,hy=db[2],(db[1]+db[3])/2;HX,HY=W2(hx,hy)
    one(s,'door',l,(hx,hy),HX,HY,k,f=lambda t:dict(sx=max(.12,1-.9*op(t))+.02*str_(t)+.05*spring(t-2.75,4,6)+.10*max(0,str_(t))*ss(4.2,boom,t),sy=1+.05*op(t),turn=.7*str_(t)),z=6,rate=30)
    dw,dh=(db[2]-db[0])*k,(db[3]-db[1])*k;x0,y0=W2(db[0],db[1])
    NM=['acorn','walnut','pine-cone','acorn','photo-acorn','acorn'];SZ=[210,0,330,190,230,220]
    for i in range(30):
        n=NM[i%6]
        if n=='walnut':n='acorn'
        h=SZ[i%6] or 200;cx_=x0+dw*(.16+.17*(i%5));cy_=y0+dh-90-(i//5)*150-30*(i%2)
        def f(t,i=i,cx_=cx_,cy_=cy_):
            g=dict(x=cx_,y=cy_,turn=(i*67)%80-40,show=t<2.62 or t>=boom)
            if t>=boom:
                u=t-boom-.012*(i%9);u=max(0,u);vx=ru(i,-1900,500);vy=-ru(i+40,200,1500);x=cx_+vx*u;y=cy_+vy*u+2600*u*u;fl=G+60-ru(i+60,0,330)*max(0,1-abs(x-1000)/900)
                if y>fl and u>.2:
                    T=(-vy+math.sqrt(max(0,vy*vy+4*2600*(fl-cy_))))/5200;x=cx_+vx*T;y=fl;g['turn']+=300*T
                else:g['turn']+=300*u
                g.update(x=x,y=y)
            return g
        s.put(n,0,0,h,'mid',f=f,z=4 if i%2 else 5,rate=30,name=f'n{i}')
    sx=lambda t:path([(0,-600),(.8,620),(1.4,620),(1.8,930),(2.3,930),(2.7,860),(3.2,640),(9,640)],t)[0]
    hold=lambda t:t<1.95
    def sqr(t):
        mv=abs(sx(t+.03)-sx(t-.03))>3;g=dict(x=sx(t),y=-50*abs(sin(t*15))*mv,turn=-6*ss(1.4,1.6,t)*(1-ss(2.2,2.4,t))+4*sin(t*15)*mv,sx=1+.10*sin(pi*lin(2.45,2.85,t)),show=True)
        if t>3.3:g['sx']=about(t,3.35,4.1,d=.08);g['y']-=20*abs(sin(t*3))*(t<4)
        if t>boom:u=ss(boom+.1,boom+.3,t);g.update(x=640-120*u,y=320*u,turn=-24*u)
        g['show']=t<6.15
        return g
    s.put('photo-squirrel',0,G+40,680,(.5,1),f=sqr,parts=P30(tail=lambda t:8*sin(t*5),head=lambda t:5*sin(t*7)*(t<1)),z=5,rate=30)
    s.put('photo-acorn',0,0,230,'mid',f=lambda t:(lambda g:dict(x=g['x']+390+(260*ss(1.8,1.95,t)),y=G-330+g['y']-(120*ss(1.8,1.95,t)),turn=90,show=t<2.6))(sqr(min(t,1.95))),z=5,rate=30,name='mine')
    # out of the heap: ears, then the tail; and the one who sat inside
    s.put('photo-squirrel',640,G+40,680,(.5,1),f=lambda t:(lambda u:dict(y=mix(700,-250,u),turn=-8*(1-u),x=-60,sy=1+.06*spring(t-6.45,2.4,3),show=t>6.1))(ss(6.15,6.45,t)),parts=P30(tail=lambda t:8*sin(t*5),head=lambda t:5*sin(t*3)),z=3,rate=30,name='again')
    s.put('photo-palm-squirrel',x0+dw*.55,y0+dh-20,420,(.45,1),f=lambda t:dict(y=700*0,s=ss(6.7,6.85,t),turn=3*sin(t*4),show=t>6.7),parts=P30(head=lambda t:6*sin(t*21)),z=3,rate=30) if 0 else s.put('photo-squirrel-cone',x0+dw*.5,y0+dh-10,400,(.5,1),f=lambda t:dict(x=700*(1-ss(6.7,7.1,t))*0,y=520*(1-ss(6.8,7.05,t)),sy=1+.04*sin(t*17),show=t>6.8),parts=P30(tail=lambda t:9*sin(t*5)),z=4,rate=30)
    s.put('photo-acorn',0,0,200,'mid',f=lambda t:(lambda u:dict(x=x0+dw*.3-900*u,y=y0+dh*.5-500*u+1250*u*u,turn=-500*u,show=0<u<.62))(t-7.75),z=9,rate=30,name='shot')
    s.cam=lambda t:(mix(1250,1230,ss(4,5,t))+26*str_(t)*.3,mix(1230,1180,ss(boom-.1,boom+.4,t))+30*spring(t-boom,4,4),mix(1.22,1.06,ss(boom,boom+.5,t))+.10*ss(6.5,8.2,t));s.save()

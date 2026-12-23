def BT(bpm):return lambda n:.085+n*60/bpm
@shot
def quilt_chase():
    s=Shot('quilt-chase',9.1,.75,(911,120));B=BT(120);Q=720
    ctr=lambda c:(360+c[0]*Q,360+c[1]*Q);hc=(2,1);HX,HY=ctr(hc)
    tx=['cloth-check','boards','cloth-stripes','moss','ga-cotton','leaves-ground','pebbles','old-paper'];r_=random.Random(4)
    pull,back,fall=B(10),B(13),B(11)
    plate(s,'under',tone(fit(src('night-stars'),600,600,.35,x=200,y=100),.75,1.2),HX,HY,Q+40,Q+40,z=-20,rate=30)
    def patch(c):
        i,j=c;n=tx[(i*3+j*5)%8];v=.86 if (i+j)%2==0 else .66;a=fit(src(n),380,380,.45,x=r_.randint(0,400),y=r_.randint(0,300));a=np.clip(v+(a-a.mean())*(.28/max(.08,a.std()*2.2)),0,1);q=np.arange(380)%26<15
        for e in(12,13,14):a[e,:][q]=.08;a[-e,:][q]=.08;a[:,e][q]=.08;a[:,-e][q]=.08
        return grey(a)
    R=[(0,0),(1,0),(1,1),(0,1),(0,2),(1,2),(2,2),(3,2),(3,1)];F=R[:7]+[(2,1)]
    def step(P,q):
        q=clamp(q,0,len(P)-1);n=min(int(q),len(P)-2);u=ss(0,.6,q-n);a,b=ctr(P[n]),ctr(P[n+1]);return mix(a[0],b[0],u),mix(a[1],b[1],u),sin(pi*u),n
    gb=lambda t:(t-.085)*2+.6;lands=[(B(n),R[n]) for n in range(1,9)]+[(B(n+2),F[n]) for n in range(1,8)]
    bump=[B(15),B(16),B(17)]
    for i in range(4):
        for j in range(3):
            c=(i,j);my=[h for h,cc in lands if cc==c];x,y=ctr(c)
            def f(t,c=c,my=my):
                k=sum(spring(t-h,3,6) for h in my if t>h);g=dict(s=1-.05*k+.004)
                if c==hc:
                    u=lin(pull,B(11),t);v=lin(B(12.2),back,t);yk=.03*sin(t*70)*(B(9.5)<t<pull)
                    g=dict(x=1700*u*u if t<B(12) else 1700*(1-v)**2,y=-90*sin(pi*u) if t<B(12) else 0,turn=60*u+yk*60 if t<B(12) else 40*(1-v)**2,s=1+.10*sin(pi*u)-.05*spring(t-B(14),3,5)*(t>B(14))+.13*sum(sin(pi*lin(q-.02,q+.22,t)) for q in bump))
                return g
            fig(s,f'p{i}{j}',patch(c),x,y,Q+4,f=f,z=(2 if c==hc else -5),rate=30)
    go=edge(tn(flat('canada-goose'),.0,.95,1.1));fo=edge(tn(flat('photo-red-fox'),.0,1.0,1.25))
    def goose(t):
        x,y,j,n=step(R,gb(t));e=R[min(n+1,8)][0]-R[n][0]
        d=1
        for k in range(n+1):
            e=R[min(k+1,8)][0]-R[k][0]
            if e:d=-1 if e>0 else 1
        if t>B(8.1):d=1
        g=dict(x=x+20,y=y-150*j,sx=d,s=1+.16*j,turn=9*j*-d+3*sin(t*9)*(t>B(8)))
        pk=ss(B(8.8),B(9.4),t)*(1-ss(pull-.02,B(10.4),t));g['turn']-=22*pk;g['x']-=130*pk;g['x']+=140*sin(pi*lin(pull-.05,B(11),t))
        g['turn']-=12*ss(B(11.1),B(11.5),t)*(1-ss(B(12.3),B(12.7),t))
        u=ss(B(13.1),B(14),t);g['x']+=-(20+Q)*u;g['y']-=260*sin(pi*u);g['s']+=.2*sin(pi*u)
        h=sum(sin(pi*lin(q-.02,q+.36,t)) for q in bump);g['y']-=130*h;g['s']+=.10*h;g['turn']+=12*sum(sin(pi*lin(q,q+.4,t))*(-1)**i for i,q in enumerate(bump));return g
    fig(s,'goose',go,0,0,430,f=goose,z=7,rate=30)
    def fox(t):
        x,y,j,n=step(F,gb(t)-2);d=1
        for k in range(n+1):
            e=F[k+1][0]-F[k][0]
            if e:d=1 if e>0 else -1
        if gb(t)<2:x=mix(-420,x,ss(0,2,gb(t)))
        if t>B(9):d=1
        run=sin(t*38)*(pull<t<fall);u=lin(fall,B(12.4),t)
        return dict(x=x,y=y-150*j-26*abs(run)+8*sin(t*8),sx=d,s=(1+.16*j)*(1-.97*u**1.4),turn=-9*j*d+7*run+520*u*u-6*ss(B(9.2),B(9.5),t)*(t<pull),show=u<1)
    fig(s,'fox',fo,0,0,380,f=fox,z=1,rate=30);s.cast[-1]['z']=6
    s.cam=lambda t:(mix(1440,1650,ss(B(8),B(9.5),t)),1080+14*spring(t-B(14),4,5),1.0+.10*ss(B(8),B(9.5),t)+.06*ss(B(14),B(18),t));s.save()

@shot
def own_snow():
    s=Shot('own-snow',9.2,.4,(906,100));B=BT(100);G=1960;dk2(s,'hay-field',.62,1.15,depth=.35,scale=1.2)
    H0,H1=780,2110;sh=B(7);sn=B(12)
    fig(s,'cloud',crop(flat('photo-steam-ball')),H0,330,520,f=lambda t:dict(x=18*sin(t*1.3),y=14*sin(t*2),sx=1.7),z=8,rate=30)
    FL=[tn(flat(f'snowflake-{q}').resize((200,200)),.9,1) for q in(3,4,5,6,8)]
    for i in range(24):
        ph=ru(i,0,1);dx=ru(i+50,-520,520)
        fig(s,f'f{i}',FL[i%5],H0,500,ru(i+9,80,130),f=(lambda i,ph,dx:lambda t:(lambda q:dict(x=dx+40*sin(q*7+i),y=1150*q,turn=200*q+i*30,show=q<.98))((t*.5+ph)%1))(i,ph,dx),z=7,rate=30)
    dn=lambda t,a,q:ss(q-.5,q-.08,t)*(1-ss(q-.02,q+.08,t))
    def hu(t):
        w=sin(t*46)*ss(sh-.05,sh+.05,t)*(1-ss(sh+.45,sh+.7,t));c=dn(t,0,sh);hit=spring(t-sn-.42,2.4,3)
        return dict(sy=1-.10*c+.012*sin(t*8)+.05*abs(w)-.10*hit,sx=1+.05*c-.06*w,turn=4.5*w-5*hit)
    s.put('husky',H0,G,1050,(.5,1),f=hu,parts=P30(head=lambda t:6*sin(t*1.8)+7*sin(t*46)*(sh<t<sh+.6)-5*ss(B(9),B(9.4),t)*(t<sn)),z=4,rate=30)
    def gh(t):
        c=dn(t,0,sn);pant=sin(t*26)*(t<sh);tw=ss(B(10),sn,t)*(t<sn);hit=spring(t-sh-.42,2.2,2.6)
        return dict(sy=1+.022*pant-.10*c-.12*hit+.10*spring(t-sn,2.4,4),turn=7*hit+1.5*sin(t*50)*tw-10*sin(pi*lin(sn-.05,sn+.25,t)))
    s.put('greyhound',H1,G,980,(.5,1),f=gh,parts=P30(head=lambda t:(5*sin(t*26) if t<sh else 0)+7*ss(sn-.6,sn-.1,t)*(1-ss(sn,sn+.08,t))-7*ss(sn,sn+.08,t)*(1-ss(sn+.5,sn+.8,t))),z=4,rate=30)
    n=30;cot=[tn(flat('photo-cotton-open'),.45,1,.75).resize((400,450))]
    # places: along the back in rows, in parts of the dog's box; full = over the head too
    def pl(i,kind):
        r=i%3;u=(i//3)/9
        if kind=='H':return H0-540+930*u+ru(i,-25,25),G-660+150*r-90*sin(pi*u)*0
        if kind=='G':return H1-470+930*u+ru(i,-25,25),G-760+165*r-(110 if u<.25 else 0)
        return H0-520+1060*u+ru(i,-25,25),G-740+170*r-(190 if u>.72 else 0)
    for i in range(n):
        a=pl(i,'H');b=pl(i,'G');c=pl(i,'F');t0=.1+ru(i+3,0,1)*.5+3.3*(2-i%3)/3*0+3.2*((i*7)%n)/n;sz=ru(i+70,250,330);dl=.012*(i%9)
        def f(t,a=a,b=b,c=c,t0=t0,dl=dl,i=i):
            T=.40
            if t<sh+dl:g=hu(t);x,y=a;y+=(G-y)*(1-g['sy']);k=pop(t,t0,.5);return dict(x=x,y=y,s=max(.01,k),show=t>t0,turn=i*50)
            if t<sn+dl:u=lin(sh+dl,sh+dl+T,t);e=spring(t-sh-dl-T,3,4)*(u>=1);x,y=mix(a[0],b[0],u),mix(a[1],b[1],u)-460*sin(pi*u)-30*e+ (7*sin(t*50+i) if B(10)<t else 0);return dict(x=x,y=y,s=1+.1*e,turn=i*50+300*u)
            u=lin(sn+dl,sn+dl+T,t);e=spring(t-sn-dl-T,3,4)*(u>=1);return dict(x=mix(b[0],c[0],u),y=mix(b[1],c[1],u)-520*sin(pi*u)-30*e,s=1+.1*e+.08*u,turn=i*50-300*u)
        fig(s,f'c{i}',cot[0],0,0,sz,f=f,z=5+i%2,rate=30)
    s.cam=lambda t:(1440-120*ss(B(13),B(15),t),1110+14*sin(t*60)*(sh<t<sh+.5)+26*spring(t-sn-.4,4,4),1.03+.12*ss(B(13),B(15),t));s.save()

@shot
def fair_prize():
    s=Shot('fair-prize',9.2,.1,(912,108));B=BT(108);dk2(s,'ga-barn',.42,1.2,depth=.3);TB=1620
    slab(s,'cloth-check',TB,5,scale=1.05)
    PX,OX=720,2060;win=B(8);up=B(10);take=B(13)
    pat=[B(1),B(2),B(4.5),B(5.5)]
    walk=lambda t:path([(0,0),(up,0),(up+.35,60),(take,OX-PX-430),(take+.35,OX-PX-430),(B(16.5),2900)],t)[0]
    st=lambda t:abs(sin((t-up)*2*pi*108/60/2))*(t>up+.35)*(1-(take-.05<t<take+.35))
    lift=lambda t:430*ss(up,up+.28,t)+22*spring(t-up-.28,2.4,4)
    s.put('photo-pumpkin-round',PX,TB+170,760,(.5,1),f=lambda t:dict(x=walk(t),y=-lift(t)-70*st(t),turn=5*spring(t-pat[0],3,4)+5*spring(t-pat[1],3,4)+7*sin(t*40)*ss(B(9),up,t)*(t<up)+5*sin(t*11)*(t>up+.3),sy=1-.05*(spring(t-pat[0],3,4)+spring(t-pat[1],3,4))),z=8,rate=30)
    s.put('raccoon-walking',PX,TB+190,560,(.5,1),f=lambda t:dict(x=walk(t),y=560*(1-ss(up,up+.28,t))*0-70*st(t),sy=max(.02,ss(up,up+.28,t)),show=t>up,turn=3*sin(t*11)*(t>up+.3)),z=7,rate=30)
    op=lambda t:spring(t-pat[2],3,4)+spring(t-pat[3],3,4)
    s.put('photo-opossum',OX,TB+190,860,(.5,1),f=lambda t:dict(sy=1-.05*op(t)-.10*spring(t-win,2.5,4)-.06*spring(t-take-.12,2.5,3)+.006*sin(t*3),x=0),parts=P30(head=lambda t:-7*ss(win+.3,win+.6,t)*(1-ss(take+.1,take+.25,t))+8*ss(take+.3,take+.7,t)),z=6,rate=30)
    s.put('hickory-nuts',OX+90,TB-590,400,(.5,1),f=lambda t:dict(turn=8*sin(t*1.7)+10*op(t)+12*spring(t-win,2,2),y=25*op(t)),z=5,rate=30)
    X=lambda t:path([(0,820),(B(2.5),820),(B(3.6),1900),(B(16),1900)],t)[0]
    def jd(t):
        mv=abs(X(t+.03)-X(t-.03))>3;ln=sum(sin(pi*lin(q-.28,q+.12,t)) for q in pat);jo=sin(pi*lin(B(6.5),B(7.3),t))
        return dict(x=X(t),y=45*ln-55*abs(sin(t*9))*mv-240*jo-120*ss(up,up+.2,t)*(1-ss(up+.5,up+.8,t))*0,turn=(-4 if t<B(3) else 4)*ln+3*sin(t*9)*mv-9*ss(up+.1,up+.3,t)*(1-ss(B(12),B(12.5),t))+10*ss(take,take+.2,t),sy=1-.05*ln+.05*jo-.06*spring(t-B(7.3),2.5,4))
    s.put('butcher',0,TB+230,1560,(.5,1),f=jd,parts=P30(head=lambda t:5*sin(t*9)),z=3,rate=30)
    # the prize: a rosette from a sunflower head and two ribbons of cloth
    fl=crop(Image.open(A+'sunflower/'+next(p['file'] for p in rigof('sunflower') if p['name']=='flower')).convert('RGBA'))
    fl=fl.resize((420,int(420*fl.height/fl.width)));tl=grey(np.clip(fit(src('cloth-stripes'),110,430,.5)*1.5,0,1));q=np.asarray(tl).copy();yy,xx=np.mgrid[0:430,0:110];q[...,3][(yy>430-55+abs(xx-55))]=0
    for e in(slice(0,5),slice(-5,None)):q[:,e,:3]=15
    tl=Image.fromarray(q);C=Image.new('RGBA',(560,860))
    for a,x in((-13,130),(13,240)):r=tl.rotate(a,expand=True,resample=Image.BICUBIC);C.alpha_composite(r,(x,330))
    C.alpha_composite(edge(fl,6),(60,10));PC=crop(C)
    def ro(t):
        if t<win:u=lin(win-.3,win,t);return dict(x=mix(2900,OX+130,u),y=mix(-200,TB-330,u*u),s=mix(1.9,1,u),turn=70*(1-u),show=t>win-.3)
        if t<take:return dict(x=OX+130,y=TB-330+20*spring(t-win,2.4,4),s=1+.18*spring(t-win,3,4),turn=9*spring(t-win,2,2.5)+2*sin(t*3))
        u=ss(take,take+.22,t);x=PX+walk(t)+60;y=TB+170-lift(t)-480-70*st(t);return dict(x=mix(OX+130,x,u),y=mix(TB-330,y,u)-260*sin(pi*u),turn=360*u+6*sin(t*11),s=1+.15*spring(t-take-.22,3,4))
    fig(s,'prize',PC,0,0,620,(.5,.3),f=ro,z=11,rate=30)
    s.cam=lambda t:(1440,1130+22*spring(t-win,4,5),1.05+.05*ss(0,B(6),t)-.05*ss(up,up+.6,t));s.save()

@shot
def two_lights():
    s=Shot('two-lights',9.3,.05,(907,100));B=BT(100);dk2(s,'ga-road',.40,1.25,depth=.35,scale=1.15)
    VX,VY=1560,1225;sp=B(5);a2,hit=B(7),B(11);seat=B(12.5)
    n_=220;yy,xx=np.mgrid[0:n_,0:n_];rr=np.hypot(xx-n_/2,yy-n_/2)/(n_/2);gl=crop(flat('photo-sun-disk')).resize((n_,n_));q=np.array(tn(gl,.92,1));q[...,3]=(255*np.clip(1.15-rr*1.15,0,1)**1.3).astype('uint8');gl=Image.fromarray(q)
    def road(n,sg):return VX+150*n+sg*(20+330*n),VY+480*n,.05+.95*n
    for sg in(-1,1):
        def L(t,sg=sg):
            n=lin(-.4,sp,t)**2.3;x,y,k=road(min(n,1),sg)
            if t>sp:u=t-sp;x+=sg*(1500*u*u+350*u);y-=950*u+70*sin(u*12);k=1+.9*u
            return x+3*sin(t*40),y+4*sin(t*33)*(t<sp),k
        fig(s,f'glow{sg}',gl,0,0,900,f=lambda t,L=L:(lambda q:dict(x=q[0],y=q[1],s=q[2]*(1+.03*sin(t*33)),show=t<sp+1.4))(L(t)),z=3,rate=30)
        s.put('lantern',0,0,520,(.5,.5),f=lambda t,L=L,sg=sg:(lambda q:dict(x=q[0],y=q[1],s=q[2],turn=sg*14*sin(t*9),show=sp-.02<t<sp+1.4))(L(t)),z=4,rate=30,name=f'lan{sg}')
        s.put('bat-gliding',0,0,620,(.5,.75),flip=sg<0,f=lambda t,L=L:(lambda q:dict(x=q[0],y=q[1]-250*q[2],s=q[2],sy=1+.2*sin(t*24),show=sp-.02<t<sp+1.4))(L(t)),parts=fly(10,24),z=5,rate=30,name=f'bat{sg}')
        fig(s,f'eye{sg}',gl,0,0,800,f=(lambda sg:lambda t:(lambda q:dict(x=q[0]-520*lin(a2,hit,t)**2.6,y=q[1],s=q[2],show=a2<t<hit-.28))(road(lin(a2-.5,hit,t)**2.6,sg)))(sg),z=3,rate=30)
    CX,CF,CH=1560,2110,1330
    def car(t):
        n=lin(a2,hit,t)**2.6;g=dict(x=mix(VX,CX,n),y=mix(VY+50,CF,n),s=.04+.96*n,turn=.8*sin(t*40))
        if t>=hit:g.update(turn=.6*sin(t*40)-5*spring(t-hit,2,3),sy=1-.12*spring(t-seat,2.4,3),x=CX-60*spring(t-hit,1.4,3),y=CF-0)
        return g
    s.put('car-1915',0,0,CH,(.5,1),f=lambda t:dict(car(t),show=t>hit-.55),z=8,rate=30)
    def doe(t):
        st=ss(.4,1.8,t)*(1-ss(sp+.4,sp+.9,t));g=dict(x=700,y=2250,turn=1.2*sin(t*44)*st*.6,sy=1+.03*ss(.3,.45,t)-.07*ss(hit-.6,hit-.3,t)*(t<hit-.25))
        if t>hit-.25:
            u=lin(hit-.25,seat,t);g.update(x=mix(700,CX+330,u),y=mix(2250,CF-700,u)-2500*4*u*(1-u)*.62,turn=-14*sin(pi*u),sy=1+.05*sin(pi*u),s=mix(1,.62,u))
            if u>=1:c=car(t);g.update(x=c['x']+330,y=c['y']-700+90*spring(t-seat,2.4,3),turn=c['turn'],sy=1-.10*spring(t-seat,2.4,3))
        return g
    s.put('photo-doe',0,0,1600,(.5,1),f=doe,parts=P30(head=lambda t:8*ss(.15,.35,t)*(1-ss(sp+.5,sp+.8,t))-8*ss(B(7.6),B(8.2),t)*(1-ss(hit-.75,hit-.6,t))+7*sin(t*4)*(t>seat+.3)),z=6,rate=30)
    for i in range(10):leaf(s,LV[i%14],1500,1950,170,(lambda i:lambda t:(lambda u:dict(x=(i-4.5)*330*u,y=-ru(i+5,500,1500)*u+1000*u*u,turn=400*u+i*30,show=0<u<1.4))(t-hit))(i),z=10)
    s.cam=lambda t:(1440+13*sin(t*61)*ss(hit-1,hit,t)*(1-ss(hit+.2,hit+.5,t)),1080+13*sin(t*53)*ss(hit-1,hit,t)*(1-ss(hit+.2,hit+.5,t))+26*spring(t-seat,3.5,4),1.02+.05*ss(.5,sp,t)-.05*ss(sp,sp+.4,t)+.05*ss(seat,9.3,t));s.save()

@shot
def tent_shadows():
    s=Shot('tent-shadows',9.2,.05,(910,96));B=BT(96);dk2(s,'ga-woods',.34,1.3,depth=.35);G=1900
    slab(s,'leaves-ground',1840,-5,scale=1.2)
    TX,TH=1500,1560;tw=TH*1239/734;big=B(7)
    s.put('pup-tent',TX,G,TH,(.5,.93),f=lambda t:dict(sy=1+.06*spring(t-big,2,2.4),sx=1+.008*sin(t*31)*(big-.3<t<big+1.2)),z=1,rate=30)
    gx,gy=TX-.155*tw,G-.50*TH
    sh=lambda n:tn(flat(n),.0,.30)
    def nn(a,c,t):return a<=t<c
    c1,c2,c3=B(2.7),B(5.2),B(9.5)
    fig(s,'sh-bird',sh('hands-open'),gx,gy,790,f=lambda t:dict(x=70*sin(t*2),y=30*sin(t*5),sx=(1+.18*sin(t*11))*ss(-.1,.2,t)*(1-ss(c1-.12,c1,t)),sy=.9+.18*sin(t*11+.6),turn=-8,show=nn(0,c1,t)),z=2,rate=30)
    fig(s,'sh-dog',sh('hand-pinch-cuff'),gx,gy+20,850,f=lambda t:dict(x=-30+30*sin(t*3),turn=9*sin(t*13)-4,sx=max(.05,ss(c1,c1+.15,t)*(1-ss(c2-.12,c2,t))),sy=1+.05*sin(t*26),show=nn(c1,c2,t)),z=2,rate=30)
    fig(s,'sh-dragon',sh('dragon'),gx+20,gy+30,540,f=lambda t:dict(s=.35+.5*ss(c2,c2+.4,t)+.65*ss(big-.25,big,t),turn=4*sin(t*5),y=-10*sin(t*4),show=nn(c2,c3,t)),z=2,rate=30)
    run=big+.35
    def aud(n,x,h,fl,d,i):
        def f(t):
            cl=abs(sin((t-.085)*pi*96/60+i*0))*(t<c2);g=dict(y=-46*cl,turn=3*sin(t*3+i));fr=ss(big-.1,big+.05,t);g['sy']=1-.14*fr*(t<run)-.05*(1-cl)*(t<c2);g['x']=9*sin(t*47)*fr*(t<run)
            if t>run+.07*i:u=t-run-.07*i;g.update(x=d*(400*u+4200*u*u),y=-230*abs(sin(u*13)),sx=-1 if (d>0)==fl else 1,sy=1,show=u<1.2)
            return g
        s.put(n,x,G+190,h,(.5,1),flip=fl,f=f,z=8,rate=30)
    aud('bobcat',560,600,False,-1,0);aud('woodchuck',1190,470,True,-1,1);aud('badger',2030,370,True,1,2)
    dx=TX+.17*tw;a0=c3+.1;dr0=B(12)
    def art(t):
        u=ss(a0,a0+.45,t);bow=sin(pi*lin(B(10.6),B(11.6),t));return dict(x=200*u-60*(1-u),y=130*u-50*abs(sin(t*14))*(a0<t<a0+.45),turn=22*bow-10*spring(t-B(13),2,3),s=.7+.3*u,show=t>a0)
    s.put('marten',dx,G+20,470,(.5,1),flip=True,f=art,z=6,rate=30)
    s.put('dragon',dx+30,G-560,760,(.95,.5),f=lambda t:dict(sx=max(.05,ss(dr0-.35,dr0,t)+.08*spring(t-dr0,2.4,4)),turn=5*sin(t*6)+5*spring(t-B(13),2,3),show=t>dr0-.35),z=5,rate=30)
    s.put('photo-fire-ball',dx-880,G-640,470,(1,.6),f=lambda t:(lambda u:dict(sx=.3+1.0*ss(0,.12,u)+.1*sin(t*40),sy=1+.15*sin(t*31),show=0<u<.8))(t-B(13)),z=7,rate=30)
    s.put('campfire-wood',2660,G+170,520,(.5,1),z=7)
    for i in(0,1,2):s.put('photo-fire-ball',2660+(i-1)*70,G+20,460,(.1,.5),f=(lambda i:lambda t:dict(turn=-90+9*sin(t*9+i*2),sx=1+.2*sin(t*13+i*2),sy=.55))(i),z=6,rate=30,name=f'fl{i}')
    s.cam=lambda t:(1440+60*ss(a0,a0+.6,t),1120,1.04+.05*ss(0,big,t)-.05*ss(big,big+.2,t)+.05*ss(a0,B(13),t)+.02*spring(t-B(13),4,4));s.save()

@shot
def nest_emu():
    s=Shot('nest-emu',9.2,.1,(908,108));B=BT(108);dk2(s,'pond-fall',.85,1.2,depth=.3,scale=1.45,y=1150)
    slab(s,'leaves-ground',2230,-5,scale=1.25)
    im=flat('bird-nest');b=mask('bird-nest');P=lambda u,v:(b[0]+u*(b[2]-b[0]),b[1]+v*(b[3]-b[1]))
    fr=cutpoly(im,[P(-.02,.42),P(.27,.40),P(.40,.46),P(.55,.475),P(.70,.44),P(.80,.36),P(1.02,.30),P(1.02,1.02),P(-.02,1.02)])
    NX,NY,NH=1500,2420,1950;k=NH/(b[3]-b[1]);c=P(.5,1);sn=B(12);land=sn+.33
    F=[B(3),B(5),B(7)];sag=lambda t:10*ss(F[0],B(9),t)+3*sum(spring(t-q,2,3) for q in F)
    def N(t):
        u=lin(sn,land,t);return dict(turn=.17*sag(t)*(1-u),y=5*sag(t)*(1-u)+95*u*u,sy=1-.62*u*u+.10*spring(t-land,2.6,4),sx=1+.10*u*u)
    one(s,'nest',im,c,NX,NY,k,z=1,f=N,rate=30);one(s,'rim',fr,c,NX,NY,k,z=4,f=N,rate=30)
    up=lambda t:.47+.13*(ss(F[0]+.05,F[0]+.2,t))+.12*ss(F[1]+.05,F[1]+.2,t)+.13*ss(F[2]+.05,F[2]+.2,t)
    e=mask('emu');ei=flat('emu');ec=(e[0]+.72*(e[2]-e[0]),e[3]);bc=e[1]+.66*(e[3]-e[1]);bd=cutpoly(ei,[(0,0),(ei.width,0),(ei.width,bc),(0,bc)]);ek=2500/(e[3]-e[1])
    def em(t):return dict(s=up(t),y=5*sag(t)*(t<sn),turn=2*sin(t*2)*(t>F[0])*(t<sn)-7*ss(B(9),B(9.6),t)*(1-ss(B(10.4),B(11),t))+3*spring(t-land,2,3),sy=1+.05*sum(spring(t-q-.2,2.4,4) for q in F))
    one(s,'chick',bd,ec,NX+70,NY-150,ek,flip=True,f=lambda t:dict(em(t),show=t<sn),z=2,rate=30);one(s,'emu',ei,ec,NX+70,NY-150,ek,flip=True,f=lambda t:dict(em(t),show=t>=sn),z=2,rate=30)
    def oi(t):
        u=ss(-.3,.6,t);g=dict(x=-900*(1-u),y=-700*(1-u)**1.5,turn=0,sy=1-.1*spring(t-.6,2.6,4))
        for q in F:g['turn']+=15*ss(q-.45,q-.1,t)*(1-ss(q+.02,q+.15,t))-9*sin(pi*lin(q+.1,q+.6,t))
        if t>sn:v=t-sn;g['y']+=-320*sin(pi*lin(0,.45,v))+0;g['turn']+=-10*ss(land+.4,land+.7,t)
        if t>B(14):v=ss(B(14),B(15),t);g['x']+=(NX+70-560+230)*0+1330*v;g['y']-=880*v+260*sin(pi*v)
        return g
    s.put('baltimore-oriole',560,1690,470,(.55,.92),f=oi,parts=P30(head=lambda t:6*sin(t*3)) if any(p['name']=='head' for p in rigof('baltimore-oriole')) else {},z=6,rate=30)
    s.put('earthworm',820,1360,60,'mid',f=lambda t:(lambda o:dict(x=o['x'],y=o['y'],turn=20+16*sin(t*17),show=t<F[2]))(oi(t)),z=7,rate=30)
    for i in range(14):leaf(s,LV[i%14],NX,1500 if i<7 else 2250,150,(lambda i:lambda t:(lambda u:dict(x=(i-6.5)*190*u,y=-ru(i,400,1000)*u+1500*u*u,turn=300*u+i*30,show=0<u<1.2))(t-(F[2]+.1 if i<7 else land)))(i),z=5)
    s.cam=lambda t:(mix(1330,1440,ss(B(5),B(7),t)),-60*ss(B(14),9.2,t)+mix(1500,1190,ss(B(4.5),B(7),t))+90*ss(sn,land,t)+30*spring(t-land,4,4),mix(1.5,.95,ss(B(4),B(7.2),t))+.08*ss(B(14),9.2,t));s.save()

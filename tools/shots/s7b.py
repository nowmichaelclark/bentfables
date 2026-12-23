@shot
def periscope_bird():
    s=Shot('periscope-bird',8.6,.05,(608,96));SF=1500
    s.bg('marsh-night',quiet=False,depth=1,scale=1.35);s.cast[-1]['_']=(1440,1180)+s.cast[-1]['_'][2:]
    plate(s,'under',tone(fit(src('deep-water'),1440,1100,1,y=330),.85),1440,SF+1130,3000,2260,z=-10)
    a=tone(fit(src('pebbles'),1440,420),.42,1.2);plate(s,'floor',a,1440,3480,3700,1080,z=3)
    H=1150;w=H*1877/1219;meet=5.1;dn=7.1
    walk=lambda t:path([(0,2560),(2.9,2420),(3.4,2370),(3.9,2330),(4.4,2300),(meet,2282),(9,2282)],t)[0]
    sink=lambda t:900*ss(dn,dn+.5,t)
    scan=lambda t:cos(pi*(ss(.75,.95,t)-ss(1.35,1.55,t)))
    ko=lambda v:v if abs(v)>.1 else .1
    kiss=lambda t:ss(meet+.2,meet+.4,t)*(1-ss(meet+.5,meet+.65,t))+ss(meet+.9,meet+1.1,t)*(1-ss(meet+1.5,meet+1.7,t))
    bob=lambda t,p=0:14*sin(t*5+p)
    top=SF-.335*H
    def egA(t):return dict(x=walk(t)-1440,y=bob(t)+sink(t),sx=ko(scan(t)),turn=-2.5*kiss(t))
    s.put('egret',1440,top,H,(.16,0),f=lambda t:dict(egA(t),x=egA(t)['x']-w*.34),parts=P30(head=lambda t:6*kiss(t)+3*sin(t*2.2)),z=1,rate=30)
    # the man below: he carries the bird on his helmet
    DH=1080;s.put('helmet-diver',1440,top+H-190+DH,DH,(.42,1),f=lambda t:dict(x=walk(t)-1440+60,y=bob(t)+sink(t)*.25,turn=2.5*sin(t*5)),parts=P30(nearleg=lambda t:6*sin(t*5),farleg=lambda t:-6*sin(t*5)),z=2,rate=30)
    tx=lambda t:path([(0,-1500),(3.0,-1500),(meet,525),(9,525)],t)[0]
    s.put('egret',1440,top,H,(.16,0),flip=True,f=lambda t:dict(x=tx(t)-1440+w*.34,y=bob(t,2)+sink(t),turn=2.5*kiss(t),show=t>2.9),parts=P30(head=lambda t:6*kiss(t)),z=1,rate=30,name='egret-b')
    s.put('green-turtle',1440,top+H+230,640,(.5,.5),flip=True,f=lambda t:dict(x=tx(t)-1440,y=bob(t,2)+sink(t)*.35,turn=4*sin(t*3),show=t>2.9),parts=P30(flipper=lambda t:9*sin(t*6),hindflipper=lambda t:8*sin(t*6+1)),z=2,rate=30)
    im=tn(flat('water-top-long'),.05,.8);im=im.crop((0,8,im.width,120));fig(s,'top',im,1440,SF-40,150,'top',f=lambda t:dict(x=40*sin(t),y=8*sin(t*2.2)),z=5,rate=30);setf(s,k=5200/3786)
    for i in range(14):   # bubbles
        x0=ru(i,-300,300);s.put('photo-bubble',0,0,ru(i+3,60,130),'mid',f=(lambda i,x0:lambda t:(lambda q:dict(x=(walk(t) if i%2 else tx(t)+500)+x0*.4+40*sin(q*9+i),y=2350-820*q,s=.5+.6*q,show=q<.97))((t*.7+i*.137)%1))(i,x0),z=4,rate=30,name=f'b{i}')
    for j,x in enumerate((1360,1540)):s.put('water-ripple',x,SF+20,150,'mid',f=(lambda j:lambda t:(lambda u:dict(s=.4+3.2*u,sy=1-.5*u,show=0<u<1.5))(t-dn-.12-.1*j))(j),z=6,rate=30,name=f'rip{j}')
    def cam(t):
        a=ss(1.9,2.9,t);b=ss(5.1,5.9,t);hx=walk(t)-w*.34+30;return (mix(mix(hx+40,1440,a),1440,b),mix(mix(1005,2230,a),1005,b)+0*t,mix(mix(2.1,.98,a),2.0,b))
    s.cam=cam;s.save()

@shot
def mole_express():
    s=Shot('mole-express',8.8,.05,(609,132));SY=640;TY=1300;TH=620
    v0,v1=700,2300;st1,go,up=2.1,3.15,5.05
    def D(t):
        N=int(t*60);x=0
        return _D[min(N,len(_D)-1)]+(t*60-N)*(_D[min(N+1,len(_D)-1)]-_D[min(N,len(_D)-1)])
    _D=[0]
    for i in range(600):
        t=i/60;v=v0*(1-ss(st1,st1+.3,t))+v1*ss(go,go+.5,t)*(1-ss(up,up+.5,t));_D.append(_D[-1]+v/60)
    for i in range(-1,4):
        s.bg('graveyard-night',False,1,.72);setf(s,x=1440+i*(2880*.72-6),y=SY-1080*.72+150,flip=bool(i%2),f=lambda t:dict(x=-.45*D(t)),rate=30);s.cast[-1]['name']=f'grave{i+1}'
    so=tone(fit(src('pebbles'),1440,820,.75),0.37,1.5,.55);r_=np.random.default_rng(5)
    al=np.ones(so.shape);xs=np.arange(1440);ed=14+9*np.sin(xs*2*pi/1440*3)+6*np.sin(xs*2*pi/1440*11);al[np.arange(820)[:,None]<ed[None,:]]=0
    si=grey(so,al)
    for i in range(5):pic(s,f'soil{i}',[('p',si,(720,410),0)],x=1440+i*2874,y=SY-20+820,h=1640,pivot='mid',f=lambda t:dict(x=-D(t)),z=-5,rate=30)
    tw,th=2300,330;ta=tone(fit(src('pebbles',True),tw,th,.6),.62,.6);y,x=np.mgrid[0:th,0:tw]
    ea=((y>12+7*np.sin(x/31)+5*np.sin(x/13))&(y<th-12-7*np.sin(x/27)-5*np.sin(x/11)));ea&=(x<tw-150)|(((x-(tw-150))/150)**2+((y-th/2)/(th/2-12))**2<1)
    ta*=1-.55*np.clip((x-tw+500)/500,0,1);fig(s,'tunnel',grey(ta,ea.astype(float)),1880,TY,TH,(1,.5),f=lambda t:dict(x=900*0+(1500*ss(up,up+.7,t)),y=0),z=-3,rate=30)
    fl=TY+TH/2-34
    def mole(t):
        d=1
        if st1+.35<t<go-.1:d=cos(pi*lin(st1+.35,st1+.45,t));d=d if abs(d)>.1 else -.1
        if t>=go-.1:d=1
        fast=ss(go,go+.3,t);g=dict(x=10*sin(t*31)*(t<st1)+230*fast,y=-16*abs(sin(t*(15+10*fast)))*(t<st1 or t>go-.1),sx=d*(1+.08*fast),turn=3*sin(t*(15+10*fast))*(t<st1 or t>go))
        if st1<t<go:g['sy']=1+.10*ss(2.7,2.8,t);g['y']-=70*sin(pi*lin(2.75,3.0,t))
        if t>up:
            u=lin(up,up+.45,t);g=dict(x=230-120*u,y=(SY+6-fl)*u-330*sin(pi*u)*u,turn=-60*sin(pi*u),sx=1,sy=1-.15*spring(t-up-.45,2.4,4))
            if t>6.9:g['turn']=14*ss(6.9,7.1,t);
        return g
    s.put('mole-digging',1180,fl,430,(.5,1),f=mole,parts=dict(tail=lambda t:9*sin(t*12)),z=4,rate=30)
    for i in range(26):   # clods
        t0=.15+i*.18
        if st1-.1<t0<go or t0>up:continue
        s.put('rock-mossy',1720,TY+ru(i,-160,160),70+20*(i%3),'mid',f=(lambda t0,i:lambda t:(lambda u:dict(x=-(900+300*(i%3))*u-(D(t)-D(t0))*.4,y=-(300+80*(i%4))*u+1300*u*u,turn=600*u,show=0<u<.5))(t-t0))(t0,i),z=5,rate=30,name=f'clod{i}')
    for i,(n,x,y,h) in enumerate((('skull',2500,1830,330),('hickory-nuts',1500,1830,1),('dancing-skeleton',4200,1850,480),('skull',6400,1840,260),('coffin',5300,1860,330))):
        if h>1:s.put(n,x,y,h,'mid',f=lambda t:dict(x=-D(t)),z=-2,rate=30,name=f'bone{i}')
    end=D(8.8)
    s.put('gravestone-jack',1120+end+0,SY+14,430,(.27,1),f=lambda t:dict(x=-D(t),y=(935*ss(7.7,8.05,t)**2),turn=-9*ss(7.5,7.7,t)),z=1,rate=30)
    lk=lambda t:9*sin(t*60)*(2.0<t<up+1.3)*ss(2.0,3.2,t)
    trH=540;trw=trH*1299/328
    def tr(t):
        x=path([(0,-600),(2.55,-600),(go,560),(3.9,640),(up-.1,770),(up+.3,1300),(6.5,7200),(9,7200)],t,True)[0];return dict(x=x,y=5*sin(t*33),turn=.4*sin(t*21),show=t>2.4)
    s.put('old-train',0,fl+16,trH,(1,1),f=tr,z=3,rate=30)
    s.put('dancing-skeleton',0,fl+20,470,(.5,1),f=lambda t:dict(x=tr(t)['x']-trw-420,y=5*sin(t*33)-46*abs(sin(t*9)),turn=8*sin(t*9),show=t>5.2),parts=P30(leg_left=lambda t:14*sin(t*18),leg_right=lambda t:-14*sin(t*18)),z=3,rate=30,name='brakeman')
    s.put('photo-sun-disk',0,TY-60,330,'mid',f=lambda t:dict(x=mix(-250,60,ss(1.7,2.5,t)),s=ss(1.7,2.5,t)*(1+.06*sin(t*40)),show=1.7<t<2.75),z=2,rate=30)
    for i in range(9):s.put('photo-steam-ball',0,TY-170,330,'mid',f=(lambda i:lambda t:(lambda u:dict(x=tr(t-u*.3)['x']-300-900*u,y=-120*u,s=.4+1.0*u,show=t>2.7+i*.33 and u<1 and t<6.3))(((t-2.7-i*.33)/.75)))(i),z=2,rate=30,name=f'st{i}')
    s.cam=lambda t:(1440+lk(t),1260-120*ss(up-.2,up+.4,t)+lk(t*1.3)*.7+24*spring(t-8.02,4,5)-90*ss(up,up+.6,t),1.42-.27*ss(go-.5,go,t)-.07*ss(up,up+.4,t)+.10*ss(6.8,8,t));s.save()

@shot
def vulture_look():
    s=Shot('vulture-look',8.8,.05,(610,84))
    s.bg('sky-cloud',quiet=True,depth=.25,scale=2.3);s.cast[-1]['_']=(1200,1900)+s.cast[-1]['_'][2:]
    bl=[3.0,4.4,7.0];near=lambda t:sum(t>=q for q in bl);C=(1440,1080);lid=8.35
    V_=[('vulture',-1,150,.5,1500),('black-vulture',1,35,.95,1350),('condor-perched',1,268,1.4,1250),('turkey-buzzard',1,93,1.8,1450),('king-vulture',1,205,2.15,1250),('raven-big-beak',-1,328,2.45,1150)]
    for i,(n,fx,th,t0,h) in enumerate(V_):
        a=math.radians(th);im=tn(flat(n),.0,.85)
        def f(t,a=a,th=th,t0=t0,i=i,h=h):
            u=ss(t0-.22,t0,t);r=1.0+.62*(1-u)-.045*near(t)-.02*sin(t*1.3+i);R1=1960;R2=1560
            if t>8.05 and i==3:r-=.0
            return dict(x=R1*r*cos(a)*1.02,y=R2*r*sin(a),turn=th-90+(9*spring(t-t0,1.4,2.2)+9*ss(2.65,2.8,t)*(-1)**i-14*(-1)**i*ss(5.4,5.6,t)),show=t>t0-.25 and t<bl[2] and not(i==2 and t>=bl[1]))
        fig(s,f'v{i}',im,*C,h,(.5,1),f=f,z=2+i,rate=30)
    s.put('wooden-spoon',2140,420,1250,(.5,1),f=lambda t:dict(turn=-38+7*sin(t*6),x=160,y=-60,show=bl[0]<=t<bl[2]),z=9,rate=30)
    s.put('pie-slice',560,1890,520,'mid',f=lambda t:dict(turn=8+4*sin(t*4),y=0,show=t>=bl[0]),z=9,rate=30) if 0 else None
    s.put('pondering-chef',1380,-900,2250,(.5,1),f=lambda t:dict(turn=180+3*sin(t*2.1),y=-60*ss(5.0,5.2,t)+40*sin(t*2),show=bl[1]<=t<bl[2]),z=8,rate=30)
    for i,(n,t0,x,y) in enumerate((('apple',5.0,1100,900),('acorn',5.3,1900,1150),('leaf-hawthorn',5.6,1350,1300),('gourds',5.9,1650,850),('hickory-nuts',6.2,900,1250))):
        s.put(n,x,y,420,'mid',f=(lambda t0,x,y,i:lambda t:(lambda u:dict(x=(1440-x)*(1-min(u,1))+(x-1440)*u*1.4,y=(420-y)*(1-min(1,u*1.3))+(y-1080)*u,s=.25+3.6*u**2.2,turn=(260*u+40*i)*(-1)**i,show=0<u<1.15))((t-t0)/.62))(t0,x,y,i),z=12,rate=30)
    def big(t):
        p=ss(lid-.22,lid,t);bk_=ss(lid-.45,lid-.25,t)*(1-p);return dict(turn=-28+7*(1 if noise(t,3,.5)>0 else -1)*(t<lid-.5)-10*bk_+26*p,x=-120*p,y=500*p-90*bk_,s=1+.55*p,show=t>=bl[2])
    fig(s,'big',tn(flat('raven-big-beak'),.0,.9),1900,2560,3300,(.60,.62),f=big,z=15,rate=30)
    leaf(s,LV[3],1900,-200,260,lambda t:dict(x=160*sin(t*3),y=900*(t-7),turn=50*sin(t*3),show=t>7),z=16)
    ed=lambda t:max([0]+[ss(q-.12,q-.02,t)*(1-ss(q+.05,q+.2,t)) for q in bl]+[1-ss(.0,.45,t),ss(lid-.05,lid,t)])
    s.rig('lids',[('up',rect(3600,1500),.02,(0,0),(0,0),0),('low',rect(3600,1500),.02,(0,0),(0,0),0)],z=30,x=-360,y=0,depth=0,pf=dict(up=dict(f=lambda t:dict(move=(0,-1520+1120*ed(t))),rate=30),low=dict(f=lambda t:dict(move=(0,2200-1130*ed(t))),rate=30)),rate=30)
    s.cam=lambda t:(1440+18*sin(t*1.1)+16*spring(t-lid,6,4),1080+14*sin(t*1.7),1.0+.03*sin(t*.8));s.save()

@shot
def jelly_cancan():
    s=Shot('jelly-cancan',8.8,.05,(611,120));b=.5
    plate(s,'sea',tone(fit(src('deep-water'),1440,1080),.42),1440,1080,3700,2775,depth=.35)
    K=[('jellyfish-frilled',900),('jellyfish-dark',960),('jellyfish-long-arms',900),('jellyfish-dark',960),('jellyfish-frilled',900)]
    XS=[260,850,1440,2030,2620];leg0=[2.35,2.1,1.1,2.1,2.35];c0,c1=3.0,6.5;kick=6.5;odd=7.75
    def beat(t):return (t-c0)/b
    def amt(t,side):   # how high the leg is, 0 to 1
        if c0<=t<c1:
            n=int(beat(t));f=beat(t)-n;return sin(pi*min(1,f*1.05))**.8 if n%2==side else 0
        if c1<=t<c1+.9 and side==1:return ss(kick-.0,kick+.16,t)*(1-ss(kick+.5,kick+.9,t))*1.25
        return 0
    for i,((n,h),x) in enumerate(zip(K,XS)):
        def bod(t,i=i):
            q=abs(sin(pi*beat(t))) if c0<=t<c1 else 0;look=(5 if i<2 else -5 if i>2 else 0)*ss(1.6,1.8,t)*(1-ss(2.2,2.5,t))
            lk2=(-1 if i<4 else 0)*0+ (6 if i<4 else 0)*ss(odd+.15,odd+.3,t);bow=0
            dr=ss(0,1,t);return dict(y=-70*q+26*sin(t*1.7+i)*(1-ss(2.6,3,t))+(1-ss(-.6,.9,t))*300-160*math.exp(-6*max(0,t-kick-.1))*(t>kick)*0,turn=look+lk2+4*sin(pi*beat(t)/1)*(c0<=t<c1),sx=1-.05*q+.03*sin(t*3+i),sy=1+.05*q)
        Y=900
        for sd in(0,1):
            def lg(t,sd=sd,i=i,bod=bod):
                B=bod(t);t0=leg0[i]+.3*sd;o=ss(t0,t0+.22,t);a=amt(t,sd)
                if i==4 and sd==1 and t>odd:a=1.2*sin(pi*lin(odd,odd+.5,t))+1.1*sin(pi*lin(odd+.5,odd+.95,t))
                a=min(a,1.25);tu=(47-118*a)*(1 if sd else -1)+3*sin(t*6+i)*(1-a);return dict(x=B.get('x',0)+(34 if sd else -34),y=B['y'],turn=tu+B['turn'],s=max(.02,o)*(1+.12*spring(t-t0-.2,2.5,4)),show=t>=t0)
            s.put('bare-leg',x,Y+110,900,(.07,.06),flip=not sd,f=lg,parts=P30(foot=lambda t:7*sin(t*11)),z=4,rate=30,name=f'leg{i}{sd}')
        s.put(n,x,Y,h,(.5,.42),f=bod,z=3,rate=30,name=f'j{i}')
    def fish(t):
        if t<kick+.1:u=lin(5.0,kick+.1,t);return dict(x=mix(3500,2330,u),y=1010+40*sin(t*7),turn=3*sin(t*9),show=t>5)
        u=t-kick-.1;return dict(x=2330-1900*u,y=1010-1500*u+500*u*u,turn=-900*u,s=1+.5*u,show=u<1.2)
    s.put('herring',0,0,300,(.4,.5),f=fish,parts=P30(tail=lambda t:9*sin(t*16)),z=5,rate=30)
    s.put('star-burst',2330,1010,520,'mid',f=lambda t:dict(s=.4+4*(t-kick-.08),show=0<=t-kick-.08<.12),z=6,rate=30)
    for i in range(16):s.put('photo-bubble',ru(i,0,2880),2300,ru(i+5,50,130),'mid',f=(lambda i:lambda t:(lambda q:dict(y=-2500*q,x=50*sin(q*14+i),show=q<.98))((t*.28+i*.171)%1))(i),z=4 if i%3 else 0,rate=30,name=f'b{i}')
    s.put('photo-sea-rock',300,2420,620,'foot',z=7,depth=1.2);s.put('photo-sea-rock',2650,2480,560,'foot',flip=True,z=7,depth=1.2)
    s.cam=lambda t:(1440+260*ss(7.4,7.9,t),mix(1010,1080,ss(1.8,2.8,t)),mix(1.55,1.0,ss(1.7,2.7,t))+.18*ss(7.4,8.2,t));s.save()

@shot
def cloud_wring():
    s=Shot('cloud-wring',9,.1,(612,90))
    s.bg('field-storm',quiet=False,depth=.3,scale=1.2);G=2080
    im=flat('photo-cloud-big');w,h=im.size;K_=1.5;q_=np.asarray(im).copy();cx_=np.arange(w);lim=h-34-46*np.abs(np.sin(cx_/61.))-34*np.abs(np.sin(cx_/23.+1));q_[...,3]=np.where(np.arange(h)[:,None]>lim[None,:],0,q_[...,3]);im=Image.fromarray(q_);x1,x2=560,960;CY=640
    arr=1.0;sq_=[(1.9,2.5),(3.0,3.6)];rel=4.1;ln=5.3;off=6.5
    k=lambda t:(.5*ss(*sq_[0],t)+.5*ss(*sq_[1],t))*(1-ss(rel,rel+.4,t))
    hang=lambda t:ss(ln-.5,ln,t)
    cy=lambda t:-1500*(1-ss(arr-.9,arr,t))+30*sin(t*2)*(1-hang(t))-60*k(t)+(110*hang(t)-90*sin(pi*hang(t)))
    HW=(x2-x1)/2*K_
    mw=lambda t:(1-.12*k(t))*(1-.12*hang(t))
    def mid(t):return dict(y=cy(t),sy=(1-.62*k(t))*(1+.18*hang(t)),sx=mw(t),turn=1.5*sin(t*37)*(k(t)>.05)*(k(t)<.99))
    def end(sg):
        def f(t):return dict(x=sg*(HW*mw(t)-HW),y=cy(t),turn=sg*(26*k(t)*(1 if sg>0 else 1)+2*sin(t*37)*k(t))+sg*9*hang(t),sy=(1-.40*k(t))*(1+.22*hang(t)),sx=(1-.10*k(t))*(1-.15*hang(t)))
        return f
    def sl(a,c):return cutpoly(im,[(a,0),(c,0),(c,h),(a,h)])
    one(s,'mid',sl(x1-60,x2+60),((x1+x2)/2,h*.5),1440,CY,K_,f=mid,z=2,rate=30)
    one(s,'left',sl(0,x1+70),(x1,h*.5),1440-HW,CY,K_,f=end(-1),z=3,rate=30);one(s,'right',sl(x2-70,w),(x2,h*.5),1440+HW,CY,K_,f=end(1),z=3,rate=30)
    for sg in(-1,1):
        def hd(t,sg=sg):
            e=end(sg)(t);o=ss(6.0,6.5,t);return dict(x=sg*(HW*mw(t)+560*(1-.13*k(t))-60*hang(t))+sg*900*o,y=cy(t)-130+(70*k(t))-1500*o,turn=sg*(-8+38*k(t)))
        s.put('hand-stone-grab',1440,CY,900,(.32,.78),flip=sg<0,f=hd,z=5,rate=30,name=f'hand{sg}')
    # the water
    for i in range(60):
        g=0 if i<24 else 1;a,c=sq_[g];t0=a+.12+ru(i,0,1)*(c-a+.35);x=1440+ru(i+200,-560,560)
        s.put('photo-flame-blue',x,CY+260,ru(i+9,240,460),'mid',f=(lambda t0:lambda t:(lambda u:dict(y=600*u+3000*u*u,sx=.13,turn=0,show=0<=u<.62))(t-t0))(t0),z=1,rate=30,name=f'r{i}')
    gr=lambda t:.12+.35*ss(2.6,3.3,t)+.53*ss(3.7,4.6,t)
    for i,(x,h_) in enumerate(((760,1050),(2130,1180),(1420,760))):
        s.put('cotton-plant',x,G+40*(i==2),h_,(.5,1),f=(lambda i:lambda t:(lambda q:dict(sy=q*(1+.08*spring(t-3.9-.1*i,2,3)),sx=q**.8,turn=(24*(1-ss(2.6,3.0,t))*(1 if i%2 else -1))+2*sin(t*2+i)))(gr(t-.12*i)))(i),z=4,rate=30,name=f'cot{i}')
    rope(s,'line',1440,CY-250,3700,30,z=4,f=lambda t:dict(y=-900*(1-ss(4.4,4.9,t))+26*spring(t-ln,1.8,2)+14*spring(t-off,2.4,2.5)+16*spring(t-off-.35,2.4,2.5)),hi=1)
    for i,(x,t0,fl) in enumerate(((950,off-.6,True),(1930,off-.3,False),(2560,7.95,False))):
        s.put(['crow-perched','raven-branch','crow-perched'][i],x,CY-215,[520,420,430][i],(.55,.93),flip=fl,f=(lambda t0,i,fl:lambda t:dict(x=(-1500 if fl else 1500)*(1-ss(t0-.5,t0,t)),y=-700*(1-ss(t0-.5,t0,t))+20*sin(t*2)*.3,sy=1-.2*spring(t-t0,2.4,4),turn=6*spring(t-t0,1.6,2),show=t>t0-.5))(t0,i,fl),parts=dict(head=lambda t:5*sin(t*3)),z=6,rate=30,name=f'peg{i}')
    # a small one beside it
    sm=lambda t:dict(y=-1300*(1-ss(7.0,7.5,t))+0,turn=9*math.exp(-1.5*max(0,t-7.5))*sin(8*(t-7.5))*(t>7.5),sy=1.15)
    fig(s,'small',im,2560,CY-240,400,(.5,.08),f=sm,z=3,rate=30)
    s.put('hand-stone-grab',2560,CY-190,560,(.32,.78),f=lambda t:dict(y=sm(t)['y']-1500*ss(7.75,8.1,t),x=30,show=t>6.6),z=7,rate=30,name='hand-again')
    s.cam=lambda t:(1440+90*ss(6.6,7.4,t),1080,1.0+.05*k(t)-.0*t);s.save()

@shot
def millipede_bus():
    s=Shot('millipede-bus',9,.6,(613,120))
    s.bg('boards',quiet=False,depth=1,scale=1.2)
    im=tn(flat('millipede'),.0,.55).transpose(Image.FLIP_LEFT_RIGHT);bb=mask('millipede');bb=(im.width-bb[2],bb[1],im.width-bb[0],bb[3]);n=18;x0,x1=bb[0],bb[2];Lw=1450;K_=Lw/(x1-x0);ey=(bb[1]+bb[3])/2
    TY=880;gap=Lw-90
    B1=lambda t:path([(0,300),(.05,300),(1.4,2560),(3.45,2560),(3.7,2480),(4.8,9200),(9,9200)],t)[0]-0
    B2=lambda t:path([(0,-300),(5.7,-300),(6.6,1500),(7.0,1560),(8.05,6300),(9,6300)],t)[0]
    MX=1720
    def bus(tag,X,units,eat=None):
        for j in range(units):
            cuts=[];P={}
            for i in range(n):
                a=x0+(x1-x0)*i/n;c=x0+(x1-x0)*(i+1)/n;q=cutpoly(im,[(a-4,0),(c+4,0),(c+4,im.height),(a-4,im.height)])
                if q.getchannel('A').getbbox() is None:continue
                nm=f's{i}';cuts.append((nm,q,((a+c)/2,ey),i))
                def pf(t,i=i,j=j):
                    X_=X(t)-gap*j;mv=X(t+.05)-X(t-.05);y=15*sin(X_/95+i*1.15+j)+4*sin(t*30+i*2)*(abs(mv)>3);wx=X_-Lw*(1-(i+.5)/n);on=not(eat and wx>MX);return dict(move=(0,y),scale=(1,1) if on else (.001,.001))
                P[nm]=dict(f=pf,rate=30)
            pic(s,f'{tag}{j}',cuts,x=0,y=TY,h=1,pivot='mid',f=(lambda j:lambda t:dict(x=X(t)-gap*j,show=-300<X(t)-gap*j<4600))(j),parts=P,z=2+j*0,rate=30);setf(s,k=K_,v=(x1,ey))
    bus('a',B1,2);bus('b',B2,3,True)
    Q=[('potato-beetle',380,560,1.65),('rose-beetle',430,1010,1.9),('burying-beetle',430,1450,2.15),('potato-beetle',380,1890,2.4),('rose-beetle',430,2330,2.65)]
    for i,(k_,h,x,t0) in enumerate(Q):
        def f(t,i=i,x=x,t0=t0):
            w0=(3000-x)
            if t<t0:u=1-(1-lin(-.3+.12*i,.5+.12*i,t))**2;y=mix(1200,0,u);return dict(y=y,turn=7*sin(t*22+i)*(u<1)+(5*sin(t*2.3+i)),x=0)
            u=lin(t0,t0+.3,t);return dict(x=(B1(t)-2560)+0*u,y=(TY-1650)*u-300*sin(pi*u),s=1+.35*sin(pi*u)-.12*spring(t-t0-.3,2.4,4)*(u>=1),turn=360*u*0+90*ss(3.0,3.2,t)*1+5*sin(t*18+i)*(t>4),show=t<6)
        s.put(k_,x,1650,h,'mid',f=f,z=6,rate=30,name=f'bug{i}')
    gulps=[7.05+.105*i for i in range(10)]
    fat=lambda t:sum(ss(q,q+.08,t) for q in gulps)/10
    def toad(t):
        u=1-(1-lin(3.9,4.7,t))**2;v=ss(5.75,6.05,t);x=mix(1440,MX+230,v);y=mix(mix(2900,1650,u),TY,v);tu=mix(0,-90,v)+6*sin(t*20)*(t<5.4);j=sum(spring(t-q,4,8) for q in gulps)
        return dict(x=x,y=y,turn=tu,sx=(1+.75*fat(t)+.06*j)*(1-.0*t),sy=1+.16*fat(t)-.05*j+.05*spring(t-8.35,3,4),s=1+.25*sin(pi*v),show=t>3.8)
    s.put('toad-from-above',0,0,900,'mid',f=toad,parts=dict(lfore=lambda t:7*sin(t*18)*(t<6),rfore=lambda t:-7*sin(t*18)*(t<6),lhind=lambda t:-7*sin(t*18)*(t<6),rhind=lambda t:7*sin(t*18)*(t<6)),z=8,rate=30)
    def out(t):u=t-8.3;return dict(x=MX-190-900*u,y=TY+10*sin(t*20),turn=-90+7*sin(t*25),s=min(1,.3+3*u),show=u>0)
    s.put('potato-beetle',0,0,380,'mid',f=out,z=7,rate=30,name='bug-out')
    s.cam=lambda t:(*path([(0,1440,1330),(1.4,1440,1200),(3.4,1440,1200),(4.6,1440,1200),(6.2,1560,960),(9,1560,930)],t),path([(0,1.1),(5.4,1.08),(6.6,1.12),(9,1.22)],t)[0]);s.save()

@shot
def web_record():
    s=Shot('web-record',9,.05,(614,120));C=(1150,1120)
    plate(s,'table',tone(fit(src('boards'),1440,1080),.34,1.5,.62),1440,1080,3300,2475,z=-50)
    fig(s,'deck',tn(flat('sun-halo'),.02,.65),*C,2060,z=0)
    im=flat('spider-web');cx,cy=447,497;R_=400;dk=disc(im,(cx,cy),R_)
    sk=[3.6+.42*i for i in range(5)];eat=5.75;stuck=7.0
    w_=150
    def A_(t):
        a=w_*max(0,t-.0)*ss(-.2,.9,t) if t<sk[0] else w_*sk[0]
        if t>=sk[0]:
            q=(t-sk[0]);e=sk[-1]+.42
            if t<e:v=(q%.42)/.42;return a+(70*min(1,v/.72) if v<.72 else 70*(1-(v-.72)/.28))
            return a+190*(t-e)+ (60*(t-stuck)**2 if t>stuck else 0)
        return a
    one(s,'disc',dk,(cx,cy),*C,930/R_,f=lambda t:dict(turn=A_(t)),z=1,rate=30)
    BH=1300;bw=BH*866/747;TA=-14.;TR=610   # where the beak rests
    P0=(C[0]+TR*cos(math.radians(TA)),C[1]+TR*sin(math.radians(TA)))
    jolt=lambda t:sum(pulse(t,q,9) for q in sk)
    def bird(t):
        lift=1-ss(.7,1.0,t);g=dict(x=P0[0]-60*lin(1,3.6,t),y=P0[1]-230*lift-60*jolt(t),turn=8*lift+3*jolt(t)+1.2*sin(t*12)*(1<t<3.6))
        if sk[-1]+.42<t<eat+.4:k=sin(pi*lin(eat-.22,eat+.2,t));g['y']-=170*k;g['turn']+=9*k
        if t>stuck:
            a=A_(t)-A_(stuck);r=math.radians(TA+a);q=TR-60;g=dict(x=C[0]+q*cos(r),y=C[1]+q*sin(r),turn=a+3*sin(t*30))
        return g
    s.put('curlew',0,0,BH,(.0,.165),f=bird,parts=P30(leg=lambda t:12*sin(t*24)*(t>stuck),leg_far=lambda t:-12*sin(t*24)*(t>stuck)),z=6,rate=30)
    fa=-20
    def hf(t):
        ld=2.9
        if t<ld:u=ss(1.9,ld,t);a=math.radians(fa+A_(ld));tx,ty=C[0]+560*cos(a),C[1]+560*sin(a);return dict(x=mix(-300,tx,u)+110*sin(t*12)*(1-u),y=mix(300,ty,u)+90*sin(t*15)*(1-u),turn=60+30*sin(t*8),show=t>1.9)
        a=fa+A_(t);r=math.radians(a);return dict(x=C[0]+560*cos(r),y=C[1]+560*sin(r),turn=a+60-fa-A_(ld)+8*sin(t*50),show=t<eat)
    s.put('horsefly',0,0,330,'mid',f=hf,parts=P30(wing=lambda t:9*sin(t*47),wing_far=lambda t:-9*sin(t*47)),z=4,rate=30)
    # dancers on the table: they follow the music, and repeat when it sticks
    clock=lambda t:t if t<sk[0] else (sk[0]+((t-sk[0])%.42)*.9 if t<sk[-1]+.42 else t)
    for i,(k_,x,y,h) in enumerate((('underwing-moth',2560,330,420),('moth',2480,1850,430),('sulphur-butterfly',180,250,380),('regal-moth',170,1960,380))):
        def f(t,i=i):
            c=clock(t);v=ss(1.1,1.4,t);r=max(0,t-stuck-.3);return dict(x=70*sin(pi*c/.5)*v+(1 if i<2 else -1)*500*r*r,y=-60*abs(sin(pi*c/.5))*v+(-1 if i in(0,2) else 1)*250*r*r,turn=16*sin(pi*c/.5)*v,s=1+.05*sin(2*pi*c/.5)*v)
        w1=lambda t,i=i:11*sin(2*pi*clock(t)/.25+i);P=P30(wing_left=w1,wing_right=lambda t,w1=w1:-w1(t)) if k_.startswith('sulphur') else P30(wing=w1,wing_far=lambda t,w1=w1:-w1(t))
        s.put(k_,x,y,h,'mid',f=f,parts=P,z=3,rate=30)
    def sp(t):   # the owner of the web comes out
        u=ss(6.2,6.85,t);b=bird(t);x,y=b['x'],b['y'];r=math.radians(b.get('turn',0));return dict(x=mix(C[0],x+90*cos(r),u),y=mix(C[1],y+90*sin(r)-0,u),turn=90*u+b.get('turn',0)*(t>stuck)+10*sin(t*34)*(u<1),s=ss(6.0,6.2,t)*(1+.1*sin(t*24)*(t>stuck)),show=t>6.0)
    s.put('bird-spider',0,0,560,'mid',f=sp,parts={},z=8,rate=30)
    s.cam=lambda t:(mix(1330,1440,ss(0,1.2,t)),1080,mix(1.25,1.0,ss(.2,1.4,t))+.16*ss(3.3,3.7,t)*(1-ss(5.9,6.6,t))-.10*ss(stuck,stuck+.5,t));s.save()

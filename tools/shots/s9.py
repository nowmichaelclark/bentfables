"""Orchard, field, barn, porch, swamp, road, nest, fishing, camp, quilt and fair: 14 shots."""
from s7lib import *
W.clear()
def dk(s,which,g=.5,con=1.1,depth=.3,scale=1.25,x=1440,y=1080,name='back',f=None,z=-50,mid=.5):
    """A background made darker (or lighter)."""
    plate(s,name,tone(fit(src(which),1440,1080),g,con,mid),x,y,2880*scale,2160*scale,z=z,depth=depth,f=f)
def hop(t,a,d,h):u=lin(a,a+d,t);return -h*4*u*(1-u)
def wat(s,WL,z=6,h=None):
    for i,(rg,dy,fl) in enumerate((('photo-sea-swell',-10,False),('photo-sea-swell',50,True),('photo-sea-waves',230,False))):
        wide(s,rg,4400,WL+dy,z=z+i//2,flip=fl,f=(lambda i:lambda t:dict(x=50*sin(t*.8+i*2),y=11*sin(t*2+i)))(i),rate=30)

@shot
def apple_house():
    s=Shot('apple-house',8.8,.1,(901,120))
    dk(s,'orchard',.5,1.2)
    AX,AY=1560,1180;K1=[1.0,1.18,1.36];K2=[4.3,4.45,4.6,4.75];fall=5.1;drop=7.55
    kn=lambda t:sum(pulse(t,q,16) for q in K1+K2)
    s.put('peach-branch',1500,-420,1050,(.5,0),f=lambda t:dict(turn=1.5*sin(t*1.3)-5*spring(t-fall,1.6,1.6)-1.2*kn(t),y=-60*ss(fall,fall+.2,t)),z=1,rate=30)
    ap=lambda t:dict(y=(0 if t<fall else 5200*(t-fall)**2),turn=(1.4*sin(t*1.3)+1.5*kn(t)*sin(t*70)+3*sin(t*50)*ss(4.8,fall,t) if t<fall else 14*(t-fall)),show=t<fall+1)
    s.put('apple',AX,AY,1780,'mid',f=ap,z=2,rate=30)
    DX,DY,DH=1560,1830,820;dw=DH*527/1279
    op=lambda t:ss(2.0,2.12,t)*(1-ss(3.6,3.68,t))+ss(6.0,6.35,t)*(1-ss(drop+.15,drop+.3,t))
    jit=lambda t:dict(x=6*kn(t)*sin(t*80)+9*sin(t*70)*pulse(t,3.66,6))
    fig(s,'hole',ink(flat('door-gothic'),.03),DX,DY,DH,(.5,1),f=jit,z=3,rate=30)
    s.put('door-gothic',DX-dw/2,DY,DH,(0,1),f=lambda t:dict(jit(t),sx=max(.1,1-.93*op(t)),sy=1+.05*op(t)),z=5,rate=30)
    for i,x in enumerate((1080,2040)):s.put('window-casement',x,1240,430,'mid',f=lambda t:dict(ap(t),turn=0),z=3,rate=30,name=f'win{i}')
    def man(t):
        a=ss(2.05,2.25,t)*(1-ss(3.45,3.6,t));c=ss(6.3,6.7,t)
        g=dict(x=-40*a+40*(1-a)*(t<4),sx=max(.06,a),y=-22*abs(sin(t*13))*(t<3.4),turn=-5*a+2*sin(t*16)*a,show=2.05<t<3.6)
        if t>5.9:g=dict(x=-60*c,sx=max(.06,c),turn=-14*ss(6.75,6.95,t)*(1-ss(7.2,7.3,t)),y=(0 if t<drop else 4600*(t-drop)**2),show=True)
        return g
    s.put('old-man-pointing',DX,DY-8,740,(.5,1),f=man,parts=P30(arm=lambda t:9*sin(t*15)*(t<4)),z=4,rate=30)
    s.put('leaf-big',620,1960,760,(.5,.5),f=lambda t:dict(turn=36+1.5*sin(t*1.7)+2*spring(t-.6,2,3)),z=2,rate=30)
    def bird(t):
        if t<.6:u=lin(0,.6,t);return dict(x=mix(-1300,0,u),y=-500*(1-u)**2,turn=12*(1-u),sx=1)
        k=max([0]+[1-abs(t-q)/.07 for q in K1+K2 if abs(t-q)<.07]);g=dict(x=120*k-0,turn=13*k-3,y=0)
        if 2.05<t<4.0:g.update(x=-150*ss(2.05,2.2,t),turn=-14*ss(2.05,2.2,t)+2*sin(t*40)*(t<3.6))
        if 4.0<t<4.2:g.update(x=-150*(1-ss(4.0,4.2,t)),turn=-14*(1-ss(4,4.2,t)))
        if t>fall:g.update(x=-40,turn=22*ss(fall+.15,fall+.35,t)*(1-ss(5.8,6.0,t))+24*ss(drop+.1,drop+.3,t)*(1-ss(8.3,8.45,t)))
        return g
    s.put('snow-bunting',800,1800,560,(.6,1),f=bird,parts=P30(tail=lambda t:7*sin(t*4)),z=6,rate=30)
    s.cam=lambda t:(mix(1330,1300,ss(4,6,t)),mix(1230,1290,ss(4,6,t))+18*spring(t-3.66,5,5),mix(1.12,1.32,ss(fall,6.2,t)));s.save()

@shot
def cotton_beast():
    s=Shot('cotton-beast',8.6,.1,(902,120));dk(s,'ga-cotton',.45,1.2,scale=1.3)
    BX,BY,BH=1420,2280,1800;k=BH/1237
    im=flat('photo-cotton-boll');b0=mask('photo-cotton-boll');P=lambda u,v:(b0[0]+u*1522,b0[1]+v*1237)
    ln=[P(.36,.40),P(.45,.36),P(.55,.44),P(.66,.36),P(.77,.44),P(.88,.36)]
    fr=cutpoly(im,[P(-.05,.40)]+ln+[P(1.05,.36),P(1.05,1.05),P(-.05,1.05)]);Q=[1.1,1.9,2.5,2.95,3.3,3.6];big=4.7
    sq=lambda t:sum(spring(t-q,3,5) for q in Q)+1.6*spring(t-big-.6,2.2,2.5)
    pre=lambda t:.5*sin(t*30)*ss(.4,1.0,t)*(t<1.1)+sin(t*44)*ss(3.9,big,t)*(t<big+.6)
    bol=lambda t:dict(sy=1-.05*sq(t)+.02*pre(t),sx=1+.04*sq(t)+.03*pre(t)+.10*ss(4.0,big,t)*(1-ss(big+.55,big+.7,t)),turn=1.5*pre(t))
    c=((b0[0]+b0[2])/2,b0[3]);one(s,'boll',im,c,BX,BY,k,z=1,f=bol,rate=30);one(s,'front',fr,c,BX,BY,k,z=4,f=bol,rate=30)
    MX,MY=BX+.16*1522*k,BY-.66*BH
    for i,q in enumerate(Q):
        d=1 if i%2 else -1;H=560-30*(i%3)
        def f(t,q=q,d=d,i=i):
            u=t-q;up=ss(-.45,-.1,u);
            if u<0:return dict(x=0,y=430-300*up,turn=0,show=u>-.45)
            T=.75;x=d*(1500*u);y=130-1500*u+2300*u*u
            if y>900:n=(u-.85)%.42/.42;y=900-240*4*n*(1-n)
            return dict(x=x,y=min(y,900) if y<=900 else y,turn=d*(-16+34*min(u,.8)),show=u<1.7)
        s.put('photo-white-rabbit',MX,MY+330,H,(.5,1),flip=d>0,f=f,parts=P30(ear_l=lambda t:9*sin(t*17),ear_r=lambda t:-9*sin(t*17+1)),z=3 if 0 else 2,rate=30,name=f'rab{i}')
    def beast(t):
        u=ss(big,big+.6,t);v=t-big-1.5;g=dict(y=900-640*u,sx=.5+.5*ss(big+.3,big+.65,t)+.06*spring(t-big-.6,2.4,3),sy=1+.10*sin(pi*u),turn=5*sin(t*28)*(t<big+.6)+2*sin(t*5),show=t>big)
        if v>0:w=lin(0,.55,v);g.update(x=-1010*w,y=260+(530*w)-700*sin(pi*w)*.8,turn=-10*sin(pi*w));
        if v>.55:g.update(x=-1010,y=790,sy=1-.16*spring(v-.55,2.2,3),turn=0)
        return g
    jump=big+1.5
    def bs(t):
        g=beast(t);u=ss(big,big+.6,t);g['s']=mix(.4,1,u);g['y']=mix(420,260,u) if t<jump else g['y'];return g
    s.put('shaggy-beast',MX+40,MY+260,1180,(.5,1),f=lambda t:dict(bs(t),show=big<t<jump),parts=P30(head=lambda t:5*sin(t*4)),z=2,rate=30)
    s.put('shaggy-beast',MX+40,MY+260,1180,(.5,1),f=lambda t:dict(bs(t),show=t>=jump),parts=P30(head=lambda t:5*sin(t*4)),z=6,rate=30,name='beast2')
    # one rabbit comes back and sits on it
    def back(t):u=lin(7.2,7.7,t);return dict(x=mix(2100,-300,u),y=mix(600,-440,u)-500*sin(pi*u),turn=-8*(1-u),sy=1-.14*spring(t-7.7,2.6,4),show=t>7.2)
    s.put('photo-white-rabbit',MX-620,MY+330,440,(.5,1),f=back,parts=P30(ear_l=lambda t:9*sin(t*9)),z=8,rate=30,name='back')
    for i in range(10):s.put('photo-cotton-open',MX,MY+60,130+20*(i%3),'mid',f=(lambda i:lambda t:(lambda u:dict(x=(i-4.5)*190*u,y=-ru(i+3,500,1700)*u+1100*u*u,turn=200*u,show=0<u<1.6))(t-big-.5))(i),z=5,rate=30,name=f'tuft{i}')
    s.cam=lambda t:(mix(1560,1440,ss(4.4,5.4,t)),mix(1120,1080,ss(4.4,5.4,t))+30*spring(t-big-2.05,3,4),mix(1.35,1.0,ss(3.6,5.4,t))+.05*ss(7,8.5,t));s.save()

@shot
def cock_sun():
    s=Shot('cock-sun',9,.1,(903,100));C_=[1.0,1.8,2.6];cough=3.5;huge=5.0;land_=6.9
    lv=lambda t:(0 if t<1.0 else 1 if t<1.8 else 2 if t<2.6 else 3 if t<cough+.15 else 2 if t<cough+.3 else 1 if t<cough+.45 else 0 if t<huge else 3 if t<huge+.45 else 0 if t<land_ else 3)
    for i,g in enumerate((.32,.5,.72,1.0)):dk(s,'sky-sunset',g,1.0,name=f'sky{i}',z=-50+i,scale=1.35,y=1300,depth=.2,f=(lambda i:lambda t:dict(show=lv(t)==i))(i))
    def sun(t):
        y=sum(380*(1-math.exp(-7*(t-q))*cos(9*(t-q))) if t>=q else 0 for q in C_);y-=1240*ss(cough,cough+.6,t)
        g=dict(y=-y,x=0,turn=t*6)
        if t>huge:u=t-huge;g.update(y=-5200*u,show=u<.6)
        if t>land_-.45:
            u=lin(land_-.45,land_,t);g=dict(x=870,y=mix(-3000,-1370,u*u),sy=1-.22*spring(t-land_,2.6,3.2),sx=1+.16*spring(t-land_,2.6,3.2),turn=0,show=True)
            if t>7.9:g['turn']=7*sin((t-7.9)*5);g['x']+=30*sin((t-7.9)*5)
        return g
    s.put('photo-sun-disk',1330,2130,760,(.5,.5),f=sun,z=1,rate=30)
    slab(s,'leaves-ground',1900,3,scale=1.25);s.cast[-1]['name']='ground'
    s.put('photo-barn',2030,1980,900,(.5,1),f=lambda t:dict(sy=1-.16*spring(t-land_,2.6,3.2),sx=1+.05*spring(t-land_,2.6,3.2)),z=4,rate=30)
    def crow(t):return max([0]+[ss(q-.32,q-.12,t)*-.6*(1-ss(q-.12,q,t))+ss(q-.1,q,t)*(1-ss(q+.35,q+.55,t)) for q in C_+[huge]],key=abs)
    big=lambda t:ss(4.1,huge-.12,t)*(1-ss(huge-.1,huge+.02,t))
    def ck(t):
        c=crow(t);j=sum(pulse(t,q,9) for q in(cough,cough+.18,cough+.36));return dict(sy=1+.13*c-.10*big(t)-.07*j,sx=1-.05*c+.30*big(t)+.05*j,turn=-7*c*(1 if t<huge-.3 else 1.5)+5*big(t)+6*j,y=-70*max(0,c)*(t>huge-.2)-160*spring(t-land_,1.8,3)*(t>land_))
    s.put('game-cock',760,2010,1500,(.45,1),flip=True,f=ck,parts=P30(head=lambda t:7*crow(t)+7*ss(huge+.5,huge+.8,t)*(1-ss(land_-.1,land_,t)),tail=lambda t:5*sin(t*6)+5*crow(t)),z=6,rate=30)
    s.put('feather-flight' if os.path.exists(A+'feather-flight') else 'seed-maple',1000,900,85,'mid',f=lambda t:(lambda u:dict(x=260*sin(u*3),y=420*u,turn=50*sin(u*3),show=0<u<2.6))(t-cough-.36),z=7,rate=30)
    for sg in(-1,1):s.put('photo-smoke-low',2200,1130,220,'foot',flip=sg>0,f=(lambda sg:lambda t:(lambda u:dict(x=sg*420*u,s=.4+u,show=0<u<.45))(t-land_))(sg),z=5,rate=30,name=f'du{sg}')
    s.cam=lambda t:(1440,1080+34*spring(t-land_,3.4,4)-60*ss(huge+.4,huge+.9,t)*(1-ss(land_-.4,land_,t)),1.06+.05*ss(7.4,8.8,t));s.save()

@shot
def porch_loop():
    s=Shot('porch-loop',9,.1,(904,120));dk(s,'porch-night',.8,1.15,depth=.3,scale=1.25)
    PX,PY,L,H=1440,520,1230,800;t1,t2=2.5,6.1;W_=H*713/493;snap=7.5;hit=7.75
    def g(u,r=.16):   # speeds up, runs, slows down
        u=clamp(u);v=1/(1-r);return v*u*u/(2*r) if u<r else v*(u-r/2) if u<1-r else 1-v*(1-u)**2/(2*r)
    def th(t):
        if t<t1:return path([(0,14),(.5,-20),(1.0,28),(1.5,-38),(2.0,54),(t1,-74)],t)[0]
        if t<t2:return -74+(1080+42+74)*g((t-t1)/(t2-t1))
        return 1080+path([(t2,42),(6.6,-26),(7.1,16),(snap,0),(9,0)],t)[0]
    tt=[i/100 for i in range(900)];cr=[next(q for q in tt if th(q)>=d) for d in(180,540,900)]
    dy=lambda t:0 if t<snap else 330*lin(snap,hit,t)**2
    sqz=lambda t:.12*spring(t-hit,2.4,3.6)
    def at(ox,oy,extra=lambda t:{}):   # ox, oy from the seat's foot, in the frame that swings
        def f(t):
            a=math.radians(th(t));x=ox;y=L+oy;e=extra(t);y+=e.pop('y',0);return dict(x=x*cos(a)-y*sin(a),y=x*sin(a)+y*cos(a)+dy(t),turn=th(t)+e.pop('turn',0),sy=1-sqz(t),sx=1+.5*sqz(t),**e)
        return f
    plate(s,'beam',tone(fit(src('boards'),1500,60),.9,1.1),PX,PY-20,3600,144,z=1)
    for i,sg in enumerate((-1,1)):
        im=tn(flat('rope-length'),.6,1).rotate(32,expand=True,resample=Image.BICUBIC);im=im.crop(im.getchannel('A').getbbox());c=im.height//2;im=im.crop((80,c-26,im.width-80,c+26))
        qx,qy=sg*.40*W_,L-.62*H;Rl=math.hypot(qx,qy);ra=math.degrees(math.atan2(qy,qx));kx=34*im.width/im.height
        fig(s,f'rope{i}',im,PX,PY,34,(0,.5),f=(lambda sg,Rl,ra,kx:lambda t:dict(turn=ra+th(t) if t<snap else 90+(ra-90)*math.exp(-3*(t-snap))+sg*12*sin((t-snap)*7),sx=Rl*(1 if t<snap else .42)/kx))(sg,Rl,ra,kx),z=2,rate=30)
    s.put('porch-swing',PX,PY,H,(.5,1),f=at(0,0),parts=P30(head=lambda t:5*sin(t*4)),z=3,rate=30)
    hop=lambda i:(lambda t:dict(y=-60*abs(sin(t*8+i))*(t>hit+.3)-150*spring(t-hit,1.6,4)*(t>hit),turn=4*sin(t*7+i),show=t>cr[i]))
    s.put('capybara',PX,PY,470,(.5,1),f=at(330,-250,hop(0)),z=4,rate=30)
    s.put('great-dane',PX,PY,640,(.5,1),f=at(-330,-240,hop(1)),z=4,rate=30)
    fig(s,'bear',tn(flat('bear-sitting-wave'),.28,1),PX,PY,980,(.5,1),f=at(20,-560,hop(2)),z=2,rate=30)
    for sg in(-1,1):s.put('photo-smoke-low',PX,2090,300,'foot',flip=sg>0,f=(lambda sg:lambda t:(lambda u:dict(x=sg*(300+700*u),s=.5+u,show=0<u<.55))((t-hit)/.8))(sg),z=6,rate=30,name=f'du{sg}')
    s.cam=lambda t:(1440,1080-60*ss(2.2,3,t)*(1-ss(6,6.6,t))+34*spring(t-hit,4,4),1.12-.10*ss(1.5,3,t)+.12*ss(7.9,8.9,t));s.save()

@shot
def long_legs():
    s=Shot('long-legs',8.8,.1,(905,96));WL=1850;dk(s,'ga-swamp',.75,1.2,depth=.3,scale=1.25)
    G_=[1.0,1.7,2.3,2.8,3.25,3.65,4.0]
    fi=flat('flamingo');fb=mask('flamingo');FH=fb[3]-fb[1];c0,c1=fb[1]+.60*FH,fb[1]+.95*FH;lx=fb[0]+.42*(fb[2]-fb[0])
    shaft=cutpoly(fi,[(0,c0),(fi.width,c0),(fi.width,c1+2),(0,c1+2)]);feet=cutpoly(fi,[(0,c1),(fi.width,c1),(fi.width,fi.height),(0,fi.height)])
    def stilts(name,X,y,k,top,z,flip,f=lambda t:{},show=lambda t:True):   # top(t): the length of the shaft
        one(s,name+'-legs',shaft,(lx,c1),X,y,k,f=lambda t:dict(f(t),sy=max(.02,top(t)/((c1-c0)*k)),show=show(t)),z=z,rate=30,flip=flip)
        one(s,name+'-feet',feet,(lx,c1),X,y,k,f=lambda t:dict(x=f(t).get('x',0),show=show(t)),z=z,rate=30,flip=flip)
    def bird(name,rig,h,cut,X,flip,grow,hx,z=3,lk=1.1):
        im=flat(rig);b=mask(rig);cy=b[1]+cut*(b[3]-b[1]);k=h/(b[3]-b[1]);top=cutpoly(im,[(0,0),(im.width,0),(im.width,cy),(0,cy)])
        foot=WL+110;Lh=(b[3]-cy)*k;px=b[0]+hx*(b[2]-b[0]);ex=lambda t:sum(e*(ss(q,q+.28,t)+.13*spring(t-q-.2,2.6,4)) for q,e in grow)
        sw=lambda t:1.3*sin(t*2.1+X)*min(1,ex(t)/900)
        def bf(t):a=math.radians(sw(t));L=Lh+ex(t);return dict(x=L*sin(a),y=Lh-L*cos(a),turn=sw(t)*2.2+5*max([0]+[pulse(t,q,6) for q,_ in grow]))
        stilts(name,X,foot,lk,lambda t:Lh+40+ex(t),z-1,flip,lambda t:dict(turn=sw(t)));one(s,name,top,(px,cy),X,foot-Lh,k,f=bf,z=z,rate=30,flip=flip)
    bird('spoon','spoonbill',1250,.82,1950,False,[(G_[0],330),(G_[3],650),(G_[5],2300)],.62,4)
    bird('flam','flamingo',1000,.60,1000,False,[(G_[1],560),(G_[4],800),(G_[6],2300)],.42,5)
    bird('ibis','ibis',760,.72,2600,False,[(G_[2],1000),(G_[5]+.1,2400)],.68,3)
    du=lambda t:path([(0,4100),(4.4,4100),(6.4,1500),(7.0,1470),(9,1440)],t)[0]
    e=lambda t:900*(ss(7.7,7.95,t)+.13*spring(t-7.85,2.6,4))
    stilts('duck',0,WL+110,1.1,lambda t:max(0,e(t)-20),5,False,lambda t:dict(x=du(t)),lambda t:t>7.68)
    s.put('canada-goose',0,WL+110,420,(.5,1),f=lambda t:dict(x=du(t),y=10*sin(t*4)-e(t),turn=2*sin(t*4)+9*ss(7.0,7.2,t)*(1-ss(7.5,7.65,t))+5*spring(t-7.9,2,2)),parts=P30(head=lambda t:7*ss(6.9,7.1,t)-5*sin(t*3)*(t<6.9)),z=6,rate=30)
    wat(s,WL,7)
    s.cam=lambda t:(1440,1080-50*ss(2,3.4,t)+110*ss(4.6,5.4,t)-160*ss(7.7,8.0,t),1.04-.04*ss(1,3,t)+.12*ss(4.8,6.4,t)-.10*ss(7.6,8.0,t));s.save()

@shot
def own_snow():
    s=Shot('own-snow',8.8,.7,(906,100));G=1950;s.bg('hay-field',quiet=False,depth=.4,scale=1.2)
    fl=5.35
    cx=lambda t:path([(0,860),(2.6,860),(3.0,1000),(3.3,860),(9,860)],t)[0]
    im=flat('photo-steam-ball')
    s.put('photo-steam-ball',0,380,640,'mid',f=lambda t:dict(x=cx(t)+20*sin(t*1.3),y=16*sin(t*2),sx=1.35),z=6,rate=30)
    FL=[tn(flat(f'snowflake-{q}').resize((200,200)),.85,1) for q in(3,4,5,6,8)]
    for i in range(34):
        ph=ru(i,0,1);dx=ru(i+50,-480,480)
        fig(s,f'f{i}',FL[i%5],0,480,ru(i+9,80,150),'mid',f=(lambda i,ph,dx:lambda t:(lambda q:dict(x=cx(t)+dx+40*sin(q*7+i),y=1500*q,turn=200*q+i*30,show=q<.985))((t*.42+ph)%1))(i,ph,dx),z=7 if i%2 else 2,rate=30)
    s.put('husky',860,G,1050,(.5,1),f=lambda t:dict(sy=1+.012*sin(t*8),y=0),parts=P30(head=lambda t:5*sin(t*1.8)+4*sin(t*9)*(t<2)),z=4,rate=30)
    # a heap of snow grows at his feet
    s.put('photo-cloud-big',860,G+110,430,(.5,1),f=lambda t:dict(sy=.25+1.0*lin(0,8.8,t),sx=1.6),z=5,rate=30)
    def gh(t):
        x=path([(0,2230),(1.6,2230),(2.6,1720),(3.4,1720),(3.8,2150),(9,2150)],t)[0];p=sin(t*26)*(t<1.6 or 3.9<t<fl);sqh=ss(fl,fl+.07,t)
        return dict(x=x,y=-16*abs(sin(t*16))*((1.6<t<2.6) or (3.4<t<3.8)),sy=(1+.018*p)*(1-.62*sqh)+.10*spring(t-fl-.07,2.6,3)+.5*ss(7.7,7.9,t)*0,sx=1+.22*sqh,turn=2*spring(t-fl,2,3))
    s.put('greyhound',0,G+30,1000,(.5,1),f=gh,parts=P30(head=lambda t:(5*sin(t*26) if t<1.5 else 0)+7*ss(2.5,2.7,t)*(1-ss(3.3,3.5,t))+7*ss(4.5,4.7,t)*(t<fl)),z=4,rate=30)
    c2=lambda t:path([(0,3700),(3.9,3700),(4.6,2150),(6.9,2150),(8.0,4000),(9,4000)],t)[0]
    s.put('cloud-hollar' if os.path.exists(A+'cloud-hollar') else 'cloud',0,520,360,'mid',f=lambda t:dict(x=c2(t),y=10*sin(t*3)-40*spring(t-fl+.35,3,4),sx=1+.10*ss(4.7,5.0,t)*(1-ss(5.0,5.05,t)),turn=5*sin(t*24)*(4.7<t<5.02)),z=6,rate=30)
    def flake(t):
        u=lin(fl-.33,fl,t);g=dict(x=2150,y=mix(560,G-470+90,u*u),turn=11*spring(t-fl,3,3.2),show=t>fl-.33,s=mix(.4,1,ss(0,.4,u)));g['y']-=150*0
        return g
    fig(s,'big',tn(flat('snowflake-6'),.45,1),0,0,1150,'mid',f=flake,z=5,rate=30)
    s.put('snow-bunting',2230,G-980,330,(.6,1),flip=True,f=lambda t:(lambda u:dict(x=1300*(1-u),y=-500*(1-u)**2,sy=1-.14*spring(t-7.2,2.6,4)))(ss(6.6,7.2,t)),parts=P30(tail=lambda t:8*sin(t*5),head=lambda t:5*sin(t*3)),z=6,rate=30)
    s.cam=lambda t:(mix(1440,1500,ss(3.6,5,t)),1100+36*spring(t-fl,3.5,4),1.03+.07*ss(6,8.6,t));s.save()

@shot
def two_lights():
    s=Shot('two-lights',9.2,.05,(907,88));dk(s,'night-path',1.5,1.1,depth=.35,scale=1.2)
    VX,VY=1600,1130;sp=3.3
    gl=tn(crop(flat('photo-sun-disk')).filter(ImageFilter.GaussianBlur(3)),.85,1);yy,xx=np.mgrid[0:gl.height,0:gl.width];rr=np.hypot(xx-gl.width/2,yy-gl.height/2)/(gl.width/2);gl.putalpha(Image.fromarray((255*np.clip(1-rr,0,1)**.8).astype('uint8')))
    near=lambda t,a,c:lin(a,c,t)**2.6
    for sg in(-1,1):
        def L(t,sg=sg):
            n=near(t,.4,sp);x=VX+sg*(26+330*n)-150*n;y=VY+330*n;s_=.05+.95*n
            if t>sp:u=t-sp;x+=sg*(2500*u*u+300*u);y-=500*u+60*sin(u*14);s_=1+1.3*u
            return x,y,s_
        fig(s,f'glow{sg}',gl,0,0,760,f=lambda t,L=L:(lambda q:dict(x=q[0]+4*sin(t*21),y=q[1]+(5*sin(t*17+sg)),s=q[2]*(1+.03*sin(t*33)),show=.4<t<sp+1.2))(L(t)),z=3,rate=30)
        s.put('lantern',0,0,520,(.5,.5),f=lambda t,L=L,sg=sg:(lambda q:dict(x=q[0],y=q[1],s=q[2],turn=sg*12*sin(t*9),show=sp-.02<t<sp+1.2))(L(t)),z=4,rate=30,name=f'lan{sg}')
        s.put('bat-gliding',0,0,560,(.5,.75),flip=sg<0,f=lambda t,L=L:(lambda q:dict(x=q[0],y=q[1]-250*q[2],s=q[2],sy=1+.2*sin(t*24),show=sp-.02<t<sp+1.2))(L(t)),parts=fly(10,24),z=5,rate=30,name=f'bat{sg}')
    a2,hit=5.0,7.55
    def loco(t):n=lin(a2,hit,t)**3.4;return dict(x=VX-190*n,y=VY+60+1500*n,s=.03+1.75*n,turn=.7*sin(t*40),show=a2<t<hit+.35)
    fig(s,'loco',tn(flat('locomotive-front'),.0,.95),0,0,1700,(.55,.95),f=lambda t:dict(loco(t),show=6.75<t<hit+.4),z=8,rate=30)
    for sg in(-1,1):fig(s,f'eye{sg}',gl,0,0,700,f=(lambda sg:lambda t:(lambda n:dict(x=VX+sg*(24+260*n)-120*n,y=VY+260*n,s=.05+.8*n,show=a2<t<6.8))(lin(a2,hit,t)**2.6))(sg),z=3,rate=30)
    def doe(t):
        st=ss(1.3,2.6,t)*(1-ss(sp+.6,sp+1,t))+ss(5.4,6.4,t);g=dict(turn=1.3*sin(t*44)*st*.5,sy=1+.03*ss(1.0,1.1,t)*(1-ss(4,4.3,t))-.05*ss(4.2,4.5,t)*(1-ss(4.9,5.1,t)),x=0,y=0)
        if t>6.95:u=t-6.95;g.update(x=-1500*u,y=-2500*u+2600*u*u,turn=-20*u*4)
        return g
    s.put('photo-doe',720,2230,1650,(.5,1),f=doe,parts=P30(head=lambda t:8*ss(.8,.95,t)*(1-ss(4.2,4.4,t))-8*ss(5.3,5.6,t)*(1-ss(6.7,6.8,t))),z=6,rate=30)
    def doe2(t):n=0;return dict(x=0,y=1500*(1-ss(8.05,8.35,t)),turn=5*spring(t-8.35,2,3),show=t>8.0)
    s.put('photo-doe',2130,2330,1500,(.5,1),flip=True,f=doe2,parts=P30(head=lambda t:6*sin(t*9)),z=9,rate=30,name='doe2')
    hy=lambda t:1500*(1-ss(8.05,8.35,t))
    fig(s,'glow-end',gl,2470,1370,900,f=lambda t:dict(y=hy(t),s=1+.04*sin(t*23),show=t>8.0),z=10,rate=30)
    s.put('lantern',2470,1130,480,(.5,0),f=lambda t:dict(y=hy(t),turn=16*spring(t-8.35,1.8,1.5),show=t>8.0),z=11,rate=30,name='lan-end')
    for i in range(12):leaf(s,LV[i%14],1440,1700,170,(lambda i:lambda t:(lambda u:dict(x=(i-5.5)*330*u,y=-ru(i+5,500,1700)*u+1000*u*u,turn=400*u+i*30,show=0<u<1.4))(t-hit+.1))(i),z=10)
    s.cam=lambda t:(1440+13*sin(t*61)*ss(6.6,7.4,t)*(1-ss(7.8,8.0,t)),1080+13*sin(t*53)*ss(6.6,7.4,t)*(1-ss(7.8,8.0,t)),1.02+.06*ss(.5,sp,t)-.06*ss(sp,sp+.4,t));s.save()
exec(open('s9b.py').read())
if __name__=='__main__':
    import glob
    for n in W:
        for f in glob.glob('s*.py')+glob.glob('[a-e].py'):
            if not f.startswith(('s9','s2','s7')) and f"Shot('{n}'" in open(f).read():raise SystemExit(f'{n}: name used in {f}')
    for n in sys.argv[1:] or W:W[n]()

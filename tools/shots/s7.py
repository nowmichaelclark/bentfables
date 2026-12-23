"""Georgia woods, swamp and night: 14 shots."""
from s7lib import *
W.clear()
HIDE=dict(show=False)

@shot
def jelly_umbrella():
    s=Shot('jelly-umbrella',8.4,.1,(601,100));G=1980
    s.bg('marsh-night',quiet=False,depth=.3,scale=1.6);s.cast[-1]['_']=(1440,620)+s.cast[-1]['_'][2:]
    got=2.2;PU=[3.0,3.75,4.5,5.25,6.0,6.75,7.5]
    lift=lambda t:sum(430*(1-math.exp(-3.2*(t-p)))-70*(t-p) if t>=p else 0 for p in PU)*(t>=PU[0])
    pulse_=lambda t:sum(math.exp(-4.5*(t-p)) for p in PU if t>=p)
    X=1440;H=1050;w=H*598/965
    base=lambda t:dict(y=-lift(t)+(0 if t<PU[0] else 10*sin(t*3)),x=60*sin((t-3)*1.4)*(t>3),turn=(1.5*sin(t*40)*(t<1.5)+swing(t,PU[0],9,.55,.35)*ss(3,3.3,t)-3*ss(1.7,2.2,t)*(1-ss(3,3.3,t))))
    s.put('automaton-ballerina',X,G,H,(.09,.02),f=lambda t:dict(base(t),y=base(t)['y']-H*.98,x=base(t)['x']-w*.41),parts=dict(arm=lambda t:4*sin(t*3),legs=dict(f=lambda t:5*sin(t*30)*(t<1.5)+6*sin(t*5)*(t>3),rate=30),head=lambda t:-4*ss(1.5,1.8,t)*(1-ss(3,3.2,t))+3*sin(t*2)),z=2,rate=30)
    def jelly(name,rig,h,piv,pos,z=3,t0=0,ph=0,parts={}):
        def f(t):
            p=pos(t);q=sum(math.exp(-4.5*(t-a-ph)) for a in PU if t>=a+ph)
            return dict(x=p[0],y=p[1],turn=p[2] if len(p)>2 else 0,sx=1-.17*q+.05*sin(t*4+ph*9),sy=1+.15*q-.05*sin(t*4+ph*9),show=p[3] if len(p)>3 else True)
        s.put(rig,0,0,h,piv,f=f,parts=parts,z=z,rate=30,name=name)
    def mine(t):
        b=base(t);u=ss(1.0,got,t);return (X+b['x']-w*.41+(1-u)*500*sin(3*u+1),G-H*.98+b['y']+40-1700*(1-u),b['turn']*.6+14*sin(6*u)*(1-u))
    jelly('mine','jellyfish-frilled',1280,(.36,.93),mine,3,parts=dict(arms=lambda t:4*sin(t*4)))
    RD=[('chimpanzee',760,.42,.02,'jellyfish-dark',1100,(.45,.97),-1180,-1750,.12),('alligator',420,.9,.55,'jellyfish-moon',760,(.45,.97),1300,-1800,.3),('opossum',520,.97,.62,'jellyfish-long-arms',1000,(.5,.95),-960,-2950,.2),('tightrope-walker',900,.35,.2,'jellyfish-dark',1100,(.5,.97),640,-3250,.05)]
    drop=7.0
    for i,(n,h,px,py,j,jh,jp,ox,oy,ph) in enumerate(RD):
        pos=(lambda ox,oy,ph,i:lambda t:(X+ox+70*sin(t*.9+i),G+1150+oy+300-(sum(400*(1-math.exp(-3.2*(t-p-ph)))-50*(t-p-ph) if t>=p+ph else 0 for p in PU)),5*sin(t*1.3+i),t>2.6))(ox,oy,ph,i)
        im=flat(n);
        if n=='tightrope-walker':im=cutpoly(im,[(0,0),(960,0),(960,640),(0,860)]);n='man'
        def rf(t,pos=pos,i=i):
            p=pos(t);q=dict(x=p[0],y=p[1],turn=9*sin(t*2+i)+(-62 if i==1 else 0),show=p[3])
            if i==1 and t>drop:u=t-drop;q['y']=pos(drop)[1]+300*u+2800*u*u;q['x']+=0;q['turn']+=260*u
            return q
        fig(s,'r'+n,tn(im,.02,1,.8),0,0,h,(px,py),f=rf,z=1,rate=30)
        jelly(f'j{i}',j,jh,jp,pos,1.5 if 0 else 2,ph=ph)
    rain(s,-3,seed=3,g=.55,name='back',size=(120,260));rain(s,6,lambda t:dict(show=t<got),seed=5,n=34,g=.8,name='front')
    s.put('reeds-photo-long',1440,2330,520,'foot',f=lambda t:dict(turn=.6*sin(t*2)),z=5,depth=1.15)
    s.cam=lambda t:(1440,1080-lift(t)*.97*ss(3.0,3.5,t)-60*ss(4.4,5.4,t),mix(mix(1.18,1.08,ss(1,2,t)),.72,ss(4.2,5.4,t)));s.save()

@shot
def bat_wire():
    s=Shot('bat-wire',8.6,.4,(602,120));A_=11.6;ca,sa=cos(math.radians(A_)),sin(math.radians(A_))
    s.bg('sky-dusk',quiet=False,depth=.15,scale=1.2)
    off=6.35;fall=2.85;C=(1440,1010)
    sag=lambda t:26*spring(t-fall-.3,2.2,2.2)+22*spring(t-4.6,2.4,3)+60*spring(t-off,2.0,1.8)
    P_=lambda u,t:(C[0]+u*ca,C[1]-u*sa+sag(t)*math.exp(-(u/1200)**2))
    rope(s,'wire',C[0],C[1],3900,34,z=2,f=lambda t:dict(turn=-A_,y=sag(t)*.6),lo=.0,hi=.85)
    def st(t):   # steps: a rest between them
        q=t/.5;k=int(q);return min(4.9,k+ss(.1,.75,q-k))
    def man(t):
        u=1750-330*st(min(t,2.4));x,y=P_(u,t);wob=5*sin(t*6.3)+(9*sin(t*17)*ss(2.2,2.4,t) if t<fall else 0);tu=wob
        if t>=fall:
            k=lin(fall,fall+.42,t);tu=-180*k*k+(swing(t,fall+.42,24,1.0,1.1)*sin(1)*0+24*math.exp(-1.0*(t-fall-.42))*sin(2*pi*.9*(t-fall-.42))*-1 if t>fall+.42 else 0)
        if t>off:k=lin(off+.05,off+.5,t);tu=-180-180*ss(0,1,k)+(12*math.exp(-1.4*(t-off-.5))*sin((t-off-.5)*9) if t>off+.5 else 0)
        return dict(x=x,y=y,turn=tu)
    s.put('tightrope-walker',0,0,1120,(.5,.875),f=man,parts=dict(head=lambda t:5*sin(t*4),torso=lambda t:3*sin(t*6.3+2)),z=4,rate=30)
    US=[-1420,-1080,-740,-400,560,900,1240];bt=tn(flat('bat-spread'),.0,.8)
    for i,u0 in enumerate(US):
        t0=4.15+.07*i
        def f(t,i=i,u0=u0,t0=t0):
            x,y=P_(u0,t);k=ss(t0,t0+.2,t);op=ss(4.95,5.05,t);bow=sum(sin(pi*lin(q,q+.32,t)) for q in(5.3,5.8))
            g=dict(x=x,y=y,turn=(180+5*sin(t*1.9+i))*(1-k)+8*spring(t-t0-.2,2,4),sx=.36+.05*sin(t*2.2+i)*(1-k)+op*(.12+.36*bow),sy=1-.10*bow)
            if t>off:v=t-off-.02*i;v=max(0,v);g.update(x=x+(u0*.35-300)*v*1.2,y=y-900*v-900*v*v,sx=.7+.3*sin(t*34+i),turn=8*sin(t*5+i),s=1+.25*v)
            return g
        fig(s,f'bat{i}',bt,0,0,430,(.5,.97),f=f,z=3 if u0<0 else 5,rate=30)
    def last(t):
        m=man(t);k=ss(7.35,7.75,t);a=math.radians(m['turn']);hx,hy=-560,-360;x=m['x']+hx*cos(a)-hy*sin(a);y=m['y']+hx*sin(a)+hy*cos(a)
        return dict(x=mix(-500,x,k),y=mix(300,y,k),turn=180*ss(7.6,7.85,t)+8*spring(t-7.85,1.2,1),sx=(.7+.3*sin(t*34))*(t<7.7) or .36,show=t>7.2)
    fig(s,'late',bt,0,0,360,(.5,.97),f=last,z=6,rate=30)
    s.cam=lambda t:(mix(1560,1400,ss(.5,3,t)),mix(850,1080,ss(2.6,3.4,t))-150*ss(off,off+.6,t)+0*t,mix(1.15,1.0,ss(2.4,3.4,t))+.1*ss(7,8.4,t));s.save()

@shot
def monkey_chain():
    s=Shot('monkey-chain',8.8,.8,(603,108));WL=1640
    s.bg('river-fog',quiet=True,depth=1,scale=1.25);s.cast[-1]['_']=(1440,560)+s.cast[-1]['_'][2:]
    H=640;w=H*712/720;V=(-.73*w,.80*H);Lm=math.hypot(*V);T0=math.degrees(math.atan2(-V[0],V[1]))
    mk=tn(flat('spider-monkey'),.0,.75);sn=2.0;grab=4.75;MX=1130
    top=lambda t:path([(0,-2150),(1.25,-190),(1.7,-150),(sn-.04,-150),(sn+.22,-2300),(3.6,-2300),(4.45,-210),(grab,-190),(5.5,-1900),(6.15,-1900),(6.5,-1480),(6.8,-1480),(7.15,-2130),(7.4,-2060),(9,-2080)],t)[0]
    ax=lambda t:path([(0,1180),(2.6,1180),(2.7,2360),(grab,2360),(5.5,2100),(6.5,MX+40),(9,MX)],t)[0]
    ang=lambda t,i:(9-2*i)*sin(t*2.6-.45*i)*(1-.8*ss(1.2,1.6,t)*(t<2.4))*(1-.85*ss(4.2,4.6,t)*(1-ss(4.8,5.6,t)))-(1.2*(ax(t+.12)-ax(t-.12))*.035)*(t>4.8)+14*spring(t-sn,2,1.5)
    def joint(t,n):
        x,y=ax(t),top(t)
        for i in range(n):a=math.radians(ang(t,i));x-=Lm*sin(a);y+=Lm*cos(a)
        return x,y
    N=3
    for i in range(N):
        fl=bool(i%2)
        def f(t,i=i,fl=fl):x,y=joint(t,i);return dict(x=x,y=y,turn=ang(t,i)+(T0 if fl else -T0))
        fig(s,f'm{i}',mk,0,0,H,(.745,.07),f=f,z=5-i*.0,rate=30,flip=fl)
    ga=tn(flat('alligator'),.0,.8);GH=500;Lg=GH*653/262
    drop=99
    def gator(t):
        if t<1.75:u=ss(.9,1.7,t);return dict(x=2700-250*u,y=WL+230-60*u,turn=-3)
        if t<2.75:u=lin(1.8,2.6,t);return dict(x=mix(2450,2250,u)-300*sin(pi*u)*1.4,y=WL+235-690*sin(pi*u),turn=mix(24,-24,u) if u<1 else 0)
        if t<grab:u=ss(2.75,3.6,t);return dict(x=mix(2250,2330,u),y=WL+235-20*u+8*sin(t*4),turn=-2+2*sin(t*2))
        if t<drop-.25:
            x,y=joint(t,N);u=ss(grab,grab+.45,t);return dict(x=x,y=mix(WL+160,y,ss(grab,grab+.15,t)),turn=-90*u+ang(t,3)*u+9*sin(t*9)*(t<6.4),show=True)
        v=t-drop;return dict(x=1720,y=WL+290-2600*(1-min(1,v/.3)**2) if v>0 else -900,turn=-12*(v<.3)+3*sin(t*3))
    fig(s,'gator',ga,0,0,GH,(.985,.9),f=gator,z=3,rate=30)
    tk=6.85
    def mel(t):
        if t<tk:return dict(x=MX-10+14*sin(t*1.3),y=WL+75+9*sin(t*2.2),turn=6*sin(t*1.7))
        g=gator(t);a=math.radians(g['turn']);vx,vy=-Lg*.97,-GH*.62;return dict(x=g['x']+vx*cos(a)-vy*sin(a),y=g['y']+vx*sin(a)+vy*cos(a),turn=g['turn']+90,show=t<drop-.3) if t<drop+.45 else dict(x=1130-160*ss(drop+.45,drop+.9,t),y=WL+75-420*sin(pi*lin(drop+.45,drop+.95,t)),turn=-300*ss(drop+.45,drop+.95,t))
    s.put('photo-pumpkin-round',0,0,400,'mid',f=mel,z=2.5 if 0 else 2,rate=30)
    slab(s,'river-fog',0,0) if 0 else None
    wide(s,'photo-sea-swell',4300,WL-10,z=6,f=lambda t:dict(x=60*sin(t*.8),y=12*sin(t*2)),rate=30)
    wide(s,'photo-sea-swell',4300,WL+45,z=6,flip=True,f=lambda t:dict(x=-40*sin(t*.8),y=10*sin(t*2+2)),rate=30)
    wide(s,'photo-sea-waves',4600,WL+230,z=7,f=lambda t:dict(x=-80*sin(t*.7),y=16*sin(t*2+1)),rate=30)
    for q,x,h in((1.8,2350,620),(2.55,2050,700),(6.95,1130,600)):
        s.put('splash-fan',x,WL+190,h,(.5,1),f=(lambda q:lambda t:(lambda u:dict(sx=.7+.6*u,sy=max(.03,1.2*max(0,sin(pi*clamp(u/.8)))**.6),show=0<=u<.8))(t-q))(q),z=5.5,rate=30)
    def fish(t):g=mel(t);a=math.radians(g['turn']-90);return dict(x=g['x']-150*sin(a),y=g['y']+150*cos(a),turn=90+(g['turn']-90)+(13*sin(t*17)*math.exp(-.9*max(0,t-7.1))),show=t>tk+.05)
    s.put('pollock',0,0,250,(.02,.5),f=fish,parts=P30(tail=lambda t:7*sin(t*17)),z=2,rate=30)
    s.cam=lambda t:(1440+50*ss(4,4.8,t)*(1-ss(5.6,6.4,t)),1080+26*spring(t-drop-.27,3,4),mix(1.08,1.0,ss(6.8,7.3,t)));zi(s)

@shot
def mosquito_melon():
    s=Shot('mosquito-melon',8.6,.8,(604,120));b=.25
    s.bg('cloth-check',quiet=True,depth=1,scale=1.5)
    MX,MY=1560,1090;S0=[1.5+b*i for i in range(12)]
    full=lambda t,S_=S0:sum(ss(q,q+.17,t) for q in S_)/len(S_)
    S1=[5.4+b*.8*i for i in range(9)]
    def melon(t):k=full(t);j=sum(spring(t-q,5,9) for q in S0);return dict(s=mix(1,.17,k)*(1-.04*j),sy=1+.10*sin(k*9)*k+.05*j,turn=-14*k,x=3*sin(t*44)*(1.5<t<4.5),show=True)
    s.put('watermelon',MX,MY,1500,(.985,.5),f=melon,z=1,rate=30)
    mim=flat('mosquito')
    def mosq(name,H,tip,t0,frm,belly,gone=None,z=3):
        def f(t):
            u=ss(t0-.8,t0,t);x,y=tip(t);g=dict(x=mix(frm[0],x,u)+90*sin(t*11)*(1-u),y=mix(frm[1],y,u)+70*sin(t*14)*(1-u),turn=-90+16*sin(t*9)*(1-u)+1.5*sin(t*30)*(u>=1),s=mix(1.35,1,u)*(1-.05*spring(t-t0,3,5)),show=t>t0-.8)
            if gone and t>gone:v=t-gone;g.update(y=g['y']+300*v*v*3,x=g['x']-60*v,turn=-90-90*v,s=1-.25*v)
            return g
        s.put('mosquito',0,0,H,(.5,.245),f=f,parts=P30(wing_left=lambda t:12*sin(t*61),wing_right=lambda t:-12*sin(t*61)),z=z,rate=30,name=name)
        def bf(t):
            g=f(t);k=belly(t);a=math.radians(g['turn']);d=H*(.15+.13)+H*.27*k;return dict(x=g['x']-d*sin(a),y=g['y']+d*cos(a),s=max(.02,k)*(1+.03*sin(t*30)),turn=g['turn']+90,show=k>.03 and g['show'])
        s.put('watermelon',0,0,H*.52,'mid',f=bf,z=z+.5,rate=30,name=name+'-belly');return bf
    b1=lambda t:full(t)*(1-full(t,S1)*.93)
    m1=mosq('one',1750,lambda t:(MX-30,MY),1.2,(3300,300),b1)
    def tip2(t):q=m1(t);return (q['x']+1750*.52*926/688/2*max(.04,b1(t))-30,q['y'])
    b2=lambda t:full(t,S1)*(1-.0*t)
    S2=[8.0+b*.6*i for i in range(3)]
    m2=mosq('two',1300,tip2,5.2,(4300,1900),lambda t:1.25*full(t,S1)*(1-.5*full(t,S2)),z=5)
    def tip3(t):q=m2(t);return (q['x']+1300*.52*926/688/2*1.25*(1-.5*full(t,S2))-20,q['y'])
    mosq('three',900,tip3,7.9,(4700,300),lambda t:.6*full(t,S2),z=7)
    s.cam=lambda t:(*path([(0,1300,1090),(1.3,1620,1090),(2.2,1660,1090),(4.4,1840,1090),(5.2,2250,1090),(7.2,2350,1090),(8,2560,1090)],t),path([(0,1.0),(1.3,1.75),(2.2,1.75),(4.4,1.05),(6.4,1.0),(7.4,1.15)],t)[0]);zi(s)

@shot
def lightning_photo():
    s=Shot('lightning-photo',8.6,.05,(605,112));G=1980;cut=4.6
    F=[1.0,2.0,2.8,3.5];F2=[5.7,7.0]
    br=lambda t,Q=F+F2:any(a<=t<a+.08 or a+.14<=t<a+.5 for a in Q)
    s.bg('rail-fence-night',False,.4,1.15);setf(s,f=lambda t:dict(show=t<cut and not br(t)));s.cast[-1]['name']='n1'
    s.bg('rail-fence',False,.4,1.15);setf(s,f=lambda t:dict(show=t<cut and br(t)));s.cast[-1]['name']='d1';s.cast[-1]['z']=-49
    s.bg('parlor-night',False,.4,1.2);setf(s,f=lambda t:dict(show=t>=cut and not br(t)));s.cast[-1]['name']='n2'
    s.bg('parlor',False,.4,1.2);setf(s,f=lambda t:dict(show=t>=cut and br(t)));s.cast[-1]['name']='d2';s.cast[-1]['z']=-49
    for i,(q,x,n,h) in enumerate(((1.0,2350,'photo-lightning-tree',1300),(2.0,500,'photo-lightning',1100),(2.8,2100,'photo-lightning-thin',1200),(3.5,900,'photo-lightning-tree',1000))):s.put(n,x,-120,h,'top',f=(lambda q:lambda t:dict(show=q<=t<q+.5 and br(t)))(q),z=-40,rate=30,name=f'bolt{i}')
    J=lambda t:sum(spring(t-q,3,4) for q in F)
    fl=[(1.55,-1),(2.4,1),(3.15,-1)]
    def man(t):
        d=1
        for q,v in fl:
            if t>q:d=v
        return dict(sx=d*(1-.05*J(t)),sy=1+.09*J(t),y=-60*abs(J(t)),turn=1.6*sin(t*37)*ss(1.9,3.6,t),show=t<cut)
    s.put('shocked-man',1440,G,1300,(.5,1),f=man,parts=P30(hat=lambda t:14*max(0,J(t)),rarm=lambda t:8*sin(t*21)*ss(1.5,3,t),larm=lambda t:-8*sin(t*23)*ss(1.5,3,t)),z=3,rate=30)
    # (figure, faces, then x y h for each flash)
    AN=[('wolf',1,[(2500,1500,300),(2300,G,900),(2140,G,950),(2060,G+40,1000)],-1),('grizzly-bear',1,[None,(420,G-120,800),(620,G,980),(760,G+20,1060)],1),('crocodile',-1,[None,None,(2350,2140,480),(1700,2170,560)],1),('great-horned-owl',0,[None,None,None,(1330,790,520)],1),('photo-opossum',-1,[None,None,(1010,2090,330),(1080,2130,480)],1),('raccoon',-1,[None,None,None,(2520,2150,640)],1)]
    for n,_,L,d in AN:
        for i,p in enumerate(L):
            if p:s.put(n,p[0],p[1],p[2],(.5,1),flip=d<0,f=(lambda i:lambda t:dict(show=F[i]<=t<F[i]+.5 and br(t)))(i),z=2+(p[1]>2050)*3,rate=30,name=f'{n}-{i}')
    # the photograph on the wall
    def photo(man_,beasts):
        w,h=760,1000;im=bgpic('rail-fence').resize((1360,1020)).crop((300,10,1060,1010)) if 1 else None;im=im.copy()
        def add(n,x,y,hh,fl_=False):
            q=crop(flat(n));q=q.resize((int(q.width*hh/q.height),int(hh)),Image.LANCZOS);q=q.transpose(Image.FLIP_LEFT_RIGHT) if fl_ else q;l=Image.new('RGBA',im.size);l.paste(q,(int(x-q.width/2),int(y-hh)),q);im.alpha_composite(l)
        if beasts:add('grizzly-bear',190,880,400);add('wolf',620,880,400,True)
        if man_:add('shocked-man',385,900,560)
        if beasts:add('crocodile',560,985,230);add('photo-opossum',190,985,210);add('great-horned-owl',345,350,190)
        return im
    PX,PY=1440,900;sw=lambda t:dict(turn=2.5*spring(t-cut,1,1)+3*spring(t-F2[0],1.2,1.5)-4*spring(t-F2[1],1.2,1.2))
    for nm,im,a,c in(('p1',photo(1,1),cut,F2[0]+.3),('p2',photo(1,0),F2[0]+.3,99)):fig(s,nm,im,PX,PY,1330,f=(lambda a,c:lambda t:dict(sw(t),show=a<=t<c))(a,c),z=1,rate=30)
    s.put('picture-frame',PX,PY,1640,'mid',f=lambda t:dict(sw(t),show=t>=cut),z=2,rate=30)
    for n,x,y,h,d in(('grizzly-bear',560,2130,1250,1),('wolf',2330,2130,1250,-1),('crocodile',1560,2190,640,1),('great-horned-owl',1440,350,560,1),('photo-opossum',1050,2170,560,1)):
        s.put(n,x,y,h,(.5,1),flip=d<0,f=lambda t:dict(show=t>=F2[1] and (br(t) or t>7.6),sy=1+.012*sin(t*4)),parts=dict(head=lambda t:4*sin(t*2)),z=5,rate=30,name='in-'+n)
    s.cut([(0,lambda t:(1440,1080+10*J(t),mix(1.0,1.12,t/cut))),(cut,lambda t:(1440,mix(950,1080,ss(6.3,7,t)),mix(1.35,1.0,ss(6.0,6.9,t))))]);s.save()

@shot
def firefly_batter():
    s=Shot('firefly-batter',8.8,.05,(606,120));G=2030;X=2080
    s.bg('night-lake',quiet=False,depth=.2,scale=1.2)
    HT=[1.0,2.0,3.0];big=4.5;pay=6.1;C=(1440,930)
    SW=HT+[big]
    def bat(t):
        a=3*sin(t*3)
        for q in SW:
            r=1-ss(q+.3,q+.6,t);a+=(16*ss(q-.42,q-.14,t)*(1-ss(q-.12,q,t))-46*ss(q-.12,q,t)*r) if q-.45<t<q+.7 else 0
        if big<=t<pay:a+=5*sin(t*75)*math.exp(-3*(t-big))
        return a
    ST=[(420,330),(1120,240),(700,720),(1700,330)]
    def man(t):
        g=dict(turn=bat(t),sx=1,sy=1+.03*sin(t*6))
        if t>5.0 and t<pay:g['turn']=mix(bat(t),9,ss(5,5.4,t))+1.5*sin(t*44);g['sy']=1-.06*ss(5.4,5.9,t)
        if t>pay:
            u=lin(pay,pay+.75,t);e=1-(1-u)**2;g=dict(x=mix(0,ST[3][0]-X,e),y=mix(0,ST[3][1]+110-G,e),s=mix(1,.13,e),turn=-1080*e+8*sin(t*5)*(u>=1))
        return g
    s.put('baseball-batter',X,G,1430,(.5,.97),f=man,parts=dict(head=lambda t:-5+4*sin(t*2)),z=4,rate=30)
    def tw(t,i):return .75+.25*sin(t*9+i*2)+.6*pulse(t,big,3)*0
    im=tn(flat('star-burst'),.75,1)
    for i,q in enumerate(HT):
        def f(t,i=i,q=q):
            if t<q:u=lin(q-1.1,q,t);x=mix(-300,C[0],u);y=C[1]+150*sin(u*9)*(1-u);sc=1
            else:e=1-(1-lin(q,q+.6,t))**2;x=mix(C[0],ST[i][0],e);y=mix(C[1],ST[i][1],e);sc=mix(1,.42,e)
            return x,y,sc
        def glow(t,f=f,i=i,q=q):x,y,sc=f(t);h=q+.6;return dict(x=x,y=y,s=(.62+.16*sin(t*21+i) if t<h else (.75*tw(t,i)+1.0*pulse(t,h,6))),turn=t*(200 if t<h else 25),show=t>q-1.1)
        def bug(t,f=f,q=q):x,y,sc=f(t);return dict(x=x,y=y,s=sc,turn=(90+14*sin(t*13) if t<q else -900*min(.6,t-q)),show=t>q-1.1)
        fig(s,f'glow{i}',im,0,0,480,f=glow,z=1,rate=30);s.put('firefly',0,0,330,'mid',f=bug,z=2,rate=30,name=f'fly{i}')
    fig(s,'glow3',im,ST[3][0],ST[3][1],480,f=lambda t:dict(s=.75*tw(t,3)+1.5*pulse(t,pay+.75,5),turn=t*25,show=t>pay+.75),z=1,rate=30)
    def hor(t):
        x,y=path([(0,-900,900),(3.4,-900,900),(big-.02,C[0]-330,C[1]),(5.2,C[0]-360,C[1]-20),(5.8,C[0]-700,C[1]-120),(pay,C[0]+290,C[1]+60),(6.6,C[0]+60,C[1]),(8.8,C[0]-20,C[1]+20)],t);return dict(x=x+10*sin(t*7),y=y+16*sin(t*9),turn=mix(78,60,ss(5.2,5.8,t))+22*ss(pay-.1,pay,t)*(1-ss(6.2,6.8,t))-50*ss(6.9,7.3,t),show=t>3.3)
    s.put('hornet',0,0,1080,'mid',f=hor,parts=P30(wing_left=lambda t:12*sin(t*55),wing_right=lambda t:-12*sin(t*55),abdomen=lambda t:5*sin(t*8)),z=5,rate=30)
    s.put('star-burst',C[0],C[1],700,'mid',f=lambda t:(lambda q:dict(s=.3+3*(t-q),turn=t*90,show=0<=t-q<.13))(max([-9]+[q for q in SW+[pay] if q<=t])),z=6,rate=30)
    s.put('cattails' if os.path.exists(A+'cattails') else 'sensitive-fern',250,2420,1150,f=lambda t:dict(turn=2*sin(t*1.2)),z=9,depth=1.2)
    s.cam=lambda t:(1440,1080,1.0+.05*ss(big,5.8,t)+.04*spring(t-pay,5,4)+.0*t);s.save()

@shot
def owl_screw():
    s=Shot('owl-screw',8.8,.05,(607,100))
    s.bg('night-stars',quiet=False,depth=.15,scale=1.25)
    im=flat('great-horned-owl');K=2.15;ln=[(0,350),(120,380),(165,408),(250,428),(345,436),(450,428),(545,408),(600,372),(960,330)]
    hd=cutpoly(im,[(0,0),(960,0)]+ln[::-1]);bd=cutpoly(im,[(0,1494),(960,1494)]+ln[::-1]);N=(345,420);NX,NY=1440,1290
    one(s,'body',bd,N,NX,NY,K,z=4,f=lambda t:dict(sy=1+.008*sin(t*2)+.03*spring(t-6.95,3,4),sx=1-.02*spring(t-6.95,3,4)),rate=30)
    s.rig('neck',[('hole',ell(760,150),.03,(0,0),(0,0),0)],z=1,x=NX-380,y=NY-95,rate=30)
    n1,n2,n3=1.7,3.3,6.35;end=7.0
    ph=lambda t:(-.55*ss(.5,.65,t)+1.1*ss(1.0,1.15,t)-.55*ss(1.4,1.5,t)) if t<n1 else (2*pi*3*lin(n1,n2,t)**1.7 if t<n3 else 2*pi*3-2*pi*2.0*lin(n3+.0,end,t))
    lift=lambda t:270*lin(n1,n2,t)**1.7*(1-lin(n3,end,t)**1.0)
    def head(t):
        c=cos(ph(t));c=c if abs(c)>.1 else .1*(1 if c>=0 else -1);op=ss(3.45,3.75,t)*(1-ss(6.05,6.3,t))
        ud=180*(ss(6.05,6.3,t));g=dict(sx=c,y=-lift(t)-330*op-(60*sin(pi*lin(6.05,6.3,t))),x=850*op,turn=64*op-ud,sy=1-.08*spring(t-end,2.4,4))
        g['y']-=ss(6.05,6.3,t)*640
        return g
    one(s,'head',hd,N,NX,NY,K,z=5,f=head,rate=30)
    def bug(t):
        u=ss(3.8,4.2,t)*(1-ss(5.85,6.05,t));d=1
        for q,v in((4.75,-1),(5.35,1)):
            if t>q:d=v
        a=[1]+[cos(pi*lin(q-.07,q+.07,t)) for q in(4.75,5.35)];k=a[1] if t<5.1 else -a[2]
        k=k if abs(k)>.08 else .08;return dict(y=1080*(1-u)+30-30*sin(t*3)*u,sx=k,turn=5*sin(t*4)*u-7*ss(5.45,5.6,t),show=3.7<t<6.1)
    s.put('beetle-lookout',NX+30,NY+260,960,(.68,1),f=bug,parts=dict(head=lambda t:6*sin(t*5)),z=2,rate=30)
    s.cam=lambda t:(1440+120*ss(3.4,3.9,t)*(1-ss(6,6.4,t)),mix(1010,900,ss(2.4,3.6,t))+30*spring(t-end,3,4),mix(1.6,1.1,ss(2.0,3.4,t))+.3*ss(6.9,8.2,t));s.save()
exec(open('s7b.py').read()) if os.path.exists('s7b.py') else None
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

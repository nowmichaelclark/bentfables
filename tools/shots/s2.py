from a import *
from e import wide
W.clear()
r01=lambda k:random.Random(k*7919+13).random()
def ru(k,a,b):return a+(b-a)*r01(k)
def wings(ph=0,a=15,per=.24):
    g=lambda t:a*sin(2*pi*t/per+ph);return dict(f=g,rate=30)
def lw(ph=0,a=15,per=.24):
    l=wings(ph,a,per);m=wings(ph+pi,a,per);return dict(wing_left=l,wing_right=m)
def slab(s,which,top,z,scale=1.3,quiet=False,x=1440,f=None,name=None,depth=1):
    """a background picture used as ground: its top edge at y=top"""
    s.bg(which,quiet,depth,scale);m=s.cast[-1];q=list(m['_']);q[0]=x;q[1]=top+1080*scale;q[4]=f or(lambda t:{});m['_']=tuple(q);m['z']=z
    n=name or which
    while any(c['name']==n for c in s.cast[:-1]):n+='_'
    m['name']=n
@shot
def cat_moons():
    s=Shot('cat-moons',10,.1,(71,72));b=60/72
    s.bg('night-stars',quiet=False,depth=.12,scale=1.2)
    CX,CY,H=1300,1130,1560;w=H*749/754
    ex=[CX+(k-.5)*w for k in(.345,.655)];ey=CY+(.385-.5)*H
    bl=[(3.35,3.55),(7.75,7.92)]
    op=lambda t:1-max(ss(a-.13,a,t)*(1-ss(c,c+.16,t)) for a,c in bl)
    cat=lambda t:3.45<=t<7.83
    lunge=lambda t:ss(6.45,6.62,t)*(1-ss(6.9,7.35,t));duck=lambda t:ss(5.7,6.3,t)*(1-ss(6.42,6.5,t))
    def cf(t):return dict(y=130*duck(t)-330*lunge(t)+10*sin(t*2),s=1+.16*lunge(t)-.03*duck(t),turn=3*sin(t*1.3)-5*lunge(t),show=cat(t))
    s.put('cat-face-black',CX,CY,H,'mid',f=cf,parts=dict(ear_left=lambda t:5*sin(t*9)*(noise(t,3,.6)>.2)-4*duck(t),ear_right=lambda t:5*sin(t*11)*(noise(t,8,.7)>.2)+4*duck(t)),z=-20,rate=30)
    for i in(0,1):
        s.put('photo-moon-full',ex[i],ey,430,'mid',f=(lambda i:lambda t:dict(sy=max(.03,op(t)),sx=1+.05*(1-op(t)),y=10*sin(t*.9+.3),turn=i*70,show=not cat(t)))(i),z=-19,rate=30,name=f'moon{i}')
    def owl(t):
        if t<3.4:u=t/3.4;return dict(x=mix(3300,-500,u),y=760+90*sin(u*7),turn=-4*cos(u*7),s=1)
        u=lin(4.4,6.55,t);return dict(x=mix(3400,1560,u),y=mix(500,700,u)+70*sin(u*9),turn=-5*cos(u*9),s=1.05,show=4.4<=t<6.62)
    s.put('owl-flying',0,0,330,'mid',f=owl,parts=dict(wing=dict(f=lambda t:18*sin(t*8),rate=30),wing_far=dict(f=lambda t:-18*sin(t*8),rate=30),tail=lambda t:9*sin(t*3)),z=2,rate=30)
    for i in range(5):  # what is left of the owl
        leaf(s,LV[(i*5)%14],1500+60*i,800,110,(lambda i:lambda t:(lambda u:dict(x=(i-2)*150*(1-math.exp(-2*u))+80*sin(2.2*u+i),y=-190*sin(min(1,u*2)*pi/2)+230*u,turn=60*sin(2.2*u+i),show=t>=6.62))(max(0,t-6.62)))(i),z=4)
    wide(s,'photo-pine-tops',4300,1690,z=6,depth=1.15)
    s.cam=lambda t:(mix(1300,1440,ss(3.6,5.4,t)),mix(980,1090,ss(3.6,5.4,t)),mix(1.32,1.0,ss(3.6,5.4,t))+.07*lunge(t)+.12*ss(8,10,t));s.save()

@shot
def moth_lamp():
    s=Shot('moth-lamp',10,.12,(18,96));b=60/96
    s.bg('night-lake',quiet=False,depth=.1,scale=1.25)
    MX,MY,H=1440,960,1250;az=6.25
    itch=lambda t:ss(3.4,6,t)*(1-ss(az,az+.05,t))
    def moon(t):
        up=ss(5.5,6.15,t)*(1-ss(az-.05,az+.06,t));k=spring(t-az,1.6,2.2)
        return dict(turn=-3*sin(t*.8)-9*up+3*itch(t)*sin(t*31)*.6+16*k,x=-60*up+150*k,s=1+.07*up+.10*k)
    s.put('moon-face',MX,MY,H,'mid',f=moon,z=0,rate=30)
    K=['deaths-head-moth','carpenter-moth','regal-moth','cabbage-butterfly','sulphur-butterfly','underwing-moth']
    n=22
    for i in range(n):
        t0=.4+i*.2;a=i*2.4;R0=1.0*(i/n)**.5*500;tx,ty=MX+R0*cos(a),MY+R0*sin(a);k=K[i%6];h=ru(i,190,290)
        sx,sy=MX+2000*cos(a+.6),MY+1500*sin(a+.6);da=a+ru(i+50,-.3,.3)
        if i==n-1:t0=8.0;tx,ty=MX+.24*H,MY+.03*H;k='deaths-head-moth';h=210;sx,sy=3300,500
        def f(t,t0=t0,tx=tx,ty=ty,sx=sx,sy=sy,i=i,da=da,a=a):
            u=lin(t0,t0+1.4,t);e=1-(1-u)**2;m=moon(t)
            x=mix(sx,tx,e)+170*sin(6*u+i)*(1-u);y=mix(sy,ty,e)+170*cos(5*u+i)*(1-u)
            if u>=1:x+=m['x']+itch(t)*6*sin(t*31+i);y+=3*sin(t*5+i)
            g=dict(x=x,y=y,turn=math.degrees(a)*1.0+40*(1-u)*sin(7*u)+8*sin(t*2+i),show=t>=t0)
            if i<n-1 and t>az:
                q=t-az;g['x']+=2300*q*cos(da)+900*q*q*cos(da);g['y']+=1700*q*sin(da)+500*q*q;g['turn']+=ru(i,-500,500)*q;g['s']=1+1.7*q;g['show']=q<1.7
            return g
        P=dict(wing_left=dict(f=(lambda t0,i:lambda t:15*sin(t*(26 if t<t0+1.4 or az<t<az+2 else 3)+i))(t0,i),rate=30),wing_right=dict(f=(lambda t0,i:lambda t:-15*sin(t*(26 if t<t0+1.4 or az<t<az+2 else 3)+i))(t0,i),rate=30))
        if k in('regal-moth',):P=dict(wing=P['wing_left'],wing_far=P['wing_right'])
        if k=='underwing-moth':P={}
        s.put(k,0,0,h,'mid',f=f,parts=P,z=2+i%4,rate=30,name=f'm{i}')
    s.put('photo-smoke-low',MX+.42*H,MY+.16*H,260,(0,.5),f=lambda t:(lambda u:dict(x=700*u,y=60*u,sx=.2+2*u,sy=.4+1.1*u,show=0<=t-az<.55))(max(0,t-az)),z=9,rate=30)
    wide(s,'photo-pine-tops',4000,1640,z=12,depth=1.2)
    s.cam=lambda t:(1440+18*spring(t-az,6,3),1080,mix(.98,1.16,ss(1,6,t))-.2*ss(az,az+.35,t)+.24*ss(8,9.6,t));s.save()

@shot
def snail_fast():
    s=Shot('snail-fast',9.5,.85,(27,152));V=2700;stop=7.0
    def D(t):return V*t if t<stop else V*stop+V*.28*(1-math.exp(-(t-stop)/.28))
    w=2880*1.25;n=9
    for i in range(n):
        s.bg('corn-field',False,1,1.25);m=s.cast[-1];q=list(m['_']);q[0]=1440+i*(w-4);q[1]=980;q[6]=bool(i%2);q[4]=lambda t:dict(x=-D(t));q[8]=30;m['_']=tuple(q);m['z']=-50;m['name']=f'background{i or ""}'
    X,G=1420,2010;HW=640
    br=lambda t:ss(stop,stop+.18,t)*(1-ss(stop+.75,stop+1.0,t))
    car=lambda t:dict(y=7*sin(t*37)*(1-ss(stop,stop+.4,t))-0,turn=3.2*br(t)+.35*sin(t*21)*(1-ss(stop,stop+.4,t))-2*spring(t-stop-.95,2,4))
    wh=dict(f=lambda t:(D(t)/62*57.3+180)%360-180,rate=30)
    s.put('station-wagon',X,G,HW,(.5,1),f=car,parts=dict(wheel_a=wh,wheel_b=wh),z=2,rate=30)
    roof=G-HW+8
    def sn(t):
        c=car(t);x=-200+30*t;y=c['y'];tu=-7+2.5*sin(t*13);st=1.06+.02*sin(t*17)
        if t>stop+.06:
            u=t-stop-.06;x+=1500*u+0;y+=-1050*u+1500*u*u if u<.9 else 0;tu=-7+230*u;st=1
            if u>1.15:return dict(x=1500-95*(u-1.15),y=G-roof+70,turn=0,sx=-1.0-.03*sin(u*8),show=True)
            return dict(x=x,y=y,turn=tu,sx=1,sy=1,show=True)
        return dict(x=x,y=y,turn=tu*.6,sx=st,sy=1/st)
    s.put('snail',X,roof,400,(.45,.97),f=sn,parts=dict(head=lambda t:-6+4*sin(t*15)),z=4,rate=30)
    for i in range(34):
        t0=ru(i,-.3,stop-.2);y=ru(i+99,500,1950);sp=ru(i+7,3400,5200)
        leaf(s,LV[i%14],3300,y,ru(i+3,90,230),(lambda t0,sp,i:lambda t:(lambda u:dict(x=-sp*u,y=90*sin(9*u+i),turn=700*u+i*50,show=0<=t-t0<1.4))(max(0,t-t0)))(t0,sp,i),z=8 if i%3 else 1)
    s.put('photo-smoke-low',X-820,G+30,200,(.9,1),f=lambda t:(lambda u:dict(x=-160*u,sx=.4+u,sy=.6+.9*u-.6*ss(.7,1.2,u),show=0<=t-stop<1.2))(max(0,t-stop)),z=5,rate=30)
    z0=2.7
    def cam(t):
        k=ss(3.9,5.0,t);j=9*sin(t*41)*(1-ss(stop,stop+.2,t))
        return (mix(X-160+30*t,1440,k),mix(roof-385,1080,k)+j/mix(z0,1,k),mix(z0,1.0,k))
    s.cam=cam;s.save()

@shot
def leaf_shark():
    s=Shot('leaf-shark',10,.85,(44,100));b=.6
    s.bg('trail-leaves',quiet=True,depth=.4,scale=1.15)
    L=1640;bite=5.0
    slab(s,'leaves-ground',L,6,scale=1.3)
    # the shark: x of the fin; it faces and swims left
    def shx(t):return path([(0,3900),(1.0,3500),(3.0,2050),(3.9,2350),(4.45,2350),(5.0,1050),(5.7,-200),(7.0,-1500),(7.01,4300),(7.3,4000),(10,300)],t)[0]
    def sh(t):
        x=shx(t);y=L+150;tu=2*sin(t*3)
        if 4.45<t<5.75:
            u=(t-4.45)/1.3;y=L+150-1000*4*u*(1-u)*.62;tu=mix(38,-42,u)
        elif 3.9<t<=4.45:y+=260*ss(3.9,4.4,t)*(1-ss(4.4,4.45,t))
        elif t>7:y=L+130+16*sin(t*4)
        return dict(x=x,y=y,turn=tu)
    s.put('shark',0,0,620,(.45,.5),f=sh,parts=dict(tail=dict(f=lambda t:22*sin(t*9),rate=30),fin=lambda t:8*sin(t*5)),z=4,rate=30)
    def sq(t):
        if t<5.0:
            up=ss(3.0,3.2,t);n_=6*sin(t*17)*(t<2.6 or 3.9<t<4.4)
            return dict(x=900,y=L+45-n_*.8,turn=-3+n_*.4-6*up,sy=1+.06*up,show=t<bite)
        g=sh(t);a=math.radians(g['turn']);return dict(x=g['x']+90,y=g['y']-255+5*sin(t*13),turn=-6+4*sin(t*4),sx=-1,sy=1,show=t>7.02)
    s.put('squirrel',0,0,470,(.62,1),f=sq,parts=dict(tail=lambda t:14*sin(t*3)+8*ss(3,3.2,t),tail_tip=lambda t:12*sin(t*3-1),head=lambda t:5*sin(t*17)*(t<2.6)-9*ss(3,3.2,t),front_leg=lambda t:-8+8*sin(t*17)*(t<2.6)),z=5,rate=30)
    s.put('acorn',1330,L+30,150,(.5,1),f=lambda t:dict(turn=20+4*sin(t*17)*(t<2.6),y=-900*sin(pi*lin(5.0,6.3,t)) if 5<t<6.3 else 0,x=-500*lin(5.0,6.3,t) if t>5 else 0),z=5)
    # leaves lie on the edge and jump when it goes by
    for i in range(34):
        x=-150+i*96;y=L+ru(i,-15,70)
        def f(t,x=x,i=i):
            d=(x-shx(t))/260;k=math.exp(-d*d)*(0 if 4.5<t<5.6 else 1);j=0;q=0
            for te,xe in((4.5,2250),(5.7,-100)):
                u=t-te
                if u>0:a=ru(i+int(te*10),.6,1.3)*math.exp(-((x-xe)/900)**2);T=.95*a+.01;j+=900*a*4*(u/T)*(1-u/T)/4*1.6 if u<T else 0;q+=300*u if u<T else 0
            return dict(y=-110*k-j,turn=i*47+30*k+q)
        leaf(s,LV[(i*5)%14],x,y,ru(i+40,190,290),f,z=7)
    s.put('fern-tall',2700,2400,1250,f=lambda t:dict(turn=2*sin(t*1.1)),z=9,depth=1.3);s.put('fern',90,2380,1000,f=lambda t:dict(turn=2*sin(t*1.3+1)),z=9,depth=1.3)
    s.cam=lambda t:(mix(1200,1440,ss(1.0,3,t))-120*ss(7,9,t),mix(1230,1090,ss(1,3.2,t))+120*ss(6.6,8,t),mix(1.4,1.02,ss(.8,3,t))+.2*ss(6.6,8.6,t));s.save()

@shot
def snake_strike():
    s=Shot('snake-strike',9.5,.84,(39,90))
    s.bg('rail-fence',quiet=True,depth=.35,scale=1.2);G=1960
    slab(s,'pebbles',1660,-6,scale=1.25,quiet=False)
    s.put('photo-stone-wall',1440,1700,620,(.5,1),z=-4,depth=.9)
    seen=5.0;off=5.75
    q=lambda t:ss(3.3,4.1,t)*(1-ss(seen,seen+.6,t))
    calm=lambda t:1-ss(seen-.1,seen,t)
    def sn(t):
        g=dict(sx=1-.04*q(t)+.02*sin(t*2)*calm(t),sy=1+.07*q(t)+.02*sin(t*2)*calm(t)-.24*ss(seen+.1,seen+.6,t),turn=6*q(t),x=80*q(t))
        if t>off:u=t-off;g['x']+=250*u+4200*u*u;g['sx']=-1.12;g['turn']=3*sin(u*30);g['show']=u<1.2
        return g
    s.put('rattlesnake',2080,G,1330,(.45,1),flip=True,f=sn,parts=dict(rattle=dict(f=lambda t:10*sin(t*82)*(ss(.7,1,t)*calm(t)),rate=30),neck=lambda t:-6*q(t)+3*sin(t*1.7)*calm(t),head=lambda t:5*sin(t*2.3)*calm(t)-10*q(t)),z=2,rate=30)
    def mo(t):
        x=mix(-500,820,1-(1-lin(0,1.5,t))**2);y=-9*abs(sin(t*17))*(t<1.3);tu=0
        up=ss(2.2,2.5,t)*(1-ss(6.4,6.6,t));tu=-16*up
        for a in(6.9,7.25):y-=120*4*lin(a,a+.3,t)*(1-lin(a,a+.3,t))
        d=1
        if t>8.0:
            d=-1;u=max(0,t-8.25);y-=330*4*lin(8.0,8.25,t)*(1-lin(8.0,8.25,t));x-=5200*u*u+300*u;tu=0
        return dict(x=x,y=y,turn=tu,sx=d,sy=1+.05*sin(t*11)*(1-up)+.08*up)
    s.put('mouse',0,G+20,430,(.6,1),f=mo,parts=dict(tail=lambda t:12*sin(t*4),head=lambda t:4*sin(t*9)),z=4,rate=30)
    def cat(t):
        up=ss(4.2,5.6,t);return dict(show=up>0,y=1500*(1-up)-110*up+14*sin(t*1.6),turn=-4*ss(7.6,7.8,t)+2*sin(t),sx=1,s=1+.04*ss(7.6,7.8,t))
    s.put('cat-face-tabby',900,1080,1350,'mid',f=cat,parts=dict(ear_left=lambda t:5*sin(t*10)*(noise(t,2,.5)>.1),ear_right=lambda t:5*sin(t*12)*(noise(t,5,.5)>.1)),z=-5,rate=30)
    s.put('photo-smoke-low',2500,G+20,230,(.5,1),f=lambda t:(lambda u:dict(x=300*u,sx=.4+u,sy=.5+.8*u-.9*ss(.6,1.1,u),show=0<=t-off<1.05))(max(0,t-off)),z=5,rate=30)
    s.put('pampas-grass',2830,2420,1050,f=lambda t:dict(turn=2*sin(t*1.2)+7*spring(t-off-.3,1.4,1.6)),z=8,depth=1.25)
    s.cam=lambda t:(mix(1640,1440,ss(4.0,5.2,t))-120*ss(7,7.7,t),mix(1330,1080,ss(4.0,5.2,t))+60*ss(7,7.7,t),mix(1.32,1,ss(4.0,5.2,t))+.12*ss(7,7.7,t));s.save()

@shot
def frog_tongue():
    s=Shot('frog-tongue',9,.8,(23,120));b=.5
    s.bg('lily-pads',quiet=True,depth=.7,scale=1.2)
    miss,hit,go=2.5,4.5,6.0
    def fly(t):
        p=path([(0,-350,400),(1.1,800,620),(1.9,560,980),(2.45,620,900),(2.75,760,430),(3.6,430,600),(4.4,520,930)],t)
        if t>hit:
            k=ss(hit+.3,go,t);p=[520-330*k+18*sin(t*40),930-240*k+14*sin(t*33)]
            if t>go:u=t-go;p[0]-=700*u+2300*u*u;p[1]-=250*u+300*u*u
        else:p=[p[0]+12*sin(t*9),p[1]+16*sin(t*7)]
        return p
    P={f'wing_{i}':dict(f=(lambda i:lambda t:6*(-1)**i*sin(t*70+i))(i),rate=30) for i in(1,2,3,4)}
    s.put('dragonfly-large',0,0,520,'mid',flip=True,f=lambda t:dict(x=fly(t)[0],y=fly(t)[1],turn=-8+5*sin(t*5)-14*ss(hit+.3,go,t),show=t<go+1.1),parts=P,z=6,rate=30)
    pull=lambda t:ss(hit+.35,go,t)*(t<go)
    def fr(t):
        g=dict(sx=1+.012*sin(t*8)*(t<hit),sy=1+.02*sin(t*8)*(t<hit),turn=0,x=0,y=0)
        for a in(miss,hit):
            c=ss(a-.4,a-.1,t)*(1-ss(a-.1,a,t));g['sy']-=.07*c;g['sx']+=.04*c;g['turn']+=3*c-4*sin(pi*lin(a-.05,a+.35,t))
        p=pull(t);g['sx']+=.26*p;g['sy']-=.12*p;g['turn']+=-4*p+1.6*p*sin(t*45)
        if t>=go:u=t-go;g.update(x=-450*u-2500*u*u,y=-650*u+180*u*u,turn=-14-70*u,sx=1.18-.1*u,sy=.92,show=u<1.25)
        return g
    FX,FY,FH=2010,1960,1280;fw=FH*1060/1008
    s.put('frog',FX,FY,FH,(.6,1),f=fr,parts=dict(front_leg=lambda t:-6*pull(t)+(8*sin(t*30) if t>go else 0),hind_leg=lambda t:4*sin(t*2)),z=3,rate=30)
    def mouth(t):
        g=fr(t);vx,vy=(.03-.6)*fw*g['sx'],(.235-1)*FH*g['sy'];a=math.radians(g['turn']);return FX+g['x']+vx*cos(a)-vy*sin(a),FY+g['y']+vx*sin(a)+vy*cos(a)
    def tongue(t):
        mx,my=mouth(t);on=False;tx,ty=mx-10,my
        if miss<=t<miss+.32:k=sin(pi*(t-miss)/.32)**.7;tx,ty=mix(mx,620,k),mix(my,900,k);on=True
        elif t>=hit:
            k=ss(hit,hit+.1,t);p=fly(t);tx,ty=mix(mx,p[0]+90,k),mix(my,p[1]+40,k);on=t<go+1.2
        L=math.hypot(tx-mx,ty-my);return dict(x=mx+45,y=my,sx=max(.02,(L+45)/955),sy=.75-.2*pull(t),turn=math.degrees(math.atan2(my-ty,mx-tx)),show=on)
    s.put('earthworm',0,0,232,(1,.5),f=tongue,z=5,rate=30)
    s.put('water-ripple',1960,1930,330,'mid',f=lambda t:dict(s=1.25+.05*sin(t*3)+.5*spring(t-go,.7,1.2)),z=0,rate=30)
    s.put('water-lily',560,2350,800,(.5,1),f=lambda t:dict(turn=2*sin(t*1.5)+9*spring(t-7.5,1.1,1.2),y=12*sin(t*2)),z=4,rate=30)
    s.put('splash-crown',420,1900,800,(.5,1),f=lambda t:(lambda u:dict(sy=max(.03,1.25*sin(pi*min(1,u/.9))**.6),sx=.7+.6*u,show=0<=t-7.45<.9))(max(0,t-7.45)),z=3,rate=30)
    s.put('sedges',2720,2500,1900,f=lambda t:dict(turn=2*sin(t*1.1)+10*spring(t-go,.9,1.3)),z=9,depth=1.2);s.put('sedges',2480,2560,1500,f=lambda t:dict(turn=-3+2*sin(t*1.3)+8*spring(t-go-.05,1,1.3)),z=9,depth=1.2,flip=True)
    s.cam=lambda t:(1440-60*pull(t),1130-50*ss(7,8,t),1.06+.03*pull(t));s.save()
@shot
def glider_night():
    s=Shot('glider-night',10,.1,(33,84));V=520;land=5.0
    s.bg('night-stars',quiet=False,depth=0,scale=1.2)
    D=lambda t:V*min(t,land)+0*t
    for k,(y,w,z,sp) in enumerate(((1690,3900,8,2.0),)):
        n=3
        for i in range(n+1):
            b=mask('photo-pine-tops');s.put('photo-pine-tops',1440-i*(w-30)*1.0,y,w*(b[3]-b[1])/(b[2]-b[0]),'top',flip=bool(i%2),f=(lambda sp:lambda t:dict(x=D(t)*sp))(sp),z=z,depth=.0)
    MX,MY=900,900
    dip=lambda t:(24*ss(land,land+.22,t)+13*spring(t-land-.2,.8,.9))*(1-ss(8.3,8.5,t))-9*spring(t-8.45,1.3,1.4)
    mx=lambda t:mix(-1500,0,ss(1.6,land,t))
    s.put('moon-face-crescent',MX,MY,1150,(.55,.5),flip=True,f=lambda t:dict(x=mx(t),turn=-dip(t),y=70*ss(land,land+.2,t)*(1-ss(8.3,8.5,t))+10*sin(t)),z=-15,rate=30)
    def hook(t):  # the lower tip of the moon, where it hangs on
        a=math.radians(-dip(t));vx,vy=470,455;return MX+mx(t)+vx*cos(a)-vy*sin(a),MY+70*ss(land,land+.2,t)*(1-ss(8.3,8.5,t))+vx*sin(a)+vy*cos(a)
    def sq(t):
        if t<land:
            x,y=path([(0,3400,300),(1.4,2100,620),(2.8,1900,980),(3.9,1850,820),(land,1500,1170)],t);u=ss(land-.5,land,t);return dict(x=x+30*sin(t*3),y=y+22*sin(t*4.3),turn=-6+7*sin(t*2.1)+22*u,sx=1+.03*sin(t*23),sy=1-.10*u)
        x,y=hook(t);g=dict(x=x+120,y=y-95,turn=16+5*spring(t-land,1.3,1.4)-dip(t)*.6,sy=1+.13*spring(t-land,2,3))
        if t>8.42:u=t-8.42;g=dict(x=x+120+1900*u,y=y-95-1500*u+750*u*u,turn=20-300*u,show=u<1.4)
        return g
    s.put('flying-squirrel',0,0,480,'mid',f=sq,parts={'tail':lambda t:12*sin(t*4),'tail_tip':lambda t:22*sin(t*4-1),'front_leg':lambda t:7*sin(t*5),'hind_leg':lambda t:12*sin(t*5+1),'head':lambda t:4+6*sin(t*2)},z=2,rate=30)
    for i in range(6):
        leaf(s,LV[(i*5)%14],2700-i*140,500+ru(i,0,700),120,(lambda i:lambda t:dict(x=D(t)*.9-1700+260*ru(i,0,3)+40*sin(t*2+i),y=130*t+60*sin(t*1.7+i),turn=60*sin(t*2+i)))(i),z=3)
    s.cam=lambda t:(1440,mix(1120,1060,ss(3,5,t))+26*spring(t-land,2,3),mix(1.12,1.0,ss(2.5,4.6,t))+.12*ss(5.6,8,t)*(1-ss(8.3,8.7,t)));s.save()

@shot
def caterpillar_munch():
    s=Shot('caterpillar-munch',10,.84,(70,92));b=60/92
    s.bg('moss',quiet=True,depth=.4,scale=1.2)
    pop=7.3;bt=[1.0+i*.62 for i in range(9)]
    fat=lambda t:sum(ss(q+.12,q+.4,t)+.35*spring(t-q-.12,2.4,3.5) for q in bt)/9
    CX,CY=1330,1770
    def ca(t):
        f=fat(t);w=ss(6.4,pop,t);return dict(sx=1+.06*f+.02*sin(t*5)-.05*w+.03*w*sin(t*50),sy=1+2.1*f+.4*w+.05*w*sin(t*43),turn=1.4*sin(t*2)+2*w*sin(t*47),show=t<pop)
    s.put('caterpillar',CX,CY,520,(.5,1),f=ca,parts=dict(head=dict(f=lambda t:sum(-7*sin(pi*lin(q-.16,q+.2,t)) for q in bt)+2*sin(t*6),rate=30),tail=lambda t:7*sin(t*3)),z=4,rate=30)
    hw=520*919/296/2
    for i,q in enumerate(bt):
        def f(t,q=q,i=i):
            fr=ss(q-.62,q-.12,t);u=ss(q-.1,q+.16,t);tx,ty=CX+hw*.93,CY-260-800*fat(t)
            x=mix(3300,tx+190,fr);x=mix(x,tx-150,u);y=mix(CY-150-60*(i%3),ty+80,fr);return dict(x=x,y=y,turn=i*50+150*(1-fr)+20*sin(t*20)*(fr>=1),s=mix(1,.35,u),show=q-.62<t<q+.17)
        leaf(s,LV[(i*3)%14],0,0,520,f,z=3)
    K=['cabbage-butterfly','regal-moth','sulphur-butterfly','carpenter-moth','butterfly']
    for i in range(16):
        a=2*pi*i/16+ru(i,-.15,.15);k=K[i%5];v=ru(i+9,500,900);h=ru(i+20,210,420)
        def f(t,a=a,v=v,i=i):
            u=max(0,t-pop);d=v*1.9*(1-math.exp(-1.3*u));return dict(x=CX+(d+ru(i+70,60,620))*cos(a)*1.2+60*sin(u*3+i),y=CY-620+(d+ru(i+71,40,420))*sin(a)*.9-190*u*u*.6+40*sin(u*4+i),turn=20*sin(u*3+i),s=.6+.7*ss(0,.25,u),show=t>=pop)
        w=lambda sg,i=i:dict(f=lambda t:sg*15*sin(t*19+i),rate=30);P=dict(wing=w(1),wing_far=w(-1)) if k=='regal-moth' else dict(wing_left=w(1),wing_right=w(-1))
        s.put(k,0,0,h,'mid',f=f,parts=P,z=6+i%3,rate=30,name=f'fly{i}')
    slab(s,'boards-slant',1700,1,scale=1.25)
    fl=lambda t:(lambda u:dict(x=170*sin(u*2.6)*(u<2),y=min(1935,985*u),turn=(26*sin(u*2.6+1.2) if u<1.96 else 4+3*sin(t*5)),show=u>0))(t-pop-.35)
    leaf(s,LV[4],1500,-150,560,lambda t:dict(fl(t),turn=fl(t)['turn']+82),z=9)
    s.put('caterpillar',1500,-190,120,'mid',f=fl,parts=dict(head=lambda t:7*sin(t*14)),z=10,rate=30,name='small')
    s.cam=lambda t:(mix(1600,1440,ss(1,6,t)),mix(1330,1130,ss(2,7,t)),mix(1.35,1.0,ss(2,7,t))+.04*spring(t-pop,4,4));s.save()

@shot
def woodpecker_peck():
    s=Shot('woodpecker-peck',10,.85,(51,100));b=.6
    s.bg('trail-leaves',quiet=True,depth=.4,scale=1.2)
    runs=[(.8,3),(2.2,3),(3.6,4),(5.4,7)];hits=[a+.12*k for a,n in runs for k in range(n)]
    pk=lambda t:max([0]+[1-abs(t-h)/.055 for h in hits if abs(t-h)<.055])
    after=lambda t:sum(spring(t-(a+.12*(n-1)),3,4) for a,n in runs)
    crash=6.95;fall=8.35
    s.put('birch-tree',1800,1800,2350,(.5,1),f=lambda t:dict(turn=(1.6*spring(t-hits[0],0,0)*0+.9*pk(t)-1.2*after(t)) if t<fall else 82*min(1,(t-fall)/.75)**2.4-5*abs(spring(t-fall-.75,2,4)),show=True),z=1,rate=30)
    def wp(t):
        g=dict(x=-26*(1-pk(t)),turn=-5+13*pk(t),y=0)
        lk=ss(6.2,6.4,t);g['turn']-=9*lk*(t<crash)
        if t>crash:u=t-crash;g=dict(x=-500*u*0,y=0,sy=.16+.84*ss(1.5,1.75,u)*1.0+.12*spring(u-1.7,2.5,4),sx=1.5-.5*ss(1.5,1.75,u),turn=0)
        return g
    s.put('woodpecker',1455,1790,1020,(.4,1),flip=True,f=wp,parts=dict(head=dict(f=lambda t:7*pk(t)-4,rate=30),tail=lambda t:6*pk(t)),z=5,rate=30)
    # bits of bark, then heavier and heavier things fall from the tree
    for i,(n,h,t0,x) in enumerate((('acorn',190,1.35,1010),('pine-cone',400,2.75,640),('bird-nest',560,4.15,2330))):
        def f(t,t0=t0,i=i):
            u=t-t0;T=.75;y=-300+(1770+300)*min(1,(u/T))**2 if u>0 else -400
            if u>T:v=u-T;y=1770-(260-70*i)*abs(sin(v*6.5))*math.exp(-3*v)
            return dict(y=y,turn=(1 if i%2 else -1)*(140*min(u,T)+60*min(1,max(0,u-T)*2)) if i<2 else 6*sin(u*5),show=u>0)
        s.put(n,x,0,h,(.5,1) if i==2 else 'mid',f=f,z=4+i%2,rate=30)
        if i<2:s.cast[-1]['_']=tuple([s.cast[-1]['_'][0],-h*.45,*s.cast[-1]['_'][2:]])
    def cub(t):
        u=t-crash+.62;T=.62;y=-900+2670*min(1,u/T)**2-140*(u<T)
        if u>T:v=u-T;y=1770-250+250*ss(1.45,1.7,v)*0-20*sin(t*3)
        q=1 if u>T else 0
        return dict(y=y+(250-250*ss(0,.05,u-T))*q*0,x=0,sx=1+.22*spring(u-T,2,3),sy=1-.22*spring(u-T,2,3),turn=6*sin(t*2.2)*(u>T),show=u>0)
    s.put('bear-cub-standing',1330,0,1180,(.5,1),f=cub,parts=dict(arm=lambda t:20*sin(t*7),head=lambda t:6*sin(t*2)),z=6,rate=30)
    for i in range(12):
        leaf(s,LV[(i*5)%14],1440+ru(i,-900,900),-200,ru(i+5,130,210),(lambda i:lambda t:(lambda u:dict(x=110*sin(u*2.5+i),y=560*u,turn=70*sin(u*2.5+i),show=0<u<4.5))(t-(1.0+.42*i)))(i),z=8 if i%2 else 2)
    slab(s,'leaves-ground',1740,3,scale=1.25)
    s.put('fern',120,2380,1000,f=lambda t:dict(turn=2*sin(t*1.2)+5*after(t)),z=9,depth=1.2)
    s.cam=lambda t:(1440+9*pk(t),1080+34*spring(t-crash,3,3.5),mix(1.12,1.0,ss(4.6,6.6,t))+0*t);s.save()

@shot
def ant_haul():
    s=Shot('ant-haul',10,.8,(3,112));b=60/112
    s.bg('leaves-ground',quiet=False,depth=1,scale=1.3)
    go=6.4
    mv=lambda t:(lambda u:1500*u*u*(u<.6)+(540+1750*(u-.6))*(u>=.6))(max(0,t-go))+6*sin(t*40)*(5.9<t<go)
    s.bg('cloth-check',True,1,.94);m=s.cast[-1];q=list(m['_']);q[4]=lambda t:dict(x=mv(t),turn=.6*sin(t*20)*(t>go));q[8]=30;m['_']=tuple(q);m['z']=-30;m['name']='cloth'
    I=[('watermelon',640,1180,820,-12,0,0),('skillet',400,1950,560,20,0,0),('apple',300,820,1450,-10,0,0),('teapot',520,2030,1480,8,0,0),('acorn',0,0,0,0,0,0)][:4]
    st=[3.3,1.5,4.2,2.4]
    legs=lambda t:0
    for j,(n,h,x,y,a,_,_) in enumerate(I):
        t0=st[j]
        def off(t,t0=t0,j=j):
            u=max(0,t-t0);d=0
            if j in(0,2):d=u*330+40*sin(u*3);return d*0+(620*u if u<0 else 560*u*(u<9))
            return 560*u
        def f(t,off=off,a=a,t0=t0):return dict(x=off(t),y=9*sin(t*21)*(t>t0-.5),turn=a+3.5*sin(t*13)*(t>t0-.5),s=1+.03*(t>t0-.4))
        m_=mask(n);w=h*(m_[2]-m_[0])/(m_[3]-m_[1])
        s.put(n,x,y,h,'mid',f=f,z=4,rate=30)
        k=(6,4,3,5)[j]
        for i in range(k):
            fx=(i+.5)/k-.5;ax,ay=x+fx*w*.95,y+(h*.47 if i%2 else -h*.47)
            def g(t,ax=ax,ay=ay,i=i,j=j,off=off,t0=t0):
                arr=t0-.75+.06*i;u=1-(1-lin(arr-1.4,arr,t))**1.5;sx_=ax-1900
                return dict(x=mix(sx_,ax,u)+off(t)+9*sin(t*27+i),y=mix(ay+(500 if i%2 else -500)*0,ay,u)+8*sin(t*31+2*i),turn=90+9*sin(t*23+i),show=t>arr-1.4)
            s.put('ant',0,0,430,'mid',f=g,parts=dict(head=(lambda i:lambda t:7*sin(t*19+i))(i)),z=3 if i%2 else 5,rate=30,name=f'ant{j}{i}')
    for i in range(14):  # and at last the cloth too
        y=170+(i%7)*300;x=(2790 if i<7 else 150)
        def g(t,x=x,y=y,i=i):
            arr=5.2+.04*(i%7);u=lin(arr-1.5,arr,t);return dict(x=mix(-300,x,u)+mv(t)+8*sin(t*27+i),y=y+9*sin(t*33+i),turn=90+8*sin(t*25+i),show=t>arr-1.5)
        s.put('ant',0,0,430,'mid',f=g,parts=dict(head=(lambda i:lambda t:7*sin(t*19+i))(i)),z=6,rate=30,name=f'antc{i}')
    s.put('ant',0,0,430,'mid',f=lambda t:(lambda u:dict(x=-200+1700*min(u,.9)+3600*max(0,u-2.0),y=1130+8*sin(t*31)*(u<.9 or u>2),turn=90+(38*sin((u-.9)*5.7) if .9<u<2.0 else 8*sin(t*25)),show=u>0))(t-7.4),z=6,rate=30,name='late')
    s.cam=lambda t:(mix(1250,1440,ss(1,4.5,t)),mix(980,1080,ss(1,4.5,t)),mix(1.35,1.0,ss(1,4.8,t))+.75*ss(8.0,8.7,t)*(1-ss(9.3,9.6,t)));s.save()

@shot
def waggle_dance():
    s=Shot('waggle-dance',10,.3,(72,120));b=.5
    cut=6.5
    # the comb: engraved cells, tiled
    HH=2650;bw=mask('honeycomb');ww=HH*(bw[2]-bw[0])/(bw[3]-bw[1])
    for i in range(2):
        for j in range(1):s.put('honeycomb',1440+(i-.5)*ww*.955,1190,HH,'mid',z=-50+j,f=lambda t:dict(show=t<cut),name=f'comb{i}{j}')
    def dance(t,k=0):
        u=(t/(b*8)+k)%1  # up the middle with a waggle, then round to the left or to the right
        U=t/(b*8)+k;sd=1 if int(U)%2 else -1
        if u<.45:v=u/.45;return 0,330-660*v,0,1
        v=(u-.45)/.55;a=pi*v;return sd*330*sin(a),-330+660*(1-cos(a))/2,sd*(180*v),0
    def bee(cx,cy,h,k,sc,t1):
        def f(t):
            x,y,a,w=dance(t,k);e=ss(t1,t1+.5,t);u=max(0,t-5.4)
            g=dict(x=cx+sc*x*e+34*sc*w*sin(t*44)*e,y=cy+sc*y*e,turn=(a if a<=180 else a)+13*w*sin(t*44)*e,show=t<cut)
            if u>0:g['s']=1+2.4*u*u;g['x']+=(cx-1440)*1.8*u*u;g['y']+=(cy-1080)*1.8*u*u-300*u*u
            return g
        P=dict(abdomen=lambda t:8*sin(t*44) if dance(t,k)[3] else 0,wing_left=dict(f=lambda t:15*sin(t*50)*(dance(t,k)[3] or t>5.4),rate=30),wing_right=dict(f=lambda t:-15*sin(t*50)*(dance(t,k)[3] or t>5.4),rate=30))
        s.put('honeybee',0,0,h,'mid',f=f,parts=P,z=5,rate=30)
    bee(1440,1080,760,0,1,0)
    for i in range(8):
        a=2*pi*i/8+pi/8;bee(1440+1130*cos(a),1080+800*sin(a),430,-1/16,.34,2.0+.25*i)
    # where the dance points
    s.bg('field-clouds',True,.3,1.15);m=s.cast[-1];q=list(m['_']);q[4]=lambda t:dict(show=t>=cut);m['_']=tuple(q);m['z']=-60
    bend=lambda t:sum(3.2*ss(q,q+.15,t)+2.5*spring(t-q,1.6,2.5) for q in LAND)
    LAND=[7.3+.16*i for i in range(9)]
    s.put('sunflower',1440,2330,1950,(.5,1),f=lambda t:dict(turn=.55*bend(t)+1.2*sin(t*1.4),sy=1-.004*bend(t),show=t>=cut),parts=dict(flower=lambda t:clamp(bend(t)*.4,-5,5),bud=lambda t:5*sin(t*2)),z=2,rate=30)
    for i,q in enumerate(LAND):
        a=2.4*i;r=36*i**.5*2.0
        def f(t,q=q,a=a,r=r,i=i):
            g=math.radians(.55*bend(t)+1.2*sin(t*1.4));vx,vy=290+r*cos(a),-1420+r*sin(a);X,Y=1440+vx*cos(g)-vy*sin(g),2330+vx*sin(g)+vy*cos(g);u=ss(q-.75,q,t)
            return dict(x=mix(X+(1700 if i%2 else -1900),X,u)+60*sin(t*9+i)*(1-u),y=mix(Y-900+150*(i%4),Y,u)+60*sin(t*7+i)*(1-u),turn=(i*47+20*sin(t*6))if u>=1 else (60 if i%2==0 else -60),show=t>=max(cut,q-.75))
        s.put('honeybee',0,0,250,'mid',f=f,parts=lw(i,15,.11),z=5,rate=30,name=f'land{i}')
    s.cut([(0,lambda t:(1440,1080,mix(1.45,1.0,ss(.6,3.2,t)))),(cut,lambda t:(mix(1440,1500,ss(cut,10,t)),1080,mix(1.0,1.1,ss(cut,10,t))))]);s.save()

@shot
def hummingbird_flower():
    s=Shot('hummingbird-flower',10,.88,(16,108))
    s.bg('sky-cloud',quiet=True,depth=.2,scale=1.3)
    toot=5.0
    F=(1400,1590);H=(1120,760)
    s.put('morning-glory',980,2290,1900,(.6,1),f=lambda t:dict(turn=1.4*sin(t*1.1)+3*spring(t-2.6,1.6,2.5)-4*spring(t-toot,2,2)),z=1)
    # one of the blooms is a horn
    hs=lambda t:ss(toot-.55,toot-.05,t)*(1-ss(toot-.05,toot+.03,t))
    blow=lambda t:ss(toot-.05,toot+.04,t)*math.exp(-3*max(0,t-toot))
    s.put('french-horn',700,620,760,(.8,.3),flip=True,f=lambda t:dict(sx=1-.13*hs(t)+.22*blow(t),sy=1+.13*hs(t)+.14*blow(t),turn=-12+3*sin(t*1.1)-6*hs(t)+9*spring(t-toot,3,2.5)),z=3,rate=30)
    bell=(1330,645)
    def bp(t):
        if t<toot:return path([(0,3400,300),(.9,2200,900),(1.3,1900,1350),(1.6,F[0]+90,F[1]),(2.6,F[0]+90,F[1]),(2.9,1900,1250),(3.4,1950,800),(3.9,1650,860),(4.2,bell[0]+70,bell[1]),(toot,bell[0]+50,bell[1])],t)
        u=t-toot
        if u<1.6:return [bell[0]+50+4200*u-600*u*u,bell[1]+500*u*u-700*u]
        return path([(toot+1.6,3500,500),(7.6,2350,1100),(8.1,2000,1250),(8.5,1900,1450),(9.3,F[0]+95,F[1]),(10,F[0]+90,F[1])],t)
    sip=lambda t:(1.6<t<2.6) or (4.2<t<toot)
    vx=lambda t:(bp(t+.05)[0]-bp(t-.05)[0])/.1
    def bf(t):
        x,y=bp(t);j=0 if sip(t) else 1
        g=dict(x=x+7*sin(t*23)*j,y=y+14*sin(t*7)*j+5*sin(t*31),turn=clamp(vx(t)*.010,-16,16))
        if toot<t<toot+1.6:g['turn']=720*(t-toot);g['s']=1+.5*(t-toot)
        if t>8.3:g['turn']=-9*ss(8.3,8.6,t)*(1-ss(9.0,9.3,t))+2*sin(t*3)
        return g
    s.put('hummingbird',0,0,740,(0,.62),f=bf,parts=dict(wing=flap(.25,2,'y'),wing_far=flap(.25,2,'y',1),tail=lambda t:5*sin(t*6),head=lambda t:4*sin(t*2.3)-6*ss(8.6,9,t)),z=5,rate=30)
    for i in range(20):
        a=ru(i,-.5,.42);v=ru(i+30,1300,3000)
        g=(lambda a,v,i:lambda t:(lambda u:dict(x=v*cos(a)*(1-math.exp(-1.6*u))/1.0,y=v*sin(a)*(1-math.exp(-1.6*u))+230*u*u,turn=ru(i,-400,400)*u,s=min(1,.2+5*u),show=t>=toot))(max(0,t-toot)))(a,v,i)
        if i%3==0:s.put(['music-scrap','music-scrap-two'][i//3%2],bell[0],bell[1],240,'mid',f=g,z=6,rate=30,name=f'note{i}')
        else:leaf(s,LV[i%14],bell[0],bell[1],210,g,z=4+i%3)
    s.cam=lambda t:(mix(1440,1560,ss(.5,1.6,t))-100*ss(3,4.2,t)+16*spring(t-toot,7,4),mix(1080,1280,ss(.5,1.6,t))-240*ss(2.8,4,t)+60*ss(7.6,8.6,t),mix(1,1.28,ss(.7,1.7,t))-.12*ss(2.8,4,t)-.12*ss(toot,toot+.3,t)+.14*ss(8,9.3,t));s.save()

@shot
def mushroom_chute():
    s=Shot('mushroom-chute',10.5,.84,(59,96))
    s.bg('ga-woods',quiet=True,depth=.4,scale=1.2);G=1880
    pops=1.5;off=7.0
    gr=lambda t:.0+1*ss(pops,pops+.25,t)+.25*spring(t-pops-.2,2,3)
    rise=lambda t:(lambda u:420*u*u*(u<1)+(420+840*(u-1)+500*(u-1)**2)*(u>=1))(max(0,t-off))
    sway=lambda t:7*sin((t-off)*2.2)*ss(off,off+.6,t)
    MX=1300;tug=lambda t:.05*sin(t*38)*ss(6.2,off,t)*(t<off)
    def mu(t):return dict(sx=max(.02,gr(t))*(1-.5*tug(t)),sy=max(.02,gr(t))*(1+tug(t)+.12*ss(6.2,off,t)*(t<off)),y=-rise(t),turn=sway(t),show=t>pops)
    s.put('photo-mushroom',MX,G+60,1500,(.62,1),f=mu,z=1,rate=30)
    def mouse(t):
        x=path([(0,-900),(1.2,1050-MX),(1.5,1050-MX),(3,1060-MX),(4,1010-MX),(12,1010-MX)],t)[0]
        y=-8*abs(sin(t*16))*(t<1.2)-rise(t);g=dict(x=x+rise(t)*0,y=y,turn=-10*ss(1.5,1.7,t)*(1-ss(2.2,2.5,t)))
        if t>off:a=math.radians(sway(t));g['x']+=600*sin(a);g['turn']=sway(t)*1.7-8;g['y']-=170*ss(off,off+.25,t)
        return g
    s.put('mouse',MX,G+30,300,(.6,1),f=mouse,parts=dict(tail=lambda t:12*sin(t*5),head=lambda t:4*sin(t*7)),z=4,rate=30)
    def toad(t):
        u=lin(3.0,3.8,t);h=abs(sin(u*pi*2));x=mix(2300,520,u);g=dict(x=x,y=-240*h*(u<1),turn=-10*sin(u*pi*4)*(u<1),sx=-1,sy=1-.12*spring(t-3.8,2,3))
        if t>off:v=t-off;g['turn']=-9*ss(off,off+.3,t);g['sy']=1+.10*ss(off,off+.3,t)
        return g
    s.put('toad',MX,G+40,360,(.5,1),f=toad,parts=dict(head=lambda t:3*sin(t*3)),z=5,rate=30)
    def sn(t):return dict(x=mix(-1700,-560,ss(3.2,6.4,t)),turn=0-8*ss(off+.1,off+.5,t),sx=1+.03*sin(t*9))
    s.put('snail',MX,G+40,230,(.5,1),f=sn,parts=dict(head=lambda t:8*sin(t*2.4)-8*ss(off+.1,off+.5,t)),z=5,rate=30)
    # it hails acorns
    for i in range(46):
        t0=.7+i*.19+ru(i,-.08,.08);x=ru(i+4,60,2820);u0=MX-560<x<MX+560
        def f(t,t0=t0,x=x,u0=u0,i=i):
            u=t-t0;hit_=G-1050 if (u0 and t0>pops-.2 and t0+.5<off) else G+20+ru(i,0,160);T=math.sqrt((hit_+300)/3600);y=-300+3600*u*u
            if u>T:v=u-T;d=1 if x>MX else -1;y=hit_-620*v+2300*v*v;return dict(x=d*520*v,y=y,turn=i*30+600*v,show=y<2300 and v<1.1)
            return dict(y=y,turn=i*30,show=u>0)
        s.put('acorn',x,0,120,'mid',f=f,z=6 if i%3 else 0,rate=30,name=f'ac{i}')
    slab(s,'leaves-ground',G-60,0,scale=1.2)
    s.put('fern-tall',2650,2380,1200,f=lambda t:dict(turn=2*sin(t*1.1)),z=9,depth=1.25);s.put('fern',130,2400,900,f=lambda t:dict(turn=2*sin(t*1.4)),z=9,depth=1.25)
    s.cam=lambda t:(mix(1250,1440,ss(2.4,4,t)),mix(1420,1180,ss(1.3,2.0,t))-120*ss(off,off+1,t)+130*ss(8.6,9.4,t),mix(1.5,1.08,ss(1.2,2.0,t))+.14*ss(8.8,10.2,t));s.save()

@shot
def cuckoo_house():
    s=Shot('cuckoo-house',10,.86,(12,90));b=60/90
    s.bg('field-clouds',quiet=False,depth=.3,scale=1.15);G=1960
    HX=1360;W_=1700;HHt=W_*699/955
    pops=[1.33,2.67,4.0];up=5.6;go=7.3
    out=lambda t:max(ss(a,a+.09,t)*(1-ss(a+.7,a+.85,t))+.18*spring(t-a-.09,4,4) for a in pops)
    lift=lambda t:ss(up,up+.7,t)+.10*spring(t-up-.65,1.6,2.5)
    trem=lambda t:sin(t*47)*(ss(4.9,up,t)*(t<up))
    def walk(t):u=max(0,t-go);return 560*u+300*u*u,-46*abs(sin(u*9)),3.5*sin(u*9)
    def house(t):
        w=walk(t);return dict(x=w[0],y=-760*lift(t)+w[1]-6*abs(trem(t)),turn=1.6*trem(t)+w[2]+4*spring(t-up-.6,1.6,2.5),sy=1+.03*sum(spring(t-a,5,5) for a in pops))
    s.put('photo-log-house',HX,G,HHt,(.5,1),f=house,z=3,rate=30)
    def bird(t):
        h=house(t);o=out(t);return dict(x=-280-520*o+h['x'],y=-690-60*o+h['y'],turn=-6*o,sx=.35+.65*o,sy=.35+.65*o,show=o>.03)
    s.put('cuckoo',HX,G,520,(.5,.6),f=bird,parts=dict(head=dict(f=lambda t:5*sin(t*28),rate=30),tail=lambda t:8*sin(t*9)),z=2,rate=30)
    def emu(t):
        w=walk(t);l=ss(up,up+.7,t);return dict(x=w[0]+60,y=w[1]*.5,turn=w[2]*.6,sy=.3+.7*lift(t),show=t>up-.1)
    s.put('ostrich',HX,G+10,1560,(.45,1),f=emu,parts=dict(head=lambda t:6*sin(t*5),tail=lambda t:7*sin(t*6)),z=2,rate=30)
    slab(s,'leaves-ground',G-110,1,scale=1.2)
    s.put('hen',2520,G+90,360,(.5,1),f=lambda t:dict(y=-110*abs(sin((t-up)*8))*(up<t<up+.8),x=0+(walk(t)[0]*1.15 if t>go+.0 else 0)*0,turn=-4*ss(up,up+.3,t)),parts=dict(head=lambda t:5*sin(t*6)*(noise(t,4,.5)>0)),z=6,rate=30)
    s.put('cuckoo',HX-320,G+110,430,(.5,1),f=lambda t:(lambda u:dict(y=-1500*(1-(u/.4)**2) if u<.4 else -120*abs(sin((u-.4)*8))*math.exp(-3.5*(u-.4)),turn=-14*(u<.4)+0,sy=1-.3*spring(u-.4,2.4,3.5)-0,show=u>0))(t-8.7),parts=dict(head=lambda t:7*sin(t*22)*(t>9.35),tail=lambda t:8*sin(t*9)),z=6,rate=30,name='left-over')
    s.cam=lambda t:(mix(1250,1440,ss(4.6,6.2,t)),mix(1330,1080,ss(4.8,6.2,t)),mix(1.4,1.0,ss(4.8,6.2,t)));s.save()

@shot
def raccoon_moon():
    s=Shot('raccoon-moon',10.5,.1,(64,69))
    s.bg('night-lake',quiet=False,depth=.12,scale=1.2)
    grab=4.6;out=5.2
    MX=1130
    s.put('photo-moon-full',MX,560,520,'mid',f=lambda t:dict(y=8*sin(t)+(1500*(t-grab-.12)**2*1.6 if t>grab+.12 else 0)*0,s=1+.02*sin(t),show=t<grab+.1),z=-40,depth=.12,rate=30)
    W0=1720
    slab(s,'night-lake',1500,-30,scale=1.0) if 0 else None
    wide(s,'photo-sea-waves',4200,1530,f=lambda t:dict(x=30*sin(t*.7)),z=-25,depth=.9)
    rip=lambda t:sum(spring(t-q,2,2) for q in(1.2,2.0,2.8,grab))
    s.put('photo-moon-full',MX,W0,560,'mid',f=lambda t:dict(sy=.42+.05*sin(t*3)+.05*rip(t),sx=1.0+.03*sin(t*4.1)+.06*rip(t),turn=170,show=t<grab+.1),z=-20,rate=30,name='mirror')
    s.put('water-ripple',MX,W0+10,330,'mid',f=lambda t:(lambda u:dict(s=.6+1.5*u,show=0<u<1.1))(max([t-q for q in(1.2,2.0,2.8,grab) if t>=q]+[-1])),z=-22,rate=30)
    def ra(t):
        g=dict(x=mix(1500,0,ss(-.2,1.0,t)),y=-10*abs(sin(t*9))*(t<1.0),turn=0)
        for q in(1.2,2.0,2.8):g['turn']-=6*sin(pi*lin(q-.25,q+.3,t))
        g['turn']-=10*ss(3.7,grab,t)*(1-ss(grab+.1,out,t))-9*ss(grab+.1,out,t)*(1-ss(6.2,6.6,t));g['sy']=1+.04*sin(t*3)
        if t>7.2:u=t-7.2;g['x']+=420*u+130*u*u;g['sx']=-1;g['y']=-34*abs(sin(u*8));g['turn']=3*sin(u*8)
        return g
    s.put('raccoon',1990,1990,1130,(.45,1),f=ra,parts=dict(front_leg=lambda t:(8*sin(t*16) if 1<t<3.2 else -10*ss(3.7,grab,t)*(1-ss(grab,out,t))),head=lambda t:3*sin(t*2)+6*ss(grab+.1,out,t),tail=lambda t:10*sin(t*2.4)-3),z=3,rate=30)
    def held(t):
        k=ss(grab+.05,out,t);g=ra(t);a=math.radians(g['turn']);d=g.get('sx',1);vx,vy=-560*d,-640
        hx,hy=1990+g['x']+vx*cos(a)-vy*sin(a),1990+g['y']+vx*sin(a)+vy*cos(a)
        if t>7.2:hy-=170*ss(7.2,7.5,t);hx-=0
        return dict(x=mix(MX,hx,k),y=mix(W0,hy,k)-240*sin(pi*k),turn=170-150*k+(6*sin(t*4)),sy=mix(.45,1,k),show=t>=grab+.1)
    s.put('photo-moon-full',0,0,560,'mid',f=held,z=4,rate=30,name='caught')
    for i,(n,h,x) in enumerate((('splash-crown',520,MX),('splash-wing',420,MX+290),('splash-swoop',420,MX-300))):
        s.put(n,x,W0+60,h,(.5,1),f=lambda t:(lambda u:dict(sy=max(.02,1.2*sin(pi*clamp(u/.8))**.6),sx=.7+.6*max(0,u),show=0<=u<.8))(t-grab-.05),z=2,rate=30)
    s.put('owl-flying',0,0,260,'mid',f=lambda t:(lambda u:dict(x=3300-1700*u,y=640+60*sin(u*5),turn=-5*cos(u*5)))(t-7.9),parts=dict(wing=dict(f=lambda t:18*sin(t*8),rate=30),wing_far=dict(f=lambda t:-18*sin(t*8),rate=30)),z=-10,rate=30)
    s.put('sedges',220,2420,1650,f=lambda t:dict(turn=2*sin(t*1.1)+3*rip(t)),z=9,depth=1.25);s.put('sedges',430,2480,1250,f=lambda t:dict(turn=2*sin(t*1.4+1)+3*rip(t)),z=9,depth=1.25,flip=True)
    s.cam=lambda t:(mix(1540,1440,ss(.5,2,t)),mix(1200,1080,ss(3.6,5.2,t)),mix(1.22,1.0,ss(3.6,5.4,t))+.0*t);s.save()

@shot
def snore_bear():
    s=Shot('snore-bear',11,.85,(9,54));T=2.4
    s.bg('ridge-fog',quiet=True,depth=.2,scale=1.2);G=1930
    amp=lambda t:mix(.45,1,ss(2,6.5,t))*(1-ss(9.35,9.45,t))
    br=lambda t:sin(2*pi*(t-.3)/T)*amp(t)  # + out, - in
    big=7.8
    slab(s,'leaves-ground',G-150,-4,scale=1.2)
    X=2150
    def bear(t):
        k=br(t);g=dict(sy=1-.10*k,sx=1+.03*k,turn=-2*k)
        if t>9.4:g['turn']=-5+0;g['sy']=1.04+.10*spring(t-9.4,2,3)
        return g
    s.put('black-bear',X,G+80,1420,(.5,1),f=bear,parts=dict(head=lambda t:-7*br(t) if t<9.4 else 8*ss(9.4,9.6,t)+3*sin(t*5)),z=3,rate=30)
    for i,(n,x,h,k,z) in enumerate((('winter-tree',230,1800,1.0,-3),('summer-tree',760,1560,.9,-3),('winter-tree',1130,1050,.8,-5),('evergreen',-10,1350,.7,-2),('photo-tree',560,900,.8,-6))):
        s.put(n,x,G+(30 if z>-4 else -60),h,(.5,1),f=(lambda k,i:lambda t:dict(turn=-27*k*br(t-.08*i)-3*sin(t*17+i)*max(0,-br(t))*.4,sx=1+.05*abs(br(t))))(k,i),z=z,rate=30)
    nose=(X-700,G-400)
    for i in range(26):  # leaves go out and in with the breath
        ph=ru(i,0,1);y0=ru(i+9,-500,260)
        def f(t,i=i,ph=ph,y0=y0):
            c=.5+.5*sin(2*pi*(t-.95)/T);d=(120+1500*c*ph+200*ph)*mix(.6,1,ss(2,6,t));x=nose[0]-d;y=nose[1]+y0*(d/1500)+50*sin(t*3+i)
            if t>9.4:y=min(G+60+ru(i,0,90),y+700*(t-9.4)**2+0*x)
            return dict(x=x,y=y,turn=t*140*(1 if i%2 else -1)*(t<9.4)+i*40)
        leaf(s,LV[i%14],0,0,ru(i+2,110,200),f,z=5+i%3)
    # smaller things follow: a hen, then a whole little house
    def dr(t0,x0,y0):
        def f(t):
            u=t-t0
            if u<0:return dict(x=x0,y=y0,turn=0)
            sl=sum(0 for _ in());k=ss(0,1.15,u);return dict(x=mix(x0,nose[0]-30,k),y=mix(y0,nose[1]+20,k)-240*sin(pi*k),turn=-420*k,s=mix(1,.06,k**2),show=k<1)
        return f
    s.put('hen',0,0,300,'mid',f=dr(4.25,620,G-60),parts=dict(head=lambda t:5*sin(t*9)),z=6,rate=30)
    s.put('photo-log-house',0,0,560,'mid',f=dr(6.65,900,G-200),z=4,rate=30)
    s.put('photo-log-house',0,0,560,'mid',f=lambda t:(lambda u:dict(x=nose[0]-30-1000*u*1.0,y=nose[1]+20-1500*u+2100*u*u+0,turn=-500*u,s=min(1,.06+2.2*u),show=0<u<1.3))(t-9.42),z=6,rate=30,name='outhouse')
    s.put('hen',0,0,300,'mid',f=lambda t:(lambda u:dict(x=nose[0]-30-560*min(u,1.05),y=min(G-60,nose[1]+20-900*u+1900*u*u),turn=-360*min(1,u/1.05),s=min(1,.06+2.2*u),show=u>0))(t-9.42),z=6,rate=30,name='outhen')
    s.cam=lambda t:(mix(1560,1440,ss(1,4,t)),mix(1180,1080,ss(1,4,t)),mix(1.22,1.0,ss(1,4,t))+.03*spring(t-9.42,5,4));s.save()

if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

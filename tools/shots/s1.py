from a import *
W.clear()
D=dict
def pn(n):return [p['name'] for p in json.load(open(f'{R}assets/{n}/{n}.rig.json'))['parts'] if 'parent' in p]
def wide(s,rig,w,y,x=1440,**k):
    b=mask(rig);s.put(rig,x,y,w*(b[3]-b[1])/(b[2]-b[0]),'top',**k)
def sea(b,i,ax,ay,lift=lambda t:0):
    return lambda t:D(x=ax*sin(t*2*pi/(b*8)+i*1.7),y=ay*sin(t*2*pi/(b*4)+i*1.3)+lift(t),turn=.8*sin(t*2*pi/(b*8)+i))
def splash(s,n,x,y,h,t0,z=0,flip=False,L=1.1,dx=0):
    def f(t):
        u=max(0,t-t0);return D(sy=max(.02,1.2*sin(pi*min(1,u/L))**.6),sx=.75+.5*u,x=dx*u,y=0,show=0<=t-t0<L)
    s.put(n,x,y,h,f=f,z=z,flip=flip,rate=30)
def on(px,py,g,dx,dy):
    """The place of a point (dx,dy from the pivot) of a figure that is at px,py with motion g."""
    a=math.radians(g.get('turn',0));k=g.get('s',1);u,v=dx*k*g.get('sx',1),dy*k*g.get('sy',1)
    return px+g.get('x',0)+u*cos(a)-v*sin(a),py+g.get('y',0)+u*sin(a)+v*cos(a)

@shot
def dolphin_leap():
    s=Shot('dolphin-leap',11,.5,(47,104));b=60/104
    s.bg('sky-dusk',quiet=False,depth=.12,scale=1.18)
    H=[(1.3,1760,560),(2.7,1010,560),(4.1,1830,520),(5.4,1100,1680)]
    def sun(t):
        g=2300
        if t<H[0][0]:return D(x=1760,y=560+14*sin(t*2.2),turn=6*sin(t*1.5))
        for (t0,x0,y0),(t1,x1,y1) in zip(H,H[1:]):
            if t<=t1:
                u=(t-t0)/(t1-t0);T=t1-t0;y=mix(y0,y1,u)-g*T*T/2*u*(1-u)*.62
                d=-1 if x1<x0 else 1;q=(t-t0);return D(x=mix(x0,x1,u),y=y,turn=d*430*u,sy=1-.28*math.exp(-9*q)*cos(q*22),sx=1+.2*math.exp(-9*q)*cos(q*22))
        r=ss(7.6,9.2,t);return D(x=1440,y=mix(1900,960,r)-26*spring(t-9.2,1,1.8),turn=-14+8*sin(t*1.6)*r,show=t<5.6 or t>7.4)
    s.put('sun-woodcut',0,0,560,'mid',f=sun,z=-9,rate=30)
    def leap(th,hx,hy,d,h,v=760,a=1750):
        def f(t):
            u=t-th;x=hx+d*v*u+d*-60;y=hy+h*.5+215+a*u*u;an=math.degrees(math.atan2(-2*a*u,v))
            return D(x=x,y=y,turn=(-d)*clamp(an,-62,62)*.95,show=abs(u)<.95)
        return f
    for i,(t0,x0,y0) in enumerate(H[:3]):
        d=-1 if i%2==0 else 1
        s.put('dolphin',0,0,560,'mid',f=leap(t0,x0,y0,d,560),parts=D(tail=(lambda t0:lambda t:20*sin((t-t0)*9))(t0),rear=(lambda t0:lambda t:10*sin((t-t0)*9+.7))(t0),flipper=(lambda t0:lambda t:14*sin((t-t0)*6))(t0)),z=-6,flip=d>0,rate=30)
        for e,(n,h) in ((-.72,('splash-wing',420)),(.72,('splash-burst',430))):
            splash(s,n,x0+d*760*e-d*60,1600,h,t0+e,z=-4,flip=(d>0)!=(e>0),dx=d*90)
    # the third one waits for a sun that falls on its head
    splash(s,'splash-crown',1100,1640,760,5.4,z=-4,L=1.4);splash(s,'splash-open-crown',820,1650,420,5.55,z=-3);splash(s,'splash-fan',1420,1650,400,5.55,z=-3,flip=False)
    for i in range(3):
        t0=5.9+.45*i
        s.put('photo-smoke-billow',1100+130*(i-1),1500,560,'foot',f=(lambda t0,i:lambda t:(lambda u:D(y=-420*u,x=70*sin(2*u+i),turn=12*sin(u*2+i),s=(.3+.55*u)*(1-ss(1.3,2.1,u))+.01,show=0<=t-t0<2.1))(max(0,t-t0)))(t0,i),z=-11+i%2)
    # up again on two noses
    for d in(-1,1):
        s.put('dolphin-side',1440+d*430,1560,300,'mid',f=(lambda d:lambda t:D(y=mix(420,0,ss(7.5,8.8,t))+18*sin(t*3+d),turn=(1 if d>0 else -1)*(38+4*sin(t*2.4+d)),show=t>7.3))(d),parts=D(tail=lambda t:16*sin(t*6)),z=-5,flip=d<0)
    wide(s,'sea-swell',4000,1330,f=sea(b,0,60,12),z=-20,depth=.6)
    wide(s,'sea-hollar',3700,1530,f=sea(b,1,90,20),z=-2)
    wide(s,'photo-sea-gale',4300,1790,f=sea(b,2,110,24),z=2,depth=1.1)
    wide(s,'sea-storm',4300,1800,f=sea(b,3,150,28),z=6,depth=1.35)
    s.cam=lambda t:(1440,mix(1080,1060,ss(6,8,t)),1+.12*ss(7.4,9.4,t));s.save()

@shot
def grebe_lake():
    s=Shot('grebe-lake',11,.6,(71,72));b=60/72
    s.bg('marsh',quiet=False,depth=.2,scale=1.14)
    wl=1560
    # a small grebe, a man in a boat
    def small(t):
        d=ss(3.0,3.35,t);return D(x=-330*lin(0,3,t),y=8*sin(t*2.4)-60*sin(pi*lin(2.75,3.1,t))+520*ss(3.05,3.5,t),turn=-62*ss(2.95,3.35,t),show=t<3.6)
    s.put('grebe',1180,wl+70,430,f=small,parts=D(head=lambda t:6*sin(t*2.1)),z=-4,rate=30)
    splash(s,'splash-open-crown',800,wl+30,260,3.25,z=-3,L=.8)
    up0,up1=5.0,6.3;R0=lambda t:ss(up0,up1,t);dn=lambda t:ss(9.3,10.2,t)
    look=lambda t:6*sin((t-6.6)*1.9)*ss(6.6,7,t)
    def big(t):
        r=R0(t);return D(y=2050*(1-r)-34*spring(t-up1,.9,1.7)+10*sin(t*1.6)*r+1350*dn(t),turn=2*sin(t*1.3)*r)
    GX,GY,GH=1690,2160,1900
    s.put('grebe',GX,GY,GH,f=big,parts=D(head=look),z=-3,rate=30)
    # the boat sits on its head like a hat: head top of the grebe, from its foot
    b0=mask('grebe');k=GH/(b0[3]-b0[1])
    hx,hy=-215*k,-712*k
    def boat(t):
        q=D(x=2080-560*lin(0,5,t),y=wl+30+9*sin(t*1.8),turn=2*sin(t*1.5))
        X,Y=on(GX,GY,big(t),hx,hy);Y+=26
        if Y<q['y']:
            q=D(x=mix(q['x'],X,ss(up0+.2,up1,t)),y=Y,turn=2*look(t)*.8+9*spring(t-5.6,1.3,1.5));q['x']+=3.2*look(t)
        if t>9.3 and Y>=wl+20:q=D(x=X,y=wl+30+30*spring(t-9.95,1.1,1.6),turn=9*spring(t-9.9,1.2,1.4))
        return q
    s.put('dory-boat',0,0,160,f=boat,parts=D(head=lambda t:5*sin(t*3)),z=-2,rate=30)
    for x,h,t0,n in((1180,420,5.15,'splash-wing'),(2320,430,5.25,'splash-swoop'),(1500,300,5.35,'splash-burst')):splash(s,n,x,wl+60,h,t0,z=-1)
    splash(s,'splash-crown',1700,wl+80,520,9.75,z=-1);
    wide(s,'photo-sea-waves',3700,wl,f=sea(b,1,50,8),z=0)
    s.put('sedges',240,2280,1050,f=lambda t:D(turn=3*sin(t*1.2)),z=7,depth=1.3);s.put('sedges',2760,2320,900,f=lambda t:D(turn=3*sin(t*1.1+2)),z=7,depth=1.3,flip=True)
    s.cam=lambda t:(mix(1200,1440,ss(4.8,6.3,t)),mix(1330,1080,ss(4.9,6.4,t)),mix(1.5,1,ss(4.9,6.4,t)));s.save()

@shot
def creek_catfish():
    s=Shot('creek-catfish',11,.2,(31,92));r=random.Random(4)
    s.bg('deep-water',quiet=False,depth=.2,scale=2.1);q=list(s.cast[-1]['_']);q[1]-=1080;q[0]-=1440;s.cast[-1]['_']=tuple(q)
    CX,CY=1080,1080;pts=[]
    for j in range(-6,7):
        for i in range(-9,8):
            x=i*158+(79 if j%2 else 0)+r.uniform(-26,26);y=j*68+r.uniform(-12,12)
            inb=(x/760)**2+(y/400)**2<1 and not(x>430 and abs(y)<.28*(x-380))
            tail=-1130<x<-660 and abs(y)<(-x-600)*.72 and not(x<-1000 and abs(y)<90)
            if (inb or tail) and not (270<x<460 and -250<y<-60):pts.append((x,y))
    n=len(pts);form=lambda i:2.9+.9*((i*37)%n)/n
    hunt=lambda t:3000*ss(6.1,7.6,t)
    bite=lambda t:sum(sin(pi*lin(a,a+.3,t)) for a in(5.0,5.45,6.1,6.5))
    for i,(px,py) in enumerate(pts):
        ox,oy=r.uniform(-700,700),r.uniform(-430,430);ph=r.uniform(0,6)
        def f(t,px=px,py=py,ox=ox,oy=oy,ph=ph,i=i):
            u=ss(form(i),form(i)+1.0,t);sx=3700-900*t+ox if t<3 else 3700-2700+ox-120*(t-3)
            x0=sx+20*sin(t*3+ph);y0=1050+oy+40*sin(t*2+ph)
            jaw=(1 if py>0 else -1)*70*bite(t)*max(0,(px-250)/500) if px>250 else 0
            x1=CX+px+hunt(t)*.42+9*sin(t*2+ph)-520*ss(8.3,9.5,t);y1=CY+py+jaw+22*sin(t*2.4-px*.004)+9*sin(t*2.7+ph)
            tn=ss(form(i)+.35,form(i)+.75,t)
            return D(x=mix(x0,x1,u)+170*sin(pi*u)*(1 if i%2 else -1),y=mix(y0,y1,u),sx=(1-2*tn) if abs(1-2*tn)>.08 else .08,turn=5*sin(t*4+ph)*(1-u))
        s.put('dace',0,0,82,'mid',f=f,parts=D(tail=(lambda ph:lambda t:10*sin(t*11+ph))(ph)),z=2,rate=15)
    # the eye comes late
    ex,ey=360,-150
    def eye(t):
        x1=CX+ex+hunt(t)*.42-520*ss(8.3,9.5,t);y1=CY+ey+22*sin(t*2.4-ex*.004);u=ss(4.1,4.9,t)
        return D(sy=1-.92*sin(pi*lin(9.7,10.1,t)),x=mix(3100-420*0,x1,u) if t<9 else x1,y=mix(300,y1,u)-140*sin(pi*u),turn=360*u if u<1 else 14*sin(t*3))
    s.put('photo-moon-full',0,0,200,'mid',f=eye,z=4,rate=30)
    # the catfish hunts, stops, and thinks again
    def cat(t):
        x=path([(0,4300),(1.2,3700),(3.6,2330),(4.6,2280),(6.0,2330),(6.3,2250),(7.3,4300)],t)[0]
        tn=ss(6.15,6.35,t);k=1-2*tn;return D(x=x,y=1080+24*sin(t*1.8),sx=k if abs(k)>.1 else .1,turn=3*sin(t*2.2)+10*spring(t-5.0,1.8,2),sy=1-.12*spring(t-5.05,3,3))
    s.put('bullhead',0,0,430,'mid',f=cat,flip=True,parts=D(tail=lambda t:9*sin(t*(9 if t<3.4 or t>6.1 else 3)),fin=lambda t:9*sin(t*5)),z=3,rate=30)
    for i in range(9):
        t0=[1.4,2.2,3.0,5.05,5.15,5.3,6.2,6.3,6.4][i];x=[3000,2700,2400,2050,2000,2090,2300,2380,2200][i];h=[70,50,90,120,70,90,110,80,60][i]
        s.put('photo-bubble',x,1000,h,'mid',f=(lambda t0,i:lambda t:(lambda u:D(x=40*sin(5*u+i),y=-520*u-90*u*u,s=.4+min(.6,2*u),show=0<=t-t0<2.4))(max(0,t-t0)))(t0,i),z=5)
    s.put('photo-rapids',1440,2480,900,'foot',z=-30) if 0 else None
    s.put('sedges',150,2300,1300,f=lambda t:D(turn=5*sin(t*1.1)),z=6,depth=1.3);s.put('sedges',2760,2330,1000,f=lambda t:D(turn=5*sin(t*1.1+1)),z=6,depth=1.3,flip=True)
    s.cam=lambda t:(mix(1600,1440,ss(2.5,4,t)),1080,mix(1.12,1,ss(2.5,4,t)));s.save()

@shot
def octopus_juggle():
    s=Shot('octopus-juggle',11,.6,(81,116));b=60/116
    s.bg('reef-light',quiet=True,depth=.25,scale=1.16)
    grab=6.2
    s.put('octopus',1440,2130,1480,f=lambda t:D(turn=3.5*sin(pi*t/b/2),sy=1-.04*abs(sin(pi*t/b))+.06*spring(t-grab,1.6,2),sx=1+.03*abs(sin(pi*t/b))),parts={f'arm_{i}':(lambda i:lambda t:8*sin(pi*t/b/(1 if i%2 else 2)+i*1.3))(i) for i in range(1,9)},z=0,rate=30)
    it=[('anvil',230),('sun-woodcut',330),('teapot',300),('photo-pumpkin-round',290),('belfry',400)];n=len(it)
    L,Rr=(560,980),(2320,980);hop=b*3
    def arc(t,k):
        u=t/hop+k;j=math.floor(u);v=u-j;A,B=(L,Rr) if j%2==0 else (Rr,L)
        return mix(A[0],B[0],v),A[1]-4*(620+110*(j%2))*v*(1-v)+34*sin(pi*v),v
    for i,(k,h) in enumerate(it):
        def f(t,i=i):
            x,y,v=arc(t,i*2/n);return D(x=x,y=y,turn=(t*170+i*70)*(1 if i%2 else -1))
        s.put(k,0,0,h,'mid',f=f,z=4,rate=30)
    # the diver looks too closely
    kk=0.9
    def div(t):
        if t<grab:
            u=lin(1.8,grab,t);return D(x=mix(3500,2330,u**.8),y=mix(420,1010,u*u)+20*sin(t*3),turn=-6+4*sin(t*2))
        u0=(grab/hop+kk);k=round(u0)+.0-grab/hop if 0 else None
        w=(t-grab)/hop;j=math.floor(w);v=w-j;A,B=(Rr,L) if j%2==0 else (L,Rr)
        return D(x=mix(A[0],B[0],v),y=A[1]-4*860*v*(1-v)+30,turn=-300*w)
    s.put('scuba-diver',0,0,300,'mid',f=div,parts=D(legs=lambda t:5*sin(t*(9 if t<grab else 26)),arm=lambda t:7*sin(t*(4 if t<grab else 24)),head=lambda t:6*sin(t*(3 if t<grab else 19))),z=5,rate=30)
    for i in range(16):
        t0=2.4+i*.24 if i<14 else grab+.3*i-4;h=50+(i*37)%60
        s.put('photo-bubble',0,0,h,'mid',f=(lambda t0,i:lambda t:(lambda u,g:D(x=g['x']-90+45*sin(5*u+i),y=g['y']-90-430*u,s=.4+min(.6,2*u),show=0<=t-t0<2.6))(max(0,t-t0),div(t0)))(t0,i),z=6)
    s.put('coral-snake',300,2200,300,z=-1) if 0 else None
    s.put('fern-tall',120,2330,1000,f=lambda t:D(turn=6*sin(t*1.2)),z=6,depth=1.25);s.put('fern-tall',2790,2330,820,f=lambda t:D(turn=6*sin(t*1.2+1)),z=6,depth=1.25,flip=True)
    s.cam=lambda t:(1440,1080,mix(1.1,.99,ss(1,3,t))+.012*abs(sin(pi*t/b)));s.save()

@shot
def turtle_above():
    s=Shot('turtle-above',11,.1,(21,58));b=60/58
    s.bg('night-stars',quiet=False,depth=.1,scale=1.8);q=list(s.cast[-1]['_']);q[0]+=1120;q[1]+=560;s.cast[-1]['_']=tuple(q)
    def T(t):return D(x=-640*lin(0,11,t)*1.25+330,y=34*sin(t*1.15),turn=3*sin(t*1.15+.8))
    TX,TY,TH=1560,1290,1250
    s.put('sea-turtle',TX,TY,TH,'mid',f=T,parts=D(flipper_left=lambda t:1+11*sin(t*1.15*2),flipper_right=lambda t:7+13*sin(t*1.15*2+.4),back_flipper=lambda t:3+12*sin(t*2.3+1.6),back_flipper_low=lambda t:12*sin(t*2.3+2.1),head=lambda t:7*sin(t*1.15+2)-5*ss(6,6.6,t)*(1-ss(8,8.6,t))),z=0,rate=30)
    def ride(dx,dy,k=1,ph=0):return lambda t:(lambda g,q:D(x=q[0],y=q[1],turn=g['turn']*1.5+k*sin(t*1.15*2+ph)))(T(t),on(TX,TY,T(t),dx,dy))
    s.put('photo-stone-house',0,0,620,f=ride(90,-330),z=-1);s.put('winter-tree',0,0,560,f=ride(420,-250,2,1),z=-2);s.put('winter-trees',0,0,380,f=ride(-290,-330,2,2),z=-2)
    hx,hy=90+262,-330-600
    for i in range(8):
        t0=-1+i*1.4
        def f(t,t0=t0,i=i):
            u=max(0,t-t0);X,Y=on(TX,TY,T(max(0,t0)),hx,hy);return D(x=X+150*u+30*sin(u*2+i),y=Y-90*u-20,turn=18*u,s=(.25+.32*u)*(1-ss(2.2,3.4,u))+.01,show=t>=t0 and u<3.4)
        s.put('cloud-hollar',0,0,170,'foot',f=f,z=-3)
    # the moon turns its face to look, a comet goes by
    s.put('moon-face',620,520,520,'mid',f=lambda t:D(x=60*t*.6,turn=-8+12*ss(4,6,t)+3*sin(t)),z=-8,depth=.3)
    s.put('photo-comet',0,0,260,'mid',f=lambda t:(lambda u:D(x=mix(3300,-500,u),y=mix(100,900,u),turn=2,show=0<u<1))(lin(5.4,7.0,t)),z=-7,flip=True)
    # the small ones follow, one with a tent
    for i,(x0,y0,h,ph,top) in enumerate(((3300,1650,330,1,'tent'),(3750,1240,250,3,None),(4150,1560,190,5,'photo-mushroom'))):
        g=(lambda x0,ph:lambda t:D(x=-1500*ss(4.5,11.5,t),y=26*sin(t*1.9+ph),turn=5*sin(t*1.9+ph+1)))(x0,ph)
        s.put('sea-turtle',x0,y0,h,'mid',f=g,parts=D(flipper_left=(lambda ph:lambda t:1+11*sin(t*4+ph))(ph),flipper_right=(lambda ph:lambda t:7+13*sin(t*4+ph))(ph),head=(lambda ph:lambda t:9*sin(t*2+ph))(ph)),z=3,rate=30)
        if top:s.put(top,0,0,h*(.55 if top=='tent' else .7),f=(lambda x0,y0,h,g:lambda t:(lambda q,k:D(x=q[0],y=q[1],turn=k['turn']*1.6))(on(x0,y0,g(t),h*.08,-h*.27),g(t)))(x0,y0,h,g),z=2,rate=30)
    s.cam=lambda t:(1440,mix(1000,1080,ss(2,6,t)),mix(1.22,1,ss(1,6,t)));s.save()

@shot
def chimney_swifts():
    s=Shot('chimney-swifts',12,.9,(58,68));r=random.Random(12)
    s.bg('hay-fog',quiet=False,depth=.2,scale=1.16)
    go=7.9;HX,HY,HH=1300,1960,1230;hb=mask('photo-stone-house');k=HH/(hb[3]-hb[1])
    def H(t):
        w=ss(6.6,go,t)*(1 if t<go else 0);u=max(0,t-go);return D(x=16*w*sin(t*50),y=-150*u-520*u*u,sy=1-.07*ss(go-.35,go-.05,t)*(1-ss(go,go+.12,t))+.05*w*sin(t*31)+.09*ss(go,go+.2,t),sx=1+.05*ss(go-.35,go-.05,t)*(1-ss(go,go+.12,t))+.03*w*sin(t*37),turn=2.4*w*sin(t*41)+5*sin(u*3)*ss(0,.6,u))
    s.put('photo-stone-house',HX,HY,HH,f=H,z=2,rate=30)
    mx,my=HX+.41*(hb[2]-hb[0])*k,HY-HH
    n=52
    for i in range(n+1):
        last=i==n;t0=1.3+5.0*i/n+r.uniform(-.1,.1) if not last else 99;ph=r.uniform(0,2*pi);om=r.uniform(1.7,2.3);R0=r.uniform(620,1250);y0=r.uniform(-60,480);sz=r.uniform(150,250) if not last else 320
        def P(t,t0=t0,ph=ph,om=om,R0=R0,y0=y0,last=last):
            if last:
                a=2.6*(t-8.6);rr=mix(1700,430,ss(8.7,9.9,t))-60*ss(10.6,11.6,t);return mx-60+rr*cos(a+3.6),my+130+rr*.33*sin(a+3.6)-0,sin(a)
            u=lin(t0-2.0,t0,t);rad=R0*(1-ss(0,1,u))+10;a=ph+om*t+3*u*u
            return mx+rad*cos(a),mix(y0,my,u**2)+rad*.25*sin(a)+60*lin(.96,1,u),sin(a)
        def f(t,P=P,t0=t0,last=last):
            x,y,d=P(t);x2,y2,_=P(t+.04);rt=x2>x;a=math.degrees(math.atan2(y2-y,abs(x2-x)))
            return D(x=x,y=y,s=(.8+.3*d)*(1 if not last else 1.25),sx=-1 if rt else 1,turn=(a if rt else -a)*.8,show=(t<t0) if not last else t>8.7)
        s.put('swift',0,0,sz,'mid',f=f,parts=D(wing=flap(.4,14,'x',i*.37) if 0 else (lambda i:lambda t:14*sin(t*21+i))(i),wing_far=(lambda i:lambda t:-14*sin(t*21+i))(i)),z=1 if i%2 else 3,name=f'swift{i}',rate=15)
    # smoke of the start
    for i in range(12):
        t0=go-.05+.07*i;d=(-1)**i;s.put(('photo-smoke-billow','photo-cloud-big','photo-smoke-low')[i%3],HX+d*40*i*.4,HY+20,(520,420,250)[i%3],'foot',f=(lambda t0,d,i:lambda t:(lambda u:D(x=d*(620*(1-math.exp(-1.6*u))),y=-60*u,s=(.25+.95*(1-math.exp(-2.2*u)))*(1-ss(1.6,3.3,u))+.01,turn=d*10*u,show=0<=t-t0<3.3))(max(0,t-t0)))(t0,d,i),z=5+i%2,rate=30)
    s.put('photo-smoke-column',HX,0,1500,'top',f=lambda t:D(y=HY-40+H(t)['y'],x=H(t)['x'],sx=.8+.1*sin(t*40),show=t>go),z=1,rate=30)
    s.put('goat',2430,1990,420,f=lambda t:D(sy=1+.02*sin(t*3),y=-150*sin(pi*lin(go+.02,go+.42,t)),turn=-8*sin(pi*lin(go,go+.45,t))),z=4,flip=True,rate=30,name='goat')
    s.cam=lambda t:(1440+(24*sin(t*47)*ss(6.8,go,t)*(1-ss(go+.2,go+1.2,t))),1080+14*sin(t*53)*ss(6.8,go,t)*(1-ss(go+.2,go+1.2,t))-90*ss(go,go+.8,t),mix(1.08,1,ss(6,8,t)));s.save()

@shot
def biplane_loop():
    s=Shot('biplane-loop',11,.6,(11,132));b=60/132
    s.bg('sky-dusk',quiet=True,depth=.12,scale=1.2)
    CX,CY=1440,1060
    th=lambda t:path([(0,0),(1.6,0),(4.0,1.0),(5.6,2.0),(6.8,3.0),(7.7,4.0),(8.2,4.25)],t,False)[0]
    import bisect
    def plane(t):
        if t<1.6:u=t/1.6;return D(x=mix(3500,CX,u),y=CY-790+120*sin(pi*u*1)*0,turn=2*sin(t*5))
        if t<7.7:
            a=2*pi*th(t);return D(x=CX-900*sin(a),y=CY-790*cos(a),turn=-math.degrees(a)+3*sin(t*7))
        u=t-7.7;return D(x=CX-1500*u,y=CY-790-120*u,turn=-1440+3*sin(t*7))
    s.put('bi-plane',0,0,330,'mid',f=plane,z=3,rate=30)
    def moon(t):
        a=-360*path([(0,0),(1.8,0),(4.2,.86),(5.8,1.86),(7.0,2.86),(8.0,4.1),(9.0,4.9),(9.4,5.03)],t,False)[0]
        w=ss(7.8,8.4,t);y=0
        if t>9.3:u=t-9.3;y=2600*u*u
        r=ss(10.2,10.7,t)
        if t>10.0:y=mix(1750,560,r);a=22*sin((t-10)*7)
        return D(turn=a+16*w*sin(t*9)*(1-ss(9.2,9.4,t)),y=y,x=(40*w*sin(t*5) if t<9.4 else 0),s=1+.03*sin(pi*t/b)*(t<8))
    s.put('moon-face',CX,CY,980,'mid',f=moon,z=0,rate=30)
    for i in range(44):  # the trail: clouds that grow behind the plane
        t0=1.7+i*.137;g=plane(t0)
        a=math.radians(g['turn']);s.put('cloud-hollar',g['x']+190*cos(a),g['y']+190*sin(a),130,'mid',f=(lambda t0,i,q:lambda t:(lambda u:D(turn=q+8*sin(i),s=min(1,.2+2.4*u)*(1-ss(1.2,1.9,u))+.01,y=10*sin(i*3),show=0<=t-t0<1.9))(max(0,t-t0)))(t0,i,g['turn']),z=2 if i%2 else -1)
    for i,(k,x,y,h) in enumerate((('star-shaded',-420,-330,150),('star-shaded',0,-560,190),('star-shaded',420,-330,150))):  # it sees stars
        s.put(k,CX,CY,h,'mid',f=(lambda i:lambda t:(lambda a:D(x=560*cos(a),y=-520+130*sin(a),turn=60*t,s=.7+.3*sin(a),show=8.1<t<9.75))(t*5+i*2*pi/3))(i),z=4,rate=30)
    s.put('photo-cloud-big',560,2330,900,'foot',f=lambda t:D(x=10*t-60),z=5,flip=True);s.put('photo-cloud-big',2380,2380,980,'foot',f=lambda t:D(x=-10*t+60),z=6);wide(s,'photo-smoke-bank',2300,1880,z=4,f=lambda t:D(x=12*sin(t)))
    s.cam=lambda t:(1440,1080,mix(1.12,.96,ss(.8,3,t)));s.save()

@shot
def crawfish_duel():
    s=Shot('crawfish-duel',11,.7,(63,132));b=60/132
    s.bg('boards-slant',quiet=False,depth=1,scale=1.3)
    cl=[2.6,4.0,4.9,5.6];stop=6.1
    def fight(i):
        def f(t):
            q0=min(t,stop);a=40*q0+180*i+30;d=600-110*ss(1.6,2.6,t)
            for q in cl:d+=-170*sin(pi*lin(q-.18,q+.1,t))+90*sin(pi*lin(q+.1,q+.5,t))
            a0=math.radians(a);x,y=d*sin(a0),-d*cos(a0);tn=a+180+9*sin(2*pi*q0/b/2)
            if t>stop:
                look=ss(6.5,6.9,t);u=max(0,t-7.9-.25*i);e=u*u*1500+300*u
                tn0=tn;away=90 if i==0 else 118  # turn to face the pan at the right, then leave tail first
                d_=(away-tn0+180)%360-180;tn=tn0+d_*look
                h=math.radians(tn);x-=e*sin(h);y+=e*cos(h);tn+=5*sin(t*30)*ss(7.2,7.5,t)
            return D(x=x-260*ss(6.0,6.6,t)*0,y=y,turn=tn)
        return f
    sn=lambda i,k:lambda t:(8 if i else -8)*(sin(2*pi*t/b/2+k) if t<stop else (-1 if t<7.3 else sin(t*26)))
    for i in range(2):s.put('crawfish',1250,1080,960,'mid',f=fight(i),parts=D(claw_left=sn(0,i),claw_right=sn(1,i),tail=lambda t:(8 if t<stop else 3)*sin(t*(5 if t<7.9 else 24))),z=3,rate=30)
    k=0
    for q in cl:
        for i in range(7):
            k+=1;a=2*pi*i/7+q;s.put('star-shaded',1250,1080,110+40*(i%3),'mid',f=(lambda a,q:lambda t:(lambda u:D(x=(80+1300*u)*cos(a),y=(80+1300*u)*sin(a),turn=500*u,s=max(.01,1-2.1*u),show=0<=t-q<.45))(clamp(t-q,0,.46)))(a,q),z=8,rate=30)
    # the pan
    pan=lambda t:D(x=1700*(1-ss(5.95,6.3,t))-60*spring(t-6.3,1.6,3)-0,turn=-6*spring(t-6.3,1.8,2.5))
    s.put('skillet',2200,1520,860,'mid',f=pan,z=6,rate=30)
    # a very small one gets in by itself
    s.put('crawfish',0,0,330,'mid',f=lambda t:(lambda u:D(x=mix(-250,1850,u)+0,y=mix(1900,1370,u)-260*sin(pi*lin(.86,1,u)),turn=78+9*sin(t*22),show=t>8.7))(lin(8.7,10.3,t)),parts=D(claw_left=lambda t:-8*sin(t*14),claw_right=lambda t:8*sin(t*14)),z=7,rate=30)
    s.cam=lambda t:(mix(1250,1440,ss(5.8,6.4,t)),1080,mix(mix(.98,1.2,ss(0,2.4,t)),1,ss(5.8,6.4,t))+.035*sum(math.exp(-8*(t-q)) for q in cl if t>=q));s.save()
@shot
def sun_moon():
    s=Shot('sun-moon',11.5,.7,(17,96));b=60/96
    s.bg('field-storm',quiet=False,depth=.2,scale=1.16)
    hit=[b*3,b*5,b*7];ec=9.0;C0,C1=5.6,8.0
    def pos(side):
        def f(t):
            x0=side*760;x=x0
            for i,q in enumerate(hit):
                k=1-.0*i;x-=side*(330+0*i)*(ss(q-.28,q,t)**2)*(1-ss(q+.02,q+.4,t));x+=side*(60+60*i)*sin(pi*lin(q-.6,q-.25,t))
                x+=side*80*spring(t-q,1.5,2.5)
            u=ss(C0+.8,C1,t);y=-70*sin(t*1.3+side)*(1-u)
            tn=side*(-12*sum(ss(q-.28,q,t)*(1-ss(q+.05,q+.5,t)) for q in hit))+5*sin(t*2.4+side)*(1-u)+(side<0)*(t*4)
            return D(x=x*(1-u),y=y,turn=tn,s=1+.0*u+.03*sin(t*pi/b)*(1-u))
        return f
    s.put('sun-woodcut',1440,860,1000,'mid',f=pos(-1),z=-6,rate=30);s.put('moon-face',1440,860,760,'mid',f=pos(1),z=-5,flip=True,rate=30)
    for i,q in enumerate(hit):
        s.put(('photo-lightning-tree','photo-lightning','photo-lightning-tree')[i],1440+(-60,40,0)[i],900,(900,950,1050)[i],'top',f=(lambda q:lambda t:D(show=q<=t<q+.12 or q+.2<=t<q+.34,sx=1 if t<q+.15 else -1))(q),z=-7,rate=30)
        for j in range(5):
            a=2*pi*j/5+i;s.put('star-shaded',1440,860,130+30*(j%3),'mid',f=(lambda a,q:lambda t:(lambda u:D(x=1100*u*cos(a),y=900*u*sin(a)+900*u*u,turn=500*u,s=max(.01,1-1.2*u),show=0<=t-q<.8))(clamp(t-q,0,.8)))(a,q),z=2,rate=30)
    # a cloud has had enough of it
    for i,(dx,dy,h,fl) in enumerate(((-520,60,900,False),(560,0,980,True),(30,140,900,True))):
        for up in(0,1):
            s.put('photo-cloud-big',1440+dx,1000+dy+up*h*.62,h,'mid',f=(lambda i,dx,up:lambda t:D(sy=-1 if up else 1,y=mix(-1900,0,ss(C0+.1*i,C0+.8+.1*i,t))-28*spring(t-C0-.8-.1*i,1.4,2.5),x=(3000 if dx>0 else -3000)*ss(C1+.15*i,C1+1.5+.1*i,t)))(i,dx,up),z=3+2*i-up,flip=fl,rate=30)
    s.put('goat',2200,2010,420,f=lambda t:D(turn=0,y=-60*sum(sin(pi*lin(q,q+.3,t)) for q in hit)),z=9,flip=True,rate=30)
    s.put('holstein',640,2120,620,f=lambda t:D(sy=1+.015*sin(t*2)),z=10)
    s.cam=lambda t:(1440+18*sum(math.exp(-6*(t-q))*sin(60*(t-q)) for q in hit if t>=q),mix(1080,1000,ss(C1,ec+1,t)),1+.12*ss(C1,ec+1.5,t));s.save()

@shot
def teapot_sea():
    s=Shot('teapot-sea',12,.7,(41,80));b=60/80
    s.bg('hay-field',quiet=False,depth=.25,scale=1.16)
    tilt=lambda t:-38*ss(1.5,2.4,t)*(1-ss(6.3,7.0,t));p0,p1=2.3,6.4
    pot=lambda t:D(x=1500*(1-ss(.3,1.4,t))-60*spring(t-1.4,1.2,2.5),y=-60*ss(7,8,t)+12*sin(t*1.5)-900*ss(10.3,11.6,t)*0,turn=tilt(t)+3*spring(t-7.0,1.6,2)+2*sin(t*37)*.3*(p0<t<p1))
    TX,TY,TH=2080,620,1000;bm=mask('teapot');tw=TH*(bm[2]-bm[0])/(bm[3]-bm[1])
    s.put('teapot',TX,TY,TH,'mid',f=pot,parts=D(lid=D(f=lambda t:D(turn=4*sin(t*30)*(p0<t<p1),move=(0,-14*abs(sin(t*18))*(p0<t<p1)-60*sin(pi*lin(7.0,7.35,t)))),rate=30)),z=5,rate=30)
    def spout(t):return on(TX,TY,pot(t),-.485*tw,-.19*TH)
    W0=mask('photo-waterfall')
    def fall(t):
        x,y=spout(t);g=ss(p0,p0+.45,t);e=ss(p1-.05,p1+.45,t);return D(x=x,y=y-20+1500*e*e,sy=max(.02,g)*(1+.03*sin(t*29)),sx=(1.25+.08*sin(t*23)),turn=180,show=p0<t<p1+.45)
    s.put('geyser',0,0,1500,(.5,.985),f=fall,z=4,rate=30)
    lv=lambda t:ss(p0+.6,p1+.4,t)
    for i,(n,w,y) in enumerate((('sea-swell',4100,1330),('sea-hollar',3800,1540),('photo-sea-gale',4300,1790))):
        wide(s,n,w,y,f=(lambda i:lambda t:(lambda q:D(x=q['x'],y=q['y']+(1000-120*i)*(1-lv(t))**1.0,turn=q['turn']))(sea(b,i,70+20*i,12+6*i)(t)))(i),z=(-6,0,6)[i],depth=(.8,1,1.1)[i])
    for i in range(5):splash(s,('splash-burst','splash-open-crown','splash-wing','splash-crown','splash-burst')[i],1420+110*(i%2)-30*i,2080-90*i,560,2.85+.75*i,z=3,L=.95)
    # what stood on the field now floats
    fl=lambda t,x,y0,y1,ph:D(y=min(0,(y1-y0)+(1000)*(1-lv(t)))+14*sin(t*2+ph)*lv(t),turn=6*sin(t*1.7+ph)*lv(t),x=-70*max(0,t-5))
    s.put('photo-hay-bale',620,2000,520,f=lambda t:fl(t,0,2000,1650,0),z=-1,rate=30)
    s.put('goat',0,0,430,(.5,1),f=lambda t:(lambda g,q:D(x=q[0],y=q[1],turn=g['turn'],sx=-1 if t>5.2 else 1))(fl(t,0,2000,1650,0),on(620,2000,fl(t,0,2000,1650,0),0,-490)),z=-2,rate=30)
    s.put('steamship',0,0,640,(.5,.9),f=lambda t:D(x=mix(3500,1150,ss(7.2,11.8,t)),y=1560+16*sin(t*1.9),turn=3.5*sin(t*1.9+1),show=t>7),z=-3,rate=30)
    s.put('photo-smoke-billow',0,0,420,'foot',f=lambda t:D(x=mix(3500,1150,ss(7.2,11.8,t))+80,y=1080,turn=22+5*sin(t*2),s=.8+.15*sin(t*3),show=t>7),z=-4)
    # the last drop, on the beat
    s.put('photo-bubble',0,0,110,'mid',f=lambda t:(lambda q,u:D(x=q[0],y=q[1]+60+1500*u*u,sy=1.25,show=8.6<t<9.45))(spout(8.6),max(0,t-8.7)),z=7,rate=30)
    splash(s,'splash-jet',1370,1720,260,9.4,z=7,L=.7)
    s.cam=lambda t:(1440,mix(1080,1080,t),mix(1.0,1.0,t));s.save()

@shot
def storm_organ():
    s=Shot('storm-organ',11.5,.6,(29,120));b=.5;st=7.0
    s.bg('field-clouds',quiet=False,depth=.2,scale=1.16)
    on_=lambda t:1 if t<st or t>10.2 else 0
    s.put('organ-grinder',1440,2080,1330,(.6,1),f=lambda t:D(turn=2.4*sin(pi*t/b/2)*on_(t)-7*ss(st,st+.12,t)*(1-ss(9.6,10.1,t)),sy=1+.018*sin(pi*t/b)*on_(t)+.05*spring(t-st,3,3)),parts=D(head=lambda t:6*sin(pi*t/b/2)*on_(t)-6*ss(st+.5,st+.9,t)*(1-ss(9.5,10,t)),monkey_head=lambda t:8*sin(pi*t/b)*on_(t)+8*ss(st+.9,st+1.2,t)*(1-ss(9.5,10,t))),z=2,rate=30)
    out=lambda t:ss(8.0,9.0,t)
    C=((-700,330,820,False,1.6),(760,300,900,True,2.2),(20,180,900,False,2.9),(-1100,560,700,False,3.4),(1200,600,720,True,3.8))
    for i,(dx,y,h,flp,t0) in enumerate(C):
        # each turn of the handle pulls the cloud one step nearer
        def f(t,t0=t0,dx=dx,i=i):
            n=sum(ss(t0+k*b,t0+k*b+.22,t) for k in range(4))/4;d=1 if dx>0 else -1
            return D(x=d*2300*(1-n)+d*2900*out(t)**2,y=-30*sin(t*2+i)*.5-14*abs(sin(pi*t/b))*(t<st),turn=180+2*sin(t*1.3+i))
        s.put('photo-cloud-big',1440+dx,y,h,'mid',f=f,z=(-8,-7,-10,-6,-5)[i],flip=flp,rate=30)
    L=[(4.5,700,'photo-lightning'),(5.5,2250,'photo-lightning-tree'),(6.0,350,'photo-lightning-tree'),(st,1370,'photo-lightning')]
    for i,(q,x,n) in enumerate(L):
        s.put(n,x,560,1350 if i<3 else 760,'top',f=(lambda q:lambda t:D(show=q<=t<q+.1 or q+.17<=t<q+.33,sx=1 if t<q+.14 else -1.1))(q),z=-1 if i<3 else 4,rate=30)
    # it hits a haystack, and then the organ
    s.put('haystack',2270,1940,560,f=lambda t:D(show=t<5.5,sy=1),z=-1)
    s.put('photo-cotton-open',2270,1930,420,f=lambda t:D(show=t>=5.5,sy=1+.4*spring(t-5.5,2.2,3)),z=-1,rate=30)
    for i,(x,y,t0,h) in enumerate(((2270,1800,5.55,560),(2350,1850,5.65,420),(1330,1240,st+.05,620),(1250,1300,st+.2,460),(1400,1200,st+.35,500),(1300,1200,st+1.0,380))):
        s.put('photo-smoke-billow',x,y,h,'foot',f=(lambda t0,i:lambda t:(lambda u:D(y=-330*u,x=60*sin(2*u+i),turn=10*sin(u+i),s=(.25+.7*(1-math.exp(-3*u)))*(1-ss(1.2,2.2,u))+.01,show=0<=t-t0<2.2))(max(0,t-t0)))(t0,i),z=5,rate=30)
    s.put('sun-woodcut',2050,560,640,'mid',f=lambda t:D(y=1300*(1-ss(8.7,9.5,t))-70*spring(t-9.5,1.4,2),turn=14*sin((t-9)*2.2),show=t>8.6),z=-12,rate=30)
    s.put('photo-stone-wall',1440,2290,330,z=6,depth=1.2) if 0 else None
    wide(s,'fence-poles',1900,1880,x=300,z=7,depth=1.25);wide(s,'fence-poles',1900,1880,x=2800,z=7,depth=1.25)
    s.cam=lambda t:(1440+16*sum(math.exp(-7*(t-q))*sin(65*(t-q)) for q,_,_ in L if t>=q),1080,mix(1.0,1.18,ss(st+.4,st+1.2,t)*(1-ss(8.3,9.2,t))));s.save()

@shot
def cloud_shark():
    s=Shot('cloud-shark',11,.6,(83,100));b=.6;J=5.6
    s.bg('sky-dusk',quiet=True,depth=.12,scale=1.2)
    # the airship goes its way
    A=lambda t:D(x=mix(3300,1440,lin(0,J+.35,t)),y=800+22*sin(t*1.4),turn=1.6*sin(t*1.4+1)-4*ss(4.6,5.2,t),show=t<J+.27)
    s.put('dirigible',0,0,240,'mid',f=A,z=-3,rate=30)
    SW=900/ (mask('shark')[3]-mask('shark')[1])
    # only the fin shows above the clouds
    s.put('shark',0,0,760,'mid',f=lambda t:D(x=path([(0,4300),(1.2,3900),(3.9,1750),(4.6,1500)],t)[0],y=1890+18*sin(t*2)+700*ss(3.9,4.6,t),turn=-3*ss(3.9,4.6,t)*4,show=t<4.7),z=-2,rate=30)
    def big(t):
        u=t-J;y=1500-1150*sin(pi*clamp(u/1.9))**.8 if 0<u<1.9 else 0
        return D(x=1500-60*u,y=3000-2450*sin(pi*clamp(u/2.1)),turn=mix(86,96,u) if u<1.05 else mix(91,-40,ss(1.05,2.1,u)),show=0<u<2.1)
    s.put('shark',0,0,1150,(.28,.5),f=big,parts={p['name']:(lambda t:9*sin(t*16)) for p in json.load(open(R+'assets/shark/shark.rig.json'))['parts'] if 'parent' in p},z=-2,rate=30,name='bigshark')
    # clouds are its sea
    for row,(y,h,z,dp,xs) in enumerate(((1900,520,-6,.8,(100,1050,2000,2950)),(2130,640,-4,.9,(-150,850,1850,2800)),(2480,760,2,1.1,(200,1350,2500)),(2660,760,5,1.25,(-250,800,1950,3000)))):
        for i,x in enumerate(xs):
            s.put('photo-cloud-big',x,y,h*(1+.12*((i*7+row)%3-1)),'foot',f=(lambda i,row:lambda t:D(x=40*sin(t*.6+i*1.3+row*2)+(-1)**row*9*t,y=14*sin(t*1.2+i+row)))(i,row),z=z+(i%2),flip=(i+row)%2==0,depth=dp)
    for i in range(10):
        t0=(J+.05 if i<5 else J+1.85)+.04*(i%5);d=(-1)**i;s.put('photo-smoke-billow',1480+d*(120+60*(i%5)),1760,520+40*(i%3),'foot',f=(lambda t0,d,i:lambda t:(lambda u:D(x=d*520*(1-math.exp(-2*u)),y=-760*u+760*u*u,turn=d*(30+60*u),s=(.35+.6*min(1,2.5*u))*(1-ss(.8,1.4,u))+.01,show=0<=t-t0<1.4))(max(0,t-t0)))(t0,d,i),z=3,rate=30)
    # one passenger was ready for this
    s.put('parachutist',1080,0,620,'top',f=lambda t:(lambda u:D(x=-60*sin(u*1.7),y=-700+330*u,turn=9*sin(u*1.7+1.2)))(max(0,t-7.4)),parts=D(body_man=lambda t:6*sin(t*1.7)),z=-2,rate=30)
    # and the fin comes back
    s.put('shark',0,0,760,'mid',f=lambda t:D(x=mix(3900,2050,ss(8.3,11,t)),y=1890+18*sin(t*2)+600*(1-ss(8.3,8.9,t)),show=t>8.3),z=-2,rate=30,name='fin2')
    s.cam=lambda t:(1440,mix(1080,1000,ss(J-.3,J+.5,t)*(1-ss(J+1.6,J+2.4,t))),mix(1.12,1,ss(3,J,t)));s.save()

@shot
def ship_stage():
    s=Shot('ship-stage',12,.2,(9,76));b=60/76
    s.bg('stage',quiet=False,depth=1,scale=1.0)
    CX,CY=1465,1400;Wd=1210
    s.put('steamship',CX,1520,400,(.5,.88),f=lambda t:D(x=300-600*lin(0,10,t),y=16*sin(t*1.9),turn=5*sin(t*1.9+1)),z=-3,rate=30)
    s.put('photo-smoke-billow',CX,1210,260,'foot',f=lambda t:D(x=300-600*lin(0,10,t)+45,y=16*sin(t*1.9),turn=25+6*sin(t*2),s=.85+.15*sin(t*3)),z=-4)
    for i,(n,y) in enumerate((('sea-swell',1430),('sea-hollar',1500),('sea-storm',1590))):
        wide(s,n,Wd,y,x=CX,f=(lambda i:lambda t:D(x=(-1)**i*26*sin(t*2*pi/(b*4)),y=16*sin(t*2*pi/(b*2)+i*2)))(i),z=(-5,-2,0)[i],rate=30)
    s.put('photo-moon-full',CX-330,1080,210,'mid',f=lambda t:D(y=-420*(1-ss(1.2,2.2,t))-20*spring(t-2.2,1.5,2),turn=10*sin(t*1.4)),z=-6,rate=30)
    # an actor in the sea falls out of his part
    s.put('dolphin',CX,0,300,'mid',f=lambda t:(lambda u:D(x=330-760*u,y=1640-1900*u*(1-u),turn=mix(52,-52,u),show=0<u<1))(lin(7.9,9.2,t)),parts=D(tail=lambda t:18*sin(t*14)),z=-2.5 if 0 else -1,rate=30)
    s.put('splash-crown',CX+300,1580,190,f=lambda t:D(sy=max(.02,sin(pi*lin(7.85,8.6,t))),show=7.85<t<8.6),z=-1,rate=30);s.put('splash-burst',CX-410,1580,190,f=lambda t:D(sy=max(.02,sin(pi*lin(9.1,9.8,t))),show=9.1<t<9.8),z=-1,rate=30)
    s.put('opera-glasses-lady',520,2330,1250,f=lambda t:D(turn=2*sin(t*1.1)-4*sin(pi*lin(7.9,8.8,t)),y=20*sin(t*.9)-40*sin(pi*lin(8,8.4,t))),z=8,flip=True,depth=1.25)
    s.put('gentleman',2420,3330,2300,f=lambda t:D(turn=1.5*sin(t*.9+2)+5*sin(pi*lin(8.0,8.9,t))),parts=D(head=lambda t:7*sin(t*.8)),z=9,depth=1.3) if 0 else None
    s.cam=lambda t:(mix(CX,1440,ss(3.4,6.2,t)),mix(1330,1080,ss(3.4,6.2,t)),mix(2.75,1,ss(3.4,6.2,t)));s.save()

@shot
def moon_fishing():
    s=Shot('moon-fishing',12,.1,(37,60))
    s.bg('night-lake',quiet=False,depth=.12,scale=1.18)
    MX,MY,MH=1240,820,1250;pull=5.6
    dip=lambda t:9*ss(pull,pull+.3,t)*(1-ss(8.6,9.4,t))
    M=lambda t:D(turn=4*sin(t*.9)+dip(t)+5*spring(t-pull,1.4,1.5),y=18*sin(t*.9+1)+4*dip(t))
    s.put('moon-face-crescent',MX,MY,MH,'mid',f=M,z=-5,flip=True,rate=30)
    mb=mask('moon-face-crescent');k=MH/(mb[3]-mb[1]);mw=(mb[2]-mb[0])*k
    seat=lambda t:on(MX,MY,M(t),mw*.30,MH*.405)
    s.put('old-man',0,0,520,(.42,.93),f=lambda t:(lambda q:D(x=q[0],y=q[1],turn=M(t)['turn']*.6-7*ss(pull,pull+.3,t)*(1-ss(8.6,9.2,t))+2.5*sin(t*14)*(pull<t<8.6)))(seat(t)),parts=D(head=lambda t:5*sin(t*.8)+5*ss(pull,pull+.4,t)),z=-2,rate=30)
    hand=lambda t:(lambda q:(q[0]+205,q[1]-150))(seat(t))
    wl=1640;cat=lambda t:mix(wl+260,1430,sum(ss(pull+.4+.6*k,pull+.75+.6*k,t) for k in range(5))/5)
    def line(t):
        x,y=hand(t);e=wl+40 if t<pull else cat(t)-220;return D(x=x,y=y,sy=max(.05,(e-y)/1000),turn=0 if t<pull else 1.2*sin(t*2))
    s.rig('line',[('l',rect(5,1000),.95,(0,0),(2,0),0)],z=-4,f=line,rate=30)
    s.put('water-ripple',hand(3)[0],wl+70,90,'mid',f=lambda t:(lambda u:D(s=.4+1.5*u,sy=1,show=t<pull))((t%1.5)/1.5),z=1)
    # what he pulls out is the moon of the lake
    s.put('photo-moon-full',0,0,460,'mid',f=lambda t:D(x=hand(t)[0]+30+10*sin(t*2),y=cat(t),turn=12*sin(t*1.7),show=t>pull),z=-3,rate=30)
    splash(s,'splash-crown',hand(6)[0],wl+90,420,pull+.75,z=0);splash(s,'splash-open-crown',hand(6)[0]-230,wl+110,280,pull+1.0,z=2,dx=-60);splash(s,'splash-burst',hand(6)[0]+250,wl+100,300,pull+1.1,z=2,dx=70)
    s.put('photo-sun-badge',0,0,10,show=False) if 0 else None
    wide(s,'photo-sea-waves',3700,wl,f=sea(1,1,40,7),z=0)
    s.put('perch',600,wl+60,330,'mid',f=lambda t:(lambda u:D(x=700*u,y=300-1500*u*(1-u),turn=mix(-50,50,u),show=0<u<1))(lin(10.0,11.0,t)),flip=True,parts=D(tail=lambda t:18*sin(t*20)),z=-1,rate=30)
    s.cam=lambda t:(1440,mix(960,1080,ss(3,5,t)),mix(1.22,1,ss(2.5,5,t)));s.save()

@shot
def moon_bites():
    s=Shot('moon-bites',11,.1,(55,90));b=60/90
    s.bg('night-stars',quiet=False,depth=.12,scale=1.18)
    bt=[b*3,b*5,b*7,b*9];MX,MY,MH=930,640,760
    ph=['photo-moon-full','photo-moon-gibbous','photo-moon-half','photo-moon-crescent']
    for i,n in enumerate(ph):
        a=-9 if i==0 else bt[i-1];e=bt[i];bb=mask(n);full=mask(ph[0]);x=MX-(0 if i==0 else (1-(bb[2]-bb[0])/(bb[3]-bb[1]))*MH/2)*1
        s.put(n,x,MY,MH,'mid',f=(lambda a,e,i:lambda t:D(show=a<=t<e,turn=2*sin(t*1.2)+7*spring(t-a,2.4,2.5)*(i>0),x=-34*math.exp(-6*(t-a))*(i>0)))(a,e,i),flip=i>0,z=-6,rate=30)
    lun=lambda t:sum(ss(q-.3,q-.02,t)*(1-ss(q+.08,q+.45,t)) for q in bt)
    chew=lambda t:sum(sin((t-q)*22)*(q+.35<t<q+1.2) for q in bt)
    hic=9.0;puff=lambda t:.05*ss(bt[3],bt[3]+.6,t)*(1-ss(hic,hic+.1,t))
    s.put('giraffe',2060,2230,2000,(.5,1),flip=True,f=lambda t:D(turn=-9*lun(t)+1.2*sin(t*1.1)+5*sin(pi*lin(hic-.5,hic-.02,t)),x=-90*lun(t),y=-60*sin(pi*lin(hic,hic+.3,t)),sx=1+puff(t),sy=1+.004*chew(t)),parts={p:v for p,v in dict(head=lambda t:5*chew(t)+6*sin(t*.9)*(t>bt[3]+1.3),tail=lambda t:8*sin(t*2.6),neck=lambda t:-6*lun(t)+2*sin(t)).items() if p in pn('giraffe')},z=0,rate=30)
    r=random.Random(3)
    for i,q in enumerate(bt):
        for j in range(6):
            vx=r.uniform(-420,320);vy=r.uniform(-700,-150);s.put('star-shaded',1330-60*i,620,r.uniform(50,105),'mid',f=(lambda q,vx,vy:lambda t:(lambda u:D(x=vx*u,y=vy*u+1500*u*u,turn=300*u,show=0<=t-q<1.3))(max(0,t-q)))(q,vx,vy),z=2,rate=30)
    # a hiccup: the moon's own face comes out again
    s.put('moon-face',0,0,560,'mid',f=lambda t:(lambda u:D(x=mix(1520,MX,ss(0,.9,u)),y=mix(430,MY-60,ss(0,.9,u))-230*sin(pi*clamp(u/.9)),s=mix(.12,1,ss(0,.8,u))+.12*spring(u-.8,2,3),turn=-360*(1-ss(0,.9,u))+5*sin(t*2),show=t>hic))(max(0,t-hic)),z=3,rate=30)
    s.put('sedges',240,2330,800,f=lambda t:D(turn=3*sin(t)),z=6,depth=1.25)
    s.cam=lambda t:(1440,1080,1.0);s.save()

@shot
def fish_spout():
    s=Shot('fish-spout',12,.4,(88,138));b=60/138;off=7.6
    s.bg('field-storm',quiet=False,depth=.12,scale=1.16)
    SX=1440;SB=1700
    X=lambda t:60*sin(t*1.3)
    s.put('waterspout',SX,SB+60,1750,f=lambda t:D(x=X(t)+0,sx=(1 if cos(t*6)>0 else -1)*max(.45,abs(cos(t*6))),sy=1.0+.03*sin(t*9)-0*t,turn=3*sin(t*2.1),y=2100*ss(off-.25,off+.5,t)**2,show=t<off+.5),z=0,rate=30)
    s.put('photo-cloud-big',560,330,900,'mid',f=lambda t:D(x=12*t,turn=180),z=-4);s.put('photo-cloud-big',2330,300,980,'mid',f=lambda t:D(x=-12*t,turn=180),z=-3,flip=True)
    it=[('perch',230),('holstein',420),('dory-boat',170),('lobster',250),('windsor-chair',430),('goose',360),('tarpon',240),('teapot',260),('flounder',220),('rowboat',430),('squid',210),('tuna',270)]
    n=len(it);r=random.Random(6)
    for i,(k,h) in enumerate(it):
        lev=.12+.8*((i*5)%n)/n;R0=mix(520,1120,lev);y0=mix(1500,330,lev);om=mix(2.9,2.0,lev);p0=2*pi*i/n*2.3;t0=.2+i*.27
        def P(t,R0=R0,y0=y0,om=om,p0=p0,t0=t0):
            u=ss(t0,t0+1.4,t);a=p0+om*t;return SX+X(t)+R0*u*cos(a),mix(SB+250,y0,u)+R0*.17*sin(a),sin(a)
        drop=off+1.0+.13*((i*7)%n) if k!='goose' else off+2.75
        if k=='windsor-chair':CH=P(off+.12)[0]
        def f(t,front,P=P,drop=drop,i=i,t0=t0,om=om):
            tt=min(t,off+.12);x,y,d=P(tt)
            if t>off:x+=0;y+=8*sin(t*6+i)*(t<drop)
            v=max(0,t-drop);y+=2600*v*v
            if k_[i]=='windsor-chair' and t>drop:y=min(y,1640+14*sin(t*2.2))
            if k_[i]=='goose' and t>drop-.3:x=mix(x,CH+20,ss(drop-.3,drop+.45,t));y=min(y,1340+14*sin(t*2.2))
            sh=(d>0)==front;return D(x=x,y=y,s=.86+.2*d,turn=(tt*(50 if i%2 else -60)+i*50)*(1 if k_[i] not in('windsor-chair','goose') else max(0,1-ss(drop-.5,drop+.3,t)))+16*sin(t*30)*(off+.4<t<drop)*.25,show=sh and t>t0 and y<2500)
        k_=[a for a,_ in it]
        for fr in(True,False):s.put(k,0,0,h,'mid',f=(lambda f,fr:lambda t:f(t,fr))(f,fr),z=(2 if fr else -1) if k!='windsor-chair' else (2 if fr else -1),rate=30,name=f'{k}{int(fr)}')
        xx,_,_=P(off+.12);splash(s,('splash-burst','splash-crown','splash-open-crown')[i%3],xx,1720,min(420,h*1.15),drop+.52+.1*(1-lev),z=3,L=.8)
    b=60/69
    wide(s,'sea-swell',4100,1330,f=sea(b,0,60,12),z=-6,depth=.8);wide(s,'sea-hollar',3800,1600,f=sea(b,1,90,18),z=1);wide(s,'photo-sea-gale',4300,1800,f=sea(b,2,110,22),z=4,depth=1.1)
    s.cam=lambda t:(1440+8*sin(t*21)*(t<off),1080,mix(1,1.1,ss(off+3,12,t)));s.save()

@shot
def sky_whale():
    s=Shot('sky-whale',12,.2,(66,54));b=60/54
    s.bg('city-dusk',quiet=False,depth=.12,scale=1.16)
    G=lambda t:D(x=mix(3300,-100,lin(0,12,t)),y=730+36*sin(t*.8),turn=3*sin(t*.8+1.2))
    s.put('sperm-whale',0,0,640,'mid',f=G,parts=D(tail=lambda t:7*sin(t*1.6),jaw=lambda t:2+3*sin(t*.9),fin=lambda t:5*sin(t*1.6+1)),z=-3,rate=30)
    s.put('sperm-whale',0,0,250,'mid',f=lambda t:D(x=mix(4300,560,lin(0,12,t)),y=1090+30*sin(t*1.5+1),turn=6*sin(t*1.5+2)),parts=D(tail=lambda t:7*sin(t*3.2),jaw=lambda t:2+4*sin(t*2),fin=lambda t:5*sin(t*3)),z=-2,rate=30,name='calf')
    s.put('whale',0,0,190,'mid',f=lambda t:D(x=mix(2700,1300,lin(0,12,t)),y=330+20*sin(t*.7+3),turn=2*sin(t*.7)),parts=D(tail=lambda t:12*sin(t*1.5)),z=-9,depth=.4)
    for i,(x,y,h,z,v,f_) in enumerate(((600,840,420,-5,16,0),(2300,300,380,-6,-14,1),(1500,1050,360,-1,22,1),(2700,960,420,-1,-26,0))):
        s.put('cloud-hollar',x,y,h*.7,'mid',f=(lambda v:lambda t:D(x=v*t))(v),z=z,flip=bool(f_),depth=.5)
    # it blows, and it rains on one person
    q0=6.2;blow=lambda t:ss(q0,q0+.25,t)*(1-ss(q0+.9,q0+1.5,t));bm=mask('sperm-whale');k=640/(bm[3]-bm[1])
    s.put('geyser',0,0,640,f=lambda t:(lambda q:D(x=q[0],y=q[1],sy=max(.02,blow(t)*(1+.05*sin(t*30))),sx=1.2,turn=-8,show=q0<t<q0+1.5))(on(0,0,G(t),-.43*(bm[2]-bm[0])*k,-.42*640)),z=-4,rate=30)
    r=random.Random(5)
    for i in range(34):
        t0=q0+1.0+i*.055;x=r.uniform(640,1500);s.put('photo-bubble',x,-100,r.uniform(55,115),'mid',f=(lambda t0:lambda t:(lambda u:D(y=700*u+1300*u*u,sy=1.7,sx=.7,show=0<=t-t0 and 700*u+1300*u*u<1330+90*sin(x)))(max(0,t-t0)))(t0),z=5,rate=30)
    s.put('umbrella-lady',1080,2330,1180,f=lambda t:D(y=1250*(1-ss(3.0,4.2,t))-26*spring(t-4.2,1.2,2)+10*sin(t*1.5)-12*abs(sin(t*20))*(q0+1.4<t<q0+3.6)*.5,turn=2*sin(t*1.1)),parts=D(head=lambda t:-3*ss(5,5.6,t)),z=6,rate=30)
    s.cam=lambda t:(1440,mix(960,1080,ss(2.5,4.5,t)),mix(1.18,1,ss(2.5,4.5,t)));s.save()
@shot
def rocket_mouth():
    s=Shot('rocket-mouth',10.5,.1,(12,100));b=.6;g=4.2;out=7.8
    s.bg('night-stars',quiet=False,depth=.1,scale=1.8);q=list(s.cast[-1]['_']);q[0]+=1120;q[1]+=560;s.cast[-1]['_']=tuple(q)
    # the mouth of the sky opens for the rocket, shuts, chews, and is sorry
    def op(t):
        v=mix(.05,1,ss(1.8,3.0,t))*(1-.93*ss(g,g+.16,t))
        v+=.16*abs(sin((t-g)*pi/b))*(g+.5<t<g+2.6)
        return v+.6*ss(out-.12,out+.05,t)*(1-ss(out+.7,out+1.1,t))
    s.put('open-mouth',1950,980,1500,'mid',f=lambda t:D(sy=max(.05,op(t)),sx=1+.22*(1-min(1,op(t))),s=ss(.9,1.5,t)*.999+.001,x=10*sin(t*1.4)+(22*sin((t-g)*pi/b*1.0) if g+.5<t<g+2.6 else 0),show=t>.9),z=0,rate=30)
    R0=lambda t:D(x=mix(-700,1980,lin(0,g+.05,t)**1.25),y=mix(1900,1010,lin(0,g+.05,t))+14*sin(t*5),turn=78,s=mix(1.25,.45,ss(1.5,g,t)),show=t<g+.06)
    s.put('rocketship',0,0,1050,'mid',f=R0,z=2,rate=30)
    for i in range(16):
        t0=.1+i*.25
        def f(t,t0=t0,i=i):
            u=max(0,t-t0);p=R0(t0);return D(x=p['x']-470*p['s'],y=p['y']+130*p['s']+30*u,s=(.25+.5*u)*p['s']*(1-ss(.9,1.6,u))+.01,turn=70+40*sin(i),show=0<=t-t0<1.6)
        s.put('photo-smoke-billow',0,0,420,'mid',f=f,z=1,rate=30)
    # it gives one of them back
    s.put('astronaut',0,0,900,'mid',f=lambda t:(lambda u:D(x=mix(1950,820,1-math.exp(-1.5*u)),y=mix(980,1080,ss(0,2.5,u))-120*sin(pi*lin(0,1.3,u)),turn=-300*(1-math.exp(-1.1*u))+290+7*sin(t),s=mix(.12,1,1-math.exp(-2*u)),show=t>out))(max(0,t-out)),z=3,rate=30)
    for i in range(5):
        s.put('star-shaded',1950,980,110,'mid',f=(lambda i:lambda t:(lambda u:D(x=-900*u*cos(i*.5-1),y=900*u*sin(i*.5-1),turn=400*u,s=max(.01,1-u),show=0<=t-out<1))(clamp(t-out)))(i),z=2,rate=30)
    s.cam=lambda t:(1440+14*math.exp(-6*max(0,t-g))*sin(60*(t-g))*(t>g),1080,mix(1.0,1.05,ss(g,out,t)));s.save()

@shot
def look_behind():
    s=Shot('look-behind',10.5,.6,(64,72));b=60/72
    s.bg('sky-cloud',quiet=False,depth=.12,scale=1.2)
    s.put('ocean-liner',0,0,430,(.5,.9),f=lambda t:D(x=mix(2650,2150,lin(0,10.5,t)),y=1400+12*sin(t*1.5),turn=2*sin(t*1.5+1),s=mix(.7,1,lin(0,10.5,t))),z=-6,rate=30)
    # the fish comes up behind, looks where the sailor looks
    up=lambda t:ss(2.6,4.4,t)*(1-ss(8.6,9.2,t))
    s.put('photo-fish-front',1050,1150,1900,'mid',f=lambda t:D(y=2100*(1-up(t))+20*sin(t*1.7),x=170*ss(5.4,6.0,t)*(1-ss(7.0,7.3,t)),turn=11*ss(5.4,6.0,t)*(1-ss(7.0,7.3,t))+1.5*sin(t*1.7),sx=1+.025*sin(t*3)),z=-3,rate=30)
    for i,(x,h,t0) in enumerate(((560,520,2.95),(1500,560,3.05),(1050,640,3.2),(900,620,8.95),(1300,560,9.05))):splash(s,('splash-crown','splash-burst','splash-open-crown')[i%3],x,1640,h,t0,z=-1)
    for i,(n,w,y,z) in enumerate((('sea-swell',4200,1330,-5),('sea-hollar',4000,1530,-2),('photo-sea-gale',4300,1730,1))):
        wide(s,n,w,y,f=sea(b,i,60+20*i,12+6*i),z=z,depth=(.8,1,1.1)[i],rate=30)
    # the sailor feels a drop, looks, and looks again at the sea
    boat=lambda t:D(x=14*sin(t*1.3),y=20*sin(t*1.9)+40*spring(t-3.1,1,1.2)+70*spring(t-9.1,1,1.3),turn=3*sin(t*1.9+1)+6*spring(t-9.1,1,1.2))
    back=lambda t:7.25<t<8.4
    s.put('sailor-telescope',0,0,760,f=lambda t:(lambda g,p:D(x=p[0],y=p[1],turn=g['turn'],sx=-1 if back(t) else 1,sy=1+.12*spring(t-7.25,3,3)+.08*spring(t-8.4,3,3)))(boat(t),on(1330,1880,boat(t),0,-150)),z=3,rate=30)
    s.put('rowboat',1330,1880,420,'mid',f=boat,z=4,rate=30)
    wide(s,'photo-sea-waves',3700,1930,f=sea(b,3,90,16),z=5,depth=1.2,rate=30)
    s.cam=lambda t:(mix(1560,1440,ss(2.4,4.4,t)),mix(1420,1080,ss(2.4,4.4,t)),mix(1.4,1,ss(2.4,4.4,t)));s.save()

@shot
def sky_wheel():
    s=Shot('sky-wheel',11.5,.6,(23,88));b=60/88
    s.bg('ridge-fog',quiet=False,depth=.12,scale=1.16)
    # a big wheel turns the sky: a day, a night, a day, too fast, stuck
    T=[(0,0),(b*2,0),(b*3,60),(b*4,60),(b*5,120),(b*6,120),(b*7,180),(b*8,180),(b*9,240),(b*10,300),(b*13,1080+150),(b*13+.12,1080+138),(11.5,1080+140)]
    def A(t):
        for (a,x),(c,y) in zip(T,T[1:]):
            if a<=t<=c:return mix(x,y,ss(a,c,t) if y-x<500 else lin(a,c,t)**1.2)
        return T[-1][1]
    PX,PY_,RR=1440,1650,1180;st=b*13
    for k,(n,h) in enumerate((('sun-face',760),('moon-face',560),('photo-sun-badge',560),('photo-moon-full',520))):
        def f(t,k=k):
            a=math.radians(A(t)*.75+k*90-90);wob=16*spring(t-st,1.2,1.6)
            return D(x=PX+RR*cos(a),y=PY_+RR*sin(a)+(1700*ss(st+1.1+.12*k,st+1.9+.12*k,t)**2 if 0 else 0),turn=wob+6*sin(t*1.3+k))
        s.put(n,0,0,h,'mid',f=f,z=-6,rate=30)
    s.put('ships-wheel',PX,PY_+150,1250,'mid',f=lambda t:D(turn=A(t)+9*spring(t-st,2,2.2)),z=3,rate=30)
    # the hand that turns it
    s.put('giant-hand',2170,2260,1150,f=lambda t:D(y=1300*(1-ss(.5,1.1,t))+1500*ss(st+.5,st+1.0,t),turn=-10+16*sin(A(t)*pi/60)*(t<b*10)+3*sin(t*2)),z=4,rate=30)
    s.put('goose',560,2130,520,f=lambda t:D(y=-90*sin(pi*lin(st,st+.35,t))),parts={p:(lambda t:10*sin(t*2)) for p in pn('goose') if p=='head'},z=2,flip=True,rate=30)
    s.cam=lambda t:(1440+20*math.exp(-6*max(0,t-st))*sin(60*(t-st))*(t>st),1080,1);s.save()
if os.environ.get('WIN'):  # WIN=a,b : only that window, as scenes/shot-zz1-NAME (for a cheap sheet of 12 frames)
    A0,B0=map(float,os.environ['WIN'].split(','));_save=Shot.save
    def save(s):
        sh=lambda g:(lambda t:g(A0+t));s.name='zz1-'+s.name;s.L=B0-A0;s.cam=sh(s.cam);s.cuts=[c-A0 for c in s.cuts if A0<c<B0];s.d['length']=s.L;s.d.pop('music',None)
        for m in s.cast:
            q=list(m['_']);q[4]=sh(q[4]);q[5]={p:({**f,'f':sh(f['f'])} if isinstance(f,dict) else sh(f)) for p,f in q[5].items()};m['_']=tuple(q)
        _save(s)
    Shot.save=save
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

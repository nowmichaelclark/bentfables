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

def early(s,d):
    """Start the shot d seconds later in its own clock: all motion, all parts and the camera."""
    sh=lambda f:(lambda t:f(t+d))
    for m in s.cast:
        a=list(m['_']);a[4]=sh(a[4]);a[5]={k:({**v,'f':sh(v['f'])} if isinstance(v,dict) and 'f' in v else sh(v) if callable(v) else v) for k,v in a[5].items()};m['_']=tuple(a)
    s.cam=sh(s.cam)
@shot
def dolphin_leap():
    s=Shot('dolphin-leap',11,.5,(47,104));b=60/104
    s.bg('sky-dusk',quiet=False,depth=.12,scale=1.18)
    H=[(1.3,1760,470),(2.7,1010,470),(4.1,1830,440),(5.4,1100,1680)]
    def sun(t):
        g=2300
        if t<H[0][0]:return D(x=1760,y=470+14*sin(t*2.2),turn=6*sin(t*1.5))
        for (t0,x0,y0),(t1,x1,y1) in zip(H,H[1:]):
            if t<=t1:
                u=(t-t0)/(t1-t0);T=t1-t0;y=mix(y0,y1,u)-g*T*T/2*u*(1-u)*.62
                d=-1 if x1<x0 else 1;q=(t-t0);return D(x=mix(x0,x1,u),y=y,turn=d*430*u,sy=1-.28*math.exp(-9*q)*cos(q*22),sx=1+.2*math.exp(-9*q)*cos(q*22))
        r=ss(7.6,9.2,t);return D(x=1440,y=mix(1900,880,r)-26*spring(t-9.2,1,1.8),turn=-14+8*sin(t*1.6)*r,show=t<5.6 or t>7.4)
    s.put('sun-woodcut',0,0,560,'mid',f=sun,z=-9,rate=30)
    def leap(th,hx,hy,d,h,v=760,a=1750):
        def f(t):
            u=t-th;x=hx+d*v*u+d*-60;y=hy+h*.42+262+a*u*u;an=math.degrees(math.atan2(-2*a*u,v))
            return D(x=x,y=y,turn=(-d)*clamp(an,-62,62)*.95,show=abs(u)<.95)
        return f
    for i,(t0,x0,y0) in enumerate(H[:3]):
        d=-1 if i%2==0 else 1
        s.put('dolphin',0,0,900,'mid',f=leap(t0,x0,y0,d,900),parts=D(tail=(lambda t0:lambda t:20*sin((t-t0)*9))(t0),rear=(lambda t0:lambda t:10*sin((t-t0)*9+.7))(t0),flipper=(lambda t0:lambda t:14*sin((t-t0)*6))(t0)),z=-6,flip=d>0,rate=30)
        for e,(n,h) in ((-.72,('splash-wing',560)),(.72,('splash-burst',600))):
            splash(s,n,x0+d*760*e-d*60,1600,h,t0+e,z=-4,flip=(d>0)!=(e>0),dx=d*90)
    # the third one waits for a sun that falls on its head
    splash(s,'splash-crown',1100,1640,760,5.4,z=-4,L=1.4);splash(s,'splash-open-crown',820,1650,420,5.55,z=-3);splash(s,'splash-fan',1420,1650,400,5.55,z=-3,flip=False)
    for i in range(3):
        t0=5.9+.45*i
        s.put('photo-smoke-billow',1100+130*(i-1),1500,560,'foot',f=(lambda t0,i:lambda t:(lambda u:D(y=-420*u,x=70*sin(2*u+i),turn=12*sin(u*2+i),s=(.3+.55*u)*(1-ss(1.3,2.1,u))+.01,show=0<=t-t0<2.1))(max(0,t-t0)))(t0,i),z=-11+i%2)
    # up again on two noses
    for d in(-1,1):
        s.put('dolphin-side',1440+d*520,1530,390,'mid',f=(lambda d:lambda t:D(y=mix(420,0,ss(7.5,8.8,t))+18*sin(t*3+d),turn=(1 if d>0 else -1)*(38+4*sin(t*2.4+d)),show=t>7.3))(d),parts=D(tail=lambda t:16*sin(t*6)),z=-5,flip=d<0)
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
    s=Shot('creek-catfish',11.6,.2,(31,92));r=random.Random(4)
    s.bg('deep-water',quiet=False,depth=.2,scale=2.5);q=list(s.cast[-1]['_']);q[1]-=1350;q[0]-=2050;s.cast[-1]['_']=tuple(q)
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
            u=ss(form(i),form(i)+1.0,t);sx=2800-600*t+ox if t<3 else 1000+ox-120*(t-3)
            x0=sx+20*sin(t*3+ph);y0=1050+oy+40*sin(t*2+ph)
            jaw=(1 if py>0 else -1)*70*bite(t)*max(0,(px-250)/500) if px>250 else 0
            x1=CX+px+hunt(t)*.42+9*sin(t*2+ph)-520*ss(8.3,9.5,t);y1=CY+py+jaw+22*sin(t*2.4-px*.004)+9*sin(t*2.7+ph)
            tn=ss(form(i)+.35,form(i)+.75,t)
            w=ss(9.0+.0*i,9.75,t);return D(x=mix(x0,x1,u)+170*sin(pi*u)*(1 if i%2 else -1)+w*w*(900+4.2*px+1500),y=mix(y0,y1,u)+w*w*(6.5*py+(500 if py>0 else -500)),sx=(1-2*tn) if abs(1-2*tn)>.08 else .08,turn=5*sin(t*4+ph)*(1-u))
        s.put('dace',0,0,82,'mid',f=f,parts=D(tail=(lambda ph:lambda t:10*sin(t*11+ph))(ph)),z=2,rate=15)
    # the eye comes late
    ex,ey=360,-150
    def eye(t):
        x1=CX+ex+hunt(t)*.42-520*ss(8.3,9.5,t);y1=CY+ey+22*sin(t*2.4-ex*.004);u=ss(4.1,4.9,t)
        g=max(0,t-10.0);return D(sy=1-.92*sin(pi*lin(10.05,10.35,t)),x=mix(3100-420*0,x1,u) if t<9 else x1,y=mix(300,y1,u)-140*sin(pi*u)+420*max(0,t-10.45)**2,turn=360*u if u<1 else 14*sin(t*3))
    s.put('photo-moon-full',0,0,200,'mid',f=eye,z=4,rate=30)
    # the catfish hunts, stops, and thinks again
    def cat(t):
        x=path([(0,4300),(1.2,3700),(3.6,2330),(4.6,2280),(6.0,2330),(6.3,2250),(7.3,4300)],t)[0]
        tn=ss(6.15,6.35,t);k=1-2*tn;return D(x=x,y=1080+24*sin(t*1.8),sx=k if abs(k)>.1 else .1,turn=3*sin(t*2.2)+10*spring(t-5.0,1.8,2),sy=1-.12*spring(t-5.05,3,3))
    s.put('bullhead',0,0,430,'mid',f=cat,flip=True,parts=D(tail=lambda t:9*sin(t*(9 if t<3.4 or t>6.1 else 3)),fin=lambda t:9*sin(t*5)),z=3,rate=30)
    s.put('shark',0,0,1500,'mid',f=lambda t:D(x=mix(-2300,60,ss(8.3,9.5,t))+60*max(0,t-9.5),y=1130+20*sin(t*2),turn=2*sin(t*2),show=t>8.2),flip=True,parts=D(tail=lambda t:6*sin(t*5)),z=5,rate=30)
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
    hop=b*3;grab=3.4*hop;END=5.0*hop
    s.put('octopus',1440,2130,1400,f=lambda t:D(turn=3.5*sin(pi*t/b/2)*(1-ss(END+1.6,END+2,t)),sy=1-.04*abs(sin(pi*t/b))+.06*spring(t-grab,1.6,2),sx=1+.03*abs(sin(pi*t/b))),parts={f'arm_{i}':(lambda i:lambda t:8*sin(pi*t/b/(1 if i%2 else 2)+i*1.3))(i) for i in range(1,9)},z=0,rate=30)
    it=[('anvil',250),('sun-woodcut',330),('teapot',300),('photo-pumpkin-round',290),(None,300)];n=5
    L,Rr=(500,1080),(2380,1080)
    stack=[(0,-50),(1,-230),(2,-440),(3,-620),(4,-800)]
    def arc(t,i):
        def go(t):
            u=t/hop+i*2/n;j=math.floor(u);v=u-j;A,B=(L,Rr) if j%2==0 else (Rr,L)
            return mix(A[0],B[0],v),A[1]-4*(840 if j%2==0 else 330)*v*(1-v),v
        # its last throw ends on the head of the octopus
        tl=(math.ceil(END/hop+i*2/n)-i*2/n)*hop
        if t<=tl:return (*go(t),0)
        w=lin(tl,tl+.55,t);x,y,_=go(tl);k=rank[i];ty=880-sum(H[m]*.56 for m in order[:k])-H[i]*.28
        sw=(t-tl)*0+34*sin(t*3.1)*(k+1)/5*(w>=1)
        return mix(x,1420,w)+sw,mix(y,ty,w)-4*260*w*(1-w)+26*spring(t-tl-.55,2,4),w,w
    H=[230,300,240,280,150];tls=[(math.ceil(END/hop+i*2/n)-i*2/n)*hop for i in range(5)];order=sorted(range(5),key=lambda i:tls[i]);rank={i:k for k,i in enumerate(order)}
    for i,(k,h) in enumerate(it):
        if not k:continue
        def f(t,i=i):
            x,y,v,w=arc(t,i);q=min(t,tls[i]);a=(q*170+i*70)*(1 if i%2 else -1);z=round(a/360)*360
            return D(x=x,y=y,turn=mix(a,z,w)+(3*sin(t*3.1+i) if w else 0),s=1-.26*w)
        s.put(k,0,0,h,'mid',f=f,z=4,rate=30)
    # the diver looks too closely
    def div(t):
        if t<grab:
            u=lin(1.2,grab,t);return D(x=mix(3500,2380,u**.8),y=mix(420,1080,u*u)+20*sin(t*3)*(1-u),turn=-6+4*sin(t*2))
        x,y,v,w=arc(t,4);a=-200*(min(t,tls[4])-grab)/1.0;z=round(a/360)*360;return D(x=x,y=y,turn=mix(a,z,w),s=1-.2*w)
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
    s.put('photo-stone-house',0,0,620,f=ride(150,-215),z=3);s.put('winter-tree',0,0,560,f=ride(500,-120,2,1),z=2);s.put('fence-poles',0,0,120,f=ride(120,-120,1,2),z=4)
    hx,hy=150+262,-215-600
    for i in range(8):
        t0=-1+i*1.4
        def f(t,t0=t0,i=i):
            u=max(0,t-t0);X,Y=on(TX,TY,T(max(0,t0)),hx,hy);return D(x=X+150*u+30*sin(u*2+i),y=Y-90*u-20,turn=18*u,s=(.25+.32*u)*(1-ss(2.2,3.4,u))+.01,show=t>=t0 and u<3.4)
        s.put('cloud-hollar',0,0,170,'foot',f=f,z=-3)
    # the moon turns its face to look, a comet goes by
    s.put('photo-moon-gibbous',560,470,480,'mid',f=lambda t:D(x=20*t,turn=-8+3*sin(t)),z=-8,depth=.3)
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
        u=t-7.7
        if t>9.7:return D(x=mix(3400,-900,lin(9.7,11.6,t)),y=520+40*sin(t*3),turn=-1440+3*sin(t*7))
        return D(x=CX-1500*u,y=CY-790-120*u,turn=-1440+3*sin(t*7))
    s.put('bi-plane',0,0,330,'mid',f=plane,z=3,rate=30)
    def moon(t):
        a=-360*path([(0,0),(1.8,0),(4.2,.86),(5.8,1.86),(7.0,2.86),(8.0,4.1),(9.0,4.9),(9.4,5.03)],t,False)[0]
        w=ss(7.8,8.4,t);y=0
        if t>9.3:u=t-9.3;y=2600*u*u
        r=ss(10.0,10.4,t)
        if t>9.95:y=mix(1750,480,r);a=22*sin((t-10)*7)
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
            q0=min(t,stop);a=40*q0+180*i+30;d=690-120*ss(1.6,2.6,t)
            for q in cl:d+=-170*sin(pi*lin(q-.18,q+.1,t))+90*sin(pi*lin(q+.1,q+.5,t))
            a0=math.radians(a);x,y=d*sin(a0),-d*cos(a0);tn=a+180+9*sin(2*pi*q0/b/2)
            if t>stop:
                look=ss(6.4,6.7,t);u=max(0,t-7.0-.2*i);e=u*u*2600+300*u
                tn0=tn;away=90 if i==0 else 118  # turn to face the pan at the right, then leave tail first
                d_=(away-tn0+180)%360-180;tn=tn0+d_*look
                h=math.radians(tn);x-=e*sin(h);y+=e*cos(h);tn+=5*sin(t*30)*ss(7.2,7.5,t)
            return D(x=x-260*ss(6.0,6.6,t)*0,y=y,turn=tn)
        return f
    sn=lambda i,k:lambda t:(8 if i else -8)*(sin(2*pi*t/b/2+k) if t<stop else (-1 if t<7.3 else sin(t*26)))
    for i in range(2):s.put('crawfish',1250,1080,1180,'mid',f=fight(i),parts=D(claw_left=sn(0,i),claw_right=sn(1,i),tail=lambda t:(8 if t<stop else 3)*sin(t*(5 if t<7.0 else 24))),z=3,rate=30)
    k=0
    for q in cl:
        for i in range(7):
            k+=1;a=2*pi*i/7+q;s.put('star-shaded',1250,1080,110+40*(i%3),'mid',f=(lambda a,q:lambda t:(lambda u:D(x=(80+1300*u)*cos(a),y=(80+1300*u)*sin(a),turn=500*u,s=max(.01,1-2.1*u),show=0<=t-q<.45))(clamp(t-q,0,.46)))(a,q),z=8,rate=30)
    # a big one comes; it is not afraid of two, but of the smallest
    BX,BY=2790,1130;run=10.0
    big=lambda t:D(x=2300*(1-ss(5.95,6.35,t))-60*spring(t-6.35,1.6,3)+3600*lin(run,run+1.0,t)**2+70*ss(9.1,9.5,t),y=10*sin(t*2),turn=-90+3*sin(t*3)*(t<8.9)+4*sin(t*40)*(t>9.3))
    s.put('langoustine',BX,BY,2500,'mid',f=big,z=6,rate=30)
    tiny=lambda t:(lambda u:D(x=mix(-300,1180,u)+60*sin(pi*lin(9.0,9.15,t))+60*sin(pi*lin(9.4,9.55,t))+300*ss(run+.1,run+1.1,t),y=mix(1500,1160,u),turn=78+14*u+9*sin(t*24)*(u<1)))(lin(7.9,8.9,t))
    s.put('crawfish',0,0,420,'mid',f=lambda t:{**tiny(t),'show':t>7.8},parts=D(claw_left=lambda t:-14*abs(sin((t-9)*pi/b)),claw_right=lambda t:14*abs(sin((t-9)*pi/b))),z=7,rate=30)
    s.cam=lambda t:(mix(1250,1440,ss(5.8,6.4,t)),mix(1080,1160,ss(5.8,6.4,t)),mix(mix(1.0,1.22,ss(0,2.4,t)),1.1,ss(5.8,6.4,t))+.035*sum(math.exp(-8*(t-q)) for q in cl if t>=q));s.save()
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
    L=[(4.5,700,'photo-lightning'),(5.5,2270,'photo-lightning-tree'),(6.25,350,'photo-lightning-tree'),(st,1370,'photo-lightning')]
    for i,(q,x,n) in enumerate(L):
        s.put(n,x,560,1350 if i<3 else 760,'top',f=(lambda q:lambda t:D(show=q<=t<q+.1 or q+.17<=t<q+.33,sx=1 if t<q+.14 else -1.1))(q),z=-1 if i<3 else 4,rate=30)
    # it hits a haystack, and then the organ
    s.put('haystack',2270,1940,560,f=lambda t:D(show=t<5.5,sy=1),z=-1);s.put('goose',2270,1420,430,f=lambda t:D(show=t<5.5,turn=3*sin(pi*t/b/2)),parts=D(head=lambda t:12*sin(pi*t/b/2)),z=-2,rate=30)
    s.put('roast-turkey',2270,1950,420,f=lambda t:D(show=t>=5.5,sy=1+.4*spring(t-5.5,2.2,3)),z=-1,rate=30)
    for i,(x,y,t0,h) in enumerate(((2270,1800,5.55,560),(2350,1850,5.65,420),(1330,1240,st+.05,620),(1250,1300,st+.2,460),(1400,1200,st+.35,500),(1300,1200,st+1.0,380))):
        s.put('photo-smoke-billow',x,y,h,'foot',f=(lambda t0,i:lambda t:(lambda u:D(y=-330*u,x=60*sin(2*u+i),turn=10*sin(u+i),s=(.25+.7*(1-math.exp(-3*u)))*(1-ss(1.2,2.2,u))+.01,show=0<=t-t0<2.2))(max(0,t-t0)))(t0,i),z=5,rate=30)
    s.put('sun-woodcut',2050,560,640,'mid',f=lambda t:D(y=1300*(1-ss(8.7,9.5,t))-70*spring(t-9.5,1.4,2),turn=14*sin((t-9)*2.2),show=t>8.6),z=-12,rate=30)
    s.put('photo-stone-wall',1440,2290,330,z=6,depth=1.2) if 0 else None
    wide(s,'fence-poles',1900,1880,x=300,z=7,depth=1.25);wide(s,'fence-poles',1900,1880,x=2800,z=7,depth=1.25)
    s.cam=lambda t:(1440+16*sum(math.exp(-7*(t-q))*sin(65*(t-q)) for q,_,_ in L if t>=q),1080,mix(1.0,1.18,ss(st+.4,st+1.2,t)*(1-ss(8.3,9.2,t))));s.save()

@shot
def cloud_shark():
    s=Shot('cloud-shark',10.6,.6,(83,100));b=.6;J=5.0;BT=J+.37
    s.bg('sky-dusk',quiet=True,depth=.12,scale=1.2)
    # the airship goes its way
    SW=900/ (mask('shark')[3]-mask('shark')[1])
    # only the fin shows above the clouds
    s.put('shark',0,0,760,'mid',f=lambda t:D(x=path([(0,3300),(3.3,1800),(4.0,1600)],t,False)[0],y=1890+18*sin(t*2)+700*ss(3.3,4.0,t),turn=-12*ss(3.3,4.0,t),show=t<4.1),z=-2,rate=30)
    def big(t):
        u=t-J;y=1500-1150*sin(pi*clamp(u/1.9))**.8 if 0<u<1.9 else 0
        return D(x=1500-60*u,y=3000-2450*sin(pi*clamp(u/2.1)),turn=mix(86,96,u) if u<1.05 else mix(91,-40,ss(1.05,2.1,u)),show=0<u<2.1)
    # it takes the airship across its mouth, as a dog takes a stick
    def A(t):
        if t<BT:return D(x=mix(2950,1420,lin(0,BT,t)),y=800+22*sin(t*1.4),turn=1.6*sin(t*1.4+1)-4*ss(4.0,4.6,t))
        g=big(t);p=on(0,0,g,-720,85);q=big(BT);p0=on(0,0,q,-720,85);v=ss(BT,BT+.12,t)
        return D(x=mix(1420,p[0],v),y=mix(800,p[1],v),turn=g.get('turn',0)-q['turn']+9*spring(t-BT,2.6,3)-4,sx=1-.1*v,show=t<J+2.05)
    s.put('dirigible',0,0,240,'mid',f=A,z=-3,rate=30)
    s.put('shark',0,0,1150,(.28,.5),f=big,parts={p['name']:(lambda t:9*sin(t*16)) for p in json.load(open(R+'assets/shark/shark.rig.json'))['parts'] if 'parent' in p},z=-2,rate=30,name='bigshark')
    x_={};pulse_=lambda u,d:(lambda v:math.exp(-3.2*v)*sin(7*v)*math.exp(-d/900) if v>0 else 0)(u-d/2600)
    # clouds are its sea, and the jump goes through them as a wave
    for row,(y,h,z,dp,xs) in enumerate(((1900,520,-6,.8,(300,1500,2800)),(2130,640,-4,.9,(-150,1000,2200,3200)),(2480,760,2,1.1,(250,1650,3000)),(2660,760,5,1.25,(-350,950,2350)))):
        for i,x in enumerate(xs):
            pass
        # one copy lies over the cut side of the next; every second row looks the other way
        fl=row%2==1;q=random.Random(row*5+2);x=-900 if not fl else 3800;i=0
        while (x<3900 if not fl else x>-1000):
            hh=h*q.uniform(.95,1.45);cw=hh*1500/904;tw=q.uniform(-9,9)
            s.put('photo-cloud-big',x,y+q.uniform(20,130),hh,'foot',f=(lambda i,row,tw,wx:lambda t:D(x=40*sin(t*.6+i*.5+row*2)+(-1)**row*9*t,y=14*sin(t*1.2+i*1.9+row)-60*pulse_(t-J,abs(x_[(row,i)]-1480))-45*pulse_(t-J-1.75,abs(x_[(row,i)]-1300)),turn=tw,sx=wx))(i,row,tw,q.uniform(1.0,1.35)),z=z,flip=fl,depth=dp,name=f'c{row}-{i}');x_[(row,i)]=x
            x+=(-1 if fl else 1)*cw*q.uniform(.42,.66);i+=1
    for i in range(10):
        t0=(J+.05 if i<5 else J+1.85)+.04*(i%5);d=(-1)**i;s.put('photo-smoke-billow',1480+d*(120+60*(i%5)),1760,520+40*(i%3),'foot',f=(lambda t0,d,i:lambda t:(lambda u:D(x=d*520*(1-math.exp(-2*u)),y=-760*u+760*u*u,turn=d*(30+60*u),s=(.35+.6*min(1,2.5*u))*(1-ss(.8,1.4,u))+.01,show=0<=t-t0<1.4))(max(0,t-t0)))(t0,d,i),z=3,rate=30)
    # one passenger was ready for this
    s.put('parachutist',1080,0,620,'top',f=lambda t:(lambda u:D(x=-60*sin(u*1.7),y=-700+(430*u if u<2.9 else 1247+60*(u-2.9)),turn=9*sin(u*1.7+1.2)))(max(0,t-6.7)),parts=D(body_man=lambda t:6*sin(t*1.7) if t<9.2 else 6*sin(t*17)),z=-2,rate=30)
    # and the fin comes back
    s.put('shark',0,0,760,'mid',f=lambda t:D(x=mix(3500,1500,ss(7.6,10.9,t)),y=1890+18*sin(t*2)+600*(1-ss(7.6,8.2,t)),show=t>7.6),z=-2,rate=30,name='fin2')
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
    s=Shot('moon-bites',10.2,.1,(55,90));b=60/90
    s.bg('night-stars',quiet=False,depth=.12,scale=1.18)
    bt=[b*3,b*5,b*7,b*9];MX,MY,MH=930,520,760
    ph=['photo-moon-full','photo-moon-gibbous','photo-moon-half','photo-moon-crescent']
    for i,n in enumerate(ph):
        a=-9 if i==0 else bt[i-1];e=bt[i];bb=mask(n);full=mask(ph[0]);x=MX-(0 if i==0 else (1-(bb[2]-bb[0])/(bb[3]-bb[1]))*MH/2)*1
        s.put(n,x,MY,MH,'mid',f=(lambda a,e,i:lambda t:D(show=a<=t<e,turn=2*sin(t*1.2)+7*spring(t-a,2.4,2.5)*(i>0),x=-34*math.exp(-6*(t-a))*(i>0)))(a,e,i),flip=i>0,z=-6,rate=30)
    lun=lambda t:sum(ss(q-.3,q-.02,t)*(1-ss(q+.08,q+.45,t)) for q in bt)
    chew=lambda t:sum(sin((t-q)*22)*(q+.35<t<q+1.2) for q in bt)
    hic=8.35;h1=7.45;puff=lambda t:.06*ss(bt[3],bt[3]+.6,t)*(1-ss(hic,hic+.1,t))+.05*ss(h1-.3,h1,t)*(1-ss(h1,h1+.2,t))+.05*ss(hic-.4,hic-.05,t)*(1-ss(hic,hic+.1,t))
    fx=lambda t:-max(0,go(t)-330);hp=lambda t:sum(sin(pi*lin(q-.36,q-.05,t))+sin(pi*lin(q+.16,q+.5,t)) for i,q in enumerate(bt) if 1440-ed[i]>340)
    ed=[]
    for n in ph:
        bb=mask(n);w=MH*(bb[2]-bb[0])/(bb[3]-bb[1]);ed.append((MX-MH/2+w if n!=ph[0] else MX+MH/2)-70)
    ed[3]=MX-MH/2+110
    def go(t):  # how far the mouth has to go: first the neck leans, then the feet step
        return max((((1440-ed[i])*ss(q-.34,q-.02,t)*(1-ss(q+.1,q+.55,t))) for i,q in enumerate(bt)),key=abs)
    s.put('giraffe',2060,2230,2000,(.5,1),flip=True,f=lambda t:D(turn=-math.degrees(min(go(t),330)/1860)+1.2*sin(t*1.1)+3*sin(pi*lin(h1-.3,h1,t))+5*sin(pi*lin(hic-.5,hic-.02,t))+1.5*spring(t-hic-.3,2,3),x=fx(t),y=-95*hp(t)-45*sin(pi*lin(h1,h1+.24,t))-110*sin(pi*lin(hic,hic+.32,t)),sx=1+puff(t),sy=1+.004*chew(t)-.035*sum(spring(t-q,2.4,5) for q in [w+e for i,w in enumerate(bt) for e in(-.05,.5) if 1440-ed[i]>340]+[h1+.24,hic+.32])),parts={p:v for p,v in dict(head=lambda t:5*chew(t)+6*sin(t*.9)*(t>bt[3]+1.3),tail=lambda t:8*sin(t*2.6),neck=lambda t:-6*lun(t)+2*sin(t)).items() if p in pn('giraffe')},z=0,rate=30)
    r=random.Random(3)
    for i,q in enumerate(bt):
        for j in range(6):
            vx=r.uniform(-420,320);vy=r.uniform(-700,-150);s.put('star-shaded',(1310,1190,960,700)[i],470,r.uniform(50,105),'mid',f=(lambda q,vx,vy:lambda t:(lambda u:D(x=vx*u,y=vy*u+1500*u*u,turn=300*u,show=0<=t-q<1.3))(max(0,t-q)))(q,vx,vy),z=2,rate=30)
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
    s=Shot('rocket-mouth',10.6,.1,(12,100));b=.6;g=4.2;out=7.8
    s.bg('night-stars',quiet=False,depth=.1,scale=1.8);q=list(s.cast[-1]['_']);q[0]+=1120;q[1]+=560;s.cast[-1]['_']=tuple(q)
    # the mouth of the sky opens for the rocket, shuts, chews, and is sorry
    def op(t):
        v=mix(.24,1,ss(1.4,2.8,t))*(1-.72*ss(g,g+.16,t))
        v+=.42*abs(sin((t-g)*pi/b))*(g+.35<t<g+3.3)
        return v+.6*ss(out-.12,out+.05,t)*(1-ss(out+.7,out+1.1,t))
    s.put('open-mouth',1950,980,1500,'mid',f=lambda t:D(sy=max(.05,op(t)),sx=1+.22*(1-min(1,op(t))),s=ss(.9,1.5,t)*.999+.001,x=10*sin(t*1.4)+(22*sin((t-g)*pi/b*1.0) if g+.5<t<g+2.6 else 0),show=t>.9),z=0,rate=30)
    R0=lambda t:D(x=mix(420,1980,lin(0,g+.05,t)**1.35),y=mix(1640,1010,lin(0,g+.05,t))+14*sin(t*5),turn=78,s=mix(1.25,.45,ss(1.5,g,t)),show=t<g+.06)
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
    s=Shot('look-behind',10.6,.6,(64,72));b=60/72
    s.bg('sky-cloud',quiet=False,depth=.12,scale=1.2)
    s.put('ocean-liner',0,0,430,(.5,.9),f=lambda t:D(x=mix(2650,2150,lin(0,10.5,t)),y=1400+12*sin(t*1.5),turn=2*sin(t*1.5+1),s=mix(.7,1,lin(0,10.5,t))),z=-6,rate=30)
    # the fish comes up behind, looks where the sailor looks
    up=lambda t:ss(2.2,4.0,t)*(1-ss(7.75,8.3,t))+.62*ss(9.95,10.55,t)
    s.put('photo-fish-front',1050,1150,1900,'mid',f=lambda t:D(y=2100*(1-up(t))+20*sin(t*1.7),x=170*ss(5.0,5.6,t)*(1-ss(6.7,6.95,t)),turn=11*ss(5.0,5.6,t)*(1-ss(6.7,6.95,t))+1.5*sin(t*1.7),sx=1+.025*sin(t*3)),parts=D(fin_l=lambda t:9*sin(t*3.1),fin_r=lambda t:-9*sin(t*3.1+.4)),z=-3,rate=30)
    for i,(x,h,t0) in enumerate(((560,520,2.55),(1500,560,2.65),(1050,640,2.8),(780,620,8.05),(1180,560,8.15))):splash(s,('splash-crown','splash-burst','splash-open-crown')[i%3],x,1640,h,t0,z=-1)
    for i,(n,w,y,z) in enumerate((('sea-swell',4200,1330,-5),('sea-hollar',4000,1530,-2),('photo-sea-gale',4300,1730,1))):
        wide(s,n,w,y,f=sea(b,i,60+20*i,12+6*i),z=z,depth=(.8,1,1.1)[i],rate=30)
    # the sailor feels a drop, looks, and looks again at the sea
    boat=lambda t:D(x=14*sin(t*1.3),y=20*sin(t*1.9)+40*spring(t-2.7,1,1.2)+60*spring(t-8.2,1,1.3)+30*spring(t-10.1,1,1.3),turn=3*sin(t*1.9+1)+5*spring(t-2.7,1,1.3)+6*spring(t-8.2,1,1.2))
    # a slow look back, back to the sea, a thought, and a fast look: gone
    HD=[(0,1),(6.68,1),(6.82,-1),(7.42,-1),(7.56,1),(8.6,1),(8.67,-1),(9.62,-1),(9.76,1),(20,1)]
    def face(t):
        k=path(HD,t)[0];return k if abs(k)>.16 else (.16 if k>=0 else -.16)
    lean=lambda t:5*ss(6.45,6.66,t)*(1-ss(6.68,6.8,t))-7*ss(6.7,6.9,t)*(1-ss(7.42,7.6,t))+9*ss(8.1,8.55,t)*(1-ss(8.6,8.66,t))-14*ss(8.62,8.72,t)*(1-ss(9.5,9.8,t))+4*spring(t-8.72,3,3.5)
    s.put('sailor-telescope',0,0,760,f=lambda t:(lambda g,p:D(x=p[0],y=p[1],turn=g['turn']+lean(t),sx=face(t),sy=1-.05*ss(6.45,6.66,t)*(1-ss(6.68,6.8,t))-.13*ss(8.15,8.5,t)*(1-ss(8.58,8.64,t))+.2*spring(t-8.62,2.6,3)-.05*spring(t-6.82,2.6,4)-.05*spring(t-9.76,2.6,4)))(boat(t),on(1330,1880,boat(t),0,-150)),z=3,rate=30)
    s.put('rowboat',1330,1880,420,'mid',f=boat,z=4,rate=30)
    wide(s,'photo-sea-waves',3700,1930,f=sea(b,3,90,16),z=5,depth=1.2,rate=30)
    s.cam=lambda t:(mix(1560,1440,ss(2.0,4.0,t)),mix(1420,1080,ss(2.0,4.0,t)),mix(1.4,1,ss(2.0,4.0,t)));s.save()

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
    for k,(n,h) in enumerate((('sun-face',760),('moon-face-crescent',600),('photo-sun-badge',560),('photo-moon-full',520))):
        def f(t,k=k):
            a=math.radians(A(t)*.75+k*90-90);wob=16*spring(t-st,1.2,1.6)
            return D(x=PX+RR*cos(a),y=PY_+RR*sin(a)+(1700*ss(st+1.1+.12*k,st+1.9+.12*k,t)**2 if 0 else 0),turn=wob+6*sin(t*1.3+k))
        s.put(n,0,0,h,'mid',f=f,z=-6,rate=30)
    WX,WY=1560,1640;tip=lambda t:(lambda q:(WX+400*cos(q),WY+400*sin(q)))(math.radians(A(t)-60))
    s.put('water-wheel',WX,WY,1500,'mid',f=lambda t:D(turn=A(t)+9*spring(t-st,2,2.2)),z=2,rate=30)
    s.put('column',WX,2400,0,z=-1) if 0 else None
    # one finger behind a spoke turns it all
    def hand(t):
        x,y=tip(min(t,st));u=ss(.2,b*2-.1,t);o=ss(st+.7,st+1.2,t);return D(x=mix(x-1500,x,u)-1900*o+(30*sin(t*45)*(st+.05<t<st+.6)),y=y-30,turn=-7+5*sin(math.radians(A(t)))*(t<st))
    s.put('pointing-hand',0,0,1050,(.97,.2),f=hand,z=4,rate=30)
    s.put('goose',2560,2130,460,f=lambda t:D(y=-90*sin(pi*lin(st,st+.35,t))),z=5,rate=30)
    s.cam=lambda t:(1440+20*math.exp(-6*max(0,t-st))*sin(60*(t-st))*(t>st),1080,1);s.save()
def dust(s,x,y,t0,h=420,z=6):
    for d in(-1,1):s.put('photo-smoke-low',x,y,h*.6,'foot',f=(lambda d:lambda t:(lambda u:D(x=d*620*(1-math.exp(-2.4*u)),y=-60*u,s=(.35+.7*min(1,3*u))*(1-ss(.5,1.1,u))+.01,show=0<=t-t0<1.1))(max(0,t-t0)))(d),z=z,flip=d<0,rate=30)

@shot
def wind_ship():
    s=Shot('wind-ship',11,.6,(73,80));b=.75;hook=3.75;pop=7.5
    s.bg('sky-cloud',quiet=False,depth=.12,scale=1.2)
    gust=lambda t:ss(1.4,1.9,t)*(1-ss(pop+.8,pop+1.3,t))
    puff=lambda t:sum(sin(pi*lin(q-.15,q+.55,t)) for q in(b*2.5,b*6,b*7,b*8,b*9,pop))
    s.put('north-wind',2330,560,1150,'mid',f=lambda t:D(x=1250*(1-ss(.1,1.4,t))+70*(1-gust(t))-60*puff(t)-90*sin(pi*lin(pop+.55,pop+1.05,t))+1900*lin(pop+1.0,pop+2.3,t)**2,y=20*sin(t*1.6)-40*sin(pi*lin(pop+.5,pop+1.1,t))+160*ss(pop+1.0,pop+2.2,t),turn=3*sin(t*1.1)-4*puff(t)-7*sin(pi*lin(pop+.5,pop+1.1,t))+20*ss(pop+1.0,pop+2.1,t),s=1+.09*puff(t)+.05*sin(pi*lin(pop+.5,pop+1.1,t))),z=-4,rate=30)
    LX,LY,LH=1560,1690,1250;lean=lambda t:-3*puff(t)*(t>hook)-7*ss(b*8,pop,t)-1.5*ss(hook,hook+.2,t)
    def ship(t):
        x=mix(2250,820,ss(1.3,hook+.1,t))-60*puff(t)*(t<pop+.2);e=max(0,t-pop)
        return D(x=x-420*e*e-120*e,y=640+30*sin(t*1.7)-150*e*e,turn=4*sin(t*1.7)-7*puff(t)*(t<pop+.4)-6*gust(t))
    def tower(t):
        e=max(0,t-pop);k=ship(t);k0=ship(pop);return D(x=k['x']-k0['x'],y=k['y']-k0['y']+0*e,turn=lean(min(t,pop))+16*sin(e*2.6)*min(1,e)) if e else D(turn=lean(t))
    s.put('lighthouse',LX,LY,LH,(.5,.97),f=tower,z=-2,rate=30)
    s.put('balloon-ship',0,0,900,'mid',f=ship,z=1,rate=30)
    # the anchor swings out and hooks the lamp of the lighthouse
    keel=lambda t:on(0,0,ship(t),60,330)
    def top(t):g=tower(t);return on(LX,LY,g,-90,-LH*.80)
    def anc(t):
        if t<hook:
            u=ss(2.4,hook,t);a=keel(t);c=top(hook);return mix(a[0],c[0],u),mix(a[1]+80,c[1],u)+260*sin(pi*u)
        return top(t)
    def rope(t):
        a=keel(t);c=anc(t);dx,dy=c[0]-a[0],c[1]-a[1]-120;return D(x=a[0],y=a[1],sy=max(.02,math.hypot(dx,dy)/1000),turn=-math.degrees(math.atan2(dx,dy)),show=t>2.4)
    s.rig('rope',[('l',rect(9,1000),.1,(0,0),(4,0),0)],z=0,f=rope,rate=30)
    s.put('anchor',0,0,330,(.5,.04),f=lambda t:(lambda c:D(x=c[0],y=c[1]-120,turn=(30*sin(t*5) if t<hook else 38),show=t>2.4))(anc(t)),z=2,rate=30)
    # the goose on the lamp stays where it was
    fall=9.15;gx,gy=LX,LY-LH*.955
    def goose(t):
        if t<pop:q=on(LX,LY,tower(t),0,-LH*.955);return D(x=q[0],y=q[1],turn=lean(t))
        u=max(0,t-fall);return D(x=gx-90,y=gy+8*sin(t*9)*(t<fall)+1500*u*u,turn=lean(pop)*(1-ss(pop,pop+.3,t)),sy=1-.16*ss(fall-.3,fall-.05,t)*(1-ss(fall-.03,fall+.06,t))+.25*ss(0,.3,u),show=gy+1500*u*u<1800)
    s.put('goose',0,0,300,f=goose,parts=D(head=lambda t:(18*sin((t-pop)*4) if pop+.3<t<fall-.35 else 0)),z=3,rate=30)
    splash(s,'splash-crown',gx-90,1700,420,fall+.83,z=4)
    s.put('goose',gx-90,1690,300,f=lambda t:(lambda u:D(y=420*(1-ss(0,.4,u))-60*spring(u-.3,1.2,2)+14*sin(t*2),turn=4*sin(t*2),show=u>0))(max(0,t-fall-1.15)),parts=D(head=lambda t:14*sin(t*5)),z=4,flip=True,rate=30)
    dust(s,LX,1640,pop,560,0)
    for i,(n,w,y,z) in enumerate((('sea-swell',4200,1440,-3),('sea-hollar',4000,1600,5),('photo-sea-gale',4300,1800,6))):wide(s,n,w,y,f=sea(b,i,50+20*i,12+7*i),z=z,depth=(.8,1,1.1)[i])
    s.cam=lambda t:(1440,1080,mix(1.06,1,ss(1,3,t)));s.save()

@shot
def pull_plug():
    s=Shot('pull-plug',10.8,.6,(52,90));b=60/90;pl=3.6;LD=6.35
    s.bg('field-clouds',quiet=False,depth=.15,scale=1.2)
    dr=lambda t:ss(pl+.4,7.5,t)**1.4;gd=lambda t:min(1,dr(t)/dr(LD))
    # a hand comes down, feels for the plug, and pulls
    HX=1900
    def H(t):
        y=path([(0,-1500),(.3,-1500),(1.5,60),(pl-.7,60),(pl-.2,170),(pl,60),(pl+.6,-560),(pl+1.4,-760),(pl+2.6,-2900)],t)[0];return D(y=y,x=30*sin(t*7)*(1.5<t<pl-.6)+12*sin(t),turn=180+8*sin(t*5)*(1.5<t<pl-.6))
    s.put('giant-hand',HX,560,2350,'mid',f=H,z=1,rate=30)
    # the chain hangs from the fingers, the anchor from the chain
    tipf=lambda t:on(HX,560,H(t),-60,1010) if 0 else (HX-40+H(t)['x'],560+H(t)['y']+1030)
    sw=lambda t:11*sin((t-pl)*3.6)*math.exp(-.25*max(0,t-pl))*(t>pl)
    s.rig('chain',[('c',rect(17,420),.12,(0,0),(8,0),0)]+[(f'k{i}',ell(44,64) if i%2 else ell(24,60),.12,(8,28+i*46),(22,32) if i%2 else (12,30),1,'c') for i in range(9)],z=2,f=lambda t:D(x=tipf(t)[0],y=tipf(t)[1],turn=sw(t),show=t>pl-.3),rate=30)
    s.put('anchor',0,0,640,(.5,.03),f=lambda t:(lambda p,a:D(x=p[0]-410*sin(a),y=p[1]+410*cos(a),turn=sw(t-.12)*1.3,show=t>pl-.3))(tipf(t),math.radians(sw(t))),z=1,rate=30)
    # the water runs round and down the hole
    for i in range(5):
        s.put('water-ripple',1560,1800,300,'mid',f=(lambda i:lambda t:(lambda u:D(s=(.55+1.75*(1-u)**1.3)*(1-ss(.12,.42,dr(t)))+.01,sx=(1 if int(t*9+i)%2 else -1)*1.0,turn=5*sin(t*9+i),y=130*u+700*dr(t)**1.5,show=pl+.6<t<7.4 and dr(t)<.42))(((t-pl)*.9+i/5)%1))(i),z=4+(i%2)*0,rate=30)
    for i,(n,x,h,t0) in enumerate((('splash-crown',HX,560,1.2),('splash-open-crown',HX-90,820,pl),('splash-burst',HX+230,620,pl+.1),('splash-wing',HX-330,520,pl+.1))):splash(s,n,x,1640,h,t0,z=2)
    # everything goes round the hole, and down
    spin=lambda t:ss(pl+.6,pl+1.7,t)*(1-ss(pl+1.6,LD,t))
    def tub(t):
        a=(t-pl-.7)*4.2;k=spin(t);sw=sea(b,1,20,14)(t)
        return D(x=760+k*(560*(1-cos(a))/1.0*.9),y=1560+k*70*sin(a)+sw['y']*(1-gd(t))+430*gd(t)-46*abs(spring(t-LD,1.5,4)),turn=sw['turn']*3*(1-gd(t))+3.5*spring(t-LD,1.6,3)+2.5*spring(t-9.55,2,3))
    s.put('sailor-telescope',0,0,800,f=lambda t:(lambda g,p:D(x=p[0],y=p[1],turn=g['turn'],sx=-1 if (pl+1.2<t<pl+1.95 or 7.9<t<9.75) else 1,sy=1-.16*spring(t-LD,2.4,3)+.10*spring(t-7.9,2.4,3)+.16*spring(t-9.5,2.4,3)))(tub(t),on(0,0,tub(t),0,-60)),z=4,rate=30)
    s.put('bathtub',0,0,470,(.5,.8),f=tub,z=5,rate=30)
    def lin_(t):
        a=(t-pl-.7)*3.4+pi;k=spin(t);return D(x=2380-k*620*(1+cos(a)),y=1360+k*60*sin(a)+10*sin(t*1.6)*(1-gd(t))+330*gd(t),turn=2*sin(t*1.6)*(1-gd(t))-13*lin(LD+.25,LD+.85,t)**2-2.2*abs(spring(t-LD-.85,1.4,3))*-1)
    s.put('ocean-liner',0,0,620,(.5,.93),f=lin_,z=-4,rate=30)
    for i,(n,w,y,z) in enumerate((('sea-swell',4200,1310,-3),('sea-hollar',4000,1520,3),('photo-sea-gale',4300,1740,6))):
        wide(s,n,w,y,f=(lambda i:lambda t:(lambda q:D(x=q['x']+(-1)**i*260*sin((t-pl)*1.5)*spin(t),y=q['y']+(1100-90*i)*dr(t)**(1.15-.1*i),turn=q['turn']))(sea(b,i,60+20*i,13+6*i)(t)))(i),z=z,rate=30)
    dust(s,760,2010,LD,420,7)
    # the last of the sea
    F0=6.75;FL=F0+.6*3+.15  # it flops three times, looks at the tub, and jumps in
    def fish(t):
        n=min(int(max(0,t-F0)/.6),3);v=clamp((t-F0)/.6-n) if n<3 else 0;x=-70*min(t-F0,1.8)
        if t<FL:return D(x=x,y=-230*sin(pi*v)*(.9**n),turn=mix(70,-70,ss(.1,.9,v))*(-1)**n if n<3 else -70-14*ss(FL-.15,FL,t),sy=1,show=t>F0)
        u=(t-FL)/.75;return D(x=mix(x,-640,u),y=mix(0,-190,u)-1080*4*u*(1-u),turn=mix(-84,-250,u),show=u<1)
    s.put('perch',1500,2020,240,'mid',f=fish,parts=D(tail=lambda t:20*sin(t*24)),z=4,rate=30)
    splash(s,'splash-crown',850,1720,420,FL+.72,z=4,L=.9)
    s.cam=lambda t:(1440,1080+16*math.exp(-6*max(0,t-LD))*(t>LD)*sin(50*(t-LD)),1.01);s.save()

@shot
def moon_clock():
    s=Shot('moon-clock',9.8,.1,(61,120));b=.5;R0,R1,sl=2.6,5.0,5.0;s2=9.35
    s.bg('night-lake',quiet=False,depth=.12,scale=1.18)
    ring=lambda t:1 if R0<=t<R1 and ((t-R0)%1.0)<.72 else 0
    def clk(t):
        u=ss(-1.0,2.2,t);y=mix(2350,820,u)
        if t>sl:y=820+1900*lin(sl,sl+.22,t)
        return D(y=y,x=26*sin(t*83)*ring(t),turn=9*sin(t*61)*ring(t)+3*sin(t*1.2),sy=1-.18*lin(sl-.02,sl+.06,t)*(t<sl+.2),show=t<sl+.5)
    s.put('alarm-clock',1440,0,1350,'mid',f=clk,z=-6,rate=30)
    for k in range(3):
        for i in range(8):
            q=R0+k;a=pi+pi*(i+.5)/8;s.put('star-shaded',1440,560,120,'mid',f=(lambda a,q:lambda t:(lambda u:D(x=(560+1100*u)*cos(a),y=(560+900*u)*sin(a)+300,turn=400*u,s=max(.01,1-1.3*u),show=0<=t-q<.75))(clamp(t-q,0,.75)))(a,q),z=-7,rate=30)
    # somebody up there does not want to get up
    def hd(t):
        y=path([(0,-2200),(4.0,-2200),(4.7,-1330),(sl-.06,-1450),(sl+.16,40),(sl+.8,60),(sl+1.15,-200),(sl+1.45,60),(sl+1.75,-180),(sl+2.05,60),(sl+2.5,60),(sl+3.2,-2200),(s2-.75,-2200),(s2-.3,-1330),(s2-.06,-1450),(s2+.16,40),(s2+.6,60),(20,60)],t)[0]
        return D(y=y,x=path([(0,0),(sl+.8,0),(sl+1.4,-420),(sl+2.0,380),(sl+2.5,300),(sl+3.2,0),(20,0)],t)[0],turn=180+5*sin(t*3))
    s.put('giant-hand',1440,650,2500,'mid',f=hd,z=-4,rate=30)
    for i,(n,x,h,t0) in enumerate((('splash-crown',1440,900,sl+.13),('splash-wing',860,560,sl+.2),('splash-burst',2020,600,sl+.2),('splash-open-crown',1020,420,sl+1.4),('splash-open-crown',1820,420,sl+2.0),('splash-crown',1440,900,s2+.13),('splash-wing',860,560,s2+.2),('splash-burst',2020,600,s2+.2))):splash(s,n,x,1640,h,t0,z=-2)
    # so does the sun
    s.put('sun-face',1440,0,1000,'mid',f=lambda t:D(y=2300-1150*ss(7.7,8.8,t)+1500*lin(s2+.02,s2+.2,t),turn=5*sin(t*2)+7*sin(t*50)*ss(s2-.4,s2-.2,t),sy=1-.16*ss(s2-.4,s2-.1,t)),z=-5,rate=30)
    for i,(n,w,y,z) in enumerate((('sea-swell',4200,1430,-3),('photo-sea-waves',3900,1640,0),('photo-sea-gale',4300,1850,2))):wide(s,n,w,y,f=sea(b*2,i,40+20*i,9+5*i),z=z)
    s.cam=lambda t:(1440+18*math.exp(-6*max(0,t-sl))*sin(60*(t-sl))*(t>sl)+18*math.exp(-6*max(0,t-s2))*sin(60*(t-s2))*(t>s2),1080,mix(1.08,1,ss(1,3,t)));early(s,.45);s.save()

@shot
def space_door():
    s=Shot('space-door',10.8,.1,(35,84));b=60/84;K=[b*5,b*5.5,b*6];op,sh=b*7.4,b*11;o2,h2=b*14.6,b*16.1
    land=lambda t,a,k=6,f=2.6:math.exp(-k*(t-a))*cos(2*pi*f*(t-a)) if t>=a else 0
    s.bg('night-stars',quiet=False,depth=.1,scale=1.8);q=list(s.cast[-1]['_']);q[0]+=1120;q[1]+=560;s.cast[-1]['_']=tuple(q)
    fl=lambda t:D(x=10*sin(t*.9),y=22*sin(t*1.1),turn=1.6*sin(t*.8)+5*spring(t-sh-.12,1.5,1.6)+4*spring(t-h2-.1,1.8,2)+1.5*sum(math.exp(-9*(t-k))*sin(40*(t-k)) for k in K if t>=k))
    DX,DY=1980,1100
    o=lambda t:ss(op,op+.55,t)*(1-lin(sh,sh+.12,t))+.55*ss(o2,o2+.35,t)*(1-lin(h2,h2+.1,t))
    s.put('front-door',DX,DY,1800,'mid',f=fl,parts=D(door=D(f=lambda t:D(scale=(max(.1,1-.9*o(t)),1)),rate=30)),z=0,rate=30)
    # it is the wrong house
    s.put('photo-fish-front',DX-20,DY+80,1150,'mid',f=lambda t:D(x=fl(t)['x'],y=fl(t)['y']+260*(1-ss(op+.3,op+1.0,t)),turn=7*sin((t-op)*1.5),s=(.62+.38*ss(op+.3,op+1.0,t)+.10*ss(sh-.35,sh-.05,t))*(1-.35*ss(sh,sh+.08,t)),show=op<t<sh+.08),z=2,rate=30)
    def man(t):
        x=path([(0,-300),(b*4.4,1130),(sh,1160),(sh+.12,1120),(sh+1.9,700),(h2+.08,700),(h2+.9,60),(20,-300)],t)[0];return D(x=x,y=1080+26*sin(t*1.2+1),turn=10*sin(t*.9)-24*(1-ss(0,b*4,t))-170*(1-math.exp(-1.1*max(0,t-sh-.1)))-14*ss(o2+.1,o2+.4,t)-230*(1-math.exp(-2.4*max(0,t-h2-.08))))
    hit=lambda t:sum(sin(pi*lin(k-.16,k+.12,t)) for k in K)
    s.put('astronaut',0,0,1150,'mid',f=man,flip=True,parts=D(arm=lambda t:26*hit(t)+6*sin(t*1.3),leg=lambda t:10*sin(t*1.5),leg_far=lambda t:10*sin(t*1.5+2)),z=3,rate=30)
    for i,k in enumerate(K):
        for j in range(4):
            a=-.9+j*.6+pi;s.put('star-shaded',1640,860,85,'mid',f=(lambda a,k:lambda t:(lambda u:D(x=700*u*cos(a),y=700*u*sin(a),turn=400*u,s=max(.01,1-2.2*u),show=0<=t-k<.45))(clamp(t-k,0,.45)))(a,k),z=4,rate=30)
    # is he still there? once more, to be sure
    s.put('photo-fish-front',DX-20,DY+80,1150,'mid',f=lambda t:D(x=fl(t)['x'],y=fl(t)['y']+170*(1-ss(o2+.15,o2+.45,t)),turn=-10*ss(o2+.15,o2+.45,t),s=.46+.12*ss(o2+.15,o2+.45,t),show=o2+.1<t<h2+.06),z=2,rate=30,name='again')
    s.cam=lambda t:(mix(1440,1640,ss(op,op+1,t)*(1-ss(sh,sh+.8,t))),1080,1+.16*ss(op,op+1,t)*(1-ss(sh,sh+.8,t)));early(s,1.3);s.save()

@shot
def cut_sky():
    s=Shot('cut-sky',10.6,.6,(94,100));b=.6;c0,c1=b*1.5,b*7;dr=b*8.6
    s.bg('night-stars',quiet=False,depth=.05,scale=1.8);q=list(s.cast[-1]['_']);q[0]+=1120;q[1]+=560;s.cast[-1]['_']=tuple(q)
    # behind the sky there is somebody
    sx=lambda t:path([(0,-420),(c0,330),(c1,2700),(c1+.8,3900)],t,False)[0]
    fl=7.9;fl2=9.85;bl=lambda t:sum(fl_<=t<fl_+.1 or fl_+.17<=t<fl_+.22 for fl_ in(fl,fl2))>0;vt=8.9
    s.put('photographer',1440,2500,2150,f=lambda t:D(y=0,x=30*sin(t*.8),turn=1.5*sin(t*.9)+3*ss(fl-.6,fl-.2,t)-6*ss(vt+.1,vt+.5,t),s=1+.05*ss(vt,vt+.5,t),sy=1+.05*spring(t-fl,2,3)+.05*spring(t-fl2,2,3)),z=-8,rate=30)
    s.rig('flash',[('l',rect(3400,2600),.97,(0,0),(1700,1300),0)],x=1440,y=1080,z=9,f=lambda t:D(show=bl(t)),rate=30)
    def sky(t):  # a sheet of paper: it hangs by one corner, then sails down from side to side
        u=max(0,t-dr);hang=ss(c1-.1,c1+.5,t)
        return D(turn=9*hang+5*spring(t-c1-.3,1.0,1.4)+15*ss(0,.4,u)*sin(3.6*u)+0*u,x=430*sin(3.6*u)*ss(0,.5,u),y=60*hang+520*u+560*u*u,sy=1-.16*abs(sin(3.6*u)),sx=1-.05*ss(0,.4,u),show=u<2.1)
    s.rig('gap',[('g',poly((0,0),(-3000,-46),(-2960,60),(-2300,30),(-1500,36),(-700,14)),.04,(0,0),(0,0),0)],z=-3,f=lambda t:D(x=min(sx(t)-40,3000),y=262+60*ss(c1-.1,c1+.5,t),show=c0-.4<t<c1+.02),rate=30)
    s.bg('sky-cloud',quiet=False,depth=1,scale=1.25);m=s.cast[-1];q=list(m['_']);q[4]=sky;q[8]=30;m['_']=tuple(q);m['z']=-4;m['name']='daysky'
    s.put('balloon-basket',0,0,10,f=lambda t:D(show=False)) if 0 else None
    # the scissors go along the top edge
    sn=lambda t:abs(sin(pi*(t-c0)/b)) if t<c1+.3 else 0
    s.put('scissors',0,0,620,'mid',f=lambda t:D(x=sx(t),y=270+10*sin(t*5),turn=3*sin(t*5)),flip=True,parts=D(blade_top=lambda t:-16*sn(t),blade_bottom=lambda t:16*sn(t),handle_top=lambda t:0,handle_bottom=lambda t:0),z=5,rate=30)
    s.put('crane-flying',0,0,420,'mid',f=lambda t:D(x=mix(3300,-600,lin(-.6,6.0,t)),y=1000-60*sin(t*1.4),turn=4*sin(t*1.4),sy=1+.12*sin(t*5)),z=1,rate=30)
    wide(s,'grass-strip',3600,1900,z=6) if os.path.exists(R+'assets/grass-strip') else None
    
    # the cow likes it: it shows its other side for one more
    s.put('holstein',620,2140,640,f=lambda t:D(sx=1-2*ss(vt,vt+.14,t),y=-60*sin(pi*lin(vt-.02,vt+.2,t)),x=60*ss(vt,vt+.14,t),sy=1+.012*sin(t*2)-.1*ss(vt-.3,vt-.05,t)*(1-ss(vt-.05,vt,t))-.1*spring(t-vt-.2,2.4,4)-.04*spring(t-fl,2.6,3)),parts=D(tail=lambda t:5*sin(t*4),head=lambda t:-4*ss(c0,c0+.6,t)*(1-ss(dr,dr+.4,t))+4*ss(vt+.3,vt+.6,t)),z=7,rate=30)
    s.put('goat',2260,2140,460,f=lambda t:D(sx=1-2*ss(dr+.5,dr+.62,t),y=-150*sin(pi*lin(fl,fl+.35,t)),sy=1-.16*spring(t-fl-.35,2.6,4)),parts=D(tail=lambda t:16*sin(t*7),head=lambda t:-6+7*sin(t*3)*(t<dr)),z=7,rate=30)
    s.cam=lambda t:(1440,1080,1.0);s.save()

@shot
def piano_rain():
    s=Shot('piano-rain',10.7,.6,(27,96));b=60/96
    s.bg('main-street',quiet=False,depth=.2,scale=1.14)
    F=[(b*2,520,1990,900,'upright-piano',1),(b*4,2400,2010,860,'grand-piano',1),(b*5,900,1640,560,'grand-piano',-2),(b*6,2010,1650,560,'upright-piano',-2),(b*7,1440,1500,480,'upright-piano',-3)]
    ld=7.9;hits=[f[0] for f in F]
    hop=lambda t:sum(sin(pi*lin(q+.02,q+.3,t)) for q in hits)
    def man(t):
        u=lin(ld+.5,ld+.95,t)**2;return D(y=-46*hop(t),turn=1.2*sin(t*1.2)*(1-u)+88*u-5*spring(t-ld-.95,1.6,4)*(t>ld+.95),sy=1-.04*spring(t-ld,2,3))
    MX,MY,MH=1440,2010,1150
    s.put('fat-gentleman',MX,MY,MH,(.62,1),f=man,parts=D(head=lambda t:-5*ss(.9,1.3,t)+4*sum(sin(pi*lin(q-.3,q+.4,t)) for q in hits)-8*ss(6.3,6.9,t)),z=3,rate=30)
    for i,(q,x,y,h,n,z) in enumerate(F):
        def f(t,q=q,i=i):
            u=t-q;oth=sum(sin(pi*lin(k+.02,k+.24,t)) for k in hits if k>q)+1.6*sin(pi*lin(ld+.97,ld+1.25,t))
            return D(y=-2600*(1-lin(q-.42,q,t)**2) if u<0 else -30*oth,sy=1 if u<0 else 1-.22*math.exp(-7*u)*cos(u*24),sx=1 if u<0 else 1+.12*math.exp(-7*u)*cos(u*24),turn=(9 if i%2 else -9)*(1-lin(q-.42,q,t)) if u<0 else (4 if i%2 else -5)*ss(0,.12,u),show=u>-.45)
        s.put(n,x,y,h,f=f,z=z,flip=i in(0,4),rate=30);dust(s,x,y+30,q,h*.7,z+1)
    # and then one feather
    s.put('feather',0,0,330,'mid',f=lambda t:(lambda u:D(x=1500+260*sin(u*pi*3)*(1-u)**.6,y=mix(-250,MY-MH*1.0-40,u),turn=60+34*cos(u*pi*3),show=t<ld+.55))(lin(5.2,ld,t)),z=6,rate=30)
    dust(s,MX+500,2050,ld+.95,560,6)
    s.cam=lambda t:(1440+14*sum(math.exp(-7*(t-q))*sin(55*(t-q)) for q in hits+[ld+.95] if t>=q),1080+12*sum(math.exp(-7*(t-q))*sin(70*(t-q)) for q in hits+[ld+.95] if t>=q),1.0);s.save()
def run(s,n,w,y,v,z=0,ay=10,T=1.3,ph=0,x0=0,**k):
    """A strip that runs past without a seam: mirrored copies. v: stage px a second, + goes right."""
    for i in range(-1,3):
        wide(s,n,w,y,f=(lambda i:lambda t:D(x=(i*(w-6)+v*t+x0+3*w/2)%(4*(w-6))-3*w/2,y=ay*sin(2*pi*t/T+ph)))(i),z=z,flip=bool(i%2),rate=30,name=f'{n}{i}{z}',**k)

@shot
def frog_cloth():
    s=Shot('frog-cloth',10.2,.7,(101,112));b=60/112;hit=b*9.5;CB=8.75
    s.bg('boards',quiet=False,depth=1,scale=1.25)
    s.bg('cloth-check',quiet=False,depth=1,scale=1.02);m=s.cast[-1];q=list(m['_']);pull=hit+.32
    q[4]=lambda t:(lambda u:D(y=5200*u*u-120*sin(pi*lin(pull-.3,pull,t))*0,x=60*sin(9*u)*u,turn=-5*u,sx=1-.25*ss(0,.5,u),sy=1+.05*sin(30*u)*(u>0),show=u<1))(max(0,t-pull)) if t<CB-.6 else (lambda u:D(y=-2900*(1-u*u)+0,turn=3*(1-u),sy=1+.05*(1-u)-.02*spring(t-CB,3,4),show=u>0))(lin(CB-.4,CB,t));q[8]=30;m['_']=tuple(q);m['name']='cloth';m['z']=-10;s.bg('cloth-check',quiet=False,depth=1,scale=1.02);m=s.cast[-1];q2=list(m['_']);qq=q[4];q2[4]=lambda t:{**qq(t),'show':t>=CB-.6 and qq(t).get('show',True)};q2[8]=30;m['_']=tuple(q2);m['name']='cloth-back';m['z']=5;s.cast[-2]['_']=tuple(q[:4]+[lambda t:{**qq(t),'show':t<CB-.6 and qq(t).get('show',True)}]+q[5:])
    # a fly walks over the table
    FP=[(0,240,840),(b*2,700,760),(b*3,700,760),(b*5,1500,640),(b*6.5,1560,620),(b*9,1440,560),(30,1440,560)]
    def fly(t):
        x=path([(a,c) for a,c,_ in FP],t)[0];y=path([(a,c) for a,_,c in FP],t)[0]
        x2=path([(a,c) for a,c,_ in FP],t+.05)[0];y2=path([(a,c) for a,_,c in FP],t+.05)[0];mv=abs(x2-x)+abs(y2-y)>1
        base=math.degrees(math.atan2(x2-x,-(y2-y))) if mv else path([(0,90),(b*3,90),(b*6,60),(b*9,0),(30,0)],t)[0]
        up=ss(hit-.12,hit+.05,t);back=ss(hit+1.3,hit+2.4,t);jp=sin(pi*lin(CB-.03,CB+.3,t));wk=ss(CB+.55,CB+1.5,t)
        px,py=mix(1440,1440,back),mix(560,1010,back)
        if t>hit-.12:x=mix(1440+520*up,1440,back)+(60*sin(t*7)*(back<1));y=mix(560-60*up,960,back)+50*sin(t*9)*(back<1)
        return D(x=x,y=y,turn=base+(5*sin(t*40) if mv else 0)+(200*up*(1-back) if t>hit else 0)+60*ss(CB+.4,CB+.6,t)+(6*sin(t*40) if 0<wk<1 else 0),s=1+.35*up*(1-ss(.7,1,back))+.3*jp) if t<CB-.05 else D(x=1440+620*wk,y=960-120*jp-330*wk,turn=62*ss(CB+.4,CB+.6,t)+(6*sin(t*40) if 0<wk<1 else 0),s=1+.3*jp)
    s.put('gadfly',0,0,430,'mid',f=fly,parts=D(wing=lambda t:18*sin(t*70)*(hit-.15<t<hit+2.4 or CB<t<CB+.3),wing_far=lambda t:-18*sin(t*70)*(hit-.15<t<hit+2.4 or CB<t<CB+.3)),z=6,rate=30)
    # the frog comes in three hops, each one closer
    hp=[(b*2,3000,2350),(b*4,2350,1950),(b*7,1640,1720)]
    def frog(t):
        x,y=2600,2900
        for q,x1,y1 in((b*3,2300,2150),(b*5,1800,1830),(b*8,1440,1560)):
            u=ss(q-.05,q+.32,t);x,y=mix(x,x1,u),mix(y,y1,u)
        air=sum(sin(pi*lin(q-.05,q+.32,t)) for q in(b*3,b*5,b*8));k=ss(pull,pull+.25,t)
        return D(x=x,y=y+60*ss(hit-.3,hit-.05,t)*(1-ss(hit,hit+.1,t))-40*sin(pi*lin(pull,pull+.4,t)),turn=mix(-42,0,ss(b*7.8,b*8.6,t))+0*k+540*0,s=1+.18*air,sy=(1+.10*air-.06*spring(t-b*8.6,2,3)-.12*spring(t-b*8-.32,2.6,4)-.05*spring(t-hit-2.4,2.6,4))*(1-.09*ss(hit-.3,hit-.05,t)*(1-ss(hit-.04,hit+.05,t))))
    air=lambda t:sum(sin(pi*lin(q-.05,q+.32,t)) for q in(b*3,b*5,b*8,))
    s.put('frog-seen-from-above',0,0,1150,'mid',f=frog,parts=D(lhind=lambda t:-26*air(t),rhind=lambda t:26*air(t),lfore=lambda t:14*air(t),rfore=lambda t:-14*air(t)),z=3,rate=30)
    # the tongue takes the wrong thing
    L=lambda t:lin(hit-.1,hit,t)*(1-lin(pull+.22,pull+.42,t))
    s.rig('tongue',[('t',rect(54,1000),.93,(0,0),(27,1000),0),('e',ell(150,120),.93,(27,20),(75,60),1,'t')],x=1440,y=1130,z=4,f=lambda t:D(sy=max(.02,.72*L(t)),show=L(t)>.02,turn=2*sin(t*30)*(t>hit)),rate=30)
    # the things on the table do not move
    for n,x,y,h in(('beetle',560,1560,330),('whelk',2380,620,330)):s.put(n,x,y,h,'mid',f=(lambda x:lambda t:D(turn=20+8*spring(t-pull,3,3),y=-30*sin(pi*lin(pull,pull+.25,t))))(x),z=2,rate=30)
    s.cam=lambda t:(1440,1080,mix(1.0,1.07,ss(b*8,hit,t)));s.save()

@shot
def beetle_march():
    s=Shot('beetle-march',12.2,.6,(77,120));b=.5
    s.bg('moss',quiet=False,depth=1,scale=1.2)
    # eight march, one of them does not listen
    st=lambda t:(math.floor(t/b)+ss(0,.55,(t/b)%1))*b      # a step on each beat
    claw=8.0;V=430
    def way(t):  # the leader: up the page, right, up
        u=st(min(t,7.0));y=2700-V*min(u,3.0);x=1000;a=0
        if u>3.0:x+=V*min(u-3.0,3.0);a=90
        if u>6.0:y-=V*(u-6.0);a=0
        return x,y,a
    for i in range(8):
        c,rw=i%2,i//2
        def f(t,c=c,rw=rw,i=i):
            u=st(min(t,7.4))+1.5;d=rw*350;v=V*u-d;turn=3.0*V+(350 if c==0 else 0);X0=700+c*350
            if v<turn:x,y=X0,2700-v
            else:x,y=X0+(v-turn)+(700*ss(0,900,v-turn) if c==0 else 0),2700-turn
            a=90*ss(turn-60,turn+40,v);k=max(0,t-claw-.02*i);e=k*k*2600+900*k;ang=2*pi*i/8+.4
            return D(x=x+e*cos(ang),y=y+e*sin(ang),turn=(a+7*sin(pi*t/b)) if k<=0 else math.degrees(ang)+90+10*sin(t*50),show=e<4200)
        s.put('beetle',0,0,470,'mid',f=f,parts={f'leg_{j}':(lambda j:lambda t:13*sin(2*pi*t/b/2+j*pi)*(1 if t<claw else 2))(j) for j in range(1,7)},z=3,rate=30)
    # the ninth goes on alone, notices nothing, and comes back when it is over
    def lost(t):
        u=st(min(t,30))+1.5;y=2700+100-V*u;x=330
        if t<6.0:return D(x=x,y=y,turn=7*sin(pi*t/b),show=y>-500)
        if t<8.9:return D(show=False)
        v=st(t-8.9);return D(x=3300-V*1.75*v,y=1500,turn=-90+7*sin(pi*t/b))
    s.put('gadfly',0,0,1,show=False) if 0 else None
    s.put('beetle',0,0,400,'mid',f=lost,parts={f'leg_{j}':(lambda j:lambda t:13*sin(2*pi*t/b/2+j*pi))(j) for j in range(1,7)},z=4,rate=30,name='ninth')
    # the bird
    s.put('bird-claw',0,0,1300,(.35,.75),f=lambda t:D(x=1500,y=mix(-900,1360,lin(claw-.16,claw,t)**2)-2700*ss(10.0,10.35,t)*0-3000*lin(9.55,9.95,t)**2,turn=4*sin(t*2)*(t>claw)-10*(1-lin(claw-.16,claw,t)),show=claw-.2<t<10.2),z=8,rate=30)
    s.put('bird-claw',0,0,1300,(.35,.75),f=lambda t:D(x=2100,y=mix(-900,1500,lin(11.34,11.5,t)**2),turn=-6+3*sin(t*2),show=t>11.3),z=8,rate=30,name='again');dust(s,2100,1700,11.5,460,7)
    dust(s,1500,1560,claw,520,7)
    s.cam=lambda t:(1440,1080+22*math.exp(-6*max(0,t-claw))*sin(60*(t-claw))*(t>claw),1.0);s.save()

@shot
def hornet_head():
    s=Shot('hornet-head',10.8,.6,(45,84));b=60/84;K=[b*(4+k) for k in range(5)];lift=b*9.6;bk=7.7;K2=[bk+1.75,bk+2.1,bk+2.45];h2=lambda t:1-.4*sum(ss(q,q+.25,t) for q in K2)/3
    s.bg('parlor',quiet=True,depth=.2,scale=1.5)
    dr=lambda t:sum(ss(q,q+.28,t) for q in K)/5
    LND=1.9
    def head(t):
        g=dr(t);u=max(0,t-lift);y=1120+0*g-900*u*u*0
        if t>bk-.3:
            v=t-bk;return D(x=1440,y=1120 if v>=0 else 1120-9000*v*v*2,s=h2(t),sy=(1-.2*math.exp(-6*v)*cos(20*v)-.05*sum(spring(v-1.35-.22*i,3,4) for i in range(3))) if v>0 else 1.1,sx=1+.14*math.exp(-6*v)*cos(20*v) if v>0 else .95,turn=1.5*sin(t)+3.5*spring(v-1.35,1.6,3)-3.5*spring(v-1.57,1.6,3)+6*sin(t*40)*ss(K2[0],K2[1],t)*.3)
        c=mix(1120,1230,g);return D(x=1440+30*sin(t*3)*g,y=c-1500*u*u-60*sin(u*14)*(u>0)*(u<.7),s=mix(1,.3,g),turn=2*sin(t*1.1)-4*spring(t-LND,1.8,2.6)+9*sin(t*9)*(t>lift),sx=1-.07*sum(sin(pi*lin(q,q+.3,t)) for q in K))
    s.put('grinning-head',0,0,2350,'mid',f=head,parts=D(jaw=lambda t:D(move=(0,14*abs(sin(t*2))*(t<1.9)+34*ss(1.95,2.15,t)*(t<bk-.3)+10*spring(t-bk,2,2)*(t>bk)))),z=0,rate=30)
    def mos(t):
        g=dr(t);h=head(min(t,bk-.31));nx,ny=h['x'],h['y']+150*h['s']
        if t<LND:
            u=t/LND;return D(x=nx+mix(1300,0,ss(.2,1,u))*cos(7*u)+200*sin(t*9)*(1-u),y=ny+mix(-700,0,ss(0,1,u))-480+260*sin(t*7)*(1-u),turn=180+25*sin(t*8)*(1-u),s=.62)
        return D(x=nx,y=ny-480*mix(1,1.75,g)*.62-0,turn=180+2.5*sin(t*30)*(t>K[-1]+.4),s=mix(.62,1.15,g),sx=1+.75*g+.1*sum(sin(pi*lin(q,q+.3,t)) for q in K),show=t<bk-.3)
    wg=lambda a:lambda t:a*22*sin(t*75)*(1 if t<LND or t>K[-1]+.35 else 0)
    s.put('hornet',0,0,1000,'mid',f=mos,parts={p:wg(1 if j%2 else -1) for j,p in enumerate(q for q in pn('hornet') if 'wing' in q)},z=4,rate=30)
    # there are more of them
    for i in range(3):
        s.put('hornet',0,0,520,'mid',f=(lambda i:lambda t:(lambda u:D(s=mix(1,1.35,(1-h2(t))/.4),x=1440+(-520,500,60)[i]*h2(t)+(1-u)*(1500 if i%2 else -1500)+70*sin(t*8+i)*(1-u),y=1120+(-560,-480,-860)[i]*h2(t)+(1-u)*-500+80*sin(t*7+i*2)*(1-u),turn=180+(-30,30,0)[i]+20*sin(t*9)*(1-u),show=t>bk+.5+.2*i))(ss(bk+.5+.22*i,bk+1.35+.22*i,t)))(i),parts={p:(lambda i,a:lambda t:a*22*sin(t*75)*(t<bk+1.4+.22*i or t>K2[0]-.15))(i,1 if j%2 else -1) for j,p in enumerate(q for q in pn('hornet') if 'wing' in q)},z=5,rate=30,name=f'more{i}')
    s.cam=lambda t:(1440+16*math.exp(-6*max(0,t-bk))*sin(55*(t-bk))*(t>bk),1080,1);s.save()

@shot
def skull_wren():
    s=Shot('skull-wren',11.5,.1,(19,108));b=60/108
    s.bg('night-path',quiet=True,depth=.15,scale=1.2)
    wake=b*13;LX,RX,EY=1000,1890,1260
    sk=lambda t:D(turn=1.2*sin(t*.8)+4*spring(t-wake-1.2,1.3,1.5)-5*ss(wake+.9,wake+1.2,t)*(1-ss(wake+2,wake+2.3,t)),y=8*sin(t*1.1)-20*abs(sin((t-wake)*22))*(wake+2.5<t))
    s.put('crowned-skull',1440,1080,2350,'mid',f=sk,z=0,rate=30)
    # somebody lives in there
    seq=[('wren-singing',LX,b*2,b*4,True),('wren-singing',RX,b*4,b*6,False),('wren-singing',LX,b*6,b*7,True),('wren-singing',RX,b*7,b*8,False),('wren-singing',LX,b*8,b*9,True)]
    for i,(n,x,a,e,fl) in enumerate(seq):
        s.put(n,0,0,560,'foot',f=(lambda a,e,x:lambda t:(lambda q,k:D(x=q[0],y=q[1],s=max(.01,k+.18*spring(t-a-.12,2.5,3)*(t<e-.1)),turn=3*sin(t*9),show=a<=t<e))(on(1440,1080,sk(t),x-1440,EY+150-1080),ss(a,a+.13,t)*(1-ss(e-.12,e,t))))(a,e,x),flip=fl,parts=D(head=lambda t:10*sin(t*2*pi/b),tail=lambda t:12*sin(t*2*pi/b)),z=3,rate=30,name=f'w{i}')
    # it sits outside to sing, and the lights come on
    def out(t):
        a=b*9.5;u=ss(a,a+.35,t);q=(1440,1330);fl=max(0,t-wake-1.75)
        return D(x=mix(RX,1470,u)+2600*fl*1.0,y=mix(EY+150,1400,u)-300*sin(pi*u)-900*fl-300*fl*fl,s=mix(.6,1.25,u),turn=6*sin(t*2*pi/b)*(t<wake+.6)-20*lin(0,.2,fl),sy=1+.1*spring(t-wake-1.4,3,3),sx=-1 if t<wake+1.35 else 1,show=t>=a)
    s.put('wren-singing',0,0,520,'foot',f=out,parts=D(head=lambda t:12*sin(t*2*pi/b)*(t<wake+.5)-14*ss(wake+.6,wake+.9,t),tail=lambda t:14*sin(t*2*pi/b)*(t<wake+.5)+10*ss(wake+.7,wake+.8,t)),z=5,rate=30,name='singer')
    for x in(LX,RX):
        s.put('photo-flame-blue',0,0,430,(.5,1),f=(lambda x:lambda t:(lambda q:D(x=q[0]+36*sin((t-wake)*2.6)*(t>wake+.9),y=q[1],sy=max(.02,ss(wake,wake+.25,t)*(1+.1*sin(t*31+x))*(1-.95*sin(pi*lin(wake+2.0,wake+2.25,t)))*(1-(.95*sin(pi*lin(wake+3.3,wake+3.75,t)) if x==RX else 0))),sx=.9+.06*sin(t*27),show=t>=wake))(on(1440,1080,sk(t),x-1440,EY+170-1080)))(x),z=2,rate=30)
    # it only wanted to hear the song: the crown has a feather in it now
    s.put('feather',0,0,420,'mid',f=lambda t:(lambda u:D(x=1720+240*sin(u*7)*(1-u)+0,y=mix(-200,430,u),turn=70+40*cos(u*7)*(1-u)-50*u,show=t>wake+2.2))(lin(wake+2.2,wake+3.7,t)),z=6,rate=30)
    s.cam=lambda t:(1440,1080,mix(1.0,1.08,ss(b*9,wake+1,t)));s.save()

@shot
def robot_perch():
    s=Shot('robot-perch',11.5,.7,(91,100));b=.6
    s.bg('sky-cloud',quiet=False,depth=.12,scale=1.7);q=list(s.cast[-1]['_']);q[1]+=740;s.cast[-1]['_']=tuple(q)
    RX,RY,RH=1400,4330,3600;top=RY-RH;P=b*9;sp0,sp1=b*12.5,b*15.5
    dn=lambda t:90*spring(t-P,1.2,1.6)+150*ss(P,P+.12,t)*(1-ss(sp0-.2,sp0,t))
    rb=lambda t:D(turn=1.2*sin(t*.9)-3*ss(b*4,b*4.2,t)*(1-ss(sp0,sp0+.2,t)),y=0)
    sping=lambda t:lin(sp0,sp1,t)
    hs=lambda t:cos(2*pi*4*sping(t)) if sp0<t<sp1 else 1
    s.put('robot-man',RX,RY,RH,f=rb,parts=D(head=D(f=lambda t:D(move=(0,dn(t)*.42),scale=((hs(t) if abs(hs(t))>.12 else .12),1),turn=0),rate=30),hand=lambda t:10*sin(t*2)*(t<b*6),arm_low=lambda t:3*sin(t*1.5)),z=0,rate=30)
    # one bird, two birds, and then the pelican
    def perch(t0,x,y,side,k):
        def f(t):
            u=ss(t0-.75,t0,t);p=on(RX,RY,rb(t),x-RX,y-RY);q=(p[0],p[1]+dn(t));w=0
            if t<sp0+.12:return D(x=mix(q[0]+side*1900,q[0],u),y=mix(q[1]-700,q[1],u)-160*sin(pi*u),turn=side*-14*(1-u)+4*sin(t*4+k),sy=1+.12*spring(t-t0,2.4,3)*(t>t0),show=t>t0-.75)
            a=(t-sp0)*2*pi*4/(sp1-sp0)+k*2.1;e=max(0,t-sp0-.5-.28*k);R_=(330+90*k)*ss(sp0,sp0+.4,t)+2300*e
            return D(x=RX+R_*cos(a) if e<=0 else RX+R_*cos((.5+.28*k)*2*pi*4/(sp1-sp0)+k*2.1),y=q[1]+40*sin(a)-900*e,turn=300*e*side,sx=1 if sin(a)<0 else -1,show=e<1.3)
        return f
    hy=top+190
    s.put('wren',0,0,300,(.45,1),f=perch(b*4,RX+70,hy+10,1,0),flip=True,parts=D(head=lambda t:12*sin(t*5),tail=lambda t:12*sin(t*5+1)),z=3,rate=30)
    s.put('puffin',0,0,430,(.5,1),f=perch(b*6,RX-150,hy+30,-1,1),parts=D(head=lambda t:12*sin(t*4)),z=2,rate=30)
    s.put('pelican',0,0,820,(.5,1),f=perch(P,RX+20,hy-20,1,2),flip=True,parts=D(head=lambda t:8*sin(t*3)),z=4,rate=30)
    # peace; and the first one again
    s.put('wren',0,0,300,(.45,1),f=lambda t:(lambda u,p:D(x=mix(p[0]+1900,p[0],u),y=mix(p[1]-600,p[1],u)-160*sin(pi*u),turn=4*sin(t*4),sy=1+.14*spring(t-10.5,2.4,3)*(t>10.5),show=t>9.7))(ss(9.7,10.5,t),on(RX,RY,rb(t),70,hy+10-RY)),flip=True,parts=D(head=lambda t:12*sin(t*9),tail=lambda t:12*sin(t*5+1)),z=3,rate=30,name='again')
    s.put('pampas-grass',240,2700,1500,f=lambda t:D(turn=4*sin(t*1.2)),z=8,depth=1.2);s.put('pampas-grass',2720,2760,1350,f=lambda t:D(turn=4*sin(t*1.2+1)),z=8,depth=1.2,flip=True)
    s.cam=lambda t:(1440,1080,mix(1.0,1.1,ss(b*3,P,t)));s.save()

@shot
def leap_fence():
    s=Shot('leap-fence',12,.65,(57,104));b=60/104
    s.bg('field-clouds',quiet=False,depth=.12,scale=1.7);q=list(s.cast[-1]['_']);q[1]+=560;s.cast[-1]['_']=tuple(q)
    def arc(t0,T,pk,y0=1900,x0=3500,x1=-700):
        def f(t):
            u=(t-t0)/T;a=math.degrees(math.atan2(-pk*4*(1-2*u),(x1-x0)*-1)) if 0<=u<=1 else 0
            return D(x=mix(x0,x1,u),y=y0-4*pk*u*(1-u),turn=clamp(-a*.55*-1*-1,-26,26)*-1,show=0<=u<=1)
        return f
    s.put('fallow-deer',0,0,980,'mid',f=arc(b*1,1.5,1300),parts=D(head=lambda t:6*sin(t*5)),z=-2,rate=30)
    s.put('boy-on-wolf',0,0,900,'mid',f=arc(b*3.5,1.45,1250),parts=D(legs_front=lambda t:-16*cos((t-b*3.5)*pi/1.45),legs_back=lambda t:16*cos((t-b*3.5)*pi/1.45)),z=-2,rate=30)
    s.put('hurdler',0,0,900,'mid',f=arc(b*6,1.4,1250),flip=False,z=-2,rate=30)
    # the big one stops, thinks, and is lighter than it looks
    go=b*13;la=go+2.5;X0=2330
    def tri(t):
        st=path([(0,3900),(b*7.5,3900),(b*8.5,3350),(b*9,3350),(b*9.7,2850),(b*10,2850),(b*10.7,X0),(30,X0)],t)[0]
        if t<go:return D(x=st,y=1980,turn=2.5*sin(t*2*pi/b/2)*(t<b*10.7)+4*ss(go-.6,go-.1,t),sy=1-.13*ss(go-.6,go-.1,t),sx=1+.05*ss(go-.6,go-.1,t))
        u=lin(go,la,t);w=ss(0,1,u);return D(x=mix(X0,-900,u),y=1980-4*1180*u*(1-u),turn=4*(1-u)+360*-ss(.25,.75,u),show=u<1)
    s.put('triceratops',0,0,1150,(.45,1),f=tri,parts=D(tail=lambda t:9*sin(t*4),head=lambda t:5*sin(t*3)-8*ss(b*11,b*11.5,t)*(1-ss(b*12,b*12.5,t)),leg=lambda t:12*sin(t*2*pi/b/2)*(t<b*10.7)+16*(go<t)*sin(t*5),leg_far=lambda t:-12*sin(t*2*pi/b/2)*(t<b*10.7)-16*(go<t)*sin(t*5)),z=-2,rate=30)
    fl=la+.12
    wide(s,'split-rail-fence',3300,1130,f=lambda t:D(y=1130*ss(fl,fl+.28,t)**2*.62-22*abs(sin(t*45))*(la<t<fl+.0),sy=1-.86*ss(fl,fl+.28,t)**2,turn=0),z=2,rate=30)
    dust(s,300,2150,la,700,1);dust(s,1440,2150,fl+.26,620,3)
    # the smallest one still jumps
    j0=la+1.55
    s.put('armadillo',0,0,330,f=lambda t:(lambda u:D(x=path([(0,3200),(la+.55,3200),(j0,1900),(j0+.45,1450),(j0+1.4,700)],t,False)[0],y=2050-330*sin(pi*u)-14*abs(sin(t*18))*(u in(0,1)),turn=mix(14,-14,u) if 0<u<1 else 0,show=t>la+.55))(lin(j0,j0+.45,t)),parts=D(leg=lambda t:18*sin(t*18),hind_leg=lambda t:-18*sin(t*18),tail=lambda t:6*sin(t*9)),z=4,rate=30)
    s.cam=lambda t:(1440,1080+30*math.exp(-6*max(0,t-la))*sin(60*(t-la))*(t>la)+10*sum(sin(pi*lin(q,q+.15,t)) for q in(b*8.5,b*9.7,b*10.7)),1);s.save()

@shot
def snail_express():
    s=Shot('snail-express',9.3,.55,(33,126));b=60/126
    s.scroll('corn-field',620,quiet=False,depth=.6,scale=1.14)
    up=6.6;q0=8.35;ch=q0+1.55
    CX=1500;bob=lambda t:-10*abs(sin(2*pi*t/b/2))
    def snail(t):
        x=path([(0,4200),(2.4,3900),(4.9,820),(5.7,760),(up+.4,1330),(9.2,1290),(20,1290)],t)[0]+170*ss(ch-.45,ch,t)-5200*max(0,t-ch)**2;return D(x=x,y=2030,sx=1+.05*sin(2*pi*t/b)-.13*ss(ch-.45,ch,t)*(1-ss(ch,ch+.12,t))+.22*ss(ch,ch+.2,t),sy=1-.05*sin(2*pi*t/b)-.12*spring(t-up-.38,2,2.5)*(t>up+.38)+.10*ss(ch-.45,ch,t)*(1-ss(ch,ch+.12,t)))
    s.put('snail-crawling',0,0,800,f=snail,parts=D(head=lambda t:5*sin(t*2*pi/b/2)+(8*ss(5.1,5.4,t)*(1-ss(up,up+.3,t))),feeler=lambda t:9*sin(t*5)),z=2,rate=30)
    # the rider works hard and is passed; then the rider has an idea
    def cyc(t):
        u=lin(up,up+.4,t);g=snail(t);x=CX+40*sin(t*1.3)-120*ss(4.6,5.6,t)+110*sin(t*3)*0
        if t<up:return D(x=x,y=2010+bob(t)*1.5,turn=-5*ss(3.2,3.8,t)*(1-ss(up-.5,up,t))+1.4*sin(t*2*pi/b*(1 if t<3 else 2)))
        return D(x=mix(x,g['x']+215,u),y=mix(2010,2030-560,ss(0,1,u))-330*sin(pi*u)+12*sin(2*pi*t/b)*(u>=1)-70*ss(ch,ch+.15,t),turn=-9*sin(pi*u)+17*ss(ch,ch+.15,t)-10*sin(pi*lin(q0+.5,q0+1.2,t))+2*sin(t*2*pi/b/2),s=1-.24*u)
    s.put('vintage-cyclist',0,0,1050,f=cyc,parts=D(wheel_back=lambda t:-420*t if t<up+.4 else -420*(up+.4)-900*0,arm=lambda t:9*sin(t*(4 if t<up+.6 else 9))),z=3,rate=30)
    # and somebody else is in a hurry
    s.put('snail-crawling',0,0,330,f=lambda t:D(x=mix(3300,-600,lin(q0,q0+1.75,t)),y=2130,sx=1+.12*sin(t*30),turn=-3+3*sin(t*30),show=t>q0),z=6,rate=30,name='small')
    for i in range(9):
        t0=q0+.12+i*.16;s.put('photo-smoke-low',mix(3300,-600,(t0-q0)/1.75)+140,2150,120,'foot',f=(lambda t0:lambda t:(lambda u:D(x=300*u,y=-120*u,s=(.6+1.5*u)*(1-ss(.35,.7,u))+.01,show=0<=t-t0<.7))(max(0,t-t0)))(t0),z=5,rate=30)
    s.cam=lambda t:(1440,1080,1);early(s,1.1);s.save()

@shot
def chair_ski():
    s=Shot('chair-ski',12,.6,(49,138));b=60/138
    s.bg('sky-sunset',quiet=False,depth=.08,scale=1.2)
    J=3.5;up=6.3;ov=7.4
    run(s,'sea-swell',3000,1330,-420,-6,8,1.5);run(s,'photo-sea-gale',3300,1640,-1150,-1,14,1.0,1);run(s,'photo-sea-waves',3400,1860,-1900,6,16,.9,2)
    # the reader reads
    def chair(t):
        y=1700+22*sin(t*6);x=820+30*sin(t*1.4);tn=-6+3*sin(t*6);u=lin(J,J+1.35,t)
        if 0<u<1:y=mix(1700,1700,u)-4*900*u*(1-u);tn=-6-360*ss(.1,.9,u)
        x+=(1500)*ss(ov,ov+1.4,t);y-=130*ss(up,up+.4,t);tn=tn*(1-ss(up,up+.3,t))+3*sin(t*5)*ss(up,up+.3,t)
        return D(x=x,y=y,turn=tn)
    s.put('armchair-reader',0,0,760,(.5,.9),f=chair,z=2,rate=30)
    s.put('narwhal',0,0,820,'mid',f=lambda t:(lambda c:D(x=c['x']+60,y=c['y']+190+900*(1-ss(up-.25,up+.2,t)),turn=-30+4*sin(t*5),show=t>up-.3))(chair(t)),parts=D(tail=lambda t:16*sin(t*12)),z=1,rate=30)
    # the boat pulls, until it is pulled
    fl=ov+1.5
    def boat(t):
        k=cos(pi*ss(fl,fl+.3,t));k=k if abs(k)>.12 else .12;return D(x=2330+24*sin(t*1.7)-1500*ss(ov+.2,ov+1.6,t),y=1640+18*sin(t*5+1)-60*sin(pi*lin(J-.5,J,t)),turn=-5+3*sin(t*5)+10*spring(t-fl-.2,1.4,2),sx=k)
    s.put('motorboat',0,0,560,(.5,.92),f=boat,z=0,rate=30)
    def rp(t):
        c,g=chair(t),boat(t);a=(c['x']+(260 if t<ov+.7 else -260),c['y']-150);e=(g['x']+(-640 if t<fl+.15 else 640)*1.0,g['y']-90);dx,dy=e[0]-a[0],e[1]-a[1];return D(x=a[0],y=a[1],sy=max(.02,math.hypot(dx,dy)/1000),turn=-math.degrees(math.atan2(dx,dy)),show=not(ov+.45<t<fl+.1))
    s.rig('rope',[('l',rect(8,1000),.05,(0,0),(4,0),0)],z=3,f=rp,rate=30)
    for i in range(24):
        t0=.05+i*.5;c=chair(t0)
        if J<t0<J+1.2:continue
        splash(s,('splash-wing','splash-open-crown','splash-burst')[i%3],c['x']-220,1800,340,t0,z=5,L=.6,dx=-420)
    splash(s,'splash-crown',850,1800,820,J+1.3,z=5,L=.8,dx=-300);splash(s,'splash-crown',900,1800,760,up-.25,z=5,L=.8)
    # a fish wants to read too
    s.put('flying-fish',0,0,330,'mid',f=lambda t:(lambda u,c:D(x=mix(3400,c['x']+130,u),y=mix(1500,c['y']-600,u)-420*sin(pi*u),turn=(mix(24,-14,u) if u<1 else 4*sin(t*6)),show=t>9.7))(lin(9.7,10.6,t),chair(t)),flip=True,parts=D(wing=lambda t:22*sin(t*30)*(t<10.6),tail=lambda t:14*sin(t*18)),z=4,rate=30)
    s.cam=lambda t:(1440,1080,1);s.save()

@shot
def bell_legs():
    s=Shot('bell-legs',11,.65,(65,92));b=60/92
    s.bg('ga-church',quiet=False,depth=.15,scale=1.14)
    F=b*3;G=2080;up=b*13
    # hops, one on each second beat
    hops=[b*(6+k) for k in range(5)];X=lambda t:820+sum(250*ss(q,q+.34,t) for q in hops);hop=lambda t:sum(sin(pi*lin(q,q+.34,t)) for q in hops)
    back=9.3;F2=10.42
    def man(t):
        sq=ss(F,F+.1,t)*(t<up+.0)*1.0;w=ss(up,up+.01,t)*(1-lin(back,back+.12,t));p=spring(t-back,1.5,1.8)*(t>back)
        return D(x=X(t),y=G-70*hop(t)-260*sin(pi*lin(back,back+.4,t)),sy=(1-.52*w)*(1+.2*p)-.06*ss(back-.22,back-.05,t)*(1-ss(back-.03,back+.05,t))-.05*spring(t-F2,3,4),sx=(1+.75*w)*(1-.1*p),turn=1.5*sin(t*1.2)+5*sin(pi*t/b)*(b*6<t<b*11.2))
    s.put('bowlegged-man',0,0,1250,f=man,parts=D(head=lambda t:7*sin(t*1.4)*(t<F)+18*sin(t*7)*(up+.3<t<back)-5*ss(F2-.5,F2-.3,t)),z=2,rate=30)
    by=lambda t:G-330-70*hop(t)*1.15
    def bell(t):
        if t<F:return D(x=X(t),y=by(t)-3400*(1-lin(F-.45,F,t)**2),show=t>F-.45)
        e=max(0,t-up);r=sum(math.exp(-3*(t-q-.34))*sin(26*(t-q-.34)) for q in hops+[back+.18] if t>q+.34)
        return D(x=X(t),y=by(t)-(1500*ss(up,up+1.2,t)+110*ss(F2-.62,F2-.32,t))*(1-lin(F2-.3,F2,t)**2)+24*sin(e*5)*(t<F2-.3),turn=7*spring(t-F,1.4,2)+7*spring(t-F2,1.4,2)+4*r+4*sin(e*2.4)*(e>0)*(t<F2-.3),sy=1+.06*spring(t-F,3,3)+.06*spring(t-F2,3,3))
    s.put('church-bell',0,0,1180,f=bell,z=4,rate=30)
    s.rig('cord',[('l',rect(12,3000),.1,(0,0),(6,3000),0)],z=3,f=lambda t:(lambda q:D(x=q['x'],y=q['y']-1150,show=t<F+.3 or t>up-.5))(bell(t)),rate=30)
    for k,q in enumerate([F+.02]+[h+.34 for h in hops]+[F2+.02]):
        for i in range(6):
            a=pi+pi*(i+.5)/6;s.put('star-shaded',0,0,105,'mid',f=(lambda a,q:lambda t:(lambda u:D(x=X(q)+(560+800*u)*cos(a),y=1150+(560+700*u)*sin(a),turn=400*u,s=max(.01,1-1.9*u),show=0<=t-q<.52))(clamp(t-q,0,.52)))(a,q),z=5,rate=30)
    dust(s,820,2120,F,420,1);dust(s,X(F2),2120,F2,420,1)
    # the dove was in there as well
    s.put('dove',0,0,430,(.5,1),f=lambda t:(lambda p,p0,u:D(x=p['x']-20-900*u**1.3,y=(p['y']-1250*p['sy']+24) if not u else p0['y']-1250*p0['sy']+24-900*u-1500*u*u,turn=-8+5*sin(t*4)+(16+14*sin(t*30) if u else 0),sy=1+(.22*sin(t*34) if u else -.08*spring(t-back,2.4,3)),show=up+.15<t))(man(t),man(back+.2),max(0,t-back-.2)),parts=D(head=lambda t:12*sin(t*6),tail=lambda t:10*sin(t*4)),z=3,rate=30)
    s.cam=lambda t:(1440,1080+sum(18*math.exp(-6*max(0,t-q))*sin(60*(t-q))*(t>q) for q in(F,F2)),1);s.save()

@shot
def sea_call():
    s=Shot('sea-call',11.8,.6,(83,116));b=60/116
    s.bg('reef-light',quiet=False,depth=.2,scale=1.2)
    R=[b*2,b*3,b*6,b*7,b*11,b*12,b*16,b*17,b*20];rg=lambda t:sum((t-q<.42 and t>=q)*1 for q in R)
    PX,PY_=1440,1900;pick=b*13.5
    def crab(t):
        x=path([(0,3700),(b*8,3500),(b*13,1560),(b*14.5,1500),(b*19.5,-900)],t,False)[0];w=(b*8<t<b*13 or t>b*14.5);return D(x=x,y=2010-12*abs(sin(t*9))*w,turn=2.4*sin(t*9)*w,sy=1+.08*spring(t-pick-.4,2,2.5)*(t>pick+.4))
    def ph(t):
        r=rg(t);j=D(x=PX+16*sin(t*85)*r,y=PY_-46*abs(sin(t*28))*r,turn=5*sin(t*70)*r)
        if t<pick:return j
        u=lin(pick,pick+.4,t);c=crab(t);return D(x=mix(PX,c['x']+165,u)+j['x']-PX,y=mix(PY_,c['y']-690,u)-420*sin(pi*u)+j['y']-PY_,turn=j['turn']+c['turn']+6*u)
    s.put('hermit-crab-walking',0,0,900,f=crab,parts=D(claw=lambda t:12*sin(t*6)),z=2,rate=30)
    s.put('old-telephone',0,0,760,f=ph,z=3,rate=30)
    for i,q in enumerate(R):
        for k in range(4):
            t0=q+.09*k;c=ph(t0);s.put('photo-bubble',c['x']+(-170,120,-40,190)[k],c['y']-560,(70,100,55,85)[k],'mid',f=(lambda t0,k:lambda t:(lambda u:D(x=30*sin(6*u+k),y=-620*u,s=.4+min(.6,2*u),show=0<=t-t0<2.2))(max(0,t-t0)))(t0,k),z=4)
    # the neighbours come to look, and jump at each ring
    fl=lambda t:sum(math.exp(-5*(t-q)) for q in R if t>=q)
    fol=lambda t,d:-2600*ss(b*14.6+d,b*19.5+d,t)
    s.put('eel',0,0,520,'mid',f=lambda t:D(x=mix(-900,620,ss(b*3,b*6,t))-150*fl(t)*(t<pick)+fol(t,.9),y=1180+26*sin(t*2.2),turn=4*sin(t*2)+8*ss(b*4,b*6,t),sx=1),flip=True,parts=D(tail=lambda t:14*sin(t*5),head=lambda t:7*sin(t*3)),z=1,rate=30)
    s.put('seahorse',0,0,780,'mid',f=lambda t:D(x=mix(3400,2270,ss(b*4,b*7,t))+130*fl(t)*(t<pick)+fol(t,.25)*1.25,y=1050+50*sin(t*2.6),turn=5*sin(t*2.6+1)),parts=D(fin=lambda t:22*sin(t*30),tail=lambda t:10*sin(t*3),head=lambda t:6*sin(t*2)),z=1,rate=30)
    # it left something behind
    s.put('old-telephone',1500,1990,210,f=lambda t:(lambda r:D(x=7*sin(t*95)*r,y=-20*abs(sin(t*30))*r,turn=6*sin(t*80)*r,s=ss(pick+.2,pick+.4,t)+.001,show=t>pick+.2))(1 if t>b*21 and ((t-b*21)%(b*1.5))<.45 else 0),z=1,rate=30,name='small')
    s.put('fern-tall',60,2330,800,f=lambda t:D(turn=6*sin(t*1.2)),z=6,depth=1.25) if 0 else None
    s.cam=lambda t:(1440,mix(1080,1400,ss(b*17.5,b*20.5,t)),mix(1.0,1.6,ss(b*17.5,b*20.5,t)));s.save()

@shot
def big_flake():
    s=Shot('big-flake',11.8,.4,(71,80));b=.75
    s.bg('sky-dusk',quiet=False,depth=.12,scale=1.2)
    for i,(w,y,z) in enumerate(((4300,1430,-8),(4800,1560,-6),(5200,1720,-3),(5600,1900,1),(6000,2030,7))):wide(s,'hills-snow',w,y,x=1440+(-1)**i*400,z=z,flip=bool(i%2),depth=.5+.15*i)
    r=random.Random(8);SF=['snowflake-3','snowflake-4','snowflake-5','snowflake-6','snowflake-8']
    for i in range(26):
        x,h,v,p=r.uniform(-200,3000),r.uniform(45,110),r.uniform(170,300),r.uniform(0,9);s.put(SF[i%5],0,0,h,'mid',f=(lambda x,v,p:lambda t:D(x=x+70*sin(t+p),y=(p*400+v*t)%2500-150,turn=40*t+p*40))(x,v,p),z=(-7,-4,6)[i%3],rate=15)
    BX,BY=1500,1960;G=b*10
    # larger, and larger
    for i,(q,x,y,h,z,a) in enumerate(((b*3,560,1800,520,2,-14),(b*5,2480,1790,680,2,12),(b*7,700,1640,900,-4,9))):
        s.put(SF[(3,2,4)[i]],x,y,h,'mid',f=(lambda q,a,h:lambda t:D(y=-2400*(1-lin(q-.3,q,t))+h*.12*0,turn=a+260*(1-lin(q-.3,q,t))+9*spring(t-q,3,3)*(t>q),show=t>q-.3))(q,a,h),z=z,rate=30);dust(s,x,y+h*.42,q,h*.55,z+1)
    # the largest takes the bear with it
    roll=G+.9;gx=lambda t:-1100*max(0,t-roll)**1.35;ga=lambda t:gx(t)/950*180/pi
    s.put('snowflake-6',BX,1130,1800,'mid',f=lambda t:D(x=gx(t),y=-2700*(1-lin(G-.35,G,t)),turn=ga(t)+7*spring(t-G,2.4,3)*(t>G)+6*ss(roll-.5,roll,t)*(t<roll),show=t>G-.35),z=-2,rate=30)
    lk=lambda t:sum(ss(q,q+.12,t)*(1-ss(q+.7,q+1,t))*s_ for q,s_ in((b*3,9),(b*7,9)))
    def bear(t):
        u=ss(G+.1,G+.5,t);a=math.radians(ga(t));dy=mix(BY,1130+430,u)-1130;return D(x=BX+gx(t)-dy*sin(a),y=1130+dy*cos(a)-50*sum(sin(pi*lin(q,q+.22,t)) for q in(b*3,b*5,b*7,G)),turn=ga(t)+7*spring(t-G,2.4,3)*(t>G),sx=-1 if b*5+.15<t<b*6.4 else 1)
    s.put('polar-bear',0,0,850,f=bear,parts=D(head=lambda t:4*sin(t*1.6)-lk(t)),z=0,rate=30);dust(s,BX,2020,G,760,1)
    # and a small one follows
    q0=roll+1.1
    cx=lambda t:mix(3500,-300,lin(q0,q0+2.3,t));ca=lambda t:(cx(t)-3500)/200*180/pi
    s.put('snowflake-3',0,0,480,'mid',f=lambda t:D(x=cx(t),y=1840,turn=ca(t),show=t>q0),z=3,rate=30)
    s.put('bear-cub',0,0,290,'mid',f=lambda t:D(x=cx(t),y=1840,turn=ca(t),show=t>q0),z=4,rate=30)
    s.cam=lambda t:(1440,1080+16*sum(math.exp(-6*(t-q))*sin(55*(t-q)) for q in(b*3,b*5,b*7,G) if t>=q),1);s.save()

@shot
def scale_wren():
    s=Shot('scale-wren',9.4,.7,(29,96));b=60/96
    s.bg('schoolroom',quiet=True,depth=.15,scale=1.2)
    X,Y,H=1440,2110,1720;k=H/1114.;B1=b*2;W=b*6;BK=b*10.4;HP=BK+1.45;G2=HP+.36
    A=lambda t:-8*ss(B1,B1+.16,t)*(1-ss(W+.3,W+.42,t))+8*ss(W+.3,W+.42,t)+1.2*sin(t*2)*(t<B1)
    ro=lambda t:-2.6*spring(t-B1,1.5,3.2)+2.6*spring(t-W-.34,1.5,3.2)-2*spring(t-BK-.35,1.8,3.2)+3*spring(t-G2,1.5,3)
    be=lambda t:clamp(A(t)+4*abs(spring(t-B1-.14,1.6,3))*(t<W)-4*abs(spring(t-W-.42,1.6,3))*(t<BK)-6*abs(spring(t-BK-.35,1.3,2.6))*(t<HP+.3)-3*abs(spring(t-G2-.05,1.6,3)),-8,8)
    def pan(side,t):
        a=math.radians(be(t));px,py=(-536,42) if side<0 else (481,56);dy=520 if side<0 else 455
        return on(X,Y,D(turn=ro(t)),(670-632+px*cos(a)-py*sin(a))*k,(261-1126+px*sin(a)+py*cos(a)+dy)*k)
    s.put('balance-scale',X,Y,H,f=lambda t:D(turn=ro(t),sy=1-.014*spring(t-B1,3,3)-.014*spring(t-BK-.35,3,3)),parts=D(beam=D(f=lambda t:be(t),rate=30),pan_left=D(f=lambda t:-be(t),rate=30),pan_right=D(f=lambda t:-be(t),rate=30)),z=0,rate=30)
    fly=W+.32
    def bis(t):
        p=pan(-1,t)
        if t<B1:return D(x=p[0],y=p[1]-2600*(1-lin(B1-.35,B1,t)**2),show=t>B1-.35)
        if t<fly:return D(x=p[0],y=p[1],turn=2*sin(t*2),sy=1-.14*spring(t-B1,3,3))
        if t<BK:u=t-fly;return D(x=p[0],y=p[1]-5200*u,turn=-500*u,show=p[1]-5200*u>-900)
        # it comes down again, and nothing happens
        if t>=G2:u=t-G2;return D(x=p[0]-300*u,y=p[1]-5200*u,turn=-500*u,show=p[1]-5200*u>-900)
        q=BK+.35;u=lin(BK,q,t);return D(x=p[0],y=p[1]-2600*(1-u*u),turn=0,sy=1-.2*spring(t-q,2.6,3)*(t>q),sx=1+.12*spring(t-q,2.6,3)*(t>q))
    s.put('bison',0,0,640,f=bis,parts=D(head=lambda t:6*sin(t*2),tail=lambda t:14*sin(t*5)),z=8,rate=30)
    def wr(t):
        p=pan(1,t);u=ss(W-1.1,W,t);return D(show=t>W-1.1,x=mix(3300,p[0],u),y=mix(500,p[1],u)-120*sin(pi*u),turn=8*(1-u)+3*sin(t*2*pi/b),sy=1-.14*spring(t-W,3,3)*(t>W)-.2*ss(HP-.3,HP-.05,t)*(1-ss(HP-.03,HP+.04,t))-.2*spring(t-G2,3,3)) if t<HP or t>G2 else D(x=p[0],y=p[1]-330*sin(pi*lin(HP,G2,t)),sy=1.08)
    s.put('wren-singing',0,0,270,f=wr,parts=D(head=lambda t:14*sin(t*2*pi/b),tail=lambda t:12*sin(t*2*pi/b)),z=8,rate=30)
    # it eats something, just to be sure: now the pole gives in
    end=BK+1.7
    s.put('photo-acorn',0,0,120,'mid',f=lambda t:(lambda p,u:D(x=p[0]-150,y=p[1]-60-1500*(1-u*u),turn=200*u,show=t>end-.4))(pan(1,t),lin(end-.4,end,t)),z=9,rate=30) if os.path.exists(R+'assets/photo-acorn') else None
    s.cam=lambda t:(1440,1080+14*sum(math.exp(-7*(t-q))*sin(60*(t-q)) for q in(B1,fly,BK+.35,G2) if t>=q),mix(1,1.0,t));s.save()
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

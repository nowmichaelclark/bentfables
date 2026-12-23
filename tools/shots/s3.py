from a import *
from e import wide
W.clear()
wrap=lambda a:(a+180)%360-180
def sky(s,which,depth,scale,y,quiet=False):
    s.bg(which,quiet=quiet,depth=depth,scale=scale);m=s.cast[-1]['_'];s.cast[-1]['_']=(m[0],y,*m[2:])
SG=LV[10:12]
wg=lambda d,a=22,w=14:dict(f=lambda t:d*a*sin(t*w),rate=30)
def dec(t,a,k=4):return math.exp(-k*(t-a)) if t>=a else 0
def arc(u,h):return -4*h*u*(1-u)
def hop(t,t0,d,h):
    u=(t-t0)/d;return arc(u,h) if 0<u<1 else 0
def land(t,a,k=6,f=2.6):
    """squash after a landing at a: positive then rings out"""
    return math.exp(-k*(t-a))*cos(2*pi*f*(t-a)) if t>=a else 0
def tiles(s,rig,w,y,v,n,x0=-1400,z=9,depth=1,**k):
    for i in range(n):
        b=mask(rig);s.put(rig,x0+(i*w if v<0 else -i*w)+(0 if v<0 else 4200),y,w*(b[3]-b[1])/(b[2]-b[0]),'foot',f=lambda t:dict(x=v*t),z=z,depth=depth,flip=bool(i%2),rate=30,**k)

def early(s,d):
    """Start the shot d seconds later in its own clock: all motion, all parts and the camera."""
    sh=lambda f:(lambda t:f(t+d))
    for m in s.cast:
        a=list(m['_']);a[4]=sh(a[4]);a[5]={k:({**v,'f':sh(v['f'])} if isinstance(v,dict) and 'f' in v else sh(v) if callable(v) else v) for k,v in a[5].items()};m['_']=tuple(a)
    s.cam=sh(s.cam)
@shot
def truck_ride():
    s=Shot('truck-ride',10,.88,(14,126));b=60/126*2;V=1500
    s.scroll('corn-field',V*.55,depth=1,y=-60,scale=1.16)
    s.put('photo-moon-full',620,420,420,'mid',f=lambda t:dict(x=40*t*0),z=-40,depth=.2)
    bump=[b*k for k in(2,4,6,8)]
    hit=lambda t:sum(spring(t-q,2.4,3.6) for q in bump)
    GY=2040;truck=lambda t:dict(y=-46*abs(hit(t))-5*abs(sin(t*19)),turn=1.7*hit(t)+.35*sin(t*17),x=70*sin(t*.8)+900*(1-ss(0,1.0,t))-0)
    wh=dict(f=lambda t:wrap(-V*t/150*57.3),rate=30)
    s.put('photo-truck-1930s',1380,GY,880,f=truck,parts=dict(wheel_front=wh,wheel_back=wh),z=4,rate=30)
    P=[(1720,1535,300,'photo-pumpkin-little','photo-jack-smile'),(1960,1535,340,'photo-pumpkin-round','photo-jack-o-lantern'),(2200,1535,290,'photo-pumpkin-tall-stem','photo-jack-yell'),(1840,1290,280,'photo-pumpkin-tall-stem','photo-jack-yell'),(2080,1270,270,'photo-pumpkin-little','photo-jack-smile')]
    turnat=[1,2,0,3,2]
    for i,(x,y,h,a,j) in enumerate(P):
        T0=bump[turnat[i]]+.05+.07*((i*3)%5)
        def f(t,i=i,T0=T0,x=x):
            g=truck(t);u_=0;tw=0;sq=0
            for k,q in enumerate(bump):
                q0=q+.05+.07*((i*3)%5);d=.5+.06*i;H=(170+60*((i*37+k)%4))*(1.5 if k==turnat[i] else .8)
                u=(t-q0)/d
                if 0<u<1:u_=arc(u,H);tw=(360*(-1)**i*ss(0,1,u) if k==turnat[i] else (-1)**i*26*sin(pi*u))
                sq+=.12*land(t,q0+d)
            return dict(x=g['x'],y=g['y']+u_,turn=tw+g['turn'],sy=1-sq,sx=1+.7*sq)
        def mid(T0=T0,i=i):return T0+(.5+.06*i)*.5
        s.put(a,x,y,h,f=(lambda f,m:lambda t:{**f(t),'show':t<m})(f,mid()),z=3 if i<3 else 2,rate=30,name=f'pumpkin{i}')
        s.put(j,x,y,h*1.02,f=(lambda f,m:lambda t:{**f(t),'show':t>=m})(f,mid()),z=3 if i<3 else 2,rate=30,name=f'jack{i}')
    # last beat: a small one that fell off runs after them
    def late(t):
        u=lin(7.9,9.4,t);ph=(t*2.1)%1
        return dict(x=mix(1000,-300,ss(0,1,u)),y=arc(ph,260),turn=-420*(t-7.9),sy=1,show=t>7.9)
    s.put('photo-jack-smile',2560,1990,250,(.5,.9),f=lambda t:{**late(t),'turn':18*sin(t*13)},z=6,rate=30)
    tiles(s,'fence-wire',1500,2330,V*1.5,5,z=12)
    for i in range(12):
        t0=.6+i*.75;leaf(s,LV[(i*3)%14],2350,1960,170,(lambda t0,i:lambda t:(lambda u:dict(x=1300*u,y=-240*u-110*abs(sin(5*u+i)),turn=300*u+i*40,show=0<=t-t0<1.2))(max(0,t-t0)))(t0,i),z=7)
    s.cam=lambda t:(mix(1240,1440,ss(.6,2,t))+280*ss(3,4,t)*(1-ss(7,7.8,t)),mix(1500,1130,ss(.6,2,t))+240*ss(3,4,t)*(1-ss(7,7.8,t)),mix(1.7,1.02,ss(.6,2,t))+.42*ss(3,4,t)*(1-ss(7,7.8,t)));s.save()

@shot
def scarecrow_crows():
    s=Shot('scarecrow-crows',11,.9,(29,84));b=60/84;s.bg('corn-stalks',quiet=False,depth=.5,scale=1.2)
    cl=lambda t:0
    land_=[b*2,b*3.5,b*5,b*6];go=b*9.5;BX,BY,H=1440,2130,1650;up=go+.9
    sag=lambda t:sum(ss(q,q+.12,t)+.5*spring(t-q,2,3) for q in land_)*(1-ss(go,go+.2,t))
    fly=lambda t:(-60*ss(go+.1,go+.8,t)+30*sin((t-go)*9)*(1 if t>go else 0)*(1-ss(up,up+.3,t))) if t<up else -60-900*(t-up)**2*1.1-60*abs(sin((t-up)*7))
    def sc(t):
        w=ss(go,go+.3,t);return dict(turn=1.4*sag(t)+2*sin(t*1.5)*(1-w)+w*(7*sin(t*8)+(6*(t-up) if t>up else 0)),sy=1-.02*sag(t)+.05*w,sx=1+.012*sag(t)-.02*w,y=fly(t) if t>go else 0,x=(160*(t-up)**2 if t>up else 0))
    s.put('scarecrow',BX,BY,H,(.62,1),f=sc,parts=dict(arm_left=dict(f=lambda t:-3*sag(t)+(20*sin(t*18) if t>go else 3*sin(t*1.5)),rate=30),arm_right=dict(f=lambda t:3*sag(t)-(20*sin(t*18) if t>go else 3*sin(t*1.5)),rate=30),head=lambda t:3*sag(t)+(10*sin(t*9) if t>go else 0)),z=1,rate=30)
    k=H/1750
    PP=[(-800,-1335,240,0),(-400,-1370,220,1),(10,-1700,340,0),(330,-1345,310,1)]
    for i,(dx,dy,h,fl) in enumerate(PP):
        dx,dy=dx*k,dy*k;q=land_[i];sd=1 if i%2==0 else -1
        def at(t,dx=dx,dy=dy,i=i):
            g=sc(t);a=math.radians(g['turn']);py=dy*g['sy'];return dx*cos(a)-py*sin(a)+g.get('x',0),dx*sin(a)+py*cos(a)+g.get('y',0)+(12*sag(t) if i in(0,1) else 5*sag(t))
        def sit(t,q=q,i=i,at=at):
            x,y=at(t);return dict(x=x,y=y,turn=6*spring(t-q,2,3),sy=1-.12*land(t,q),show=q<=t<go+.05*i)
        def air(t,q=q,i=i,sd=sd,at=at):
            if t<q:u=lin(q-1.1,q,t);x,y=at(t);return dict(x=x+sd*1900*(1-u)**1.2,y=y-120-750*(1-u)**1.6,turn=-sd*12*(1-u),sy=1,show=t>q-1.1)
            x,y=at(t);w=ss(go,go+.4,t);return dict(x=x+(i-1.5)*150*w,y=y-120-330*w+30*sin(t*13+i*2),turn=8*sin(t*7+i),show=t>=go+.05*i)
        s.put('crow',BX,BY,h*k,(.42,.98),f=sit,parts=dict(head=(lambda i:lambda t:10*sin(t*4+i*2)*(1 if (t*1.3+i)%2<1.1 else 0))(i),tail=(lambda i:lambda t:8*sin(t*5+i))(i)),z=4,flip=bool(fl),rate=30)
        s.put('crow-flying',BX,BY,330,'mid',f=air,parts=dict(wing_left=dict(f=(lambda i:lambda t:22*sin(t*20+i))(i),rate=30),wing_right=dict(f=(lambda i:lambda t:-22*sin(t*20+i))(i),rate=30)),z=5,rate=30)
    # last beat: far away he flies back across the sky, with his friends
    J=8.2
    far=lambda dx,dy,w:lambda t:dict(x=-640*(t-J)+dx,y=dy+60*sin(t*3+w)-60*(t-J),turn=-12+7*sin(t*3+w),show=t>J)
    s.put('scarecrow',3150,560,430,'mid',f=far(0,0,0),parts=dict(arm_left=wg(1,20,12),arm_right=wg(-1,20,12)),z=-20,rate=30,name='far')
    for i,(dx,dy) in enumerate(((-330,-60),(260,-120),(330,130),(620,20))):s.put('crow-flying',3150,560,130,'mid',f=far(dx,dy,i+1),parts=dict(wing_left=wg(1,22,16+i),wing_right=wg(-1,22,16+i)),z=-21,rate=30)
    for i in range(14):
        a=-pi*(i+.5)/14;v=700+(i*97)%500;leaf(s,LV[i%14],BX,1500,150,(lambda a,v,i:lambda t:(lambda u:dict(x=v*cos(a)*u*(1-.2*u),y=v*sin(a)*u+520*u*u,turn=i*31+240*u,show=0<=t-go<2.2))(max(0,t-go)))(a,v,i),z=6)
    s.cam=lambda t:(1440,mix(1080,1000,ss(2,4.6,t))+0*ss(J,J+.5,t),mix(1,1.13,ss(2,4.6,t))-.13*ss(go,go+.5,t)+.12*ss(J,J+1.6,t));s.save()

@shot
def bear_hive():
    s=Shot('bear-hive',10,.9,(41,108));b=60/108;s.bg('trail-leaves',quiet=True,depth=.4,scale=1.15)
    s.put('photo-stone-wall',500,2300,330,z=9,depth=1.2);hx=2060;stuck=b*8;run=b*12
    def bear(t):
        x=mix(-1500,0,ss(.2,1.6,t))+300*ss(1.8,3.2,t);tu=12*ss(2.0,3.2,t);y=-30*abs(sin(t*8))*(1-ss(1.4,1.6,t))
        if t>stuck-.35:u=ss(stuck-.35,stuck,t);tu+=10*u;x+=130*u
        if t>stuck:u=ss(stuck,stuck+.5,t);tu-=24*u;x-=260*u;tu+=9*sin((t-stuck)*16)*ss(stuck+.3,stuck+.7,t)*(1-ss(run-.3,run,t));y-=60*abs(sin((t-stuck)*8))*(1-ss(run-.3,run,t))
        g=dict(x=x,y=y,turn=tu,sy=1+.025*sin(t*4),sx=1)
        if t>run:q=t-run;g.update(x=x-900*q-700*q*q,y=-130*abs(sin(q*11)),turn=8*sin(q*11)-4,sx=-1)
        return g
    s.put('photo-bear',960,2060,1300,(.45,1),f=bear,parts=dict(head=lambda t:5*sin(t*3) if t<stuck else 5*sin(t*20)),z=2,rate=30)
    def headpos(t):
        g=bear(t);a=math.radians(g['turn']);px,py=(460*g['sx'],-1080);return 960+g['x']+px*cos(a)-py*sin(a),2060+g['y']+px*sin(a)+py*cos(a)
    def hive(t):
        if t<stuck:return dict(turn=3*sin(t*30)*ss(1.8,3,t)*.6,sy=1+.03*sin(t*9)*ss(1.8,3,t))
        X,Y=headpos(t);g=bear(t);return dict(x=X-hx,y=Y-1960+430,turn=g['turn']-8+10*spring(t-stuck,2,2))
    s.put('hives',hx,1960+100,880,(.5,1),f=lambda t:{**hive(t),'y':hive(t).get('y',0)},z=3,rate=30)
    r=random.Random(9)
    for i in range(22):
        t0=1.9+i*.13;ph=r.uniform(0,6);R0=r.uniform(150,480);om=r.uniform(3.5,6);dl=i*.055
        def f(t,t0=t0,ph=ph,R0=R0,om=om,dl=dl,i=i):
            u=max(0,t-t0);k=ss(.1,1.2,u)
            if t<run:cx,cy=mix(hx,1700,k),mix(1600,1180,k)
            else:cx,cy=1700,1180
            x=cx+R0*k*cos(om*t+ph);y=cy+.75*R0*k*sin(om*1.3*t+ph)
            AR=[(-620+90*k,0) for k in range(12)]+[(-620+95*k,s_*88*k) for s_ in(-1,1) for k in(1,2,3,4,5)]
            if t>run+.2:  # they fall in line, one behind the other
                w=ss(run+.2+.02*i,run+1.0+.02*i,t);q=max(0,t-run-2.4);lx=1440+AR[i][0]+90*ss(run+1.9,run+2.35,t)-1500*q-3200*q*q+9*sin(t*7+i);ly=1080+AR[i][1]+12*sin(t*6+i*2);x=mix(x,lx,w);y=mix(y,ly,w)
            return dict(x=x,y=y,turn=mix(30*sin(om*t+ph),-80,ss(run+.3,run+.9,t)),show=t>=t0)
        s.put('bumblebee' if i%2 else 'honeybee',0,0,170,'mid',f=f,parts=dict(wing_left=flap(.13,15,'x',i),wing_right=flap(.13,15,'x',i)),z=5,rate=30)
    s.cam=lambda t:(mix(1440,1600,ss(1.6,3.4,t)*(1-ss(run-.4,run+.4,t))),mix(1080,1250,ss(1.6,3.4,t)*(1-ss(run-.4,run+.4,t))),1+.3*ss(1.6,3.4,t)*(1-ss(run-.4,run+.4,t)));s.save()

@shot
def pig_trampoline():
    s=Shot('pig-trampoline',11,.9,(22,120));b=.5
    sky(s,'hay-field',.27,2.1,180)
    s.put('barn',560,1830,760,z=-10,depth=.8);TY=1990
    H=[(b*2,b*2,520),(b*4,b*3,1050),(b*7,b*9,5200)] # start, length, height
    end=b*16
    hits=[b*2,b*4,b*7,end]
    def pig(t):
        y=-330;tu=0;air=0
        for a,d,h in H:
            u=(t-a)/d
            if 0<=u<1:y=-330+arc(u,h);tu={520:14*sin(pi*u),1050:360*ss(.15,.85,u),5200:-720*ss(.1,.9,u)}[h];air=1
        if t<b*2:y=-330-40*abs(sin(t*2*pi))*0+30*ss(b*1,b*1.8,t)
        sq=sum(.22*land(t,q,7,2.4) for q in hits)
        if t>end:y=-330
        return dict(y=y+90*sum(land(t,q,8,2.4) for q in hits),turn=tu,sy=1-sq,sx=1+.6*sq)
    s.put('pig',1480,TY,760,'mid',f=pig,parts=dict(head=lambda t:8*sin(t*5),tail=lambda t:20*sin(t*9),front_leg=lambda t:20*sin(t*8),hind_leg=lambda t:-20*sin(t*8)),z=4,rate=30)
    bed=lambda t:sum(land(t,q,5,2.4) for q in hits)
    s.put('trampoline',1480,TY+260,620,f=lambda t:dict(sy=1-.18*bed(t),sx=1+.05*bed(t)),z=2,rate=30)
    s.put('hen',420,2140,430,f=lambda t:dict(y=hop(t,end+.02,.7,330),turn=10*sin(t*3)*0),parts=dict(head=lambda t:5*sin(t*4)),z=5)
    # up there
    for i,(x,y,h,n) in enumerate(((700,-300,520,'cloud-hollar'),(2300,-900,480,'cloud-hollar'),(2620,-1650,560,'photo-cloud-big'),(500,-2300,480,'cloud-hollar'))):s.put(n,x,y,h,'mid',f=(lambda i:lambda t:dict(x=30*t*(-1)**i))(i),z=-5 if i%2 else 6)
    s.put('goose' if 0 else 'crow-flying',2350,-1400,460,'mid',f=lambda t:dict(x=-120*(t-4),turn=10*sin(t*2)),parts=dict(wing_left=wg(1),wing_right=wg(-1)),z=3)
    s.put('sun-woodcut',2230,-3230,950,'mid',f=lambda t:dict(turn=9*sin(t*1.2),y=-60*0),z=-4,rate=15)
    # last beat: something else goes up behind
    s.put('guernsey-cow',2480,1870,560,'mid',f=lambda t:(lambda u:dict(y=arc(u,2300) if 0<u<1.0 else 0,turn=300*u if 0<u<1 else 0,show=True))((t-end-.05)/2.6),parts=dict(tail=lambda t:8*sin(t*4),head=lambda t:6*sin(t*3)),z=1,rate=30)
    def cam(t):
        y=1200
        if b*7<t<end:y=min(1200,1990+pig(t)['y']-(-330)-560)
        return (1440+40*0,y,1)
    s.cam=cam;s.save()

@shot
def jack_night():
    s=Shot('jack-night',10.4,.1,(9,72));b=60/72;s.bg('night-stars',quiet=False,depth=.15,scale=1.15)
    wide(s,'photo-stone-wall',3900,1700,z=6,depth=1)
    suck=b*3;gulp=b*6.2;burp=b*9
    X,Y=1440,1770
    def moon(t):
        if t<gulp:u=ss(suck,gulp,t);k=u*u;return dict(x=mix(0,X+60-2150,k)+90*sin(u*9)*u*(1-u)*4,y=mix(0,1420-480,k),s=mix(1,.12,k),turn=-300*k,show=True)
        return dict(show=False)
    s.put('photo-moon-full',2150,480,760,'mid',f=moon,z=2,rate=30)
    puff=lambda t:.14*ss(gulp,gulp+.15,t)*(1-ss(burp-.05,burp+.1,t))+.04*sin(t*3)
    def mid(t):
        k=puff(t);sh=ss(gulp+1,burp-.1,t)*(1 if t<burp else 0);lean=-7*ss(suck-.4,suck,t)*(1-ss(gulp,gulp+.2,t))
        return dict(sx=1+k+.05*sh*sin(t*40),sy=1+k*.6-.12*land(t,burp),turn=lean+3*sin(t*2*pi/(b*2))*(1 if t<suck-.4 or t>burp+.6 else .3)+4*sh*sin(t*33),y=-140*dec(t,burp,5)*0)
    s.put('photo-jack-smile',X,Y,980,f=lambda t:{**mid(t),'show':t<suck-.3 or gulp<=t<burp or t>burp+1.0},z=4,rate=30,name='smile')
    s.put('photo-jack-yell',X,Y,960,f=lambda t:{**mid(t),'show':not(t<suck-.3 or gulp<=t<burp or t>burp+1.0)},z=4,rate=30,name='yell')
    look=lambda t,d:dict(turn=d*(6*sin(t*2*pi/(b*2)) if t<suck else mix(-4,12,ss(gulp,gulp+.4,t))),y=-60*sum(max(0,-land(t,q,3,1.5)) for q in(gulp,burp)),sy=1-.06*land(t,burp))
    s.put('photo-jack-o-lantern',480,1790,560,f=lambda t:look(t,1),z=3,rate=30);s.put('photo-jack-smile',2430,1780,520,f=lambda t:look(t,-1),z=3,rate=30,flip=True)
    # the moon comes back, a little less of it
    s.put('photo-moon-crescent',X+60,1400,620,'mid',f=lambda t:(lambda u:dict(x=mix(0,2150-X-60,ss(0,1,u))+0,y=mix(0,480-1400,1-(1-min(1,u))**2.2),s=mix(.1,1,ss(0,.8,u)),turn=-720*(1-ss(0,1,u))+6*spring(t-burp-1.2,1,1.2),show=u>0))((t-burp)/1.2),z=5,rate=30)
    s.put('photo-smoke-low',X+100,1430,120,'mid',f=lambda t:(lambda u:dict(x=240*u,y=-190*u,s=.4+2.0*u,show=0<u<.9))(t-burp),z=5,rate=30)
    for i in range(9):leaf(s,LV[(i*3)%14],0,0,170,(lambda i:lambda t:(lambda u:dict(x=mix(300+i*330 if i%2 else 2900-i*180,X+40,ss(0,1,u)**1.5),y=mix(1650-(i*170)%500,1420,u),turn=i*40+500*u,s=1-.8*u,show=0<u<1))((t-suck-.12*i)/1.1))(i),z=5)
    s.put('owl-flying',400,500,360,'mid',f=lambda t:dict(x=-900+640*max(0,t-8.6),y=70*sin(t*2)),parts=dict(wing=wg(1,18,7),wing_far=wg(-1,18,7)),z=1,rate=30)
    s.cam=lambda t:(mix(1440,1470,0),mix(1080,1220,ss(suck-1,gulp,t)*(1-ss(burp,burp+.8,t))),1+.28*ss(suck-1,gulp,t)*(1-ss(burp,burp+.8,t)));s.save()

@shot
def fall_wreath():
    s=Shot('fall-wreath',11,.3,(37,100));b=.6;s.bg('boards',quiet=True,depth=1,scale=1.15);r=random.Random(5)
    ring=b*5;face=b*8;sn=b*13;N=66;K=44
    F=[]  # places of the face: brows, mouth, outline
    for i in range(N):
        if i<K:a=2*pi*i/K-pi/2;w=70*(i%2);F.append((1440+(960-w)*cos(a),1080+(930-w)*sin(a),math.degrees(a)+90))
        else:u=(i-K)/(N-K-1);a=mix(pi*.12,pi*.88,u);w=90*(i%2);F.append((1440+(570-w)*cos(a),1050+(560-w)*sin(a),math.degrees(a)-90))
    sneeze=lambda t:ss(sn-1.1,sn-.1,t)*(1 if t<sn else 0)
    def place(i,t,t0,ph):
        a=2*pi*i/N-pi/2+.10*max(0,t-t0);rx=(1440+(840-110*(i%2))*cos(a),1080+(840-110*(i%2))*sin(a),math.degrees(a)+90);k=ss(face+.01*i,face+.7+.01*i,t);x,y,q=[mix(p,z,k) for p,z in zip(rx,(F[i][0],F[i][1],F[i][2]+(360 if F[i][2]-rx[2]<-180 else 0)))]
        u=ss(t0,t0+.8,t);sx,sy=1440+2300*cos(ph),1080+1900*sin(ph);x,y=mix(sx,x,u),mix(sy,y,u)
        z=1-.07*sneeze(t);x=1440+(x-1440)*z+5*sneeze(t)*sin(t*50+i);y=1080+(y-1080)*z
        if i>=K and t>face:y+=26*sin(t*2*pi/b/2)*(1-ss(sn-1.2,sn-1,t));
        if t>sn:v=t-sn;c=math.atan2(y-1080,x-1440)+ (i%5-2)*.12;D=(2300+(i*331)%1500)*(1-math.exp(-1.5*v));x+=D*cos(c);y+=D*sin(c);q+=v*(400 if i%2 else -350)
        return x,y,q+240*(1-u)
    for i in range(N):
        t0=.1+i*.036;ph=r.uniform(0,2*pi);leaf(s,([LV[7],LV[9],LV[8],LV[12],LV[7],LV[10],LV[8]][i%7] if i<K else LV[7+i%2]),0,0,520 if i<K else 380,(lambda i,t0,ph:lambda t:(lambda p:dict(x=p[0],y=p[1],turn=p[2],s=1+.35*(1-ss(t0,t0+.9,t))))(place(i,t,t0,ph)))(i,t0,ph),z=2+i%3)
    def eye(side):
        def f(t):
            u=ss(face+.1,face+.9,t);a=pi*(.75 if side<0 else .25)+.1*t;x=mix(1440+800*cos(a),1440+side*330,u);y=mix(1080+800*sin(a),830,u);v=max(0,t-sn);w=sneeze(t)
            near=ss(1.8 if side<0 else 2.1,2.6 if side<0 else 2.9,t);x=mix(1440+side*2400,x,near)
            wink=(1-.85*(ss(sn-2.9,sn-2.75,t)*(1-ss(sn-2.45,sn-2.3,t)))) if side>0 else 1
            return dict(x=x+side*2300*(1-math.exp(-1.6*v)),y=y-60*w-900*v,turn=side*(-20*w)+ (v*300*side),sy=wink*(1-.55*w),sx=1+.05*w,)
        return f
    for sd in(-1,1):s.put('photo-pumpkin-round',0,0,400,'mid',f=eye(sd),z=6,rate=30)
    s.put('acorn',0,0,330,'mid',f=lambda t:(lambda u,v,w:dict(x=1440+(1-u)*200,y=mix(2600,1110,u)-70*w-2600*v,turn=8*sin(t*3)+14*w*sin(t*30)+v*500,s=1+.25*w))(ss(face+.5,face+1.2,t),max(0,t-sn),sneeze(t)),z=7,rate=30)
    def back(t):  # last beat: one eye rolls home
        u=max(0,t-sn-1.3);d=ss(0,1.5,u);return dict(x=mix(1900,0,d)-70*spring(u-1.5,.8,1.6),turn=mix(720,0,d)-14*spring(u-1.5,.8,1.6),show=u>0)
    s.put('photo-pumpkin-round',1440,1080,460,'mid',f=back,z=6,rate=30,name='back')
    s.cam=lambda t:(1440,1080,1+.12*ss(face,sn-.1,t)-.12*ss(sn,sn+.15,t)+.02*spring(t-sn,5,3)+.35*ss(sn+.9,10.8,t));s.save()
@shot
def whack_gopher():
    s=Shot('whack-gopher',11,.9,(33,120));b=.5;s.bg('field-clouds',quiet=False,depth=.3,scale=1.15)
    G=b*13
    def big(t):
        u=ss(G,G+2.2,t);return dict(y=1500*(1-u)-60*abs(sin(pi*(t-G)/b/2))*(1-ss(G+2,G+2.2,t))+14*sin(t*2),turn=2*sin(t*1.5),show=t>G-.1)
    s.put('gopher',1500,1800,1600,f=big,z=-30,depth=.5,rate=30)
    wide(s,'forest-front',3700,1080,z=-20,depth=.6);wide(s,'photo-hillside',3900,1560,z=-18,depth=.9) if 0 else None
    P=[(520,1800,430,'photo-pumpkin-round'),(1440,1700,400,'photo-pumpkin-tall-stem'),(2350,1800,430,'photo-pumpkin-round'),(960,2090,520,'photo-pumpkin-tall-stem'),(1930,2100,540,'photo-pumpkin-round')]
    order=[(1,b*2),(3,b*4),(2,b*6),(4,b*8),(0,b*9.5),(1,b*11)]
    for i,(x,y,h,n) in enumerate(P):
        ups=[(q-.62,q-.06) for k,q in order if k==i]
        def pk(t,i=i,ups=ups):
            u=max([ss(a,a+.16,t)*(1-ss(c,c+.07,t)) for a,c in ups] or [0]);return u
        s.put('gopher',x,y-20,h*1.02,f=(lambda pk,h,i:lambda t:dict(y=h*.62*(1-pk(t))-h*.52,turn=4*sin(t*14),show=pk(t)>.02))(pk,h,i),z=2+y//400*4,flip=i in(2,4),rate=30)
        hits=[q for k,q in order if k==i]
        s.put(n,x,y,h,f=(lambda hits:lambda t:(lambda q:dict(sy=1-q,sx=1+.6*q))(sum((.42 if t-a<3 else 0)*land(t,a,5,2.2) for a in hits)))(hits),z=4+y//400*4,rate=30,name=f'pump{i}')
    Q=[(0,2700,200)]
    for k,q in order:x,y,h,_=P[k];Q+=[(q-.3,x+90,y-h-560),(q-.1,x+90,y-h-560)]
    def ham(t):
        x,y=path(Q+[(b*12.2,1700,560),(G+1.6,1700,560),(G+3.4,3300,-900)],t);hit=max(ss(q-.11,q,t)*(1-ss(q+.1,q+.28,t)) for _,q in order);fr=ss(G+.6,G+1.6,t)
        return dict(x=x-1200+10*sin(t*60)*fr*(1-ss(G+2,G+2.3,t)),y=y+470*hit,turn=mix(-58+74*hit,-22,ss(b*11.6,b*12.2,t)))
    s.put('hammer',0,0,800,(.02,.72),f=ham,z=60,rate=30)
    for j,(k,q) in enumerate(order):
        x,y,h,_=P[k]
        for i in range(4):leaf(s,LV[(j*3+i)%14],x,y-h*.4,170,(lambda q,i:lambda t:(lambda u:dict(x=(i-1.5)*430*u,y=-560*u+900*u*u,turn=(i*90)+400*u*(-1)**i,show=0<=t-q<1.1))(max(0,t-q)))(q,i),z=59)
    shake=lambda t:sum(dec(t,q,9)*sin(70*(t-q)) for _,q in order)
    s.cam=lambda t:(1440,1080+20*shake(t)+(9*sin(t*40)*ss(G,G+.4,t)*(1-ss(G+1.8,G+2.2,t))),mix(1.12,1,ss(G-.6,G+.8,t)));s.save()

@shot
def rain_umbrella():
    s=Shot('rain-umbrella',10.4,.9,(55,96));b=60/96;s.bg('city-dusk',quiet=False,depth=.4,scale=1.2)
    top=lambda x:680+ (x-1440)**2/1500
    HIT=[(b*2,'pug',1500),(b*4,'cat-face-tabby',1100),(b*6,'dachshund',1750),(b*7.5,'corgi',1080),(b*9,'poodle',1800),(b*10.5,'cat-face-siamese',1150)]
    BIG=b*12.5
    def lady(t):
        k=sum(.05*land(t,q,7,3) for q,_,_ in HIT)+.0;q=.16*ss(BIG,BIG+.12,t)+.12*land(t,BIG,3.5,1.6)
        return dict(sy=1-k-q,sx=1+.4*k+.25*q,turn=2*sin(t*1.4)+sum(3*spring(t-q0,3,5)*(1 if x>1440 else -1) for q0,_,x in HIT))
    s.put('umbrella-lady',1400,2330,1950,f=lady,parts=dict(head=lambda t:3*sin(t*1.7)),z=4,rate=30)
    for i,(q,n,x) in enumerate(HIT):
        sd=1 if x>1440 else -1;h=400 if 'cat' in n else 480
        def f(t,q=q,x=x,sd=sd,i=i):
            u=t-q
            if u<0:return dict(x=x,y=top(x)-120+1900*u,turn=-160*u*sd,show=u>-.8,sy=1.08)
            return dict(x=x+sd*(560*u+200*u*u),y=top(x)-120-900*u+1500*u*u,turn=sd*(260*u),sy=1-.25*land(t,q,9,3),show=u<2.0)
        s.put(n,0,0,h,'mid',f=f,z=5,rate=30)
    R_=random.Random(4);D='airedale beagle poodle pug whippet terrier corgi schnauzer dachshund beagle cat-face-black cat-face-tabby cat-face-siamese yorkshire'.split()
    for i in range(14):
        t0=.1+i*.52;x=R_.uniform(0,2880);k=R_.uniform(.45,.8);far=i%3
        x=(170,2700,430,2480)[i%4]+R_.uniform(-60,60)
        s.put(D[i%14],x,-300,(290,320,620)[2-far if far else 2],'mid',f=(lambda t0,k,i:lambda t:(lambda u:dict(y=2900*k*u+500*u*u,turn=(-1)**i*(40+130*k)*u,show=0<=u<1.7 and t<b*12+.4))(t-t0))(t0,k,i),z=8 if far==0 else 1,rate=30,flip=bool(i%2))
    s.put('saint-bernard',1430,760,760,f=lambda t:(lambda u:dict(y=-2600*max(0,-u)*1.0+(.28*1650*(.62) if u>0 else 0)*ss(0,.12,u)+(150*land(t,BIG,3.5,1.6)*.8 if u>0 else 0),show=u>-1.1,sy=1-.14*land(t,BIG,6,2.4),turn=3*sin(t*1.3)))(t-BIG),z=6,rate=30)
    s.cam=lambda t:(1440,1080+18*dec(t,BIG,6)*sin(t*60)-60*ss(BIG+.5,BIG+2,t),mix(1.12,1,ss(b*3,b*6,t))+.1*ss(BIG+.5,BIG+2.2,t));s.save()
@shot
def planet_farm():
    s=Shot('planet-farm',11,.1,(71,104));b=60/104;sky(s,'night-stars',0,1.9,1900)
    CX,CY,RR=1440,2900,1500;w=-15
    def on(a0,lift=0,sc=1):
        def f(t,a0=a0):
            a=math.radians(a0+w*t);r_=RR+lift;return dict(x=r_*sin(a),y=-r_*cos(a),turn=a0+w*t)
        return f
    s.put('photo-moon-full',CX,CY,2*RR+30,'mid',f=lambda t:dict(turn=w*t),z=0,rate=30)
    for n,a0,h in (('barn',-24,520),('winter-tree',-46,520),('silo',28,460),('photo-hay-bale',44,200),('summer-tree',60,560),('scarecrow',78,380),('fence-poles',92,200),('winter-trees',112,560),('haystack',130,190),('photo-barn',150,420),('summer-tree',176,560),('fence-corner',198,300),('silo',222,460),('winter-tree',252,560),('photo-hay-bale',275,200),('haystack',292,190)):
        s.put(n,CX,CY+18,h,f=on(a0),z=-1 if h>300 else 1,rate=30)
    s.put('photo-tractor-fordson',CX,CY-RR+22,430,f=lambda t:dict(y=-9*abs(sin(t*13)),turn=1.5*sin(t*11)),z=4,rate=30)
    for i in range(16):
        t0=.2+i*.62;s.put('photo-smoke-low',CX+20,CY-RR-430,70,'mid',f=(lambda t0:lambda t:(lambda u:dict(x=-420*u,y=-240*u,s=.4+1.1*u,turn=-20*u,show=0<=u<1.1))(t-t0))(t0),z=3,rate=30)
    for i in range(9):   # a pumpkin for every beat, laid behind the tractor
        t0=b*2*(i+1);s.put('photo-pumpkin-little',CX,CY+14,130,f=(lambda t0:lambda t:(lambda a:dict(x=RR*sin(a),y=-RR*cos(a),turn=math.degrees(a),s=.25+.75*lin(t0,t0+.12,t),sy=1-.3*land(t,t0+.12,6,3),show=t>=t0))(math.radians(-9+w*(t-t0))))(t0),z=2,rate=30)
    J=b*11   # the cow over the tractor
    def cow(t):
        u=(t-J)/1.5;a=math.radians(-0+12);
        if u<=0:q=math.radians(26+w*(t-J));return dict(x=RR*sin(q),y=-RR*cos(q),turn=26+w*(t-J)+5*ss(J-.45,J-.08,t),sy=1-.24*ss(J-.45,J-.08,t),sx=1+.1*ss(J-.45,J-.08,t))
        if u<1:q=math.radians(mix(26,-26,u));L=RR+4*760*u*(1-u);return dict(x=L*sin(q),y=-L*cos(q),turn=mix(26,-26,u)+(18*(u-.5)*2*-1+5)*sin(pi*min(u*3,.5))+(-18+0)*0,sy=mix(.76,1,min(1,u*8))*1,sx=1+.08*sin(pi*u))
        q=math.radians(-26+w*(t-J-1.5));return dict(x=RR*sin(q),y=-RR*cos(q),turn=-26+w*(t-J-1.5)-13*math.exp(-9*(t-J-1.5)),sy=1-.24*land(t,J+1.5,5,2.4))
    s.put('guernsey-cow',CX,CY+18,330,f=cow,parts=dict(front_leg=lambda t:14*sin(t*9),hind_leg=lambda t:-10*sin(t*9),tail=lambda t:9*sin(t*6)),z=5,rate=30)
    s.put('moon-face',2380,560,420,'mid',f=lambda t:dict(turn=5*sin(t),x=-60*t),z=-8,depth=.35)
    s.cam=lambda t:(1440,mix(1130,2700,ss(8.2,10.6,t)),mix(1.25,1,ss(0,3,t))*mix(1,.46,ss(8.2,10.6,t)));s.save()

@shot
def weathercock_storm():
    s=Shot('weathercock-storm',10.4,.3,(13,92));b=60/92;s.bg('field-storm',quiet=False,depth=.25,scale=1.2)
    B=mask('barn');bw,bh=B[2]-B[0],B[3]-B[1];BH=1900;W=BH*bw/bh;TX,TY=1380,1130
    s.put('barn',TX,TY,BH,(.47,0),z=2)
    Z=b*6;CR=b*9
    gust=lambda t:ss(.3,3.2,t)
    def cock(t):
        c=cos(t*3+6*gust(t)*t*.35);c=c if abs(c)>.12 else .12*(1 if c>=0 else -1);return dict(sx=c,turn=3*sin(t*9)*gust(t),show=t<Z+.12)
    s.put('weathercock',TX,TY+30,880,f=cock,z=1,rate=30)
    s.put('photo-lightning-tree',TX+10,TY-760,1500,(.5,1),f=lambda t:dict(show=Z<=t<Z+.10 or Z+.17<=t<Z+.24,sx=1 if t<Z+.12 else -1),z=6,rate=30)
    s.put('photo-lightning',420,900,900,(.3,1),f=lambda t:dict(show=b*3<=t<b*3+.13),z=-5,rate=30)
    s.put('photo-lightning-thin',2500,1000,1000,(.7,1),f=lambda t:dict(show=b*4.5<=t<b*4.5+.13),z=-5,rate=30)
    def roo(t):
        q=sum(land(t,x,7,3) for x in(Z+.12,));cw=sum(ss(c-.25,c,t)*(1-ss(c+.5,c+.7,t)) for c in(CR,CR+b*2.2))
        return dict(show=t>=Z+.12,turn=12*sin(t*50)*(1-ss(Z+.2,Z+1.2,t))+18*cw+0,sy=1-.2*q+.12*cw,sx=1+.1*q-.05*cw,y=-60*abs(sin((t-Z)*9))*(1-ss(Z+.3,Z+1.1,t)))
    s.put('rooster-tall',TX+40,TY+62,820,(.45,1),f=roo,parts=dict(head=lambda t:5*sin(t*22)*(1-ss(Z+1,Z+1.6,t)),tail=lambda t:3*sin(t*9)),z=1,rate=30)
    for i in range(5):s.put('photo-smoke-low',TX+(i-2)*90,TY-330-90*(i%2),130,'mid',f=(lambda i:lambda t:(lambda u:dict(x=130*u+40*sin(u*4+i),y=-420*u,s=.4+1.3*u,turn=20*u,show=0<=u<1.5))(t-Z-.15-.16*i))(i),z=5,rate=30)
    s.put('sun-woodcut',2330,1900,860,'mid',f=lambda t:(lambda u:dict(y=-1420*u-70*spring(t-CR-.5,1.6,2.5),show=t>CR+.1,turn=-14*(1-u)+7*sin(t*3)*u,sy=1+.12*spring(t-CR-.4,2,3)))(ss(CR+.1,CR+.5,t)),z=0,depth=.7,rate=30)
    for i in range(12):leaf(s,LV[i%14],-300,300+i*150,210,(lambda i:lambda t:(lambda u:dict(x=2700*u,y=160*sin(u*5+i),turn=520*u+i*50,show=0<=u<1.4 and t<Z+1.5))(t-i*.33))(i),z=7 if i%2 else -2)
    s.cam=lambda t:(1440+16*dec(t,Z,5)*sin(t*70),1080+16*dec(t,Z,5)*sin(t*83),mix(1.0,1.2,ss(.5,Z,t))-.2*ss(CR-.1,CR+.6,t));s.save()

@shot
def cow_cloud():
    s=Shot('cow-cloud',11,.9,(44,84));b=60/84;sky(s,'orchard',.68,1.7,520)
    up=b*3;eat=[b*k for k in(8,9,10,11,12)]
    def cow(t):
        u=ss(up,b*7.2,t);return dict(y=-1900*u+18*sin(t*2)*u,x=250*u*0+20*sin(t*1.3)*u,turn=5*sin(t*1.6)*u-4*ss(up-.4,up,t)*(1-u)+sum(3*land(t,q,5,2) for q in eat))
    s.put('guernsey-cow',1700,2000,880,'foot',f=cow,parts=dict(head=lambda t:(-8 if t<up else 12*abs(sin(pi*(t/b)))-6 if eat[0]-.4<t<eat[-1]+.5 else 4*sin(t*2)),front_leg=lambda t:12*sin(t*2.4)*ss(up,up+.5,t),front_leg_far=lambda t:-12*sin(t*2.1)*ss(up,up+.5,t),hind_leg=lambda t:9*sin(t*2+1)*ss(up,up+.5,t),tail=lambda t:9*sin(t*4)),z=4,rate=30)
    s.put('weather-balloon',1780,1190,1080,(.5,1),f=lambda t:(lambda g:dict(x=g['x'],y=g['y']+(0 if t>.0 else 0),turn=6*sin(t*1.2),sy=mix(.9,1,ss(0,up,t))))(cow(t)),z=3,rate=30)
    s.put('farmer',560,2130,760,f=lambda t:dict(turn=4*sin(t*4)),parts=dict(head=lambda t:(8 if t<up+1 else -8)),z=6,rate=30,flip=False)
    s.put('fence-poles',2500,2230,380,z=7,depth=1.15)
    B=mask('cloud-hollar')
    def cl(t):
        k=sum(ss(q,q+.12,t) for q in eat);return dict(s=max(.02,1-k*.2+.05*sum(land(t,q,8,3) for q in eat)),y=10*sin(t*1.5),show=k<4.95)
    s.put('cloud-hollar',1290,-560,640,(1,.5),f=lambda t:{**cl(t),'x':-60+20*sin(t*1.3)},z=5,rate=30)
    s.put('cloud-hollar',2500,-900,360,'mid',f=lambda t:dict(x=-30*t),z=-3,depth=.7);s.put('sun-woodcut',2420,-560,520,'mid',f=lambda t:dict(turn=8*sin(t)),z=-6,depth=.6)
    # last beat: the cloud comes out as rain on the farmer's side: one small bolt
    R=eat[-1]+.7
    s.put('photo-lightning-thin',2010,40,900,(.5,0),f=lambda t:dict(show=R+.35<=t<R+.5 or R+.6<=t<R+.68),z=3,rate=30)
    s.put('photo-smoke-low',2160,-330,170,'mid',f=lambda t:(lambda u:dict(x=420*u,y=-60*u,s=.4+1.8*u,show=0<=u<1.3))(t-R),z=3,rate=30)
    s.cam=lambda t:(mix(1440,1500,0),mix(1090,-790,ss(up+.2,b*7.2,t)),1);s.save()

@shot
def turkey_disguise():
    s=Shot('turkey-disguise',11,.9,(18,108));b=60/108;s.bg('pumpkin-patch',quiet=False,depth=.4,scale=1.18)
    hide=b*6;come=b*7;leave=b*12;go=b*15.5;Y=1960
    J=[(560,'photo-jack-o-lantern',560),(1440,'photo-jack-smile',820),(2330,'photo-jack-yell',640)]
    for x,n,h in (J[0],J[2]):s.put(n,x,Y,h,z=5,f=(lambda x:lambda t:dict(turn=5*spring(t-hide,2,3)+(8*ss(go+.6,go+.9,t)*(1 if x<1440 else -1))))(x))
    def tk(t):
        w=ss(0,1.7,t);v=lin(hide-.75,hide,t);x=mix(mix(-900,960,w),1440,v);d=ss(hide-.25,hide,t);y=Y+90*(1-v)-20-24*abs(sin(t*12))*(1-ss(1.5,1.7,t))-4*1000*v*(1-v)*.85
        if t>go:q=t-go;x=1440+900*q*q*.55+180*q;y=Y+10-46*abs(sin(q*15))
        return x,y,d
    s.put('photo-turkey-walking',0,0,900,f=lambda t:(lambda p:dict(x=p[0],y=p[1]+(260*p[2] if t<go-.5 else 0),turn=4*sin(t*12)*(1-p[2])*(t<1.7 or t>go),show=t<hide-.375))(tk(t)),parts=dict(leg=dict(f=lambda t:12*sin(t*13) if t<1.6 or t>go else 0,rate=30),leg_far=dict(f=lambda t:-12*sin(t*13) if t<1.6 or t>go else 0,rate=30),head=lambda t:8*sin(t*9)),z=8,rate=30)
    s.put('photo-turkey-walking',0,0,900,f=lambda t:(lambda p:dict(x=p[0],y=p[1]+(260*p[2] if t<go-.5 else 0),turn=4*sin(t*12)*(1-p[2])*(t<1.7 or t>go),show=hide-.375<=t<hide or t>go-.5))(tk(t)),parts=dict(leg=dict(f=lambda t:12*sin(t*13) if t<1.6 or t>go else 0,rate=30),leg_far=dict(f=lambda t:-12*sin(t*13) if t<1.6 or t>go else 0,rate=30),head=lambda t:8*sin(t*9)),z=4,rate=30)
    def jk(t):
        j=300*ss(go-.5,go-.1,t);x,y,_=tk(t);sq=.2*land(t,hide,6,2.5)
        if t>go:return dict(x=x-1440,y=y-Y-j,turn=5*sin((t-go)*15))
        return dict(y=-j-(0),sy=1-sq,sx=1+.6*sq,turn=2.5*sin(t*37)*ss(come+1,come+1.6,t)*(1-ss(leave+.4,leave+.9,t)))
    s.put('photo-jack-smile',1440,Y,820,f=jk,z=5,rate=30)
    def fm(t):
        u=ss(come,come+1.6,t);v=ss(leave,leave+1.8,t);st=(1 if come<t<come+1.6 or leave<t<leave+1.8 else 0);return dict(x=mix(-900,900,u)+3300*v,y=-26*abs(sin(t*8))*st,turn=3*sin(t*8)*st+9*ss(come+1.8,come+2.2,t)*(1-ss(leave-.4,leave,t)))
    s.put('farmer',0,2290,1650,f=fm,parts=dict(head=lambda t:(8*sin((t-come-1.8)*3.5) if come+1.8<t<leave else 0),leg=lambda t:8*sin(t*8)*(1 if come<t<come+1.6 or leave<t<leave+1.8 else 0),leg_far=lambda t:-8*sin(t*8)*(1 if come<t<come+1.6 or leave<t<leave+1.8 else 0)),z=9,rate=30)
    s.cam=lambda t:(1440,mix(1080,1230,ss(come+1.2,come+2.6,t)*(1-ss(go-.2,go+.6,t))),1+.18*ss(come+1.2,come+2.6,t)*(1-ss(go-.2,go+.6,t)));s.save()

@shot
def mouse_wolf():
    s=Shot('mouse-wolf',11,.1,(33,76));b=60/76;s.bg('night-lake',quiet=False,depth=.12,scale=1.2)
    s.put('photo-moon-crescent',420,460,420,'mid',z=-40,depth=.1)
    c1=b*3;turnb=b*6.5;c2=b*8;dog=b*10.5
    def cat(t):
        u=ss(c1,c1+1.5,t)*(1-ss(turnb-.15,turnb+.15,t));v=ss(c2,c2+1.2,t);d=ss(dog+1.1,dog+1.5,t)
        return dict(y=2300-1950*max(u*.92,v)+1950*d,turn=5*sin(t*1.3)+8*ss(dog+.5,dog+.9,t),s=1+.12*v)
    s.put('wolf-face',1560,1700,1560,f=cat,parts=dict(earl=lambda t:4*sin(t*7)*(1 if (t%1.7)<.5 else 0),earr=lambda t:-4*sin(t*8)*(1 if (t%2.1)<.5 else 0)),z=-10,depth=.7,rate=30)
    s.put('saint-bernard',1250,2150,1980,f=lambda t:dict(y=2000*(1-ss(dog,dog+1.0,t)),turn=2*sin(t*2)),z=-20,depth=.6,rate=30)
    wide(s,'photo-pine-edge',3700,1150,z=-4,depth=.9)
    wide(s,'photo-stone-wall',3900,1830,z=6)
    def mouse(t):
        x=path([(0,-60,0),(b*4.5,900,0),(dog+.2,1050,0),(dog+1.9,1050,0),(11,2600,0)],t,False)[0];mv=1 if t<b*4.5 or t>dog+1.9 else 0
        fl=-1 if turnb-.25<t<turnb+.9 else 1
        return dict(x=x,y=((x-1440)/1440)**2*260-26*abs(sin(t*11))*mv-(160*max(0,sin(pi*lin(c2+1.0,c2+1.35,t)))),turn=4*sin(t*11)*mv,sx=fl)
    s.put('mouse',0,1890,390,f=mouse,z=7,rate=30)
    s.cam=lambda t:(mix(1300,1440,ss(0,3,t)),mix(1230,1080,ss(c1,c1+1.5,t)),mix(1.3,1,ss(c1-.3,c1+1.5,t)));s.save()

@shot
def hen_pumpkin():
    s=Shot('hen-pumpkin',10,.9,(12,112));b=60/112;s.bg('hay-fog',quiet=False,depth=.4,scale=1.18)
    lay=b*7;roo=b*11;faint=b*14
    s.put('haystack',1500,2130,640,f=lambda t:dict(sy=1-.42*ss(8.68,8.8,t)+.1*spring(t-8.8,2.6,4),sx=1+.22*ss(8.68,8.8,t)),z=5,rate=30)
    grow=lambda t:ss(lay,lay+.35,t)+.18*spring(t-lay-.35,2.6,3.2)
    def hen(t):
        st=ss(b*2.5,lay-.1,t)*(1 if t<lay else 0);sq=.28*st;g=grow(t)
        return dict(y=-815*g+(1050*sqz(t) if t<HA else -430*sin(pi*lin(HA,HA+.55,t))),sy=1-sq+.10*land(t,lay+.35,4,2.5)+.02*sin(t*5),sx=1+.8*sq*.6,x=9*st*sin(t*60),turn=5*sin(t*3)*(1 if t<b*2.5 else 0)+9*spring(t-lay-.3,1.4,1.8)+wb(t)*1.2+10*sin(t*30)*(HA<t<HA+.55))
    s.put('hen',1500,1720,880,(.5,1),f=hen,parts=dict(head=lambda t:5*sin(t*5) if t<lay+1 else -5+3*sin(t*2),tail=lambda t:4*sin(t*9)),z=4,rate=30)
    # last beat: it hatches, in its way
    HA=8.7;wb=lambda t:sum((5+3*k)*spring(t-q,3.2,5) for k,q in enumerate((7.75,8.25)));sqz=lambda t:.13*ss(HA-.25,HA-.02,t)*(t<HA)
    s.put('photo-pumpkin-tall-stem',1500,1840,1050,f=lambda t:(lambda g:dict(s=max(.03,g),show=lay<t<HA,turn=4*spring(t-lay-.35,1.5,2)+wb(t),sy=1-sqz(t),sx=1+.6*sqz(t)))(grow(t)),z=3,rate=30)
    s.put('photo-jack-yell',1500,1840,1050,f=lambda t:dict(show=t>=HA,sy=1+.22*spring(t-HA+.03,2.4,4),sx=1-.14*spring(t-HA+.03,2.4,4),turn=3*sin(t*22)*dec(t,HA,1.5)),z=3,rate=30)
    def rs(t):
        u=ss(roo,roo+1.1,t);f=ss(faint,faint+.45,t)
        return dict(x=1300*(1-u),y=-50*abs(sin(t*10))*(1-u)-770*f-120*sin(pi*f)-40*abs(land(t,faint+.45,4,1.5))*(t>faint+.45),turn=180*f**1.5+7*land(t,faint+.45,4,2)*(1 if t>faint+.45 else 0)-10*ss(roo+1.3,roo+1.5,t)*(1-f))
    s.put('rooster-tall',2230,2110,800,(.62,1),f=rs,parts=dict(head=lambda t:(-5 if roo+1.2<t else 5*sin(t*9)),leg=lambda t:7*sin(t*10) if t<roo+1.1 else 0,leg_far=lambda t:-7*sin(t*10) if t<roo+1.1 else 0),z=6,rate=30)
    for i in range(10):
        a=-pi*(i+.5)/10;leaf(s,LV[i%14],1500,1760,170,(lambda a,i:lambda t:(lambda u:dict(x=1100*cos(a)*u,y=1000*sin(a)*u+900*u*u,turn=300*u*(-1)**i,show=0<=u<1.5))(t-lay))(a,i),z=6)
    s.cam=lambda t:(mix(1500,1700,ss(roo,roo+1,t)),mix(1330,960,ss(lay,lay+.4,t)),mix(1.45,.95,ss(lay,lay+.4,t))+.04*dec(t,lay,4)*sin(t*50));s.save()

@shot
def graveyard_band():
    s=Shot('graveyard-band',11,.1,(66,132));b=60/132;s.bg('graveyard-night',quiet=False,depth=.35,scale=1.15)
    s.put('photo-moon-full',2250,480,560,'mid',z=-45,depth=.1)
    start=b*4;end=b*20;wall=1900
    rise=lambda t,d:ss(start*.4+d,start*.4+d+.5,t)
    fall=lambda t,d:max(0,t-end-d)
    bob=lambda t:abs(sin(pi*t/b/2*1))
    def sk(i):
        def f(t):
            u=rise(t,.35*i);q=fall(t,.12*i);return dict(y=1700*(1-u)+(-34*bob(t)+17)*(1 if t<end else 0)+2600*q*q,turn=5*sin(pi*t/b/2+i)*(1 if t<end else 0)+60*q*(-1)**i)
        return f
    X=[430,1440,2450];SC=[.699,.746,.699];SW=[start+b*4*k for k in(1,2,3)]  # the skulls change necks on these beats
    def head(i):
        def f(t):
            sl=i;dx=X[i]-X[i];dy=0;px=X[i];lift=0
            for q in SW:
                u=lin(q,q+b*1.5,t);n=(sl+1)%3
                px=mix(X[sl],X[n],u*u*(3-2*u));lift=(760 if sl==2 else 380)*4*u*(1-u)*.8
                if u<1:break
                sl=n
            mvx=px-X[i];mv=0<lift
            beat=0 if mv or not start<t<end else 60*abs(sin(pi*t/b))
            up=lift+beat-26+(900*fall(t,0)-1500*fall(t,0)**2 if t>end else 0)
            if i!=1 and sl==1 and not mv:up+=110
            if i==1 and sl!=1 and not mv:up-=110
            return dict(turn=(360*u if mv else 0)*(-1 if sl==2 else 1)+8*sin(pi*t/b+i),move=(mvx/SC[i],-up/SC[i]))
        return f
    DR=[[780,1545],[2100,1555]]  # the tops of the two pumpkins
    def reach(i,side,tx,ty):
        k=SC[i];H=1880 if i==1 else 1760;top=2660-H;px,py=((18,173) if side<0 else (443,185));sx=X[i]+(517-247+px-458)*k;sy=top+(854-480+py-58)*k
        U,F=((-62,425),(-93,577)) if side<0 else ((153,414),(-102,579));rot=lambda v,a:(v[0]*cos(a)-v[1]*sin(a),v[0]*sin(a)+v[1]*cos(a));best=None
        for a in range(*((-50,146) if side<0 else (-145,51)),2):
            for f in range(-50,51,4):
                u=rot(U,math.radians(a));v=rot(F,math.radians(a+f));e=(sx+(u[0]+v[0])*k-tx)**2+(sy+(u[1]+v[1])*k-ty)**2
                if best is None or e<best[0]:best=(e,a,f)
        print('reach',i,side,round(best[0]**.5),best[1:]);return best[1:]
    AIM={(1,-1):DR[0],(1,1):DR[1]}
    hitw=lambda t,j:max(0,cos(pi*t/b+(0 if j else pi)))**3  # 1 on the beat of pumpkin j
    for i,x in enumerate(X):
        def arm(side,i=i):
            if (i,side) not in AIM:return (lambda t:side*-(62+26*sin(pi*t/b/2+i)-70*ss(end-b*2,end-b,t)*-1*.6)),(lambda t:-side*(10+34*sin(pi*t/b)))
            a,f=reach(i,side,*AIM[i,side]);j=0 if side<0 else 1
            return (lambda t:a+(-side)*(34*(1-hitw(t,j)) if start<t<end-b*2 else 34)),(lambda t:f+(-side)*(12*(1-hitw(t,j)) if start<t<end-b*2 else 12))
        (al,fl),(ar,fr)=arm(-1),arm(1)
        s.put('skeleton',x,2660,1880 if i==1 else 1760,f=(lambda i:lambda t:(lambda g:{**g,'turn':3*sin(pi*t/b/2)*(1 if t<end else 0)+60*fall(t,.12*i)*(-1)**i})(sk(i)(t)))(i),parts=dict(head=dict(f=head(i),rate=30),arm_l=dict(f=al,rate=30),arm_r=dict(f=ar,rate=30),fore_l=dict(f=fl,rate=30),fore_r=dict(f=fr,rate=30)),z=2+(i==1),rate=30)
    for j,(x,n,h) in enumerate(((780,'photo-jack-smile',410),(2100,'photo-jack-o-lantern',400))):
        s.put(n,x,wall+40,h,f=(lambda j:lambda t:(lambda q:dict(sy=1-.2*q,sx=1+.13*q))(hitw(t-.03,j)*(1 if start<t<end-b*2 else 0)))(j),z=5,rate=30)
    wide(s,'photo-stone-wall',3900,wall,z=6)
    for i in range(6):
        t0=start+i*1.05;s.put('music-scrap' if i%2 else 'music-scrap-two',(520,2300)[i%2],700,230,'mid',f=(lambda t0,i:lambda t:(lambda u:dict(x=120*sin(u*2+i),y=-420*u,turn=20*sin(u*3+i),s=min(1,.2+3*u),show=0<=u<2.2))(t-t0))(t0,i),z=1)
    # last beat: silence, and the raven takes his place
    def rv(t):
        u=ss(end+.5,end+1.3,t);return dict(x=1500*(1-u),y=-900*(1-u)**1.6,turn=-10*(1-u),sy=1-.12*land(t,end+1.3),show=t>end+.5)
    s.put('snowy-owl',1440,wall+60,640,f=rv,parts=dict(head=lambda t:7*sin(t*3)),z=7,rate=30)
    s.cam=lambda t:(1440,mix(1200,1080,ss(0,start,t)),mix(1.2,1,ss(0,start,t))+.10*ss(end,end+1.8,t));s.save()

@shot
def sun_wig():
    s=Shot('sun-wig',11,.9,(88,100));b=.6;s.bg('hay-field',quiet=False,depth=.3,scale=1.2)
    SX,SY=1880,760;T=[b*3,b*6,b*9];sn=b*14
    sq=lambda t:sum(land(t,q+.75,5,2.4) for q in T);sneeze=lambda t:ss(sn-1,sn-.1,t)*(1 if t<sn else 0)
    sun=lambda t:dict(turn=6*sin(t*1.3)-14*sneeze(t)+20*dec(t,sn,3),sy=1-.07*sq(t)+.1*sneeze(t)-.15*dec(t,sn,5),sx=1+.05*sq(t),y=-70*sneeze(t)+60*dec(t,sn,4))
    s.put('sun-woodcut',SX,SY,1180,'mid',f=sun,z=1,rate=30)
    s.put('hay-pitcher',620,2130,1500,(.4,1),f=lambda t:dict(turn=sum(-14*ss(q-.7,q-.15,t)*(1-ss(q-.15,q,t))+20*ss(q-.15,q+.05,t)*(1-ss(q+.4,q+.9,t)) for q in T)+(-12*ss(sn,sn+.3,t)),sy=1-.05*sum(land(t,q,6,2) for q in T)),z=4,rate=30)
    H=[(0,-430,1750,300,0),(0,560,1150,330,180),(0,150,420,90,0)]
    for i,(dx,dy,wd,h,tu) in enumerate(H):
        q=T[i]
        def f(t,dx=dx,dy=dy,tu=tu,q=q,i=i):
            u=(t-q)/.75
            if u<0:return dict(show=False)
            if u<1:return dict(x=mix(900-SX,dx,u),y=mix(1000-SY,dy,u)-4*420*u*(1-u),turn=tu-360*(1-u),s=mix(.45,1,u))
            g=sun(t);a=math.radians(g['turn']-6*0);v=max(0,t-sn)
            if t>sn:return dict(x=dx-(900+300*i)*v*1.6,y=dy-300*v*(1 if i==0 else -.3)+700*v*v,turn=tu-500*v*(-1)**i,s=1)
            return dict(x=dx*cos(a)-dy*sin(a),y=dx*sin(a)+dy*cos(a)+g['y'],turn=tu+g['turn'],sy=1-.2*land(t,q+.75,6,2.5))
        b0=mask('haystack');s.put('haystack',SX,SY,wd*(b0[3]-b0[1])/(b0[2]-b0[0])*1.15,'mid',f=f,z=5+i,rate=30)
    # last beat: it all lands on the farm hand
    s.put('haystack',760,2230,1250,f=lambda t:(lambda u:dict(y=-2500*(1-u),x=420*(1-u),turn=-55*(1-u)+7*spring(t-sn-1.6,1.6,2),sy=1.12-.12*ss(sn+1.6,sn+1.65,t)-.3*land(t,sn+1.6,4,2),show=u>0))(lin(sn+.55,sn+1.6,t)**2),z=6,rate=30)
    s.put('fence-poles',2300,2260,430,z=8,depth=1.15)
    s.cam=lambda t:(1440+0*t,1080+14*dec(t,sn,5)*sin(t*60),mix(1.05,1,ss(0,3,t)));s.save()
@shot
def sky_crossing():
    s=Shot('sky-crossing',10.6,.9,(61,112));b=60/112*2;s.bg('sky-cloud',quiet=False,depth=.15,scale=1.2)
    stop=b*1.4;go=b*7.2
    # the hand of the law comes down out of a cloud
    s.put('open-hand',560,800,900,(.5,.5),f=lambda t:dict(y=mix(-1300,0,ss(stop-.45,stop,t))-1500*ss(go-.35,go,t)+40*spring(t-stop,2,3),turn=180*0+5*spring(t-stop,2,3)),z=3,rate=30)
    s.put('pointing-hand',800,900,620,'mid',f=lambda t:dict(y=-1300*(1-ss(go-.1,go+.25,t)),turn=-9*sin((t-go)*11)*(1 if t>go else 0)),z=3,flip=True,rate=30)
    s.put('cloud-hollar',560,90,620,'mid',f=lambda t:dict(x=14*sin(t)),z=6)
    s.put('cloud-hollar',2350,2060,560,'mid',f=lambda t:dict(x=-20*t),z=-3,flip=True);s.put('cloud-hollar',300,2120,480,'mid',f=lambda t:dict(x=-26*t),z=-3)
    def fly(X,q,ph):  # arrive, brake with a nod, wait, leave
        def f(t):
            br=q+.45;u=lin(q-1.3,br,t);e=1-(1-u)**2.2;x=mix(3900,X,e)+0;g=max(0,t-go-.25-ph*.14)
            return dict(x=x-500*g-1500*g*g+70*ss(go-.1,go+.2,t)*(1 if g==0 else 0),y=16*sin(t*2.3+ph*2),turn=-9*spring(t-br+.1,1.7,2.2)*(1 if t>br-.1 else 0)+(6*min(1,g*3)),show=t>q-1.3)
        return f
    s.put('witch-flying',0,1080,820,'mid',f=fly(1330,stop,0),z=4,rate=30)
    wh=lambda X,q,ph:dict(f=lambda t:wrap(-fly(X,q,ph)(t)['x']/1.6),rate=30)
    for n,X,q,ph,y,w in (('touring-car',2230,stop+.5,1,1290,520),('roadster-side',2620,stop+1.0,2,820,470)):
        s.put(n,0,y,w,'mid',f=fly(X,q,ph),parts=dict(wheel_front=wh(X,q,ph),wheel_back=wh(X,q,ph)),z=4+ph,rate=30)
    # one old terrapin has the right of way
    c0=stop+.9
    s.put('alligator-terrapin',0,2060,430,f=lambda t:(lambda u:dict(x=-500+610*u+26*sin(u*7),y=-14*abs(sin(u*3.5)),turn=3*sin(u*7),show=u>0))(max(0,t-c0)),z=7,rate=30)
    s.cam=lambda t:(1440,1080,1.0+.06*ss(stop,go,t)-.06*ss(go,go+.3,t));s.save()

@shot
def odd_train():
    s=Shot('odd-train',9.8,.9,(73,116));b=60/116*2;s.bg('depot',quiet=False,depth=.6,scale=1.2)
    GY=1880;st=b*4.6;go=b*6.6
    C=[('locomotive',0,900),('bathtub',1330,470),('sofa',2330,560),('grand-piano',3240,760),('banquet-table',4150,560),('cottage',5080,820)]
    def X(t):
        u=lin(0,st,t);d=6100*(1-(1-u)**1.7);g=max(0,t-go);return -1500+d+390*g*g
    for i,(n,off,h) in enumerate(C):
        k=st+.07*i;kg=go+.09*i
        f=lambda t,off=off,k=k,kg=kg,i=i:dict(x=X(t-.0)-off+46*dec(t,k,5)*sin(16*(t-k))-(40*dec(t,kg,4)*sin(14*(t-kg))),y=-9*abs(sin(X(t)/95+i*1.7)),turn=1.3*sin(X(t)/110+i*2)+3.0*dec(t,k,4)*sin(15*(t-k)))
        s.put(n,0,GY,h,f=f,z=4,rate=30)
        if i:s.put('water-wheel',0,GY-22,250,'mid',f=lambda t,off=off,k=k:dict(x=X(t)-off-190+46*dec(t,k,5)*sin(16*(t-k)),turn=wrap(X(t)/115*57.3)),z=5,rate=30);s.put('water-wheel',0,GY-22,250,'mid',f=lambda t,off=off,k=k:dict(x=X(t)-off+190+46*dec(t,k,5)*sin(16*(t-k)),turn=wrap(X(t)/115*57.3)),z=5,rate=30)
    s.put('photo-bear' if 0 else 'saint-bernard',0,GY-300,560,f=lambda t:dict(x=X(t)-1330+30*dec(t,st,4)*sin(14*(t-st)),y=-9*abs(sin(X(t)/95+1.7)),turn=5*dec(t,st,3)*sin(12*(t-st))),z=3,rate=30)
    s.put('skeleton-dandy',0,GY-190,640,f=lambda t:dict(x=X(t)-2330+30*dec(t,st,4)*sin(13*(t-st)),y=-9*abs(sin(X(t)/95+3.4)),turn=4*sin(t*4)+9*dec(t,st,3)*sin(11*(t-st))),z=6,rate=30)
    for i in range(22):
        t0=.05+i*.5;s.put('photo-smoke-low',0,GY-900,150,'mid',f=(lambda t0,i:lambda t:(lambda u:dict(x=X(t0)+330+(60*sin(i))-160*u,y=-430*u,s=.4+1.7*u,turn=-20*u,show=0<=u<1.4))(t-t0))(t0,i),z=3,rate=30)
    # last beat: one more passenger, on foot
    T0=st+.1;T1=go-.1;T2=go+1.0   # it runs up, is almost there, and the train leaves
    rx=lambda t:-350+1050*ss(T0,T1,t)*.98+720*max(0,t-T2)*ss(T2,T2+.25,t);rn=lambda t:(T0<t<T1-.1) or t>T2
    s.put('teddy-piper',0,2050,620,f=lambda t:dict(x=rx(t),y=-60*abs(sin(t*11))*rn(t)-50*sin(pi*lin(go+.12,go+.4,t)),turn=6*sin(t*11)*rn(t)-7*ss(T1-.2,T1,t)*(1-ss(T1+.05,T1+.3,t))+8*ss(T2-.3,T2,t),sy=1-.12*ss(T2-.3,T2-.02,t)*(1-ss(T2,T2+.1,t))-.1*spring(t-go-.4,2.6,4),show=t>T0),z=8,flip=True,rate=30)
    s.cam=lambda t:(1440,1080+4*sin(t*31)*(1 if t<st or t>go else 0),1.0);s.save()

@shot
def cannon_dud():
    s=Shot('cannon-dud',10,.9,(84,92));b=60/92;s.bg('field-clouds',quiet=False,depth=.3,scale=1.15)
    fire=b*5;pop=b*7;kick=b*10
    s.put('fairy-castle',2470,1590,760,z=-5,depth=.7,f=lambda t:dict(y=0))
    def can(t):
        sw=ss(b*1.5,fire-.1,t)*(1-ss(pop,pop+.1,t));q=max(0,t-kick)
        return dict(sx=1+.05*sw*sin(t*47)+.10*spring(t-pop,2.5,3),sy=1+.06*sw*sin(t*53)-.12*spring(t-pop,2.5,3)-.16*dec(t,kick,6),x=8*sw*sin(t*60)-(2600*q+3200*q*q),turn=-5*ss(.6,b*1.5,t)+(-14*min(1,q*4)),y=-300*q*(1 if q>0 else 0))
    s.put('cannon-ornate',900,1960,1000,f=can,z=4,rate=30)
    for i in range(7):s.put('photo-smoke-low',2010,1330,190,'mid',f=(lambda i:lambda t:(lambda u:dict(x=(180+60*i)*u,y=-(60+45*(i%3))*u,s=.3+.8*u,turn=20*u*(-1)**i,show=0<=u<1.0))((t-pop-.05*i)/1.1))(i),z=5,rate=30)
    def pk(t):
        u=t-pop-.12
        if u<0:return dict(show=False)
        fall=.75;y=-650*0+ (1330 if 0 else 0)
        yy=1330+ (0 if u<.0 else 1100*min(u,fall)**2*1.12-120*min(u,fall));v=max(0,u-fall)
        return dict(x=1960+260*min(u,1.6)-30*max(0,min(u,1.6)-.9),y=min(1985,yy)+hop(t,pop+.12+fall,.36,150)+hop(t,pop+.48+fall,.22,45),turn=200*min(u,1.6),sy=1-.2*land(t,pop+.12+fall,6,2.5))
    s.put('photo-pumpkin-little',0,0,350,'mid',f=pk,z=10,rate=30)
    for i in range(8):s.put('photo-smoke-low',1000-150*(i%4),1500+110*(i%3),260,'mid',f=(lambda i:lambda t:(lambda u:dict(x=-(200+130*(i%3))*u,y=-(120+60*(i%4))*u,s=.4+1.1*u,turn=(35+20*u)*(-1)**i,show=0<=u<1.2))((t-kick-.04*i)/1.2))(i),z=5,rate=30)
    # last beat: the castle surrenders all the same
    s.put('hand-sign',2330,900,520,(.5,1),f=lambda t:dict(y=560*(1-ss(kick+1.4,kick+2.0,t)),turn=10*sin(t*7),show=t>kick+1.4),z=-6,depth=.7,rate=30)
    for i in range(2):s.put('pampas-grass',200+i*1000,2330,520,f=(lambda i:lambda t:dict(turn=3*sin(t*1.7+i)+16*dec(t,kick,2)*sin(9*(t-kick))))(i),z=9,depth=1.2)
    s.cam=lambda t:(mix(1440,1520,ss(pop,pop+1,t)),1080+30*dec(t,kick,5)*sin(t*60),1+.10*ss(.6,fire,t)-.10*ss(kick,kick+.3,t));s.save()

@shot
def smoke_bats():
    s=Shot('smoke-bats',8.6,.1,(95,84));b=60/84;s.bg('night-stars',quiet=False,depth=.15,scale=1.15)
    s.put('photo-moon-full',2250,520,820,'mid',z=-9,depth=.3)
    P=[b*1.2,b*2.9,b*4.5];cough=b*6.3;sit=b*10.6
    puffk=lambda t:sum(ss(q-.6,q-.1,t)*(1-ss(q,q+.25,t)) for q in P)
    s.put('skull-cigar',980,2360,1950,f=lambda t:dict(turn=-6*puffk(t)+2*sin(t*1.3)+(5*dec(t,cough,3)+5*dec(t,cough+.55,3))*sin(t*30)-5*spring(t-sit,2.4,3),sy=1+.04*puffk(t)-.10*land(t,cough,5,2.5)-.08*land(t,cough+.55,5,2.5)-.05*land(t,sit,6,2.6)),z=4,rate=30)
    MX,MY=1775,1885
    for k,q in enumerate(P):
        for j in range((1,3,5)[k]):
            def path_(u,k=k,j=j):return 150+230*u+(j-1)*260*u+110*sin(u*3+j),-560*u-60*u*u-(j%2)*160*u
            s.put('photo-smoke-low',MX,MY,115+20*j,(0,.5),f=(lambda q,j:lambda t:(lambda u:dict(x=70*max(0,u-.5)+j*30*u,y=-300*max(0,u-.45)-j*150*u,s=.12+.95*ss(0,.8,u)-.7*max(0,u-1),turn=-68+9*sin(u*4+j*2)-4*j,show=0<=u<1.6))(t-q-.1*j))(q,j),z=5,rate=30)
            s.put('bat-flying',MX,MY,330,'mid',f=(lambda q,j,p,k:lambda t:(lambda u:dict(x=p(u)[0]+(160*(u-1)**2*(1 if j else -1)),y=p(u)[1]-130*max(0,u-1)**2,s=.3+.7*ss(.9,1.4,u),turn=10*sin(u*6+j),show=u>=.95))(t-q-.1*j))(q,j,path_,k),parts=dict(lwing=dict(f=lambda t,j=j:2+12*sin(t*24+j),rate=30),rwing=dict(f=lambda t,j=j:-2-12*sin(t*24+j),rate=30)),z=6,rate=30)
    for j in range(5):s.put('photo-smoke-low',MX,MY,150,(0,.5),f=(lambda j:lambda t:(lambda u:dict(x=120*u,y=-120*u,s=.15+1.0*u,turn=-95+24*j+12*u,show=0<=u<.9))(t-cough-.55-.05*j))(j),z=7,rate=30)
    s.put('witch-flying',MX,MY,900,'mid',flip=True,f=lambda t:(lambda u:dict(x=200+275*ss(0,.8,u)+1100*max(0,u-1.7)**2,y=-900*ss(0,.8,u)-465*ss(.5,1.1,u)-200*max(0,u-1.7)-40*sin(u*4),s=.15+.85*ss(0,.7,u),turn=-30*(1-ss(0,.7,u))+7*sin(u*5),show=u>0))(t-cough-.6),z=6,rate=30)
    # one bat stays: the hat is a good bed
    s.put('bat-flying',900,560,430,'mid',f=lambda t:(lambda u:dict(x=mix(2300,0,u),y=mix(-500,0,u)-260*sin(pi*u)-60*abs(sin(t*9))*(1-u)+26*land(t,sit,6,2.6),turn=-16*sin(pi*u)-5*spring(t-sit,2.4,3),show=t>sit-1.1))(ss(sit-1.1,sit,t)),parts=dict(lwing=dict(f=lambda t:2+13*sin(t*24)*(t<sit)-10*ss(sit,sit+.2,t),rate=30),rwing=dict(f=lambda t:-2-13*sin(t*24)*(t<sit)+10*ss(sit,sit+.2,t),rate=30)),z=8,rate=30,name='sleeper')
    s.cam=lambda t:(1440,1080,mix(1.06,1,ss(0,b*4,t)));s.save()

@shot
def cauldron_house():
    s=Shot('cauldron-house',11,.1,(106,100));b=.6;s.bg('night-path',quiet=True,depth=.4,scale=1.15)
    CX,CY=1380,1960
    D=[(b*2.5,'old-boots',420,20),(b*4.5,'alarm-clock',400,-15),(b*6.5,'skull',380,30),(b*8,'corn-ear',480,-40)];boil=b*9;up=b*12
    kick=lambda t:sum(land(t,q,6,2.6) for q,*_ in D)
    bub=lambda t:ss(boil,up-.1,t)*(1-ss(up,up+.1,t))
    def pot(t):return dict(sy=1-.10*kick(t)+.05*bub(t)*sin(t*44)-.22*land(t,up,4,2.4),sx=1+.07*kick(t)+.05*bub(t)*sin(t*37)+.12*land(t,up,4,2.4),turn=5*bub(t)*sin(t*31)+2*kick(t))
    s.put('campfire-wood',CX,CY+140,420,f=lambda t:dict(),z=2)
    s.put('cauldron',CX,CY,900,f=pot,z=4,rate=30)
    for i,(q,n,h,a) in enumerate(D):
        s.put(n,0,0,h,'mid',f=(lambda q,a,i:lambda t:(lambda u:dict(x=mix(2130,CX,u),y=mix(1250,CY-690,u)-4*620*u*(1-u),turn=a+420*u*(-1)**i,s=mix(1,.75,ss(.8,1,u)),show=0<=u<1))((t-q+1.05)/1.05))(q,a,i),z=3,rate=30)
        s.put('splash-crown',CX,CY-690,330,f=(lambda q:lambda t:(lambda u:dict(s=.5+.7*u,sy=1.2*sin(pi*min(1,u)),show=0<u<1))((t-q)/.42))(q),z=3,rate=30)
    s.put('witch-old',2330,2080,1350,f=lambda t:dict(turn=sum(-9*ss(q-1.05,q-.8,t)*(1-ss(q-.8,q-.6,t))+7*ss(q-.8,q-.6,t)*(1-ss(q-.4,q-.1,t)) for q,*_ in D)+6*dec(t,up,2)*sin(t*20),x=170*ss(up,up+.35,t),sy=1-.05*kick(t)*0),z=6,rate=30)
    for i in range(7):s.put('photo-smoke-low',CX+(i%3-1)*130,CY-740,120,'mid',f=(lambda i:lambda t:(lambda u:dict(x=60*sin(u*4+i),y=-430*u,s=.4+1.1*u,turn=38*(-1)**i+20*u,show=0<=u<1.2 and t<up+.3))(t-boil-.22*i))(i),z=3,rate=30)
    g=lambda t:ss(up,up+.3,t)+.16*spring(t-up-.3,2.2,2.6)
    s.put('crooked-house',CX-40,CY-640,1180,f=lambda t:dict(s=max(.02,g(t)),turn=7*spring(t-up-.3,1.2,1.6)+1.5*sin(t*2),show=t>up),z=5,rate=30)
    for i in range(6):leaf(s,LV[i*2],CX,CY-700,200,(lambda i:lambda t:(lambda u:dict(x=(i-2.5)*520*u,y=-900*u+900*u*u,turn=400*u,show=0<=u<1.6))(t-up))(i),z=7)
    for i,(dx,h,w) in enumerate(((-250,190,1),(40,230,1.3),(300,180,.9))):s.put('splash-crown',CX+dx,CY-600+20*(i==1),h,f=(lambda i,w:lambda t:dict(sx=w*(1.5+.2*sin(t*5+i)),sy=.9+.25*sin(t*7+i*2),show=t>up-.05))(i,w),z=6,rate=30)
    s.put('photo-smoke-low',CX,CY-590,170,'mid',f=lambda t:dict(x=30*sin(t*1.5),s=.95+.05*sin(t*3),show=t>up),z=6,rate=30)
    # last beat: the clock is still in there somewhere; the witch gets her home and the boots walk off
    s.put('old-boots',CX,CY+110,400,f=lambda t:(lambda u:dict(x=-560-520*u*0-260*int(u/.4)-260*ss(0,.25,(u%.4))*1,y=-60*abs(sin(pi*min(1,(u%.4)/.25))),turn=8*sin(pi*(u%.4)/.4),show=u>0))(t-up-1.1),z=7,flip=True,rate=30)
    s.cam=lambda t:(mix(1620,1500,ss(up,up+.4,t)),mix(1330,1080,ss(up-.1,up+.4,t)),mix(1.28,1,ss(up-.1,up+.35,t)));s.save()

@shot
def moon_tailor():
    s=Shot('moon-tailor',10.6,.1,(117,76));b=60/76;s.bg('marsh-night',quiet=False,depth=.2,scale=1.15)
    S=[b*3,b*5,b*7];X,Y=1250,680
    MO=['photo-moon-full','photo-moon-gibbous','photo-moon-crescent','photo-moon-crescent']
    for i,n in enumerate(MO):
        a=S[i-1] if i else -1;z=S[i] if i<3 else 99
        s.put(n,X,Y,980,'mid',f=(lambda a,z:lambda t:dict(show=a<=t<z,turn=9*spring(t-a,1.6,2) if a>0 else 0,x=-70*spring(t-a,1.2,2.4) if a>0 else 0,y=10*sin(t*1.3)*0,sx=.55 if z==99 else 1))(a,z),z=1,rate=30)
    def sc(t):
        x,y=path([(0,3500,300),(S[0]-.5,2150,640),(S[0],2050,650),(S[0]+.5,2150,900),(S[1]-.3,2130,820),(S[1],1990,800),(S[1]+.5,2100,900),(S[2]-.3,2050,700),(S[2],1900,700),(S[2]+.8,2150,800),(10.6,3900,100)],t)
        return dict(x=x,y=y,turn=6*sin(t*2.2)+(-14 if t<S[2]+.6 else 0))
    op=lambda t:(14*(max([ss(q-.5,q-.12,t)*(1-ss(q-.1,q,t)) for q in S]+[.45+.4*sin(t*9) if t>S[2]+.6 or t<S[0]-1 else .15])))
    s.put('scissors',0,0,860,'mid',f=sc,parts=dict(blade_top=dict(f=lambda t:op(t),rate=30),handle_bottom=dict(f=lambda t:op(t),rate=30),blade_bottom=dict(f=lambda t:-op(t),rate=30),handle_top=dict(f=lambda t:-op(t),rate=30)),z=5,rate=30)
    # the cut pieces flutter down like paper and splash
    for i,q in enumerate(S):
        L=q+1.35;px=X+(150,300,60)[i]
        s.put('photo-moon-crescent',px,Y,(620,760,800)[i],'mid',f=(lambda q,i:lambda t:(lambda u:dict(x=190*sin(u*4.2)*min(1,u*2)+120*i-120,y=560*u+190*u*u,turn=(200 if i%2 else 20)+38*sin(u*4.2+1),show=0<=u<1.35))(t-q))(q,i),z=3,rate=30,flip=bool(i%2))
        s.put('splash-crown',px+190*sin(1.35*4.2)+120*i-120,1830,520,f=(lambda L:lambda t:(lambda u:dict(sx=.5+.9*u,sy=1.2*sin(pi*min(1,max(0,u))),show=0<u<1))((t-L)/.6))(L),z=4,rate=30)
    # last beat: a fish wears the last piece
    F=S[2]+2.3
    DV=F+1.5;W0=DV+.5   # it dives; the hat waits, then falls and floats as a boat
    dv=lambda t:-70*sin(pi*lin(DV-.25,DV+.05,t))+1750*lin(DV,DV+.4,t)**1.6
    s.put('photo-koi-mouth',2180,2500,1250,'foot',f=lambda t:(lambda u:dict(y=1500*(1-u)+16*sin(t*3)-60*spring(t-F-.8,1.3,3)+dv(t),turn=4*sin(t*2)+3*spring(t-F-.8,1.5,3)))(ss(F,F+.8,t)),z=6,rate=30)
    s.put('photo-moon-crescent',2230,1110,560,'mid',f=lambda t:(lambda u:dict(y=1500*(1-u)+(16*sin(t*3)-60*spring(t-F-.92,1.3,3) if t<DV else 16*sin(DV*3)*(1-lin(DV,DV+.1,t)))-70*sin(pi*lin(DV-.25,DV+.05,t))+820*lin(DV+.22,W0,t)**2-70*spring(t-W0,1.3,2),turn=-105+6*sin(t*2)*(t<DV)+6*sin(DV*2)*(t>=DV)*(1-lin(DV,W0,t))+15*lin(DV,W0,t)+22*spring(t-W0,1.0,1.4),show=u>0))(ss(F,F+.8,t)),z=7,rate=30)
    for tt,xx,hh in((DV+.12,2180,520),(W0,2050,300),(W0+.04,2420,260)):s.put('splash-crown',xx,2060 if hh>400 else 1990,hh,f=(lambda tt:lambda t:(lambda u:dict(sx=.6+.9*u,sy=1.2*sin(pi*clamp(u)),show=0<u<1))((t-tt)/.6))(tt),z=8 if hh<400 else 6,rate=30)
    s.put('splash-open-crown',2180,2160,620,f=lambda t:(lambda u:dict(sx=1+1.0*u,sy=1.1*sin(pi*min(1,max(0,u))),show=0<u<1))((t-F-.1)/.9),z=8,rate=30)
    s.cam=lambda t:(1440,mix(1000,1080,ss(S[0],S[0]+1,t)),mix(1.08,1,ss(0,S[0],t)));s.save()
@shot
def king_me():
    s=Shot('king-me',9.6,.9,(131,100));b=.6;s.bg('cloth-check',quiet=True,depth=1,scale=1.16)
    G=385;at=lambda c,q:(1440+G*(c),1130+G*q)
    legs=dict(legs_left=lambda t:6*sin(t*13),legs_right=lambda t:-6*sin(t*13))
    jumps=[(b*4,at(2,0),at(0,2),at(1,1)),(b*6,at(0,2),at(-2,0),at(-1,1)),(b*8,at(-2,0),at(0,-2),at(-1,-1))]
    P=[('potato-beetle',at(1,1),jumps[0][0]),('potato-beetle',at(-1,1),jumps[1][0]),('potato-beetle',at(-1,-1),jumps[2][0]),('potato-beetle',at(-3,1),99),('potato-beetle',at(3,1),99),('post-beetle',at(2,-2),99),('post-beetle',at(-2,-2),99),('post-beetle',at(-3,-1),99),('potato-beetle',at(3,-1),99)]
    for i,(n,(x,y),q) in enumerate(P):
        def f(t,i=i,q=q,x=x,y=y):
            m=0;dx=dy=0
            if i==0:u=lin(b*1,b*1.7,t);dx=G*(1-ss(0,1,u));dy=-G*(1-ss(0,1,u))*-1*-1;m=arc(u,.22)
            if i==1:u=lin(b*2.4,b*3.1,t);dx=-G*(1-ss(0,1,u));dy=G*(1-ss(0,1,u));m=arc(u,.22)
            v=max(0,t-q-.33);sd=(-1)**i;return dict(x=dx+sd*2300*v,y=dy+(1100*v+900*v*v),turn=8*sin(t*1.7+i*2)+900*v*sd,s=1-m+.8*v,sy=1-.35*land(t,q+.3,6,2)*(1 if v<.2 else 0),show=v<1.2)
        s.put(n,x,y,340 if n[1]=='o' and n[3]=='a' else 420,'mid',f=f,parts=legs if n[0:3]=='pot' else dict(head=lambda t:7*sin(t*4)),z=2,rate=30)
    def sp(t):
        x,y=path([(0,1440+G*3.9,1130-G*.4),(b*2.6,)+at(2,0)],t);z=0;a=-90
        for q,p,e,_ in jumps:
            if t>=q:
                u=lin(q,q+.42,t);w=ss(0,1,u);x=mix(p[0],e[0],w);y=mix(p[1],e[1],w);z=arc(u,.4);a=math.degrees(math.atan2(e[1]-p[1],e[0]-p[0]))+90
            else:a=mix(a,math.degrees(math.atan2(e[1]-p[1],e[0]-p[0]))+90,ss(q-.4,q-.05,t))*1.0 if t>q-.4 else a
        if t>b*13:a=mix(-45,60,ss(b*13,b*13.5,t))
        return dict(x=x,y=y,s=1-z,turn=a+3*sin(t*20)*(1 if t<b*2.6 or t>b*13.4 else 0),sy=1-.16*sum(land(t,q+.42,6,2.4) for q,*_ in jumps)-.12*land(t,b*10,6,2.4))
    lg={f'leg_{k}':(lambda k:lambda t:6*sin(t*(16 if t<b*2.6 or t>b*13 else 3)+k*1.7))(k) for k in range(1,9)}
    run=b*13.3;ex=lambda t:max(0,t-run)
    def spr(t):
        g=sp(t);u=ex(t);return {**g,'x':g['x']-380*ss(run,run+.4,t)*0+(900*max(0,u-.35)),'y':g['y']+650*max(0,u-.35)}
    s.put('tarantula',0,0,760,'mid',f=spr,parts=lg,z=5,rate=30)
    cx,cy=at(0,-2)
    s.put('potato-beetle',cx,cy,250,'mid',f=lambda t:dict(x=1500*ex(t),y=1050*ex(t)+60*sin(ex(t)*14),turn=125+10*sin(t*30),show=t>run-.05),parts=legs,z=6,rate=30)
    s.put('royal-crown',cx,cy,400,'mid',f=lambda t:(lambda u:dict(s=1+2.6*(1-u)**2,x=1500*ex(t),y=1050*ex(t)-20+60*sin(ex(t)*14),turn=6*sin(t*2)+9*sin(ex(t)*20)*(ex(t)>0),show=u>0,sy=1-.2*land(t,b*10,6,2.4)))(lin(b*9.2,b*10,t)),z=7,rate=30)
    s.cam=lambda t:(1440,1060,mix(1.0,1.03,ss(0,b*9,t)));s.save()

@shot
def starfish_revue():
    s=Shot('starfish-revue',10.4,.9,(137,126));b=60/126*2;s.bg('deep-water',quiet=False,depth=1,scale=1.45);X,Y=1440,1080
    inn=b*1.5;end=b*8.4
    R1=lambda t:mix(1650,640,ss(0,inn,t))+110*sin(pi*t/b)*ss(inn,inn+.5,t)+ 2600*max(0,t-end)**1.5
    for i in range(8):
        f=lambda t,i=i:(lambda a:dict(x=R1(t)*cos(a),y=R1(t)*sin(a),turn=math.degrees(a)*1+90*0+(-80*t if t>inn else 0),s=1+.10*sin(pi*t/b+pi*(i%2))))(2*pi*i/8+.55*t)
        s.put('starfish',X,Y,480,'mid',f=f,parts=dict(arm_top=lambda t:5*sin(t*6),arm_left=lambda t:5*sin(t*6+1),arm_right=lambda t:-5*sin(t*6)),z=3,rate=30)
    R2=lambda t:mix(2300,1130,ss(b*.6,inn+b*.6,t))-70*sin(pi*t/b)+2600*max(0,t-end-.1)**1.5
    for i in range(12):
        f=lambda t,i=i:(lambda a:dict(x=R2(t)*cos(a),y=R2(t)*sin(a)*.93,turn=math.degrees(a)-90+8*sin(pi*t/b*2),s=1))(2*pi*i/12-.42*t)
        s.put('crab-masked',X,Y,360,'mid',f=f,parts=dict(lclaw=lambda t:8*sin(pi*t/b*2),rclaw=lambda t:-8*sin(pi*t/b*2),llegs=lambda t:4*sin(t*15),rlegs=lambda t:-4*sin(t*15)),z=2,rate=30)
    o=b*4
    s.put('octopus-arms-spread',X,Y,900,'mid',f=lambda t:(lambda u:dict(s=max(.02,ss(0,.45,u)+.18*spring(u-.45,2,2.5))*(1-ss(end,end+.35,t)),turn=-140*(1-ss(0,.7,u))+12*sin(pi*t/b/2)+260*ss(end,end+.35,t),show=u>0 and t<end+.35))(t-o),parts=dict(armll=lambda t:4*sin(t*7),armrl=lambda t:-4*sin(t*7),armlu=lambda t:4*sin(t*6),head=lambda t:5*sin(pi*t/b)),z=6,rate=30)
    # one small starfish did not see that the show is over
    def lone(t):
        v=t-end-.75;q=t-end-1.75
        tw=-420*(t-o);w=1-ss(end+.9,end+1.05,t)
        return dict(x=(3400*q*q+300*q if q>0 else 0),y=(-900*q*q if q>0 else 0),turn=(tw if v<.15 else -420*(end+.9-o)+(700*q if q>0 else 0)),s=1+.12*sin(pi*t/b)*w,sy=1-.22*land(t,end+.95,6,3),show=t>end)
    s.put('starfish',X,Y,400,'mid',f=lone,z=5,rate=30,name='lone')
    s.cam=lambda t:(1440,1080,mix(1.16,1,ss(0,b*4,t))+.35*ss(end+.2,end+.9,t));s.save()

@shot
def fly_nose():
    s=Shot('fly-nose',9.8,.9,(139,88));b=60/88;s.bg('brick-wall',quiet=False,depth=.3,scale=1.15)
    NX,NY=1450,1330;S1=b*4;S2=b*7;S3=b*10;S4=b*11.8;S5=9.0
    def face(t):
        k=.10*sum(land(t,q,6,2.6) for q in(S1,S2,S3,S4))+.24*land(t,S5,5,2.4)+.05*ss(S5,S5+.05,t);tw=lambda q:ss(q-.9,q-.8,t)*(1-ss(q-.2,q-.1,t))
        w=sum(tw(q) for q in(S1,S2,S3));return dict(sy=1-k+.012*w*sin(t*38),sx=1+k+.03*w*sin(t*31),turn=2.2*w*sin(t*17)+5*spring(t-S1,1.5,3)-5*spring(t-S2,1.5,3),x=60*spring(t-S1,1.5,3)-60*spring(t-S2,1.5,3))
    s.put('tough-guy',1440,2560,2620,f=face,z=1,rate=30)
    F=[(0,3200,300,0),(.5,2300,700,1),(.9,1000,500,1),(1.4,NX,NY,0),(S1-.2,NX,NY,0),(S1+.06,2300,350,1),(S1+.8,1100,250,1),(S1+1.15,NX,NY-20,0),(S2-.2,NX,NY-20,0),(S2+.06,600,350,1),(S2+.8,1900,300,1),(S2+1.15,NX,NY,0),(S3-.2,NX,NY,0),(S3+.08,2000,500,1),(S3+.75,1500,NY-150,0),(S4-.2,1500,NY-150,0),(S4+.06,1500,350,1),(S4+.5,1420,NY-330,0),(S5-.2,1420,NY-330,0),(S5+.04,2500,420,1),(S5+.5,1560,800,0),(9.8,1560,800,0)]
    def fly(t):
        x,y,a=path(F,t);return dict(x=x+a*70*sin(t*31),y=y+a*60*sin(t*27),turn=80+(50*sin(t*9)*a)+4*sin(t*33)*(1-a))
    s.put('house-fly',0,0,500,'mid',f=fly,parts=dict(wing=dict(f=lambda t:6*sin(t*50),rate=30),wing_far=dict(f=lambda t:-6*sin(t*50),rate=30)),z=9,rate=30)
    def hand(q,sd,stay=99):
        def f(t):
            u=ss(q-.16,q,t);v=ss(q+.35,q+.8,t) if stay==99 else 0;wind=ss(q-.7,q-.25,t)*(1-u)
            return dict(x=sd*(1900*(1-u)+2100*v-260*wind),y=500*(1-u)+300*v,turn=sd*(62*(1-u)+40*v-22*u)+sd*3*sin(t*8)*(1-v)*u*(t>q+1),show=q-.75<t<q+.85 if stay==99 else t>q-.75,s=1-.05*land(t,q,6,3))
        return f
    s.put('open-hand',NX+120,NY+900,1500,(.5,1),f=hand(S1,1),z=5,rate=30);s.put('open-hand',NX-120,NY+900,1500,(.5,1),f=hand(S2,-1),z=5,flip=True,rate=30)
    s.put('open-hand',NX+100,NY+850,1500,(.5,1),f=hand(S3,1,1),z=6,rate=30);s.put('open-hand',NX-60,NY+760,1500,(.5,1),f=hand(S4,-1,1),z=7,flip=True,rate=30)
    # the last hand is not his
    s.put('giant-hand',1500,60,2350,'mid',f=lambda t:dict(y=-2300*(1-ss(S5-.22,S5,t))-120*(1-ss(S5-.22,S5,t))+60*ss(S5,S5+.05,t)-30*land(t,S5,5,2.4),turn=180+3*spring(t-S5,2,4),show=t>S5-.24),z=8,rate=30)
    s.cam=lambda t:(1440+16*sum(dec(t,q,7) for q in(S1,S2,S3,S4,S5))*sin(t*70),1080+34*dec(t,S5,6)*sin(t*62),mix(1.0,1.12,ss(0,S1,t)));s.save()

@shot
def banker_tickle():
    s=Shot('banker-tickle',10,.9,(149,96));b=60/96;s.bg('parlor',quiet=True,depth=.3,scale=1.3)
    a1=b*4;blow=b*8;a2=b*12.2
    lau=lambda t:a1<=t<blow or t>=a2
    sh=lambda t:(1 if lau(t) else 0)
    body=lambda t:dict(y=-34*abs(sin(t*21))*sh(t),sx=1+.02*sin(t*21)*sh(t),sy=1+.03*sin(t*42)*sh(t)-.06*land(t,blow,5,2)-.07*sum(ss(q-.24,q-.02,t)*(t<q) for q in(a1,a2))+.10*sum(spring(t-q,2.6,5) for q in(a1,a2))+.05*ss(blow-.3,blow-.03,t)*(t<blow),turn=1.5*sin(t*10)*sh(t))
    tw=lambda t:ss(b*2.2,b*2.6,t)*(t<a1)+ss(blow+1.2,blow+1.6,t)*(t<a2)
    s.put('sad-banker',1300,2330,2050,f=lambda t:{**body(t),'show':not lau(t)},parts=dict(head=dict(f=lambda t:2*sin(t*1.4)+5*tw(t)*sin(t*24)+4*spring(t-blow,1.6,3),rate=30)),z=2,rate=30)
    s.put('laughing-banker',1300,2330,2130,f=lambda t:{**body(t),'show':lau(t)},parts=dict(head=dict(f=lambda t:5*sin(t*21),rate=30)),z=2,rate=30)
    NX,NY=1560,1230
    def fe(t):
        if t<blow-.1:
            x,y=path([(0,3200,300),(b*2,NX+330,NY-560),(blow,NX+330,NY-560)],t);k=ss(b*1.9,b*2.3,t);return dict(x=x+70*k*sin(t*17),y=y+20*sin(t*9),turn=22+15*k*sin(t*17))
        q=t-blow+.1
        if t<b*10.2:return dict(x=NX+330+2100*q-300*q*q,y=NY-560-900*q+500*q*q,turn=22+900*q)
        # it comes back, and he laughs before it is there
        x,y=path([(b*10.2,3300,700),(a2-.2,2520,760),(a2+.4,2500,760),(10,2350,700)],t);p=ss(a2+.2,a2+.5,t)
        return dict(x=x+30*sin(t*3)*(1-p),y=y+25*sin(t*4),turn=mix(22,50,p)+18*sin(t*5)*(t<a2)+6*p*sin(t*8))
    s.put('feather',0,0,980,'mid',f=fe,z=5,rate=30)
    for i in range(5):s.put('photo-smoke-low',NX+130,NY-60,120,(0,.5),f=(lambda i:lambda t:(lambda u:dict(x=700*u,y=-80*i*u,s=.2+1.0*u,turn=-30+13*i,show=0<=u<.55))(t-blow+.12))(i),z=4,rate=30)
    s.cam=lambda t:(mix(1500,1420,ss(a1,a1+.4,t)),1080,1.0+.12*ss(b*2,a1,t)-.12*ss(blow,blow+.4,t)+.1*ss(a2-.6,a2,t));s.save()

@shot
def tower_pigeon():
    s=Shot('tower-pigeon',9.4,.9,(151,104));b=60/104;s.bg('sky-dusk',quiet=False,depth=.12,scale=1.2)
    BX,BY,H=1440,2280,1950;q1=b*3;q2=b*6;q3=b*9;big=b*12.2
    to=lambda q,a,f=1.0,d=1.6:a*(ss(0,.5,q)+.45*spring(q-.35,f,d))
    def ang(t):
        a=to(t-q1,13)+to(t-q2,-13)+to(t-q3,-15)
        if t>big:a+=75*min(1.4,(t-big)/.75)**2.2
        return a
    s.put('leaning-tower',BX,BY,H,f=lambda t:dict(turn=ang(t)+.6*sin(t*1.5),sy=1-.05*sum(land(t,q,6,2.4) for q in(q1,q2,q3,big))),z=3,rate=30)
    def on(dx,q,sd,up=.925):
        def f(t):
            a=math.radians(ang(min(t,big))+.6*sin(min(t,big)*1.5));X=dx*cos(a)+H*sin(a)*up;Y=dx*sin(a)-H*cos(a)*up
            if t<q:u=lin(q-1.0,q,t);return dict(x=X+sd*1300*(1-u)**1.3,y=Y-900*(1-u)**1.6+40*sin(t*26)*(1-u),turn=-sd*16*(1-u)+7*sin(t*26)*(1-u),show=t>q-1)
            v=t-big-1.55-.12*(dx>0)
            return dict(x=X,y=Y+(2600*v*v if v>0 else 0),turn=math.degrees(a)*(1-ss(big,big+.3,t)),sy=(1-.14*land(t,q,6,2.5))*(1+.3*min(1,max(0,v)*4)))
        return f
    look=lambda k:lambda t:(12*sin(t*3+k) if t<big else 12*k*ss(big+.75,big+.9,t))
    s.put('pigeon',BX,BY,300,(.5,.98),f=on(135,q1,1),parts=dict(head=look(1),tail=lambda t:10*sin(t*4)),flip=True,z=5,rate=30)
    s.put('homing-pigeon',BX,BY,330,(.45,.98),f=on(-135,q2,-1),parts=dict(head=lambda t:max(-7,min(7,look(-1)(t)))),flip=True,z=5,rate=30)
    s.put('pigeon',BX,BY,280,(.5,.98),f=on(-175,q3,-1,1.055),parts=dict(head=look(-1),tail=lambda t:10*sin(t*5)),z=4,rate=30)
    s.put('hippopotamus',BX,BY,560,f=lambda t:(lambda u:dict(x=560 if u<1 else 560+500*(t-big),y=mix(-3300,-H,min(1,u)**2)+(0 if u<1 else 300*(t-big)+2400*(t-big)**2),turn=10+(120*(t-big) if u>=1 else 0),show=u>0))((t-big+.6)/.6),z=6,rate=30)
    s.cam=lambda t:(1440+18*dec(t,big,5)*sin(t*70),1000+22*dec(t,big+.75,5)*sin(t*66),mix(.98,1.05,ss(0,q3,t))-.05*ss(big,big+.4,t));s.save()

@shot
def mailbox_kong():
    s=Shot('mailbox-kong',10.2,.9,(157,112));b=60/112*2;s.bg('ga-barn',quiet=False,depth=.55,scale=1.12)
    out=b*5;cage=b*6.9;pl=b*8.8
    rat=lambda t:(ss(cage+.35,cage+.5,t)*(1-ss(pl-.35,pl-.2,t))+ss(pl+.5,pl+.65,t))
    s.put('mailbox',1440,2330,1720,f=lambda t:dict(turn=.8*spring(t-cage,3,3)),z=2,rate=30)
    GX,GY=1440,640;sw=[b*1.5,b*3,b*4.5]
    s.put('gorilla',GX,GY,560,f=lambda t:dict(y=-70*sum(sin(pi*lin(q-.15,q+.25,t)) for q in sw),turn=sum(-20*ss(q-.2,q,t)*(1-ss(q+.05,q+.35,t)) for q in sw)+3*sin(t*5)*(t<cage)+7*sin(t*21)*rat(t),x=26*sin(t*21)*rat(t),sy=1-.12*sum(land(t,q+.25,7,2.6) for q in sw)-.2*land(t,cage,6,2.4)),parts=dict(head=lambda t:4*sin(t*4)),z=4,rate=30)
    hit=b*4.5
    for i,(rx,ry,w,ph) in enumerate(((760,170,1.9,0),(900,230,1.6,2.2),(680,120,2.2,4.1))):
        def f(t,rx=rx,ry=ry,w=w,ph=ph,i=i):
            a=w*t+ph;x,y=rx*cos(a),ry*sin(a)-260-70*i;d=-sin(a);g=dict(x=x,y=y,sx=(1 if d<0 else -1)*max(.15,abs(d))**.5,turn=8*sin(a*2),s=1+.15*sin(a))
            if i==1 and t>pl-1.1:k=ss(pl-1.1,pl,t);return dict(x=mix(x,0,k)+22*sin(t*21)*rat(t)*(t>pl),y=mix(y,-710,k)-190*sin(pi*k)+30*land(t,pl,6,2.6),sx=mix(g['sx'],1,k),turn=g['turn']*(1-k)-9*sin(pi*k)+4*sin(t*21)*rat(t)*(t>pl),s=1+.2*k)
            if i==0 and t>hit:a0=w*hit+ph;v=t-hit;return dict(x=rx*cos(a0)-700*v,y=ry*sin(a0)-260+1500*v*v-200*v,turn=-500*v,show=v<1.6)
            return g
        def z_(i=i):return 5 if i!=1 else 7
        s.put('biplane-side',GX,GY,210,'mid',f=f,z=z_(),rate=30)
    for i in range(4):s.put('photo-smoke-low',GX,GY,60,(0,.5),f=(lambda i:lambda t:(lambda u:dict(x=760*cos(1.9*hit)-600*(u+.12*i),y=170*sin(1.9*hit)-260+1400*(u*.3+.12*i)**2,s=.3+u,turn=-80+20*i,show=0<=u<.8))(t-hit-.12*i))(i),z=5,rate=30)
    s.put('birdcage-tall',GX,GY+35,690,f=lambda t:dict(y=-1900*(1-ss(cage-.5,cage,t)**2),turn=6*sin(t*4)*(1-ss(cage-.1,cage,t))+2.6*sin(t*21+.6)*rat(t),x=14*sin(t*21)*rat(t),sy=1-.10*land(t,cage,6,2.6)-.08*land(t,pl,6,2.6)),z=6,rate=30)
    # last beat: now that he is in, one pilot lands on the cage
    s.put('hen',2550,2120,520,f=lambda t:dict(turn=2*sin(t*2),y=hop(t,cage+.05,.45,260),sy=1-.14*land(t,cage+.5,6,2.6)),parts=dict(head=lambda t:5*sin(t*4)),z=3)
    s.cam=lambda t:(1440,mix(mix(440,1080,ss(out,out+1.0,t)),520,ss(cage+.5,cage+1.5,t))+26*dec(t,cage,5)*sin(t*66),mix(mix(2.1,1,ss(out,out+1.0,t)),1.42,ss(cage+.5,cage+1.5,t)));s.save()

@shot
def dino_chase():
    s=Shot('dino-chase',10.4,.9,(163,132));b=60/132*2;V=1500;s.scroll('ga-cotton',V*.6,quiet=True,depth=1,scale=1.16,y=-60)
    c=b*2.2;p=b*6;w0=b*7.6
    fear=lambda t:ss(c,c+.5,t)*(1-ss(p+.5,p+1,t))
    s.put('tandem-riders',1250,2050,900,f=lambda t:dict(x=-130*fear(t)+60*sin(t*1.1)-260*ss(w0+1.2,10.2,t),y=-10*abs(sin(t*12)),turn=1.6*sin(t*12)-4*fear(t)),parts=dict(head=lambda t:5*sin(t*(18 if fear(t)>.5 else 3)),head_far=lambda t:5*sin(t*(19 if fear(t)>.5 else 4)+1)),z=4,rate=30)
    s.put('tyrannosaurus',0,2130,1640,f=lambda t:dict(x=path([(c-.6,3900),(c+1.0,2560),(p-.5,2400),(p+1.9,-1100)],t)[0],y=-85*abs(sin(t*8)),turn=5*sin(t*8+.6)-3,sy=1-.04*cos(t*16),show=t>c-.6),parts=dict(leg=lambda t:4*sin(t*8),arm=lambda t:6*sin(t*16),head=lambda t:5*sin(t*8)),z=6,rate=30)
    s.put('dutch-woman',0,2110,1050,f=lambda t:dict(x=path([(w0-.3,3500),(w0+1.0,1900),(10.4,250)],t,False)[0],y=-70*abs(sin(t*11)),turn=6*sin(t*11),show=t>w0-.3),parts=dict(arm=lambda t:8*sin(t*22)),z=7,flip=True,rate=30)
    s.put('photo-smoke-low',2300,2110,130,'mid',f=lambda t:dict(x=60*sin(t*9),s=.7+.2*sin(t*13),show=c+.3<t<p),z=5,rate=30)
    for i in range(12):leaf(s,LV[i%14],0,0,150,(lambda i:lambda t:(lambda u:dict(x=-200+V*1.1*u,y=400+(i*230)%1500+90*sin(u*5+i),turn=400*u+i*40,show=0<=u<2.2))((t-i*.8)))(i),z=9)
    s.cam=lambda t:(1440,1080+(14*sin(t*16)*fear(t)),mix(1.12,1,ss(c-.5,c+.5,t)));s.save()

@shot
def fire_chase():
    s=Shot('fire-chase',10.4,.1,(167,138));b=60/138*2;V=-1700;s.scroll('main-street-night',V*.6,depth=1,scale=1.16,y=-60)
    c=b*2;ov=b*5.4;hop_t=b*8.6
    EX=lambda t:1500+60*sin(t*1.4)+240*ss(c,c+.8,t)*(1-ss(ov,ov+.8,t))-330*ss(ov+.4,ov+1.2,t)
    GY=2040;eng=lambda t:dict(x=EX(t),y=-12*abs(sin(t*15))+30*land(t,hop_t+.6,6,2.4)*(t>hop_t+.6),turn=.8*sin(t*13)-2.4*spring(t-c,1.2,1.5),sy=1-.10*land(t,hop_t+.6,6,2.4)*(t>hop_t+.6))
    wh=dict(f=lambda t:wrap(-V*t/70*57.3/2.2),rate=30)
    s.put('fire-engine',0,GY,600,f=eng,parts=dict(wheel_front=wh,wheel_back=wh),z=4,rate=30)
    s.put('dalmatian',0,GY-452,430,f=lambda t:(lambda g:dict(x=g['x']-180,y=g['y']-30*abs(sin(t*9))*(c<t<hop_t),turn=g['turn'],sx=-1 if c+.2<t<ov+.4 else 1))(eng(t)),parts=dict(tail=lambda t:15*sin(t*18),head=lambda t:8*sin(t*13)),z=3,rate=30)
    def fire(t):
        if t<hop_t:
            x=path([(c-.5,-700),(c+.7,250),(ov-.3,330),(ov+1.2,2620),(hop_t,2560)],t)[0];y=1960-150*abs(sin(t*7.5));tu=-14*cos(t*15);k=1
            if t>hop_t-.5:tu=mix(tu,0,ss(hop_t-.5,hop_t,t))
        else:
            u=lin(hop_t,hop_t+.6,t);x=mix(2560,EX(t)+420,u);y=mix(1960,GY-520,u)-4*520*u*(1-u)+eng(t)['y']*u;tu=-360*u+8*sin(t*9);k=mix(1,.8,u)
        return dict(x=x,y=y,turn=tu,s=k*(1+.05*sin(t*33)),sy=1+.08*sin(t*27),show=t>c-.5)
    s.put('photo-fire-ball',0,0,430,(.55,1),f=fire,z=6,rate=30)
    for i in range(16):
        t0=c-.3+i*.32;s.put('photo-smoke-low',0,0,90,(1,.5),f=(lambda t0:lambda t:(lambda u:dict(x=fire(t0)['x']-150-900*u,y=fire(t0)['y']-150-120*u,s=.4+1.2*u,turn=8*sin(u*5),show=0<=u<.7 and t0<hop_t-1.6))(t-t0))(t0),z=5,rate=30)
    s.cam=lambda t:(1440,mix(1180,1080,ss(c-.4,c+.5,t)),mix(1.14,1,ss(c-.4,c+.5,t))+.10*ss(hop_t,hop_t+1.2,t));s.save()

@shot
def humpty_hatch():
    s=Shot('humpty-hatch',10.4,.9,(173,106));b=60/106;s.bg('ga-oaks',quiet=True,depth=.4,scale=1.15)
    HX,HY,H=1500,2110,1500;sit=b*4;rat=b*6;pop=b*10;TOP=HY-H
    jit=lambda t:sum(ss(q-.02,q,t)*(1-ss(q+.2,q+.45,t)) for q in(rat,rat+b*1.5,rat+b*2.5,rat+b*3,rat+b*3.4))
    s.put('humpty-dumpty',HX,HY,H,f=lambda t:dict(x=16*jit(t)*sin(t*50),turn=2.5*jit(t)*sin(t*43),sy=1-.06*land(t,sit,5,2.4)+.05*jit(t),show=t<pop),z=3,rate=30)
    def hen(t):
        if t<sit:
            w=ss(0,sit-.9,t);u=lin(sit-.7,sit,t);return dict(x=mix(-1900,-900,w)+u*860,y=HY-TOP-40*abs(sin(t*10))*(u==0)+mix(0,-(HY-TOP)+40,u)-4*420*u*(1-u),turn=5*sin(t*10)*(u==0)-14*sin(pi*u))
        y=40
        if t>pop:v=t-pop;y=mix(40,470,ss(.0,.5,v))-300*sin(pi*min(1,v/.5));return dict(x=-40+W(t)+60,y=y-30*abs(sin(v*9))*(v>1),turn=6*sin(v*9)*(v>1),sy=1-.15*land(t,pop+.5,6,2.5))
        return dict(x=-40+16*jit(t)*sin(t*50),y=y-60*jit(t)*abs(sin(t*25)),sy=1-.16*land(t,sit,6,2.5)-.10*ss(sit+.4,sit+.8,t)*(1-min(1,jit(t))),turn=3*sin(t*2))
    W=lambda t:-(430*max(0,t-pop-1.1))
    s.put('plymouth-rock-hen',HX,TOP,640,f=hen,parts=dict(head=lambda t:7*sin(t*6)),z=5,rate=30)
    s.put('dodo',HX,HY,1250,f=lambda t:(lambda v:dict(x=W(t),y=-34*abs(sin(v*9))*(v>1),s=max(.1,ss(-.02,.18,v)+.12*spring(v-.18,2.4,3)),turn=5*sin(v*9)*(v>1),show=v>0))(t-pop),parts=dict(head=lambda t:6*sin(t*9),tail=lambda t:6*sin(t*12)),z=4,rate=30)
    for i in range(10):s.put('photo-smoke-low',HX,HY-700,130,(0,.5),f=(lambda i:lambda t:(lambda u:dict(s=.2+1.2*u,x=500*u*cos(i*.63),y=500*u*sin(i*.63),turn=i*36,show=0<=u<.6))(t-pop+.05))(i),z=6,rate=30)
    # last beat: the little ones follow
    for k in range(3):s.put('dodo',HX,HY+20,300,f=(lambda k:lambda t:(lambda v:dict(x=250+k*300-(560*max(0,v-.45)),y=(-1400*(1-min(1,v/.4))**1*(v<.4))-60*abs(sin(v*13+k))*(v>.45),turn=8*sin(v*13+k),show=v>0,sy=1-.2*land(t,pop+1.5+.35*k+.4,6,2.6)))(t-pop-1.5-.35*k))(k),parts=dict(head=lambda t:6*sin(t*14)),z=7,rate=30)
    s.cam=lambda t:(mix(1440,1300,ss(pop+1,10,t)),1080,mix(1.0,1.12,ss(sit,pop,t))-.12*ss(pop,pop+.3,t));s.save()

@shot
def trunk_zoo():
    s=Shot('trunk-zoo',10.2,.9,(179,120));b=.5;s.bg('rail-fence',quiet=False,depth=.4,scale=1.15)
    TX,TY=1440,2090;Q=[(b*3,'kangaroo',-1,980),(b*5,'camel',1,1050),(b*7,'moose',-1,1150),(b*8.5,'hippopotamus',1,820),(b*10,'zebra',1,960)]
    man=b*11;gulp=b*16.5;go=b*18.6;chew=[gulp+.45,gulp+.7,gulp+.95]
    op=lambda t:min(30,sum(30*ss(q-.12,q,t)*(1-ss(q+.35,q+.55,t)) for q,*_ in Q)+30*ss(gulp-1.1,gulp-.8,t)*(1-ss(gulp+.12,gulp+.2,t)))
    ant=lambda t:sum(ss(q-.5,q-.12,t)*(1-ss(q-.1,q,t)) for q,*_ in Q)
    def tr(t):
        v=max(0,t-go);h=abs(sin(v*8.5));return dict(x=900*v+13*ant(t)*sin(t*60),y=-190*h*(v>0),turn=2.5*ant(t)*sin(t*47)+(7*sin(v*17)),sy=1-.16*ant(t)+.10*sum(spring(t-q,2.6,4) for q,*_ in Q)-.18*land(t,gulp+.2,6,2.4)*(t>gulp+.2)+.05*sin(v*17)-.13*sum(land(t,q,9,2.4) for q in chew)-.12*ss(go-.25,go-.03,t)*(t<go),sx=1+.05*ant(t)+.06*sum(land(t,q,9,2.4) for q in chew))
    s.put('trunk',TX,TY,620,f=tr,parts=dict(lid=dict(f=op,rate=30)),z=5,rate=30)
    for i,(q,n,sd,h) in enumerate(Q):
        def f(t,q=q,sd=sd,i=i):
            u=(t-q)/.65
            if u<0:return dict(show=False)
            if u<1:return dict(x=sd*820*u,y=mix(-430,-40,u)-4*820*u*(1-u),s=.12+.88*ss(0,.55,u),turn=sd*26*sin(2*pi*u))
            v=t-q-.65;return dict(x=sd*(820+760*v),y=-40-46*abs(sin(v*9)),turn=5*sin(v*9),sy=1-.14*land(t,q+.65,7,2.5),show=v<3)
        s.put(n,TX,TY,h,f=f,parts=dict(head=lambda t:3*sin(t*8)),z=6 if i%2 else 4,rate=30)
    def mn(t):
        u=ss(man,man+1.5,t);x=mix(2000,560,u);st=t<man+1.5;g=lin(gulp-.35,gulp+.1,t)
        return dict(x=mix(x,0,g),y=(-28*abs(sin(t*10)) if st else 0)+mix(0,-520,ss(0,.6,g)),turn=(4*sin(t*10) if st else -9*ss(gulp-1.0,gulp-.7,t)*(1-g))-200*g,s=1-.9*g**1.4,show=t>man and g<1)
    s.put('suitcase-man',TX,TY+20,1150,f=mn,parts=dict(head=lambda t:5*sin(t*4)),z=7,rate=30)
    s.put('suitcase',TX,TY-520,240,'mid',f=lambda t:(lambda u:dict(x=-760*u,y=-900*u+1330*u*u+(0),turn=-420*u,show=0<u<1.05) if u<1.05 else (lambda v:dict(x=-800+1150*v,y=400-170*abs(sin(v*11)),turn=9*sin(v*22),sy=1-.25*land(t,gulp+.45+.84,7,2.6)*(v<=0)-.15*(1-abs(sin(v*11)))*(v>0)))(max(0,t-go-.35)))((t-gulp-.45)/.8),z=8,rate=30)
    s.cam=lambda t:(mix(1440,1560,ss(go,11,t)),mix(1180,1080,ss(b*2,b*4,t)),mix(1.16,1,ss(b*2,b*3.2,t)));early(s,.8);s.save()

@shot
def sword_kebab():
    s=Shot('sword-kebab',9,.3,(181,98));b=60/98;s.bg('reef-light',quiet=False,depth=.35,scale=1.15)
    I=[('apple-cut',2050,270),('ham',1500,230),('squash-round',980,230),('bread-loaf',500,190)]
    # the tip of the sword goes left; each thing stays on it
    H=560;Wd=H*2.92;tip=lambda t:path([(0,3300),(b*2,2900),(b*7.2,330),(b*8.4,560),(12,560)],t)[0]
    Y=lambda t:1050+30*sin(t*2.1)
    B_=b*11;bite=lambda t:t>B_
    s.put('swordfish',0,0,H,(0,.47),f=lambda t:dict(x=tip(t)+(14*sin(t*40)*dec(t,B_,3))+900*max(0,t-B_-1.1)**2*1.6+160*ss(B_,B_+.3,t),y=Y(t),turn=2*sin(t*2.1)+8*spring(t-B_,2,2)),parts=dict(tail=lambda t:10*sin(t*11),fin=lambda t:8*sin(t*7)),z=4,rate=30)
    for i,(n,x,h) in enumerate(I):
        off=470-128*i  # place on the sword, from the tip
        def hitt(x=x):
            t=0
            while tip(t)>x and t<12:t+=1/60
            return t
        T=hitt()
        def f(t,x=x,off=off,T=T,i=i):
            if t<T:return dict(x=x,y=1050+26*sin(t*1.7+i),turn=14*sin(t*1.1+i*2))
            k=ss(T,T+.5,t);return dict(x=tip(t)+mix(0,off,k),y=Y(t),turn=16*spring(t-T,2.4,3)+mix(14*sin(T*1.1+i*2),0,k)+3*sin(t*3+i),s=mix(1,.78,k)*(1+.1*spring(t-T,3,4)),show=not bite(t))
        s.put(n,0,0,h,'mid',f=f,z=5,rate=30)
    def sh(t):
        u=ss(B_-1.6,B_-.4,t);x=mix(-900,-260,u)+520*ss(B_-.16,B_,t);
        if t>B_+.7:v=t-B_-.7;x=260-1300*v*v-250*v
        return dict(x=x,y=1070+20*sin(t*3)+30*sin(t*22)*(B_+.1<t<B_+.7),turn=-6*ss(B_-.4,B_-.16,t)+6*ss(B_-.16,B_,t),sx=(1 if t<B_+.7 else -1),sy=1+.35*ss(B_,B_+.12,t)+.06*sin(t*22)*(B_+.1<t<B_+.7))
    s.put('hammerhead',0,0,520,(.75,.5),f=sh,parts=dict(tail=lambda t:7*sin(t*9),fin=lambda t:7*sin(t*8)),z=8,rate=30)
    r=random.Random(3)
    for i in range(14):
        x=r.uniform(100,2800);t0=r.uniform(0,8);s.put('photo-bubble',x,2300,r.uniform(60,130),'mid',f=(lambda t0,i:lambda t:(lambda u:dict(x=40*sin(u*4+i),y=-620*u,show=0<=u<4))(t-t0))(t0,i),z=9 if i%3==0 else 1,rate=30)
    for i in range(6):s.put('photo-bubble',620+40*i,1040,90+20*(i%3),'mid',f=(lambda i:lambda t:(lambda u:dict(x=(i-2.5)*160*u,y=-800*u-60*i*u,show=0<u<1.5))(t-B_-.25-.05*i))(i),z=9,rate=30)
    s.cam=lambda t:(mix(1560,1440,ss(0,b*4,t)),1080,1.08-.0*t);s.save()

@shot
def porcupine_balloon():
    s=Shot('porcupine-balloon',10.4,.9,(191,110));b=60/110;s.bg('hay-fog',quiet=False,depth=.35,scale=1.18)
    PX,PY=1560,2080;w=b*4;pop=b*7.5;hat=b*13.2;crash=b*15.5
    s.put('porcupine',PX,PY,760,f=lambda t:dict(x=-2300*(1-lin(0,w,t)),y=-22*abs(sin(t*10))*(t<w),turn=3*sin(t*10)*(t<w)-5*ss(w+.4,w+.8,t)*(1-ss(pop,pop+.1,t)),sy=1-.10*land(t,pop,6,2.6)-.16*land(t,hat,6,2.6)-.07*land(t,crash,6,2.6)),parts=dict(head=lambda t:-4*ss(w+.3,w+.6,t)*(1-ss(pop,pop+.1,t))+4*sin(t*5)*(t<w or pop<t<hat),tail=lambda t:4*sin(t*7)),z=4,rate=30)
    P=[(pop,PX,1330),(pop+.35,2500,300),(pop+.7,2300,1500),(pop+1.0,1200,1800),(pop+1.3,300,1300),(pop+1.6,500,300),(pop+1.95,1700,350),(pop+2.25,2600,900),(pop+2.55,1900,1700),(hat-.35,1300,500),(hat,PX+150,PY-700)]
    def bal(t):
        if t<pop:u=ss(0,pop,t);return dict(x=PX+60*sin(t*1.5)*(1-u),y=mix(260,PY-740,u),turn=5*sin(t*1.5)*(1-u),sy=1-.05*ss(pop-.2,pop,t))
        if t<hat:
            x,y=path(P,t,False);x2,y2=path(P,t+.05,False);k=lin(pop,hat,t);return dict(x=x,y=y,turn=math.degrees(math.atan2(y2-y,x2-x))+90,s=mix(1,.34,k),sx=1-.35*k+.12*sin(t*45))
        return dict(x=PX+150,y=PY-560,turn=74+5*spring(t-hat,2,2.5),s=.42,sx=.62-.08*land(t,hat,5,2))
    s.put('hot-air-balloon',0,0,1350,(.5,1),f=bal,z=5,rate=30)
    for i in range(9):
        t0=pop+.04+i*.3;s.put('photo-smoke-low',0,0,90,(.5,.5),f=(lambda t0,i:lambda t:(lambda u,g:dict(x=g['x'],y=g['y'],s=.3+.9*u,turn=g['turn']+90,show=0<=u<.45))(t-t0,bal(t0)))(t0,i),z=3,rate=30)
    s.put('photo-lightning' if 0 else 'splash-burst',PX,1350,420,'mid',f=lambda t:dict(s=.5+3*(t-pop),show=pop<=t<pop+.14),z=6,rate=30)
    # last beat: the basket is a little late
    s.put('balloon-basket',2420,PY+30,640,f=lambda t:(lambda u:dict(y=-2700*(1-u*u),turn=8*sin(t*9)*(1-u)+5*spring(t-crash,2.4,2.5),sy=1-.25*land(t,crash,6,2.4),show=u>0))(lin(crash-.8,crash,t)),z=6,rate=30)
    s.put('photo-smoke-low',2420,PY,200,'mid',f=lambda t:(lambda u:dict(s=.4+1.1*u,y=-60*u,show=0<=u<.8))(t-crash),z=5,rate=30)
    s.cam=lambda t:(1440,1080+20*dec(t,crash,5)*sin(t*70),1.0+.0);s.save()

if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

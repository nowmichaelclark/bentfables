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
        t0=b*2*(i+1);s.put('photo-pumpkin-little',CX,CY+14,130,f=(lambda t0:lambda t:(lambda a:dict(x=RR*sin(a),y=-RR*cos(a),turn=math.degrees(a),sy=1-.3*land(t,t0,6,3),show=t>=t0))(math.radians(-9+w*(t-t0))))(t0),z=2,rate=30)
    J=b*11   # the cow over the tractor
    def cow(t):
        u=(t-J)/1.5;a=math.radians(-0+12);
        if u<=0:q=math.radians(26+w*(t-J));return dict(x=RR*sin(q),y=-RR*cos(q),turn=26+w*(t-J))
        if u<1:q=math.radians(mix(26,-26,u));L=RR+4*760*u*(1-u);return dict(x=L*sin(q),y=-L*cos(q),turn=mix(26,-26,u)+18*(u-.5)*2*-1)
        q=math.radians(-26+w*(t-J-1.5));return dict(x=RR*sin(q),y=-RR*cos(q),turn=-26+w*(t-J-1.5),sy=1-.15*land(t,J+1.5))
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
    s.put('haystack',1500,2130,640,z=5)
    grow=lambda t:ss(lay,lay+.35,t)+.18*spring(t-lay-.35,2.6,3.2)
    def hen(t):
        st=ss(b*2.5,lay-.1,t)*(1 if t<lay else 0);sq=.28*st;g=grow(t)
        return dict(y=-815*g+70*st*0,sy=1-sq+.10*land(t,lay+.35,4,2.5)+.02*sin(t*5),sx=1+.8*sq*.6,x=9*st*sin(t*60),turn=5*sin(t*3)*(1 if t<b*2.5 else 0)+9*spring(t-lay-.3,1.4,1.8))
    s.put('hen',1500,1720,880,(.5,1),f=hen,parts=dict(head=lambda t:5*sin(t*5) if t<lay+1 else -5+3*sin(t*2),tail=lambda t:4*sin(t*9)),z=4,rate=30)
    s.put('photo-pumpkin-tall-stem',1500,1840,1050,f=lambda t:(lambda g:dict(s=max(.03,g),show=t>lay,turn=4*spring(t-lay-.35,1.5,2)))(grow(t)),z=3,rate=30)
    def rs(t):
        u=ss(roo,roo+1.1,t);f=ss(faint,faint+.45,t)
        return dict(x=1300*(1-u),y=-50*abs(sin(t*10))*(1-u)-300*f,turn=88*f**2+6*land(t,faint+.45,5,2.5)*(1 if t>faint+.45 else 0)-10*ss(roo+1.3,roo+1.5,t)*(1-f))
    s.put('rooster-tall',2230,2110,800,(.62,1),f=rs,parts=dict(head=lambda t:(-5 if roo+1.2<t else 5*sin(t*9)),leg=lambda t:7*sin(t*10) if t<roo+1.1 else 0,leg_far=lambda t:-7*sin(t*10) if t<roo+1.1 else 0),z=6,rate=30)
    for i in range(10):
        a=-pi*(i+.5)/10;leaf(s,LV[i%14],1500,1760,170,(lambda a,i:lambda t:(lambda u:dict(x=1100*cos(a)*u,y=1000*sin(a)*u+900*u*u,turn=300*u*(-1)**i,show=0<=u<1.5))(t-lay))(a,i),z=6)
    s.cam=lambda t:(mix(1500,1700,ss(roo,roo+1,t)),mix(1330,960,ss(lay,lay+.4,t)),mix(1.45,.95,ss(lay,lay+.4,t))+.04*dec(t,lay,4)*sin(t*50));s.save()

@shot
def graveyard_band():
    s=Shot('graveyard-band',11,.1,(66,132));b=60/132;s.bg('graveyard-night',quiet=False,depth=.35,scale=1.15)
    s.put('photo-moon-full',2250,480,560,'mid',z=-45,depth=.1)
    start=b*4;end=b*20;wall=1690
    rise=lambda t,d:ss(start*.4+d,start*.4+d+.5,t)
    fall=lambda t,d:max(0,t-end-d)
    bob=lambda t:abs(sin(pi*t/b/2*1))
    def sk(i):
        def f(t):
            u=rise(t,.35*i);q=fall(t,.12*i);return dict(y=1700*(1-u)+(-34*bob(t)+17)*(1 if t<end else 0)+2600*q*q,turn=5*sin(pi*t/b/2+i)*(1 if t<end else 0)+60*q*(-1)**i)
        return f
    X=[560,1440,2320];SC=[.785,.838,.785];SW=[start+b*4*k for k in(1,2,3)]  # the skulls change necks on these beats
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
    for i,x in enumerate(X):
        al=lambda t,i=i:(20+38*sin(pi*t/b/2+i*2.1)+(70*ss(end-b*2,end-b,t)))
        ar=lambda t,i=i:(-20+38*sin(pi*t/b/2+i*2.1)-(70*ss(end-b*2,end-b,t)))
        fo=lambda t,i=i:28*sin(pi*t/b/2+i*2.1-.7)
        s.put('skeleton',x,2720,1880 if i==1 else 1760,f=(lambda i:lambda t:(lambda g:{**g,'turn':3*sin(pi*t/b/2)*(1 if t<end else 0)+60*fall(t,.12*i)*(-1)**i})(sk(i)(t)))(i),parts=dict(head=dict(f=head(i),rate=30),arm_l=dict(f=al,rate=30),arm_r=dict(f=ar,rate=30),fore_l=dict(f=fo,rate=30),fore_r=dict(f=fo,rate=30)),z=2+(i==1),rate=30)
    for j,(x,n,h) in enumerate(((1000,'photo-jack-smile',430),(1880,'photo-jack-o-lantern',400))):
        s.put(n,x,wall+40,h,f=(lambda j:lambda t:(lambda q:dict(sy=1-.16*q,sx=1+.1*q,y=-0))(max(0,cos(pi*t/b+(0 if j else pi)))**4*(1 if start<t<end else 0)))(j),z=5,rate=30)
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
    s=Shot('odd-train',11,.9,(73,116));b=60/116*2;s.bg('depot',quiet=False,depth=.6,scale=1.2)
    GY=1880;st=b*5.5;go=b*8.2
    C=[('locomotive',0,900),('bathtub',1330,470),('sofa',2330,560),('grand-piano',3240,760),('banquet-table',4150,560),('cottage',5230,900)]
    def X(t):
        u=lin(0,st,t);d=6100*(1-(1-u)**1.7);g=max(0,t-go);return -1500+d+420*g*g
    for i,(n,off,h) in enumerate(C):
        k=st+.07*i;kg=go+.09*i
        f=lambda t,off=off,k=k,kg=kg,i=i:dict(x=X(t-.0)-off+46*dec(t,k,5)*sin(16*(t-k))-(40*dec(t,kg,4)*sin(14*(t-kg))),y=-9*abs(sin(X(t)/95+i*1.7)),turn=1.3*sin(X(t)/110+i*2)+3.0*dec(t,k,4)*sin(15*(t-k)))
        s.put(n,0,GY,h,f=f,z=4,rate=30)
        if i:s.put('water-wheel',0,GY+70,230,'mid',f=lambda t,off=off,k=k:dict(x=X(t)-off-190+46*dec(t,k,5)*sin(16*(t-k)),turn=wrap(X(t)/115*57.3)),z=5,rate=30);s.put('water-wheel',0,GY+70,230,'mid',f=lambda t,off=off,k=k:dict(x=X(t)-off+190+46*dec(t,k,5)*sin(16*(t-k)),turn=wrap(X(t)/115*57.3)),z=5,rate=30)
    s.put('photo-bear' if 0 else 'saint-bernard',0,GY-300,560,f=lambda t:dict(x=X(t)-1330+30*dec(t,st,4)*sin(14*(t-st)),y=-9*abs(sin(X(t)/95+1.7)),turn=5*dec(t,st,3)*sin(12*(t-st))),z=3,rate=30)
    s.put('skeleton-dandy',0,GY-190,640,f=lambda t:dict(x=X(t)-2330+30*dec(t,st,4)*sin(13*(t-st)),y=-9*abs(sin(X(t)/95+3.4)),turn=4*sin(t*4)+9*dec(t,st,3)*sin(11*(t-st))),z=6,rate=30)
    for i in range(22):
        t0=.05+i*.5;s.put('photo-smoke-low',0,GY-900,150,'mid',f=(lambda t0,i:lambda t:(lambda u:dict(x=X(t0)+330+(60*sin(i))-160*u,y=-430*u,s=.4+1.7*u,turn=-20*u,show=0<=u<1.4))(t-t0))(t0,i),z=3,rate=30)
    # last beat: one more passenger, on foot
    T0=go+.9
    s.put('teddy-piper',0,2050,620,f=lambda t:(lambda u:dict(x=-350+1050*u,y=-50*abs(sin(u*11)),turn=6*sin(u*11),show=u>0))(max(0,t-T0)),z=8,flip=True,rate=30)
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
    s=Shot('smoke-bats',10.6,.1,(95,84));b=60/84;s.bg('night-stars',quiet=False,depth=.15,scale=1.15)
    s.put('photo-moon-full',2250,520,820,'mid',z=-9,depth=.3)
    P=[b*2,b*4,b*6,b*8];cough=b*10
    puffk=lambda t:sum(ss(q-.6,q-.1,t)*(1-ss(q,q+.25,t)) for q in P)
    s.put('skull-cigar',980,2360,1950,f=lambda t:dict(turn=-6*puffk(t)+2*sin(t*1.3)+(5*dec(t,cough,3)+5*dec(t,cough+.55,3))*sin(t*30),sy=1+.04*puffk(t)-.10*land(t,cough,5,2.5)-.08*land(t,cough+.55,5,2.5)),z=4,rate=30)
    MX,MY=1700,1880
    for k,q in enumerate(P):
        for j in range(3):
            def path_(u,k=k,j=j):return 150+230*u+(j-1)*260*u+110*sin(u*3+j),-560*u-60*u*u-(j%2)*160*u
            s.put('photo-smoke-low',MX,MY,240,'mid',f=(lambda q,j,p:lambda t:(lambda u:dict(x=p(u)[0],y=p(u)[1],s=.25+1.0*min(u,1)-1.1*max(0,u-1),turn=30*u*(-1)**j,show=0<=u<1.6))(t-q-.1*j))(q,j,path_),z=5,rate=30)
            s.put('bat-flying',MX,MY,330,'mid',f=(lambda q,j,p,k:lambda t:(lambda u:dict(x=p(u)[0]+(160*(u-1)**2*(1 if j else -1)),y=p(u)[1]-130*max(0,u-1)**2,s=.3+.7*ss(.9,1.4,u),turn=10*sin(u*6+j),show=u>=.95))(t-q-.1*j))(q,j,path_,k),parts=dict(lwing=dict(f=lambda t,j=j:2+12*sin(t*24+j),rate=30),rwing=dict(f=lambda t,j=j:-2-12*sin(t*24+j),rate=30)),z=6,rate=30)
    for j in range(5):s.put('photo-smoke-low',MX,MY,300,'mid',f=(lambda j:lambda t:(lambda u:dict(x=130+(60+90*j)*u,y=-160*u*(j%3),s=.3+1.2*u,turn=25*u,show=0<=u<1.1))(t-cough-.55-.05*j))(j),z=7,rate=30)
    s.put('witch-flying',MX,MY,900,'mid',flip=True,f=lambda t:(lambda u:dict(x=200+150*ss(0,.7,u)+330*max(0,u-.8)**2,y=-420*ss(0,.7,u)-640*max(0,u-.8)-60*sin(u*4),s=.15+.85*ss(0,.7,u),turn=-30*(1-ss(0,.7,u))+7*sin(u*5),show=u>0))(t-cough-.6),z=6,rate=30)
    s.cam=lambda t:(1440,1080,mix(1.06,1,ss(0,b*4,t)));s.save()

@shot
def cauldron_house():
    s=Shot('cauldron-house',11,.1,(106,100));b=.6;s.bg('night-path',quiet=True,depth=.4,scale=1.15)
    CX,CY=1380,1960
    D=[(b*3,'old-boots',330,20),(b*5,'alarm-clock',330,-15),(b*7,'skull',330,30),(b*8,'corn-ear',430,-40)];boil=b*9;up=b*12
    kick=lambda t:sum(land(t,q,6,2.6) for q,*_ in D)
    bub=lambda t:ss(boil,up-.1,t)*(1-ss(up,up+.1,t))
    def pot(t):return dict(sy=1-.10*kick(t)+.05*bub(t)*sin(t*44)-.22*land(t,up,4,2.4),sx=1+.07*kick(t)+.05*bub(t)*sin(t*37)+.12*land(t,up,4,2.4),turn=5*bub(t)*sin(t*31)+2*kick(t))
    s.put('campfire-wood',CX,CY+140,420,f=lambda t:dict(),z=2)
    s.put('cauldron',CX,CY,900,f=pot,z=4,rate=30)
    for i,(q,n,h,a) in enumerate(D):
        s.put(n,0,0,h,'mid',f=(lambda q,a,i:lambda t:(lambda u:dict(x=mix(2130,CX,u),y=mix(1250,CY-690,u)-4*620*u*(1-u),turn=a+420*u*(-1)**i,s=mix(1,.75,ss(.8,1,u)),show=0<=u<1))((t-q+.75)/.75))(q,a,i),z=3,rate=30)
        s.put('splash-crown',CX,CY-690,330,f=(lambda q:lambda t:(lambda u:dict(s=.5+.7*u,sy=1.2*sin(pi*min(1,u)),show=0<u<1))((t-q)/.42))(q),z=3,rate=30)
    s.put('witch-old',2330,2080,1350,f=lambda t:dict(turn=sum(-9*ss(q-1.05,q-.8,t)*(1-ss(q-.8,q-.6,t))+7*ss(q-.8,q-.6,t)*(1-ss(q-.4,q-.1,t)) for q,*_ in D)+6*dec(t,up,2)*sin(t*20),x=170*ss(up,up+.35,t),sy=1-.05*kick(t)*0),z=6,rate=30)
    for i in range(7):s.put('photo-smoke-low',CX+(i%3-1)*130,CY-740,120,'mid',f=(lambda i:lambda t:(lambda u:dict(x=60*sin(u*4+i),y=-430*u,s=.4+1.1*u,turn=38*(-1)**i+20*u,show=0<=u<1.2 and t<up+.3))(t-boil-.22*i))(i),z=3,rate=30)
    g=lambda t:ss(up,up+.3,t)+.16*spring(t-up-.3,2.2,2.6)
    s.put('crooked-house',CX,CY-600,1180,f=lambda t:dict(s=max(.02,g(t)),turn=7*spring(t-up-.3,1.2,1.6)+1.5*sin(t*2),show=t>up),z=3,rate=30)
    for i in range(6):leaf(s,LV[i*2],CX,CY-700,200,(lambda i:lambda t:(lambda u:dict(x=(i-2.5)*520*u,y=-900*u+900*u*u,turn=400*u,show=0<=u<1.6))(t-up))(i),z=7)
    # last beat: the clock is still in there somewhere; the witch gets her home and the boots walk off
    s.put('old-boots',CX,CY+110,400,f=lambda t:(lambda u:dict(x=-560-520*u*0-260*int(u/.4)-260*ss(0,.25,(u%.4))*1,y=-60*abs(sin(pi*min(1,(u%.4)/.25))),turn=8*sin(pi*(u%.4)/.4),show=u>0))(t-up-1.1),z=7,flip=True,rate=30)
    s.cam=lambda t:(mix(1620,1500,ss(up,up+.4,t)),mix(1330,1080,ss(up-.1,up+.4,t)),mix(1.28,1,ss(up-.1,up+.35,t)));s.save()

@shot
def moon_tailor():
    s=Shot('moon-tailor',10.6,.1,(117,76));b=60/76;s.bg('marsh-night',quiet=False,depth=.2,scale=1.15)
    S=[b*3,b*5,b*7];X,Y=1250,680
    MO=['photo-moon-full','photo-moon-gibbous','photo-moon-half','photo-moon-crescent']
    for i,n in enumerate(MO):
        a=S[i-1] if i else -1;z=S[i] if i<3 else 99
        s.put(n,X,Y,980,'mid',f=(lambda a,z:lambda t:dict(show=a<=t<z,turn=7*spring(t-a,1.6,2) if a>0 else 0,y=0))(a,z),z=1,rate=30)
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
    s.put('photo-koi-mouth',2180,2500,1250,'foot',f=lambda t:(lambda u:dict(y=1500*(1-u)+16*sin(t*3),turn=4*sin(t*2)))(ss(F,F+.8,t)),z=6,rate=30)
    s.put('photo-moon-crescent',2230,1110,560,'mid',f=lambda t:(lambda u:dict(y=1500*(1-u)+16*sin(t*3),turn=-105+6*sin(t*2),show=u>0))(ss(F,F+.8,t)),z=7,rate=30)
    s.put('splash-ring',2180,2130,420,f=lambda t:(lambda u:dict(sx=1+1.0*u,sy=1.1*sin(pi*min(1,max(0,u))),show=0<u<1))((t-F-.1)/.9),z=8,rate=30)
    s.cam=lambda t:(1440,mix(1000,1080,ss(S[0],S[0]+1,t)),mix(1.08,1,ss(0,S[0],t)));s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

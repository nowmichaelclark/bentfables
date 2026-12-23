from a import *
W.clear()
def pn(n):return [p['name'] for p in json.load(open(f'{R}assets/{n}/{n}.rig.json'))['parts'] if 'parent' in p]
@shot
def chimney_swifts():
    s=Shot('chimney-swifts',10,.8,(58,68));r=random.Random(12)
    s.rig('sky',[(f'b{i}',rect(4600,700),.24+.075*i,(0,i*430),(0,0),i) for i in range(6)],z=-60,x=-860,y=-450,depth=0)
    s.rig('town',[('hills',poly((0,300),(700,160),(1500,260),(2500,90),(3500,240),(4600,130),(4600,1500),(0,1500)),.16,(0,0),(0,0),0)],z=-40,x=-860,y=1480,depth=.5)
    s.rig('chimney',[('c',poly((0,0),(430,0),(460,1700),(-30,1700)),.07,(0,0),(0,0),2),('rim',rect(510,80),.04,(-40,-20),(0,0),3),('roof',poly((-1300,1000),(-150,560),(900,560),(2100,1050),(2100,1800),(-1300,1800)),.03,(0,0),(0,0),4)]+[(f'k{i}',rect(100,10),.2,(30+(i*137)%280,110+i*55),(0,0),3) for i in range(8)],z=3,x=1225,y=1180)
    n=54;mouth=(1440,1190)
    for i in range(n):
        t0=1.4+7.8*i/n+r.uniform(-.2,.2);ph=r.uniform(0,2*pi);om=r.uniform(1.5,2.0);R0=r.uniform(620,1250);y0=r.uniform(170,720);sz=r.uniform(120,210)
        def P(t,t0=t0,ph=ph,om=om,R0=R0,y0=y0):
            u=lin(t0-2.2,t0,t);rad=R0*(1-ss(0,1,u))+14;a=ph+om*t+3*u*u
            return mouth[0]+rad*cos(a),mix(y0,mouth[1],u**2.2)+rad*.27*sin(a)+(70*lin(.97,1,u)),sin(a)
        def f(t,P=P,t0=t0):
            x,y,d=P(t);x2,y2,_=P(t+.04);a=math.degrees(math.atan2(y2-y,x2-x));return dict(x=x,y=y,s=.8+.3*d,turn=(a+180)%360 if 0 else a+180,show=t<t0)
        s.put('swift',0,0,sz*1.3,'mid',f=f,parts=dict(wing=flap(.55,2,'y',i),wing_far=flap(.55,2,'y',i)),z=1 if i%2 else 2,name=f'swift{i}',rate=10)
    s.cam=lambda t:(1440,mix(980,1120,ss(3,9,t)),mix(1,1.22,ss(2,9.5,t)));s.save()

@shot
def octopus_juggle():
    s=Shot('octopus-juggle',9,.6,(81,116));b=60/116
    s.rig('water',[(f'w{i}',rect(4600,560),.72-.07*i,(0,i*480),(0,0),i) for i in range(6)]+[('sand',poly((0,2500),(1500,2420),(3100,2500),(4600,2400),(4600,3300),(0,3300)),.8,(0,0),(0,0),9)],z=-50,x=-860,y=-500,depth=.5)
    s.put('octopus',1440,2120,1500,f=lambda t:dict(turn=3*sin(pi*t/b/2),sy=1-.035*abs(sin(pi*t/b)),sx=1+.025*abs(sin(pi*t/b)),y=0),parts={p:(lambda i:lambda t:8*sin(pi*t/b/(1 if i%2 else 2)+i*1.3))(i) for i,p in enumerate(pn('octopus'))},z=0)
    it=['whelk','starfish','teapot','photo-pumpkin-little','watermelon','whelk'];n=len(it);hop=b*2;cyc=hop*n
    L,Rr=(640,900),(2240,900)
    for i,k in enumerate(it):
        def f(t,i=i):
            u=t/hop+i/n*2*3/3;j=math.floor(u);v=u-j;A,B=(L,Rr) if j%2==0 else (Rr,L)
            x=mix(A[0],B[0],v);y=A[1]-4*(560+90*(j%2))*v*(1-v)+30*sin(pi*v);return dict(x=x,y=y,turn=(t*230+i*60)*(1 if i%2 else -1))
        s.put(k,0,0,(230,270,250,250,210,200)[i],'mid',f=f,z=4,rate=30)
    r=random.Random(2)
    for i in range(12):
        x=r.uniform(100,2800);w=r.uniform(20,50);t0=r.uniform(-3,8)
        s.rig(f'bub{i}',[('o',ell(w,w),.3,(0,0),(w/2,w/2),0),('i',ell(w-9,w-9),.85,(0,0),(w/2-4.5,w/2-4.5),1)],z=-5,x=x,y=2300,f=(lambda t0,w:lambda t:dict(x=30*sin(t*3+w),y=-520*max(0,t-t0)))(t0,w))
    s.cam=lambda t:(1440,1080,mix(1.06,.97,ss(0,3,t))+.01*abs(sin(pi*t/b)));s.save()

@shot
def tuba_blast():
    s=Shot('tuba-blast',8.8,.84,(24,100));b=60/100;r=random.Random(3)
    s.rig('rays',[(f'r{i}',poly((0,0),(3200*cos(2*pi*i/16),3200*sin(2*pi*i/16)),(3200*cos(2*pi*(i+.5)/16),3200*sin(2*pi*(i+.5)/16))),.74,(0,0),(0,0),0) for i in range(16)],z=-50,x=1360,y=800,depth=1,f=lambda t:dict(turn=6*t))
    bt=[b*2*i for i in range(1,7)]
    blow=lambda t:sum(math.exp(-6*(t-q))*(1 if t>=q else 0) for q in bt);suck=lambda t:sum(ss(q-.4,q-.05,t)*(1 if t<q else 0) for q in bt if t<q and t>q-.45)
    s.put('tuba-player',2010,2420,1950,(.6,1),f=lambda t:dict(turn=-2.5*suck(t)+3.5*blow(t)+1*sin(t*2),sy=1+.03*suck(t)-.035*blow(t),sx=1-.02*suck(t)+.045*blow(t)),parts={p:(lambda t:5*sin(pi*t/b)) for p in pn('tuba-player')},z=5)
    bell=(1360,800);k=0
    for j,q in enumerate(bt):
        for i in range(11):
            a=math.radians(-90-38+r.uniform(-42,42));v=r.uniform(1100,2500);g=lambda t,a=a,v=v,q=q,sp=r.uniform(-500,500),z0=r.uniform(.8,1.2):(lambda u:dict(x=v*cos(a)*(1-math.exp(-1.7*u))/1.7,y=v*sin(a)*(1-math.exp(-1.7*u))/1.7+260*u*u+40*sin(5*u+z0*9),turn=sp*(1-math.exp(-u))+30*sin(4*u),s=min(1,.15+u*5)*z0,show=t>=q))(max(0,t-q))
            leaf(s,r.choice(LV),bell[0]+r.uniform(-120,120),bell[1],250,g,z=3 if i%2 else 7)
        if j in(3,5):
            for i in range(3):
                g=lambda t,q=q,i=i:(lambda u:dict(x=-250*u*(i-.4)+90*sin(3*u+i),y=-420*u-60*sin(6*u+i),turn=18*sin(4*u+i),s=min(1,.1+4*u),show=t>=q))(max(0,t-q))
                s.put('butterfly',bell[0],bell[1],260,'mid',f=g,parts=dict(wing_left=flap(.25,6,'x',i),wing_right=flap(.25,6,'x',i)),z=8,rate=30)
    s.cam=lambda t:(1440+7*blow(t)*sin(t*70),1080+7*blow(t)*sin(t*83),1+.03*blow(t)+mix(0,.06,t/8.8));s.save()

@shot
def dolphin_leap():
    s=Shot('dolphin-leap',9,.88,(47,104))
    wave=lambda w,a,n:poly(*[(x,a*sin(x/w*2*pi)) for x in range(0,5600,40)],(5600,n),(0,n))
    s.rig('sun',[('s',ell(1000,1000),.97,(0,0),(500,500),0)],z=-48,x=2050,y=1130,depth=.1)
    for i,(y,g,w,a,d) in enumerate(((1130,.72,1100,10,.4),(1330,.62,900,22,.7),(1600,.5,760,34,1),(1890,.38,620,48,1.3))):
        s.rig(f'sea{i}',[('w',wave(w,a,1500),g,(0,0),(0,0),0)],z=(-40,-2,4,9)[i],x=-1300,y=y,depth=d,f=(lambda i:lambda t:dict(x=(160+60*i)*sin(t*(.5+.08*i)+i),y=(6+7*i)*sin(t*1.2+i)))(i))
    k=0
    for (t0,x0,h,sc,z,sea,dx) in ((.5,2700,640,560,3,1640,1500),(1.0,3150,470,430,-4,1380,1250),(2.7,1750,560,560,3,1640,1400),(4.2,2900,980,760,8,1960,2100),(4.55,3350,760,520,3,1640,1700),(6.3,1900,620,560,3,1640,1500),(2.2,3000,520,400,-4,1380,1250),(3.4,900,430,360,-4,1380,1000),(6.0,3200,560,470,-4,1380,1400),(6.75,2600,940,720,8,1960,2000),(5.6,1000,420,340,-4,1380,900)):
        T=1.55+.25*(h>900)
        def f(t,t0=t0,x0=x0,h=h,sea=sea,dx=dx,T=T,sc=sc):
            u=(t-t0)/T;y=sea+sc*.45-4*(h+sc*.4)*u*(1-u) if 0<=u<=1 else sea+700;vy=-4*(h+sc*.4)*(1-2*u);a=math.degrees(math.atan2(-vy,dx))
            return dict(x=x0-dx*clamp(u),y=y,turn=-clamp(-a,-58,58)*-1 if 0 else clamp(a,-58,58)*1,show=0<=u<=1)
        s.put('dolphin',0,0,sc,'mid',f=f,parts=dict(tail=(lambda t0:lambda t:18*sin((t-t0)*7))(t0),rear=(lambda t0:lambda t:9*sin((t-t0)*7+.6))(t0)),z=z,rate=30)
        for e in(.13,.87):
            te=t0+T*e;xe=x0-dx*e
            for i in range(8):
                k+=1;vx=(i-3.5)*120+((k*37)%11-5)*22;vy=-(520+(k*53)%7*95)*(1 if e>.5 else .7)*sc/560
                s.rig(f'drop{k}',[('d',ell(52-13*(i%3),64-14*(i%3)),.97,(0,0),(17,25),0)],z=z+1,x=xe,y=sea,f=(lambda vx,vy,te:lambda t:dict(x=vx*max(0,t-te),y=vy*max(0,t-te)+1300*max(0,t-te)**2,show=te<=t<te+.8))(vx,vy,te),rate=30)
    s.cam=lambda t:(mix(1500,1360,t/9),mix(1080,1040,ss(3,5,t)),mix(1.06,1,ss(3,4.6,t)));s.save()

@shot
def teapot_boil():
    s=Shot('teapot-boil',8,.86,(90,132));r=random.Random(7)
    s.rig('wall',[('w',rect(4600,2500),.8,(0,0),(0,0),0)]+[(f'v{i}',rect(10,2300),.72,(i*330,0),(0,0),1) for i in range(14)]+[(f'h{i}',rect(4600,10),.72,(0,i*330),(0,0),1) for i in range(7)]+[('stove',rect(4600,900),.2,(0,2180),(0,0),2),('edge',rect(4600,40),.1,(0,2180),(0,0),3)],z=-50,x=-860,y=-380,depth=.8)
    heat=lambda t:ss(.3,4.6,t);off=5.0
    for i in range(9):
        x=1440+(i-4)*95
        s.rig(f'flame{i}',[('f',poly((-46,0),(-34,-90),(0,-190),(30,-95),(46,0)),.93,(0,0),(0,0),0),('g',poly((-20,0),(-12,-50),(0,-100),(14,-45),(20,0)),.6,(0,0),(0,0),1)],z=1,x=x,y=1860,f=(lambda i:lambda t:dict(sy=.45+.6*heat(t)+.35*noise(t,i,.12),sx=1+.2*noise(t,i+30,.15),turn=10*noise(t,i+60,.2)))(i),rate=30)
    s.rig('grate',[('g',rect(1300,46),.05,(0,0),(650,0),0),('l',rect(60,190),.05,(-600,0),(0,0),0),('r',rect(60,190),.05,(540,0),(0,0),0)],z=2,x=1440,y=1690)
    jig=lambda t:heat(t)*(1 if t<off else 0)
    def pot(t):
        j=jig(t);u=max(0,t-off);fly=0
        return dict(turn=5*j*j*sin(t*31)-9*ss(off,off+.3,t)*(1-ss(6.6,6.8,t))+7*spring(t-6.8,2,3),x=14*j*j*sin(t*47),y=-900*sin(pi*lin(off,6.8,t))**.8 if off<t<6.8 else 0,sy=1+.03*j*sin(t*23)-.12*ss(4.6,4.95,t)*(1-ss(4.97,5.05,t))-.12*spring(t-6.8,2,4),sx=1+.05*j*ss(3,4.8,t)+.10*spring(t-6.8,2,4))
    lids=lambda t:dict(turn=4*sin(t*41)*jig(t),move=(0,-(60*abs(sin(t*27))*jig(t)**3+130*max(0,sin(pi*lin(off,6.7,t))))))
    s.put('teapot',1440,1695,1050,f=pot,parts=dict(lid=dict(f=lids,rate=30)),z=4,rate=30)
    sp=(910,1010)
    for i in range(46):
        t0=1.2+i*.115+(0 if i<30 else .1);v=(.35+.65*heat(t0));w=r.uniform(90,170)*(1+.6*heat(t0));a=r.uniform(-.25,.25)
        s.rig(f'steam{i}',[('p',ell(w,w*.9),(.97,.92)[i%2],(0,0),(w/2,w*.45),0)],z=6,x=sp[0],y=sp[1],f=(lambda t0,v,a:lambda t:(lambda u,q:dict(x=q['x']-900*v*u*math.exp(-.5*u)*(1+a),y=q['y']-500*u*(1+a)-60*sin(3*u+a*9),s=max(.01,min(1.9,.25+1.5*u)*(1-ss(1.1,1.7,u))),show=t0<=t<t0+1.7))(max(0,t-t0),pot(t0)))(t0,v,a))
    s.cam=lambda t:(1440+8*jig(t)**4*sin(t*61),mix(1150,1100,ss(0,4,t))-260*ss(off,5.5,t)+260*ss(6.1,6.9,t),mix(1,1.16,ss(.5,4.8,t))-.16*ss(off,5.3,t));s.save()

@shot
def ant_haul():
    s=Shot('ant-haul',9,.8,(3,112));r=random.Random(11)
    c=[]
    for i in range(16):
        for j in range(14):
            if (i+j)%2:c.append((f'q{i}_{j}',rect(430,430),.62,(i*430,j*430),(0,0),1))
            elif i%2:c.append((f'q{i}_{j}',rect(430,430),.42,(i*430,j*430),(0,0),1))
    s.rig('cloth',[('base',rect(6900,6100),.9,(0,0),(0,0),0)]+c,z=-50,x=-1900,y=-1900)
    s.put('photo-cotton-open',2300,300,700,'mid',f=lambda t:dict(turn=20),z=-10);s.put('sugar-maple',330,1850,760,'mid',f=lambda t:dict(turn=-30),z=-10)
    stall=lambda t:ss(3.4,3.6,t)*(1-ss(4.8,5.0,t))
    def D(t):
        return 330*(t-ss(3.4,4.9,t)*1.4) if t<4.9 else 330*(4.9-1.4)+430*(t-4.9)
    P=lambda t:(-150+D(t)*.93,1500-D(t)*.36+40*sin(t*1.1))
    leaf(s,'leaves-birch/props/b1',0,0,1250,lambda t:dict(x=P(t)[0],y=P(t)[1],turn=-20+4*sin(t*9)*(1-stall(t))+9*sin(t*17)*stall(t)),z=5)
    legs=lambda t:0
    A=[(-430,330),(-120,430),(230,330),(480,90),(-520,-60),(-250,-380),(150,-400)]
    for i,(x,y) in enumerate(A):
        s.put('ant',0,0,430,'mid',f=(lambda x,y,i:lambda t:dict(x=P(t)[0]+x+9*sin(t*19+i),y=P(t)[1]+y+9*sin(t*23+2*i),turn=69+7*sin(t*21+i)+(25*sin(t*15+i))*stall(t)))(x,y,i),parts=dict(head=(lambda i:lambda t:7*sin(t*13+i))(i)),z=3,rate=30)
    def late(t):
        u=lin(2.3,5.0,t);x=mix(-900,P(4.9)[0]-880,u);y=mix(2100,P(4.9)[1]+330,u)
        if t>4.9:x+=P(t)[0]-P(4.9)[0];y+=P(t)[1]-P(4.9)[1]
        return dict(x=x+12*sin(t*20),y=y+12*sin(t*25),turn=65+12*sin(t*22))
    s.put('ant',0,0,430,'mid',f=late,parts=dict(head=lambda t:7*sin(t*13)),z=6,rate=30)
    s.cam=lambda t:(clamp(P(t)[0]+260,900,2500),clamp(P(t)[1]-120,500,1500),mix(1.25,.88,ss(.5,5,t)));s.save()

@shot
def hammock_nap():
    s=Shot('hammock-nap',9,.9,(19,60));s.bg('ga-woods',depth=.3,scale=1.15)
    s.rig('rope',[('l',poly((0,0),(14,0),(14,1200),(0,1200)),.2,(0,0),(7,0),0)],z=-6,x=-400,y=0)
    m=mask('hammock-reader');sw=lambda t:5.5*sin(2*pi*t/3.2)
    s.put('hammock-reader',1440,-250+1950,1500,(.5,-.9),f=lambda t:dict(y=-1500*1.9+(0),turn=sw(t)),parts=dict(head=lambda t:5*sin(2*pi*t/3.2-1)),z=2)
    for i,(a,x) in enumerate(((3.6,1500),(1.0,400),(5.5,2500),(2.4,2200),(6.2,900))):
        q=lambda t,a=a,x=x,i=i:(lambda u:dict(x=x+190*sin(u*2.1+i)*(1-ss(3,4,u)),y=-200+560*u,turn=50*sin(u*2.1+i+1)+40*u,show=u<4.2))(max(0,t-a))
        leaf(s,LV[(i*3)%14],0,0,230,q,z=6)
    s.cam=lambda t:(1440,1080,mix(1,1.15,ss(0,8,t)));s.save()

@shot
def caterpillar_munch():
    s=Shot('caterpillar-munch',9,.84,(70,92));r=random.Random(8);bgc=.8
    s.rig('back',[('b',rect(4600,3600),bgc,(0,0),(0,0),0)],z=-60,x=-860,y=-720,depth=0)
    sway_=lambda t:1.2*sin(t*1.3)
    s.rig('leafs',[('stem',poly((3300,300),(2400,640),(2410,670),(3300,350)),.3,(0,0),(0,0),0),('blade',poly(*[(1240-1180*cos(a),640-(600 if a<pi else 540)*abs(sin(a))**.85*(1 if a<pi else -1)*(1-.25*cos(a))) for a in [2*pi*q/60 for q in range(60)]]),.42,(0,0),(0,0),1),('rib',poly((2420,645),(1500,590),(60,755),(1500,612),(2420,662)),.68,(0,0),(0,0),2)]+[(f'vein{i}',poly((600+i*330,(690-22*i)),(500+i*300,(330-70*i) if i<4 else 160),(612+i*330,(690-22*i))),.62,(0,0),(0,0),2) for i in range(5)]+[(f'vein_{i}',poly((600+i*330,(700-22*i)),(560+i*310,(980+20*i)),(612+i*330,(700-22*i))),.62,(0,0),(0,0),2) for i in range(5)],z=0,x=260,y=900,f=lambda t:dict(turn=sway_(t)*.4))
    bites=[]
    for k in range(17):
        t0=1.2+k*.42;row=k//6;j=(k%6) if row%2==0 else 5-(k%6)
        bites.append((t0,330+row*235+r.uniform(-15,15),1290+j*118+row*0+(-110*row if 0 else 0)+r.uniform(-10,10)))
    bites=[(t,x+(0 if 1 else 0),y+ (260-(x-260)*.33 if 0 else 0)) for t,x,y in bites]
    for k,(t0,x,y) in enumerate(bites):s.rig(f'bite{k}',[('b',ell(330,250),bgc,(0,0),(165,125),0)],z=1,x=x,y=y,f=(lambda t0:lambda t:dict(show=t>=t0,s=min(1,.6+4*max(0,t-t0))))(t0))
    def head(t):
        q=[(0,760,1210)]+[(t0-.06,x+90,y) for t0,x,y in bites]+[(9,bites[-1][1]+90,bites[-1][2])];return path(q,t)
    def f(t):
        x,y=head(t);n=sum(math.exp(-14*(t-b0))*sin(30*(t-b0)) for b0,_,_ in bites if t>=b0)
        return dict(x=x,y=y,sx=1+.05*sin(t*5)-.05*n,sy=1-.04*sin(t*5)+.05*n,turn=4*sin(t*2.2)+3*n)
    s.put('caterpillar',0,0,560,(.985,.5),flip=True,f=f,parts=dict(head=lambda t:7*sin(t*15),tail=lambda t:7*sin(t*3)),z=4)
    s.cam=lambda t:(mix(1440,1330,ss(0,3,t)),mix(1080,1450,ss(0,3,t)),mix(1,1.2,ss(0,3,t))-.2*ss(7.4,8.8,t));s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

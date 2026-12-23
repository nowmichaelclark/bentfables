from a import *
W.clear()
@shot
def skeleton_dance():
    s=Shot('skeleton-dance',9.2,.2,(77,118));b=60/118;night(s,.12)
    s.put('moon',1440,900,1700,'mid',z=-45,depth=.1)
    s.rig('hill',[('h',poly((0,260),(1200,60),(2300,0),(3400,70),(4600,280),(4600,1600),(0,1600)),.05,(0,0),(0,0),0),('g1',poly((620,150),(620,-60),(680,-120),(760,-120),(820,-60),(820,150)),.05,(0,0),(0,0),0),('g2',rect(40,330),.05,(3700,-150),(0,0),0),('g3',rect(200,40),.05,(3620,-60),(0,0),0)],z=-20,x=-860,y=1760)
    S=lambda t,k=1,p=0:sin(pi*t/b*k+p)
    def dancer(x,h,p,z,flip):
        jump=lambda t:max(0,sin(pi*(t-6*b*2)/b))*(1 if 12*b<=t<17*b else 0)
        s.put('skeleton',x,1990,h,f=lambda t:dict(turn=5*S(t,1,p),x=40*S(t,.5,p),y=-26*abs(S(t,1,p))-190*jump(t),sy=1-.05*abs(S(t,1,p+pi/2))),z=z,flip=flip,parts=dict(head=lambda t:12*S(t,1,p+.6),arm_l=lambda t:mix(35*S(t,1,p),125+18*S(t,2,p),ss(12*b,12.5*b,t)*(1-ss(17*b,17.5*b,t))),arm_r=lambda t:mix(-35*S(t,1,p),-130-18*S(t,2,p),ss(12*b,12.5*b,t)*(1-ss(17*b,17.5*b,t))),fore_l=lambda t:45*S(t,1,p+.7),fore_r=lambda t:45*S(t,1,p+.7),leg_l=lambda t:14*max(0,S(t,1,p)),leg_r=lambda t:-14*max(0,-S(t,1,p)),shin_l=lambda t:-22*max(0,S(t,1,p)),shin_r=lambda t:22*max(0,-S(t,1,p))))
    dancer(1440,1450,0,3,False);dancer(560,1050,1.2,1,False);dancer(2330,1050,1.2,1,True)
    s.cam=lambda t:(1440,1080,mix(1.15,1,ss(0,2.5,t))+.012*abs(S(t)));s.save()

@shot
def glider_night():
    s=Shot('glider-night',7,.2,(52,96));night(s,.16)
    s.put('moon',1900,620,620,'mid',z=-45,depth=.05);r=random.Random(3)
    def tree(x,w,g,d,z,i):s.rig(f'tree{i}',[('t',poly((-w*.5,-900),(w*.5,-900),(w*.55,1500),(w*.8,3000),(-w*.8,3000),(-w*.6,1500)),g,(0,0),(0,0),0),('b',poly((0,300),(w*2.6,-260),(w*2.7,-215),(0,420)),g,(0,0),(0,0),0)],z=z,x=x,y=0,depth=d)
    for i in range(16):tree(-600+i*430+r.uniform(-90,90),r.uniform(90,150),.115,.45,-30,i)
    for i in range(5):tree(-900+i*1650,r.uniform(150,210),.075,.8,-20,20+i)
    p=lambda t:path([(0,500,520),(1.3,500,520)],t) if t<1.3 else (500+4300*lin(1.3,5.1,t)-300*sin(pi*lin(1.3,5.1,t))*.4,520+1050*ss(1.1,5,t)*lin(1.3,5.1,t)**.8-260*sin(pi*lin(3.9,5.1,t)))
    air=lambda t:ss(1.3,1.5,t)*(1-ss(4.95,5.15,t))
    tree(330,380,.03,1,-5,40);tree(4990,420,.03,1,-5,41)
    s.put('flying-squirrel',0,0,620,'mid',f=lambda t:dict(x=p(t)[0],y=p(t)[1],turn=-60*(1-ss(1.3,1.6,t))+(12+7*sin(t*3))*air(t)-75*ss(4.6,5.1,t)+6*spring(t-5.12,2.5,3),sy=(1-.12*ss(.8,1.2,t)*(1-ss(1.28,1.35,t)))*(1+.05*sin(t*9)*air(t)),sx=1-.15*max(0,spring(t-5.12,2,4))),parts=dict(tail=lambda t:14*sin(t*5),tail_tip=lambda t:24*sin(t*5-1),front_leg=lambda t:-15*air(t),hind_leg=lambda t:12*air(t),front_leg_far=lambda t:12*air(t),hind_leg_far=lambda t:-12*air(t),head=lambda t:5*sin(t*2)),z=5,flip=True)
    tree(2500,300,.0,1.7,20,50)
    s.cam=lambda t:(clamp(sum(p(t+q)[0] for q in(-.4,-.2,0,.2,.4))/5+380,1300,4100),mix(960,1200,ss(1.3,5,t)),mix(1.12,.95,ss(1.2,2.2,t))+.15*ss(4.8,6,t));s.save()

@shot
def grebe_lake():
    s=Shot('grebe-lake',10,.8,(15,64));s.bg('ga-lake',depth=.25,scale=1.15)
    wave=lambda w,a,n:poly(*[(x,a*sin(x/w*2*pi)) for x in range(0,4800,40)],(4800,n),(0,n))
    s.rig('water1',[('w',wave(900,8,500),.7,(0,0),(0,0),0)],z=-5,x=-960,y=1330,f=lambda t:dict(x=60*sin(t*.5),y=5*sin(t*1.1)))
    s.rig('water2',[('w',wave(700,14,700),.6,(0,0),(0,0),0)],z=3,x=-960,y=1560,f=lambda t:dict(x=-90*sin(t*.45),y=8*sin(t*1.3)))
    s.rig('water3',[('w',wave(560,20,900),.46,(0,0),(0,0),0)],z=8,x=-960,y=1860,f=lambda t:dict(x=130*sin(t*.4),y=11*sin(t*1.4)))
    s.put('dory-boat',2350,1300,170,'mid',f=lambda t:dict(x=-32*t,y=9*sin(t*1.3),turn=1.6*sin(t*1.2)),parts=dict(head=lambda t:5*sin(t*.9)),z=-3)
    dv=lambda t:ss(3.0,3.7,t)
    s.put('grebe',820,1545,820,(.45,.72),f=lambda t:dict(x=34*t,y=9*sin(t*1.6)+60+(-70*sin(pi*lin(2.8,3.3,t)))+1400*ss(3.15,3.9,t),turn=22*0+2*sin(t*1.5)+95*dv(t),show=t<4.1),parts=dict(head=lambda t:6*sin(t*1.2)),z=2,flip=True)
    up=lambda t:ss(6.6,6.95,t);wob=lambda t:spring(t-6.8,1.4,2)
    s.put('grebe',2150,1545,820,(.45,.72),f=lambda t:dict(x=-14*(t-6.6),y=60+1400*(1-up(t))-90*max(0,wob(t)),turn=3*wob(t)*-3+2*sin(t*1.5),show=t>6.3),parts=dict(head=lambda t:6*sin(t*7)*ss(7.3,7.5,t)*(1-ss(8.6,9,t))),z=2)
    for j,(x,t0) in enumerate(((1190,3.45),(2060,6.7))):
        for i in range(7):
            vx=(i-3)*150;vy=-1050+90*abs(i-3)
            s.rig(f'drop{j}{i}',[('d',ell(34-3*abs(i-3),50-4*abs(i-3)),.95,(0,0),(17,25),0)],z=9,x=x,y=1620,f=(lambda vx,vy,t0:lambda t:dict(x=vx*max(0,t-t0),y=vy*max(0,t-t0)+1500*max(0,t-t0)**2,show=t0<=t<t0+.75,turn=vx*.1))(vx,vy,t0),rate=30)
    s.cam=lambda t:(mix(1300,1560,ss(3.8,6.6,t)),1080+90*ss(0,4,t),mix(1,1.14,ss(0,3,t)));s.save()

@shot
def pig_trampoline():
    s=Shot('pig-trampoline',9,.88,(29,120))
    s.rig('field',[('f',poly((0,120),(1300,0),(3000,90),(4800,10),(4800,1500),(0,1500)),.72,(0,0),(0,0),0)],z=-40,x=-960,y=1480,depth=.7)
    s.put('silo',2560,1610,760,z=-35,depth=.6);s.put('barn',520,1640,700,z=-35,depth=.6)
    T=[.9,.95,1.1,1.45,1.9,1.35];hs=[260,300,480,860,1900,900];st=[0]
    for q in T:st.append(st[-1]+q)
    def ph(t):
        for i in range(len(T)):
            if t<st[i+1]:return i,(t-st[i])/T[i]
        return None
    def h(t):
        q=ph(t)
        if q is None:u=t-st[-1];return -45*spring(u,1.6,2.4)*2
        i,u=q;c=.1
        if u<c:return -95*(1+i*.14)*(1-(u/c)) 
        if u>1-c:return -95*(1+(i+1)*.14)*((u-1+c)/c)
        v=(u-c)/(1-2*c);return 4*hs[i]*v*(1-v)
    dip=lambda t:max(0,-h(t))
    s.put('trampoline',1440,2060,560,z=0,f=lambda t:dict(sy=1-.0007*dip(t)))
    base=1720
    def pig(t):
        q=ph(t);tr=0
        if q and q[0]==4:tr=-360*ss(.12,.88,q[1])
        elif q:tr=9*sin(2*pi*q[1])*(1 if q[0]%2 else -1)
        k=dip(t)/130;return dict(y=-h(t)-300+(300 if 0 else 0),turn=tr,sy=1-.2*k+.06*clamp(h(t)/400),sx=1+.14*k-.04*clamp(h(t)/400))
    wig=lambda t:sin(t*11)*clamp(h(t)/200)
    s.put('pig',1440,base,620,'mid',f=pig,parts={p:(lambda i:lambda t:12*sin(t*11+i*1.4)*clamp(h(t)/200))(i) for i,p in enumerate(PIG)},z=5,rate=30)
    look=lambda t:clamp(h(t)/500,0,1)
    s.put('hen',330,2110,520,f=lambda t:dict(turn=-9*look(t),sy=1+.04*look(t)),z=8);s.put('rooster-tall',2560,2120,640,f=lambda t:dict(turn=9*look(t),sy=1+.04*look(t)),z=8)
    cy=lambda t:1080-.36*clamp(h(t-.08)-500,0,1500)
    s.cam=lambda t:(1440,cy(t),1-.12*clamp((h(t-.1)-300)/900));s.save()

@shot
def rain_umbrella():
    s=Shot('rain-umbrella',8,.7,(44,72));r=random.Random(5);s.bg('ga-oaks',depth=.3,scale=1.15)
    gust=lambda t:.35*sin(t*.9)+ss(3,3.5,t)*(1-ss(5,5.8,t))
    s.put('umbrella-lady',1440,2420,1950,f=lambda t:dict(turn=-3.2*gust(t)+1*sin(t*2.1),x=-25*gust(t)+8*sin(t*6)*ss(3,3.4,t)*(1-ss(5,5.5,t)),sy=1+.008*sin(t*2)),parts=dict(head=lambda t:3*sin(t*1.1)),z=5)
    for i in range(130):
        x=r.uniform(-900,3900);per=r.uniform(.55,.85);o=r.random();near=i%3==0;L=230 if near else 140
        def f(t,x=x,per=per,o=o):
            u=(t/per+o);k=math.floor(u);u-=k;w=.12+.32*max(0,gust((k-o)*per));X=(x+k*733)%4600-900;return dict(x=X-w*2700*u,y=-300+2700*u,turn=math.degrees(math.atan(w)))
        s.rig(f'rain{i}',[('r',rect(11 if near else 6,L),.97 if i%2 else .3,(0,0),(2,0),0)],z=-2 if near else -3,depth=1,f=f,rate=15)
    for i in range(3):leaf(s,LV[i*4],0,0,190,f=(lambda i:lambda t:dict(x=path([(0,3300,0),(2.9+i*.35,3300,0),(4.6+i*.4,-500,0)],t,False)[0],y=700+i*430+130*sin(t*5+i),turn=t*300+i*90))(i),z=10)
    s.cam=lambda t:(mix(1440,1400,ss(0,8,t)),mix(1130,1040,ss(0,8,t)),mix(1.0,1.16,ss(0,8,t)));s.save()

@shot
def biplane_loop():
    s=Shot('biplane-loop',8,.9,(88,126));s.bg('ga-mountains',depth=.12,scale=1.25);r=random.Random(1)
    for i in range(7):
        d=(.35,.6,1.5)[i%3];s.put('cloud',-300+i*620,(560,980,1900)[i%3]+r.uniform(-160,160),(330,480,900)[i%3],'mid',f=(lambda d:lambda t:dict(x=1500-520*t*d))(d),z=(-20,-10,12)[i%3],depth=d*.4)
    A,B_,Rr=2.6,5.0,560
    def P(t):
        if t<A:return (mix(-500,1500,t/A),1420+30*sin(t*3),0)
        if t<B_:a=2*pi*(lambda u:u-.10*sin(2*pi*u))(( t-A)/(B_-A));return(1500+Rr*sin(a),1420-Rr+Rr*cos(a)+30*sin(A*3),-math.degrees(a))
        u=(t-B_);return(1500+770*u,1420+30*sin(t*3)*0+30*sin(A*3)-90*u*u*.8,-7*ss(0,.8,u))
    s.put('bi-plane',0,0,430,'mid',f=lambda t:dict(x=P(t)[0],y=P(t)[1]+4*sin(t*40),turn=P(t)[2]+1.5*sin(t*4)),z=2,rate=30,flip=True)
    n=0
    for k in range(60):
        t0=A-.9+k*(B_-A+1.5)/60;x,y,a=P(t0);q=math.radians(a);x-=290*cos(q);y-=290*sin(q);w=80+18*(k%4)
        s.rig(f'puff{k}',[('p',ell(w,w),.98 if k%2 else .9,(0,0),(w/2,w/2),0)],z=1,x=x,y=y,f=(lambda t0:lambda t:dict(s=max(.001,min(1,(t-t0)*4)*(1+.35*(t-t0))*(1-ss(1.9,2.7,t-t0))),x=-40*max(0,t-t0),show=t0<=t<t0+2.7))(t0))
    s.cam=lambda t:(mix(1300,1520,ss(0,3,t)),mix(1200,1000,ss(1.5,3.4,t)),mix(1.18,.98,ss(1.4,3.2,t)));s.save()

@shot
def woodpecker_peck():
    s=Shot('woodpecker-peck',8,.86,(61,100));r=random.Random(6)
    s.rig('far',[(f't{i}',rect(130+30*(i%3),3600),.77,(i*480,0),(0,0),0) for i in range(11)],z=-40,x=-900,y=-600,depth=.35)
    s.rig('trunk',[('t',poly((0,-700),(820,-700),(860,900),(840,3100),(-20,3100),(30,1200)),.3,(0,0),(0,0),0)]+[(f'k{i}',poly((0,0),(14,-10),(26,170+40*(i%4)),(10,330)),.17,(70+(i*131)%700,-600+i*138),(0,0),1) for i in range(26)]+[('hole',ell(230,290),.06,(560,1430),(115,145),2)],z=0,x=1500,y=0)
    P=[(1.0,1.9),(2.7,3.7),(4.4,5.9)]
    def pk(t):
        for a,b in P:
            if a<=t<b:return .5-.5*cos(2*pi*9*(t-a))
        return 0
    act=lambda t:any(a<=t<b for a,b in P)
    s.put('woodpecker',1335,1330,1320,(.35,.6),flip=True,f=lambda t:dict(turn=-6+13*pk(t)-7*ss(6.05,6.2,t)*(1-ss(7.3,7.6,t)),x=30*pk(t)-60*ss(6.05,6.2,t)),parts=dict(head=lambda t:7*pk(t)-7*(1-pk(t))*(1 if act(t) else .3),tail=lambda t:5*sin(t*3)),z=4,rate=30)
    beak=(1500,650);k=0
    for a,b in P:
        n=int((b-a)*9)
        for j in range(n):
            t0=a+(j+.5)/9;vx=-r.uniform(150,700);vy=-r.uniform(100,700);w=r.uniform(30,80);k+=1
            s.rig(f'chip{k}',[('c',poly((0,0),(w,8),(w*.8,26),(6,20)),.93 if k%2 else .5,(0,0),(w/2,13),0)],z=6,x=beak[0],y=beak[1],f=(lambda vx,vy,t0:lambda t:dict(x=vx*max(0,t-t0),y=vy*max(0,t-t0)+1100*max(0,t-t0)**2,turn=700*(t-t0),show=t0<=t<t0+1.6))(vx,vy,t0))
    up=lambda t:ss(6.0,6.15,t)
    s.cam=lambda t:(mix(1440,1480,ss(0,2,t))+(5*sin(t*57) if act(t) else 0),mix(1080,960,ss(0,3,t)),mix(1,1.25,ss(2,4.6,t))-.2*ss(6,6.3,t));s.save()

@shot
def waggle_dance():
    s=Shot('waggle-dance',9,.8,(7,110));r=random.Random(9);w=170;h=w*.866*2
    s.rig('comb',[('back',rect(5200,4200),.45,(0,0),(0,0),0)]+[(f'c{i}_{j}',poly(*[(w*.93*cos(a*pi/3),w*.93*sin(a*pi/3)) for a in range(6)]),(.22,.26,.3,.62)[r.choice((0,0,1,2,1,3))],(i*w*1.5,j*h*1.0+(h/2 if i%2 else 0)),(0,0),1) for i in range(20) for j in range(14)],z=-50,x=-1100,y=-1000)
    per=3.0
    def D(t):
        """Figure eight: a straight waggle run up, then a loop back, left and right in turn."""
        n=int(t/per);u=(t%per)/per;side=1 if n%2 else -1
        if u<.42:v=u/.42;return(0,520-1040*v,0+22*sin(t*2*pi*8),True)
        v=(u-.42)/.58;a=pi*v;return(side*600*sin(a),-520*cos(a)*1,side*(180*ss(0,1,v)) ,False)
    def f(t):
        x,y,a,wg=D(t);n=int(t/per);u=(t%per)/per
        if not wg:v=(u-.42)/.58;side=1 if n%2 else -1;a=side*(90*ss(0,.12,v)+90*lin(.1,.9,v)+180*ss(.88,1,v))
        return dict(x=x+(16*sin(t*2*pi*8) if wg else 0),y=y,turn=a)
    s.put('honeybee',1440,1080,800,'mid',f=f,parts=dict(wing_left=flap(.8,2),wing_right=flap(.8,2),abdomen=dict(f=lambda t:12*sin(t*2*pi*8+1) if D(t)[3] else 0,rate=30)),z=5,rate=30)
    for i in range(7):
        a=2*pi*i/7+.3;R0=1090+r.uniform(-40,120);x,y=1440+R0*1.12*cos(a),1080+R0*.86*sin(a);base=math.degrees(a)-90
        def g(t,x=x,y=y,base=base,i=i):
            q=f(t-.2);d=math.degrees(math.atan2(1080+q['y']-y,1440+q['x']-x))+90;e=(d-base+180)%360-180;return dict(turn=base+clamp(e,-40,40)*.8+3*sin(t*5+i),x=22*noise(t,i,.6),y=22*noise(t,i+20,.6))
        s.put('honeybee',x,y,430,'mid',f=g,parts=dict(abdomen=(lambda i:lambda t:6*sin(t*6+i))(i),head=(lambda i:lambda t:8*sin(t*4+i))(i)),z=3)
    s.cam=lambda t:(1440,1080,mix(1.12,.95,ss(0,5,t)));s.save()

@shot
def snake_strike():
    s=Shot('snake-strike',7.5,.84,(39,90))
    s.rig('ground',[('g',rect(4800,1500),.68,(0,0),(0,0),0),('a',ell(1700,130),.55,(600,520),(0,0),1),('b',ell(600,50),.6,(3000,300),(0,0),1)],z=-40,x=-960,y=1520)
    s.rig('sun',[('s',ell(900,900),.95,(0,0),(450,450),0)],z=-45,x=2300,y=620,depth=.1)
    hit=4.3;q=lambda t:ss(3.4,4.2,t)*(1-ss(hit-.07,hit,t));lunge=lambda t:ss(hit-.07,hit+.05,t)*(1-ss(hit+.18,hit+.75,t))
    buzz=lambda t:(ss(.6,1,t)*(1-ss(hit,hit+.1,t))+ss(6,6.2,t))
    s.put('rattlesnake',1950,1960,1450,(.4,1),f=lambda t:dict(sx=1+.015*sin(t*2)-.05*q(t)+.13*lunge(t),sy=1+.012*sin(t*2)+.05*q(t)-.06*lunge(t),turn=5*q(t)-17*lunge(t),x=-230*lunge(t)+70*q(t)),flip=True,parts=dict(rattle=dict(f=lambda t:10*sin(t*2*pi*13)*buzz(t),rate=30),neck=lambda t:10*q(t)-14*lunge(t)+3*sin(t*1.7),head=lambda t:-8*q(t)+10*lunge(t)+4*sin(t*1.3)),z=3)
    leafx=lambda t:path([(0,900,-200),(1.2,560,300),(2.3,980,720),(3.4,560,1130),(4.3,760,1500)],t)
    m=lambda t:0
    def mouse(t):
        g=spring(t-hit-.02,1.5,1.8);sn=ss(.8,2.6,t);fl=lin(hit-.02,hit+.55,t)
        return dict(x=-900*(1-ss(0,1.4,t))+230*ss(1.9,2.8,t)-2100*fl,y=-650*4*fl*(1-fl)*.6-6*abs(sin(t*9))*(1-ss(1.3,1.4,t)),turn=-300*fl+3*sin(t*8)*(1-fl),sy=1+.03*sin(t*7)-.1*ss(3.5,4,t),show=fl<1)
    s.put('mouse',330,1830,430,'mid',f=mouse,parts=MOUSE,z=5,rate=30)
    s.cam=lambda t:(mix(1440,1380,ss(0,4,t))-90*lunge(t),mix(1080,1180,ss(0,3.8,t)),mix(1,1.12,ss(0,3.9,t))+.05*lunge(t)-.14*ss(4.8,6,t));s.save()
def pn(n):return [p['name'] for p in json.load(open(f'{R}assets/{n}/{n}.rig.json'))['parts'] if 'parent' in p]
PIG=pn('pig');MOUSE={p:(lambda t:9*sin(t*4)) for p in pn('mouse')}
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

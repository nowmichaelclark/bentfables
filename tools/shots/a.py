import sys;from shot import *
W={}
def shot(f):W[f.__name__.replace('_','-')]=f;return f
def flap(lo=.35,per=2,ax='x',ph=0):
    """A wing that beats: it gets short and long again, a new pose in each drawing."""
    def g(t):
        k=round(t*30)+ph;v=[1,lo,.75][k%per] if per<4 else mix(lo,1,.5+.5*cos(2*pi*k/per));return dict(scale=(v,1) if ax=='x' else (1,v))
    return dict(f=g,rate=30)
def night(s,g=.13,z=-60):s.rig('sky',[('sky',rect(4400,3400),g,(0,0),(0,0),0)],z=z,depth=0,x=-760,y=-620)

@shot
def owl_moth():
    s=Shot('owl-moth',9,.2,(12,70));night(s,.14)
    s.put('moon',2150,820,1500,'mid',z=-40,depth=.25)
    s.rig('branch',[('b',poly((-900,40),(300,-20),(1300,30),(2500,-60),(2500,20),(1300,120),(300,95),(-900,190)),.04,(0,0),(0,0),0),('t',poly((1500,40),(1900,-330),(1930,-320),(1590,50)),.04,(0,0),(0,0),0)],z=1,y=1790)
    mx=lambda t:path([(0,2900,500),(1.6,1900,700),(3,2300,1150),(4.4,1500,420),(5.6,700,300),(6.6,300,800),(7.4,820,980),(9,900,930)],t)
    lag=lambda t:clamp((mx(max(0,t-.25))[0]-1000)/900,-1,1)
    snap=lambda t:ss(7.3,7.42,t)
    s.put('great-horned-owl',1010,1840,1350,f=lambda t:dict(turn=2.5*lag(t)+7*ss(5.8,6.8,t)*(1-snap(t)),x=26*lag(t),sy=1+.012*sin(t*2)+.05*spring(t-7.4,2.5,4),sx=1-.04*spring(t-7.4,2.5,4),y=0),parts=dict(head=lambda t:5*lag(t)),z=2)
    s.put('moth',0,0,230,'mid',f=lambda t:dict(x=mx(t)[0]+40*sin(9*t),y=mx(t)[1]+70*sin(13*t)+30*sin(21*t),turn=25*sin(5*t),show=t<7.36),parts=dict(wing=flap(.3,4),wing_far=flap(.3,4)),z=5,rate=30)
    s.cam=lambda t:(mix(1500,1250,ss(0,7,t)),mix(1080,950,ss(0,7,t)),mix(1,1.25,ss(0,7,t))+.05*ss(7.35,7.45,t))
    s.save()

@shot
def turtle_above():
    s=Shot('turtle-above',9,.78,(33,72))
    r=random.Random(4)
    s.rig('sand',[('sand',rect(9000,8000),.74,(0,0),(0,0),0)]+[(f'r{i}',poly(*[(x,18*sin(x/160+i)+(9 if x%2 else 0)) for x in range(0,3400,80)],*[(x,18*sin(x/160+i)+26) for x in range(3360,-1,-80)]),.69,(r.uniform(0,5500),300+i*330),(0,0),1) for i in range(22)],z=-50,x=-3000,y=-3200)
    for i in range(16):s.put(r.choice(['starfish','whelk','starfish']),r.uniform(-1800,3600),r.uniform(-1700,2600),r.uniform(90,190),'mid',f=(lambda a:lambda t:dict(turn=a))(r.uniform(0,360)),z=-40)
    T=lambda t:1.7;stroke=lambda t:(t%1.8)/1.8
    pw=lambda t:ss(0,.35,stroke(t))-ss(.35,1,stroke(t))
    def dist(t):n=int(t/1.8);u=stroke(t);return 430*(n+ .5*u+.5*ss(.05,.7,u))
    pos=lambda t:(2500-dist(t)*.86,1900-dist(t)*.62)
    s.rig('shadow',[('s',ell(620,470),.6,(0,0),(310,235),0)],z=-10,f=lambda t:dict(x=pos(t)[0]+190,y=pos(t)[1]+330,turn=35))
    s.put('sea-turtle',0,0,880,'mid',f=lambda t:dict(x=pos(t)[0],y=pos(t)[1],turn=4*sin(t*1.2)),parts=dict(flipper_left=lambda t:-10+22*pw(t),flipper_right=lambda t:20-26*pw(t),back_flipper=lambda t:8*sin(t*1.7),back_flipper_low=lambda t:8*sin(t*1.7+1),head=lambda t:6*sin(t*1.1)),z=2)
    for i,(x,y,h,t0) in enumerate(((-500,-900,560,1.5),(100,-1300,430,2.2))):
        s.put('spotted-ray',x,y,h,'mid',f=(lambda t0:lambda t:dict(x=560*(t-t0),y=330*(t-t0)+60*sin(t*1.5),turn=120+8*sin(t*1.5),sx=1-.12*max(0,sin(t*4+t0))))(t0),z=-5+i)
    for i in range(5):
        s.rig(f'light{i}',[('l',ell(1500,520),.81,(0,0),(750,260),0)],z=-45,x=-300+i*800,y=-500+(i*1100)%2700,f=(lambda i:lambda t:dict(sx=1+.3*sin(t*.8+i),sy=1+.4*sin(t*1.1+2*i),turn=-25+8*sin(t*.5+i)))(i))
    s.cam=lambda t:(pos(t)[0]*.8+mix(50,250,t/9),pos(t)[1]*.8+mix(-50,200,t/9),mix(1.15,.8,ss(2,8,t)))
    s.save()

@shot
def spider_hound():
    s=Shot('spider-hound',8,.88,(9,84))
    s.rig('wall',[('w',rect(4600,2900),.8,(0,0),(0,0),0)]+[(f'l{i}',rect(4600,8),.7,(0,i*230),(0,0),1) for i in range(12)]+[('floor',rect(4600,900),.62,(0,1960),(0,0),2)],z=-50,x=-860,y=-150,depth=.8)
    y=lambda t:path([(0,-350),(1.5,560),(2.1,610),(3.2,610),(4.4,930),(5.2,930),(5.45,-500),(8,-600)],t)[0]+18*spring(t-1.6,2.5,2.5)*3
    sw=lambda t:5*sin(t*2.4)*math.exp(-.12*t)
    s.rig('thread',[('t',rect(7,3000),.25,(0,0),(3,3000),0)],z=4,x=2330,f=lambda t:dict(x=y(t)*-math.sin(math.radians(sw(t))),y=y(t)-190,turn=sw(t)))
    s.put('spider',2330,0,470,'top',f=lambda t:dict(x=y(t)*-math.sin(math.radians(sw(t))),y=y(t)-200,turn=sw(t)+4*sin(5*t),sy=1),parts={p:(lambda i:lambda t:8*sin(t*(9 if 3<t<5.2 else 4)+i*1.6))(i) for i,p in enumerate(('front_left','front_right','back_left','back_right'))},z=5)
    sniff=lambda t:ss(3.2,4.3,t)-ss(5.3,5.5,t);j=lambda t:spring(t-5.42,2,3)
    s.put('basset-hound',820,2300,2300,(.65,1),f=lambda t:dict(x=90*sniff(t)-150*max(0,j(t)),y=0,turn=2.5*sniff(t)-3*j(t),sy=1+.01*sin(2.2*t)+.05*j(t)),parts=dict(tail=lambda t:15*sin(t*9)*ss(2.2,3,t)*(1-ss(5.2,5.5,t))+12*sin(t*13)*ss(6.2,6.6,t),head=lambda t:clamp(-6*(1-ss(.4,1.6,t))+7*ss(3.3,4.4,t)*(1-ss(5.3,5.5,t))-7*ss(5.35,5.5,t)*(1-ss(7,7.6,t)),-7,7)),z=1)
    s.cam=lambda t:(mix(1480,1700,ss(1,4.5,t)),mix(1080,1000,ss(1,4.5,t)),mix(1,1.22,ss(1,4.6,t))-.2*ss(5.35,5.6,t))
    s.save()

@shot
def fall_wreath():
    s=Shot('fall-wreath',10,.86,(5,96));r=random.Random(8);b=60/96
    s.rig('table',[('t',rect(4600,3600),.3,(0,0),(0,0),0)]+[(f'l{i}',rect(4600,10),.2,(0,150+i*430),(0,0),1) for i in range(9)],z=-50,x=-860,y=-720)
    N=30;its=['acorn','pine-cone','hickory-nuts','persimmon-branch','pecan','photo-cotton-boll','sugar-maple','holly','apple','walnut']
    spin=lambda t:14*ss(6.2,9,t)
    blow=lambda t:max(0,t-8.7)
    C=(1440,1080)
    for ring,(n,rad,sz,t0,dt) in enumerate(((26,790,560,.3,b/6),(10,770,350,.3+26*b/6,b/4))):
        for i in range(n):
            a=2*pi*i/n+(.2 if ring else 0);ti=t0+i*dt;a0=a+r.uniform(-.5,.5);tr=r.uniform(-200,200);res=r.uniform(-25,25);sp=r.uniform(.8,1.3)
            def f(t,a=a,ti=ti,a0=a0,tr=tr,res=res,rad=rad,sp=sp):
                u=1-(1-lin(ti-.45,ti,t))**3;A=a+math.radians(spin(t));rr=mix(2300,rad,u)+(9 if u==1 else 0)*spring(t-ti,3,6)+22*sin(2*pi*t/(2*b))*ss(6.2,6.6,t)*(1-ss(8.6,8.7,t));q=blow(t)
                return dict(x=rr*cos(mix(a0,A,u))+3200*sp*q*q+200*q,y=rr*.93*sin(mix(a0,A,u))-900*sp*q*q+90*sin(q*9+a),turn=math.degrees(a)+90+res+tr*(1-u)+spin(t)+500*sp*q*q,s=1+.18*max(0,spring(t-ti,3,7)))
            if ring==0:leaf(s,r.choice(LV),C[0],C[1],sz+r.uniform(-40,60),f,z=i%5)
            else:
                it=its[i];m=mask(it);h=sz*min(1,(m[3]-m[1])/(m[2]-m[0]));s.put(it,C[0],C[1],h*r.uniform(.9,1.1),'mid',f=f,z=10+i)
    ti=6.1
    s.put('photo-cotton-open',C[0],C[1],720,'mid',f=lambda t:dict(s=max(.001,ss(5.5,5.9,t)+.12*spring(t-5.85,2.6,4)),turn=-90*(1-ss(5.5,6,t))-spin(t)+900*blow(t)**2*.4,x=2800*blow(t)**2,y=-500*blow(t)**2,show=t>5.5),z=20)
    s.cam=lambda t:(1440,1080,mix(.92,1.08,ss(0,8.5,t)))
    s.save()

@shot
def porch_jam():
    s=Shot('porch-jam',10.4,.9,(35,92));b=60/92;s.bg('ga-cabin',depth=.3,scale=1.2)
    beat=lambda t,p=0:abs(sin(pi*(t/b+p)))
    def man(rig,x,h,foot,lean,ph,parts,z,flip=False,**k):
        s.put(rig,x,foot,h,f=lambda t:dict(turn=lean*sin(pi*t/b+ph),sy=1+.018*beat(t,ph),y=-14*beat(t,ph)),parts=parts,z=z,flip=flip)
    man('accordion-player',560,1330,2300,2.5,1.2,dict(head=lambda t:9*sin(pi*t/b+.8)),1)
    man('banjo-player',2230,1400,2330,1.8,0,dict(head=lambda t:5*sin(pi*t/b),hand=dict(f=lambda t:7*(1 if int(t/b*4)%2 else -1),rate=30)),3)
    man('fiddler',1420,1080,2290,2.6,2.2,dict(head=lambda t:5*sin(2*pi*t/b/2+1)),2)
    B=b*4
    s.cut([(0,lambda t:(1440,1080,mix(1,1.05,t/B/1.5))),(1.5*B,lambda t:(2130+30*sin(t),1560,1.95)),(2.25*B,lambda t:(mix(760,1300,ss(2.25*B,2.9*B,t)),1500,1.8)),(3*B,lambda t:(1440,1080,mix(1.12,1,ss(3*B,s.L,t))))])
    s.save()

@shot
def jack_night():
    s=Shot('jack-night',9,.2,(66,104));b=60/104;night(s,.1)
    s.put('moon',560,520,520,'mid',z=-45,depth=.1)
    s.rig('hill',[('h',poly((0,300),(700,120),(1500,40),(2400,130),(3400,20),(4500,200),(4500,1600),(0,1600)),.05,(0,0),(0,0),0)],z=-40,x=-800,y=1250,depth=.6)
    s.rig('ground',[('g',rect(4600,1200),.17,(0,0),(0,0),0)],z=-30,x=-860,y=1700)
    J=[('photo-jack-yell',560,2000,820,0),('photo-jack-smile',1450,2060,980,1),('photo-jack-o-lantern',2330,2000,760,2)]
    for i,(n,x,y,h,o) in enumerate(J):
        fl=(lambda i:lambda t:dict(s=1+.10*noise(t,i+3,.13)+.05*noise(t,i+9,.3),x=8*noise(t,i,.2)))(i)
        s.rig(f'glow{i}',[('a',ell(h*1.9,h*1.35),.2,(0,0),(h*.95,h*.67),0),('b',ell(h*1.45,h*1.02),.3,(0,0),(h*.72,h*.51),1)],z=-20,x=x,y=y-h*.45,f=fl)
        def hop(t,o=o,x=x):
            q=t/b-o;m=q%6
            if t>s.L-1.2 or q<0:return {}
            if m<1:u=m;up=4*u*(1-u);return dict(y=-330*up,turn=(16*sin(2*pi*u))*(1 if o%2 else -1),sy=1+.1*up,sx=1-.06*up)
            e=(m-1)*b;return dict(sy=1-.16*math.exp(-7*e)*cos(18*e),sx=1+.12*math.exp(-7*e)*cos(18*e))
        def f(t,hop=hop,o=o):
            g=dict(hop(t))
            if 6*b<t<9:g['turn']=g.get('turn',0)+5*sin(pi*t/b)
            return g
        s.put(n,x,y,h,f=f,z=i)
    fy=lambda t:path([(0,3300,300),(4.6,3300,300),(6.6,1530,1180-95),(9,1530,1085)],t)
    s.cam=lambda t:(mix(1440,1450,ss(4,8,t)),mix(1080,1220,ss(0,8,t)),mix(1,1.18,ss(1,8,t)))
    s.save()

@shot
def creek_catfish():
    s=Shot('creek-catfish',10,.5,(41,66));r=random.Random(2)
    s.rig('water',[(f'w{i}',rect(5200,700),.80-.075*i,(0,i*560),(0,0),i) for i in range(7)],z=-60,x=-1100,y=-650,depth=.2)
    for i in range(4):s.rig(f'ray{i}',[('r',poly((0,0),(260+60*i,0),(-300,3400),(-900,3400)),.83-.05*i*0,(0,0),(0,0),0)],z=-58,x=500+i*760,y=-500,depth=.3,f=(lambda i:lambda t:dict(turn=4*sin(t*.5+i),sx=1+.25*sin(t*.8+i*2)))(i)) if i in(0,2) else None
    s.rig('bed',[('b',poly((0,200),(900,90),(2000,170),(3200,40),(4300,150),(5200,60),(5200,1500),(0,1500)),.2,(0,0),(0,0),0)],z=-2,x=-1100,y=1780)
    for i,x in enumerate((150,520,2500,2780,1900)):s.put('sedges',x,2130,(1150,800,1250,900,700)[i],f=(lambda i:lambda t:dict(turn=5*sin(t*1.1+i),sx=1+.1*sin(t*.9+i)))(i),z=3 if i in(0,3) else -3,depth=1.2 if i in(0,3) else 1)
    cx=lambda t:path([(0,-900,1690),(4.2,1000,1700),(5.6,1130,1640),(6.6,1180,1650),(7.2,1500,1500),(10,3900,1250)],t)
    s.put('bullhead',0,0,560,'mid',f=lambda t:dict(x=cx(t)[0],y=cx(t)[1]+14*sin(t*2),turn=2*sin(t*1.6)-7*ss(6.5,7.2,t),sx=1+.015*sin(t*(18 if t>6.6 else 6))),parts=dict(tail=lambda t:9*sin(t*(18 if t>6.6 else 5)),fin=lambda t:9*sin(t*4)),z=2)
    for i in range(9):
        ox,oy=r.uniform(-650,650),r.uniform(-300,300);q=r.uniform(.8,1.15);d=r.uniform(-.25,.25)
        def f(t,ox=ox,oy=oy,d=d):
            t2=t-d;x,y=path([(0,3600,650),(3.2,2100,760),(5.4,1350,560),(6.9,1100,700),(8.2,-1100,300),(10,-2600,300)],t2);sc=ss(6.5,7,t2)*(1-ss(7,8,t2));return dict(x=x+ox*(1+.8*sc),y=y+oy*(1+1.2*sc)+30*sin(t*1.7+ox),turn=5*sin(t*1.4+ox)+10*sc*(1 if oy<0 else -1))
        s.put('perch',0,0,230*q,'mid',f=f,parts=dict(tail=(lambda p:lambda t:18*sin(t*(16 if t>6.5 else 7)+p))(ox),fin=(lambda p:lambda t:15*sin(t*5+p))(oy)),z=-1 if oy<0 else 1)
    for i in range(14):
        t0=(4.4+i*.09) if i<8 else 6.7+.07*(i-8);w=r.uniform(24,60);x0=r.uniform(-30,60)
        s.rig(f'bub{i}',[('o',ell(w,w),.25,(0,0),(w/2,w/2),0),('i',ell(w-10,w-10),.88,(0,0),(w/2-5,w/2-5),1)],z=4,f=(lambda t0,x0,w:lambda t:dict(x=cx(t0)[0]+610+x0+26*sin(6*t+w),y=cx(t0)[1]-60-(330+4*w)*max(0,t-t0),show=t>=t0))(t0,x0,w))
    s.cam=lambda t:(mix(1440,1500,ss(0,6,t)),mix(1040,1240,ss(1,6,t)),mix(1,1.25,ss(1,6,t))-.17*ss(6.6,8.5,t))
    s.save()

@shot
def hummingbird_flower():
    s=Shot('hummingbird-flower',8,.88,(18,88))
    s.rig('far',[('a',ell(2400,1900),.82,(0,0),(1200,950),0),('b',ell(1500,1300),.78,(2300,900),(750,650),1)],z=-50,x=900,y=900,depth=.4)
    touch=lambda t:sum(ss(a,a+.12,t)-ss(b,b+.25,t) for a,b in((1.5,2.5),(4.6,5.6)))
    s.put('morning-glory',980,2260,1900,(.6,1),f=lambda t:dict(turn=1.6*sin(t*1.1)-2.6*touch(t)+4*spring(t-2.55,1.6,2.5)+4*spring(t-5.65,1.6,2.5)),z=1)
    F=(1190,1455)  # the bill in the big flower
    p=lambda t:path([(0,3500,300),(.9,2450,900),(1.25,1900,1250),(1.55,F[0]+90,F[1]),(2.5,F[0]+90,F[1]),(2.75,2050,900),(3.3,1900,620),(3.7,1950,600),(4.2,2000,1250),(4.65,F[0]+60,F[1]+10),(5.6,F[0]+60,F[1]+10),(5.85,1950,1050),(6.5,1950,900),(7.2,4100,-300),(8,4300,-400)],t)
    vx=lambda t:(p(t+.05)[0]-p(t-.05)[0])/.1
    s.put('hummingbird',0,0,860,(0,.62),f=lambda t:dict(x=p(t)[0]+7*sin(t*23)*(1-touch(t)),y=p(t)[1]+14*sin(t*7)+6*sin(t*31),turn=clamp(vx(t)*.012,-16,16)),parts=dict(wing=flap(.25,2,'y'),wing_far=flap(.25,2,'y',1),tail=lambda t:5*sin(t*6),head=lambda t:4*sin(t*2.3)),z=4,rate=30)
    s.cam=lambda t:(mix(1440,1560,ss(.5,1.6,t))-150*ss(6.2,7.2,t),mix(1080,1330,ss(.5,1.6,t))-230*ss(2.6,3.2,t)*(1-ss(3.9,4.6,t))-200*ss(6,7,t),mix(1,1.3,ss(.7,1.7,t))-.2*ss(2.6,3.2,t)*(1-ss(3.9,4.6,t))-.28*ss(6,7,t))
    s.save()

@shot
def frog_tongue():
    s=Shot('frog-tongue',8,.86,(23,80))
    s.rig('back',[('p',rect(4600,1500),.66,(0,1500),(0,0),0)]+[(f'l{i}',ell(1700-200*i,60),.73,(300+900*i,1650+130*i),(0,0),1) for i in range(4)],z=-50,x=-860,y=-100,depth=.7)
    s.rig('log',[('l',poly((-300,60),(600,0),(1700,40),(2100,120),(2080,520),(1700,600),(-300,560)),.16,(0,0),(0,0),0)],z=0,x=700,y=1800)
    s.put('pampas-grass',230,2350,1500,f=lambda t:dict(turn=2.5*sin(t*1.2)),z=-3,flip=True)
    hit=5.02
    d=lambda t:path([(0,-300,300),(1,800,500),(2,500,1010),(2.45,760,330),(3.6,560,720),(4.4,480,600),(5,450,640),(6,450,640)],t) if t<hit+.05 else (450,640)
    mouth=(1180,800)
    def tl(t):
        for a in(2.3,hit-.1):
            if a<=t<a+.3:return sin(pi*(t-a)/.3)**.6
        return 0
    aim=lambda t:(-20 if t<4 else 12)
    s.rig('tongue',[('t',poly((0,-26),(-690,-15),(-720,-34),(-760,-22),(-770,5),(-750,32),(-715,38),(-690,16),(0,26)),.3,(0,0),(0,0),0)],z=2,x=mouth[0],y=mouth[1],f=lambda t:dict(sx=max(.001,tl(t))*1.0,sy=max(.001,min(1,3*tl(t))),turn=aim(t),show=tl(t)>.02),rate=30)
    gulp=lambda t:spring(t-5.35,1.8,2.6)
    look=lambda t:clamp((d(t)[1]-640)/60,-4,4)
    s.put('frog',1890,1930,1500,(.55,1),f=lambda t:dict(sx=1+.012*sin(t*8)+.05*gulp(t),sy=1+.02*sin(t*8)-.07*gulp(t)+.03*tl(t),turn=-2.5*ss(1.2,2.2,t)*(1-ss(2.6,3,t))-3*ss(4,4.9,t)*(1-ss(5.2,5.4,t))-3*tl(t)),z=3)
    s.put('dragonfly',0,0,330,'mid',f=lambda t:dict(x=d(t)[0]+(mouth[0]-450)*lin(hit+.05,hit+.2,t),y=d(t)[1]+(mouth[1]-640)*lin(hit+.05,hit+.2,t)+10*sin(17*t),turn=60+20*sin(2*t),s=1-.6*lin(hit+.05,hit+.2,t),show=t<hit+.2),parts={p:flap(.6,2,'y',i) for i,p in enumerate(('wing_left','wing_left_back','wing_right','wing_right_back'))},z=5,rate=30)
    s.cam=lambda t:(mix(1440,1330,ss(3,5,t))+60*ss(5.2,6,t),mix(1080,1130,ss(3,5,t)),mix(1,1.2,ss(3,4.9,t)))
    s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

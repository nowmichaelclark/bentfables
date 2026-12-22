from a import *
W.clear()
wrap=lambda a:(a+180)%360-180
@shot
def truck_ride():
    s=Shot('truck-ride',9,.88,(14,126));V=1500
    hill=lambda per,a,n,b=2600,W_=9000:poly(*[(x,a*sin(x/per*2*pi)+.4*a*sin(x/per*4*pi+1)) for x in range(0,W_,60)],(W_,b),(0,b))
    s.rig('sun',[('s',ell(620,620),.98,(0,0),(310,310),0)],z=-60,x=760,y=560,depth=0)
    for i,(y,g,per,a,v) in enumerate(((1000,.74,3000,110,70),(1230,.6,2000,120,190),(1480,.46,1500,60,520))):
        s.rig(f'hill{i}',[('h',hill(per,a,0),g,(0,0),(0,0),0)],z=-50+i,x=-5600,y=y,depth=.3+.2*i,f=(lambda v,per:lambda t:dict(x=(v*t)))(v,per))
    s.rig('road',[('r',rect(20000,900),.24,(0,0),(0,0),0)]+[(f'd{i}',rect(330,34),.85,(i*800,250),(0,0),1) for i in range(25)],z=-20,x=-16500,y=1700,f=lambda t:dict(x=V*t))
    r=random.Random(4)
    # fence posts and trees go by
    s.rig('posts',[(f'p{i}',rect(36,260),.16,(i*520,0),(0,0),0) for i in range(36)]+[('w1',rect(18800,9),.16,(0,60),(0,0),0),('w2',rect(18800,9),.16,(0,140),(0,0),0)],z=-22,x=-15500,y=1470,f=lambda t:dict(x=V*.92*t))
    bump=[1.5,3.2,4.9,6.3,7.4]
    def hit(t):return sum(spring(t-b,2.4,3.5) for b in bump)
    H=850;TX=1440;GY=1910
    truck=lambda t:dict(y=-38*abs(hit(t))-5*abs(sin(t*19)),turn=1.6*hit(t)+.4*sin(t*17),x=60*sin(t*.8))
    wh=lambda t:wrap(-V*t/150*57.3)
    s.put('photo-truck-1930s',TX,GY,H,f=truck,parts=dict(wheel_front=dict(f=wh,rate=30),wheel_back=dict(f=wh,rate=30)),z=4,rate=30)
    # pumpkins hop in the bed, one gets away
    for i,(x,h) in enumerate(((1770,270),(2000,310),(2215,260),(1890,250),(2110,240))):
        top=1420-(190 if i>2 else 0)
        def f(t,i=i):
            g=truck(t);hop=0;tw=0
            for b in bump:
                u=(t-b-.07*((i*3)%5))/(.42+.05*i)
                if 0<u<1:hop=(120+75*((i*37)%4))*4*u*(1-u)*.9;tw=(-1)**i*38*sin(pi*u)
            if i==4 and t>6.3:
                u=t-6.3;yy=-1050*u+1500*u*u;gr=GY-top+20;q=0
                x_=V*.55*u
                if yy>gr:yy=gr-abs(150*sin(6*(u-1.05)))*math.exp(-1.4*(u-1.05))
                return dict(x=g['x']+x_,y=yy,turn=300*u)
            return dict(x=g['x'],y=g['y']-hop,turn=tw+g['turn'])
        s.put('photo-pumpkin-little',x,top,h,'foot' if i!=4 else 'mid',f=f,z=3 if i<3 else 2,rate=30)
    for i in range(16):
        t0=i*.55+.1;q=(lambda t0,i:lambda t:(lambda u:dict(x=1100*u,y=-160*u-90*abs(sin(5*u+i)),turn=300*u+i*40,show=0<=t-t0<1.4))(max(0,t-t0)))(t0,i)
        leaf(s,LV[(i*3)%14],2250+(i%3)*90,1880,170,q,z=6)
    s.cam=lambda t:(mix(1560,1440,ss(0,2,t)),mix(1420,1130,ss(0,2,t)),mix(1.5,1,ss(.2,2.2,t)));s.save()

@shot
def whack_gopher():
    s=Shot('whack-gopher',9.5,.9,(33,120));b=.5
    s.rig('ground',[('g',rect(4600,2000),.5,(0,0),(0,0),0)],z=-40,x=-860,y=1050)
    holes=[(1440,1420),(620,1560),(2260,1560),(1020,1950),(1880,1950)]
    for i,(x,y) in enumerate(holes):
        s.rig(f'hole{i}',[('o',ell(800,190),.06,(0,0),(400,95),0)],z=-10+4*i,x=x,y=y)
        s.rig(f'lip{i}',[('l',poly(*[(400*cos(a),95*sin(a)) for a in [pi*k/24 for k in range(25)]],(-430,0),(-430,560),(430,560),(430,0)),.5,(0,0),(0,0),0)],z=-8+4*i,x=x,y=y)
    order=[(0,.8),(3,1.8),(1,2.8),(4,3.7),(2,4.5),(0,5.2)]  # hole, time the hammer lands: each miss
    ups={i:[] for i in range(5)}
    for h,t in order:ups[h].append((t-.65,t-.08))
    for i in range(5):ups[i].append((6.5+.12*i,9.6))
    for i,(x,y) in enumerate(holes):
        def f(t,i=i):
            u=max(ss(a,a+.18,t)*(1-ss(c,c+.09,t)) for a,c in ups[i]);d=0
            if t>6.9:d=70*abs(sin(pi*(t-6.9)/b+(i%2)*pi/2))
            return dict(y=560*(1-u)+d,turn=(5*sin(pi*(t-6.9)/b) if t>6.9 else 0),show=u>.01)
        s.put('gopher',x,y+150,430,(.5,1),f=f,z=-9+4*i,flip=i in(2,4),rate=30)
    P=[(0,2400,300)]
    for h,t in order:x,y=holes[h];P+=[(t-.35,x+60,y-900),(t-.1,x+60,y-900)]
    def ham(t):
        x,y=path(P+[(6.0,1500,500),(9.5,1500,430)],t);hit=0
        for h,q in order:
            hit=max(hit,ss(q-.13,q,t)*(1-ss(q+.08,q+.3,t)))
        rest=ss(5.8,6.3,t);return dict(x=x-720+0,y=y+300*hit,turn=mix(-52+74*hit,-8+5*sin(t*3),rest))
    s.put('hammer',0,0,800,(.02,.72),f=lambda t:{**ham(t)},z=30,rate=30)
    k=0
    for h,q in order:
        x,y=holes[h]
        for i in range(8):
            k+=1;a=pi*(i+.5)/8;v=700+90*(i*5%4)
            s.rig(f'dust{k}',[('d',ell(70-8*(i%4),60-7*(i%4)),.8,(0,0),(30,30),0)],z=25,x=x+240*cos(a),y=y,f=(lambda q,a,v:lambda t:(lambda u:dict(x=v*cos(a)*u,y=-v*sin(a)*u*.8+1500*u*u,s=max(.05,1-u*1.4),show=0<=t-q<.6))(max(0,t-q)))(q,a,v),rate=30)
    shake=lambda t:sum(math.exp(-9*(t-q))*sin(70*(t-q)) for _,q in order if t>=q)
    s.cam=lambda t:(1440,1080+22*shake(t),mix(1,1.07,ss(6.4,7.2,t)));s.save()

@shot
def whale_sloop():
    s=Shot('whale-sloop',10,.2,(52,66))
    wave=lambda w,a,n:poly(*[(x,a*abs(sin(x/w*pi))) for x in range(0,6000,30)],(6000,n),(0,n))
    s.put('moon' if os.path.exists(R+'assets/moon/mask.png') else 'photo-pumpkin-little',2180,620,760,'mid',z=-58,depth=.05)
    r=random.Random(5)
    s.rig('stars',[(f's{i}',ell(q,q),.9,(r.uniform(0,3800),r.uniform(0,1000)),(0,0),0) for i in range(60) for q in [r.uniform(6,16)]],z=-59,x=-460,y=-60,depth=.05)
    rise=lambda t:ss(3.2,5.6,t)
    def boat(t):
        r_=rise(t);sw=1-r_;return dict(x=260-260*ss(0,3.4,t),y=min(26*sin(t*1.7)*sw+14*sin(t*1.1)*r_,1062-1560*r_+14*sin(t*1.1)*r_),turn=5*sin(t*1.7+.6)*sw+7*spring(t-3.5,.9,1)+2*sin(t*1.1)*r_)
    s.put('sloop',1500,1600,900,(.5,.97),f=boat,z=-3,rate=30)
    s.put('sperm-whale',1480,1585,900,(.47,.06),f=lambda t:dict(x=0,y=1000*(1-rise(t))-560*rise(t)+14*sin(t*1.1)*rise(t),turn=mix(-7,0,rise(t))+2*sin(t*1.1)*rise(t)),parts=dict(tail=lambda t:7*sin(t*2.2),jaw=lambda t:2+4*sin(t*1.4),fin=lambda t:5*sin(t*2.2)),z=-4,rate=30)
    for i,(y,g,w,a) in enumerate(((1390,.36,420,50),(1590,.28,520,70),(1850,.18,640,90))):
        s.rig(f'sea{i}',[('w',wave(w,a,1500),g,(0,0),(0,0),0)],z=(-20,-1,5)[i],x=-1500,y=y,depth=(.7,1,1.25)[i],f=(lambda i:lambda t:dict(x=(-1)**i*(70+40*i)*t*.7,y=18*sin(t*1.7+i)+(-40*sin(pi*rise(t)) if i else 0)))(i))
    for i in range(34):  # the spout, as paper dots
        t0=6.3+.045*i+(.9 if i>16 else 0);a=math.radians(-90+(-1)**i*(4+(i*7)%22));v=1000+(i*131)%420;w=70-(i*17)%34
        s.rig(f'spout{i}',[('d',ell(w,w),.95,(0,0),(w/2,w/2),0)],z=-5,x=330,y=1060,f=(lambda t0,a,v:lambda t:(lambda u:dict(x=v*cos(a)*u,y=v*sin(a)*u+950*u*u,show=0<=t-t0<1.5))(max(0,t-t0)))(t0,a,v),rate=30)
    s.cam=lambda t:(1440,mix(1180,1080,rise(t)),mix(1.3,1,ss(2.8,5.2,t)));s.save()

@shot
def owl_choir():
    s=Shot('owl-choir',10,.13,(6,96));b=60/96
    r=random.Random(2)
    s.rig('stars',[(f's{i}',ell(q,q),.8,(r.uniform(0,3800),r.uniform(0,1300)),(0,0),0) for i in range(70) for q in [r.uniform(5,14)]],z=-59,x=-460,y=-60,depth=.05)
    s.put('moon',1440,820,1350,'mid',z=-58,depth=.1)
    s.rig('limb',[('l',poly((-400,40),(700,-10),(1700,20),(3300,-40),(3300,60),(1700,110),(700,90),(-400,150)),.3,(0,0),(0,0),0)],z=-2,x=0,y=1640,f=lambda t:dict(y=8*sin(pi*t/b)))
    slip=5.1
    O=[('screech-owl',480,860,1660,1),('tawny-owl',1130,1000,1740,-1),('small-owl',1770,800,1840,1),('screech-owl',2400,760,1650,-1)]
    for i,(n,x,h,y,d) in enumerate(O):
        def f(t,i=i,d=d):
            up=abs(sin(pi*t/b/1+0));dip=8*sin(pi*t/b)
            g=dict(turn=d*7*sin(pi*t/b/2),sy=1+.045*(up-.5),sx=1-.03*(up-.5),y=dip)
            if i==2:  # falls asleep and swings under the limb
                nod=ss(3.2,slip-.2,t);a=nod*14+sin(t*1.5)*3*nod
                back=ss(8.6,9.1,t);sw=170*ss(slip,slip+.55,t)+36*spring(t-slip-.45,.7,.7)
                g=dict(turn=(a if t<slip else mix(sw,360,back)) if t>3.2 else g['turn'],sy=g['sy'] if t<3.2 or t>9.2 else 1-.02*sin(t*2),y=dip-130)
                if back>=1:g['turn']=360+7*sin(pi*t/b/2)
            return g
        s.put(n,x,y,h,(.5,.98) if n!='small-owl' else (.5,.80),f=f,parts={} if n=='tawny-owl' else dict(head=(lambda i:lambda t:(5*sin(pi*t/b/2+i) if i!=2 or t<3.2 or t>9 else 5)) (i)),z=1+i%2,flip=d<0,rate=30)
    for i in range(12):  # notes
        t0=.4+i*.78;x=(480,1130,2400)[i%3]
        s.rig(f'note{i}',[('o',ell(74,56),.92,(0,0),(37,28),1),('s',rect(12,170),.92,(26,-165),(0,0),1),('f',poly((38,-165),(100,-110),(86,-60),(38,-110)),.92,(0,0),(0,0),1)],z=9,x=x+120,y=850,f=(lambda t0,i:lambda t:(lambda u:dict(x=70*sin(3*u+i),y=-330*u,turn=14*sin(4*u+i),s=min(1,.2+4*u)*(1-ss(1.6,2.1,u))+.01,show=0<=t-t0<2.1))(max(0,t-t0)))(t0,i))
    s.cam=lambda t:(mix(1440,1600,ss(3,5,t)*(1-ss(6.4,8,t))),1080+400*ss(4.7,5.6,t)*(1-ss(6.4,8,t)),1+.06*ss(3,5,t)*(1-ss(6.4,8,t)));s.save()

@shot
def bear_hive():
    s=Shot('bear-hive',7.6,.9,(41,108));s.bg('ga-woods',depth=.3,scale=1.15)
    s.rig('ground',[('g',poly((0,60),(1200,0),(2600,50),(4600,10),(4600,1200),(0,1200)),.3,(0,0),(0,0),0)],z=-3,x=-860,y=1760)
    run=6.0;hx=2080
    hive=lambda t:dict(turn=(3*sin(t*30)*ss(2.6,4.4,t)*(1-ss(run,run+.6,t)))+10*spring(t-4.5,2,2),sy=1+.04*sin(t*9)*ss(2.6,4,t))
    s.put('hives',hx,1960,880,f=hive,z=3,rate=30)
    def bear(t):
        u=ss(.4,1.5,t);x=mix(-900,0,u)+230*ss(2.0,4.3,t);tu=9*ss(2.2,4.3,t);y=-26*abs(sin(t*9))*(1-u)
        if t>4.5:tu-=22*ss(4.5,4.75,t);x-=130*ss(4.5,4.75,t);y-=210*sin(pi*lin(4.5,4.95,t))
        if t>run-.6:
            q=t-(run-.6);x-=1500*q*q*.62+0*q;y-=120*abs(sin(q*10));tu=-6+8*sin(q*10)
        return dict(x=x,y=y,turn=tu,sy=1+.03*sin(t*4),sx=-1 if t>run-.6 else 1)
    s.put('photo-bear',1020,1990,1250,(.45,1),f=bear,parts=dict(head=lambda t:5*sin(t*3) if t<4.4 else 5*sin(t*24)),z=2,rate=30)
    r=random.Random(9)
    for i in range(26):
        t0=2.6+(i*.21 if i<8 else 1.8+(i-8)*.07);ph=r.uniform(0,6);R0=r.uniform(120,420);om=r.uniform(4,7)
        def f(t,t0=t0,ph=ph,R0=R0,om=om):
            u=max(0,t-t0);g=bear(t);bx,by=1130+g['x'],1130+g['y'];k=ss(.1,1.0,u);cx,cy=mix(hx,bx,k*ss(4.4,5.2,t)),mix(1380,by,k)
            x=cx+R0*k*cos(om*t+ph);y=cy+.8*R0*k*sin(om*1.3*t+ph)
            return dict(x=x,y=y,turn=30*sin(om*t+ph)-40*ss(5.4,5.8,t),show=t>=t0)
        s.put('bumblebee' if i%2 else 'honeybee',0,0,150,'mid',f=f,parts=dict(wing_left=flap(.13,15,'x',i),wing_right=flap(.13,15,'x',i)),z=5,rate=30)
    s.cam=lambda t:(mix(1440,1640,ss(1.6,3.8,t)*(1-ss(5.0,5.8,t))),mix(1080,1300,ss(1.6,3.8,t)*(1-ss(5.0,5.8,t))),1+.3*ss(1.6,3.8,t)*(1-ss(5.0,5.8,t)));s.save()

@shot
def moth_kaleidoscope():
    s=Shot('moth-kaleidoscope',10,.1,(77,80));b=60/80
    s.rig('rings',[(f'r{i}',ell(q,q),g,(0,0),(q/2,q/2),i) for i,(q,g) in enumerate(((3700,.17),(2900,.24),(2100,.33),(1300,.45),(520,.62)))],z=-50,x=1440,y=1080,f=lambda t:dict(s=1+.02*sin(pi*t/b)))
    def ring(n,rig,R0,h,spin,k,t0,pt,face=0,z=1):
        for i in range(n):
            a0=360*i/n
            def f(t,a0=a0):
                g=ss(t0,t0+1.1,t);a=a0+spin*t;R1=R0*g*(1+.09*sin(2*pi*t/(b*4)+k));q=math.radians(a-90)
                return dict(x=R1*cos(q),y=R1*sin(q),turn=a+face+60*(1-g),s=.02+.98*g,show=t>=t0)
            s.put(rig,1440,1080,h,'mid',f=f,parts=pt(i) ,z=z,rate=30)
    ring(12,'butterfly',930,330,-14,0,2.0,lambda i:dict(wing_left=flap(b,15,'x',i%2),wing_right=flap(b,15,'x',i%2)),180,1)
    ring(8,'regal-moth',590,330,11,1.5,1.0,lambda i:dict(wing=lambda t:8*sin(2*pi*t/b),wing_far=lambda t:-8*sin(2*pi*t/b)),0,3)
    ring(6,'honeybee',270,250,-20,3,.4,lambda i:dict(wing_left=lambda t:15*sin(t*40),wing_right=lambda t:-15*sin(t*40),abdomen=lambda t:8*sin(2*pi*t/b)),180,5)
    s.put('photo-cotton-open',1440,1080,330,'mid',f=lambda t:dict(turn=25*t,s=1+.08*sin(2*pi*t/b)),z=8)
    for i in range(16):
        leaf(s,LV[(i%2)*4+1],1440,1080,330,(lambda i:lambda t:(lambda a,g:dict(x=1290*g*cos(a),y=1290*g*sin(a),turn=math.degrees(a)+90,s=.02+g,show=t>3))(math.radians(360*i/16+9*t),ss(3,4.2,t)))(i),z=0)
    s.cam=lambda t:(1440,1080,mix(1.7,.93,ss(0,4.6,t))+1.6*ss(8.8,10,t)**2);s.save()

@shot
def scarecrow_crows():
    s=Shot('scarecrow-crows',9,.9,(29,84))
    s.rig('field',[('hill',poly((0,130),(1500,0),(3100,90),(4600,20),(4600,1500),(0,1500)),.62,(0,0),(0,0),0)]+[(f'row{i}',poly((2300+(i-8)*60,60),(2310+(i-8)*60,60),(2330+(i-8)*620,1500),(2270+(i-8)*620,1500)),.42,(0,0),(0,0),1) for i in range(17)],z=-40,x=-860,y=1330)
    s.rig('sun',[('s',ell(760,760),.99,(0,0),(380,380),0)],z=-45,x=720,y=1000,depth=.2)
    land=[1.0,2.0,2.9,3.7];go=5.9
    sag=lambda t:sum(ss(q,q+.12,t)+.5*spring(t-q,2,3) for q in land)*(1-ss(go-.1,go+.15,t))
    def sc(t):
        w=0
        if t>5.1:w=ss(5.1,5.4,t)*(1-ss(6.6,7.2,t))
        return dict(turn=sag(t)*1.2+11*w*sin(t*22)*(1 if t<go+.6 else .5)+2*sin(t*1.5),sy=1-.022*sag(t)+.10*spring(t-go,1.6,2),sx=1+.012*sag(t))
    BX,BY,H=1440,2060,1750
    s.put('scarecrow',BX,BY,H,(.62,1),f=sc,parts=dict(arm_left=lambda t:-3*sag(t)+20*spring(t-go,3,1.5)+3*sin(t*1.5),arm_right=lambda t:3*sag(t)-20*spring(t-go,3,1.5)-3*sin(t*1.5),head=lambda t:3*sag(t)+8*spring(t-go,2.5,1.2)),z=1,rate=30)
    k=H/1332
    # perches measured from the foot of the scarecrow: left hand, left elbow, hat, right shoulder
    for i,(dx,dy,h,fl,n) in enumerate(((-740,-1345,300,0,'crow'),(-350,-1370,290,1,'crow'),(10,-1700,310,0,'crow'),(330,-1345,290,1,'crow'))):
        q=land[i]
        def f(t,q=q,dx=dx,dy=dy,i=i):
            g=sc(t);a=math.radians(g['turn']);py=dy*g['sy'];x=dx*cos(a)-py*sin(a);y=dx*sin(a)+py*cos(a)+(12*sag(t) if i in(0,1) else 5*sag(t))
            if t<q:u=lin(q-.75,q,t);sd=1 if i%2==0 else -1;x+=sd*1900*(1-u);y+=-700*(1-u)**1.5-60*sin(pi*u);tu=-sd*14*(1-u)
            elif t>go:u=t-go-.03*i;u=max(0,u);sd=-1 if i%2==0 else 1;x=x+sd*(900*u+900*u*u);y=y-1500*u+250*u*u;tu=sd*20*min(1,u*3)+8*sin(u*30)
            else:tu=6*spring(t-q,2,3)
            if i==2 and t>7.0:u=lin(7.0,7.7,t);x=10+1900*(1-u)-0*py;y=-1700-700*(1-u)**1.5-60*sin(pi*u);tu=6*spring(t-7.7,2,3)-14*(1-u)
            return dict(x=x,y=y,turn=tu,show=t>q-.8)
        s.put(n,BX,BY,h,(.42,.98),f=f,parts=dict(head=(lambda i:lambda t:10*sin(t*4+i*2)*(1 if (t*1.3+i)%2<1.1 else 0))(i),tail=(lambda i:lambda t:8*sin(t*5+i))(i)),z=4,flip=bool(fl),rate=30)
    for i in range(18):
        a=-pi*(i+.5)/18;v=900+(i*97)%500
        s.rig(f'straw{i}',[('s',rect(110,9),.96 if i%2 else .2,(0,0),(55,4),0)],z=6,x=BX,y=1050,f=(lambda a,v,i:lambda t:(lambda u:dict(x=v*cos(a)*u,y=v*sin(a)*u+700*u*u,turn=i*31+300*u,show=0<=t-go<1.9))(max(0,t-go)))(a,v,i))
    s.cam=lambda t:(1440,mix(1080,1010,ss(4,5.2,t)),mix(1,1.13,ss(3,5.2,t))-.13*ss(go,go+.5,t));s.save()

@shot
def crawfish_duel():
    s=Shot('crawfish-duel',9,.72,(63,132));b=60/132;r=random.Random(6)
    s.rig('bed',[('b',rect(4600,3600),.7,(0,0),(0,0),0)]+[(f'st{i}',ell(w,w*.75),r.uniform(.5,.82),(r.uniform(0,4300),r.uniform(0,3400)),(0,0),1) for i in range(75) for w in [r.uniform(90,330)]],z=-50,x=-860,y=-720)
    cl=[2.6,4.4,5.3,6.0]
    def fight(i):
        def f(t):
            a=48*t*ss(0,1,t)+180*i+0;d=560-130*ss(1.6,2.6,t)+0
            for q in cl:d+=-150*sin(pi*lin(q-.18,q+.1,t))+90*sin(pi*lin(q+.1,q+.5,t))
            if i and t>6.5:d+=2500*(t-6.5)**2*.8  # one darts away tail first
            q=math.radians(a);return dict(x=d*sin(q),y=-d*cos(q),turn=a+180+8*sin(2*pi*t/b/2))
        return f
    sn=lambda i,k:lambda t:(8 if i else -8)*sin(2*pi*t/b/2+k)
    for i in range(2):
        s.put('crawfish',1440,1080,980,'mid',f=fight(i),parts=dict(claw_left=sn(0,i),claw_right=sn(1,i),tail=lambda t:8*sin(t*5)),z=3,rate=30)
        s.rig(f'sh{i}',[('s',ell(560,900),.48,(0,0),(280,450),0)],z=-5,x=1500,y=1160,f=fight(i),rate=30)
    k=0
    for q in cl:
        for i in range(9):
            k+=1;a=2*pi*i/9+q;s.rig(f'spark{k}',[('s',poly((0,-14),(210,0),(0,14)),.98,(0,0),(0,0),0)],z=8,x=1440,y=1080,f=(lambda a,q:lambda t:(lambda u:dict(x=(120+1100*u)*cos(a),y=(120+1100*u)*sin(a),turn=math.degrees(a),s=1-2.2*u,show=0<=t-q<.4))(clamp(t-q,0,.44)))(a,q),rate=30)
    for i in range(14):
        t0=6.55+i*.05;w=90+(i*41)%90;s.rig(f'mud{i}',[('m',ell(w,w),.86,(0,0),(w/2,w/2),0)],z=5,x=1440,y=1080,f=(lambda i,t0:lambda t:(lambda g,u:dict(x=g['x']+90*sin(i*2),y=g['y']+90*cos(i*3),s=.4+u*1.6,show=0<=t-t0<1.5))(fight(1)(t0),max(0,t-t0)))(i,t0))
    s.cam=lambda t:(1440,1080,mix(.95,1.12,ss(0,2.4,t))-.2*ss(6.4,7.2,t)+.035*sum(math.exp(-8*(t-q)) for q in cl if t>=q));s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

from s4lib import *
def early(s,d):
    """Start the shot d seconds later in its own clock: all motion, all parts and the camera."""
    sh=lambda f:(lambda t:f(t+d))
    for m in s.cast:
        a=list(m['_']);a[4]=sh(a[4]);a[5]={k:({**v,'f':sh(v['f'])} if isinstance(v,dict) and 'f' in v else sh(v) if callable(v) else v) for k,v in a[5].items()};m['_']=tuple(a)
    s.cam=sh(s.cam)
@shot
def teapot_boil():
    s=Shot('teapot-boil',9.6,.86,(90,132));s.bg('kitchen',quiet=False,depth=1,scale=1);go=4.3;lt=6.7;tb=7.75;tl=8.45
    X,Y=2240,1462;heat=lambda t:ss(-.6,3.9,t);j=lambda t:heat(t)*(1 if t<go else 0)
    for i in range(5):s.put('photo-candle-flame',X-250+125*i,Y+12,150,f=(lambda i:lambda t:dict(sy=.5+.7*heat(t)+.3*noise(t,i,.1),turn=9*noise(t,i+9,.2),show=t<go+.5))(i),z=1,rate=30)
    fly=lambda t:-2600*max(0,t-go-.25)**2.2 if t<go+2 else (-1500*(1-lin(tb-.35,tb,t)**2))
    land_=lambda t,a:math.exp(-6*(t-a))*cos(16*(t-a)) if t>=a else 0
    pot=lambda t:dict(turn=6*j(t)**2*sin(t*31)+3*sin(t*37)*(t>go),x=15*j(t)**2*sin(t*47),y=fly(t)-26*abs(sin(t*19))*j(t)**3,sy=1-.13*ss(go-.6,go,t)*(1-ss(go,go+.2,t))+.14*ss(go,go+.25,t)*(t<go+2)-.20*land_(t,tb)-.09*land_(t,tl),sx=1+.09*ss(go-.6,go,t)*(1-ss(go,go+.2,t))-.06*ss(go,go+.25,t)+.12*land_(t,tb)+.05*land_(t,tl),show=t<go+2 or t>tb-.35)
    s.put('teapot',X,Y,640,f=pot,parts=dict(lid=dict(f=lambda t:dict(turn=4*sin(t*41)*j(t),move=(0,-70*abs(sin(t*27))*j(t)**3),scale=(1,1) if t<go+1.9 else (.02,.02)),rate=30)),z=4,rate=30)
    # steam from the spout, made of real smoke
    for i in range(13):
        t0=.5+i*.29;puff(s,'photo-smoke-billow',t0,X-420,Y-420,240+130*heat(t0),-230-280*heat(t0),-330-160*heat(t0),1.15,1.3,z=6,spin=-40+(i*37)%80,flip=i%2==1)
    s.put('photo-smoke-column',X,Y+30,1500,'foot',f=lambda t:(lambda u:dict(sy=max(.02,min(1.5,1.7*u)),sx=.75+.5*u,x=6*sin(t*50),y=-3400*ss(.9,1.9,u)**1.4,show=t>=go+.2 and u<1.9))(max(0,t-go-.2)),z=3,rate=30)
    for i,(x,h,v) in enumerate(((-330,430,-520),(340,470,420),(-120,520,-230),(160,430,260))):puff(s,'photo-smoke-billow',go+.2+.06*i,X+x*.5,Y-60,h*1.5,v,-130,2.0,1.4,z=7+i%2,spin=(-1)**i*35,flip=i%2==0)
    # the lid comes home
    L=lambda t:path([(lt-.55,-1900),(lt,0)],t)[0]*1.0
    def lid(t):
        u=t-lt;yy=-1500*(1-lin(lt-.5,lt,t)**2) if u<0 else -210*abs(sin(6.2*u))*math.exp(-2.4*u)*(u<1.6)
        if t>tb-.12:   # the pot comes home on top of it: the lid jumps clear, and sits down where it belongs
            G=att(X,Y,640,'foot','teapot','lid',pot)(t);v=lin(tb-.12,tl,t);q=max(0,t-tl);return (X+(G[0]-X)*v,(Y-105)*(1-v)+G[1]*v-1150*4*v*(1-v)*.55-110*abs(sin(9*q))*math.exp(-4*q),1,720*v+14*sin(17*q)*math.exp(-3*q))
        return (X,Y-105+yy,1,(720*lin(lt-.5,lt,t)) if u<0 else 24*sin(13*u)*math.exp(-1.6*u))
    k=640/ (mask('teapot')[3]-mask('teapot')[1])
    loose(s,'lid','teapot','lid',lambda t:(lambda q:(q[0],q[1] if t>=lt-.5 else -3000,k,q[3]))(lid(t)),9)
    for i in range(4):puff(s,'photo-smoke-billow',tb+.02*i,X+(-150,150,-60,80)[i],Y-20,300,(-420,420,-240,260)[i],-90,1.2,1.3,z=7,spin=30,flip=i%2==0)
    sh=lambda t:(1 if t>go else 0)*math.exp(-1.7*max(0,t-go))
    s.cam=lambda t:(mix(1440,2020,ss(0,3.1,t)*(1-ss(go,go+.7,t)))+440*ss(5.5,6.5,t)+16*sh(t)*sin(t*61),mix(1080,1160,ss(0,3.5,t)*(1-ss(go,go+.7,t)))+80*ss(5.5,6.5,t)+22*sh(t+0)*0+20*math.exp(-6*max(0,t-tb))*(t>tb)*sin(t*66)+16*sh(t)*sin(t*73),mix(1.0,1.66,ss(0,3.5,t)*(1-ss(go,go+.7,t)))+.02+.56*ss(5.5,6.5,t));s.save()

@shot
def tuba_blast():
    s=Shot('tuba-blast',10.2,.84,(24,100));b=.6;r=random.Random(3);s.bg('sky-cloud',quiet=True,depth=.25,scale=1.25)
    bt=[1.2,2.4,3.6];stuck=[4.8,6.0];big=7.2;al=bt+stuck+[big]
    blow=lambda t:sum(pulse(t,q,6) for q in al);suck=lambda t:max([ss(q-.45,q-.05,t)*(t<q) for q in al if q-.45<t<=q] or [0])
    sw=lambda t:ss(4.8,5.0,t)*.05+ss(6.0,6.2,t)*.09-.14*ss(big,big+.06,t)
    s.put('tuba-player',2010,2420,1950,(.6,1),f=lambda t:dict(turn=-3*suck(t)+3.5*blow(t)+sin(t*2)+(2.2*sin(t*34)*ss(4.8,7.1,t)*(t<big))+9*pulse(t,big,2.2),sy=1+.03*suck(t)-.035*blow(t)+sw(t)*.4,sx=1-.02*suck(t)+.045*blow(t)+sw(t),x=130*pulse(t,big,1.6)*(t>=big),y=60*ss(9,9.8,t)),parts=dict(head=lambda t:3*sin(t*5)),z=5,rate=30)
    B=(1330,790);th=lambda q,a,v,g,sp,i=0:(lambda t:(lambda u:dict(x=v*cos(a)*u*(1-.12*u),y=v*sin(a)*u+g*u*u,turn=sp*u,s=min(1,.2+4*u),show=0<=t-q<3.4))(max(0,t-q)))
    rad=math.radians
    for i in range(15):leaf(s,LV[(i*5)%14],B[0]+r.uniform(-90,90),B[1],240,th(bt[0],rad(-128+r.uniform(-42,42)),r.uniform(900,2000),520,r.uniform(-400,400)),z=3)
    for i in range(6):s.put(('music-scrap','music-scrap-two')[i%2],B[0]+r.uniform(-90,90),B[1],300,'mid',f=th(bt[1],rad(-128+(i-2.5)*16),r.uniform(1100,1800),560,r.uniform(-260,260)),z=3,rate=30)
    s.put('hen',B[0],B[1],470,'mid',f=(lambda t:(lambda u:dict(x=-820*u,y=-1250*u+640*u*u,turn=-20+14*sin(26*u),s=min(1,.2+4*u),show=0<=t-bt[2]<3))(max(0,t-bt[2]))),parts=dict(tail=lambda t:4*sin(t*30),leg=lambda t:7*sin(t*38),leg_far=lambda t:-7*sin(t*38),head=lambda t:5*sin(t*25)),z=3,rate=30)
    # something big is stuck: only smoke comes
    for q in stuck:
        for i in range(2):puff(s,'photo-smoke-billow',q+.05+.1*i,B[0]-60+120*i,B[1]+30,230,-180+150*i,-260,.9,1.0,z=3)
    peek=lambda t:-70*ss(4.8,4.95,t)-90*ss(6.0,6.15,t)+12*sin(t*34)*(t<big)
    def car(t):
        u=max(0,t-big)
        if t<big:return dict(x=30+peek(t)*.75,y=250+peek(t)*1.1,turn=-52,s=.42,show=t>4.8)
        return dict(x=-60-560*u-200*u*u,y=60-760*u+400*u*u,turn=-52+46*min(1.4,u),s=min(1,.42+2.2*u),show=u<2.6)
    s.put('motorists',B[0],B[1],900,'mid',f=car,flip=False,z=4,rate=30)
    for i in range(7):puff(s,'photo-smoke-billow',big+.02*i,B[0]+40*(i-3),B[1],420,r.uniform(-900,300),r.uniform(-900,-200),1.5,1.5,z=6 if i%2 else 3,spin=r.uniform(-60,60),flip=i%2==0)
    for i in range(16):leaf(s,LV[(i*3)%14],B[0]+r.uniform(-90,90),B[1],230,th(big+.05,rad(-120+r.uniform(-60,60)),r.uniform(1000,2600),420,r.uniform(-400,400)),z=6)
    s.put('butterfly',B[0],B[1],250,'mid',f=lambda t:(lambda u:dict(x=-60-90*sin(2.2*u),y=30-300*u,turn=12*sin(5*u),s=min(1,.1+2*u),show=t>=8.9))(max(0,t-8.9)),parts=dict(wing_left=flap(.25,6),wing_right=flap(.25,6)),z=7,rate=30)
    s.cam=lambda t:(1440-60*ss(4.6,6.9,t)*(1-ss(big,big+.2,t))+30*pulse(t,big,3)*sin(t*70),1080-90*ss(4.6,6.9,t)*(1-ss(big,big+.2,t))+30*pulse(t,big,3)*sin(t*83),1.02+.03*blow(t)+.17*ss(4.6,6.9,t)*(1-ss(big,big+.2,t))-.1*ss(big,big+.35,t)*(1-ss(8.9,9.8,t)));s.save()

@shot
def porch_jam():
    b=60/92;s=Shot('porch-jam',16*b,.9,(35,92));s.bg('porch',quiet=True,depth=.3,scale=1.15)
    beat=lambda t,p=0:abs(sin(pi*(t/b+p)));M=[('accordion-player',600,2330,1330,2.5,1.2,1),('fiddler',1440,2300,1130,2.6,2.2,2),('banjo-player',2240,2350,1400,1.8,0,3)]
    G=[];HH=[]
    for i,(n,x,foot,h,lean,ph,z) in enumerate(M):
        f=(lambda lean,ph:lambda t:dict(turn=lean*sin(pi*t/b+ph),sy=1+.018*beat(t,ph),y=-14*beat(t,ph)+18*sum(pulse(t,q*b,7) for q in(8.9,12.9))))(lean,ph)
        parts=dict(head=lambda t:dict(show=False))
        if n=='banjo-player':parts['hand']=dict(f=lambda t:7*(1 if int(t/b*4)%2 else -1),rate=30)
        s.put(n,x,foot,h,f=f,parts=parts,z=z);G.append(att(x,foot,h,'foot',n,'head',f))
        p=next(p for p in rigof(n) if p['name']=='head');bb=Image.open(f"{A}{n}/{p['file']}").getchannel('A').getbbox();HH.append(bb[3]-bb[1])
    k0=[g(0)[2] for g in G]
    def head(i):
        def f(t):
            q=t/b;w=6*sin(pi*q+i)
            def seat(j):X,Y,k,a=G[j](t);return X,Y,k*HH[j]/HH[i]*(1 if j!=i else 1),a
            X,Y,k,a=seat(i);hop=0
            for c in ([4+i,7]):hop+=330*max(0,sin(pi*lin(c,c+.8,q))) if c<=q<=c+.8 else 0
            if q<8:return X,Y-hop,k,a+w
            def fly(j0,j1,c,up,spin,q=q):
                u=lin(c,c+.9,q);A0,A1=seat(j0),seat(j1);return mix(A0[0],A1[0],u),mix(A0[1],A1[1],u)-up*4*u*(1-u),mix(A0[2],A1[2],u),mix(A0[3],A1[3],u)+spin*u
            j1=(i+1)%3;j2=(i+2)%3
            if q<12:X,Y,k,a=fly(i,j1,8,560+130*i,360);look=(10 if j1<1 else -10 if j1>1 else 10*sin(pi*(q-10)))*ss(9.6,10,q)*(1-ss(11.4,11.8,q));return X,Y,k,a+(w*.6 if q>9 else 0)+look
            flip=180 if i==0 else 0
            X,Y,k,a=fly(j1,j2,12,620+110*(2-i),360+flip);H=HH[i]*k
            return X,Y-(H*.80*ss(12.4,12.9,q) if flip else 0),k,a+(w*.6 if q>13 else 0)
        return f
    for i,m in enumerate(M):loose(s,f'head{i}',m[0],'head',head(i),8+i)
    for i in range(7):leaf(s,LV[i*2],200+i*430,-200,200,(lambda i:lambda t:(lambda u:dict(x=130*sin(u*2+i),y=430*u,turn=60*sin(u*2+i)+30*u,show=u>0))(max(0,t-i*1.3)))(i),z=14)
    s.cut([(0,lambda t:(1440,1100,mix(1.03,1.08,t/b/8))),(8*b,lambda t:(1440,1010,1.0)),(9.6*b,lambda t:(mix(700,2150,ss(9.7*b,11.6*b,t)),1270,1.55)),(12*b,lambda t:(1440,mix(1010,1090,ss(13*b,15*b,t)),mix(1.0,1.14,ss(13*b,16*b,t))))]);s.save()

@shot
def skeleton_dance():
    b=60/118;s=Shot('skeleton-dance',20*b,.2,(77,118));s.bg('stage',quiet=False,depth=.5,scale=1.42);bgmove(s,330,-430)
    S=lambda t,k=1,p=0:sin(pi*t/b*k+p);T1=8;xs=[600,1330,2060];hs=[1330,1500,1330];G=[];sk=lambda q,c:max(0,sin(pi*lin(c-.5,c+.5,q)))
    TH=[8,10,12,14]
    up=lambda q:max([ss(c-.7,c-.05,q)*(1-ss(c+1.0,c+1.5,q)) for c in TH+[16.5]])
    for i,(x,h) in enumerate(zip(xs,hs)):
        p=(1.2,0,1.2)[i]
        f=(lambda p:lambda t:dict(turn=5*S(t,1,p),x=36*S(t,.5,p),y=-26*abs(S(t,1,p))-70*sum(sk(t/b,c) for c in TH),sy=1-.05*abs(S(t,1,p+pi/2))))(p)
        pa=dict(head=lambda t:dict(show=False),arm_l=(lambda p:lambda t:mix(35*S(t,1,p),128+12*S(t,2,p),up(t/b)))(p),arm_r=(lambda p:lambda t:mix(-35*S(t,1,p),-128-12*S(t,2,p),up(t/b)))(p),fore_l=(lambda p:lambda t:mix(45*S(t,1,p+.7),20,up(t/b)))(p),fore_r=(lambda p:lambda t:mix(45*S(t,1,p+.7),-20,up(t/b)))(p),leg_l=(lambda p:lambda t:14*max(0,S(t,1,p)))(p),leg_r=(lambda p:lambda t:-14*max(0,-S(t,1,p)))(p),shin_l=(lambda p:lambda t:-22*max(0,S(t,1,p)))(p),shin_r=(lambda p:lambda t:22*max(0,-S(t,1,p)))(p))
        s.put('skeleton',x,2055,h,f=f,parts=pa,z=1+(i==1)*2,rate=30);G.append(att(x,2055,h,'foot','skeleton','head',f))
    def skull(i):
        def f(t):
            q=t/b;seat=lambda j:G[j](t);j=i;w=12*S(t,1,i)
            for n,c in enumerate(TH):
                if q>=c:
                    u=lin(c,c+1.1,q);j0,j=j,(j+1)%3
                    if u<1:a,d=seat(j0),seat(j);far=1.45 if abs(j-j0)==2 else 1;return mix(a[0],d[0],u),mix(a[1],d[1],u)-430*far*4*u*(1-u),mix(a[2],d[2],u),d[3]+360*u*(1 if j>j0 else -1)
            X,Y,k,a=seat(j)
            if j==1 and q>16.5:  # the last throw comes to us
                u=lin(16.5,19.6,q);e=u**2.6;return mix(X,1440,ss(0,.8,u)),Y-1150*sin(pi*min(1,u/.62))*(u<.62)+mix(0,1330,ss(.62,1,u)),k*(1+12*e),a+340*u-(340*1 if u>=1 else 0)
            look=-8*ss(16.7,17.2,q) if q>16.5 else 0
            return X,Y,k,a+w*(1-ss(16.5,17,q))+look
        return f
    for i in range(3):loose(s,f'skull{i}','skeleton','head',skull(i),20-i)
    s.put('opera-glasses-lady',2560,2330,1050,f=lambda t:dict(turn=2*sin(t*1.7)-3*ss(16.5*b,17*b,t),y=60-60*ss(0,1.5,t),x=0),z=12,depth=1.3)
    s.cam=lambda t:(mix(1330,1440,ss(0,3.5,t)),mix(1330,1130,ss(0,3.5,t)),mix(1.45,1.04,ss(.3,3.8,t))+.012*abs(S(t)));s.save()

@shot
def cuckoo_head():
    s=Shot('cuckoo-head',11,.26,(8,60));s.bg('parlor-night',quiet=False,depth=.3,scale=1.25)
    f=flat('ruff-man');line=[(210,232),(330,214),(470,212),(655,232)];lid=cutpoly(f,[(180,0),(720,0),(720,236)]+line[::-1]+[(180,240)]);body=cutpoly(f,[(180,0),(720,0),(720,236)]+line[::-1]+[(180,240)],True)
    op=lambda t:ss(1.9,2.05,t)*(1-ss(4.35,4.5,t))+ss(6.0,7.2,t)*(1-ss(9.35,9.6,t));H=1600;X,Y=1440,2280;k=H/1040;P=lambda x,y:(X+(x-480)*k,Y+(y-1012)*k)
    sway=lambda t:dict(turn=1.3*sin(t*pi)*(1-.0),sy=1-.03*spring(t-1.95,3,4)-.05*spring(t-4.5,3,3)-.02*spring(t-9.6,3,4))
    pic(s,'man',[('body',body,(480,900),3),('lid',lid,(684,234),4,'body')],x=X,y=Y,h=H,f=sway,parts=dict(lid=dict(f=lambda t:dict(turn=112*op(t)+9*spring(t-2.05,3,4)-5*spring(t-4.5,4,6)*0,move=(0,0)),rate=30)),z=3,rate=30)
    s.rig('hole',[('o',ell(640,130),.05,(0,0),(320,65),0)],z=1,x=P(478,226)[0],y=P(478,226)[1],f=sway)
    bi=flat('cuckoo');al=bi.getchannel('A');bi=bi.convert('L').point(lambda v:int(110+v*.57)).convert('RGBA');bi.putalpha(al)
    cu=[2.35,3.0,3.65];pop=lambda t:sum(ss(q-.12,q,t)*(1-ss(q+.36,q+.5,t)) for q in cu)
    pic(s,'bird',[('b',bi,(480,900),0)],x=P(420,224)[0],y=P(420,224)[1]-10,h=700,f=lambda t:dict(y=820*(1-pop(t)),turn=-6+12*pop(t)+5*sin(t*30)*pop(t),show=1.9<t<4.45),z=2,rate=30)
    for i,q in enumerate(cu):s.put(('music-scrap','music-scrap-two')[i%2],P(300,120)[0],P(300,120)[1],230,'mid',f=(lambda q,i:lambda t:(lambda u:dict(x=-430*u-60*i*u,y=-240*u+60*sin(5*u),turn=-20*u*(1+i),s=min(1,.1+5*u)*(1-ss(1.2,1.6,u))+.01,show=0<=t-q<1.6))(max(0,t-q)))(q,i),z=7,rate=30)
    ne=cutpoly(flat('ostrich'),[(690,0),(960,0),(960,300),(925,400),(840,400),(690,150)]);N=lambda t:ss(6.7,8.1,t)-ss(9.2,9.5,t)
    pic(s,'neck',[('n',ne,(880,400),0)],x=P(430,224)[0],y=P(430,224)[1]+60,h=900,f=lambda t:dict(y=980*(1-N(t)),turn=(5*sin(t*2.4)-9*ss(8.4,8.6,t)*(1-ss(9.0,9.2,t))),show=6.0<t<9.6,sx=1),z=2,rate=30)
    for i in range(3):leaf(s,LV[3],0,0,10,lambda t:dict(show=False),z=0) if 0 else None
    s.cam=lambda t:(1440,mix(1230,1020,ss(1.2,2.2,t))-130*ss(6.6,8.0,t)*(1-ss(9.3,9.8,t)),mix(1.32,1.02,ss(1.2,2.2,t))-.06*ss(6.6,8.0,t));s.save()
@shot
def spider_hound():
    s=Shot('spider-hound',10,.88,(9,84));s.bg('parlor',quiet=True,depth=.5,scale=1.3)
    y=lambda t:path([(0,-500),(1.3,560),(1.9,620),(2.6,620),(3.5,900),(4.25,900),(4.45,-700)],t)[0]+45*spring(t-1.4,2.5,2.5);X=2150
    sw=lambda t:5*sin(t*2.4)*math.exp(-.12*t)
    Y2=lambda t:path([(6.0,-1700),(7.6,350),(10,470)],t)[0]+40*spring(t-7.6,1.4,2)
    s.rig('thread',[('t',rect(8,3600),.2,(0,0),(4,3600),0)],z=4,x=X,f=lambda t:dict(x=y(t)*-math.sin(math.radians(sw(t))),y=y(t)-190,turn=sw(t)) if t<5 else dict(y=Y2(t)-500,turn=.8*sin(t*1.5)))
    s.put('spider',X,0,430,'top',f=lambda t:dict(x=y(t)*-math.sin(math.radians(sw(t))),y=y(t)-200,turn=sw(t)+4*sin(5*t)+(500*(t-4.25) if t>4.25 else 0)*0,show=t<4.6),parts={p:(lambda i:lambda t:8*sin(t*(14 if 3<t<5.2 else 4)+i*1.6))(i) for i,p in enumerate(('front_left','front_right','back_left','back_right'))},z=5,rate=30)
    s.put('spider',X-60,0,1750,'mid',f=lambda t:dict(x=0,y=Y2(t)+300,turn=.8*sin(t*1.5),show=t>5.9),parts={p:(lambda i:lambda t:8*sin(t*2.3+i*1.6))(i) for i,p in enumerate(('front_left','front_right','back_left','back_right'))},z=6,name='mother',rate=30)
    sniff=lambda t:ss(2.6,3.6,t)-ss(4.2,4.4,t);j=lambda t:spring(t-4.3,2,3);go=8.5
    def dog(t):
        u=max(0,t-go);r=dict(x=110*sniff(t)-90*max(0,j(t)),y=-150*sin(pi*lin(4.2,4.6,t)),turn=3*sniff(t)-3*j(t)+1.2*sin(t*26)*ss(7.4,7.8,t)*(t<go),sy=1+.01*sin(2.2*t)+.05*j(t)-.07*ss(7.0,7.8,t)*(1-ss(go,go+.1,t)),sx=1)
        if u>0:r.update(sx=-1,x=-2600*u*u-300*u,y=-120*abs(sin(u*15)),turn=-7*cos(u*15))
        return r
    s.put('basset-hound',860,2090,1330,(.5,1),f=dog,parts=dict(tail=lambda t:15*sin(t*9)*(1.8<t<4.2)+15*sin(t*12)*(5<t<6.3)-15*ss(6.8,7.4,t),head=lambda t:clamp(-6*(1-ss(.4,1.4,t))+7*ss(2.8,3.6,t)*(1-ss(4.2,4.4,t))-7*ss(4.3,4.5,t)*(1-ss(5.2,5.6,t))-7*ss(6.5,7.3,t),-7,7),front_leg=lambda t:12*sin((t-go)*30)*(t>go),hind_leg=lambda t:-12*sin((t-go)*30)*(t>go)),z=1,rate=30)
    s.put('photo-smoke-low',900,2080,170,'foot',f=lambda t:dict(x=-300*max(0,t-go),s=.4+1.2*ss(go,go+.5,t)*(1-ss(go+.6,go+1.4,t)),show=t>go+.05),z=3,rate=30)
    s.cam=lambda t:(mix(1440,1560,ss(1,3.5,t))-100*ss(4.3,4.8,t),mix(1080,1200,ss(1,3.5,t))-120*ss(5.8,7.2,t),mix(1.05,1.36,ss(1,3.6,t))-.34*ss(5.8,7.2,t));s.save()

@shot
def owl_choir():
    s=Shot('owl-choir',10.5,.13,(6,96));b=60/96;s.bg('night-stars',quiet=False,depth=.15,scale=1.15)
    m=flat('moon-face');k=868/480;q=[(x*k,y*k) for x,y in ((258,290),(275,294),(300,288),(322,300),(330,330),(322,372),(292,392),(262,398),(268,370),(256,345))]
    jaw=cutpoly(m,q);body=cutpoly(m,q,True);dark=bgpic('night-path').crop((0,1500,860,2160)).resize((860,868));hole=cutpoly(dark,[(x*k,y*k) for x,y in ((262,285),(300,280),(328,296),(334,345),(324,380),(292,396),(266,396))])
    notes=[1.6,2.85,4.1];hi=5.6
    op=lambda t:max([ss(q-.1,q+.08,t)*(1-ss(q+.6,q+.9,t))*.7 for q in notes]+[ss(hi-.1,hi+.2,t)*(1-ss(8.3,8.6,t))*(1+.12*sin(t*38))])
    mf=lambda t:dict(turn=5*sin(pi*t/b/2)*(t<hi)-12*ss(hi-.5,hi-.1,t)*(1-ss(8.3,8.8,t))+1.2*sin(t*38)*op(t)*(t>hi),s=1+.05*op(t),y=10*sin(t))
    pic(s,'moon',[('hole',hole,(560,560),1),('body',body,(430,434),2),('jaw',jaw,(590,540),3,'body')],x=1330,y=640,h=880,pivot='mid',f=mf,parts=dict(jaw=dict(f=lambda t:dict(turn=-13*op(t),move=(-6*op(t),70*op(t))),rate=30)),z=-20,depth=.4,rate=30)
    s.cast[-1]['name']='moon';
    for i,q0 in enumerate(notes+[hi+.35*j for j in range(8)]):
        s.put(('music-scrap','music-scrap-two')[i%2],1500,860,190 if i<3 else 170,'mid',f=(lambda q0,i:lambda t:(lambda u:dict(x=-420*u-(i%4)*70*u,y=(-190+90*(i%5))*u+50*sin(4*u+i),turn=-18+16*sin(4*u+i),s=min(1.25,.1+1.8*u)*(1-ss(2.0,2.5,u))+.01,show=0<=t-q0<2.5))(max(0,t-q0)))(q0,i),z=-10,depth=.6,rate=30)
    r=random.Random(5)
    for i in range(16):s.put('star-shaded',r.uniform(100,2800),-150,r.uniform(80,170),'mid',f=(lambda t0,v,sp:lambda t:(lambda u:dict(y=300*u+v*u*u,turn=sp*u,show=t>t0 and u<2.6))(max(0,t-t0)))(hi+.4+i*.12,r.uniform(500,900),r.uniform(-200,200)),z=-15 if i%2 else 7,rate=30)
    b2=mask('fence-poles');w=3300;fh=w*(b2[3]-b2[1])/(b2[2]-b2[0]);s.put('fence-poles',1440,2160+fh*.38,fh,'foot',z=2,depth=1);top=2160+fh*.38-fh
    O=[('tawny-owl',470,960,-1),('screech-owl',2560,900,-1),('small-owl',2050,560,1)]
    for i,(n,x,h,d) in enumerate(O):
        def f(t,i=i,d=d):
            c=abs(sin(pi*t/b+(i%2)*pi/2));g=dict(turn=d*6*sin(pi*t/b/2),sy=1+.05*(c-.5),sx=1-.03*(c-.5),y=-20*c)
            w=ss(hi-.1,hi+.15,t)*(1-ss(8.4,8.7,t));g['turn']=mix(g['turn'],(-7 if x>1500 else 6)+1.0*sin(t*40+i),w);g['y']=mix(g['y'],0,w)
            if i==2:
                u=max(0,t-8.9);g['turn']+=ss(8.9,9.5,t)*190;g['y']+=60*sin(pi*lin(8.8,9.1,t))*-1+1500*max(0,t-9.35)**1.5
            return g
        s.put(n,x,top+(70 if n!='small-owl' else 40),h,(.5,.98) if n!='small-owl' else (.5,.80),f=f,parts={} if n=='tawny-owl' else dict(head=(lambda i:lambda t:5*sin(pi*t/b/2+i))(i),tail=(lambda i:lambda t:8*sin(pi*t/b+i))(i)),z=3,flip=d<0,name=f'owl{i}',rate=30)
    s.cam=lambda t:(1440,mix(1010,1080,ss(0,2,t)),mix(1.22,1.02,ss(0,2.2,t))+.1*ss(hi,hi+1.5,t)*(1-ss(8.4,8.9,t)));s.save()

@shot
def hammock_nap():
    s=Shot('hammock-nap',10.4,.9,(19,60));s.bg('field-clouds',quiet=False,depth=.2,scale=1.2);bgmove(s,0,200)
    st=lambda t,p=0:sin(t*pi+p)
    A1,A2=(790,905),(2090,600)
    SN=8.1;jo=lambda t:spring(t-SN,1.7,1.9)
    def gir(x,h,flip,ph,z,nm):s.put('giraffe',x,2130,h,f=lambda t:dict(turn=.7*st(t,ph)+((-2.4*ss(7.2,8.0,t)*(1-ss(8.02,SN,t))+3.4*jo(t)) if not flip else -1.6*spring(t-SN-.12,1.7,1.9)),sy=1+(.02*ss(7.2,8.0,t)*(1-ss(8.02,SN,t))-.045*spring(t-SN,2.2,3))*(not flip)),parts=dict(head=(lambda t:6*ss(5.2,6.4,t)*(1-ss(6.8,7.0,t))+3*sin(t*4+ph)*(t<5)+3*sin(t*26)*(6.9<t<7.4)-7*ss(7.3,8.0,t)*(1-ss(8.02,SN,t))+7*ss(8.02,SN,t)*(1-ss(SN+.5,SN+1,t))) if not flip else (lambda t:6*ss(5.2,6.4,t)*(1-ss(SN+.3,SN+.6,t))-6*ss(SN+.3,SN+.6,t)+3*sin(t*4+ph)*(t<5))),z=z,flip=flip,name=nm,rate=30)
    gir(560,1530,False,0,4,'left');gir(2385,1915,True,1,1,'right')
    bb=mask('hammock-reader');K=math.hypot(A2[0]-A1[0],A2[1]-A1[1])/math.hypot(706,164);ang=math.degrees(math.atan2(A2[1]-A1[1],A2[0]-A1[0])-math.atan2(-164,706))
    fx,fy=(144-bb[0])/(bb[2]-bb[0]),(224-bb[1])/(bb[3]-bb[1])
    s.put('hammock-reader',A1[0],A1[1],K*(bb[3]-bb[1]),(fx,fy),f=lambda t:dict(turn=ang+.35*st(t,.5)+2.6*spring(t-SN-.05,1.7,1.7),y=9*st(t)-46*spring(t-SN-.05,1.7,1.7),sy=1+.012*st(t,1)),parts=dict(head=lambda t:4*st(t,-1)+5*ss(8.6,8.8,t)*(1-ss(9.5,9.7,t))),z=3,rate=30)
    wide(s,'photo-pine-tops',0,0) if 0 else None
    for i,(n,x,h) in enumerate((('sedges',300,520),('sedges',2300,600),('goldenrod',2700,700))):s.put(n,x,2330,h,f=(lambda i:lambda t:dict(turn=3*sin(t*1.6+i)))(i),z=9,depth=1.2)
    for i,(a,x) in enumerate(((.3,1700),(2.2,1100),(4.0,2500),(6.4,700))):leaf(s,LV[i*3],x,-200,200,(lambda a,i:lambda t:(lambda u:dict(x=190*sin(u*2.1+i),y=520*u,turn=50*sin(u*2.1+i+1),show=t>a))(max(0,t-a)))(a,i),z=8)
    def bfly(t):
        w=ss(5.6,6.85,t);x,y=2500-170*t+60*sin(3*t),900+90*sin(2.3*t);NX,NY=935,730
        if t<SN:return dict(x=mix(x,NX,w)-2500,y=mix(y,NY,w)-900-46*ss(7.3,8.0,t),turn=-20*w)
        u=t-SN;return dict(x=NX-2500+1750*u-260*u*u+0,y=NY-946-420*u+330*u*u+60*sin(9*u)*min(1,u),turn=-20+560*min(1,u*1.1))
    wf=lambda ph:dict(f=lambda t:dict(scale=((flap(.25,6)['f'](t)['scale'][0] if not 6.85<t<SN else .55+.4*sin(t*4)),1)),rate=30)
    for i in range(3):puff(s,'photo-smoke-low',SN+.03*i,985,765,90,720+160*i,70*(i-1),.6,1.1,z=6)
    s.put('monarch' if os.path.exists(A+'monarch') else 'butterfly',2500,900,170,'mid',f=bfly,parts=dict(wing_left=wf(0),wing_right=wf(0)),z=7,rate=30)
    s.cam=lambda t:(mix(1720,1440,ss(2.2,5.2,t)),mix(1080,1130,ss(2.2,5.2,t)),mix(2.35,.98,ss(2.0,5.4,t)));s.save()

@shot
def owl_moth():
    s=Shot('owl-moth',10.6,.2,(12,70));s.bg('night-stars',quiet=False,depth=.12,scale=1.2)
    s.put('photo-moon-full',2150,760,1250,'mid',z=-40,depth=.2)
    mx=lambda t:path([(0,2900,500),(1.3,1900,700),(2.4,2300,1150),(3.5,1500,420),(4.4,800,300),(5.2,230,760),(5.7,700,900)],t)
    lag=lambda t:clamp((mx(max(0,t-.25))[0]-1000)/900,-1,1)*(t<5.7);g=5.68;w=7.3
    up=lambda t:max(0,t-8.2);fl=lambda t:ss(w,w+.12,t)
    def owl(t):
        u=up(t);bul=.09*spring(t-6.5,2.2,2.5)+.13*spring(t-6.9,2.2,2.5)
        return dict(turn=2.5*lag(t)+7*ss(4.6,5.4,t)*(1-ss(g-.05,g+.05,t))+4*sin(t*8)*fl(t)*(t>8.2),x=26*lag(t)+90*sin(u*3)*(u>0)+160*u,y=-60*abs(sin(t*9))*fl(t)*(u<=0)-170*u-190*u*u+35*sin(u*14)*(u>0),sy=1+.012*sin(t*2)+.06*spring(t-g,2.5,4)-bul+.05*fl(t),sx=1-.05*spring(t-g,2.5,4)+bul)
    # its new wings are the wings of the moth
    s.put('deaths-head-moth',1010,1330,1000,'mid',f=lambda t:(lambda o:dict(x=o['x'],y=o['y'],turn=o['turn'],s=max(.02,fl(t)+.25*spring(t-w,3,4)),show=t>=w))(owl(t)),parts=dict(wing_left=dict(f=lambda t:dict(scale=(.45+.55*abs(cos(t*15)),1),turn=12*sin(t*30)),rate=30),wing_right=dict(f=lambda t:dict(scale=(.45+.55*abs(cos(t*15)),1),turn=-12*sin(t*30)),rate=30)),z=5,rate=30)
    s.put('snowy-owl',960,1760,1180,f=owl,parts=dict(head=lambda t:5*lag(t)+5*sin(t*6)*(6.4<t<7.2)-5*ss(w+.2,w+.4,t)*(1-ss(8.0,8.2,t))),z=6,rate=30)
    s.put('deaths-head-moth',0,0,290,'mid',f=lambda t:dict(x=mx(t)[0]+40*sin(9*t),y=mx(t)[1]+70*sin(13*t)+30*sin(21*t),turn=25*sin(5*t),show=t<g),parts=dict(wing_left=flap(.3,4,'x'),wing_right=flap(.3,4,'x')),z=5,rate=30)
    s.put('photo-pine-tops',1440,2420,860,z=6,depth=1.15);b2=mask('fence-poles');s.put('fence-poles',1440,3330,3300*(b2[3]-b2[1])/(b2[2]-b2[0]),'foot',z=5)
    s.cam=lambda t:(mix(1500,1230,ss(0,5.6,t))+200*ss(8,9.4,t),mix(1080,1130,ss(0,5.6,t))-150*ss(8,9.6,t),mix(1.02,1.3,ss(0,5.6,t))-.26*ss(7.6,9.2,t));s.save()

@shot
def moth_kaleidoscope():
    s=Shot('moth-kaleidoscope',12,.1,(77,80));b=60/80;s.bg('night-stars',quiet=False,depth=.3,scale=2.6);bgmove(s,700,900)
    m=list(s.cast[-1]['_']);m[4]=lambda t:dict(turn=0);s.cast[-1]['_']=tuple(m);bl=8.0;out=lambda t:ss(bl,bl+1.6,t)**1.5
    def ring(n,rig,R0,h,spin,k,t0,pt,face=0,z=1):
        for i in range(n):
            a0=360*i/n
            def f(t,a0=a0):
                g=ss(t0,t0+1.1,t);a=a0+spin*t+200*out(t)*(1 if spin>0 else -1);R1=R0*g*(1+.09*sin(2*pi*t/(b*4)+k))*(1-out(t));q=math.radians(a-90)
                return dict(x=R1*cos(q),y=R1*sin(q),turn=a+face+60*(1-g),s=(.02+.98*g)*(1-.93*out(t)),show=t0<=t<bl+1.6)
            s.put(rig,1440,1080,h,'mid',f=f,parts=pt(i),z=z+10,rate=30)
    leg=lambda i:dict(wing_left=flap(b,15,'x',i%2),wing_right=flap(b,15,'x',i%2))
    ring(12,'sulphur-butterfly',985,330,-14,0,2.2,lambda i:{},180,1)
    ring(8,'deaths-head-moth',640,390,11,1.5,1.2,lambda i:dict(wing_left=lambda t:12*sin(2*pi*t/b),wing_right=lambda t:-12*sin(2*pi*t/b)),0,3)
    ring(6,'honeybee',330,230,-20,3,.5,lambda i:dict(wing_left=lambda t:15*sin(t*40),wing_right=lambda t:-15*sin(t*40),abdomen=lambda t:8*sin(2*pi*t/b)),180,5)
    ring(16,'snowflake-1',1340,230,9,2,3.2,lambda i:{},0,0)
    # the sun in the middle opens on a cat
    s.put('sun-woodcut',1440,1080,480,'mid',f=lambda t:dict(turn=25*t,s=(1+.07*sin(2*pi*t/b))*(1+.5*ss(6,7,t))*max(.01,1-ss(7.0,7.35,t)),show=t<7.36),z=8,rate=30)
    shut=lambda t:ss(9.65,9.8,t)
    s.put('open-mouth',1440,1080,620,'mid',f=lambda t:dict(s=max(.01,ss(7.1,7.4,t)+.12*spring(t-7.4,3,4)+1.3*ss(8.0,9.2,t)+7.5*ss(9.7,11.5,t)**2),sy=1-.55*pulse(t,9.5,7),turn=3*sin(t*13)*(8<t<9.6),show=t>=7.1),z=9,rate=30)
    s.put('sulphur-butterfly',1440,1080,260,'mid',f=lambda t:(lambda u:dict(x=60*sin(5*u),y=40-60*u+30*sin(9*u),s=.1+2.6*u*u+.3*u,turn=12*sin(5*u),show=t>10.6))(max(0,t-10.6)),z=22,rate=30)
    s.cam=lambda t:(1440,1080,mix(1.9,.93,ss(0,4.6,t))+.1*ss(5.5,7,t)-.03*pulse(t,7.1,4));s.save()

@shot
def skirt_secret():
    s=Shot('skirt-secret',10.4,.9,(44,104));b=60/104;s.bg('ga-road',quiet=False,depth=.4,scale=1.2)
    f=flat('hoop-skirt');cut=[(0,352),(400,352),(470,338),(530,352),(960,352),(960,1019),(0,1019)];sk=cutpoly(f,cut);top=cutpoly(f,cut,True)
    H=1520;kk=H/ (mask('hoop-skirt')[3]-mask('hoop-skirt')[1]);X=1440;Y=2060;up=lambda t:ss(4.75,4.95,t)+.12*spring(t-4.95,3,4);run=5.9
    def pos(t):
        x=path([(0,-1900),(2.4,-250),(3.6,-120),(4.7,-120)],t)[0];u=max(0,t-run);x+=-60*sin(pi*lin(5.4,run,t))+2300*u*u+200*u
        y=-14*abs(sin(pi*t/b))*(t<3.8)-110*sin(pi*lin(4.7,4.95,t))-330*ss(4.75,5.0,t)*0-70*abs(sin(u*16))*(u>0)
        return dict(x=x,y=y,turn=2.5*sin(pi*t/b)*(t<3.8)+7*(u>0)*ss(0,.3,u))
    lady=lambda t:(lambda p:dict(x=p['x'],y=p['y']-390*up(t),turn=p['turn'],sy=1+.03*up(t)))(pos(t))
    pic(s,'lady',[('top',top,(480,345),3),('skirt',sk,(480,345),2)],x=X,y=Y,h=H,f=lady,parts=dict(skirt=dict(f=lambda t:dict(scale=(1+.06*up(t)+.02*sin(t*9),1-.52*up(t)+.03*sin(t*30)*(t>run))),rate=30)),z=3,rate=30)
    s.put('ostrich',X+30,Y+10,1290,(.42,1),f=lambda t:(lambda p:dict(x=p['x'],y=p['y'],turn=p['turn'],show=t>4.6))(pos(t)),parts={**{p['name']:(lambda t:dict(show=False)) for p in rigof('ostrich') if p['name'] in('head','neck','tail')},**{p['name']:dict(f=(lambda i:lambda t:(20 if i%2 else -20)*sin(max(0,t-run)*17))(i),rate=30) for i,p in enumerate(rigof('ostrich')) if 'leg' in p['name']}},z=1,rate=30)
    s.put('mouse',2700,2090,230,f=lambda t:dict(x=path([(3.4,500),(4.3,-560),(5.6,-560),(6.6,-3300)],t)[0],y=-20*abs(sin(t*18))*(3.4<t<4.3 or t>5.6)),parts=dict(tail=lambda t:12*sin(t*12),head=lambda t:4*sin(t*7)),z=6,flip=True,rate=30)
    s.put('photo-smoke-low',1500,2090,190,'foot',f=lambda t:dict(s=.3+1.3*ss(run,run+.6,t),x=500*max(0,t-run),show=run+.05<t<run+1.5),z=5,rate=30)
    s.put('gentleman',2470,2080,1760,f=lambda t:dict(turn=1.0*sin(t*2)-9*ss(run+.35,run+.6,t)*(1-ss(7.6,8.2,t))+(0),x=60*ss(run+.35,run+.6,t)),parts=dict(head=lambda t:7*ss(4.9,5.1,t)-14*ss(run+.4,run+.7,t),cane_arm=lambda t:-8*ss(4.9,5.1,t)),z=0,flip=False,rate=30)
    for i in range(5):s.put('sulphur-butterfly',2200+i*70,900,10,f=lambda t:dict(show=False)) if 0 else None
    s.put('ostrich',0,Y+20,1420,f=lambda t:dict(x=path([(7.0,-700),(9.3,1130),(10.4,1130)],t)[0],y=-26*abs(sin(t*9))*(t<9.2),turn=2.5*sin(t*9)*(t<9.2)),parts=dict(head=lambda t:-6*ss(9.4,9.6,t)+6*ss(9.9,10.1,t)*1.6,tail=lambda t:7*sin(t*12)),z=4,rate=30,name='other')
    s.cam=lambda t:(1440-60*ss(2,4,t),mix(1080,1130,ss(3.4,4.8,t))-90*ss(4.6,4.95,t)+50*ss(6.6,7.6,t),mix(1.02,1.03,ss(3.4,4.8,t))-.08*ss(6.4,7.4,t));s.save()
@shot
def portrait_sneeze():
    s=Shot('portrait-sneeze',9.6,.9,(61,72));s.bg('parlor',quiet=True,depth=1,scale=2.9);bgmove(s,-900,900)
    fr=bgpic('parlor').crop((1400,300,2100,900)).resize((800,686));a=[(92,161),(453,131),(478,579),(124,583)];c=[(123,189),(424,163),(446,548),(146,554)]
    ring=cutpoly(cutpoly(fr,a),c,True);sz=5.0;big=ring;X,Y=1440,1130;H=2050;K=H/452
    im=flat('ruff-man');w=300;m=im.resize((w,round(w*im.height/im.width)));base=Image.new('RGBA',(800,686));base.paste((236,236,236,255),(0,0,800,686));base=cutpoly(base,c)
    man=Image.new('RGBA',(800,686));man.alpha_composite(m,(135,225));man=cutpoly(man,c)
    q=[8.0][0];sn=5.3;inh=lambda t:ss(3.0,4.9,t)*(1-ss(sn-.03,sn+.04,t))
    f=lambda t:dict(turn=5*spring(t-sn,1.1,1.1)+10*ss(sn+.0,sn+.1,t)*math.exp(-1.0*max(0,t-sn))*0-7*ss(7.3,7.6,t),y=0)
    pic(s,'frame',[('back',base,(285,150),1),('man',man,(290,500),2,'back'),('rim',ring,(285,150),5,'back')],x=X,y=Y,h=H,pivot='mid',f=f,parts=dict(man=dict(f=lambda t:dict(turn=0,move=(0,0),show=False),rate=30)),z=2,rate=30)
    s.put('ruff-man',X-30,Y+840,1560,'foot',f=lambda t:(lambda d:dict(turn=d['turn']+4*sin(t*15)*inh(t)*ss(4,4.9,t)-5*inh(t),y=-40*inh(t)+90*pulse(t,sn,3),s=1+.05*inh(t)+.3*pulse(t,sn,2.6)))(f(t)),parts=dict(jaw=lambda t:dict(turn=5*inh(t),move=(0,28*inh(t)+70*pulse(t,sn,4)))),z=3,rate=30)
    s.put('housefly' if os.path.exists(A+'housefly') else 'honeybee',X,Y,210,'mid',f=lambda t:(lambda p:dict(x=p[0]+18*sin(11*t)*(t<2.6),y=p[1]+16*sin(17*t)*(t<2.6),turn=20*sin(3*t)*(t<2.6)+900*max(0,t-sn)))(path([(0,1500,-900),(1.2,500,-500),(2.0,-300,-300),(2.7,40,60),(sn,50,20),(sn+.45,-2300,900)],t)),z=6,rate=30)
    r=random.Random(8)
    for i in range(14):puff(s,'photo-smoke-billow' if i%2 else 'photo-cloud-big',sn+.015*i,X+r.uniform(-100,100),Y+380,360,r.uniform(-1900,1900),r.uniform(100,900),1.1,1.5,z=7,spin=r.uniform(-60,60),flip=i%3==0)
    s.put('candlestick' if os.path.exists(A+'candlestick') else 'teapot',2560,2250,700,f=lambda t:dict(turn=60*ss(sn+.1,sn+.5,t),x=700*ss(sn+.1,sn+.6,t)),z=8,rate=30)
    s.cam=lambda t:(1440+25*pulse(t,sn,3)*sin(t*70),1080+25*pulse(t,sn,3)*sin(t*80),1.0+.14*ss(2.8,5.1,t)-.14*ss(sn,sn+.15,t));s.save()

@shot
def city_octopus():
    s=Shot('city-octopus',10.4,.5,(29,88));b=60/88;s.bg('city-dusk',quiet=False,depth=.5,scale=1.15);lift=lambda im:im.convert('L').point(lambda v:int(min(255,34+232*(v/255)**.62))).convert('RGBA')
    c=lift(bgpic('city-dusk'));w,h=c.size;k=w/800
    pic(s,'back',[('b',c,(w/2,h/2),0)],x=1440,y=1080,h=2160*1.15,pivot='mid',z=-49,depth=.5,rate=15)
    sky=[(0,0),(0,232),(80,245),(84,198),(108,196),(110,124),(148,124),(149,222),(188,220),(189,262),(225,234),(250,232),(249,118),(258,95),(272,95),(288,120),(289,270),(308,268),(308,134),(335,134),(336,296),(344,296),(344,200),(372,200),(400,215),(430,200),(456,200),(456,262),(472,262),(474,195),(498,193),(503,206),(522,206),(522,139),(565,139),(566,186),(600,195),(604,108),(618,90),(629,72),(641,90),(656,108),(658,252),(685,238),(720,228),(755,236),(788,236),(789,210),(800,209),(800,0)]
    front=cutpoly(c,[(x*k,y*k) for x,y in sky],True)
    q=list(s.cast[0]['_']);s.put('photo-moon-full',430,420,330,'mid',z=-60,depth=.3)
    # the skyline in front of the octopus
    pic(s,'skyline',[('city',front,(w/2,h),0)],x=q[0],y=q[1]+(h-h/2)*1.15*(2880/w) ,h=(front.getbbox()[3]-front.getbbox()[1])*1.15*2880/w,pivot='foot',f=lambda t:dict(sy=1-.03*pulse(t,3*b,5)-.04*pulse(t,4*b,5)-.05*pulse(t,5*b,5)-.05*pulse(t,6*b,4)),z=2,depth=.5,rate=30)
    Y=lambda t:path([(0,1500),(3*b,1350),(4*b,1050),(5*b,760),(6*b,430),(8.8,430),(10.4,1500)],t)[0]
    grab=ss
    s.put('octopus',1640,930,1950,'mid',f=lambda t:dict(y=Y(t)-560-120*ss(6.1,6.9,t)*(1-ss(8.6,9,t)),turn=5*sin(t*1.7)-6*ss(6.1,6.9,t)*(1-ss(8.6,9,t)),sy=1+.03*sin(t*4)),parts={f'arm_{i}':(lambda i:lambda t:8*sin(t*2.6+i*1.1))(i) for i in range(1,9)},z=1,depth=.45,rate=30)
    def ship(t):
        x=-1650+330*t if t<6.6 else -1650+330*6.6;u=ss(6.6,7.0,t);v=ss(7.6,9.4,t)
        return dict(x=x+30*sin(t*23)*u*(1-v),y=20*sin(t*1.4)+90*u+1300*v,turn=-2+18*sin(t*14)*u*(1-v)+20*v)
    g=lambda t:ss(5.6,6.6,t)*(1-ss(8.2,9.4,t))
    s.put('streetcar',2230,1780,430,f=lambda t:dict(x=path([(2.6,-3200),(5.9,-60),(6.5,-60)],t)[0],y=-980*ss(6.5,7.6,t)+1500*ss(8.4,9.6,t),turn=5*sin(t*4)*ss(6.6,7,t)+6*sin(t*13)*ss(6.6,7,t)),z=5,rate=30)
    ap=next(p for p in rigof('octopus') if p['name']=='arm_3');ai=Image.open(f"{A}octopus/{ap['file']}").convert('RGBA').crop((4,4,305,311));fr=cutpoly(ai,[(0,95),(78,95),(62,170),(66,260),(110,300),(110,311),(0,311)])
    car_=lambda t:(2170-60+30*0,1780-215-980*ss(6.5,7.6,t)+1500*ss(8.4,9.6,t))
    AF=lambda t:dict(x=1500*(1-ss(5.5,6.45,t))+10*sin(t*3),y=-980*ss(6.5,7.6,t)+1500*ss(8.4,9.6,t),turn=30*(1-ss(5.9,6.5,t))+5*sin(t*4)*ss(6.6,7,t),show=t>5.4)
    K=4.6;ox,oy=car_(0);pc=(115,205)
    for nm,im,z in(('armb',ai,4),('armf',fr,6)):
        bb=im.getbbox();pic(s,nm,[('a',im,pc,0)],x=ox,y=oy,h=(bb[3]-bb[1])*K,pivot=((pc[0]-bb[0])/(bb[2]-bb[0]),(pc[1]-bb[1])/(bb[3]-bb[1])),f=AF,z=z,rate=30)
    s.put('dirigible',1440,430,300,'mid',f=ship,z=1,name='ship',depth=.45,rate=30)
    s.put('photo-smoke-bank',1440,2230,640,z=6,depth=1.2,f=lambda t:dict(x=60*sin(t*.4)),quiet=False) if 0 else None
    s.cam=lambda t:(1440+12*sum(pulse(t,j*b,5) for j in(3,4,5,6))*sin(t*70),1080-60*ss(3,6,t)+10*sum(pulse(t,j*b,5) for j in(3,4,5,6))*sin(t*90),1.02+.16*ss(4.6,7,t)*(1-ss(8.6,9.8,t)));s.save()

@shot
def cat_street():
    s=Shot('cat-street',10,.92,(51,96));s.bg('main-street',quiet=False,depth=1,scale=1.15);c=bgpic('main-street').convert('RGBA');w,h=c.size;k=w/800
    q=list(s.cast[-1]['_']);front=cutpoly(c,[(0,0),(0,118),(5,116),(443,117),(443,328),(628,328),(630,322),(590,322),(640,284),(800,282),(800,0)][:0] or [(x*k,y*k) for x,y in ((0,0),(0,117),(443,117),(443,328),(585,328),(648,284),(800,282),(800,0))],True);sc=1.15*2880/w
    pic(s,'street',[('street',front,(w/2,h),0)],x=q[0],y=q[1]+h/2*sc,h=(front.getbbox()[3]-front.getbbox()[1])*sc,pivot='foot',f=lambda t:{},z=2,depth=1,rate=15)
    car=lambda t:path([(0,-1700),(1.0,-1500),(5.2,900),(5.7,980),(8.0,980),(10,1100)],t)[0]
    P=8.0;fol=lambda t:clamp(car(t)/900,-1,1)
    rise=lambda t:ss(1.6,3.4,t)*(1-ss(9.2,9.9,t))
    s.put('cat-face-black',2170,1080,1230,'mid',f=lambda t:dict(x=50*fol(t),y=1300-1530*rise(t)+40*ss(5.9,7.6,t),turn=7*fol(t)+2.5*sin(t*10)*ss(6.8,7.7,t)*(t<P)),parts=dict(ear_left=lambda t:5*sin(t*9)*(sin(t*2)>.2),ear_right=lambda t:-5*sin(t*8)*(sin(t*2.3)>.3)),z=1,depth=1,rate=30)
    s.put('streetcar',1440,2070,760,f=lambda t:dict(x=car(t),y=-9*abs(sin(t*11))*(t<5.2)-(1500*ss(P+.35,P+1.0,t)),turn=1.0*sin(t*11)*(t<5.4)+3*sin(t*31)*ss(6.6,7.6,t)*(t<P)-16*ss(P+.35,P+.9,t),show=t<P+1.3),z=4,rate=30)
    paw=A+'cat-paw'
    s.put('photo-smoke-low',2420,2080,220,'foot',f=lambda t:dict(s=.3+1.2*ss(P+.4,P+.9,t),show=P+.4<t<P+1.6),z=5,rate=30)
    s.put('gentleman',620,2100,800,f=lambda t:dict(turn=-6*ss(8.4,8.8,t)+sin(t*2)),parts=dict(head=lambda t:7*sin(t*1.4)),z=5,rate=30)
    s.cam=lambda t:(1440+120*ss(2,5,t),1080-20*ss(2,5,t),1.03+.12*ss(5.6,7.8,t)-.1*ss(8.3,8.9,t));s.save()

@shot
def trombone_moon():
    s=Shot('trombone-moon',9.8,.14,(66,92));b=60/92;s.bg('night-stars',quiet=False,depth=.15,scale=1.2)
    f=flat('trombone-man');cut=[(492,185),(960,185),(960,300),(492,300)];sl=cutpoly(f,cut);bd=cutpoly(f,cut,True);bb=f.getbbox();k=1150/(bb[3]-bb[1])
    hits=[(1.2,120),(2.5,330),(3.8,700),(5.4,1290)]
    ext=lambda t:sum(d*(ss(a,a+.18,t)-ss(a+.65,a+.95,t)) for a,d in hits)
    lean=lambda t:-17-1.6*sin(pi*t/b)-3*ext(t)/1300
    fm=lambda t:dict(turn=lean(t),y=-14*abs(sin(pi*t/b))-16*ext(t)/1300,sy=1+.03*sin(pi*t/b))
    pic(s,'man',[('body',bd,(200,480),4),('tube',sl,(492,240),0,'body'),('slide',sl,(492,240),1,'body'),('mid',sl,(492,240),2,'body'),('near',sl,(492,240),3,'body')],x=560,y=2200,h=1150,pivot=(.18,1),f=fm,parts=dict(tube=lambda t:0,slide=dict(f=lambda t:dict(move=(ext(t)/k,ext(t)/k*.095)),rate=30),mid=dict(f=lambda t:dict(move=(ext(t)/k*.66,ext(t)/k*.063)),rate=30),near=dict(f=lambda t:dict(move=(ext(t)/k*.33,ext(t)/k*.031)),rate=30)),z=5,rate=30)
    im=flat('moon-face');hit=5.55
    mo=lambda t:dict(turn=4*sin(t)-10*ss(4.4,5.2,t)*(1-ss(hit,hit+.05,t))+(720*(t-hit)*math.exp(-.35*(t-hit)) if t>hit else 0),x=(620*(1-math.exp(-1.5*(t-hit))) if t>hit else 0),y=(-420*(t-hit)+560*(t-hit)**2 if t>hit else 14*sin(t*1.3)))
    s.put('moon-face',2330,700,860,'mid',f=mo,z=2,depth=1,rate=30)
    for i in range(12):s.put('star-shaded',2050+60*(i%5),800,130,'mid',f=(lambda i:lambda t:(lambda u:dict(x=900*cos(i*.52)*u,y=900*sin(i*.52)*u+500*u*u,turn=300*u,s=1-.4*u,show=t>hit and u<1.6))(max(0,t-hit)))(i),z=6,rate=30)
    for j,(a,d) in enumerate(hits):
        for i in range(3):s.put(('music-scrap','music-scrap-two')[i%2],1500,1250,190,'mid',f=(lambda a,i:lambda t:(lambda u:dict(x=(-60+130*i)*u,y=-520*u+40*sin(6*u+i),turn=-20+20*i+15*sin(5*u),s=min(1,.1+3*u)*(1-ss(1.3,1.7,u))+.01,show=0<=t-a<1.7))(max(0,t-a)))(a+.08*i,i),z=3,rate=30)
    # the owl takes the empty place
    s.put('small-owl',2330,700,560,'mid',f=lambda t:dict(y=mix(-1500,0,1-(1-lin(7.4,8.3,t))**2)+20*sin(t*1.3),turn=5*spring(t-8.3,2,3),show=t>7.3),parts=dict(head=lambda t:5*sin(t*3)),z=2,rate=30)
    s.put('photo-pine-tops',800,2420,640,z=8,depth=1.2);s.put('photo-pine-tops',2250,2440,640,z=9,depth=1.2,flip=True,name='pines')
    s.cam=lambda t:(1440,1080,1.02+.05*ss(4,5.4,t)-.05*ss(hit,hit+.2,t));s.save()

@shot
def balloon_head():
    s=Shot('balloon-head',9.8,.9,(83,76));s.bg('schoolroom',quiet=True,depth=.4,scale=1.15);n='graduate'
    X,Y,H=1150,2120,1380;go=5.0;f=lambda t:dict(turn=1.2*sin(t*2)+1.6*sin(t*27)*ss(2.6,go,t)*(t<go)+3*spring(t-go,2,2.5),sy=1-.03*ss(4.3,go,t)*(t<go)+.03*spring(t-go,2,3))
    s.put(n,X,Y,H,f=f,parts=dict(head=lambda t:dict(show=False)),z=2,rate=30);G=att(X,Y,H,'foot',n,'head',f);pu=[1.2,2.1,3.0,3.9]
    size=lambda t:1+sum(.5*(ss(a,a+.14,t)+.12*spring(t-a-.14,3,4)) for a in pu)
    def hd(t):
        x,y,k,a=G(min(t,go));u=max(0,t-go)
        return x+40*sin(1.6*u)+230*u*.55,y-60*u-150*u*u*.75+(0),k*size(t),a+5*sin(t*4)+14*sin(1.6*u)*(u>0)
    loose(s,'head',n,'head',hd,4)
    for i,a in enumerate(pu):
        for j in range(2):puff(s,'photo-smoke-billow',a,X+170+80*j,Y-H+260,150,300+180*j,-90,.7,1,z=3,flip=j==1)
    s.put('butterfly',0,0,330,'mid',f=lambda t:(lambda p:dict(s=1+.6*(ss(9.0,9.15,t)+.15*spring(t-9.15,3,4)),x=p[0]+30*sin(7*t),y=p[1]+40*sin(9*t),show=t>6.4))(path([(6.4,3200,900),(8.2,1350,480),(8.7,X+40,Y-H+150),(9.8,X+40,Y-H+150)],t)),parts=dict(wing_left=flap(.35,6),wing_right=flap(.35,6)),z=5,rate=30)
    s.put('schoolgirl' if os.path.exists(A+'schoolgirl') else 'curtsy-girl',2330,2130,1000,f=lambda t:(lambda d:dict(turn=sin(t*2.2)-5*spring(t-go,1.5,1.5),sy=1-.2*d,sx=1+.1*d,y=-150*sin(pi*lin(go+.05,go+.5,t))))(max([ss(a-.3,a-.05,t)*(1-ss(a+.05,a+.3,t)) for a in pu+[9.0]])),z=6,rate=30)
    s.cam=lambda t:(1440,mix(1080,1020,ss(1,4,t)),1.03+.05*ss(1,4.4,t)-.05*ss(go,go+1,t));s.save()

@shot
def drum_bounce():
    b=60/108;s=Shot('drum-bounce',18*b,.86,(15,108));s.bg('sky-cloud',quiet=True,depth=.2,scale=1.3)
    last=14;P=lambda q,ph:((q+ph)%2)/2;W0=[('acrobat',880,700,0,520),('unicyclist',1440,820,1,330),('harlequin',1990,820,0,600)]
    dent=lambda t:sum(pulse(t,j*b,9) for j in range(0,last+1))*.6+1.7*pulse(t,last*b,5)
    dr=flat('snare-drum');el=[(478+392*cos(i*pi/24),398+342*sin(i*pi/24)) for i in range(48)];skin=cutpoly(dr,el);al=skin.getchannel('A');deep=skin.convert('L').point(lambda v:int(v*.28)).convert('RGBA');deep.putalpha(al)
    pic(s,'drum',[('case',dr,(478,1000),0),('deep',deep,(478,398),1,'case'),('skin',skin,(478,410),2,'case')],x=1440,y=2650,h=1720,f=lambda t:dict(sy=1-.03*dent(t),y=30*pulse(t,last*b,4)),parts=dict(skin=dict(f=lambda t:dict(scale=(1-.05*min(1.9,dent(t)),1-.11*min(1.9,dent(t))),move=(0,26*dent(t))),rate=30)),z=2,rate=30);top=1290
    for i,(n,x,h,ph,up) in enumerate(W0):
        def f(t,ph=ph,up=up,i=i):
            q=t/b
            if q<last:
                u=P(q,ph);yy=-up*4*u*(1-u);sq=max(0,1-u/.12)+max(0,(u-.92)/.08);n_=int((q+ph)//2);tw=(360 if i==1 else -360)*ss(.15,.85,u)*(n_%2==1)
                return dict(y=yy+70*sq,sy=1-.2*sq,sx=1+.1*sq,turn=tw+5*sin(q*2))
            u=(q-last)*b;return dict(x=(i-1)*900*u,y=-2700*u+300*u*u,turn=(i-1)*300*u+90*u)
        s.put(n,x,top+[90,150,90][i],h,f=f,z=3,rate=30)
    # an elephant wants a turn
    fall=lambda t:path([((last-2.2)*b,-2600),(last*b,0),(20*b,0)],t)[0]
    s.put('elephant',1440,top+240,1150,f=lambda t:(lambda u:dict(y=-2600*(1-u*u) if t<last*b else -90*abs(sin((t-last*b)*7))*math.exp(-3*(t-last*b)),sy=1-.14*pulse(t,last*b,5),sx=1+.09*pulse(t,last*b,5),turn=6*sin(t*6)*(t<last*b),show=t/b>last-2.3))(lin((last-1.8)*b,last*b,t)),z=4,rate=30)
    s.put('photo-smoke-low',1440,top+260,230,'foot',f=lambda t:dict(s=.5+2.2*ss(last*b,last*b+.7,t),show=last*b<t<last*b+1.0),z=1,rate=30)
    s.put('parasol' if os.path.exists(A+'parasol') else 'parachutist',2350,900,560,'mid',f=lambda t:dict(y=-1500+520*max(0,t-15.6*b),turn=8*sin(t*2),show=t>15.4*b),z=5,rate=30)
    s.cam=lambda t:(1440+22*pulse(t,last*b,3)*sin(t*70),1080-130*(1-ss(0,1.6,t))*0+22*pulse(t,last*b,3)*sin(t*85),1.02+.0*t);s.save()
@shot
def mouth_ball():
    b=60/84;s=Shot('mouth-ball',15*b,.12,(38,84));s.bg('stage',quiet=False,depth=.4,scale=1.5)
    # the mouth is the ballroom: 1 = open, .1 = closed
    op=lambda t:mix(.16,1,ss(.2,1.2,t)+.08*spring(t-1.2,2,3))*(1-.84*ss(7*b,7.3*b,t))+.84*ss(9.2*b,9.8*b,t)
    chew=lambda t:sum(pulse(t,q*b,7) for q in(7.9,8.4,8.9))
    M=lambda t:dict(sy=clamp(op(t)+.13*chew(t),.12,1.1),sx=1.16-.16*op(t)+.05*chew(t),turn=1.5*sin(pi*t/b/2)+4*chew(t)*sin(t*20))
    s.put('open-mouth',1440,1080,2150,'mid',f=M,z=1,rate=30)
    vis=lambda t:op(t)>.55
    s.put('harlequin-dancers',1440,1640,760,f=lambda t:dict(x=190*sin(pi*t/b/3),turn=6*sin(pi*t/b),y=-34*abs(sin(pi*t/b)),sx=1 if cos(pi*t/b/3)>0 else -1,s=clamp((op(t)-.4)/.6,.02,1),show=vis(t) and t<8*b),z=2,rate=30)
    s.put('dancing-skeleton',1440,1690,680,f=lambda t:dict(x=150*sin(pi*(t-10*b)/b/2),turn=9*sin(pi*t/b),y=-50*abs(sin(pi*t/b)),s=clamp((op(t)-.4)/.6,.02,1),show=vis(t) and t>9*b),z=2,rate=30)
    for i in range(5):s.put(('music-scrap','music-scrap-two')[i%2],1440,1000,230,'mid',f=(lambda i:lambda t:(lambda u:dict(x=(-900+430*i)*u,y=-700*u+520*u*u,turn=(-1)**i*90*u,s=min(1.4,.1+2*u),show=0<=u<2 and t>9.5*b))(max(0,t-9.5*b-.05*i)))(i),z=5,rate=30)
    s.cam=lambda t:(1440,mix(1200,1080,ss(0,3,t)),mix(1.5,.98,ss(.6,3.4,t))+.03*chew(t));s.save()

@shot
def conductor_storm():
    b=60/76;s=Shot('conductor-storm',15*b,.3,(91,76));s.bg('field-clouds',quiet=False,depth=.2,scale=1.25);hit=9*b
    beats=[2,4,6,7,8];wave=lambda t:sin(pi*t/b)
    boost=lambda t:ss(0,8*b,t)
    bow=lambda t:ss(12*b,12.6*b,t)*(1-ss(13.6*b,14.3*b,t))
    f=lambda t:dict(turn=3*wave(t)*(.5+boost(t))*(1-bow(t))+24*bow(t)+14*pulse(t,hit,2)*sin(t*40),y=-24*abs(wave(t))*boost(t)-120*pulse(t,hit,3),sy=1+.04*sin(2*pi*t/b)*boost(t))
    flash=lambda t:hit<=t<hit+.75 and int((t-hit)*12)%2==0
    s.put('conductor-high',960,2130,1880,f=lambda t:dict(f(t),show=not flash(t)),parts=dict(arm=lambda t:10*sin(2*pi*t/b),arm_baton=lambda t:-10*sin(2*pi*t/b+.5),leg=lambda t:5*wave(t),head=lambda t:6*sin(pi*t/b+1)),z=4,rate=30)
    s.put('dancing-skeleton',960,2130,1350,f=lambda t:dict(y=-260+30*sin(t*50),turn=6*sin(t*44),show=flash(t)),z=5,rate=30)
    for i,q in enumerate(beats):
        X=[2350,1750,2500,2000,2300][i]
        s.put('photo-cloud-big' if i%2 else 'cloud-hollar',X,[130,60,220,20,120][i],[620,520,700,600,760][i],'mid',f=(lambda q,i:lambda t:dict(x=1900*(1-ss((q-1.2)*b,q*b,t))+18*sin(t+i),y=330*ss(12.5*b,13.2*b,t)*(1-ss(14*b,14.6*b,t)),turn=(-7+3*i)*ss(12.5*b,13.2*b,t)*(1-ss(14*b,14.6*b,t)),sy=1+.12*spring(t-q*b,3,4),show=t>(q-1.3)*b))(q,i),z=1+(i%2),rate=30,name=f'cloud{i}')
        s.put('photo-lightning',X-60,[330,260,400,220,330][i],1500,'top',f=(lambda q:lambda t:dict(show=q*b<=t<q*b+.34 and int((t-q*b)*15)!=2,sx=1 if (t-q*b)<.15 else -1))(q),z=1,rate=30,name=f'bolt{i}')
    s.put('photo-lightning',960,-350,1700,'top',f=lambda t:dict(show=flash(t) or hit<=t<hit+.2),z=6,rate=30,name='big')
    for i in range(6):puff(s,'photo-smoke-billow',hit+.7+.1*i,960+50*(i-3),500,210,60*(i-3),-260,1.5,1.2,z=7,flip=i%2==0)
    s.put('goldenrod',2550,2330,820,f=lambda t:dict(turn=3*sin(t*2)+5*boost(t)*sin(t*5)),z=9,depth=1.2)
    s.cam=lambda t:(1440+18*(sum(pulse(t,q*b,6) for q in beats)+2*pulse(t,hit,3))*sin(t*70),1080+14*(sum(pulse(t,q*b,6) for q in beats)+2*pulse(t,hit,3))*sin(t*83),1.03+.05*boost(t));s.save()

@shot
def soldier_dominoes():
    b=60/100;s=Shot('soldier-dominoes',10.8,.9,(20,100));s.bg('parlor',quiet=True,depth=.4,scale=1.25);N=5;push=2.5;d=.17
    back=5.7;fl=1960
    s.put('thumb-hand',0,fl-930,640,(1,.35),f=lambda t:dict(x=path([(0,-300),(.6,-200),(1.6,480),(2.2,400),(push,700),(3.1,1130),(3.5,1130),(4.1,-500),(7.2,-500),(7.9,430),(8.3,380),(8.6,430),(9.0,430),(9.35,-700)],t)[0],y=22*sin(t*5)*(t<2)+520*ss(8.62,8.8,t),turn=4*sin(t*3)),z=8,rate=30)
    def tilt(i,t):
        a=push+i*d;e=back+(N-1-i)*d;x=min(1,max(0,t-a)/.34)
        fall=[52,52,52,52,24][i]*x*x+3*spring(t-a-.34,3,5)*(t>a+.34);return fall*(1-ss(e,e+.22,t))-9*spring(t-e-.22,1.8,2.6)*(t>e+.22)-(lambda x:[66,60,57,54,51][i]*x*x)(lin(8.3+.05*(4-i),8.66+.05*(4-i),t))+3*spring(t-8.7-.05*(4-i),3,5)
    for i in range(N):s.put('toy-soldier',780+300*i,fl,1080,(.72,1),f=(lambda i:lambda t:dict(turn=tilt(i,t)+4*spring(t-9.87-.03*(4-i),2.2,4),y=-90*(.5+.13*i)*sin(pi*lin(9.87+.03*(4-i),10.12+.03*(4-i),t)),sy=1+.012*sin(2*pi*t/b)*(t<push)))(i),z=2+i,name=f's{i}',rate=30)
    belly=lambda t:.22*spring(t-(back-.15),1.6,2)*(t>back-.15)-.08*pulse(t,push+5*d+.2,5)
    RF=9.45;rf=lambda t:-9*ss(8.9,9.15,t)*(1-ss(9.15,9.4,t))+7*ss(9.1,9.35,t)*(1-ss(9.35,9.5,t))-58*lin(RF,RF+.42,t)**2+7*abs(spring(t-RF-.42,1.8,3.5))
    s.put('rich-man',2360,fl+20,1330,(.55,1),f=lambda t:dict(y=-34*abs(spring(t-RF-.42,1.8,4)),sx=1+belly(t)+.03*ss(4.4,back-.2,t)*(t<back-.15)-.12*ss(4.6,back-.2,t)*(1-ss(back-.15,back-.05,t)),turn=5*pulse(t,push+5*d+.2,3)-9*pulse(t,back-.1,3)+sin(t*2)*(t<8.9)+rf(t),sy=1-.5*belly(t)),z=1,rate=30)
    f0=back+N*d
    dust(s,9.87,1650,2085,200,1.7)
    s.cam=lambda t:(1440+60*ss(2.4,3.6,t)*(1-ss(6,7,t)),1130+24*pulse(t,9.87,5)*sin(t*62),1.0+.12*ss(3.4,5,t)*(1-ss(back,back+.8,t)));s.save()

@shot
def telephone_shout():
    s=Shot('telephone-shout',10.8,.9,(57,112));s.bg('brick-wall',quiet=False,depth=1,scale=1.25)
    rg=lambda t:sum(ss(a,a+.05,t)*(1-ss(a+.55,a+.65,t)) for a in(.5,1.5,2.5));X,Y=980,1080;sh=4.6;en=7.6
    out=lambda t:ss(sh-.05,sh+.18,t)*(1-ss(en,en+.2,t));talk=lambda t:out(t)*(.55+.45*abs(sin(t*11)))
    s.put('wall-telephone',X,Y,1650,'mid',f=lambda t:dict(turn=5*sin(t*62)*rg(t)+3*sin(t*50)*out(t)-4*ss(4.0,4.5,t)*(t<sh),x=10*sin(t*71)*rg(t),sx=1+.1*ss(3.9,4.5,t)*(t<sh),sy=1-.08*ss(3.9,4.5,t)*(t<sh)+.06*spring(t-sh,3,3)),z=2,rate=30)
    s.put('open-mouth',X+130,Y-190,980,'mid',f=lambda t:dict(s=max(.01,out(t)*(1+.12*spring(t-sh-.18,2.4,3))),sy=.35+.65*talk(t),x=170*out(t),turn=8*sin(t*13)*out(t),show=out(t)>.02),z=5,rate=30)
    blow=lambda t:out(t)*(1+.3*sin(t*17))
    s.put('horrified-man',2230,2120,1500,(.5,1),f=lambda t:(dict(x=mix(1000,0,ss(2.4,3.6,t))+130*blow(t)+2600*max(0,t-5.7)**2,turn=2.5*sin(t*12)*(2.4<t<3.6)+15*blow(t)+260*max(0,t-5.7),y=-16*abs(sin(t*12))*(2.4<t<3.6)-900*max(0,t-5.7)) if t<7 else dict(x=mix(-3400,0,ss(8.2,9.0,t)),y=-1500-60*sin(pi*lin(8.2,9.0,t))+40*pulse(t,9.0,5),turn=180+14*(1-ss(8.6,9.0,t))+7*spring(t-9.0,1.6,2.2))),z=3,rate=30,flip=False)
    r=random.Random(4)
    for i in range(18):leaf(s,LV[(i*5)%14],X+300,Y-190,200,(lambda a,v,g:lambda t:(lambda u:dict(x=v*u,y=g*u+60*sin(8*u),turn=500*u,show=0<=t-a<2 and a<en))(max(0,t-a)))(sh+.1+i*.16,r.uniform(1300,2100),r.uniform(-650,700)),z=6)
    for i in range(3):s.put(('music-scrap','music-scrap-two')[i%2],X+300,Y-190,280,'mid',f=(lambda a,i:lambda t:(lambda u:dict(x=1500*u,y=(-300+300*i)*u,turn=200*u,s=min(1,.1+3*u),show=0<=t-a<2))(max(0,t-a)))(sh+.3+i*.8,i),z=6,rate=30)
    s.put('butterfly',X+230,Y-190,200,'mid',f=lambda t:(lambda u:dict(x=330*u,y=-60*sin(3*u)-90*u,s=min(1,.1+2*u),turn=10*sin(4*u),show=t>8.2))(max(0,t-8.2)),parts=dict(wing_left=flap(.3,6),wing_right=flap(.3,6)),z=7,rate=30)
    s.cam=lambda t:(mix(1150,1440,ss(1.8,3.4,t))+20*out(t)*sin(t*60),1080+16*out(t)*sin(t*75),mix(1.3,1.02,ss(1.8,3.4,t)));s.save()

@shot
def armor_guest():
    s=Shot('armor-guest',9.3,.24,(72,70));s.bg('parlor-night',quiet=False,depth=.4,scale=1.3)
    X,Y,H=1500,2720,2500;pk=9.35;jig=lambda t:ss(1.4,1.6,t)*(1-ss(2.4,2.6,t))+1.5*ss(3.3,3.5,t)*(1-ss(4.7,4.9,t))
    f=lambda t:dict(turn=1.6*sin(t*24)*jig(t)+2*spring(t-8.75,2,2.5),y=-9*abs(sin(t*24))*jig(t),sy=1-.03*pulse(t,8.7,4)-.03*pulse(t,pk+.75,4))
    n='suit-of-armor';s.put(n,X,Y,H,f=f,parts=dict(head=lambda t:dict(show=False)),z=2,rate=30);G=att(X,Y,H,'foot',n,'head',f)
    up=lambda t:.18*abs(sin(t*12))*jig(t)+ss(5.0,5.5,t)*(1-ss(8.5,8.7,t))+.52*ss(pk,pk+.14,t)*(1-ss(pk+.62,pk+.75,t))+.05*pulse(t,8.7,5)*0
    loose(s,'helm',n,'head',lambda t:(lambda q:(q[0]+30*up(t),q[1]-690*up(t),q[2],q[3]+4*sin(t*20)*jig(t)-14*ss(5,5.5,t)*(1-ss(8.5,8.7,t))))(G(t)),5)
    g=G(0)
    s.put('fox-face-front',g[0]+20,g[1]+250,760,'foot',f=lambda t:dict(y=0 if False else 80*ss(pk-.05,pk+.1,t)-900*ss(pk-.3,pk-.05,t)*0+900*ss(pk+.55,pk+.7,t)+(-900 if t>8.9 else 0)+900*(1-ss(5.0,5.45,t))-50*spring(t-5.45,2,3)+900*ss(8.35,8.6,t),x=26*sin(t*2.4),turn=-8*ss(6.0,6.3,t)*(1-ss(7,7.2,t))+9*ss(7,7.3,t)*(1-ss(8,8.2,t)),show=4.9<t<8.7 or pk-.05<t<pk+.72),z=1,rate=30)
    s.cam=lambda t:(1440+60*ss(1,3,t),mix(1080,760,ss(.6,3.2,t))-170*ss(5,5.6,t)*(1-ss(8.6,9,t)),mix(1.0,1.36,ss(.6,3.4,t))-.06*ss(5,5.6,t));early(s,1.15);s.save()
@shot
def clock_slap():
    s=Shot('clock-slap',10.8,.22,(47,120));s.bg('parlor-night',quiet=False,depth=.4,scale=1.4);X,Y,H=1440,1930,1450;k=H/1240
    ring=lambda t:ss(1.6,1.7,t)*(t<3.6)+1.25*ss(6.9,7.0,t)*(t<8.3)+.45*ss(10.2,10.25,t);hit=3.6;flat_=lambda t:ss(hit,hit+.05,t)*(1-ss(5.2,5.3,t))
    sl=8.55;ho=lambda t:-430*sin(pi*lin(8.2,8.6,t))-820*sin(pi*lin(9.3,9.9,t))-150*ss(9.3,9.9,t)+60*pulse(t,9.9,6)
    f=lambda t:dict(turn=8*sin(t*47)*ring(t)+3*sin(t*3)*(5.3<t<6.9)+14*sin(pi*lin(8.2,8.6,t))-10*sin(pi*lin(9.3,9.9,t))+3*sin(t*9)*(t>10),y=-110*abs(sin(t*13))*ring(t)+ho(t),x=30*sin(t*31)*ring(t)+830*ss(8.2,8.6,t)-1230*ss(9.3,9.9,t),sy=1-.8*flat_(t)+.22*spring(t-5.3,2.6,2.4),sx=1+.42*flat_(t)-.12*spring(t-5.3,2.6,2.4))
    s.put('clock-face',X,Y,H,f=f,z=2,rate=30)
    C=(X,Y-(1252-746)*k)
    def hand(rig,len_,a,z,nm,piv):
        def g(t):
            d=f(t);q=math.radians(d['turn']);dy=(C[1]-Y)*d['sy'];return dict(x=d['x']-dy*sin(q),y=d['y']+dy*cos(q)-(C[1]-Y),turn=d['turn']+a(t),s=1-.35*flat_(t))
        s.put(rig,C[0],C[1],len_,piv,f=g,z=z,name=nm,rate=30)
    sp=lambda t:ss(5.3,5.5,t)*(-900*(min(t,6.9)-5.3))
    hand('clock-hand-long',190,lambda t:-104+6*int(t*2)+sp(t),4,'long',(.12,.25))
    hand('clock-hand-short',165,lambda t:150+int(t*2)+sp(t)*.4,3,'short',(.87,.32))
    fy=lambda t:path([(0,-2600),(2.9,-2600),(3.25,-1750),(3.42,-1800),(hit,0),(4.4,0),(5.15,-140),(5.3,-300),(5.5,-2600),(7.6,-2600),(8.1,-1750),(8.25,-1800),(8.55,140),(10.8,140)],t)[0]
    s.put('open-hand',X,Y-230,1750,'top',f=lambda t:dict(show=t<9.55,y=fy(t),x=-480*ss(7.5,7.6,t),turn=180+3*sin(t*4)*(t<3)+(6*sin(t*34)*math.exp(-3*(t-9.9)) if t>9.9 else 0)),z=6,rate=30)
    s.put('open-hand',X,Y-230,1750,'top',f=lambda t:dict(show=t>=9.55,y=fy(t),x=-480*ss(7.5,7.6,t),turn=180+3*sin(t*4)*(t<3)+(6*sin(t*34)*math.exp(-3*(t-9.9)) if t>9.9 else 0)),z=1,name='under',rate=30)
    for i in range(6):puff(s,'photo-smoke-billow',hit,X+100*(i-2.5),Y-20,230,520*(i-2.5),-120,.9,1.2,z=7,flip=i%2==0)
    dust(s,8.57,X-480,Y+40,190,1.4)
    s.cam=lambda t:(1440+20*(pulse(t,hit,4)+pulse(t,8.55,4)+.6*pulse(t,9.9,4))*sin(t*80),1080+20*(pulse(t,hit,4)+pulse(t,8.55,4)+.6*pulse(t,9.9,4))*sin(t*70),1.02+.06*ss(0,3,t)-.04*ss(7,8,t));s.save()

@shot
def piano_float():
    s=Shot('piano-float',10.4,.9,(68,72));s.bg('main-street',quiet=False,depth=.4,scale=1.15);dr=7.0
    up=lambda t:path([(0,0),(1.3,0),(1.7,20),(3.2,-420),(4.2,-380),(5.4,-760),(6.6,-740),(dr,-790),(dr+.3,-250),(10,-250)],t)[0]
    DR=lambda t:750*max(0,t-8.7)**2;CX=lambda t:path([(0,2600),(4.2,2600),(5.8,40),(10.4,40)],t)[0]
    s.put('touring-car',1990,2020,700,f=lambda t:dict(x=CX(t)+DR(t),y=-7*abs(sin(t*18))*(4.2<t<5.8 or t>8.7),sy=1-.52*ss(dr+.2,dr+.32,t)+.1*spring(t-dr-.32,3,3),sx=1+.16*ss(dr+.2,dr+.32,t),turn=1.2*sin(t*23)*(t>8.7)),z=2,rate=30,flip=False);dust(s,dr+.3,1990,2040,260,1.8,z=6);dust(s,8.75,1700,2040,200,1,z=6)
    w=lambda t:ss(1.2,2,t)*(t<dr)
    s.put('grand-piano',1990,1990,1180,f=lambda t:dict(y=up(t)+22*sin(t*2.4)*w(t)*ss(2,3,t),x=30*sin(t*1.7)*w(t)+DR(t),turn=5*sin(t*1.9)*w(t)+3*spring(t-dr-.32,3,4),sy=1-.12*pulse(t,dr+.32,5),sx=1+.07*pulse(t,dr+.32,5)),z=3,rate=30)
    mag=lambda t:dict(turn=-4*ss(1,2,t)*(t<dr)+3*sin(t*2)*w(t)+10*pulse(t,dr+.32,2.5),y=-230*sin(pi*lin(dr+.34,dr+.85,t)))
    s.put('magician',610,2330,1500,f=mag,parts=dict(arm=lambda t:-10*ss(1.2,3,t)*(t<dr)+5*sin(t*7)*w(t),arm_low=lambda t:-8*ss(1.4,3,t)*(t<dr)+5*sin(t*7+1)*w(t),head=lambda t:-6*ss(2,3,t)*(t<dr-.8)+5*ss(6.2,6.5,t)*(t<dr)+6*ss(8,8.3,t)),z=5,rate=30)
    s.put('butterfly-dark',0,0,300,'mid',f=lambda t:(lambda p:dict(x=p[0]+30*sin(8*t)*(t<6.3),y=p[1]+40*sin(10*t)*(t<6.3)+(up(t)+740)*(6.4<t<dr),show=t<dr+.03 or t>7.6))(path([(3.8,3100,500),(5.4,2300,250),(6.4,1950,200),(dr,1950,200),(7.6,1950,500),(8.6,1200,520),(9.2,820,770),(10,800,770)],t)),parts=dict(lwing=flap(.35,6),rwing=flap(.35,6)),z=6,rate=30)
    for i in range(5):s.put(('music-scrap','music-scrap-two')[i%2],1900,1300,230,'mid',f=(lambda i:lambda t:(lambda u:dict(x=(-700+350*i)*u,y=-1500*u+1100*u*u,turn=250*u*(-1)**i,show=0<u<2.4))(max(0,t-dr-.33)))(i),z=7,rate=30)
    s.cam=lambda t:(1440+24*pulse(t,dr+.32,3)*sin(t*75),1080+30*pulse(t,dr+.32,3)*sin(t*66)-60*ss(3,5,t)*(1-ss(dr,dr+.3,t)),1.03);s.save()

@shot
def gramophone_gulp():
    s=Shot('gramophone-gulp',10.4,.9,(33,96));b=60/96;s.bg('hay-field',quiet=False,depth=.4,scale=1.3);hx,hy=1480,960
    inh=lambda t:ss(4.2,4.7,t)*(1-ss(6.7,6.9,t));bp=8.3
    s.put('gramophone',1980,2060,1420,f=lambda t:dict(turn=2*sin(2*pi*t/b/2)*(t<4)-3*inh(t)+1.2*sin(t*50)*inh(t)+4*pulse(t,6.85,4)+6*spring(t-bp,2,3),sx=1+.03*abs(sin(pi*t/b))*(t<4)+.05*inh(t)+.1*spring(t-6.85,2,2)+.12*pulse(t,bp,4),sy=1-.03*abs(sin(pi*t/b))*(t<4)+.06*spring(t-6.85,2,2)),parts=dict(horn=lambda t:5*sin(2*pi*t/b/2)),z=3,rate=30)
    s.put('basset-hound',690,2080,900,f=lambda t:(lambda u:dict(x=(hx-690-150)*u**1.5,y=(hy-2080+350)*u**2-60*abs(sin(t*14))*(4.9<t<5.6),turn=-8*ss(4.7,5.3,t)*(1-u)-35*u,s=1-.86*u**1.6,sx=1+.5*sin(pi*u),show=u<1))(ss(5.5,6.75,t)**1.3),parts=dict(tail=lambda t:15*sin(2*pi*t/b)*(t<4.4)-15*ss(4.6,5,t),head=lambda t:7*sin(pi*t/b)*(t<4.4)),z=4,rate=30)
    r=random.Random(2)
    for i in range(14):
        a=4.4+i*.15;x0,y0=r.uniform(-200,700),r.uniform(100,2200)
        leaf(s,LV[(i*3)%14],0,0,210,(lambda a,x0,y0:lambda t:(lambda u:dict(x=mix(x0-500,hx-190,u**2),y=mix(y0,hy,u)+130*sin(5*u),turn=400*u,s=1-.8*u**3,show=0<u<1))(lin(a,a+.9,t)))(a,x0,y0),z=5)
    for i in range(6):s.put(('music-scrap','music-scrap-two')[i%2],hx-150,hy,230,'mid',f=(lambda a,i:lambda t:(lambda u:dict(x=-560*u,y=(-260+110*(i%4))*u+50*sin(5*u),turn=15*sin(4*u+i),s=min(1,.1+2*u)*(1-ss(1.3,1.7,u))+.01,show=0<=t-a<1.7))(max(0,t-a)))(.3+i*b,i),z=5,rate=30)
    # what comes back is not a dog
    def hen(t):
        u=max(0,t-bp);v=max(0,u-1.13)
        return dict(x=-560*min(u,1.13),y=(-500*u+980*u*u if v==0 else 686-90*abs(sin(6*v))*math.exp(-3*v)),turn=360*min(1,u/1.13),s=min(1,.2+3*u),show=t>=bp)
    s.put('hen',hx-330,hy,640,'mid',f=hen,parts=dict(head=lambda t:5*sin(t*9),tail=lambda t:4*sin(t*20)),z=6,flip=True,rate=30)
    s.cam=lambda t:(1440+60*ss(4,5,t)*(1-ss(7,8,t))+10*inh(t)*sin(t*60),1080,1.02+.08*ss(4.2,6.6,t)*(1-ss(7,8,t)));s.save()

@shot
def typewriter_bugs():
    s=Shot('typewriter-bugs',11,.9,(26,120));s.bg('cloth-check',quiet=False,depth=.6,scale=1.3);b=.25
    pg=flat('open-book').crop((96,20,590,470));ty=lambda t:.8<t<5.8
    lift=lambda t:.64*sum(ss(.8+5*b*(j+1)-.12,.8+5*b*(j+1)+.05,t) for j in range(4))
    hop=lambda t:(abs(sin(pi*(t-.8)/b)) if ty(t) else 0);X,Y=1440,2150;py=lambda t:800-235*lift(t)-60*ss(6.0,6.2,t)
    s.put('typewriter',X,Y,1200,f=lambda t:dict(y=-16*hop(t),sy=1-.018*hop(t)-.025*pulse(t,6.05,4),turn=.5*sin(t*25)*ty(t)),z=5,rate=30)
    pic(s,'page',[('p',pg,(247,0),0)],x=X-10,y=0,h=813,pivot='top',f=lambda t:dict(y=py(t),x=10*sin(t*24)*ty(t)),z=2,rate=30)
    B=[n for n in ('burying-beetle','rose-beetle','ichneumon-wasp','honeybee') if os.path.isdir(A+n)];r=random.Random(9)
    for i in range(20):
        a=.8+(i+.5)*b;c,rw=i%5,i//5;n=B[(i*7+rw)%len(B)];go=6.5+r.uniform(0,1.3);an=r.uniform(-160,-20);v=r.uniform(900,1500)
        def f(t,a=a,c=c,rw=rw,go=go,an=an,v=v):
            u=max(0,t-go);x=X-310+150*c;y=800+110-235*lift(t)-60*ss(6.0,6.2,t)+150*rw
            return dict(x=x+v*cos(math.radians(an))*u*min(1,u*2),y=y+v*sin(math.radians(an))*u*min(1,u*2),turn=8*sin(t*20+c)*(6.1<t<go)+(an+90)*ss(go,go+.25,t)+9*sin(t*30)*(t>go),s=1+.5*pulse(t,a,12)+.5*min(1,u),show=t>=a)
        s.put(n,0,0,150,'mid',f=f,z=3,rate=30,name=f'bug{i}')
    W=lambda t:path([(8.2,3100,300),(9.0,X+330,560),(9.15,X-250,640),(10.1,X+150,640),(10.35,X+190,600),(11,X+190,600)],t)
    s.put('rose-beetle',0,0,260,'mid',f=lambda t:(lambda p:dict(x=p[0],y=p[1]+20*sin(t*26)*(9.15<t<10.1)-70*sin(pi*lin(10.45,10.8,t)),turn=(-100 if t<9.1 else 90 if t<10.1 else 0)+9*sin(t*32)*(t<10.2),show=t>8.2))(W(t)),z=5,rate=30,name='writer')
    s.put('scroll-flourish',X-260,700,150,(0,.5),f=lambda t:dict(sx=max(.01,lin(9.15,10.1,t)),show=t>9.15),z=4,rate=30)
    s.cam=lambda t:(1440,1080+30*ss(6,7,t),1.06+.05*ss(1,5,t)-.07*ss(6.2,7.4,t));s.save()

@shot
def book_whale():
    s=Shot('book-whale',10.8,.16,(41,66));s.bg('stage',quiet=False,depth=.4,scale=1.4);bgmove(s,150,-330);X=1440;gy=2110;fl=.40
    bp=lambda t:.03*sin(t*30)*ss(1.0,2.2,t)*(1-ss(2.3,2.6,t))
    s.put('open-book',X,gy,2050,f=lambda t:dict(sy=fl*(.12+.88*ss(.1,.7,t))+bp(t)*.4),z=1,rate=30)
    up=lambda t,a:ss(a,a+.7,t)*(1+.12*spring(t-a-.7,1.6,1.8));sea=1890
    for i,(x,h,a,fp,z) in enumerate(((X-560,620,2.2,False,2),(X+560,620,2.5,True,2),(X-330,460,2.8,False,6),(X+330,460,3.0,True,6))):
        s.put('wave-kuniyoshi',x,sea+(0 if z==2 else 130),h,f=(lambda a,i:lambda t:dict(sy=max(.02,up(t,a)*(1+.07*sin(t*2.6+i*1.7))),x=36*sin(t*1.6+i*1.5),turn=2*sin(t*2+i),show=t>a))(a,i),z=z,flip=fp,rate=30,name=f'wave{i}')
    g=lambda t:lin(4.6,6.7,t);E=lambda t:ss(8.0,9.0,t)
    s.put('sperm-whale',X,1000,620,'mid',f=lambda t:(lambda u:dict(x=mix(-620,620,u),y=1080-4560*u*(1-u),turn=mix(-62,62,u),show=0<u<1))(g(t)) if t<7.5 else dict(x=0,y=1250-810*E(t)+22*sin(t*2.4),turn=-16+2*sin(t*2)),parts=dict(tail=lambda t:7*sin(t*7),jaw=lambda t:6*max(0,sin(t*2)),fin=lambda t:5*sin(t*6)),z=4,rate=30,flip=True)
    boat=lambda t:sum(sin(pi*lin(q,q+.6,t)) for q in(4.6,6.6))
    s.put('sailboat',X+40,1840,560,f=lambda t:dict(x=30*sin(t*1.7),y=(700*(1-ss(3.0,3.7,t))+20*sin(t*2.6)-190*boat(t))*(1-E(t))+(-610+22*sin(t*2.4))*E(t),turn=7*sin(t*1.9)+16*sin(t*7)*boat(t),s=.35+.65*ss(3.0,3.7,t),show=t>3.0),z=5,rate=30)
    for i,(x,a) in enumerate(((X-560,4.55),(X+560,6.45),(X,8.05))):s.put('splash-crown',x,1880,620,f=(lambda a:lambda t:(lambda u:dict(sy=max(.03,sin(pi*min(1,u/.9))),sx=.7+.7*u,show=0<u<.9))(max(0,t-a)))(a),z=7,rate=30,name=f'sp{i}')
    s.cam=lambda t:(1440+14*(pulse(t,6.5,4))*sin(t*70),mix(1330,1080,ss(1.8,3.4,t)),mix(1.32,1.02,ss(1.8,3.6,t)));s.save()

@shot
def scissors_moon():
    s=Shot('scissors-moon',9.8,.13,(88,80));s.bg('night-lake',quiet=False,depth=.2,scale=1.2);cut=5.2;X=1300;M='moon-face';sw=lambda t:4*sin(t*1.7)
    s.rig('thread',[('t',rect(7,1500),.9,(0,0),(3,0),0)],z=2,x=X,y=-700,f=lambda t:dict(turn=sw(t)*.5*(t<cut)+7*spring(t-cut,1.2,1),sy=1 if t<cut else .74))
    s.put(M,X,790,900,'top',f=lambda t:(lambda u:dict(x=-1490*sin(math.radians(sw(min(t,cut))*.5)),turn=sw(min(t,cut))+80*min(1,u),y=1900*u*u,show=u<1.0))(max(0,t-cut)),z=3,rate=30)
    snip=lambda t:max(abs(sin(t*7))*(t<4.2),ss(4.2,4.7,t))*(1-ss(cut-.12,cut,t))+abs(sin(t*9))*(6.9<t<9)
    sc=lambda t:(lambda p:dict(x=p[0],y=p[1]-60*abs(sin(t*7))*(t<4.2),turn=6*sin(t*7)*(t<4.2)-8*ss(cut,cut+.3,t)*(1-ss(6.6,7,t))))(path([(0,1500,-260),(1.2,1300,-260),(3.6,240,-20),(4.7,60,0),(cut+.8,130,0),(6.8,130,0),(8.6,-2300,-500)],t))
    s.put('scissors',X+470,480,700,(.42,.45),f=sc,parts=dict(blade_top=lambda t:12*snip(t)-6,handle_top=lambda t:12*snip(t)-6,blade_bottom=lambda t:-12*snip(t)+6,handle_bottom=lambda t:-12*snip(t)+6),z=6,rate=30)
    sp=[n for n in sorted(os.listdir(A)) if n.startswith('splash')][-1]
    s.put(sp,X+40,2160,900,f=lambda t:(lambda u:dict(sy=max(.03,sin(pi*min(1,u/1.1))),sx=.7+.5*u,show=0<u<1.1))(max(0,t-cut-.85)),z=5,rate=30)
    s.put(M,1500,2330,1000,'mid',f=lambda t:dict(y=600*(1-ss(8.5,9.2,t))+20*spring(t-9.2,1.5,2),turn=-8),z=8,rate=30,name='wet')
    r=random.Random(6)
    for i in range(9):s.put('star-shaded',r.uniform(200,2700),r.uniform(80,900),r.uniform(110,190),'mid',f=(lambda a:lambda t:dict(y=1500*max(0,t-a)**2,turn=200*max(0,t-a)+8*sin(t*2+a),show=t<a+1.5))(7.1+i*.16),z=1,rate=30,name=f'st{i}')
    s.cam=lambda t:(1440+16*pulse(t,cut+.9,3)*sin(t*70),1080,1.03+.09*ss(3,5,t)*(1-ss(cut,cut+.5,t)));s.save()
def roll(s,which,X,quiet=False,depth=.6,scale=1.12,y=0):
    """A tracking background: X(t) = how far it has gone (stage px, + goes right)."""
    n0=len(s.cast);far=max(abs(X(0)),abs(X(s.L)));s.scroll(which,(1 if X(s.L)>0 else -1)*far/s.L,quiet=quiet,depth=depth,scale=scale,y=y)
    for m in s.cast[n0:]:a=list(m['_']);a[4]=lambda t:dict(x=X(t));m['_']=tuple(a)
def dust(s,t0,x,y,h=200,w=1,z=7,n=2):
    for i in range(n):s.put('photo-smoke-low',x+(i-(n-1)/2)*180*w,y,h,'foot',f=(lambda d:lambda t:(lambda u:dict(x=d*420*w*u,s=(.45+1.0*u)*(1 if u<.7 else max(.05,(1.1-u)/.4)),show=0<u<1.1))(max(0,t-t0)))(-1 if i<n/2 else 1),z=z,rate=30,flip=bool(i%2))

@shot
def paperboy_race():
    s=Shot('paperboy-race',9.3,.85,(103,132));b=60/132;roll(s,'main-street',lambda t:880*t,depth=.6,scale=1.25,y=-60)
    fast=lambda t:ss(4.4,5,t);on=lambda t:ss(7.5,8.0,t);J=lambda t:sin(pi*lin(7.45,8.05,t))
    tx=lambda t:path([(0,2600),(2.3,2600),(3.9,-3000),(3.95,2600),(6.3,2600),(7.4,60),(8.4,-120),(10.4,-60)],t)[0]
    gait=lambda t,q:abs(sin(pi*t/b*q))
    # last: the snail takes him along
    sn=lambda t:path([(0,2700),(4.6,2700),(5.7,-3000),(5.75,2700),(8.9,2700),(10.35,-2300)],t)[0]
    kk=lambda t:ss(9.35,9.66,t);ld=lambda t:math.exp(-6*(t-8.05))*cos(16*(t-8.05)) if t>8.05 else 0
    s.put('paperboy',1500,2030,1300,f=lambda t:dict(x=mix(-60*fast(t)+tx(t)*on(t)*.9+60*sin(t*1.3)*(1-on(t)),sn(t)+40,kk(t)),y=mix(-70*gait(t,1)*(1-on(t))-430*on(t)-420*J(t)-26*gait(t,2)*on(t)+50*ld(t),-215,kk(t))-520*sin(pi*kk(t)),turn=5*sin(pi*t/b)*(1-on(t))-7*fast(t)*(1-on(t))+8*on(t)+16*sin(pi*kk(t))-14*(kk(t)>=1),sy=1-.05*(1-gait(t,1))*(1-on(t))-.12*ld(t)-.05*ss(9.15,9.33,t)*(t<9.36)),parts=dict(leg=lambda t:8*sin(pi*t/b*2)*(1-.7*on(t)),arm=lambda t:10*sin(pi*t/b)),z=4,rate=30)
    s.put('tortoise',1500,2070,640,f=lambda t:dict(x=tx(t),y=-22*gait(t,2),turn=2.5*sin(pi*t/b*2)+7*kk(t),sy=1-.16*ld(t)+.10*sin(pi*kk(t))),parts={**{p:(lambda i:lambda t:12*sin(t*26+i*pi/2))(i) for i,p in enumerate(('front_leg_far','front_leg','hind_leg'))},'head':lambda t:8*sin(t*13)},z=3,rate=30)
    s.put('snail-roman',1500,2110,430,f=lambda t:dict(x=sn(t),turn=2*sin(t*31),sx=1+.12*abs(sin(t*16))),parts=dict(feeler=lambda t:6*sin(t*20)),z=6,flip=True,rate=30)
    for a in (2.6,5.0,9.5):s.put('photo-smoke-low',1500,2100,200,'foot',f=(lambda a:lambda t:(lambda u:dict(x=700*u,s=.4+1.1*u,show=0<u<.8))(max(0,t-a)))(a),z=5,rate=30,name=f'd{a}')
    s.cam=lambda t:(1440,1080+14*sin(pi*t/b*2)*.5,1.04+.05*ss(6.5,8.5,t));early(s,.95);s.save()

@shot
def cabin_walk():
    s=Shot('cabin-walk',9.6,.86,(64,86));b=60/86;go=2.1;X=lambda t:-(lambda u:480*u*u if u<1 else 480+960*(u-1))(max(0,t-go));roll(s,'hay-field',lambda t:X(t)-.001*t,depth=.6,scale=1.2)
    jl=8.5;up=lambda t:ss(.8,1.5,t)+.1*spring(t-1.5,2,2.5)-.16*ss(1.8,2.0,t)*(1-ss(2.05,2.4,t))-.22*land(t,jl);w=lambda t:ss(go-.2,go+.5,t);ph=lambda t:-X(t)/345
    land=lambda t,a,k=5,f=2:math.exp(-k*(t-a))*cos(2*pi*f*(t-a)) if t>=a else 0
    sink=lambda P,W,lh:lh*.92*(1-cos(math.radians(24*sin(P))))*W
    def house(rig,nm,x,fy,H,lh,z,U,W,P,dx=lambda t:0,dy=lambda t:0,hop=60):
        for i in (0,1):
            s.put('bare-leg',x+(.10 if i else -.16)*H,fy-lh*.93,lh,(.12,.12),f=(lambda i:lambda t:dict(x=dx(t),y=dy(t)-hop*abs(cos(P(t)))*W(t)+sink(P(t),W(t),lh)+lh*.92*(1-U(t))-120*lh/900*max(0,-cos(P(t)+pi*i))*W(t),turn=24*sin(P(t)+pi*i)*W(t),sy=.12+.88*min(1,U(t)),show=U(t)>.02))(i),parts=dict(foot=(lambda i:lambda t:11*cos(P(t)+pi*i)*W(t))(i)),z=z+(2 if i else -1),name=f'{nm}leg{i}',rate=30)
        s.put(rig,x,fy-lh*.80,H,f=lambda t:dict(x=dx(t),y=dy(t)-hop*abs(cos(P(t)))*W(t)+sink(P(t),W(t),lh)+lh*.80*(1-U(t)),turn=4*sin(P(t))*W(t)+2.5*sin(t*31)*ss(.1,.35,t)*(t<1.0),sy=1+.03*sin(2*P(t))*W(t)-(.06*land(t,jl) if nm=='cabin' else .16*land(t,jl))),z=z,name=nm,rate=30)
    house('log-cabin-ink','cabin',1480,2090,980,860,4,up,w,ph,hop=0)
    P2=lambda t:t*9;jump=lambda t:lin(jl-.8,jl,t);U2=lambda t:1-.4*ss(jl-1.1,jl-.85,t)*(1-ss(jl-.8,jl-.7,t))-.88*ss(jl+.35,jl+.6,t)
    house('lean-to','small',400,2110,360,330,8,U2,lambda t:1-ss(jl-.1,jl,t),P2,dx=lambda t:mix(-900,0,ss(3.2,4.9,t))+60*sin(t*2)+(1120)*jump(t),dy=lambda t:-1410*ss(0,1,jump(t))-520*sin(pi*jump(t))+190*land(t,jl)*(t>jl)*.6,hop=34)
    for i in range(9):puff(s,'photo-smoke-billow',.9+i*1.05,1130,560,170,-330 if i>1 else -60,-190,1.6,1.2,z=2,spin=30,flip=i%2==0)
    s.put('fox-terrier',2350,2100,430,f=lambda t:dict(x=-(0)+path([(0,0),(1.4,0),(1.8,80),(3.4,1500)],t)[0],y=-160*sin(pi*lin(1.4,1.8,t))-40*abs(sin(t*14))*(t>1.8)),parts=dict(tail=lambda t:9*sin(t*14),head=lambda t:-7*ss(.6,.9,t)),z=9,rate=30)
    s.cam=lambda t:(1440,1080-40*pulse(t,jl,3)*sin(t*50),1.03+.05*ss(2,4,t)-.09*ss(jl-1.1,jl,t));s.save()

@shot
def sand_dance():
    b=60/90;s=Shot('sand-dance',16*b,.7,(82,90));s.bg('sand-surf',quiet=False,depth=.6,scale=1.5);bgmove(s,0,-430)
    C=(1440,1080);a=lambda t:96*(t-ss(4.9*b,5.3*b,t)*0);tap=5*b;sw=6*b;oc=10.5*b
    legs=lambda t:None
    pts=lambda i:dict(claw_left=lambda t:9*sin(2*pi*t/b/2+i),claw_right=lambda t:6*sin(2*pi*t/b/2+i),tail=lambda t:9*sin(2*pi*t/b/3+i),sting=lambda t:10*sin(2*pi*t/b/3+i+1))
    O=lambda t:ss(oc,oc+.6,t);ang=lambda t:100*t+260*max(0,t-oc)**1.4*.5
    def round_(i,R):
        def f(t):q=math.radians(ang(t)+180*i);r=R(t);return dict(x=r*cos(q),y=r*sin(q)*(1),turn=ang(t)+180*i-90+8*sin(2*pi*t/b/3),s=1-.18*O(t))
        return f
    s.put('scorpion',*C,1150,'mid',f=round_(0,lambda t:560+30*sin(2*pi*t/b/3)+260*O(t)),parts=pts(0),z=2,rate=30,name='one')
    def two(t):
        g=round_(1,lambda t:560+30*sin(2*pi*t/b/3))(min(t,tap+.4));u=ss(tap+.1,tap+.8,t);v=ss(oc-.2,oc+.6,t);q=math.radians(ang(t)+60);h=dict(x=mix(mix(g['x'],-1150,u),900*cos(q),v),y=mix(mix(g['y'],560,u),900*sin(q),v),turn=mix(mix(g['turn'],g['turn']-200,u),ang(t)-30,v),s=1-.18*O(t));return h
    s.put('scorpion',*C,1150,'mid',f=two,parts=pts(2),z=2,rate=30,name='two')
    def crab(t):
        g=round_(1,lambda t:520+260*O(t))(t);u=ss(tap-.05,tap+.5,t);x,y=path([(0,1500,1500),(3*b,1500,1500),(tap-.1,700,700),(9,700,700)],t);return dict(x=mix(x,g['x'],u),y=mix(y,g['y'],u)+30*sin(t*20)*(1-u),turn=mix(-40,g['turn'],u)+7*sin(t*14))
    s.put('crab',*C,620,'mid',f=crab,parts={f'leg_{d}_{i}':(lambda k:lambda t:11*sin(t*16+k))(i+(3 if d=='left' else 0)) for d in('left','right') for i in(1,2,3,4)}|dict(claw_left=lambda t:13*sin(t*7),claw_right=lambda t:-13*sin(t*7)),z=4,rate=30)
    s.put('octopus-round',*C,1250,'mid',f=lambda t:dict(x=mix(2300,0,O(t)),y=mix(-1700,0,O(t)),turn=-ang(t)*.8,s=1+.06*sin(2*pi*t/b)+.35*ss(14*b,16*b,t)),parts=dict(arml=lambda t:8*sin(t*6),armr=lambda t:8*sin(t*6+1),armt=lambda t:8*sin(t*6+2),mantle=lambda t:6*sin(t*3)),z=6,rate=30)
    s.cam=lambda t:(1440,1080,1.12-.1*ss(4*b,6*b,t)+.03*sin(2*pi*t/b/3));s.save()

@shot
def ray_rug():
    s=Shot('ray-rug',9.2,.62,(59,80));s.bg('boards',quiet=False,depth=1,scale=1.25);X,Y=1360,1120;st=[1.2,2.1,3.0];li=4.0;ret=6.9
    away=lambda t:max(0,t-li-.35)
    def ray(t):
        fl=sum(pulse(t,q+.32,6) for q in st)
        if t<ret-.7:u=away(t);return dict(x=60*fl-420*u*u*.6,y=-900*u*u,turn=8-9*fl*sin(t*30)-20*ss(0,1.2,u),s=1+.03*fl+.28*ss(li,li+.5,t),sx=1-.10*abs(sin(t*8))*(t>li))
        v=ss(ret-.7,ret,t);return dict(x=mix(1500,330,v),y=mix(-2100,60,v),turn=mix(-60,14,v),s=mix(1.5,1.02,v**2)+.05*pulse(t,ret,5),sx=1-.1*abs(sin(t*9))*(1-v))
    s.put('spotted-ray',X,Y,1500,'mid',f=ray,parts=dict(wing=lambda t:5*sin(t*8)*(t>li)+5*sum(pulse(t,q+.32,5) for q in st),wing_far=lambda t:-5*sin(t*8)*(t>li),tail=lambda t:6*sin(t*5)*(t>li)+6*sum(pulse(t,q+.4,4)*sin(t*20) for q in st)),z=5,rate=30)
    def broom(t):
        k=sum(sin(pi*lin(q-.1,q+.75,t)) for q in st);d=ss(3.9,4.3,t);return dict(x=1500*(1-ss(.2,1,t))-880*k-620*d,y=40*k,turn=62-26*k+30*d+5*sin(t*20)*(t>8.0)+3*sin(t*2)*(t<6.5))
    s.put('corn-broom',2560,1130,1900,(.5,.93),f=lambda t:dict(broom(t),show=t<ret-.2),z=8,rate=30,name='broom');s.put('corn-broom',2560,1130,1900,(.5,.93),f=lambda t:dict(broom(t),show=t>=ret-.2),z=4,rate=30,name='broom2')
    for i,q in enumerate(st):puff(s,'photo-smoke-billow',q+.3,1950,1250,190,-420,-60+90*i,.9,1.1,z=9,spin=60)
    r=random.Random(12);N=9
    for i in range(N):
        a=2*pi*i/N;x0,y0=X+330*cos(a)*(1+i%2*.4),Y+220*sin(a)*(1+i%2*.4);g=li+.9+r.uniform(0,.7);an=a+r.uniform(-.4,.4)
        s.put('bedbug',x0,y0,230,'mid',f=(lambda g,an:lambda t:(lambda u:dict(x=1500*cos(an)*u*min(1,1.5*u),y=1500*sin(an)*u*min(1,1.5*u),turn=math.degrees(an)+90+7*sin(t*34)*(u>0),show=t>li+.2))(max(0,t-g)))(g,an),parts=dict(leg_a=lambda t:8*sin(t*40)*(t>li+.7),leg_b=lambda t:-8*sin(t*40)*(t>li+.7),antennae=lambda t:5*sin(t*12)),z=2,rate=30,name=f'b{i}')
    s.cam=lambda t:(1440,1080+16*pulse(t,ret,5)*sin(t*70),1.02+.06*ss(3,4,t)*(1-ss(4.5,5.5,t)));s.save()

@shot
def bald_rink():
    s=Shot('bald-rink',10.4,.8,(71,116));s.bg('sky-dusk',quiet=False,depth=.2,scale=1.3);H=3300;k=H/1290;X,FY=1440,3700;sh=6.6;s2=10.0
    hd=lambda t:dict(turn=2.0*sin(t*1.1)*(t<4.8)-9*ss(5.6,6.4,t)*(1-ss(sh,sh+.12,t))+15*spring(t-sh,2.6,1.8)*(t<9)-9*ss(9.35,9.8,t)*(1-ss(s2,s2+.12,t))+15*spring(t-s2,2.6,1.8),sy=1-.025*pulse(t,8.3,6),y=30*ss(9.35,9.8,t)*(1-ss(s2,s2+.1,t))-60*pulse(t,s2,4)+40*ss(5.6,6.4,t)*(1-ss(sh,sh+.1,t))-60*pulse(t,sh,4)*1)
    s.put('gruff-face',X,FY,H,f=hd,parts=dict(cigar=lambda t:3*sin(t*3)),z=2,rate=30)
    cx,cy=X,FY-(1310-640)*k;R=(640-196)*k+6
    def arc(aa,f0,lift=lambda t:0):
        def f(t):
            d=hd(t);q=math.radians(aa(t)+d['turn']*.5);e=lift(t);rx,ry=R*1.0,R;return dict(f0(t),x=(rx+e)*sin(q),y=-(ry+e)*cos(q)+d['y']+90*abs(sin(q))**3,turn=aa(t)*.85+f0(t).get('turn',0))
        return f
    A1=lambda t:path([(0,-52),(1.6,-20),(2.5,14),(3.5,40),(4.4,20),(5.4,-4),(sh,-10)],t)[0];fly=lambda t:max(0,t-sh)
    s.put('skater',cx,cy,560,f=arc(lambda t:A1(t)+38*fly(t),lambda t:dict(turn=12*sin(t*5)*(t<sh)+500*fly(t),sx=1 if t<3.5 or t>5.4 else 1,show=fly(t)<1.6),lambda t:230*sin(pi*lin(1.6,2.3,t))+1500*fly(t)),parts=dict(leg=lambda t:8*sin(t*5)),z=4,rate=30)
    A2=lambda t:path([(0,-70),(3.4,-60),(4.6,-28),(sh,-34)],t)[0]
    s.put('hockey',cx,cy,620,f=arc(lambda t:A2(t)-40*fly(t),lambda t:dict(turn=4*sin(t*8)*(t<sh)-420*fly(t),show=t>3.2 and fly(t)<1.6),lambda t:1500*fly(t)),z=5,rate=30)
    # she comes down on the nose and spins there
    s.put('bonnet-skater',cx,cy,640,f=arc(lambda t:path([(0,30),(8.3,24),(9.1,-8),(9.35,-8),(9.8,-16),(s2+.12,-4),(20,-4)],t)[0],lambda t:dict(sy=1-.16*pulse(t,8.3,6),turn=7*sin(t*7)*(t<s2)+720*ss(s2+.02,s2+.72,t),show=t>7.4),lambda t:2300*(1-ss(7.5,8.3,t))+640*sin(pi*lin(s2+.02,s2+.72,t))),parts=dict(leg=lambda t:8*sin(t*9)),z=6,rate=30,flip=True)
    s.cam=lambda t:(1440+16*pulse(t,sh,3)*sin(t*60),mix(980,1060,ss(0,3,t)),mix(1.22,1.03,ss(0,3,t))+.14*ss(7.4,8.6,t)-.16*ss(9.6,s2+.2,t));early(s,.55);s.save()

@shot
def nose_diver():
    s=Shot('nose-diver',10.4,.2,(48,96));s.bg('deep-water',quiet=False,depth=.2,scale=1.5);f=flat('grinning-head');L=[(0,868),(270,850),(330,890),(430,925),(560,935),(680,900),(770,835),(1014,850)]
    jaw=cutpoly(f,L+[(1014,1340),(0,1340)]);top=cutpoly(f,L+[(1014,1340),(0,1340)],True);H=2050;k=H/1330;X,Y=1440,2030
    big=lambda t:ss(5.9,6.5,t)*(1-ss(8.2,8.5,t));op=lambda t:ss(2.9,3.5,t)*(1-ss(4.35,4.5,t))+1.25*big(t)+.10*abs(sin(t*9))*(4.6<t<5.7)
    hd=lambda t:dict(turn=2.5*sin(t*1.2)-4*ss(2.9,3.6,t)*(1-ss(4.3,4.5,t))+2*sin(t*24)*(5.2<t<6),y=-40*op(t)+18*sin(t*1.6),sy=1+.03*spring(t-4.5,3,4))
    pic(s,'head',[('top',top,(520,860),2),('jaw',jaw,(520,900),6,'top')],x=X,y=Y,h=H,f=hd,parts=dict(jaw=dict(f=lambda t:dict(move=(0,185*op(t)),turn=2*sin(t*9)*(4.6<t<5.7)),rate=30)),z=0,rate=30)
    for m in s.cast:
        if m['name']=='head':m['z']=1
    # the front of the jaw again, before the diver
    pic(s,'lip',[('jaw',jaw,(520,900),0)],x=X,y=Y,h=H*(jaw.getbbox()[3]-jaw.getbbox()[1])/(f.getbbox()[3]-f.getbbox()[1]),f=lambda t:(lambda d:dict(y=185*k*op(t)+d['y'],turn=d['turn'],show=(2.9<t<4.5 or 5.9<t<8.5)))(hd(t)),z=5,rate=30)
    dk=bgpic('night-path').crop((0,1500,1014,2160)).resize((1014,1340)).convert('L').point(lambda v:int(v*.3)).convert('RGBA');dk=cutpoly(dk,[(150,840),(880,840),(850,960),(740,1150),(600,1260),(420,1260),(280,1150),(180,960)])
    pic(s,'throat',[('t',dk,(515,840),0)],x=X,y=Y-(1330-850)*k,h=420*k,pivot='top',f=lambda t:(lambda d:dict(turn=d['turn'],y=d['y'],sy=max(.02,.25+.62*op(t)),show=op(t)>.12))(hd(t)),z=0,rate=30)
    mx,my=X,Y-(1330-900)*k
    s.put('diver',0,0,520,'mid',f=lambda t:(lambda p:dict(x=p[0],y=p[1]+22*sin(t*5)*(t<3.3),turn=p[2]+4*sin(t*6),s=p[3],show=t<4.2))(path([(0,3300,500,8,1),(1.6,2250,420,2,1),(2.6,1500,330,-4,1),(3.2,1180,560,-30,.95),(3.6,1330,1050,-95,.7),(4.1,1440,1560,-92,.42),(4.2,1440,1560,-92,.42)],t)),parts=dict(legs=lambda t:5*sin(t*16),arm=lambda t:8*sin(t*8)),z=4,rate=30)
    for i in range(9):s.put('photo-bubble',X-560+ (i%3)*40,1100,90+30*(i%3),'mid',f=(lambda a,i:lambda t:(lambda u:dict(x=30*sin(5*u+i),y=-520*u,show=0<u<2.6))(max(0,t-a)))(4.6+.16*i+(0 if i<6 else 3.8),i),z=8,rate=30,name=f'bub{i}')
    # what comes out is bigger
    M=lambda t:path([(6.2,1440,1480,.25),(7.2,1100,1200,.62),(8.2,500,900,1.0),(9.4,300,760,1.2),(10.4,-300,600,1.35)],t)
    s.put('manatee',0,0,1150,'mid',f=lambda t:(lambda p:dict(x=p[0],y=p[1],s=p[2],turn=10*sin(t*2)+12,show=t>6.2))(M(t)),z=4,rate=30,name='cow')
    s.put('diver',0,0,470,'mid',f=lambda t:(lambda p:dict(x=p[0]+620*p[2],y=p[1]-260*p[2]+20*sin(t*6),s=p[2],turn=10+6*sin(t*5),show=t>6.5))(M(t)),parts=dict(legs=lambda t:5*sin(t*16)),z=4,name='rider',rate=30)
    s.cam=lambda t:(1440,1080+40*ss(3,4,t)*(1-ss(4.5,5,t)),1.10-.08*ss(0,2,t)+.12*ss(3,3.8,t)*(1-ss(4.4,5,t))-.04*ss(6,7,t));s.save()

@shot
def cow_lift():
    s=Shot('cow-lift',10.6,.82,(37,100));s.bg('sky-cloud',quiet=False,depth=.15,scale=1.35);sw=5.2
    fl=lambda t:ss(sw,sw+1.6,t)
    hx=lambda t:mix(-500,1500,ss(-.6,2.4,t))+50*sin(t*1.3)+120*fl(t)+900*max(0,t-9.0)**2
    hy=lambda t:480+30*sin(t*1.9)+1080*fl(t)-60*sin(t*7)*(4.2<t<sw)-500*max(0,t-9.0)**2
    a=lambda t:mix(0,180,fl(t));sg=lambda t:14*sin(t*2.1)*(1-ss(0,5,t)*.5)
    cx=lambda t:hx(t)+880*sin(math.radians(sg(t)+a(t)))*(1);cy=lambda t:hy(t)+880*cos(math.radians(sg(t)+a(t)))
    rot=lambda t:(1-ss(sw,sw+.7,t))
    s.put('helicopter',0,0,760,'mid',f=lambda t:dict(x=hx(t),y=hy(t),turn=5*sin(t*1.3)*(1-fl(t))+(180+12*sin(t*2.4))*fl(t)),parts=dict(rotor=dict(f=lambda t:dict(scale=(1-.85*abs(sin(t*30))*rot(t),1),turn=0),rate=30)),z=4,rate=30)
    s.rig('rope',[('r',rect(9,880),.05,(0,0),(4,0),0)],z=2,f=lambda t:dict(x=hx(t),y=hy(t),turn=-math.degrees(math.atan2(cx(t)-hx(t),cy(t)-hy(t)))))
    s.put('hereford',0,0,760,(.5,.12),f=lambda t:dict(x=cx(t),y=cy(t)-240*fl(t),turn=-.7*sg(t)*(1-fl(t))+6*sin(t*6)*fl(t)),parts={p:(lambda i:lambda t:4*sin(t*(3 if t<4.2 else 16)+i*pi/2))(i) for i,p in enumerate(('leg','hind_leg_far','leg_far','hind_leg'))}|dict(head=lambda t:4*sin(t*6),tail=lambda t:-3+5*sin(t*(3 if t<4.2 else 22))),z=3,rate=30)
    s.put('shorthorn',0,0,900,'mid',f=lambda t:dict(x=path([(7.4,-700),(10.6,2300)],t)[0],y=1720+50*sin(t*3)-90*(t-7.4),turn=-6+3*sin(t*3),show=t>7.3),parts=dict(tail=lambda t:4*sin(t*22),head=lambda t:4*sin(t*5)),z=7,rate=30)
    for i in range(3):s.put('cowbird',0,0,150,'mid',f=(lambda i:lambda t:dict(x=3200-480*t+170*i,y=300+130*i+30*sin(t*6+i),turn=5*sin(t*6+i)))(i),z=1,rate=30,name=f'bird{i}') if 0 else None
    s.cam=lambda t:(1440,1080,1.03+.05*sin(pi*lin(4,7,t)));s.save()

@shot
def chimney_hog():
    s=Shot('chimney-hog',9.6,.78,(52,92));s.bg('sky-dusk',quiet=False,depth=.15,scale=1.35);br=flat('brick-chimney').crop((185,0,745,761));w,h=br.size
    col=Image.new('RGBA',(w,h*2-40));col.paste(br,(0,h-40));col.paste(br,(0,0));T=1390;X=1440;hic=[1.6,2.7];bo=4.1;b3=9.95;out=lambda t:3300*max(0,t-b3)
    top=Image.new('RGBA',(w+120,h*2+60));cap=br.crop((0,8,w,150)).resize((w+110,150));top.paste(col,(60,100));top.alpha_composite(cap,(5,0))
    bl=lambda t:sum(pulse(t,q,5) for q in hic)*.05+.14*ss(3.2,bo-.05,t)*(1-ss(bo,bo+.1,t))+.05*pulse(t,9.0,5)+.15*ss(9.25,b3-.04,t)*(1-ss(b3,b3+.1,t))
    s_=lambda t:dict(sx=1+bl(t),sy=1-.5*bl(t)+.05*spring(t-bo,3,4),turn=1.6*sin(t*40)*ss(3.2,bo,t)*(t<bo)+1.8*sin(t*44)*ss(9.25,b3,t)*(t<b3))
    pic(s,'stack',[('c',top,(340,h*2),0)],x=X,y=T+1900,h=1900,f=s_,z=5,rate=30)
    land=6.1
    def hog(t):
        u=lin(bo,land,t);return dict(y=-1500*4*u*(1-u)*.62+30*pulse(t,land,5)-70*pulse(t,9.0,4)-out(t)*.8+330*(1-ss(bo-.1,bo+.12,t)),turn=360*u+(-8*spring(t-land,2,3))-420*max(0,t-b3),sy=1-.14*pulse(t,land,6),show=t>bo-.12)
    s.put('hog',X,T+110,640,(.5,.80),f=hog,parts=dict(head=lambda t:7*sin(t*4),tail=lambda t:9*sin(t*15),front_leg=lambda t:12*sin(t*20)*(t<land+1),hind_leg=lambda t:-12*sin(t*20)*(t<land+1)),z=4,rate=30)
    def stork(t):
        j=sum(sin(pi*lin(q,q+.45,t))*(150 if i==0 else 260) for i,q in enumerate(hic));u=max(0,t-bo);v=ss(6.4,7.7,t);y=-j if t<bo else mix(-1900*u-0,-285,v) if t<7.7 else -285
        return dict(x=0 if t<bo else mix(500*min(u,1.5),-30,v),y=y-(110*pulse(t,9.0,4))-out(t),turn=300*max(0,t-b3)+6*sin(t*2)*(t<bo)+25*sin(t*9)*(bo<t<7.7)*(1-v*.6),sy=1-.1*pulse(t,7.7,6))
    s.put('stork',X,T+12,900,f=stork,parts=dict(leg=lambda t:16*sin(t*15)*(bo<t<7.6),leg_far=lambda t:-16*sin(t*15)*(bo<t<7.6),head=lambda t:-3+7*sin(t*3)),z=6 if 0 else 3,rate=30)
    s.put('raven',X+75,T-1065,360,f=lambda t:(lambda v:dict(x=mix(1900,0,v),y=mix(-500,0,v)-40*sin(t*12)*(1-v)-150*pulse(t,9.0,3)-out(t)*1.15,turn=mix(-14,0,v)-200*max(0,t-b3)))(ss(7.9,8.9,t)),parts=dict(tail=lambda t:12*sin(t*9),head=lambda t:8*sin(t*5)),z=7,rate=30,flip=True)
    for i,q in enumerate(hic+[bo,bo+.05,bo+.1,b3,b3+.04,b3+.08]):puff(s,'photo-smoke-billow',q,X+(0 if i<2 else ((i-2)%3-1)*260),T-10,420 if i<2 else 600,(0 if i<2 else ((i-2)%3-1)*420),-420,1.5,1.4,z=2,spin=30,flip=i%2==0)
    s.cam=lambda t:(1440+18*(pulse(t,bo,3)+pulse(t,b3,3))*sin(t*70),1080-240*ss(6.6,8.2,t),1.10-.08*ss(3,5,t)-.07*ss(6.6,8.2,t));early(s,1.0);s.save()

@shot
def genie_waiter():
    s=Shot('genie-waiter',10.2,.88,(17,104));s.bg('beach-waves',quiet=False,depth=.4,scale=1.3);f=flat('genie-lamp');lamp=cutpoly(f,[(80,975),(300,985),(380,960),(420,850),(560,850),(640,960),(690,850),(863,800),(863,1100),(640,1270),(400,1270),(230,1090),(80,1010)])
    X,Y=1960,2010;sx,sy=1500,1640;o1,c1,o2=1.7,5.0,5.45;run=8.3;ch=lambda t:-130*ss(run+.75,run+1.1,t)+2300*max(0,t-run-1.1)**2
    rub=lambda t:ss(.3,.5,t)*(1-ss(1.6,1.8,t))+ss(c1+.1,c1+.2,t)*(1-ss(o2,o2+.1,t))
    lx=lambda t:0 if t<run else 1500*(t-run)**2+350*(t-run)
    pic(s,'lamp',[('l',lamp,(520,1260),0)],x=X,y=Y,h=640,f=lambda t:dict(turn=5*sin(t*38)*rub(t)-7*pulse(t,o1,3)-7*pulse(t,o2,3)+10*sin(t*17)*(t>run),y=-20*abs(sin(t*19))*rub(t)-150*abs(sin((t-run)*9))*(t>run),x=lx(t),sy=1-.1*pulse(t,o1,5)-.1*pulse(t,o2,5)),z=4,rate=30)
    def rise(o,c):
        return lambda t:ss(o,o+.75,t)*(1-ss(c,c+.5,t))+.10*spring(t-o-.75,1.8,2.2)*(t<c)
    def gen(n,x,H,o,c,z,ex):
        g=rise(o,c)
        s.put(n,0,0,H,f=lambda t:dict(dict(x=mix(sx,x,min(1,g(t)))+(ch(t) if n=='bill-man' else 0),y=mix(sy,1900,min(1,g(t)))+14*sin(t*2.6),s=max(.03,g(t)),sx=1+.25*sin(pi*clamp(g(t),0,1))*sin(t*16),turn=10*sin(t*9)*(1-min(1,g(t)))+ex(t),show=o<t<c+.5)),parts=dict(head=lambda t:5*sin(t*3)) if n=='waiter' else {},z=z,rate=30)
    gen('waiter',880,1680,o1,c1,3,lambda t:13*sin(pi*lin(3.2,4.5,t))-4*ss(4.6,5.2,t))
    gen('bill-man',900,1640,o2,99,3,lambda t:3*sin(t*2)-9*ss(7.2,7.5,t)*(1-ss(7.9,8.2,t))+12*ss(run,run+.4,t)-16*ss(run+.75,run+1.05,t)+30*ss(run+1.1,run+1.4,t))
    for i,(q,e) in enumerate(((o1,c1),(o2,99))):
        s.put('photo-cloud-big',900,2010,430,'foot',f=(lambda q,e:lambda t:(lambda g:dict(x=mix(600,0,g)+20*sin(t*2)+(ch(t-.05) if q==o2 else 0),y=mix(-330,0,g),s=max(.05,g),show=q<t<e+.45))(ss(q,q+.6,t)*(1-ss(e,e+.45,t))))(q,e),z=6,rate=30,name=f'cl{i}')
        for j in range(4):puff(s,'photo-smoke-billow',q+.07*j,sx,sy,260,-260-130*j,-260+90*j,1.0,1.4,z=5,spin=-50,flip=j%2==0)
    s.cam=lambda t:(1440+90*(1-ss(1.4,2.6,t)),1080+230*(1-ss(1.4,2.6,t)),1.42-.38*ss(1.4,2.7,t));s.save()

@shot
def sheep_pipes():
    b=60/84;s=Shot('sheep-pipes',15*b,.84,(28,84));s.bg('ga-mountains',quiet=False,depth=.25,scale=1.25);q=[1,2,3,4,5,6];pop=8*b
    sz=lambda t:1+sum(.17*(ss(a*b,a*b+.12,t)+.2*spring(t-a*b-.12,3,4)) for a in q);sq=lambda t:sum(pulse(t,a*b,6) for a in q)
    s.put('bagpiper',800,2240,1880,f=lambda t:dict(sx=1-.07*sq(t)+.03*sin(t*4)*(t>pop),sy=1+.03*sq(t),turn=2*sin(pi*t/b)+5*ss(5*b,7*b,t)*(t<pop)-8*pulse(t,pop,2)),parts=dict(head=lambda t:6*sin(pi*t/b)*(t<6*b)-6*ss(6.5*b,7*b,t)*(t<13*b)),z=3,rate=30)
    land=13*b
    P=[(pop,2050,900),(pop+.35,2700,300),(pop+.7,1500,250),(pop+1.0,350,520),(pop+1.35,1250,1500),(pop+1.7,2500,1250),(pop+2.1,2100,150),(pop+2.7,1100,-250),(land,770,430)]
    def sh(t):
        fl=ss(5.5*b,7.5*b,t)
        if t<pop:return dict(x=2050,y=2090-1000*fl+20*sin(t*3)*fl,s=sz(t),sy=1+.05*(sz(t)-1),turn=14*sin(t*2)*fl)
        x,y=path(P,t);x2,y2=path(P,min(t+.05,land));u=lin(pop,land,t);return dict(x=x,y=y+120+(12*sin(pi*t/b)*(t>land)),s=mix(sz(pop),.62,min(1,u*1.3))*(1-0),turn=(14*sin(pop*2)*(1-min(1,u*5))-1440*(1-(1-u)**1.7)+16*sin(t*23)*(1-u)) if t<land else 3*sin(pi*(t-land)/b),sy=(1-.2*pulse(t,land,5))*(1+.12*sin(t*37)*(1-u)*(t<land)),sx=1-.12*sin(t*37)*(1-u)*(t<land))
    s.put('merino-sheep',0,0,720,f=sh,parts=dict(head=lambda t:4*sin(t*5)),z=5,rate=30)
    for i in range(9):puff(s,'photo-smoke-billow',pop+.1+i*.2,path(P,pop+.1+i*.2)[0],path(P,pop+.1+i*.2)[1],190,60,80,.8,1.0,z=4,flip=i%2==0)
    s.put('sheep',2500,2150,560,f=lambda t:dict(s=1+sum(.2*(ss(a,a+.12,t)+.25*spring(t-a-.12,3,4)) for a in(13.7*b,14.2*b,14.7*b)),turn=-5*ss(pop,pop+.3,t)+2*sin(t*2),y=30-30*sin(pi*lin(land,land+.4,t))*4),z=6,rate=30)
    s.cam=lambda t:(1440+90*(1-ss(0,3,t)),1080+60*(1-ss(4*b,7*b,t)),1.12-.09*ss(4*b,7*b,t));s.save()

@shot
def mirror_walrus():
    s=Shot('mirror-walrus',10.4,.22,(94,76));s.bg('attic-room',quiet=False,depth=.4,scale=1.3);X,Y,H=2010,2120,1900;k=H/1240;C=(X,Y-(1252-640)*k)
    bk=bgpic('ga-lake',True).crop((600,300,1620,1564)).resize((1020,1264));bk=cutpoly(bk,[(510+345*cos(i*pi/24),640+425*sin(i*pi/24)) for i in range(48)])
    pic(s,'glass',[('g',bk,(510,640),0)],x=C[0],y=C[1],h=850*k,pivot='mid',z=1,rate=15);s.put('ornate-mirror',X,Y,H,z=3)
    sw=3.4;ex=6.9;tl=lambda t:8*sin(t*2.2)*(t<2.8)+9*ss(4.2,4.5,t)*(1-ss(4.9,5.1,t))-9*ss(5.2,5.5,t)*(1-ss(6.0,6.3,t));tm=ex+1.35;t2=lambda t:9*ss(8.95,9.2,t)*(1-ss(9.55,9.75,t))-9*ss(9.7,9.95,t);dip=lambda t:sin(pi*lin(3.0,3.8,t));u=lambda t:ss(ex,ex+.8,t)
    s.put('hat-lady',0,0,1620,'mid',f=lambda t:dict(x=mix(760,C[0],u(t)),y=mix(1390,C[1]+30,u(t))+560*dip(t)-300*sin(pi*u(t)),s=mix(1,.43,u(t)),turn=tl(t)+360*u(t)*0+6*sin(t*2.2)*(t>ex+1)),z=5,rate=30) if 0 else None
    s.put('hat-lady',760,2230,1700,f=lambda t:dict(y=560*dip(t)+2300*ss(ex,ex+.5,t),turn=tl(t),show=t<ex+.6),z=6,rate=30,name='lady')
    s.put('hat-lady',C[0],C[1]+10,740,'mid',f=lambda t:dict(y=0,turn=-tl(t)-t2(t-.1),sx=1,show=t<sw or t>ex+.5,s=1 if t<sw else .2+.8*ss(ex+.5,ex+.9,t)+.12*spring(t-ex-.9,2,3)),z=2,flip=True,rate=30,name='copy')
    wv=lambda t:-tl(max(0,t-.16))
    s.put('walrus',C[0],C[1]+30,640,'mid',f=lambda t:dict(turn=wv(t)+3*sin(t*2),show=sw<=t<ex+.1,s=1+.35*ss(ex-.4,ex,t)),parts=dict(head=lambda t:4*sin(t*4)),z=2,flip=True,rate=30,name='wal')
    s.put('walrus',780,2160,1500,f=lambda t:(lambda v:dict(x=mix(C[0]-780,0,v),y=mix(-700,0,v)-420*sin(pi*v)-120*sin(pi*lin(tm-.02,tm+.2,t)),s=mix(.55,1,v),sy=1-.16*pulse(t,ex+.8,5)-.08*ss(tm-.25,tm-.03,t)*(t<tm)-.08*pulse(t,tm+.22,7),sx=(1-2*ss(tm,tm+.12,t))*(1+.05*pulse(t,ex+.8,5)),turn=-9*sin(pi*v)+2*sin(t*2.4)*(t>ex+1)+t2(t),show=t>=ex+.1) if True else 0)(lin(ex+.1,ex+.8,t)),parts=dict(head=lambda t:4*sin(t*4)),z=7,flip=True,rate=30,name='out')
    dust(s,ex+.8,780,2170,230,1.6,z=8)
    s.cam=lambda t:(1440+90*ss(1,3,t)*(1-ss(ex,ex+.6,t))+16*pulse(t,ex+.8,4)*sin(t*70),1080+20*pulse(t,ex+.8,4)*sin(t*60),1.03+.08*ss(1,3,t)*(1-ss(ex,ex+.6,t)));s.save()

@shot
def scale_bird():
    s=Shot('scale-bird',10.4,.8,(45,88));s.bg('depot',quiet=False,depth=.4,scale=1.25);X,Y,H=1440,2090,1250;a,b_,c,d=2.1,3.6,5.0,7.7;e=9.25
    sc=lambda t:1-.66*(ss(a,a+.12,t)*(1-ss(b_,b_+.12,t)))-.04*pulse(t,c,8)-.72*ss(d,d+.12,t)*(1-ss(e,e+.12,t))+.16*spring(t-e-.12,2.6,2.2)+.05*pulse(t,a+.12,4)*sin(t*40)+.14*spring(t-b_-.12,2.6,2.6)*(t<c)
    top=lambda t:Y-H*sc(t)+20
    s.put('shop-scales',X,Y,H,f=lambda t:dict(sy=sc(t),sx=1+.42*(1-min(1,sc(t))),turn=1.5*sin(t*40)*(pulse(t,a,4)+pulse(t,d,4))),z=3,rate=30)
    def bird(t):
        p=path([(0,3300,300),(1.0,2300,420),(1.6,1750,560),(a-.02,X,0),(b_-.1,X,0),(b_+.5,2300,600),(c,2450,500),(6.7,2400,420),(7.3,1600,200),(d,X,0),(e-.1,X,0),(e+.5,2250,420),(10.4,2300,460)],t);on=ss(1.6,a,t)*(1-ss(b_-.1,b_+.15,t))+ss(7.3,d,t)*(1-ss(e-.1,e+.15,t));sit=top(t)-150-(560*(1-.45*ss(d,d+.12,t)))*(t>7)
        return dict(x=p[0]+14*sin(t*5)*(1-on),y=mix(p[1]+30*sin(t*4),sit,on),turn=5*sin(t*3))
    hum=lambda t:1 if not(a<t<b_-.1 or d<t<e-.1) else .25
    s.put('hummingbird-hovering',0,0,360,'mid',f=bird,parts=dict(wing=lambda t:16*sin(t*70)*hum(t),wing_far=lambda t:-14*sin(t*70)*hum(t),head=lambda t:4*sin(t*4)),z=6,rate=30,flip=True)
    s.put('rhinoceros',X,0,720,f=lambda t:dict(y=mix(-900,Y-H+100,lin(c-.4,c,t)**2) if t<c else top(min(t,e+.1))+72-4600*max(0,t-e-.1),sy=1-.12*pulse(t,c,6)-.45*ss(d,d+.12,t)*(1-ss(e,e+.12,t))+.2*ss(e+.05,e+.2,t),sx=1+.05*pulse(t,c,6)+.18*ss(d,d+.12,t)*(1-ss(e,e+.12,t)),turn=2*sin(t*2)*(c<t<d)-260*max(0,t-e-.1),show=t>c-.4 and t<e+.75),parts=dict(head=lambda t:4*sin(t*3)),z=5,rate=30)
    dust(s,a+.05,X,Y+20,210,1.4);dust(s,d+.05,X,Y+20,260,1.9)
    s.cam=lambda t:(1440+18*(pulse(t,a,4)+pulse(t,d,4))*sin(t*70),1080+26*(pulse(t,a,4)+pulse(t,d,4))*sin(t*61),1.03);s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

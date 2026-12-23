"""The six shots of s2 that were made again."""
from s7lib import *
W.clear()

@shot
def snore_bear():
    s=Shot('snore-bear',9,.1,(9,60));T=1.6;up=4.9;dn=7.0
    s.bg('palmetto-woods',quiet=False,depth=.4,scale=1.2);G=1960;X=1470
    amp=lambda t:mix(.7,1.15,ss(0,3.5,t))*(1-ss(4.0,4.1,t))+1.1*ss(7.55,7.8,t)
    br=lambda t:sin(2*pi*(t-.2 if t<5 else t-7.4)/T)*amp(t)
    fl=lambda t:ss(up,up+.35,t)*(1-ss(dn,dn+.3,t))   # the bear is up
    H=1000;BH=1500
    itch=lambda t:ss(4.1,4.2,t)*(1-ss(up-.05,up,t))
    def tent(t):
        k=br(t);f=fl(t);w=f*(.8*sin((t-up)*3.0))
        return dict(sy=(1+.17*k+.05*itch(t)*sin(t*47))*mix(1,.62,f)+.16*spring(t-dn-.28,2.4,4),sx=(1-.07*k)*mix(1,.5,f)-.05*spring(t-dn-.28,2.4,4),y=-1290*f,x=-10*f+18*w,turn=2*k*.5+5*w-7*f)
    s.put('pup-tent',X,G,H,(.52,.93),f=tent,z=4,rate=30)
    s.put('bear-dancing',X+20,G+40,BH,(.5,1),f=lambda t:dict(sy=mix(.36,1,fl(t))+.05*spring(t-up-.35,2.2,4),sx=mix(1.1,1,fl(t)),turn=3*sin((t-up)*3)*fl(t),show=fl(t)>0),parts=P30(head=lambda t:4*sin((t-up)*4.2),arm=lambda t:8*sin((t-up)*9)),z=3,rate=30)
    nose=(X+120,G-440)
    for i in range(20):   # leaves go in and out with the snore
        ph=ru(i,0,1);y0=ru(i+9,-460,420)
        def f(t,i=i,ph=ph,y0=y0):
            c=.5+.5*sin(2*pi*(t-.5 if t<5 else t-7.7)/T);d=260+(1000*c+200)*mix(.35,1,ph);y=nose[1]+y0*(d/900)+30*sin(t*4+i)
            if 4.05<t<7.6:u=t-4.05;y=min(G+ru(i,-30,130),y+900*u*u)
            return dict(x=nose[0]+d*.95,y=y,turn=i*40+(t*160*(1 if i%2 else -1) if t<4.05 or t>7.6 else 0))
        leaf(s,LV[i%14],0,0,ru(i+2,120,210),f,z=6)
    def suck(t0,x0,y0,spin=-500):
        def f(t):
            k=lin(t0,t0+.62,t)**1.7;return dict(x=mix(x0,nose[0]-10,k),y=mix(y0,nose[1]+90,k)-160*sin(pi*k),turn=spin*k,s=mix(1,.16,k),show=t<t0+.6)
        return f
    s.put('vole',0,0,330,'mid',flip=True,f=lambda t:dict(suck(2.15,2450,G-100)(t),**({} if t>2.15 else dict(x=2450-40*max(0,-br(t)),turn=3*sin(t*14)))),z=7,rate=30)
    s.put('box-turtle',0,0,330,'mid',flip=True,f=lambda t:dict(suck(3.72,2650,G+60,-300)(t),**({} if t>3.72 else dict(x=2650-30*max(0,-br(t)),turn=2*sin(t*9)))),z=7,rate=30)
    def moth(t):   # it sits down on the roof: the snore stops
        p=path([(0,-300,300),(2.6,-300,400),(3.5,900,700),(4.05,X+60,G-960),(up,X+60,G-960),(5.6,2500,200),(6.3,3300,-100)],t);return dict(x=p[0]+(40*sin(t*9) if t<4 else 0),y=p[1]+(60*sin(t*13) if t<4 else 0),turn=14*sin(t*6)*(t<4 or t>up),show=t>2.5)
    s.put('sulphur-butterfly',0,0,300,'mid',f=moth,parts=P30(wing_left=lambda t:13*sin(t*32)*(not 4.1<t<up),wing_right=lambda t:-13*sin(t*32)*(not 4.1<t<up)),z=8,rate=30)
    for q,(n,v,sg) in enumerate((('vole',2100,1),('box-turtle',1500,-1))):   # and the first breath out brings them back
        def f(t,v=v,q=q,sg=sg):
            u=t-7.78-.1*q;return dict(x=nose[0]+v*u,y=nose[1]-(900+250*q)*u+1500*u*u,turn=sg*560*u,s=min(1.25,.2+3*u),show=0<u<1.6)
        s.put(n,0,0,360,'mid',f=f,z=9,rate=30,name=n+'-out')
    s.put('sensitive-fern',230,2330,1150,f=lambda t:dict(turn=2*sin(t*1.3)-7*br(t-.1)),z=10,depth=1.25)
    s.cam=lambda t:(mix(1640,1440,ss(4.6,5.3,t)),mix(1230,1080,ss(4.6,5.3,t))+30*spring(t-dn-.28,3,4),mix(1.24,1.0,ss(4.6,5.3,t))+.12*ss(7.2,8.6,t));s.save()

@shot
def caterpillar_munch():
    s=Shot('caterpillar-munch',9,.1,(70,120));b=.25
    s.bg('moss',quiet=False,depth=.5,scale=1.3)
    lf=flat('leaf-big').transpose(Image.FLIP_LEFT_RIGHT);lf=tn(lf,.05,1,.75);w,h=lf.size;KL=1.62;LX,LY=1720,900   # leaf centre on the stage
    ax=np.array([math.cos(.66),math.sin(.66)]);nx=np.array([-ax[1],ax[0]]);C0=np.array([95,70])
    cs=[];Rr=205
    for k in range(6):
        for o in ((0,) if k==0 else (-1,0,1) if k%2 else (1,0,-1)):
            c=C0+ax*(60+k*255)+nx*o*255;cs.append((c[0],c[1]))
    cs=cs[:15];yy,xx=np.mgrid[0:h,0:w];lab=np.full((h,w),len(cs));rr=np.zeros((h,w))
    for i in range(len(cs)-1,-1,-1):
        cx,cy=cs[i];th=np.arctan2(yy-cy,xx-cx);R_=Rr*(1+.05*np.sin(th*9+i));lab[(xx-cx)**2+(yy-cy)**2<R_**2]=i
        # everything on the tip side of a finished row goes too
    pr=((xx-C0[0])*ax[0]+(yy-C0[1])*ax[1]);rows=[0]+[1+(i-1)//3 for i in range(1,15)]
    for i in range(len(cs)-1,-1,-1):
        k=rows[i];lab[(lab>i)&(pr<60+k*255-10)&(np.abs((xx-cs[i][0])*nx[0]+(yy-cs[i][1])*nx[1])<150+(300 if k in(0,5) else 0))]=i
    al=np.asarray(lf.getchannel('A'));cuts=[]
    for i in range(len(cs)+1):
        m=((lab==i)*al).astype('uint8')
        if m.max()==0:continue
        q=lf.copy();q.putalpha(Image.fromarray(m));cuts.append((f'b{i}',q,(w/2,h/2),0))
    T=[.9+i*b for i in range(4)]+[2.15+i*b for i in range(0,11)]
    P={c[0]:(lambda i:lambda t:t<T[i]+.03 if i<n_ else t<5.15)(int(c[0][1:])) for c in cuts}
    n=len(cs);n_=n;P={k:vis(v) for k,v in P.items()}
    end=5.15
    pic(s,'leaf',cuts,x=LX,y=LY,h=(max(c[1].getchannel('A').getbbox()[3] for c in cuts)-min(c[1].getchannel('A').getbbox()[1] for c in cuts))*KL,pivot='mid',f=lambda t:dict(turn=1.2*sin(t*2)),parts=P,z=2,rate=30)
    tg=[(LX+(c[0]-w/2)*KL,LY+(c[1]-h/2)*KL) for c in cs]
    # the hole he bites in the picture
    HX,HY=2010,900;bt=[5.95,6.2,6.45,6.7];hc=[(HX-430,HY+90,300),(HX-60,HY-260,330),(HX+40,HY+230,340),(HX+420,HY-20,390)];gulp=7.75
    pts=[(0,tg[0][0]-420,tg[0][1]+80)]+[(T[i],*tg[i]) for i in range(n)]+[(end,tg[-1][0]+90,tg[-1][1]+60),(5.65,HX-760,HY+60)]+[(bt[i],hc[i][0]-(60 if i else 90),hc[i][1]) for i in range(4)]+[(7.05,HX-330,HY+130),(9.4,HX-330,HY+130)]
    def head(t):
        x,y=path(pts,t);m=max([0]+[1-abs(t-q)/.09 for q in T[:n]+[end]+bt if abs(t-q)<.09]);return x-70*(1-m)*(t<6.8),y+16*sin(t*8)
    fat=lambda t:sum(ss(q,q+.2,t)+.4*spring(t-q-.05,3,5) for q in T[:n])/n
    L0=.93*919
    def ca(t):
        hx,hy=head(t);tx=mix(330,520,ss(0,5,t));ty=mix(1700,1800,ss(0,5,t));vx,vy=hx-tx,hy-ty;L=math.hypot(vx,vy);return dict(x=tx,y=ty,sx=L/L0,sy=1.0+1.15*fat(t)+.05*sin(t*9),turn=math.degrees(math.atan2(vy,vx))+12.5,show=t<gulp)
    s.put('caterpillar',0,0,296,(.05,.72),f=ca,parts=P30(head=lambda t:6*sin(t*25),tail=lambda t:7*sin(t*5)),z=6,rate=30)
    for i,q in enumerate(T[:n]+bt):   # crumbs
        X,Y=(tg+[(a,c) for a,c,_ in hc])[i]
        for j in range(2):leaf(s,LV[(i+j*3)%14],X,Y,80+30*j,(lambda q,j,i:lambda t:(lambda u:dict(x=(j*2-1)*260*u-60,y=-420*u+1700*u*u,turn=500*u+i*50,show=0<u<1.0))(t-q))(q,j,i),z=7)
    # behind the paper: a bird
    fk=flat('flicker');fk=tn(fk,.02,1);S_=2.3;W2,H2=1500,1300;wall=Image.new('RGBA',(W2,H2),(10,10,10,255));bird=fk.resize((int(fk.width*S_),int(fk.height*S_)),Image.LANCZOS)
    bare=wall.copy();wall.alpha_composite(bird,(380,560));cut=[]
    def circ(cx,cy,r,k):
        pt=[(cx+(r+14*sin(a*7+k)+9*sin(a*17+k*2))*cos(a),cy+(r+14*sin(a*7+k)+9*sin(a*17+k*2))*sin(a)) for a in [2*pi*i/120 for i in range(120)]];return pt
    loc=lambda x,y:(x-HX+W2/2,y-HY+H2/2)
    pw=tn(crop(bgpic('old-paper')).resize((W2,H2)),.6,1)
    for i,(x,y,r) in enumerate(hc):
        cut.append((f'rim{i}',cutpoly(pw,circ(*loc(x,y),r+26,i+4)),(W2/2,H2/2),0));cut.append((f'in{i}',cutpoly(wall,circ(*loc(x,y),r,i)),(W2/2,H2/2),1));cut.append((f'no{i}',cutpoly(bare,circ(*loc(x,y),r,i)),(W2/2,H2/2),1))
    lung=lambda t:gulp-.13<=t<gulp+.3
    pic(s,'hole',cut,x=HX,y=HY,pivot='mid',z=3,rate=30,parts={f'{a}{i}':vis((lambda i:lambda t:t>=bt[i])(i)) for i in range(4) for a in('rim',)}|{f'in{i}':vis((lambda i:lambda t:t>=bt[i] and not lung(t))(i)) for i in range(4)}|{f'no{i}':vis((lambda i:lambda t:lung(t))(i)) for i in range(4)},f=lambda t:{})
    m=s.cast[-1];q=list(m['_']);u=[c[1].getchannel('A').getbbox() for c in cut];q[3]=(W2/2,H2/2);q[2]=1;m['_']=tuple(q)
    hd=cutpoly(fk,[(40,30),(470,30),(470,200),(505,300),(250,300),(190,240)])   # the head and neck come out
    def bk(t):
        u=ss(gulp-.13,gulp,t)*(1-ss(gulp+.06,gulp+.3,t));return dict(x=-300*u,y=95*u,turn=-5*u,show=lung(t))
    one(s,'beak',hd,(350,260),HX-W2/2+380+350*S_,HY-H2/2+560+260*S_,S_,f=bk,z=8,rate=30)
    s.put('sulphur-butterfly',0,0,330,'mid',f=lambda t:(lambda u:dict(x=HX-100-1100*u,y=HY+50-250*u-120*sin(u*8),turn=-30+20*sin(u*9),s=.25+1.0*min(1,2*u),show=u>0))(t-8.15),parts=P30(wing_left=lambda t:14*sin(t*36),wing_right=lambda t:-14*sin(t*36)),z=9,rate=30)
    s.cam=lambda t:(mix(1300,1440,ss(1,4,t)),mix(960,1060,ss(1,4,t)),mix(1.22,1.0,ss(1,4,t))+.05*spring(t-gulp,4,5)+.08*ss(5.4,7.4,t));s.save()

@shot
def woodpecker_peck():
    s=Shot('woodpecker-peck',9,.1,(51,120));b=.5
    s.bg('night-path',quiet=False,depth=.4,scale=1.2);G=2080
    hits=[.5+.125*k for k in range(4)]+[1.5+.125*k for k in range(4)]+[2.5+.125*k for k in range(6)];snap=3.35;bh=[5.0,5.125,5.25,5.375,6.5,8.2,8.45]
    pk=lambda t:max([0]+[1-abs(t-h)/.06 for h in hits+bh if abs(t-h)<.06])
    TX=1000;TH=3500;tr=flat('chestnut-trunk');tr=tn(tr,.06,1.0,.8);k=TH/2069;cy=12+2069-(G-1190)/k   # the bite is at y = 1190
    # half-size pieces: stump, top, and a bite that gets deeper
    def split(x0,x1,j=14):return [(x0+(x1-x0)*i/24,cy+(j if i%2 else -j)+ (i-12)*2) for i in range(25)]
    e=split(0,909);top=cutpoly(tr,[(0,0),(909,0)]+e[::-1]);bot=cutpoly(tr,[(0,2093),(909,2093)]+e[::-1])
    ED=700  # right edge of the trunk in picture px at the bite
    ap=lambda im:im
    def notch(im,d):
        return cutpoly(im,[(ED+90,cy-110),(ED+90,cy+110),(ED-d*.4,cy+40),(ED-d,cy),(ED-d*.4,cy-44)],True) if d else im
    D_=[(0,0),(hits[3],70),(hits[7],160),(hits[11],270)]
    for nm,im in(('stump',bot),('top',top)):
        cuts=[(f'{nm}{i}',notch(im,d),(ED-100,cy),i) for i,(q,d) in enumerate(D_)]
        def vs(i):
            a=D_[i][0];c=D_[i+1][0] if i<3 else 99;return vis(lambda t:a<=t<c)
        ff=(lambda t:dict(turn=.5*pk(t)*-1,x=-5*pk(t)*(t<snap))) if nm=='stump' else (lambda t:dict(turn=-.7*pk(t)*(t<snap)-(92*min(1,max(0,t-snap)/.85)**2.6),x=-260*ss(snap+.2,snap+1,t),show=t<snap+1.4))
        pic(s,nm,cuts,x=0,y=0,z=4 if nm=='stump' else 5,rate=30,f=ff,parts={f'{nm}{i}':vs(i) for i in range(4)});m=s.cast[-1];q=list(m['_']);q[0]=TX+(ED-100-455)*k;q[1]=G+(cy-2081)*k;q[2]=k;q[3]=(ED-100,cy);m['_']=tuple(q)
    edge=TX+(ED-455)*k
    # the bear who leaned on the other side
    BX=TX+150;BH=1880
    s.put('bear-dancing',BX,G+10,BH,(.5,1),f=lambda t:dict(turn=1.2*sin(t*1.5)+3*ss(5.7,6.0,t)-1.5*pk(t)*(t>4),sy=1+.01*sin(t*3),x=0,show=t>=snap),parts=P30(head=lambda t:-4+8*ss(5.6,5.8,t)-6*ss(6.62,6.7,t)-6*ss(7.2,7.5,t)+12*ss(8.3,8.4,t),arm=lambda t:8*ss(5.7,5.9,t)-3*pk(t)),z=2,rate=30)
    push=6.75
    def wp(t):
        dp=(0 if t<hits[3] else 70 if t<hits[7] else 160 if t<hits[11] else 270)*k*.8 if t<snap else 75;g=dict(x=70*(1-pk(t))-dp*pk(t),turn=9*(1-pk(t))-3)
        if snap<t<5.0:g.update(x=70+90*ss(snap,snap+.2,t)-90*ss(4.2,4.8,t),turn=6+8*ss(snap,snap+.2,t)-8*ss(4.2,4.8,t))
        if 5.45<t<push:g['turn']=8-14*ss(5.75,5.95,t)*(1-ss(6.35,6.44,t))-9*pk(t);g['x']=70-145*pk(t)
        if t>push:u=t-push;g=dict(x=70+20*u,y=70*u+260*u*u,turn=6+10*u)   # slides down, eyes on the bear
        if t>7.95:u=ss(7.95,8.1,t);g=dict(x=70-145*pk(t),y=900*(1-u)+1500*ss(8.6,8.95,t),turn=5-6*pk(t))
        return g
    s.put('flicker',edge-20,1185,1000,(.0,.01),f=wp,parts=P30(head=lambda t:-4*pk(t)),z=6,rate=30)
    for i in range(18):
        q=(hits+[snap,snap+.02,snap+.04,snap+.06])[i];leaf(s,LV[i%14],edge-60,1190,70+20*(i%4),(lambda q,i:lambda t:(lambda u:dict(x=(200+90*(i%5))*u*(1 if i%3 else -1),y=-(500+60*(i%4))*u+1700*u*u,turn=700*u+i*40,show=0<u<1.2))(t-q))(q,i),z=8)
    for sg in(-1,1):s.put('photo-smoke-low',250,G+60,300,'foot',f=(lambda sg:lambda t:(lambda u:dict(x=sg*500*u,s=.5+u,sy=1-ss(.6,1.1,u)*.9,show=0<u<1.1))(t-snap-.8))(sg),z=7,rate=30,flip=sg>0)
    s.put('sensitive-fern',2560,2420,1000,f=lambda t:dict(turn=2*sin(t*1.2)+6*spring(t-snap-.8,1.5,2)),z=9,depth=1.2)
    s.cam=lambda t:(mix(1450,1380,ss(3.3,4,t))-5*pk(t),mix(1130,1010,ss(3.3,4,t))+36*spring(t-snap-.82,3.5,4),mix(1.35,1.02,ss(3.0,3.9,t))+.3*ss(4.5,5.6,t));s.save()

@shot
def ant_haul():
    s=Shot('ant-haul',9.6,.8,(3,112));go=3.97
    slab(s,'boards',-300,-60,scale=1.25,quiet=False)
    pull2=6.65
    g2=lambda t:(lambda u:-(500*u+3400*u*u))(max(0,t-pull2))+5*sin(t*50)*(6.35<t<pull2)
    s.bg('leaves-ground',False,1,1.25);m=s.cast[-1];q=list(m['_']);q[4]=lambda t:dict(x=g2(t));q[8]=30;m['_']=tuple(q);m['z']=-40;m['name']='leaves'
    mv=lambda t:(lambda u:1500*u*u*(u<.6)+(540+1850*(u-.6))*(u>=.6))(max(0,t-go))+6*sin(t*40)*(3.5<t<go)
    s.bg('cloth-check',True,1,.96);m=s.cast[-1];q=list(m['_']);q[4]=lambda t:dict(x=mv(t),turn=.6*sin(t*20)*(t>go));q[8]=30;m['_']=tuple(q);m['z']=-30;m['name']='cloth'
    A_=tn(flat('ant'),.0,.42);b=mask('ant')
    parts=[('body',A_,(480,600),0)]
    def ant(name,f,h=400,z=5):pic(s,name,parts,x=0,y=0,h=h,pivot='mid',f=f,z=z,rate=30)
    I=[('apple',760,1200,760,-12,1.7,6),('wooden-spoon',900,2060,560,70,.35,3),('pocket-watch',560,820,1500,-14,1.9,4),('rag-doll',860,1960,1500,64,.75,5)]
    for j,(n,h,x,y,a,t0,k) in enumerate(I):
        off=lambda t,t0=t0:720*max(0,t-t0)
        s.put(n,x,y,h,'mid',f=(lambda off,a,t0:lambda t:dict(x=off(t),y=10*sin(t*21)*(t>t0-.4),turn=a+3.5*sin(t*13)*(t>t0-.4),s=1+.04*(t>t0-.3)))(off,a,t0),z=4,rate=30)
        for i in range(k):
            ww=[820,900,460,760][j];hh=[330,60,300,250][j];ax_=x+((i+.5)/k-.5)*ww;ay=y+(hh if i%2 else -hh)*(1-.35*abs((i+.5)/k-.5)*2)
            def g(t,ax=ax_,ay=ay,i=i,off=off,t0=t0):
                arr=t0-.45+.05*i;u=1-(1-lin(arr-.9,arr,t))**1.4;return dict(x=mix(ax-1900,ax,u)+off(t)+9*sin(t*27+i),y=ay+8*sin(t*31+2*i),turn=90+9*sin(t*23+i),show=t>arr-.9)
            ant(f'ant{j}{i}',g,z=3 if i%2 else 5)
    for i in range(14):   # the cloth goes too
        y=170+(i%7)*300;x=(2820 if i<7 else 150)
        def g(t,x=x,y=y,i=i):
            arr=3.5+.03*(i%7);u=lin(arr-1.1,arr,t);return dict(x=mix(-300,x,u)+mv(t)+8*sin(t*27+i),y=y+9*sin(t*33+i),turn=90+8*sin(t*25+i),show=t>arr-1.1)
        ant(f'antc{i}',g,z=6)
    tg=8.12   # and then they take the toad too
    tx_=lambda t:620*max(0,t-tg)+260*max(0,t-tg)**2
    s.put('toad-from-above',1440,1130,1050,'mid',f=lambda t:dict(x=tx_(t),y=12*sin(t*21)*(t>tg),turn=-10*ss(7.2,7.3,t)+20*ss(7.45,7.55,t)-10*ss(7.75,7.85,t)+3.5*sin(t*13)*(t>tg),s=1+.05*(t>tg)),parts=dict(lfore=lambda t:-3*sin(t*17)*(t>tg),rfore=lambda t:3*sin(t*17)*(t>tg)),z=4,rate=30);s.cast[-1]['z']=-55
    for i in range(8):
        def g(t,i=i):
            arr=tg-.35+.04*i;ax_=1440+((i//2+.5)/4-.5)*900;ay=1130+(610 if i%2 else -610);u=1-(1-lin(arr-.7,arr,t))**1.4;return dict(x=mix(ax_-2300,ax_,u)+tx_(t)+9*sin(t*27+i),y=ay+8*sin(t*31+2*i),turn=90+9*sin(t*23+i),show=t>arr-.7)
        ant(f'antt{i}',g,z=-54)
    # the last one comes, sees that nothing is left, and takes the ground
    lt=tn(flat('ant'),.0,1)
    def late(t):
        u=t-4.55
        if t<pull2-.45:x=-300+2300*ss(0,.95,u);tu=90+(40*sin((u-.95)*9) if u>.95 else 8*sin(t*25));return dict(x=x,y=1100+8*sin(t*31)*(u<.95),turn=tu,show=u>0)
        return dict(x=2000+g2(t)+6*sin(t*40),y=1100+8*sin(t*31),turn=mix(90,-90,ss(pull2-.45,pull2-.25,t))+7*sin(t*30),show=True)
    pic(s,'late',[('body',lt,(480,600),0)],x=0,y=0,h=820,pivot='mid',f=late,z=8,rate=30)
    s.cam=lambda t:(mix(1300,1440,ss(.5,3,t)),1080,mix(1.2,1.0,ss(.5,3,t))+.22*ss(6.2,6.9,t)*(1-ss(7.6,7.9,t)));s.save()

@shot
def waggle_dance():
    s=Shot('waggle-dance',8.6,.1,(72,120));b=.5;cut=99
    hc=flat('honeycomb-sheet');bb=mask('honeycomb-sheet');hc=tn(hc.crop((bb[0]+6,bb[1]+6,bb[2]-6,bb[3]-6)),.03,.72);hc=hc.resize((int(hc.width*.7),int(hc.height*.7)),Image.LANCZOS)
    for i in range(2):fig(s,f'comb{i}',hc,1440+(i-.5)*1860,1080,2392,flip=bool(i),z=-50,f=lambda t:dict(show=t<cut))
    def dance(t,k=0):
        U=t/(b*4)+k;u=U%1;sd=1 if int(U)%2 else -1
        if u<.5:return 0,360-720*u/.5,0,1
        a=pi*(u-.5)/.5;return sd*380*sin(a),-360+720*(1-cos(a))/2,sd*180*(u-.5)/.5,0
    halt,solo=4.0,5.0;ck=lambda t:t if t<halt else halt if t<6.6 else halt+t-6.6
    def bee(cx,cy,h,k,sc,t1,rig='honeybee',i=0):
        def f(t):
            q=ck(t);x,y,a,w=dance(q,k);e=ss(t1,t1+.4,t);st=(t<halt or t>6.6);g=dict(x=cx+sc*x*e+44*sc*w*sin(t*40)*e*st,y=cy+sc*y*e,turn=a+17*w*sin(t*40)*e*st)
            if rig=='bumblebee':
                u=ss(halt+.1,halt+.55,t);v=ss(7.0,7.5,t);g['x']=mix(g['x'],620,u);g['y']=mix(g['y'],1700,u)
                if t>halt:g['turn']=mix(g['turn'],50,u)+13*sin(t*40)*ss(6.6,6.8,t);
            elif t>halt:
                th=math.degrees(math.atan2(1080-g['y'],1440-g['x']))+90;u=ss(halt+.15,halt+.4,t);d=(th-g['turn']+180)%360-180;g['turn']+=d*u*(1-ss(6.6,6.8,t))
                g['s']=1+.13*max(0,sin(pi*((t-solo)/(b/2))-i*.63))*(solo<t)
            return g
        on_=lambda t,k=k:dance(ck(t),k)[3] and (t<halt or t>6.6)
        P=P30(wing_left=lambda t:15*sin(t*50)*bool(on_(t) or t>solo+.4),wing_right=lambda t:-15*sin(t*50)*bool(on_(t) or t>solo+.4));P['abdomen']=dict(f=lambda t:8*sin(t*40)*bool(on_(t)),rate=30)
        s.put(rig,0,0,h,'mid',f=f,parts=P,z=5,rate=30)
    bee(1440,1080,900,0,1,0,'bumblebee')
    for i in range(10):
        a=2*pi*i/10+pi/10;bee(1440+1110*cos(a),1080+850*sin(a),430,0 if i%2 else .5,.36,1.6+.12*i,i=i)
    # a robber comes down and does it better
    def rob(t):
        u=lin(halt-.25,halt+.15,t);g=dict(x=0,y=0,s=mix(3.4,1,u*u)*(1-.1*spring(t-halt-.15,3,4)),turn=mix(40,0,u)+6*sin(t*2)*(t>halt+.2),show=t>halt-.25)
        if t>solo:q=(t-solo);n=int(q/b);f=q/b-n;g['x']=230*sin(pi*q/b)*1.0+46*sin(t*42)*(n%2==0);g['turn']=22*sin(pi*q/b)+(360*ss(0,.8,f) if n%4==3 else 0);g['y']=-120*abs(sin(pi*q/b))
        return g
    fig(s,'moth',tn(flat('deaths-head-moth'),.22,1,.6),1440,1080,860,'mid',f=lambda t:(lambda g:dict(g,sx=1+.10*sin(t*(38 if t>solo else 3))))(rob(t)),z=7,rate=30)
    s.cam=lambda t:(1440,1080,mix(1.75,1.0,ss(1.0,2.6,t))+.07*spring(t-halt-.15,4,4)+.10*ss(solo,8.6,t));s.save()

@shot
def glider_night():
    s=Shot('glider-night',9,.1,(33,96));lnd=2.2;up=3.6;sh=6.6
    s.bg('sky-sunset',quiet=False,depth=.15,scale=1.25);s.cast[-1]['_']=(1440,1000)+s.cast[-1]['_'][2:]
    H=3300;X,Y=1300,3950   # the stag's feet, far below the picture
    rise=lambda t:ss(up,up+1.3,t)
    shake=lambda t:9*sin((t-sh)*26)*ss(sh,sh+.1,t)*(1-ss(sh+.7,sh+.9,t))
    st=lambda t:dict(y=930*(1-rise(t))+26*spring(t-lnd,1.8,3.5),turn=.8*sin(t*1.1)+.7*shake(t),x=6*shake(t))
    im=flat('stag');fig(s,'stag',tn(im,.02,1,.7),X,Y,H,(.62,1),f=st,z=0,rate=30)
    wide(s,'photo-pine-tops',4300,1890,z=5,depth=1.1)
    def seat(px,py):   # a place on the antlers, in parts of the figure
        def g(t):
            q=st(t);a=math.radians(q['turn']);vx,vy=(px-.62)*H*896/1097,(py-1)*H;return X+q['x']+vx*cos(a)-vy*sin(a),Y+q['y']+vx*sin(a)+vy*cos(a)
        return g
    def glide(name,seatp,t0,h,x0,y0,fl=False,sit='snowy-owl',hs=560,d=1.5,off=(0,0)):
        S_=seat(*seatp)
        def f(t):
            u=lin(t0-d,t0,t);x,y=S_(t0);e=u;return dict(x=mix(x0,x+60,e),y=mix(y0,y-160,e)+230*sin(pi*e)*(1-.3*e),turn=(-10+34*ss(.75,1,u))*(-1 if fl else 1),s=mix(.8,1,u),show=t0-d<=t<t0)
        s.put('owl-flying',0,0,h,'mid',flip=fl,f=f,parts=P30(wing=lambda t:12*sin(t*(6 if t<t0-.5 else 30)),wing_far=lambda t:-12*sin(t*(6 if t<t0-.5 else 30)),tail=lambda t:8*sin(t*5)),z=3,rate=30,name=name+'-fly')
        def g(t):
            x,y=S_(t);j=max(0,t-sh);hop=(-520*sin(pi*lin(sh+.05,sh+.85,t))) if t>sh else 0
            return dict(x=x+off[0],y=y+off[1]+hop,turn=(8*spring(t-t0,1.7,2.5)+(6*sin(t*22) if hop else 0)),sy=1-.16*spring(t-t0,2.4,4)-.18*spring(t-sh-.85,2.4,4),show=t>=t0)
        s.put(sit,0,0,hs,(.4,1),flip=fl,f=g,parts=dict(head=lambda t:5*sin(t*1.7+t0)),z=4,rate=30,name=name)
    glide('owl',(.60,.035),lnd,560,3300,300,hs=640)
    glide('owl2',(.42,.03),5.3,420,-500,300,True,'small-owl',430)
    glide('owl3',(.755,.09),5.9,380,3400,700,False,'small-owl',380)
    s.cam=lambda t:(mix(1500,1440,rise(t)),mix(1330,1080,rise(t)),1.45-.45*rise(t)+.05*ss(7.4,9,t));s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

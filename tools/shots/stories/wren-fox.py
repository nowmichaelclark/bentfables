# The wren and the fox: read by tools/shots/story_kit.py, which has fig(), night() and the others.
# ==== the place. A view is (x, y, how large): this point of the photo of the tree is in the middle of the frame
import json as _j
def V(v,x,y):return 1440+(x-v[0])*v[2],1080+(y-v[1])*v[2]
WIDE=(1024,683,1.58);MID=(1290,690,2.55);TWIG=(1650,560,4.6);HOLE=(1440,520,6.2);HEAD=(960,800,3.6);STK=(900,690,3.3);GROUND=(1125,985,4.1)
SH=lambda t,T,a=1,w=3.2,d=3:sum(a*e(-(t-c)*d)*sin(2*pi*w*(t-c)) for c in T if c<=t<c+2.5)
def tree(on,v,front=True,fork=None,stick=None,nest=True):
    K=v[2];x,y=V(v,0,0);fig(nm('oa'),'wrenfox-oak',x,y,K,-60,on)
    if nest:fig(nm('ne'),'wrenfox-nest',*V(v,1430,512),.085*K,-58,on,lambda t:dict(sy=.115/.085))
    fig(nm('st'),'wrenfox-stick',*V(v,100,1064),K,4,on,(lambda t:dict(turn=stick(t))) if stick else None,24)
    fig(nm('fo'),'wrenfox-fork',*V(v,1500,862),K/3,5,on,(lambda t:dict(turn=fork(t))) if fork else None,24)
    if front:fig(nm('fr'),'wrenfox-front',x,y,K,6,on)
FXX,FXY=1150,1046
def fox(pose,on,v,f=None,ear=None,dx=0,dy=0,k=.481):
    K=v[2];X,Y=V(v,FXX+dx,FXY+dy);kk=k*K;br=lambda t:dict(sy=1+.011*sin(2*pi*t/3.6))
    g=(lambda t:dict(br(t),**f(t))) if f else br
    fig(nm('sh'),'clover-shade',X-30*K,Y-14*K,1000*K/480,-3,on,lambda t:dict(sy=.30),al=.8)
    fig(nm('fx'),'wrenfox-'+pose,X,Y,kk,0,on,g,12,flip=-1)
    if ear:
        def h(t):
            d=g(t);return dict(x=d.get('x',0)-80*kk,y=d.get('y',0)-505*kk*d['sy'],turn=ear(t))
        fig(nm('fxe'),'wrenfox-asleep-ear',X,Y,kk,1,on,h,24,flip=-1)
WR={'stands':((1120,1035),(1470,500),(627,330)),'low':((1050,1120),(1370,590),(563,632)),'picks':((900,1430),(1350,985),(313,1432)),'bold':((960,1105),(1430,620),(400,470))}
WK=.141
def wren(pose,on,v,x,y,f=None,flip=1,tail=None,blink=(),leaf=None,tuft=False,z=7,turn=0,size=1,clip=None):
    c0=len(s.cast)
    """x, y: its feet, in the photo of the tree. flip 1: it looks to the left"""
    K=v[2];k=WK*K*size;X,Y=V(v,x,y);pin,tp,beak=WR[pose];g0=f or (lambda t:{})
    def g(t):
        d=g0(t);return dict(x=d.get('x',0)*K,y=d.get('y',0)*K,turn=turn+d.get('turn',0),sx=d.get('sx',1),sy=d.get('sy',1)*(1+.008*sin(2*pi*t/.8)))
    def at(p,extra=None):
        def h(t):
            d=g(t);a=(p[0]-pin[0])*k*flip*d['sx'];b=(p[1]-pin[1])*k*d['sy'];r=math.radians(d['turn'])
            return dict(x=d['x']+a*cos(r)-b*sin(r),y=d['y']+a*sin(r)+b*cos(r),turn=(d['turn'] if extra is None else extra(t,d)))
        return h
    fig(nm('wt'),f'wrenfox-wren-{pose}-tail',X,Y,k,z-1,on,at(tp,lambda t,d:d['turn']+flip*(tail(t) if tail else 1.2*sin(1.7*t))),24,flip=flip)
    fig(nm('wr'),f'wrenfox-wren-{pose}',X,Y,k,z,on,g,24,flip=flip)
    if blink:fig(nm('wl'),f'wrenfox-wren-{pose}-lid',X,Y,k,z+1,on,g,24,flip=flip,al=lambda t:1 if any(a<=t<a+.1 for a in blink) else 0)
    if leaf:fig(nm('wle'),'clover-leaf',X,Y,.108*K*size,z+1,on,at((beak[0]+18,beak[1]+4),lambda t,d:leaf(t)),24,pin=(54,-272))
    if tuft:fig(nm('wtu'),'wrenfox-tuft',X,Y,.135*K*size,z+1,on,at((beak[0]+4,beak[1]+6),lambda t,d:10+3*sin(7*t)),24,pin=(0,-40));fig(nm('wtv'),'wrenfox-tuft-loose',X,Y,.150*K*size,z+1,on,at((beak[0]+4,beak[1]+6),lambda t,d:4+7*sin(5*t+1)),24,pin=(0,-40))
    if clip:
        for m in [m for m in s.cast[c0:] if m['name'].startswith('wr')]:s.more.setdefault(m['name'],{}).update(inside=dict(points=[[round(float(x),1),round(float(y),1)] for x,y in clip]))
CLIP=None
dang=lambda t,p=0:12+5*sin(3.1*t+p)
def jump(a,b,x0,y0,x1,y1,h):
    """from one place to the other, in the photo of the tree"""
    def g(t):u=min(1,max(0,(t-a)/(b-a)));return dict(x=x0+(x1-x0)*u,y=y0+(y1-y0)*u-4*h*u*(1-u))
    return g
def low(on,L_,f=None):
    for i,(kind,x,y,k,r) in enumerate(L_):fig(nm('li'),f'wrenfox-leaf-{kind}',x,y,k,40+i,on,lambda t,i=i,r=r:dict(turn=r+(f(t,i)[1] if f else 0),y=(f(t,i)[0] if f else 0),sy=.42),24 if f else 1)
def litter(on,L_,z=40,f=None):
    for i,(kind,x,y,k,r,al) in enumerate(L_):
        n=nm('li');fig(n,f'bank-leaf-{kind}',x,y,k,z+i%5,on,lambda t,i=i,r=r:dict(turn=r+(f(t,i)[1] if f else 0),y=(f(t,i)[0] if f else 0),sy=.55),24 if f else 1)
PCH=(1795,572)                                             # where it stands on the fork
# ==== 1. the wish (0-11): the wren with its leaf, the hole, the fox in the way
A=[(0,4.4)];dip=lambda t:2.4*e(-(t-.55)*2.6)*cos(2*pi*1.9*(t-.55)) if t>.55 else 0
tree(A,TWIG,fork=dip,front=False)
land=lambda t:dict(jump(.22,.55,150,-150,0,0,10)(t),y=jump(.22,.55,150,-150,0,0,10)(t)['y']+(5.0*dip(t) if t>.55 else 0))
wren('low',[(.22,1.5)],TWIG,*PCH,land,turn=-9,tail=lambda t:-10*e(-(max(t,.55)-.55)*3)*cos(12*(t-.55)),leaf=dang)
wren('stands',[(1.5,3.1)],TWIG,*PCH,lambda t:dict(y=5*dip(t)),turn=-9,tail=lambda t:10*SH(t,(1.6,),1,3,4),leaf=dang,blink=(2.3,))
wren('low',[(3.1,4.4)],TWIG,*PCH,turn=-7,tail=lambda t:10*SH(t,(3.2,),1,3,4),leaf=dang,blink=(3.7,))
night(A,1100,1000,0.22,6)
A=[(4.4,6.6)];tree(A,HOLE,front=False);night(A,1420,1000,0.26,5)
A=[(6.6,11)];tree(A,WIDE);fox('asleep',A,WIDE,ear=lambda t:0)
fig(nm('sw'),'clover-shade',*V(WIDE,1782,512),330*WIDE[2]/480,-50,A,lambda t:dict(sy=1.75),al=.80)
wren('low',[(6.6,8.6)],WIDE,*PCH,turn=-8,leaf=dang);wren('stands',[(8.6,10.2)],WIDE,*PCH,turn=-8,leaf=dang);wren('low',[(10.2,11)],WIDE,*PCH,turn=-8,leaf=dang)
night(A,1750,1000,0.25,6)
# ==== 2. the first try (11-20): down the fork, the twig cracks, an ear
A=[(11,15.2)];crack=lambda t:(1.2*SH(t,(12.35,13.5),1,2.4,3.5)+(3.4*(1-e(-(t-14.35)*9))*(1+.4*e(-(t-14.35)*3)*cos(22*(t-14.35))) if t>14.35 else 0))
tree(A,MID,fork=crack);fox('asleep',A,MID,ear=lambda t:0)
P1,P2,P3=PCH,(1690,618),(1580,672)
wren('low',[(11,12.0)],MID,*P1,turn=-8,leaf=dang);wren('stands',[(12.0,12.3)],MID,*P1,jump(12.0,12.3,0,0,P2[0]-P1[0],P2[1]-P1[1],22),turn=-14,leaf=dang)
wren('low',[(12.3,13.2)],MID,*P2,turn=-20,leaf=dang,tail=lambda t:10*SH(t,(12.35,),1,3,4));wren('stands',[(13.2,13.5)],MID,*P2,jump(13.2,13.5,0,0,P3[0]-P2[0],P3[1]-P2[1],22),turn=-22,leaf=dang)
wren('low',[(13.5,14.35)],MID,*P3,turn=-26,leaf=dang);wren('stands',[(14.35,15.2)],MID,*P3,lambda t:dict(y=16*(1-e(-(t-14.35)*9))),turn=-18,leaf=dang,tail=lambda t:18*e(-(t-14.35)*3)*cos(16*(t-14.35)))
night(A,1500,1000,0.26,6)
A=[(15.2,17.4)];tree(A,HEAD);fox('asleep',A,HEAD,ear=lambda t:-15*ss(15.7,15.85,t)+22*ss(16.3,16.5,t)-7*ss(17.0,17.3,t));night(A,1650,1000,0.26,6)
A=[(17.4,20)];tree(A,TWIG,fork=lambda t:3.4+1.0*SH(t,(17.7,18.9),1,2,2),front=False)
wren('stands',[(17.4,17.7)],TWIG,1690,622,jump(17.4,17.7,-80,40,0,0,14),turn=-12,leaf=dang)
wren('low',[(17.7,18.6)],TWIG,1690,622,turn=-20,leaf=dang,blink=(18.1,),tail=lambda t:12*SH(t,(17.7,),1,3,3))
wren('stands',[(18.6,18.95)],TWIG,1690,622,jump(18.6,18.95,0,0,330,-190,10),flip=-1,turn=-18,leaf=dang);night(A,1100,1000,0.26,6)
# ==== 3. from the other side (20-29): the bent stick sinks on the head of the fox
SX=[(560,646),(655,638),(745,644)];LAND=[20.5,22.3,23.9]
sink=lambda t:.8*ss(20.5,20.7,t)+1.7*ss(22.3,22.6,t)+3.9*ss(23.9,24.6,t)+.9*SH(t,LAND,1,1.7,2.2)
A=[(20,25.8)];tree(A,STK,stick=sink);TOUCH=24.55
fox('asleep',[(20,25.1)],STK,ear=lambda t:-9*ss(24.6,24.75,t)+14*ss(24.85,25.0,t));fox('deep',[(25.1,25.8)],STK)
def onst(i):
    x,y=SX[i];return lambda t:dict(y=math.radians(sink(t))*(x-100)*.97,x=-math.radians(sink(t))*(y-1064))
def hopst(a,b,i):
    j=jump(a,b,0,0,SX[i+1][0]-SX[i][0],SX[i+1][1]-SX[i][1],26);o=onst(i)
    return lambda t:dict(x=j(t)['x']+o(t)['x'],y=j(t)['y']+o(t)['y'])
wren('stands',[(20.2,20.5)],STK,*SX[0],jump(20.2,20.5,-120,-110,0,0,8),flip=-1,leaf=dang)
wren('low',[(20.5,21.4)],STK,*SX[0],onst(0),flip=-1,turn=-8,leaf=dang);wren('stands',[(21.4,22.3)],STK,*SX[0],lambda t:hopst(22.0,22.3,0)(t),flip=-1,turn=-5,leaf=dang)
wren('low',[(22.3,23.2)],STK,*SX[1],onst(1),flip=-1,leaf=dang,blink=(22.8,));wren('stands',[(23.2,23.9)],STK,*SX[1],hopst(23.6,23.9,1),flip=-1,leaf=dang)
wren('low',[(23.9,25.15)],STK,*SX[2],onst(2),flip=-1,turn=5,leaf=dang,tail=lambda t:-9*SH(t,(24.0,24.6),1,3,3))
wren('stands',[(25.15,25.8)],STK,*SX[2],onst(2),flip=-1,turn=7,tail=lambda t:-16*SH(t,(25.2,),1,3,3))
LK=.108
def drop(t):
    u=max(0,t-25.15);return dict(x=(835+onst(2)(t)['x']+20*u+16*sin(3*u)-STK[0])*STK[2],y=(585+onst(2)(25.15)['y']+30*u+44*u*u-STK[1])*STK[2],turn=12+70*u,sy=.9-.4*abs(sin(3*u)))
fig('leafa','clover-leaf',1440,1080,LK*STK[2],9,[(25.15,25.8)],drop,30);night(A,1500,1000,0.27,6)
# ==== 4. the leaf lies on its cheek (25.8-32)
LX,LY=948,905
A=[(25.8,32)];tree(A,HEAD,stick=lambda t:6.4);fox('deep',A,HEAD)
def fall(t):
    u=min(1,(t-25.8)/2.3);h=HEAD[2];return dict(x=(LX-HEAD[0]-58*(1-u)+44*sin(5.5*u)*(1-u))*h,y=(LY-HEAD[1]-228*(1-u**1.15))*h+(1.6*sin(2*pi*t/3.6)*h if u>=1 else 0),turn=58+132*u+26*sin(7*u)*(1-u),sy=.62+.30*abs(sin(5*u))*(1-ss(.9,1,u)))
fig('leafb','clover-leaf',1440,1080,LK*HEAD[2],3,[(25.8,32)],fall,30);night(A,1550,1100,0.29,6)
# ==== 5. the wren scolds (32-38), one eye opens (38-43)
A=[(32,38)];bob=(32.5,32.95,33.4,34.6,35.0,35.4,35.8,36.9,37.3);VS=(770,610,4.6)
tree(A,VS,stick=lambda t:5.6+.8*SH(t,bob,.5,2.6,4),front=False);SC=(745,702)
up=lambda t:sum(math.exp(-((t-b-.12)/.09)**2) for b in bob);D5=lambda t:dict(y=3.5*SH(t,bob,.5,2.6,4))
seg=[32]+[x for b in bob for x in (b,b+.26)]+[38]
wren('stands',[(a,b) for a,b in zip(seg[0::2],seg[1::2])],VS,*SC,lambda t:D5(t),flip=-1,turn=4,tail=lambda t:-26*up(t)-6,blink=(34.1,36.4))
wren('low',[(b,b+.26) for b in bob],VS,*SC,lambda t:D5(t),flip=-1,turn=4,tail=lambda t:-40*up(t)-10)
night(A,1500,950,0.29,6)
A=[(38,43)];kE=2.33
fig('eye','wrenfox-eye',1475,2498,kE,0,A,lambda t:dict(sy=1+.006*sin(2*pi*t/3.6)),10,flip=-1)
opn=lambda t:2 if t<39.5 or 41.55<=t<41.68 else 1 if t<39.72 or 41.68<=t<41.78 or 41.45<=t<41.55 else 0
for i in(1,2):fig(f'lid{i}',f'wrenfox-eye-lid-{i}',1475,2498,kE,1,A,lambda t:dict(sy=1+.006*sin(2*pi*t/3.6)),10,flip=-1,al=lambda t,i=i:1 if opn(t)==i else 0)
fig('leafe','clover-leaf',850,1375,1.33,3,A,lambda t:dict(turn=200,sy=.72,y=5*sin(2*pi*t/3.6)),10)
RL=random.Random(4)
def row(y,k0,k1,n,seed,al=1):
    r=random.Random(seed);return [(r.choice((1,3,4)),-100+3100*i/(n-1)+r.uniform(-90,90),y+r.uniform(-40,60),r.uniform(k0,k1),r.uniform(0,360),al) for i in range(n)]
night(A,1450,1100,0.31,6);dusk(A,.05)
# ==== 6. the head comes up (43-53)
A=[(43,44.2)];tree(A,VS,stick=lambda t:5.6+.8*SH(t,(43.55,),1,2.4,3),front=False)
wren('stands',[(43,43.3)],VS,*SC,flip=-1,turn=4,tail=lambda t:-8);wren('low',[(43.3,43.55)],VS,*SC,jump(43.3,43.55,0,0,-38,-2,16),flip=-1,turn=0,tail=lambda t:-24)
wren('low',[(43.55,44.2)],VS,SC[0]-38,SC[1]-2,flip=-1,turn=2,tail=lambda t:-22*SH(t,(43.56,),1,3,3)-8);night(A,1500,950,0.16,6)
A=[(44.2,49.4)];VM=(960,740,2.5);tree(A,VM,stick=lambda t:5.6+.6*SH(t,(46.9,),1,2,2.5))
fox('up',A,VM,dy=6)
def slide(t):
    u=ss(44.4,45.9,t);h=VM[2];return dict(x=(LX-62*u-26*sin(pi*u)-VM[0])*h,y=(LY+165*u*u-VM[1])*h,turn=200-120*u,sy=.62+.18*u)
fig('leafc','clover-leaf',1440,1080,LK*VM[2],8,A,slide,30)
W6=lambda t:dict(y=2*SH(t,(46.9,),1,2,2.5))
wren('low',[(44.2,46.5)],VM,SC[0]-38,SC[1]-2,flip=-1,turn=5,blink=(45.4,))
wren('stands',[(46.5,46.8)],VM,SC[0]-38,SC[1]-2,jump(46.5,46.8,0,0,83,8,18),flip=-1,turn=5);wren('stands',[(46.8,49.4)],VM,SC[0]+45,SC[1]+6,W6,flip=-1,turn=7,tail=lambda t:-20*SH(t,(46.9,48.2),1,2.4,2.5)-8,blink=(47.7,))
night(A,1450,1050,0.29,6)
A=[(49.4,51.6)];fig(nm('oa'),'wrenfox-oak',*V((1150,800,5),0,0),5,-60,A);fig('lk','wrenfox-looks',1400,2230,1.5,0,A,lambda t:dict(sy=1+.006*sin(2*pi*t/3.6)),10,flip=-1);night(A,1350,1100,0.29,6)
A=[(51.6,53.6)];tree(A,VS,stick=lambda t:5.6,front=False);wren('stands',[(51.6,53.6)],VS,SC[0]+20,SC[1]+4,flip=-1,turn=6,tail=lambda t:-14,blink=(52.4,),size=1.1);night(A,1500,950,0.29,6)
# ==== 7. the fox gives way (53.6-66)
A=[(53.6,56.0)];tree(A,VM,stick=lambda t:5.6+.9*SH(t,(55.4,),1,1.6,2))
fox('blink',[(53.6,55.0)],VM,dy=6);jit=lambda t:dict(x=9*sin(2*pi*7*t),turn=2.2*sin(2*pi*7*t+1));fox('shake',[(55.0,56.0)],VM,jit,dy=6)
wren('low',A,VM,SC[0]+45,SC[1]+6,flip=-1,turn=7,tail=lambda t:-14*SH(t,(55.1,),1,3,2.5))
fig('leafd','clover-leaf',1440,1080,LK*VM[2],8,[(53.6,56.0),(57.3,59.2)],lambda t:slide(49),1);night(A,1450,1050,0.17,6)
RS=-2.4;UPS=lambda t:5.6+(RS-5.6)*ss(56.45,56.75,t)+1.7*SH(t,(56.75,),1,1.5,1.6)
def ride(ang,x,y):
    """what lies on the stick at 5.6 degrees goes with it"""
    def g(t):r=math.radians(ang(t)-5.6);a,b=x-100,y-1064;return dict(x=a*cos(r)-b*sin(r)-a,y=a*sin(r)+b*cos(r)-b,turn=math.degrees(r))
    return g
A=[(56.0,57.3)];VT=(770,585,4.4);tree(A,VT,stick=UPS,front=False)
wren('low',[(56.0,56.6)],VT,SC[0]+20,SC[1]+4,ride(UPS,SC[0]+20,SC[1]+4),flip=-1,turn=6,tail=lambda t:-10,blink=(56.2,));wren('stands',[(56.6,57.3)],VT,SC[0]+20,SC[1]+4,ride(UPS,SC[0]+20,SC[1]+4),flip=-1,turn=6,tail=lambda t:-26*SH(t,(56.6,),1,2.6,2.4)-8);night(A,1500,1000,0.16,6)
A=[(57.3,59.2)];tree(A,VM,stick=UPS);fox('sits',A,VM,dx=150,dy=-2,k=.55)
wren('low',A,VM,SC[0]+20,SC[1]+4,ride(UPS,SC[0]+20,SC[1]+4),flip=-1,turn=6,blink=(58.2,))
night(A,1450,1050,0.30,6)
A=[(59.2,66.4)];STEP=(59.9,60.5,61.1,61.8,62.6);WQ=lambda t:RS+.7*SH(t,STEP,1,2,3);VU=(722,512,4.6);tree(A,VU,stick=WQ,front=False)
wq=ride(WQ,*SC)
wren('low',[(59.2,60.9)],VU,*SC,wq,flip=-1,turn=5,tail=lambda t:-6,blink=(60.2,));wren('stands',[(60.9,62.2)],VU,*SC,wq,flip=-1,turn=5,blink=(61.6,))
wren('stands',[(62.2,64.0)],VU,SC[0]-10,SC[1],wq,flip=1,turn=2,blink=(63.2,));wren('low',[(64.0,66.4)],VU,SC[0]-10,SC[1],wq,flip=1,turn=2,tail=lambda t:8*SH(t,(64.1,),1,3,3),blink=(65.3,))
crn=lambda t,i:(-34*sum(math.exp(-((t-c-.1-(i%5)*.03)/.09)**2) for c in STEP if abs(i/4-(1-(c-59.9)/2.7))<.35),16*SH(t,[c for c in STEP if abs(i/4-(1-(c-59.9)/2.7))<.35],1,3,4))
low(A,[(1,250,2150,1.9,20),(3,900,2230,2.2,-60),(2,1500,2170,2.0,100),(1,2130,2220,2.2,200),(3,2700,2150,1.9,-20)],f=crn)
fig('pass','clover-shade',0,900,1,30,[(59.6,63.4)],lambda t:dict(x=mix(4300,-1700,(t-59.6)/3.8),sx=6.2,sy=11),24,al=lambda t:.62)
night(A,1500,950,0.29,6)
# ==== 8. the fur (66.4-84)
quiv=lambda t:9*SH(t,(84.0,),1,2.2,1.8) if t>82.4 else 0
def bed(on,v):
    fig(nm('bd'),'clover-shade',*V(v,FXX+40,FXY-30),700*v[2]/480,-3,on,lambda t:dict(sy=.42),al=.55)
    fig(nm('lf'),'clover-leaf',1440,1080,LK*v[2],8,on,lambda t:dict(x=(LX-62-v[0])*v[2],y=(LY+165-v[1])*v[2],turn=80+quiv(t),sy=.80),8)
TX,TY=1262,1004
def fur(on,v):
    fig(nm('tf'),'wrenfox-tuft',*V(v,TX,TY),.215*v[2],7,on,lambda t:dict(turn=2.2*sin(1.9*t)),12)
    fig(nm('tg'),'wrenfox-tuft-loose',*V(v,TX,TY),.24*v[2],8,on,lambda t:dict(turn=6*sin(1.6*t+1)+2.5*sin(3.7*t),sx=1+.05*sin(2.3*t)),15)
A=[(66.4,73.7),(75.5,79.2)];tree(A,GROUND,front=True,stick=lambda t:RS);bed(A,GROUND);fur([(66.4,73.7),(75.5,77.3)],GROUND)
B=[(73.7,75.5)];NEAR=(1262,985,6.4);tree(B,NEAR,nest=False,stick=lambda t:RS);fur(B,NEAR);night(B,1440,1100,0.19,5)
G1,G2,G3=(1075,1046),(1003,1060),(1215,1052)
wren('low',[(68.0,68.3)],GROUND,*G1,jump(68.0,68.3,140,-200,0,0,0),flip=1,z=9)
wren('stands',[(68.3,69.2)],GROUND,*G1,flip=1,z=9,tail=lambda t:-10*SH(t,(68.3,),1,3,3))
wren('low',[(69.2,69.45)],GROUND,*G1,jump(69.2,69.45,0,0,G2[0]-G1[0],G2[1]-G1[1],14),flip=1,z=9)
wren('low',[(69.45,70.2)],GROUND,*G2,flip=1,z=9);wren('low',[(70.2,73.0)],GROUND,*G2,lambda t:dict(turn=-9*ss(70.3,70.6,t)),flip=1,z=9,blink=(71.2,72.3))
wren('stands',[(73.0,73.7)],GROUND,*G2,flip=-1,z=9);wren('low',[(75.5,75.8)],GROUND,G2[0]+95,G2[1]-4,flip=-1,z=9)
wren('low',[(75.8,76.05)],GROUND,G2[0]+95,G2[1]-4,jump(75.8,76.05,0,0,G3[0]-G2[0]-115,G3[1]-G2[1]+4,16),flip=-1,z=9)
wren('low',[(76.05,76.4)],GROUND,G3[0]-20,G3[1],lambda t:dict(turn=8*ss(76.05,76.2,t)),flip=-1,z=9)
wren('picks',[(76.4,77.3)],GROUND,G3[0]-34,G3[1]+4,lambda t:dict(turn=3*sin(14*t)*ss(76.7,76.8,t)),flip=-1,z=9)
wren('stands',[(77.3,78.8)],GROUND,G3[0]-20,G3[1],flip=-1,z=9,tuft=True,tail=lambda t:-16*SH(t,(77.35,),1,3,3),blink=(78.0,))
wren('low',[(78.8,79.0)],GROUND,G3[0]-20,G3[1],jump(78.8,79.0,0,0,130,-330,0),flip=-1,z=9,tuft=True);night(A,1450,1100,0.31,6)
A=[(79.2,80.6)];tree(A,HOLE,front=False);HX,HY=1462,562
wren('low',[(79.4,79.65)],HOLE,HX,HY,jump(79.4,79.65,110,40,0,0,10),z=9,tuft=True,turn=3,size=.8)
wren('stands',[(79.65,80.6)],HOLE,HX,HY,z=9,tuft=True,turn=2,tail=lambda t:14*SH(t,(79.7,),1,3,3),blink=(80.15,),size=.8)
rimf=lambda on,v:fig(nm('ri'),'wrenfox-nest-rim',*V(v,1430,512),.085*v[2],11,on,lambda t:dict(sy=.115/.085))
rimf(A,HOLE);night(A,1420,1000,0.15,6)
A=[(80.6,82.4)];DOOR=(1440,515,8.6);tree(A,DOOR,front=False)
cl=[V(DOOR,1430+45*cos(q),512+41*sin(q)) for q in[2*pi*i/28 for i in range(28)]]
gone=lambda t:1-ss(81.45,81.95,t)
c0=len(s.cast)
wren('low',[(80.6,82.0)],DOOR,1414,566,lambda t:dict(x=-9*ss(80.95,81.1,t)-9*ss(81.3,81.45,t)-20*ss(81.5,81.95,t),y=1.4*sin(22*t)*(1 if 80.9<t<81.5 else 0)),z=2,size=.8,turn=-3,tail=lambda t:6+9*sin(16*t)*(1 if 80.9<t<81.5 else 0),clip=cl)
for m in s.cast[c0:]:s.more[m['name']]['fade']=(lambda t:(1 if t>=80.599 else 0)*gone(t),1/30)
for i,(x,al) in enumerate(((1400,1),(1396,1),(1402,1))):fig(nm('dd'),'clover-shade',*V(DOOR,x,512),.30*DOOR[2],4,A,lambda t:dict(sx=.80,sy=1.9,x=(34*ss(81.4,81.95,t))*DOOR[2]),24,al=al)
rimf(A,DOOR)
night(A,1420,1000,0.31,5)
A=[(82.4,L)];tree(A,WIDE,stick=lambda t:RS);bed(A,WIDE);night(A,1500,1300,0.36,6)

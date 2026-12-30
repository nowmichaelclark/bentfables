# The stone: read by tools/shots/story_kit.py, which has fig(), night() and the others.
def V(v,x,y):return 1440+(x-v[0])*v[2],1080+(y-v[1])*v[2]
WIDE=(1090,1500,2.06);MID=(1130,1470,3.0)
SX,SY,SK=1052,1672,.232
SH=lambda t,T,a=1,w=3.2,d=3:sum(a*e(-(t-c)*d)*sin(2*pi*w*(t-c)) for c in T if c<=t<c+2.5)
ROCK=[('1',640,1592,.155,-4),('2',1530,1668,.19,-3)]
def shd(on,v,x,y,w,al=.8,z=-2,f=None):fig(nm('sh'),'clover-shade',*V(v,x,y),w*v[2]/480,z,on,(lambda t:dict(f(t),turn=0,sy=.5)) if f else (lambda t:dict(sy=.5)),30 if f else 1,al=al)
def place(on,v,front=True,low=False):
    calm=v is WIDE;x,y=V(v,0,0);fig(nm('fl'),'stone-floor-calm' if calm else 'stone-floor',x,y,v[2],-60,on)
    if front:fig(nm('fr'),'stone-front-calm' if calm else 'stone-front-low' if low else 'stone-front',x,y,v[2],20,on)
    if calm:
        for n_,x_,y_,k_,z_ in ROCK:shd(on,v,x_,y_-20,760*k_/.17,.95,-6)
    for n,x,y,k,z in ROCK:shd(on,v,x,y-10,460*k/.17,.8,z-1);fig(nm('rk'),'stone-rock-'+n,*V(v,x,y),k*v[2],z,on)
    if front:
        for kind,x,y,k,r,sy in(('stone-leaf-2',566,1572,.36,24,.5),('stone-leaf-1',650,1584,.44,-18,.5),('stone-leaf-3',735,1566,.30,150,.55),('stone-leaf-1',1448,1650,.34,-24,.55),('stone-leaf-2',1540,1672,.34,160,.42)):fig(nm('bd'),kind,*V(v,x,y),k*v[2],21,on,lambda t,r=r,sy=sy:dict(turn=r,sy=sy))
OVER=[('bank-leaf-1',955,1552,.20,-35,.7,6),('bank-leaf-4',1128,1545,.30,60,.75,6),('bank-leaf-1',1066,1628,.30,150,.70,7),('bank-leaf-4',1018,1612,.40,-75,.85,8),('bank-leaf-1',1150,1640,.27,35,.6,8),('bank-leaf-4',1100,1668,.36,95,.5,9)]
COV=[('bank-leaf-1',930,1600,.30,-120,.62,9),('bank-leaf-4',1012,1632,.46,-80,.62,10),('bank-leaf-1',1080,1622,.36,165,.62,11),('bank-leaf-4',1160,1636,.44,60,.62,10),('bank-leaf-1',1205,1655,.28,20,.5,11),('bank-leaf-3',1060,1660,.26,95,.5,12)]
def buried(on,v):
    for kind,x,y,k,r,sy,z in COV:fig(nm('cv'),kind,*V(v,x,y),k*v[2],z,on,lambda t,r=r,sy=sy:dict(turn=r,sy=sy))
def leaves(on,v,f=None,skip=()):
    for i,(kind,x,y,k,r,sy,z) in enumerate(OVER):
        if i in skip:continue
        fig(nm('lv'),kind,*V(v,x,y),k*v[2],z,on,(lambda t,i=i,r=r,sy=sy:(lambda d:dict(x=d[0]*v[2],y=d[1]*v[2],turn=r+d[2],sy=sy))(f(t,i))) if f else (lambda t,r=r,sy=sy:dict(turn=r,sy=sy)),24 if f else 1)
BK=dict(shut=.245,crack=.272,nose=.272,face=.272)
def stone(on,v,pose='shut',f=None,sh=True,sink=0):
    if sh:shd(on,v,SX,SY-14,430)
    fig(nm('bx'),'stone-box-'+pose,*V(v,SX,SY+sink),BK[pose]*v[2],0,on,(lambda t:(lambda d:dict(d,x=d.get('x',0)*v[2],y=d.get('y',0)*v[2]))(f(t))) if f else None,24)
    fig(nm('lc'),'stone-lichen',*V(v,SX+58,SY+sink-178),.26*v[2],1,on,(lambda t:(lambda d:dict(d,x=d.get('x',0)*v[2],y=d.get('y',0)*v[2]))(f(t))) if f else None,24)
CK=dict(holds=.33,bites=.345,back=.33,takes=.33,sniffs=.33,runs=.285,carries=.215,looks=.24,sits=.175,eats=.175)
def chip(pose,on,v,x,y,f=None,flip=1,z=8,turn=0,sh=True):
    K=v[2];g=lambda t:(lambda d:dict(x=d.get('x',0)*K,y=d.get('y',0)*K,turn=turn+d.get('turn',0),sx=d.get('sx',1),sy=d.get('sy',1)*(1+.012*sin(2*pi*t/.55))))(f(t) if f else {})
    if sh:shd(on,v,x,y-6,230,.7,z-1,(lambda t:dict(x=g(t)['x'])) if f else None)
    fig(nm('ch'),'stone-chip-'+pose,*V(v,x,y),CK[pose]*K,z,on,g,30,flip=flip)
def dash(a,b,x0,y0,x1,y1,n=2,h=26):
    """n leaps from one place to the other"""
    def g(t):u=min(1,max(0,(t-a)/(b-a)));w=(u*n)%1 if u<1 else 0;return dict(x=x0+(x1-x0)*u,y=y0+(y1-y0)*u-4*h*w*(1-w),turn=(8*(1-2*w) if 0<u<1 else 0)*(1 if x1<x0 else -1))
    return g
def nut(on,v,x,y,f=None,turn=0,z=5,k=.33):fig(nm('nu'),'stone-nut',*V(v,x,y),k*v[2],z,on,(lambda t:(lambda d:dict(x=d.get('x',0)*v[2],y=d.get('y',0)*v[2],turn=turn+d.get('turn',0)))(f(t))) if f else (lambda t:dict(turn=turn)),24)
NX=-111                                                   # the nut before the nose, from the feet of 'takes'
N1=(1190,1650);N2=(1235,1668);NT=(992,1467)
# ==== 1. three stones, and a chipmunk (0-9)
A=[(0,9)];place(A,WIDE);shd(A,WIDE,SX,SY-20,640,.95,-6);stone(A,WIDE,sink=22);buried(A,WIDE);leaves(A,WIDE,skip=(1,2,3,4,5))
chip('carries',[(2.4,3.0)],WIDE,0,0,dash(2.4,3.0,1980,1740,1700,1712,2));chip('looks',[(3.0,4.5)],WIDE,1700,1712)
chip('carries',[(4.5,4.9)],WIDE,0,0,dash(4.5,4.9,1700,1712,1400,1690));chip('holds',[(4.9,6.3)],WIDE,1400,1690)
chip('carries',[(6.3,6.55)],WIDE,0,0,dash(6.3,6.55,1400,1690,1318,1650,1));chip('holds',[(6.55,9)],WIDE,1318,1650);night(A,1500,1300,0.120,6)
# ==== 2. the first nut (9-17)
A=[(9,15.6)];place(A,MID);stone(A,MID,sink=34);buried(A,MID);leaves(A,MID,skip=(1,2,3,4,5))
chip('holds',[(9,10.6)],MID,1318,1650,lambda t:dict(turn=1.5*SH(t,(9.7,),1,3,3)));C2=(N1[0]-NX,1660)
pat=lambda T:(lambda t:dict(y=5*sum(math.exp(-((t-c)/.06)**2) for c in T)))
chip('takes',[(10.6,12.0)],MID,*C2,pat((11.0,11.3,11.6)));nut([(12.0,15.6)],MID,*N1,z=12)
chip('sniffs',[(12.0,13.2)],MID,*C2,pat((12.2,12.4,12.6,12.9)))
fig('cov','bank-leaf-4',*V(MID,1216,1640),.40*MID[2],13,[(12.45,15.6)],lambda t:dict(turn=-50+12*(1-ss(12.45,12.9,t)),y=-18*MID[2]*(1-ss(12.45,12.7,t)),sy=.6),24)
chip('runs',[(13.2,14.6)],MID,1330,1662);chip('runs',[(14.6,15.0)],MID,0,0,dash(14.6,15.0,1330,1662,1800,1700,2));night(A,1300,1100,0.120,6)
# ==== 3. the stone opens (17-26)
NK=2.3;NV=(1266,473)
def near(on,which,door=None):
    x=1440+(1024-NV[0])*NK;y=1080+(946-NV[1])*NK
    fig(nm('ne'),'stone-box-near-'+which,x,y,NK,0,on)
    if door:
        fig(nm('do'),'stone-door',x,y,NK,2,on,lambda t:dict(sy=1+1.12*door(t)),30);fig(nm('ro'),'stone-roof',x,y,NK,3,on)
def lowl(on,f=None):
    for i,(kind,x,y,k,r) in enumerate([(1,300,2190,2.3,25),(3,1150,2260,2.6,-50),(2,1900,2200,2.3,110),(1,2700,2240,2.5,200)]):fig(nm('li'),f'wrenfox-leaf-{kind}',x,y,k,40+i,on,lambda t,i=i,r=r:dict(turn=r+(f(t,i) if f else 0),sy=.42),24 if f else 1)
D3=lambda t:1-.07*ss(16.3,16.9,t)-.30*ss(17.4,18.8,t)-.63*ss(19.0,20.4,t)
A=[(15.6,20.6)];near(A,'crack',D3);fig('blk','walk-dark',1440,1080,1,1,A,lambda t:dict(sx=600,sy=500),30,al=lambda t:1-.45*ss(17.6,18.8,t)-.55*ss(19.2,20.4,t));lowl(A);night(A,1500,1000,0.136,6)
A=[(20.6,23.8)];near(A,'eye');BL=lambda t:2 if 22.33<=t<22.47 else 1 if 22.25<=t<22.33 or 22.47<=t<22.57 else 0
for i in(1,2):fig(f'lid{i}',f'stone-lid-{i}',1440+(1024-NV[0])*NK,1080+(946-NV[1])*NK,NK,1,A,al=lambda t,i=i:1 if BL(t)==i else 0)
lowl(A);night(A,1500,1000,0.136,6)
A=[(23.8,24.9)];fig('fc','stone-box-near-face',1440+(1024-1060)*3.3,1080+(946-400)*3.3,3.3,0,A);night(A,1400,1000,0.144,6)
A=[(24.9,26.2)];near(A,'crack',lambda t:ss(25.15,25.33,t));lowl(A,lambda t,i:9*SH(t,(25.0+.05*i,),1,4,3));night(A,1500,1000,0.136,6)
# ==== 4. behind its back (26.2-38)
BV=(1165,1512,4.3);C4=(1345,1662);CB=(1322,1712)
A=[(26.2,27.4)];place(A,MID,low=True);stone(A,MID);leaves(A,MID,skip=(2,3));nut(A,MID,*N1);fig('cov2','bank-leaf-4',*V(MID,1216,1640),.40*MID[2],6,A,lambda t:dict(turn=-50,sy=.6))
chip('carries',[(26.4,26.8)],MID,0,0,dash(26.4,26.8,1800,1700,*C4,2));chip('holds',[(26.8,27.4)],MID,*C4);night(A,1300,1100,0.120,6)
A=[(27.4,38)];place(A,BV,low=True);leaves(A,BV,lambda t,i:(0,0,0) if i!=1 else (34*ss(36.1,37.3,t),62*ss(36.1,37.3,t)**1.3,70*ss(36.1,37.3,t)),skip=(2,3))
shd(A,BV,SX,SY-14,430);lift=lambda T:(lambda t:dict(y=-4*sum(math.exp(-((t-c)/.12)**2) for c in T)))
stone([(27.4,28.6),(30.3,33.0),(35.8,38)],BV,'shut',lift((30.35,35.85)),False);stone([(28.6,30.3),(33.0,33.7)],BV,'crack',None,False);stone([(33.7,34.4)],BV,'nose',None,False);stone([(34.4,35.8)],BV,'face',None,False)
chip('back',[(27.4,30.45)],BV,*CB,lambda t:dict(turn=1.5*SH(t,(28.9,),1,3,3)),z=22);chip('holds',[(30.45,32.4)],BV,*CB,lambda t:dict(x=-10*ss(31.2,31.35,t)),z=22)
chip('back',[(32.4,35.95)],BV,*CB,lambda t:dict(turn=1.5*SH(t,(33.4,34.8),1,3,3)),z=22);chip('holds',[(35.95,38)],BV,*CB,z=22);night(A,1300,1000,0.120,6)
# ==== 5. the last nut lies on the stone (38-46)
A=[(38,46)];place(A,MID,low=True);leaves(A,MID,lambda t,i:(0,0,0) if i!=1 else (34,62,70),skip=(2,3));nut([(38,46)],MID,*N1);fig('cov3','bank-leaf-4',*V(MID,1216,1640),.40*MID[2],6,A,lambda t:dict(turn=-50,sy=.6))
shd(A,MID,SX,SY-14,430);dip=lambda t:dict(y=5*SH(t,(39.0,42.9),1,2,4)+6*ss(39.0,39.12,t)*(1-ss(42.9,43.1,t)));stone([(38,45.0)],MID,'shut',dip,False);stone([(45.0,46)],MID,'crack',None,False)
TOP=(NT[0]-NX-22,1522)
TT=16
chip('holds',[(38,38.7)],MID,*C4);chip('carries',[(38.7,39.0)],MID,0,0,dash(38.7,39.0,*C4,*TOP,1,60),z=9,sh=False);chip('holds',[(39.0,39.8)],MID,SX+6,SY-201,dip,z=4,sh=False);shd([(39.0,42.9)],MID,SX+10,SY-204,200,.85,2,dip)
chip('takes',[(39.8,41.2)],MID,*TOP,pat((40.2,40.5)),z=4,sh=False,turn=TT);chip('sniffs',[(41.2,42.2)],MID,*TOP,pat((41.5,41.8)),z=4,sh=False,turn=TT)
nut([(41.2,46)],MID,*NT,lambda t:dict(turn=-9+3*SH(t,(42.9,45.0),1,2,2.5),y=-10*ss(45,45.05,t)),z=5);chip('runs',[(42.2,42.9)],MID,TOP[0]+4,TOP[1]+10,z=4,sh=False,turn=8)
chip('runs',[(42.9,43.4)],MID,0,0,dash(42.9,43.4,TOP[0]+10,TOP[1],1800,1700,2,50),z=9);night(A,1300,1100,0.120,6)
# ==== 6. the stone goes (46-58)
A=[(46,49.2)];place(A,MID,low=True);up=lambda t:26*ss(46.6,47.6,t)+16*ss(48.0,48.7,t)
leaves(A,MID,lambda t,i:(0,0,0) if i not in(0,1,3) else ((-46*ss(47,48,t),70*ss(47,48,t)-up(t)*(1-ss(47,47.3,t)),-60*ss(47,48,t)) if i==0 else (34,62,70) if i==1 else (-24*ss(48.0,48.6,t),30*ss(48,48.6,t),-30*ss(48,48.6,t))),skip=(2,3))
nut(A,MID,*N1);fig('cov4','bank-leaf-4',*V(MID,1216,1640),.40*MID[2],6,A,lambda t:dict(turn=-50,sy=.6));shd(A,MID,SX,SY-14,430)
rise=lambda t:dict(y=-up(t),turn=1.6*ss(48.0,48.7,t));stone([(46,46.6)],MID,'crack',rise,False);stone([(46.6,48.0)],MID,'nose',rise,False);stone([(48.0,49.2)],MID,'face',rise,False)
nut(A,MID,*NT,lambda t:dict(y=-10-up(t),turn=-9+5*SH(t,(47.0,48.2),1,1.5,2)),z=5);night(A,1300,1100,0.120,6)
A=[(49.2,52.8)];FV=(1090,1470,4.3);place(A,FV,False)
STEPS=(49.5,51.1);wk=lambda t:sum(ss(c+.35,c+1.05,t) for c in STEPS)                    # the body goes on after the foot
lft=lambda t:sum(ss(c,c+.25,t)*(1-ss(c+.40,c+.62,t)) for c in STEPS);swg=lambda t:sum(ss(c,c+.5,t) for c in STEPS)-wk(t)
gox=lambda t:1178-62*wk(t);goy=lambda t:-5*sum(ss(c+.30,c+.65,t)*(1-ss(c+.75,c+1.15,t)) for c in STEPS);tip=lambda t:2.0*lft(t)-1.2*sum(ss(c+.4,c+.7,t)*(1-ss(c+.8,c+1.2,t)) for c in STEPS)
WKK=.31;KF=FV[2]
def onw(px,py,extra=None):
    """a place of the walking turtle's photo, turned over, as it goes"""
    def g(t):
        X,Y=-(px-560)*WKK*KF,(py-800)*WKK*KF;r=math.radians(tip(t));return dict(x=gox(t)*KF+X*cos(r)-Y*sin(r),y=goy(t)*KF+X*sin(r)+Y*cos(r),turn=tip(t)+(extra(t) if extra else 0))
    return g
fig('wsh','clover-shade',*V(FV,0,1622),500*KF/480,0,A,lambda t:dict(x=(gox(t)+20)*KF,sy=.32),24,al=.9)
fig('wlk','stone-walks',*V(FV,0,1640),WKK*KF,1,A,onw(560,800),24,flip=-1)
fig('wlg','stone-walks-leg',*V(FV,0,1640),WKK*KF,3,A,onw(882,640,lambda t:22*swg(t)+5*lft(t)),24,flip=-1)
fig('wli','stone-lichen',*V(FV,0,1640),.26*KF,2,A,onw(470,330),24);fig('wlf','bank-leaf-1',*V(FV,0,1640),.17*KF,3,A,(lambda h:lambda t:dict(h(t),turn=h(t)['turn']+115,sy=.7))(onw(250,440)),24)
nto=onw(610,205);fig('wnt','stone-nut',*V(FV,0,1640),.33*KF,4,A,lambda t:dict(nto(t),turn=4+tip(t)+5*SH(t,(49.7,50.2,51.3,51.8),1,1.6,2.4)),24)
for i,(kind,x,y,k,r) in enumerate([(1,520,1990,1.5,25),(2,1010,2060,1.7,110),(3,1480,2020,1.6,-50),(1,1990,2080,1.8,200),(2,2480,2010,1.6,60)]):fig(nm('li'),f'wrenfox-leaf-{kind}',x,y,k,40+i,A,lambda t,i=i,r=r:dict(turn=r+9*SH(t,(49.9+.05*i,51.5+.05*i),1,3,3),y=-14*sum(math.exp(-((t-c-.45)/.12)**2) for c in STEPS),sy=.45),24)
night(A,1300,1000,0.096,6)
A=[(52.8,56.0)];TV=(1024,1130,3.4);fig('bgm','stone-floor',*V(TV,0,0),TV[2],-60,A)
wob=lambda t:dict(sx=1+.045*(t-52.8),sy=1+.045*(t-52.8),y=16*sin(2*pi*(t-52.8)/1.2),x=20*sin(2*pi*(t-52.8)/1.2+1),turn=1.6*sin(2*pi*(t-52.8)/1.2+.5))
fig('top','stone-box-crack',1440,2750,2.05,1,A,wob,24)
def ntop(t):d=wob(t);z_=d['sx'];return dict(x=d['x']-190*z_,y=d['y']+(-1784+40)*(z_-1)+24*z_,sx=z_,sy=z_,turn=-10+5*sin(2*pi*(t-52.8)/1.2+1.4))
fig('ntp','stone-nut',1440,2750-1784+10,1.55,2,A,ntop,24);night(A,1450,950,0.136,6)
def hollow(on,v):
    fig(nm('pr'),'stone-print',*V(v,SX+10,SY-76),1.0*v[2],-2,on)
    for kind,x,y,k,r,sy in(('stone-leaf-1',985,1532,.30,-14,.5),('stone-leaf-3',1130,1528,.26,150,.5),('stone-leaf-2',862,1580,.28,20,.5),('stone-leaf-1',1262,1598,.30,165,.45)):fig(nm('hl'),kind,*V(v,x,y),k*v[2],3,on,lambda t,r=r,sy=sy:dict(turn=r,sy=sy))
    if v is WIDE:shd(on,v,SX+14,SY-46,560,.55,-6)
A=[(56.0,58.4)];place(A,MID,low=True);hollow(A,MID);nut(A,MID,*N1,z=4);fig('lst','bank-leaf-4',*V(MID,1060,1470),.30*MID[2],6,A,lambda t:dict(x=30*sin(3*t)*(1-ss(56.8,57.4,t)),y=140*MID[2]*ss(56.0,57.4,t),turn=60+90*ss(56,57.4,t),sy=.75-.3*ss(56.6,57.4,t)),30);night(A,1300,1100,0.120,6)
# ==== 7. two stones, not three (58.4-70)
A=[(58.4,61.4)];place(A,WIDE,low=True);hollow(A,WIDE);nut(A,WIDE,*N1,z=4)
chip('carries',[(58.8,59.3)],WIDE,0,0,dash(58.8,59.3,1980,1740,1640,1712,2));chip('looks',[(59.3,61.0)],WIDE,1640,1712);chip('carries',[(61.0,61.4)],WIDE,0,0,dash(61.0,61.4,1640,1712,1330,1660,2));night(A,1500,1300,0.120,6)
A=[(61.4,65.4)];place(A,MID,low=True);hollow(A,MID);nut([(61.4,65.4)],MID,*N1,z=4)
chip('holds',[(61.4,62.8)],MID,1330,1660);chip('back',[(62.8,63.8)],MID,1330,1660);chip('holds',[(63.8,64.7)],MID,1330,1660,lambda t:dict(x=-60*ss(63.9,64.05,t)));chip('looks',[(64.7,65.4)],MID,1290,1668);night(A,1300,1100,0.120,6)
A=[(65.4,71.1)];FAR=(800,1060,2.9);place(A,FAR,False);fig('flog','stone-log',*V(FAR,0,0),FAR[2],-40,A);wx=lambda t:800-26*(t-65.4)-5*sin(2*pi*(t-65.4)/1.2)
wb=lambda t:2*sin(2*pi*(t-65.4)/1.2)
fig('fsh','clover-shade',*V(FAR,0,1190),330*FAR[2]/480,-51,A,lambda t:dict(x=wx(t)*FAR[2],sy=.35),24,al=.95)
fig('fars','stone-far',*V(FAR,0,1200),.25*FAR[2],-50,A,lambda t:dict(x=wx(t)*FAR[2],y=wb(t)*FAR[2]*.6,turn=.8*sin(2*pi*(t-65.4)/1.2+1)),24,flip=-1)
fig('fnut','stone-nut',*V(FAR,0,1200),.29*FAR[2],-49,A,lambda t:dict(x=(wx(t)+8)*FAR[2],y=(-143+wb(t)*.6)*FAR[2],turn=6+3*sin(2*pi*(t-65.4)/1.2+2)),24);night(A,1250,1000,0.120,6)
A=[(71.1,73.0)];CV=(1284,1490,13.0);place(A,CV,False);chip('looks',[(71.1,73.0)],CV,1290,1668,lambda t:dict(turn=1.2*SH(t,(71.9,),1,4,4)));night(A,1450,1000,0.112,5)
# ==== 8. the hollow (73.0-82)
A=[(73.0,82.0)];place(A,MID,low=True);hollow(A,MID);HC=(1062,1668)
chip('holds',[(73.0,74.8)],MID,1290,1668);chip('carries',[(74.8,75.1)],MID,0,0,dash(74.8,75.1,1290,1668,*HC,1));nut(A,MID,*N1,z=4)
chip('back',[(75.1,76.4)],MID,*HC,flip=-1);chip('holds',[(76.4,77.6)],MID,*HC);chew=lambda t:dict(turn=1.0*sin(2*pi*3.2*t)*(1 if (t%2.1)<1.5 else 0),y=1.5*sin(2*pi*6.4*t)*(1 if (t%2.1)<1.5 else 0))
chip('bites',[(77.6,82.0)],MID,*HC,chew);night(A,1300,1100,0.152,6)
A=[(82.0,L)];place(A,WIDE,low=True);hollow(A,WIDE);nut(A,WIDE,*N1,z=4);chip('bites',A,WIDE,*HC,chew);night(A,1400,1350,0.184,6)

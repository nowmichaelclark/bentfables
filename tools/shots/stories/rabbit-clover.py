# The rabbit and the clover: read by tools/shots/story_kit.py, which has fig(), night() and the others.
CL=lambda nm_,on,x,y,k,z,f=None,rig='clover-tall',rate=10:fig(nm_,rig,x,y,k,z,on,f,rate,pin=(0,0))
sway=lambda t,a=1.6,p=0:a*sin(1.1*t+p)+.5*a*sin(2.3*t+1+p)
def ferns(on,L_,z=40,shake=()):
    for i,(x,y,k,fl,r) in enumerate(L_):
        sh=lambda t,i=i:sum(6*e(-(t-a)*2.4)*sin(2*pi*3*(t-a)+i) for a in shake if a<=t<a+2.5)
        fig(nm('fe'),'clover-fern',x,y,k,z+i,on,lambda t,r=r,i=i,sh=sh:dict(turn=r+.6*sin(.8*t+i)+sh(t)),12 if shake else 5,flip=fl)
def hop(seg,t):
    """seg: (from, to, x0, x1). where it is, and how high"""
    for a,b,x0,x1 in seg:
        if a<=t<b:u=(t-a)/(b-a);return x0+(x1-x0)*u,4*u*(1-u)
    p=[q for q in seg if q[1]<=t];return (p[-1][3] if p else seg[0][2]),0
def clean_span(a,b,cuts):
    """a to b without the pieces in cuts"""
    out=[];x=a
    for c,d in sorted(cuts):
        if d<=x or c>=b:continue
        if c>x:out.append((x,c))
        x=max(x,d)
    if x<b:out.append((x,b))
    return out
WF=[(20,2560,1.25,1,-10),(330,2790,1.0,1,-4)]          # the ferns of the wide view
def wide(on,z=0):wood(on,1010,1.75);meadow(on,'wide')
CT=[('field',2250,1395,.105,1),('heads',2345,1392,.13,-1)]
# ==== 1. the wish
A1=[(0,7)];wide(A1);KW=.80;GY=1990
rabbit('low',[(0,4.1)],820,GY,KW,-3,chew=[(.4,2.3),(2.7,4.0)],ear=lambda t:(3*sin(2*t),),blink=(2.4,))
rabbit('half',[(4.1,7)],800,GY+10,KW,-3,ear=lambda t:(mix(-6,3,ss(4.1,4.5,t)),),nose=[(5.4,6.6)])
CX,CY=2290,1330;CL('c1',A1,CX,CY,.115,-54.5.__int__(),lambda t:dict(turn=sway(t)))
ferns(A1,WF);night(A1,CX,CY-60,.20);tufts(A1,CT,-53)
# ==== 2. the clover, near
A2=[(7,11)];wood(A2,1150,2.6,.16,900);meadow(A2,'near',1,2.1,back=900,front=None,x=1200);tufts(A2,[('field',700,2560,.62,1),('arch',1650,2640,.60,1),('heads',2350,2600,.85,-1)],5)
CL('c2',A2,1500,2420,1.0,0,lambda t:dict(turn=sway(t,2.0)),rate=15)
night(A2,1450,1100,.42)
# ==== 3. the first try, and the leaf
A3=[(11,20)];wide(A3);CL('c3',A3,CX,CY,.115,-54,lambda t:dict(turn=sway(t)))
PH={1:1,2:1.42,3:1.33}
H3=[(11.5,11.85,820,1120),(13.0,13.35,1120,1430)]
for i,(a,b,x0,x1) in enumerate(H3):fig(nm('hop'),'clover-rabbit-run-1',0,GY-6,KW*1.25,-3,[(a,b)],lambda t:dict(x=hop(H3,t)[0],y=-46*hop(H3,t)[1],turn=-4),30)
rabbit('half',[(11,11.5)],800,GY+10,KW,-3);rabbit('low',[(11.85,13.0)],1120,GY,KW,-3,ear=lambda t:(-8+8*ss(11.9,12.3,t),),nose=[(12.1,12.9)]);rabbit('half',[(13.35,16.35)],1430,GY+10,KW,-3,ear=lambda t:(-8*(1-ss(13.4,13.8,t))+5*ss(15.3,15.6,t),),nose=[(14.0,15.2)],blink=(14.6,))
rabbit('high',[(16.35,17.25)],1430,GY+20,KW,-3,ear=lambda t:(-7*e(-(t-16.35)*7)*cos(20*(t-16.35)),))
R3=[(17.25,17.5,1430,1090),(17.5,17.75,1090,720),(17.75,18.0,720,330),(18.0,18.3,330,-150)]
for i,((a,b,x0,x1),p) in enumerate(zip(R3,(2,3,1,3))):fig(nm('back'),f'clover-rabbit-run-{p}',0,GY,KW*1.25*PH[p],-3,[(a,b)],lambda t:dict(x=hop(R3,t)[0],y=-60*hop(R3,t)[1]),30,flip=-1)
def leaf3(t):u=min(1,max(0,(t-13.3)/3.0));return dict(x=1755+455*u+120*sin(5.2*u)*(1-u*.6),y=-60+2010*u**1.15,turn=40+310*u+30*sin(9*u),sy=.45+.45*abs(sin(6*u))*(1-ss(.94,1,u)))
fig('leaf3','clover-leaf',0,0,.54,13,[(13.3,20)],leaf3,30)
night(A3,CX,CY-60,.27);tufts(A3,CT,-53);ferns(A3,WF,shake=(18.05,))
# ==== 4. the owl, that was there all the time
PK=2880/1820
A4=[(20,24)];fig('look','clover-perch-look',0,0,PK,0,A4)
def leaf4(t):u=max(0,t-20.75);w=min(1,u/.3);return dict(x=2172-60*u+90*sin(2.6*u),y=930+90*u*w+300*u*u,turn=10+70*u+(9*sin(17*t) if t<20.75 else 0),sy=.8-.35*w*abs(sin(3.2*u)))
fig('leaf4','clover-leaf',0,0,.50,6,[(20,23.2)],leaf4,30)
OW=(1180*PK,830*PK)
def perch(on,f,swing=None):
    fig(nm('pe'),'clover-perch-empty',0,0,PK,0,on);fig(nm('li'),'clover-limb',330*PK,930*PK,PK,2,on,lambda t:dict(turn=swing(t) if swing else 0),30 if swing else 1)
    if f:fig(nm('ow'),'clover-owl-lean',*OW,PK,1,on,f,30)
B4=[(24,27)];perch(B4,lambda t:dict(turn=.5*sin(1.3*t)-3+3*ss(24.8,25.8,t)))
# ==== 5. the second try
A5=[(27,32)];wood(A5,1000,2.1,.16,1500);meadow(A5,'near',-1,front=170)
rabbit('high',[(27,29.3)],1180,2230,1.02,-3,ear=lambda t:(-7*(1-ss(27,27.5,t))+8*ss(28.0,28.2,t)-8*ss(28.8,29.0,t),),nose=[(27.6,28.3),(28.9,29.3)],blink=(28.5,))
rabbit('face',[(29.3,31.2)],1180,2240,1.0,-3,ear=lambda t:(5*ss(29.8,30,t)-9*ss(30.5,30.7,t),-6*ss(30.1,30.3,t)),nose=[(29.7,30.9)])
rabbit('high',[(31.2,32)],1180,2230,1.02,-3,nose=[(31.3,31.8)])
night(A5,1500,1500,.33);ferns(A5,[(330,2700,1.5,1,-4),(2650,2800,1.2,-1,10)])
def high(on):wood(on,560,1.75);meadow(on,'high')
KH=.36;GH=1560;C5=(2210,1545);C6T=[('field',2160,1640,.13,1),('heads',2290,1632,.17,-1)]
A6=[(32,41)];high(A6);CL('c6',A6,*C5,.20,-6,lambda t:dict(turn=sway(t)))
H6=[(32.5,32.8,420,700),(34.3,34.6,700,1010),(35.8,36.1,1010,1350),(37.0,37.25,1350,1610),(37.25,37.5,1610,1880)]
for i,(a,b,x0,x1) in enumerate(H6):fig(nm('hp'),f'clover-rabbit-run-{(1,1,3,2,3)[i]}',0,GH,KH*1.25*PH[(1,1,3,2,3)[i]],-3,[(a,b)],lambda t:dict(x=hop(H6,t)[0],y=-34*hop(H6,t)[1]),30)
rabbit('half',[(32,32.5)],420,GH,KH,-3);rabbit('high',[(32.8,34.3)],700,GH+6,KH,-3,ear=lambda t:(6*sin(3*t),));rabbit('low',[(34.6,35.8)],1010,GH,KH,-3,nose=[(34.8,35.6)]);rabbit('high',[(36.1,37.0)],1350,GH+6,KH,-3)
rabbit('half',[(37.5,41)],1880,GH,KH,-3,ear=lambda t:(-6*(1-ss(37.6,38,t)),),nose=[(38,40.6)])
night(A6,2100,1420,.50);tufts(A6,C6T,-5);ferns(A6,[(60,2480,.9,1,-8)])
# ==== 6. it has it. and 8. it could run
def near(on):wood(on,1000,2.1,.16,1300);meadow(on,'near')
def front(on):pass
RX,RY,RK=1000,2060,1.12
A7=[(41,47)];near(A7);front(A7)
at=rabbit('half',A7,RX,RY,RK,0,chew=[(42.6,46.6)],ear=lambda t:(-10+4*sin(1.4*t),),blink=(43.9,45.9),lean=lambda t:dict(x=30*ss(41.6,42.1,t),turn=1.6*ss(41.6,42.1,t)))
m=at(1600,800)(43);MX,MY=RX+m['x'],RY+m['y']
shake=lambda t,T:sum(5*e(-(t-a)*3)*sin(2*pi*4.2*(t-a)) for a in T if a<=t<a+2)
CK=.60;CX8,CY8=MX+150,MY+CK*1330
CL('c7',A7,CX8,CY8,CK,-2,lambda t:dict(turn=sway(t,.8)-3*ss(41.9,42.2,t)+shake(t,(42.1,43.4,44.8,45.7))),rate=30)
night(A7,1600,1450,.56)
# ==== 7. the owl lets go
A8=[(47,51)]
SW=lambda t:2.4*ss(47.3,49.2,t) if t<49.3 else 3.4*e(-(t-49.3)*.75)*cos(2*pi*1.15*(t-49.3)+.78)
LX,LY=OW[0]-330*PK,930*PK-OW[1]
def go(t):
    b=SW(min(t,49.3));a=b+1.2*ss(47.3,49.3,t);u=max(0,t-49.3);return dict(turn=a+26*ss(0,.5,u),x=1500*u*u*.9+300*u,y=2700*u*u+80*u+LX*sin(b*pi/180)+LY*(1-cos(b*pi/180))+6*(a-b))
perch(A8,go,SW)
dusk(A8,.38);dusk(A4+B4,.16)
# ==== 8. the heart
A9=[(51,60.4)];near(A9);front(A9)
at8=rabbit('half',[(51,52.0)],RX,RY,RK,0,chew=[(51,51.6)],lean=lambda t:dict(x=30,turn=1.6))
rabbit('high',[(52.0,55.6)],RX,RY+20,RK,0,ear=lambda t:(-9*e(-(t-52)*8)*cos(24*(t-52))+7*ss(53.0,53.15,t)-7*ss(54.3,54.45,t),),nose=[(54.6,55.4)],blink=(53.7,))
PULL=lambda t:ss(56.0,56.5,t)*(1-ss(56.9,57.2,t))+1.25*ss(57.9,58.6,t)
rabbit('half',[(55.6,58.65)],RX,RY,RK,0,ear=lambda t:(-4+9*ss(57.2,57.35,t)-12*ss(57.8,58,t),),nose=[(57.2,57.8)],lean=lambda t:dict(x=30*ss(55.6,55.9,t)-64*PULL(t),turn=1.6*ss(55.6,55.9,t)-3.4*PULL(t),y=8*PULL(t)))
CL('c9',[(51,58.65)],CX8,CY8,CK,-2,lambda t:dict(turn=sway(t,.8)-3-8.5*PULL(t)+shake(t,(57.0,))),rate=30)
at9=rabbit('high',[(58.65,60.4)],RX,RY+20,RK,0,ear=lambda t:(-12*e(-(t-58.65)*6)*cos(18*(t-58.65)),),lean=lambda t:dict(turn=-3*e(-(t-58.65)*6)*cos(14*(t-58.65))))
CL('c10',[(58.65,60.4)],CX8,CY8,CK,-2,lambda t:dict(turn=-10*e(-(t-58.65)*2)*cos(16*(t-58.65))),rig='clover-stalk',rate=30)
fig('fl9','clover-head',RX,RY+20,.42,-1,[(58.65,60.4)],lambda t:dict(at9(1566,848)(t),turn=64+10*e(-(t-58.65)*4)*sin(17*(t-58.65))),30)
fig('shade9','clover-owl-up',0,0,1,30,[(59.7,60.4)],lambda t:dict(x=3300-2900*(t-59.7)/.7,y=2020,sx=1.9,sy=.5),30,al=.0)
night(A9,1600,1400,.62)
# ==== 9. the shadow, the run, the low pass
A10=[(60.4,64.6)];high(A10);CL('c11',A10,*C5,.20,-6,lambda t:dict(turn=sway(t)+shake(t,(62.1,))),rig='clover-stalk',rate=30)
at10=rabbit('high',[(60.4,60.95)],1880,GH+6,KH,-3)
fig('fl10','clover-head',1880,GH+6,.135,-4,[(60.4,60.95)],lambda t:dict(at10(1566,848)(t),turn=64),15)
R9=[(60.95,61.133,1880,1640),(61.133,61.333,1640,1290),(61.333,61.533,1290,930),(61.533,61.733,930,560),(61.733,61.933,560,190),(61.933,62.133,190,-190)]
for i,((a,b,x0,x1),p) in enumerate(zip(R9,(1,2,3,1,2,3))):
    fig(nm('ru'),f'clover-rabbit-run-{p}',0,GH,KH*1.25*PH[p],-3,[(a,b)],lambda t:dict(x=hop(R9,t)[0],y=-44*hop(R9,t)[1]),30,flip=-1)
    hx,hy={1:(-435,-388),2:(-322,-282),3:(-408,-238)}[p]
    fig(nm('ruf'),'clover-head',0,GH,.13,-4,[(a,b)],lambda t,hx=hx,hy=hy,p=p:dict(x=hop(R9,t)[0]+hx*KH*1.25*PH[p],y=-44*hop(R9,t)[1]+hy*KH*1.25*PH[p],turn=-62+10*sin(30*t)),30)
for H,k_,g_,on_ in((H3,KW,GY,A3),(R3,KW,GY,A3),(H6,KH,GH,A6),(R9,KH,GH,A10)):
    for a,b,x0,x1 in H:shade([(a,b)],0,g_,900*k_,-5,lambda t,H=H:hop(H,t)[0],.5)
PASS=lambda x:next((a+(b-a)*(x-x0)/(x1-x0) for a,b,x0,x1 in R9 if min(x0,x1)<=x<=max(x0,x1)),99)
OWL=lambda x:61.15+(3600-x)/4600*1.45
def bend(t,x):
    r,o=t-PASS(x),t-OWL(x);q=0
    if 0<=r<1.5:q+=-20*e(-3*r)*cos(15*r)
    if -.25<o<2.2:q+=-24*ss(-.25,.05,o)*e(-2*max(0,o))*cos(7*max(0,o))
    return q
rq=random.Random(5)
tufts(A10,[(rq.choice(('field','heads','tall','arch')),150+i*215+rq.uniform(-60,60),GH+(100 if i%2 else 190)+rq.uniform(-25,60),rq.uniform(.12,.19),rq.choice((1,-1))) for i in range(13)],14,bend,30)
WAY=lambda t:(t-61.15)/1.45                         # from the right to the left
def ox(t):return 3600-4600*WAY(t)
sx9=lambda t:mix(3500,ox(61.7)-250,(t-60.45)/1.25) if t<61.7 else ox(t)-250
beatw=lambda t:int((t-60.5)/.19)%2
for i,r_ in enumerate(('clover-owl-up','clover-owl-down')):
    fig(f'fly{i}',r_,0,0,1.0,34,[(61.1,62.7)],lambda t:dict(x=ox(t),y=760+560*sin(pi*min(1,max(0,WAY(t)))),turn=-6+12*WAY(t)),30,al=lambda t,i=i:1 if beatw(t)==i else 0)
    fig(f'shd{i}','clover-owl-shade-'+('up','down')[i],0,0,3.2,13,[(60.4,62.7)],lambda t:dict(x=sx9(t),y=GH+20,sy=.30),30,al=lambda t,i=i:.58 if beatw(t)==i else 0)
ferns(A10,[(60,2480,.9,1,-8)],shake=(62.2,))
night(A10,1950,1430,.67,6.5)
# ==== 10. the empty place
A11=[(64.6,69.4)];near(A11);front(A11);CL('c12',A11,1700,CY8,CK,-2,lambda t:dict(turn=sway(t,1.0)),rig='clover-stalk',rate=10)
def fea(t):u=min(1,(t-64.8)/3.4);return dict(x=1250-260*u+230*sin(6.6*u)*(1-.5*u),y=-120+2010*u,turn=-20+44*sin(6.6*u+1.2)*(1-ss(.9,1,u))+14*ss(.9,1,u),sy=.75)
fig('fea','feather-owl',0,0,.40,14,[(64.8,69.4)],fea,30,pin=(621,264))
night(A11,1500,1600,.74)
# ==== 11. the ferns
A12=[(69.4,L)];wood(A12,1250,2.5,.16,1100)
UP=lambda t:mix(1130,0,-.42*(1-ss(70.6,71.2,t))+ss(70.6,71.7,t)*.62+ss(75.0,75.8,t)*.38);FX,FY,FK=1330,2420,1.5
CH=[(76.4,78.6),(79.3,81.6)]
at11=rabbit('face',A12,FX,FY,FK,0,ear=lambda t:(9*ss(72.6,72.8,t)-14*ss(73.6,73.8,t)+5*ss(74.6,74.8,t)+7*sin(pi*ss(82.2,82.7,t)),-10*ss(73.0,73.2,t)+12*ss(74.0,74.2,t)-2*ss(74.7,74.9,t)-7*sin(pi*ss(82.4,82.9,t))),lean=lambda t:dict(y=UP(t)),chew=CH,nose=[(72.0,72.5),(74.2,74.9),(78.7,79.2),(81.8,82.2)])
EAT=lambda t:.36*ss(76.4,78.6,t)+.36*ss(79.3,81.6,t)
chw=lambda t:next((1+int((t-a)*9)%4 for a,b in CH if a<=t<b),0)
fig('fl12','clover-head',FX,FY,.52,6,A12,lambda t:(lambda d:dict(x=d['x']-230*EAT(t),y=d['y']-20*EAT(t),turn=98+4*sin(2*pi*4.5*t)*(1 if chw(t) else 0)))(at11(1262,838)(t)),30)
for i in(1,2,3,4):fig(f'lip{i}',f'clover-rabbit-face-lip-{i}',FX,FY,FK,8,A12,lambda t:dict(y=UP(t),sy=1+.006*sin(2*pi*t/1.35)),15,al=lambda t,i=i:1 if chw(t)==i or (i==4 and chw(t) not in(1,2,3)) else 0)
ferns(A12,[(180,2700,1.35,1,-6),(2900,2760,1.35,-1,8),(1500,3330,1.05,1,3),(700,3250,1.0,-1,-9),(2200,3300,1.1,1,6),(2700,3100,1.1,-1,2)],shake=(70.5,75.0))
night(A12,1950,1400,.74,5.4)

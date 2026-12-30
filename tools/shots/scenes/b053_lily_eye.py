"""The script of scenes/quiet-lily-eye.scene.json (B-053, B-054). It writes a draft, out/quiet-lily-eye.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=70;s=Quiet('lily-eye',L);s.kind='../out/quiet';RN=random.Random(8)
cam=[(0,(640,520,2.40)),(11,(590,1010,2.55)),(21,(1010,1045,2.5)),(31,(1680,1035,3.2)),(43,(1692,1030,3.6)),(52,(1690,1018,5.3)),(58,(1690,1018,5.2)),(70,(1540,1110,1.72))]
def cm(t):
    for (a,p),(b,q) in zip(cam,cam[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return cam[-1][1]
s.cam=lambda t:tuple(sum(c)/13 for c in zip(*[cm(max(0,min(L,t+.4*(i-6)))) for i in range(13)]))
C=(1440,1080)
s.photo('background','lily-pads',C,1,z=-50,depth=1)
WS=[(4,6.5,11,.7),(24,27,32,.5),(45,48,53,.6),(60,62.5,68,.8)]
# pads and leaves that the air moves a little
for i,(o,foot,a) in enumerate(([[(480,230),(560,60),(760,-40),(760,60),(600,190)],(480,230),1.2],[[(740,640),(720,560),(790,260),(860,110),(940,120),(950,340),(900,520),(820,650)],(790,650),1.0],[[(0,2160),(-20,1590),(300,1610),(600,1700),(800,1830),(820,1880),(760,1930),(700,1910),(560,2000),(200,2160)],(0,2000),.35],[[(1700,2010),(1850,1900),(2150,1840),(2400,1820),(2730,1870),(2600,1960),(2300,2040),(1800,2060)],(2300,1960),.4],[[(1650,1160),(1720,1090),(1800,1040),(1880,1080),(2100,1090),(2330,1110),(2390,1160),(2300,1200),(1920,1235),(1720,1190)],(1890,1240),.45],[[(2640,40),(2720,60),(2900,240),(2900,330),(2780,220)],(2900,330),1.0])):
    s.plant(f'pad{i}','lily-pads',C,1,o,foot,(lambda i,a:lambda t:dict(turn=a*(.5*noise(t,i,2.3)+1.1*gust(t-i*.3,WS)*(.7+.5*noise(t,i+20,.8)))))(i,a),z=-49,depth=1,rate=4)
# shade of leaves above, and a cloud before the sun
for i,(x,y,k,a) in enumerate(((560,1080,.75,.30),(1050,760,.6,.26),(1900,880,.6,.26),(2350,1150,.8,.30),(1300,1420,.7,.30),(700,1700,.8,.28),(1420,1000,.42,.24))):
    s.put('leaf-shade',x,y,k,whole=True,pivot=None,z=-20,depth=1,name=f'shade{i}',rate=2,flip=i%2>0,f=(lambda i:lambda t:dict(x=46*noise(t,i,2.8)+30*gust(t,WS),y=20*noise(t,i+4,2.4),turn=8*noise(t,i+30,3),sy=.55))(i));s.pin(1100,872);s.fade((lambda a,i:lambda t:a*.62*(.75+.25*noise(t,i+50,4)))(a,i))
# points of sun on the wet things: they twinkle
for i,(x,y,r) in enumerate(((315,298,15),(405,430,13),(990,532,11),(1052,545,12),(2492,668,12),(2574,564,13),(2165,420,12),(2300,482,10),(2640,535,11),(1590,608,9),(1310,698,9),(1824,740,9),(1465,1423,8),(1960,1650,13),(2136,1656,13),(2802,1548,10),(316,1654,12),(1614,1056,3),(1682,1092,4),(1646,1064,4),(1512,1044,4),(1182,1020,5),(1593,975,4),(1700,943,3.5))):
    per=RN.uniform(1.1,2.6);ph=RN.uniform(0,6)
    for j in range(2):
        rr=r*(1.35-.5*j);s.paper(f'sun{i}-{j}',x,y,1,-10,1,None,1);s.inside([(x+rr*cos(2*pi*k/14),y+rr*sin(2*pi*k/14)) for k in range(14)]);s.fade((lambda per,ph:lambda t:.5*max(0,sin(2*pi*t/per+ph)+.35*noise(t,int(ph*10),.7))*(1-.8*ss(33,35.5,t)*(1-ss(39,43,t))))(per,ph),.3)
# the eyelid: skin of the animal from beside its eye, inside the shape of the eye. It opens and shuts from the upper edge
EX,EY=1690,988
TOP=[(1624,1008),(1636,999),(1650,993),(1668,989),(1690,987),(1712,988),(1732,993),(1746,1001),(1751,1012)]
BOT=[(1746,1027),(1732,1041),(1714,1050),(1695,1054),(1676,1051),(1656,1042),(1638,1031),(1627,1019)]
def lid(t):      # 1 is shut
    v=1-ss(36,37.5,t)
    v=max(v,.32*ss(39.8,40.1,t)*(1-ss(40.3,40.8,t)))
    for a in(44.0,50.6):v=max(v,ss(a,a+.13,t)*(1-ss(a+.20,a+.55,t)))
    v=max(v,.45*ss(54,55.5,t),ss(56.2,57.8,t))
    return v*(1-ss(65,66,t)) if t>60 else v
s.paper('lid-host',EX,EY,1,-60,1,lambda t:dict(sx=.885+.115*lid(t),sy=max(.02,lid(t)),show=lid(t)>.03),20);s.fade(0)
H_=lambda P_:[(1440+(x-EX),1080+(y-EY)) for x,y in P_]
s.photo('lid','lily-pads',(1830,962),1,x=1688,y=1018,z=-5,depth=1,f=lambda t:dict(sx=1.36,sy=1.22,y=-10*(1-lid(t)),show=lid(t)>.03),rate=20);s.inside(H_(TOP+BOT),of='lid-host')
low=BOT[::1]
for j,(h,a) in enumerate(((7,.35),(4,.45),(2,.5))):
    s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-4,depth=1,name=f'lash{j}',rate=20,f=lambda t:dict(sx=30,sy=14.5,show=lid(t)>.03),whole=True);s.pin(156,988);s.inside(H_(low+[(x,y-h) for x,y in low[::-1]]),of='lid-host');s.fade(a)
# rings in the dark water before it: something small fell in
WAT=[(1190,1700),(1300,1570),(1440,1500),(1500,1575),(1640,1680),(1690,1880),(1640,2000),(1100,1990),(1150,1800)]
for i,(x,y,t0) in enumerate(((1395,1720,60.6),(1430,1705,61.9),(1330,1800,64.4))):
    s.put('water-ripple',x,y,.1,whole=True,pivot='mid',z=-30,depth=1,name=f'ring{i}',rate=10,f=(lambda t0:lambda t:(lambda u:dict(sx=.4+4.2*u,sy=.22+2.2*u,show=0<=t-t0<4))(max(0,min(1,(t-t0)/4))**.7))(t0));s.inside(WAT);s.fade((lambda t0:lambda t:.34*ss(t0,t0+.2,t)*(1-ss(t0+.6,t0+3.9,t)))(t0),.2)
s.paper('noon',1440,1080,2.4,11,1);s.fade(lambda t:.10*(1-ss(27,33,t)*(1-ss(35.5,38.5,t))))
s.black('cloud',lambda t:.20*ss(27,33,t)*(1-ss(35.5,38.5,t))+.10*ss(55,59,t)*(1-ss(62,66,t)),z=12)
s.black('dark',lambda t:.9*(1-ss(0,2.5,t)),z=14)
s.finish()

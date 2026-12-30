"""The script of scenes/quiet-wolf-moon.scene.json (B-053, B-054). It writes a draft, out/quiet-wolf-moon.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=68;s=Quiet('wolf-moon',L);s.kind='../out/quiet';RN=random.Random(11)
s.cam=lambda t:(mix(1370,1530,ss(0,46,t))-60*ss(48,L,t),mix(1040,1090,ss(0,46,t)),mix(1.0,1.20,ss(2,44,t))-.10*ss(49,L,t))
WS=[(2,5,10,.5),(20,23,29,.9),(41,45,51,1.0),(56,59,65,.6)]
G=lambda t,x:gust(max(0,t-(2880-x)/2880*1.8),WS)
m=lambda t:(.06+.94*ss(6,16,t))*(1-.97*ss(39,45,t))+.95*ss(50,58,t)      # how much the moon shines
s.photo('background','night-stars',(760,800),1.9,x=1440,y=520,z=-50,depth=.1,f=lambda t:dict(x=-.6*(t-30)))
s.black('stars-dim',lambda t:.30+.30*m(t),z=-49)
MX,MY=700,560
mv=lambda t:(-2.0*(t-20),-1.6*(t-20))
s.glow('halo',MX,MY,170,1500,lambda t:.017*m(t),n=34,z=-46,depth=.12,move=mv)
s.put('photo-moon-full',MX,MY,300,pivot='mid',z=-44,depth=.12,name='moon',rate=1,f=lambda t:dict(x=mv(t)[0],y=mv(t)[1]));s.inside([(1440+134*cos(2*pi*k/44),1080+134*sin(2*pi*k/44)) for k in range(44)],of='halo-host');s.fade(lambda t:.10+.90*m(t))
for j in range(4):
    s.paper(f'moon-white{j}',MX,MY,2.4,-43,.12);r_=134-3*j;s.inside([(1440+r_*cos(2*pi*k/44),1080+r_*sin(2*pi*k/44)) for k in range(44)],of='halo-host');s.fade(lambda t:.13*m(t))
# clouds: thin ones all the time, thick ones when the moon goes
for i,(x,y,sx,sy,v,a,b,c,d_) in enumerate(((-300,560,1.2,.8,46,-1,0,9,17),(300,700,1.3,.7,38,-1,0,10,18),(-2300,520,1.3,2.6,72,28,37,50,58),(-1900,680,1.3,2.2,66,30,38,49,57),(-2700,400,1.3,2.2,74,31,40,52,60),(1700,300,.9,.8,16,2,12,60,70),(2300,820,1.0,.7,13,2,12,60,70))):
    s.put('fog-ground',x,y,1,whole=True,pivot=None,z=-42,depth=.16,flip=2<=i<5,name=f'cloud{i}',rate=1,f=(lambda sx,sy,v:lambda t:dict(x=v*t,sx=sx,sy=sy,turn=-3))(sx,sy,v));s.pin(1500,224)
    s.fade((lambda a,b,c,d_,i:lambda t:(.26 if i<2 else .33 if i<5 else .10)*ss(a,b,t)*(1-ss(c,d_,t))*(.45+.55*m(t)))(a,b,c,d_,i))
s.fog('mist-far',1500,1640,1.2,9,lambda t:.10+.28*m(t),z=-20,depth=.4);s.fog('mist-near',1300,1900,1.3,-13,lambda t:.05+.22*m(t),z=-4,depth=.75)
# the wolf
wolf=lambda t:t<46.6
H=path;sniff=lambda t:sum(ss(a,a+.12,t)*(1-ss(a+.12,a+.34,t)) for a in(19.2,19.8,20.3,24.6,25.1,25.6,26.1,33.2,33.8))
hd=lambda t:H([(0,6),(13,6),(16.5,3),(18.5,-3),(23,-3),(24.3,-6),(27,-6),(29,-9),(32,-9),(34.5,-4),(37,-4),(39.5,3),(46,4)],t)[0]-1.3*sniff(t)+.4*noise(t,5,1.4)
WX,WY,WH=1760,2090,1330
s.put('photo-coyote-howl',WX,WY,WH,z=0,depth=.8,name='wolf',rate=15,f=lambda t:dict(sy=1+.006*sin(2*pi*t/3.4),sx=1+.003*sin(2*pi*t/3.4+.6),show=wolf(t)),parts={'head':dict(rate=20,f=hd)})
# breath: it shows in the moonlight
for i,t0 in enumerate((15.6,19.0,22.6,26.6,30.2,33.9,37.4)):
    s.put('fog-ground',2075,850,.16,whole=True,pivot=None,z=2,depth=.8,name=f'breath{i}',rate=8,flip=True,f=(lambda t0:lambda t:(lambda u:dict(x=-40-120*u+16*u*u,y=-46*u,sx=.22+.42*u,sy=1.7+3.4*u,turn=8*u,show=0<=t-t0<2.6))(max(0,t-t0)/1.3))(t0));s.pin(1500,224)
    s.fade((lambda t0:lambda t:.48*ss(t0,t0+.35,t)*(1-ss(t0+.7,t0+2.5,t)))(t0),.15)
# the side away from the moon is darker: thin black sheets, one in the other
for j in range(22):
    e=1000+j*62;s.black(f'side{j}',.026,z=3);s.inside([(e+260,-900),(4200,-900),(4200,3200),(e-240,3200)])
# tall grass before it hides where the picture ends
def strip(rig,y,h,z,depth,seam,nm,amp,rate=8):
    b=mask(rig);half=(b[2]-b[0])*h/(b[3]-b[1])/2
    for j,x in enumerate((seam-half+60,seam+half-60)):s.put(rig,x,y,h,z=z,depth=depth,name=f'{nm}{j}',rate=rate,f=lambda t:dict(x=-amp*G(t,1500)*(.75+.5*noise(t,40+z,.6))+5*noise(t,50+z,2),sy=1-.06*G(t,1500)))
strip('steppe-grass-long',2230,520,-6,.7,700,'grass-back',22);strip('grass-photo-long',2330,640,4,.85,1900,'grass-mid',40);strip('grass-photo-long',2560,720,8,1.15,500,'grass-near',62)
x=60;i=0
while x<2950:
    i+=1;tall=1.0 if x<1350 or x>2350 else .55
    h=RN.uniform(700,1250)*tall;s.put('bluestem',x,RN.uniform(2300,2420),h,z=6,depth=1.0,name=f'blade{i}',rate=5,flip=i%3==0,f=(lambda i,x:lambda t:dict(turn=(-9,-4,2,6,9)[i%5]+1.4*noise(t,200+i,1.8)-11*G(t,x)*(.7+.6*noise(t,240+i,.45))+(16*(1-ss(51,58,t)) if 1350<x<2350 else 0)))(i,x));x+=RN.choice((50,80,110,150))*(1.0 if tall==1 else 1.7)
for j in range(9):
    s.black(f'grass-dark{j}',.07,z=9);y=1830+j*42;s.inside([(-900,y),(500,y+18),(1500,y-14),(4200,y+8),(4200,3300),(-900,3300)])
for i,(x,h,tn) in enumerate(((1010,640,-7),(1120,820,3),(1190,560,9),(1480,700,-5),(1560,880,2),(1640,600,8),(1890,520,-3))):
    s.put('bluestem',x,2300,h*1.6,z=5,depth=.9,name=f'tuft{i}',rate=5,flip=i%2>0,f=(lambda i,x,tn:lambda t:dict(turn=tn+1.3*noise(t,300+i,1.8)-11*G(t,x)*(.7+.6*noise(t,320+i,.45))))(i,x,tn))
s.black('night',lambda t:.93-.83*m(t)*(1 if t<46 else .95),z=14)
s.finish()

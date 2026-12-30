"""The script of scenes/quiet-pond-day.scene.json (B-053, B-054). It writes a draft, out/quiet-pond-day.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
import numpy as np
from PIL import Image
L=126;s=Quiet('pond-day',L);s.kind='../out/quiet';RN=random.Random(12)
s.cam=lambda t:(mix(1395,1485,ss(0,L,t)),mix(1120,1075,ss(0,L,t)),mix(1.13,1.0,ss(0,L,t)))
C=(1440,1080);K=1.1;DL=.45
S=lambda x,y:(1440+(x-C[0])*K,1080+(y-C[1])*K)
night=lambda t:max(1-ss(12,38,t),ss(92,113,t))
day=lambda t:(.5*ss(8,27,t)+.5*ss(38,52,t))*(1-ss(94,114,t))
W=[(3,6,10,.4),(40,43,48,.6),(55,58,64,1),(66,69,75,.9),(82,85,91,.6),(117,120,126,.35)]
G=lambda t,x:gust(max(0,t-(2880-x)/2880*2.2),W)
# the sky: stars, the day, big clouds at noon, the evening
s.photo('background','night-stars',(760,800),1.9,x=1440,y=520,z=-50,depth=.1,f=lambda t:dict(x=-.35*(t-60),turn=.018*(t-60)))
s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-50,depth=0,name='stars-out',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988);s.fade(lambda t:max(.9*ss(12,26,t)*(1-ss(92,100,t)),.74*ss(101,115,t)))
s.photo('sky-day','marsh',C,K*1.04,quiet=False,x=1440,y=1090,z=-49,depth=.3,f=lambda t:dict(x=-.35*(t-60)));s.fade(day)
s.photo('sky-noon','sky-cloud',(1440,1300),1.45,x=1440,y=1190,z=-48,depth=.25,f=lambda t:dict(x=300-13*(t-46)));s.fade(lambda t:ss(46,59,t)*(1-ss(73,82,t)))
s.photo('sky-evening','sky-sunset',(1440,1330),1.3,x=1440,y=1200,z=-47,depth=.2,f=lambda t:dict(x=170-9*(t-78)));s.fade(lambda t:ss(81,91,t)*(1-ss(100,114,t)))
# the sun comes up on the left
sun=lambda t:(26*max(0,t-26)*.5,-19*max(0,t-26))
s.glow('dawn',640,1120,60,1500,lambda t:.0185*ss(14,32,t)*(1-ss(46,60,t)),n=48,z=-46,depth=.15,move=lambda t:(sun(t)[0],min(0,sun(t)[1])))
for j in range(10):
    s.paper(f'sun{j}',640,1120,2.4,-46,.15);r_=66-3.2*j;s.inside([(1440+r_*cos(2*pi*k/36),1080+r_*sin(2*pi*k/36)) for k in range(36)],of='dawn-host');s.fade(lambda t:.3*ss(24,28,t)*(1-ss(46,56,t)))
# the land in front of the sky, cut along the trees
im=np.asarray(Image.open(R+'assets/bg-marsh/parts/bg.png').convert('L')).astype(float)
def top(x):
    c=im[880:1190,max(0,min(2879,x-3)):x+4].mean(1)
    for i in range(300):
        if c[i]<120 and c[i:i+22].mean()<118:return 880+i
    return 1160
T=[(x,top(x)) for x in range(0,2880,9)]
LINE=[S(x,y+1) for x,y in T];LINE=[(-800,LINE[0][1])]+LINE+[(3700,LINE[-1][1])];LAND=LINE+[(3700,3300),(-800,3300)]
s.photo('land','marsh',C,K,z=-40,depth=DL);s.inside(LAND)
# the water runs: two copies drift, and one fades while the other starts again
P=7;dx,dy=-26,34
SHORE=[(-60,1500),(300,1490),(700,1545),(1000,1565),(1250,1560),(1560,1600),(1720,1640),(1950,1625),(2080,1590),(2320,1590),(2600,1560),(2940,1540),(2940,2500),(-60,2500)]
flow=lambda ph:lambda t:(lambda u:dict(x=dx*(u-.5),y=dy*(u-.5)))(((t+ph)%P)/P)
for nm,ph in(('water-a',0),('water-b',P/2)):
    s.photo(nm,'marsh',C,K,z=-39 if ph==0 else -38,depth=DL);s.inside([S(*p) for p in SHORE])
FLOW=True
# reeds move in the wind
for i,(o,foot,a) in enumerate(([[(350,1310),(390,1215),(520,1180),(760,1175),(960,1200),(980,1290),(950,1420),(880,1430),(700,1400),(540,1390)],(680,1390),.7],[[(1215,1410),(1220,1300),(1350,1290),(1360,1400)],(1290,1405),1.2],[[(1455,1385),(1460,1290),(1530,1290),(1525,1385)],(1490,1382),1.3],[[(1255,1520),(1270,1420),(1430,1375),(1580,1375),(1600,1500),(1530,1530)],(1430,1525),1.1],[[(1605,1590),(1610,1440),(1860,1425),(1990,1450),(1960,1580),(1760,1610)],(1790,1600),1.1],[[(2150,1575),(2160,1500),(2300,1500),(2310,1575)],(2230,1573),1.2],[[(2280,1370),(2290,1300),(2620,1300),(2620,1370)],(2450,1370),.8])):
    s.plant(f'reeds{i}','marsh',C,K,o,foot,(lambda i,a,x:lambda t:dict(turn=a*(.3*noise(t,i,1.6)-1.1*G(t,x)*(.7+.6*noise(t,i+20,.6)))))(i,a,S(*foot)[0]),z=-37,depth=DL,rate=3)
# shadows of clouds go over the water at noon
def patch(nm,black,w,h,g,x0,y0,v,tf,n=14,z=-34):
    wob=[RN.uniform(.84,1.16) for _ in range(24)]
    s.paper(f'{nm}-host',x0,y0,1,-60,DL,lambda t:dict(x=v*(t-tf)));s.fade(0)
    for j in range(n):
        f=1-j/(n*1.2)
        if black:s.put('photo-pine-edge',1440,1080,1,pivot=None,z=z,depth=DL,name=f'{nm}{j}',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988)
        else:s.paper(f'{nm}{j}',1440,1500,2.4,z,DL)
        s.inside([(1440+w/2*f*wob[k]*cos(2*pi*k/24),1080+h/2*f*wob[k]*sin(2*pi*k/24)) for k in range(24)],of=f'{nm}-host');s.fade(lambda t:g(t))
noon=lambda t:ss(50,58,t)*(1-ss(78,86,t))
patch('cloud-a',True,2300,560,lambda t:.055*noon(t),1500,1750,-120,60)
patch('cloud-b',True,1700,420,lambda t:.05*noon(t),1500,1560,-120,74)
# light on the water below the sun and below the moon
patch('gleam',False,900,900,lambda t:.03*ss(20,34,t)*(1-ss(44,58,t)),760,1720,13,26,16)
# the night lies on the land
s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-30,depth=DL,name='land-dark',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988);s.inside(LAND);s.fade(lambda t:.84*night(t))
# the moon and its road on the water
MX,MY=2130,1160
mo=lambda t:(-3.2*max(0,t-103),-19*max(0,t-103))
s.put('photo-moon-full',MX,MY,150,pivot='mid',z=-44,depth=.15,name='moon',f=lambda t:dict(x=mo(t)[0],y=mo(t)[1],show=t>98),rate=1);s.inside([(1440+58*cos(2*pi*k/40),1080+58*sin(2*pi*k/40)) for k in range(40)],of='moonlight-host')
for j in range(5):
    r_=58-2*j;s.paper(f'moon-white{j}',MX,MY,2.4,-43,.15);s.inside([(1440+r_*cos(2*pi*k/36),1080+r_*sin(2*pi*k/36)) for k in range(36)],of='moonlight-host');s.fade(lambda t:.2 if t>98 else 0)
s.glow('moonlight',MX,MY,92,800,lambda t:.0125*ss(102,112,t),n=42,z=-45,move=mo)
# the real ripples, lit: the photo itself inside a soft road
def road(nm,x,w0,w1,y0,y1,g,mv,n=16,z=-28,white=.42):
    s.paper(f'{nm}-host',x,1080,1,-60,DL,mv);s.fade(0)
    wob=[RN.uniform(-.1,.1) for _ in range(40)]
    for j in range(n):
        f=(1-j/n)**1.35;Y=[y0+(1-f)*70+(y1-y0-(1-f)*70)*i/12 for i in range(13)];w=lambda i:(w0+(w1-w0)*(i/12)**1.1)*f/2*min(1,.25+i/2.5)
        L_=[(1440-w(i)*(1+wob[i]),y) for i,y in enumerate(Y)];R_=[(1440+w(i)*(1+wob[i+20]),y) for i,y in enumerate(Y)]
        s.photo(f'{nm}{j}','marsh',C,K,z=z,depth=DL,f=lambda t:dict(x=11*sin(2*pi*t/5),y=-14*sin(2*pi*t/5)),rate=2);s.inside(L_+R_[::-1],of=f'{nm}-host');s.fade(g)
        if j%2:s.paper(f'{nm}w{j}',1440,1500,2.4,z,DL);s.inside(L_+R_[::-1],of=f'{nm}-host');s.fade(lambda t:g(t)*white)
road('sunroad',700,120,900,1215,2300,lambda t:.10*ss(24,34,t)*(1-ss(40,54,t)),lambda t:dict(x=13*max(0,t-26)),z=-37)
# the moon road: the bright crests of the real ripples, each one a short flat piece of light that flickers
from PIL import ImageFilter as IF
g8=Image.open(R+'assets/bg-marsh/parts/bg.png').convert('L');hp=im-np.asarray(g8.filter(IF.GaussianBlur(16))).astype(float)
hp=np.asarray(Image.fromarray(np.clip(hp*4+100,0,255).astype(np.uint8)).filter(IF.GaussianBlur(1.6))).astype(float)
AX=lambda y:C[0]+(MX-1440)/K-55-(y-1230)*.03
seen=np.zeros_like(hp,bool);PC=[]
for y in range(1590,2150,3):
    v=(y-1230)/930;sg=36+185*v
    for x in range(int(AX(y)-2.6*sg),int(AX(y)+2.6*sg),3):
        if 0<=x<2880 and hp[y,x]>150+0*v and not seen[y,x]:
            st=[(y,x)];seen[y,x]=True;c=[]
            while st and len(c)<9000:
                p,q=st.pop();c.append((q,p))
                for e,f in((1,0),(-1,0),(0,1),(0,-1)):
                    m,n=p+e,q+f
                    if 0<=m<2160 and 0<=n<2880 and hp[m,n]>150 and not seen[m,n]:seen[m,n]=True;st.append((m,n))
            if len(c)>45:PC.append(c)
sh=[]
for c in PC:
    A_=np.array(c,float);x0=A_[:,0].min();x1=A_[:,0].max()
    # a long crest gives several pieces, with gaps
    xs=x0
    while xs<x1-8:
        ln=RN.uniform(22,95)*(.45+.75*(A_[:,1].mean()-1230)/930);q=A_[(A_[:,0]>=xs)&(A_[:,0]<xs+ln)]
        if len(q)>20:
            n_=6;up=[];lo=[]
            for k in range(n_+1):
                xx=q[:,0].min()+(q[:,0].max()-q[:,0].min())*k/n_;w=q[np.abs(q[:,0]-xx)<=max(2,ln/n_/2)]
                if len(w):m=np.median(w[:,1]);h=min(7,(w[:,1].max()-w[:,1].min())/2)*sin(pi*(k+.35)/(n_+.7))+.5;up.append((xx,m-h));lo.append((xx,m+h))
            sh.append((q[:,0].mean(),q[:,1].mean(),up+lo[::-1]))
        xs+=ln+RN.uniform(8,40)
RN.shuffle(sh);use=[]
for x,y,p in sh:
    v=(y-1230)/930;d_=(x-AX(y))/(36+185*v)
    if RN.random()<1.0*2.718**(-d_*d_/1.1):use.append((x,y,p,d_))
use=use[:105]
for i in range(60):       # far away the ripples are too small to see: short flat lines, near each other
    y=1222+380*((i+.5)/60)**1.25;v=(y-1230)/930;sg=13+75*max(0,v);d_=RN.gauss(0,1);x=AX(y)+d_*sg;w=(9+58*max(0,v))*RN.uniform(.5,1.5);h=(1.1+3.2*max(0,v))*RN.uniform(.7,1.2)
    use.append((x,y,[(x+w/2*cos(2*pi*k/8),y+h*sin(2*pi*k/8)) for k in range(8)],d_*.8))
print('pieces',len(use),len(sh))
for i,(x,y,p,d_) in enumerate(use):
    per=RN.uniform(1.6,3.6);ph=RN.uniform(0,6.28);br=max(.25,.95-.32*abs(d_));lo_=.35*max(0,1-abs(d_))
    s.paper(f'glint{i}',*S(x,y),1,-27,DL,None,1)
    s.inside([S(*q) for q in p])
    s.fade((lambda per,ph,br,lo_:lambda t:0 if t<106 else ss(107,118,t)*br*(lo_+(1-lo_)*max(0,sin(2*pi*t/per+ph))))(per,ph,br,lo_),.6)
# mist in the morning
for i,(x,y,k,v,g,z,d) in enumerate(((700,1240,1.0,9,.62,-36,.45),(2100,1250,1.05,8,.6,-36,.45),(1300,1330,1.25,14,.6,-33,.5),(2600,1390,1.3,12,.55,-33,.5),(300,1450,1.5,17,.5,-27,.6),(1900,1560,1.8,20,.45,-26,.7),(900,1800,2.3,26,.34,-20,.85))):
    s.fog(f'mist{i}',x,y,k,v,(lambda g,i:lambda t:g*ss(9+i,26+i,t)*(1-ss(40+i*1.2,58+i*1.2,t)))(g,i),z=z,depth=d,flip=i%2>0)
# fireflies when it is dark
for i in range(14):
    x,y=RN.uniform(300,2700),RN.uniform(1230,1420);r=RN.uniform(4,7);q=[RN.uniform(104,124) for _ in range(4)]
    s.paper(f'fly{i}',x,y,1,-22,DL,None);s.inside([(x+r*cos(2*pi*k/8),y+r*sin(2*pi*k/8)) for k in range(8)]);s.fade((lambda q:lambda t:max([ss(a,a+.3,t)*(1-ss(a+.5,a+1.2,t)) for a in q]))(q),.3)
# reeds near us
for j,x in enumerate((260,2650)):
    s.put('reeds-photo-long',x,2470,420,z=9,depth=1.25,name=f'near{j}',flip=j>0,rate=3,f=(lambda x:lambda t:dict(x=-26*G(t,x)+5*noise(t,60+x,2),y=60))(x)) if 0 else None
s.black('dark',lambda t:max(.55*(1-ss(0,5,t)),.10*night(t)),z=30)
s.finish()
fn=R+'out/quiet-pond-day.scene.json';d=json.load(open(fn))
d['keys']=[k for k in d['keys'] if k['who'] not in('water-a','water-b')]
n=0
while n*P<L:
    t=n*P
    d['keys']+=[dict(t=round(t,3),who='water-a',move=[round(-dx/2),round(-dy/2)],ease='step'),dict(t=round(t+P-.01,3),who='water-a',move=[round(dx/2),round(dy/2)],ease='linear')]
    a=max(0,t-P/2)
    d['keys']+=[dict(t=round(a,3),who='water-b',move=[round(-dx/2) if n else 0,round(-dy/2) if n else 0],ease='step'),dict(t=round(t+P/2-.01,3),who='water-b',move=[round(dx/2),round(dy/2)],ease='linear')]
    d['keys']+=[dict(t=round(t,3),who='water-b',fade=1,ease='linear' if n else 'step'),dict(t=round(t+P/2,3),who='water-b',fade=0,ease='linear')];n+=1
d['keys']=[k for k in d['keys'] if k['t']<=L];d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'))

d=json.load(open(fn));g=[m['name'] for m in d['cast'] if m['name'].startswith('glint')]
for i,w in enumerate(g):
    q=random.Random(i);ph=q.uniform(0,6.28);t=104.0;b=q.uniform(3,6);d['keys'].append(dict(t=0,who=w,move=[0,0],ease='step'));d['keys'].append(dict(t=104,who=w,move=[0,0],ease='step'));k=0
    while t<L:t+=2.5;k+=1;t_=min(t,L);d['keys'].append(dict(t=round(t_,2),who=w,move=[round(-1.6*(t_-104)+b*sin(k*2.2+ph)),round(b*.7*cos(k*2.2+ph))],ease='inout'))
import collections;print(collections.Counter(''.join(c for c in k['who'] if not c.isdigit()) for k in d['keys']).most_common(6))
for m in d['cast']:
    if m['name'].startswith('glint'):m['inside']['points']=[[round(x),round(y)] if y>1700 else [round(x),round(y,1)] for x,y in m['inside']['points']]
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))

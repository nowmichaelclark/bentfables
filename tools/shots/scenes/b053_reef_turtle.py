"""The script of scenes/quiet-reef-turtle.scene.json (B-053, B-054). It writes a draft, out/quiet-reef-turtle.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np
L=78;s=Quiet('reef-turtle',L);s.kind='../out/quiet';RN=random.Random(6)
cam=[(0,(1560,1190,1.85)),(20,(1520,1130,1.50)),(38,(1560,960,1.30)),(56,(1460,930,1.24)),(78,(1440,1075,1.02))]
def cm(t):
    for (a,p),(b,q) in zip(cam,cam[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return cam[-1][1]
s.cam=lambda t:tuple(sum(c)/13 for c in zip(*[cm(max(0,min(L,t+.6*(i-6)))) for i in range(13)]))
C=(1440,1080)
s.photo('background','reef-light',C,1,z=-50,depth=1)
FLOW=[(-60,-60),(2940,-60),(2940,820),(2700,1040),(2560,1200),(2300,1190),(2060,1180),(1930,1100),(1900,860),(1820,770),(1640,740),(1400,745),(1290,880),(1250,1040),(1290,1200),(1330,1330),(1100,1420),(780,1420),(600,1300),(420,1250),(240,1230),(-60,1180)]
for q in 'ab':
    s.photo(f'sea-{q}','reef-light',C,1.03,x=1440,y=1080,z=-49 if q=='a' else -48,depth=1);s.inside(FLOW)
sw=lambda t,i:sin(2*pi*t/6.2+i)+.35*sin(2*pi*t/3.7+i*2)
for i,(o,foot,a,p) in enumerate(([[(1650,1330),(1600,1470),(1500,1520),(1410,1440),(1390,1320),(1300,1180),(1240,1010),(1290,850),(1360,745),(1500,735),(1660,740),(1760,810),(1900,870),(1920,970),(1890,1140),(1830,1230),(1740,1260),(1720,1330)],(1688,1318),1.5,0],[[(450,1720),(440,1560),(520,1340),(580,1350),(640,1500),(700,1470),(720,1640),(690,1730)],(560,1730),2.2,1.1],[[(170,1900),(110,1700),(120,1530),(200,1520),(290,1520),(290,1640),(240,1780),(230,1900)],(205,1900),2.4,1.9],[[(400,2160),(450,1750),(560,1690),(700,1740),(740,1900),(700,2060),(600,2160)],(600,2120),.8,.7])):
    s.plant(f'coral{i}','reef-light',C,1,o,foot,(lambda a,p:lambda t:dict(turn=a*sw(t,p)))(a,p),z=-27,depth=1,rate=3)
# the rocks again, so that fish can swim behind them
ROCK=[(1440,2300),(1450,2010),(1520,1900),(1600,1760),(1665,1640),(1655,1440),(1690,1330),(1740,1290),(1880,1335),(1960,1375),(2030,1440),(2015,1540),(2110,1640),(2150,1760),(2175,1790),(2210,1620),(2225,1400),(2290,1265),(2420,1235),(2600,1255),(2700,1085),(2900,965),(2900,2300)]
s.photo('rocks','reef-light',C,1,z=-20,depth=1);s.inside(ROCK)
# outlines of the figures: everything here is dark against the light
def trace(im,Q,n):
    """walks round the largest dark shape of an alpha picture"""
    w,h=im.size;g=np.asarray(im.split()[3].resize((w//Q+1,h//Q+1),Image.BOX))>110;g=np.pad(g,2)
    lab=np.zeros(g.shape,int);best=(0,0);k=0
    for y0,x0 in zip(*np.nonzero(g)):
        if lab[y0,x0]:continue
        k+=1;st=[(y0,x0)];lab[y0,x0]=k;c=0
        while st:
            y,x=st.pop();c+=1
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                if g[y+a,x+b] and not lab[y+a,x+b]:lab[y+a,x+b]=k;st.append((y+a,x+b))
        best=max(best,(c,k))
    g=lab==best[1];y,x=map(int,next(zip(*np.nonzero(g))));p0=p=(y,x);D=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)];d=0;out=[p]
    for _ in range(9000):
        for e in range(8):
            q=(d+6+e)%8;m=(p[0]+D[q][0],p[1]+D[q][1])
            if g[m]:p=m;d=q;break
        if p==p0 and len(out)>8:break
        out.append(p)
    P=[((x-2+.5)*Q,(y-2+.5)*Q) for y,x in out];z=max(1,len(P)//n)
    P=[(sum(P[(i+j)%len(P)][0] for j in(-2,-1,0,1,2))/5,sum(P[(i+j)%len(P)][1] for j in(-2,-1,0,1,2))/5) for i in range(0,len(P),z)];return P
def parts(rig):
    r=json.load(open(R+f'assets/{rig}/{rig}.rig.json'))['parts'];return {p['name']:(p,Image.open(R+f'assets/{rig}/{p["file"]}').convert('RGBA')) for p in r}
def sil(nm,z,g,pts,of):
    s.put('photo-pine-edge',1440,1080,1,pivot=None,z=z,depth=1,name=nm,rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988);s.inside(pts,of=of);s.fade(g)
def grey(nm,z,pts,of):
    """dark grey, not black: there is water between us and it. One flat tone, so that the joints do not show"""
    s.put('bg-graveyard-night',1440,1080,1,pivot=None,z=z,depth=1,name=nm,rate=1,f=lambda t:dict(sx=76,sy=76),whole=True);s.pin(740,645);s.inside(pts,of=of)
# the school: small fish that hang by the sea fan, and go when the large shape comes
pt=parts('herring');b,bi=pt['body'];tl,ti=pt['tail'];W_=Image.new('RGBA',(1040,420));bx,by=b['at'][0]-b['pin'][0],b['at'][1]-b['pin'][1];T_=Image.new('RGBA',W_.size);T_.paste(bi,(20+int(bx),20+int(by)));W_=Image.alpha_composite(W_,T_);T_=Image.new('RGBA',W_.size);T_.paste(ti,(int(20+bx+tl['at'][0]-tl['pin'][0]),int(20+by+tl['at'][1]-tl['pin'][1])));W_=Image.alpha_composite(W_,T_)
FO=trace(W_,12,44);cx=sum(p[0] for p in FO)/len(FO);cy=sum(p[1] for p in FO)/len(FO)
GO=35.2
for i in range(30):
    a=RN.uniform(0,6.28);rr=RN.random()**.5;x0,y0=1130+330*rr*cos(a),1240+210*rr*sin(a);far=RN.random();ln=mix(118,66,far);k=ln/960;t0=RN.uniform(-1.2,1.2);dg=GO+(x0-1460)*-.0022+RN.uniform(0,.35);sd=i+100;per=RN.uniform(.42,.6);vy=RN.uniform(-.38,.22);bk=RN.uniform(60,71)
    def f(t,x0=x0,y0=y0,t0=t0,dg=dg,sd=sd,per=per,vy=vy,k=k,bk=bk):
        inn=1-ss(3+t0,14+t0,t);x=x0+980*inn+70*noise(t,sd,5.5)-22*noise(t,sd+1,2.2);y=y0-120*inn+46*noise(t,sd+40,5)+30*noise(t,77,9)
        u=max(0,t-dg);x-=1500*u*u/(u+.55);y+=vy*900*u*u/(u+.7)
        return dict(x=x-x0,y=y-y0,turn=5*noise(t,sd+40,2.5)-(vy*30 if u>0 else 0)*min(1,u*3),sx=k*(1+.05*sin(2*pi*t/per*(1 if u<=0 else 2.2)+sd)),sy=k,show=t<dg+2.6)
    s.paper(f'fish{i}-host',x0,y0,1,-60,1,f,4);s.fade(0);s.inside([(1400,1040),(1480,1040),(1480,1120)])
    s.more[f'fish{i}-host'].pop('inside');sil(f'fish{i}',-24+(far<.5),mix(.80,.42,far),[(1440+p[0]-cx,1080+p[1]-cy) for p in FO],f'fish{i}-host')
# the turtle
pt=parts('sea-turtle');TK=.50
TW=[(34,3200,1080),(42,2560,760),(49,1920,520),(56,1230,500),(64,460,640),(73,-520,660)]
def way(t):
    for i in range(len(TW)-1):
        a,b=TW[i],TW[i+1]
        if t<=b[0] or i==len(TW)-2:
            p,q=TW[max(0,i-1)],TW[min(len(TW)-1,i+2)];h=b[0]-a[0];u=max(0,min(1,(t-a[0])/h));o=[]
            for c in(1,2):
                m0=(b[c]-p[c])/(b[0]-p[0]);m1=(q[c]-a[c])/(q[0]-a[0]);o.append((2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*h*m0+(3*u*u-2*u**3)*b[c]+(u**3-u*u)*h*m1)
            return o
ST=[37,42.6,48.4,54.6,60.6,66.5]      # strokes, with long glides between them
def stroke(t):
    v=0
    for a in ST:v+=ss(a-1.5,a,t)*(1-ss(a,a+1.0,t))-.62*ss(a,a+1.0,t)*(1-ss(a+1.0,a+3.2,t))
    return v
def tf(t):
    x,y=way(t);x2,y2=way(min(73,t+.4));x1,y1=way(max(34,t-.4));import math
    h=math.degrees(math.atan2(-(y2-y1),-(x2-x1)));return dict(x=x-1900,y=y-330-13*stroke(t),turn=-34+h+2.5*stroke(t)*.4,show=34<t<73)
bp,bim=pt['body'];ox,oy=bp['pin']
s.paper('turtle-host',1900,330,TK,-60,1,tf,8);s.fade(0)
s.pin(1440,1080)
mirror={'flipper_left':1,'flipper_right':-1,'back_flipper':.45,'back_flipper_low':-.45,'head':0}
grey('turtle-body',-12,[(1440+x-ox,1080+y-oy) for x,y in trace(bim,10,84)],'turtle-host')
lim=lambda n,t:(mirror[n]*27*stroke(t)+(3*noise(t,9,3) if n=='head' else 0))
for n,(p,im) in pt.items():
    if n=='body':continue
    s.paper(f'turtle-{n}-host',1440+p['at'][0]-ox,1080+p['at'][1]-oy,1,-60,1,(lambda n:lambda t:dict(turn=lim(n,t)))(n),8);s.on('turtle-host/bg');s.fade(0)
    grey(f'turtle-{n}',-13,[(1440+x-p['pin'][0],1080+y-p['pin'][1]) for x,y in trace(im,8,64)],f'turtle-{n}-host')
# light: slow beams from the surface, and a moment of shade when the turtle is under the sun
for i,(x,w,per) in enumerate(((1250,150,7),(1640,220,9),(2060,170,8),(2420,240,10))):
    s.beam(f'ray{i}',x-60,w,(lambda per,i:lambda t:.17*(.55+.45*sin(2*pi*t/per+i*1.7)))(per,i),z=-25,depth=1,down=1750,n=7,seed=i)
for i in range(26):
    x,y=RN.uniform(200,2700),RN.uniform(500,1900);sd=i+300;r=RN.uniform(4,9)
    s.put('confetti-dot',x,y,r,pivot='mid',z=RN.choice((-28,-5)),depth=1,name=f'speck{i}',rate=1,f=(lambda sd:lambda t:dict(x=110*noise(t,sd,8)+20*sin(2*pi*t/6.2),y=70*noise(t,sd+40,7)))(sd));s.fade(RN.uniform(.25,.55))
s.black('shade',lambda t:.17*ss(44,48.5,t)*(1-ss(50,55,t)),z=8)
s.finish()
fn=R+'out/quiet-reef-turtle.scene.json';d=json.load(open(fn));d['keys']=[k for k in d['keys'] if k['who'] not in('sea-a','sea-b')]
P=6.4
for nm,ph in(('sea-a',0),('sea-b',P/2)):
    t=-ph;d['keys'].append(dict(t=0,who=nm,fade=0 if ph==0 else 1,ease='step'))
    while t<L:
        at=lambda u:[round(-46*(u-.5),1),round(30*(u-.5),1)];a=max(0,t)
        d['keys']+=[dict(t=round(a,3),who=nm,move=at((a-t)/P),ease='step'),dict(t=round(t+P-.004,3),who=nm,move=at(1),ease='linear')]
        for u,v in((.5,1),(1,0)):
            if t+u*P>0:d['keys'].append(dict(t=round(t+u*P,3),who=nm,fade=v,ease='linear'))
        t+=P
d['keys']=[k for k in d['keys'] if k['t']<=L];d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'))

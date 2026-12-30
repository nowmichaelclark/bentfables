"""The script of scenes/quiet-twig-in-water.scene.json (B-053, B-054). It writes a draft, out/quiet-twig-in-water.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from bisect import bisect
L=64;s=Quiet('twig-in-water',L);s.kind='../out/quiet';RN=random.Random(12)
s.cam=lambda t:(1440,1080,1)
C=(1330,1190);K=3.6
S=lambda x,y:(1440+(x-C[0])*K,1080+(y-C[1])*K)
s.photo('background','georgia-woods',C,K,z=-50,depth=1)
# the water runs: two copies of each fall take turns, and each one moves down
FLOW=[];KEYS=[]
def flow(nm,pts,d,P,z=-46,op=1):
    for q in(0,1):
        a=f'{nm}-{q}';s.photo(a,'georgia-woods',C,K,z=z+q,depth=1);s.inside([S(*p) for p in pts]);b=-P*q/2
        while b<L:
            for u in(0,.5,1):
                t=b+u*P
                if t<-P/2 or t>L+P/2:continue
                tt=max(0,min(L,t));uu=(tt-b)/P
                if u==0 and t>=0:KEYS.append(dict(t=round(tt,3),who=a,move=[round(-d[0]*K/2,1),round(-d[1]*K/2,1)],fade=0,ease='step'));continue
                if u==0:KEYS.append(dict(t=0,who=a,move=[round(d[0]*K*(uu-.5),1),round(d[1]*K*(uu-.5),1)],fade=round(op*(1-abs(2*uu-1)),3),ease='step'));continue
                if t<0:continue
                KEYS.append(dict(t=round(tt,3),who=a,move=[round(d[0]*K*(uu-.5),1),round(d[1]*K*(uu-.5),1)],fade=round(op*(1-abs(2*uu-1)),3),ease='linear'))
            b+=P
COL=[(1371,1146),(1400,1141),(1455,1137),(1456,1250),(1459,1350),(1464,1398),(1400,1412),(1386,1380),(1373,1300),(1368,1220)]
flow('column',COL,(0,30),.9)
flow('fall-a',[(1072,1165),(1152,1160),(1138,1230),(1106,1310),(1135,1360),(1082,1350),(1070,1300)],(-2,26),1.0)
flow('fall-b',[(1150,1160),(1216,1158),(1180,1250),(1140,1382),(1088,1352),(1112,1300),(1138,1230)],(-10,28),.95)
flow('fall-c',[(1207,1250),(1232,1180),(1330,1105),(1264,1230),(1259,1330),(1256,1405),(1172,1385),(1187,1320)],(-10,28),.88)
flow('dome',[(1110,1005),(1180,992),(1260,1002),(1340,1052),(1380,1090),(1320,1104),(1230,1148),(1110,1148),(1092,1100)],(5,16),1.5)
flow('right',[(1550,1187),(1600,1182),(1760,1190),(1760,1400),(1482,1410),(1522,1350),(1582,1270)],(-12,24),1.1)
flow('left',[(887,1165),(925,1175),(940,1260),(965,1400),(920,1420),(850,1390),(850,1270),(880,1230)],(2,26),1.05)
# the twig and the water: the water takes the tip and pulls, the twig slips out and springs back
DT=1/120;X=[];x,v=2.,0.;st='in';lim=11.;pull=1.;since=0;next_=0;REL=[];CAT=[]
for i in range(int(L/DT)+2):
    t=i*DT;since+=DT
    if st=='in':
        # the water pulls, and shakes it
        a=pull*(1+.35*sin(2*pi*.9*t+1)+.25*noise(t,2,.35))*36-(x*2.6)-v*6+(34*sin(2*pi*6.3*t)+26*sin(2*pi*8.9*t+1))*.55
        if since>6.2 or x>lim:st='out';since=0;REL.append(t);v=-10;next_=RN.choice((.25,.5,.9,1.4,2.6,.4));
    else:
        a=-(2*pi*1.45)**2*x*.62-v*1.15+4*noise(t,3,.5)
        if since>next_ and v>0 and 0<x<5:
            st='in';since=0;CAT.append(t);lim=RN.choice((8.5,10,12,13.5,15.5,40));pull=RN.uniform(1.05,1.75) if lim<30 else RN.uniform(1.1,1.3);v*=.35
    v+=a*DT;x+=v*DT;X.append((x,1 if st=='in' else 0))
print('slips',len(REL),[round(r,1) for r in REL],'max',max(p[0] for p in X),min(p[0] for p in X))
def ang(t):i=max(0,min(len(X)-2,t/DT));a=int(i);return mix(X[a][0],X[a+1][0],i-a)
def wet(t):
    n=0
    for q in range(9):n+=X[max(0,min(len(X)-1,int((t+(q-4)*.02)/DT)))][1]
    return n/9
TK=1.12;BX,BY=-185,1190          # where the stem comes into the picture
J=[(0,772),(520,682),(1000,622),(1480,664)];WT=(.15,.21,.27,.37)
st_=lambda p:(BX+(p[0]-J[0][0])*TK,BY+(p[1]-J[0][1])*TK)
def place(k):
    def f(t):
        r=0;px,py=J[0];X_,Y_=st_(J[0])
        for i in range(k+1):
            qx,qy=J[i];c,d=cos(r*pi/180),sin(r*pi/180);X_,Y_=X_+((qx-px)*c-(qy-py)*d)*TK,Y_+((qx-px)*d+(qy-py)*c)*TK;px,py=qx,qy;r+=WT[i]*ang(t-.028*i)+.10*(i+1)*noise(t,30+i,1.7)
        x0,y0=st_(J[k]);return dict(x=X_-x0,y=Y_-y0,turn=r)
    return f
def tip(t):
    k=3;p=place(k)(t);x0,y0=st_(J[k]);r=p['turn']*pi/180;u,w=(1740-J[k][0])*TK,(790-J[k][1])*TK;return x0+p['x']+u*cos(r)-w*sin(r),y0+p['y']+u*sin(r)+w*cos(r)
CUT=[(-10,[]),(520,[]),(1000,[]),(1480,[]),(1830,[])]
def edge(xc,lean,sd):return [(xc+lean*(y-650)/500+13*sin(y/37+sd),y) for y in range(-10,1260,45)]
E=[[(-20,-10),(-20,1250)],edge(520,-60,1),edge(1000,130,2),edge(1480,40,3),[(1830,-10),(1830,1250)]]
for k in range(4):
    x0,y0=st_(J[k]);pts=[(x-(34 if k else 0),y) for x,y in E[k]]+[(x+(34 if k<3 else 0),y) for x,y in E[k+1][::-1]]
    for nm,z in((f'twig{k}h',-60),(f'twig{k}',4-k)):
        s.put('hemlock-twig',x0,y0,TK,whole=True,pivot=None,z=z,depth=1,name=nm,rate=15,f=place(k));s.pin(*J[k])
        s.fade(0) if z==-60 else s.inside(pts,of=f'twig{k}h')
    s.black(f'tone{k}',.20,z=5);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1)
    # a little darker than in the photo: it hangs in the shade. Only the plant itself, so the tone goes on the background instead
    s.cast.pop();s.more.pop(f'tone{k}',None)
# water over the tip, while it is caught
VEIL=[(1384,1140),(1455,1137),(1456,1250),(1459,1350),(1462,1396),(1400,1410),(1392,1380),(1388,1300),(1386,1220)]
for q in range(4):
    P=.62;a=f'veil{q}';dx=(q%2)*9-4
    f=lambda t,q=q,dx=dx:(lambda u:dict(x=dx,y=(u-.5)*36*K))(((t/P+q/4)%1))
    s.photo(a,'georgia-woods',C,K,z=12,depth=1,f=f,rate=26);c=[(x+(1424-x)*.05*q,y) for x,y in VEIL];s.inside([S(*p) for p in c]);s.fade(lambda t,q=q:.40*wet(t)*(1-abs(2*((t/P+q/4)%1)-1)),.05)
# where the twig cuts the water: white, and drops
for j in range(4):
    f=lambda t,j=j:dict(x=tip(t)[0]-1440-60+14*sin(9*t+2*j),y=tip(t)[1]-1080-6+7*sin(13*t+j),turn=22+5*sin(7*t+j),sx=.8+.35*noise(t,60+j,.16),sy=.8+.5*noise(t,70+j,.13))
    s.paper(f'white{j}h',1440,1080,1,-60,1,f,15);s.fade(0);w,h=(74-13*j),(17-3*j);s.paper(f'white{j}',1440,1080,2.4,13,1);s.inside([(1440+w*(1+.22*sin(5*k+j))*cos(2*pi*k/26),1080+h*(1+.4*sin(7*k+2*j))*sin(2*pi*k/26)) for k in range(26)],of=f'white{j}h');s.fade(lambda t:.15*wet(t),.1)
for j in range(12):          # thrown off when it springs up, and some that drip
    ev=[]
    for n,r_ in enumerate(REL):
        q=random.Random(f'{j}-{n}');t0=r_+.05+.022*j*q.uniform(.5,1.5);tx,ty=tip(t0);ev.append((t0,tx-q.uniform(0,230),ty+q.uniform(-20,30),q.uniform(-260,330),q.uniform(-760,-180)))
    if j<5:
        t=3+j*1.7;q=random.Random(j)
        while t<L:
            if wet(t)<.5 and all(abs(t-e[0])>1.2 for e in ev):tx,ty=tip(t);ev.append((t,tx-q.uniform(20,560),ty+q.uniform(20,130),0,30))
            t+=q.uniform(1.5,4)
    ev.sort();T0=[e[0] for e in ev]
    def f(t,ev=ev,T0=T0):
        i=max(0,bisect(T0,t)-1);t0,x_,y_,vx,vy=ev[i];q=max(0,min(1.15,t-t0));return dict(x=x_+vx*q-1440,y=y_+vy*q+1050*q*q-1080,sy=1+.9*min(1,abs(vy+2100*q)/1400))
    def g(t,T0=T0):i=bisect(T0,t)-1;return .8 if i>=0 and 0<t-T0[i]<1.1 else 0
    r=RN.uniform(3.2,6.5);s.paper(f'drop{j}h',1440,1080,1,-60,1,f,15);s.fade(0);s.paper(f'drop{j}',1440,1080,2.4,14,1);s.inside([(1440+r*cos(pi*k/4),1080+r*1.2*sin(pi*k/4)) for k in range(8)],of=f'drop{j}h');s.fade(g,.04)
# the light in the woods changes a little
s.black('shade',lambda t:.10+.07*noise(t,90,7),z=-30)
s.finish()
fn=R+'out/quiet-twig-in-water.scene.json';d=json.load(open(fn));d['keys']=sorted(d['keys']+KEYS,key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))

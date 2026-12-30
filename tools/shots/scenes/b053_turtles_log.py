"""The script of scenes/quiet-turtles-log.scene.json (B-053, B-054). It writes a draft, out/quiet-turtles-log.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=72;s=Quiet('turtles-log',L);s.kind='../out/quiet';RN=random.Random(9);DU=json.load(open(S0+'duck.json'))
s.cam=lambda t:(mix(1250,1118,ss(23.5,35,t)),mix(1085,1186,ss(23.5,35,t)),mix(1.22,1.39,ss(23.5,35,t)))
def rig(nm,which,z,at=(0,0),f=None,rate=1,k=1):
    """a picture of this pond: `at` is a point of the photo, it turns there"""
    s.put(which,at[0],at[1],k,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate);ox,oy=ORG(which);s.pin(at[0]-ox,at[1]-oy)
def ORG(which):              # where the picture lies in the photo
    if which=='pond-log':return 0,0
    p=json.load(open(f'{R}assets/{which}/{which}.rig.json'))['parts'][0]['pin'];return -p[0],-p[1]
def black(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(pts,of=of)
rig('background','pond-log',-50)
# the log: upper and lower edge in the photo
TOP=[(-60,835),(60,850),(200,880),(330,915),(430,945),(560,968),(715,1000),(900,1045),(1100,1098),(1300,1150),(1500,1205),(1700,1262),(1850,1290),(2000,1316),(2200,1352),(2330,1368),(2500,1378),(2600,1410),(2760,1460),(2960,1510)]
LOW=[(-60,1010),(100,1030),(260,1060),(450,1110),(600,1155),(720,1186),(850,1215),(1000,1232),(1150,1262),(1300,1300),(1500,1350),(1650,1392),(1800,1422),(1950,1460),(2100,1520),(2250,1600),(2350,1660),(2550,1700),(2960,1800)]
def lin(P,x):
    for (a,b),(c,d) in zip(P,P[1:]):
        if x<=c:return b+(d-b)*(x-a)/(c-a)
    return P[-1][1]
GO=[9.6,13.4,14.25,20.2]          # when each one lets go
PLOP=[g+.95 for g in GO]
def bob(t):                       # the log comes up a little when a turtle leaves it, and swings
    v=0
    for p,k in zip(GO,(5,7,6,9)):
        if t>p+.45:q=t-p-.45;v+=-k*(1-2.718**(-q*2.2)*cos(q*3.4))
    v+=ss(59,67,t)*5
    return v*.8+1.1*noise(t,1,3.1)
# the log and the duck are one piece, so that they can move
rig('log-h','pond-log',-60,(2300,1500),lambda t:dict(y=bob(t),turn=.03*bob(t)),8);s.fade(0)
rig('log','pond-log',-20,(2300,1500),lambda t:dict(y=bob(t),turn=.03*bob(t)),8);s.inside([(x,y-1) for x,y in TOP]+LOW[::-1],of='log-h')
# where the turtles sat the log of the photo is empty: clean wood from beside it
for i,(dx,dy,sy,x0,x1) in enumerate(((292,80,.90,436,706),(545,146,.74,440,700),(800,210,.72,440,700),(-352,-72,.80,2215,2450))):
    f=lambda t,dx=dx,dy=dy,sy=sy:dict(x=dx,y=dy+bob(t),sy=sy,turn=1.2)
    PV=(570,1070) if x0<1000 else (2330,1460);rig(f'wood{i}-h','pond-log',-60,PV,f,8);s.fade(0)
    for j in range(9):
        c=j*(x1-x0)*.042;rig(f'wood{i}{j}','pond-log',-19,PV,f,8);s.fade(.33)
        n_=10;X=[x0+c+(x1-x0-2*c)*q/n_ for q in range(n_+1)];U=[(x,lin(TOP,x)+6+j*1.4+4*sin(x/19+j)) for x in X];D_=[(x,lin(LOW,x)-24-j*1.6+5*sin(x/23+j)) for x in X]
        zig=lambda a,b,sg:[(a[0]+(b[0]-a[0])*q/7+sg*(9+7*sin(q*2.6+j*1.7+i))*(1 if q%2 else -1),a[1]+(b[1]-a[1])*q/7) for q in range(1,7)]
        s.inside(U+zig(U[-1],D_[-1],1)+D_[::-1]+zig(D_[0],U[0],1),of=f'wood{i}-h')
# the duck: it stays. It looks, and that is all
LOOK=[(5.2,6.4,3),(10.9,12.6,7),(14.8,17.6,-5),(21.4,25.2,8),(33,35.5,-6),(44,47,4),(61,64.5,8)]
hd=lambda t:sum(k*ss(a,a+.35,t)*(1-ss(b,b+.6,t)) for a,b,k in LOOK)
db=lambda t:dict(y=bob(t),turn=.5*sin(2*pi*t/3.9)*.4+.25*(bob(t)-bob(t-.4)),sy=1+.004*sin(2*pi*t/2.3))
rig('duck-h','pond-log',-60,(390,950),db,8);s.fade(0);rig('duck','pond-log',-10,(390,950),db,8);s.inside(DU,of='duck-h')
HEAD=[(x,y) for x,y in DU if y<596 and x<250]+[(236,600),(222,628),(238,652),(200,660),(165,640)]
def dh(t):d=db(t);return dict(x=0,y=d['y'],turn=d['turn']+hd(t))
rig('dhead-h','pond-log',-60,(185,625),dh,10);s.fade(0);rig('dhead','pond-log',-9,(185,625),dh,10);s.inside(HEAD,of='dhead-h')
# the turtles
T=[dict(n=1,c=(880,985),face=-1,go=GO[0],dx=-46,turn=-34),dict(n=2,c=(1165,1080),face=-1,go=GO[1],dx=-60,turn=-30),dict(n=3,c=(1520,1155),face=1,go=GO[2],dx=24,turn=20),dict(n=4,c=(1990,1255),face=1,go=GO[3],dx=70,turn=27)]
PART={1:[('head',[(715,838),(752,836),(781,858),(776,884),(760,905),(738,912),(722,890)],(768,898),[(1.2,2.6,-7),(4.2,8,6),(8.6,9.5,-10)])],
2:[('head',[(1004,846),(1052,850),(1102,905),(1099,934),(1066,944),(1034,950),(1004,905)],(1062,940),[(2.2,4.4,9),(6.2,8.4,-6),(10.5,12.6,12)])],
3:[],4:[('head',[(2166,1206),(2186,1194),(2200,1187),(2222,1178),(2240,1169),(2262,1163),(2274,1176),(2282,1196),(2276,1214),(2260,1235),(2242,1257),(2215,1269),(2198,1272),(2150,1270),(2150,1225)],(2158,1240),[(3.1,5.0,-6),(6.0,8.8,5),(11.2,13.0,-9),(14.9,18.6,-12),(18.9,20,8)])]}
LEG=([(1705,1250),(1800,1225),(1846,1240),(1842,1290),(1790,1330),(1705,1352)],(1838,1248))
wl=lambda x:lin(LOW,x)            # the water line in front of the log
def slide(d,t):
    """how a turtle leaves: it pushes up, tips over, slides, and the water takes it"""
    u=t-d['go'];cx,cy=d['c']
    if u<-.6:return 0,0,0
    lift=ss(-.6,-.1,u)*(1-ss(.05,.5,u));q=max(0,u);a=ss(0,.62,u);fall=min(420,560*q*q+40*q)
    return d['dx']*(.25*lift+1.0*min(1.6,q*1.35)),-9*lift+fall,d['turn']*(.18*lift+a)
CLIP=lambda y0:[(-500,-900)]+[(-500,wl(-60)+y0)]+[(x,wl(x)+y0+3*sin(x/37)) for x in range(0,2900,60)]+[(3400,1900+y0),(3400,-900)]
def climb(t):
    """the first turtle comes back: three pushes"""
    v=.20*ss(56.2,57.4,t)+.27*ss(59.4,60.0,t)-.035*ss(60.1,60.6,t)+.31*ss(62.6,63.3,t)-.035*ss(63.4,63.9,t)+.29*ss(66.0,66.9,t);return v
for d in T:
    n=d['n'];z=0 if n==1 else 2 if n==2 else 4 if n==3 else 6;cx,cy=d['c'];end=d['go']+1.5
    on=lambda t,g=d['go']:1 if t<g-.62 else 0
    breath=lambda t,n=n:dict(y=bob(t)*(t<GO[n-1]+.3),sy=1+.006*sin(2*pi*t/(3.4+.5*n)+n))
    who=f'turtle{n}'
    P=PART[n]
    # it sits: the body, and what moves by itself
    rig(who+'-h',f'pond-turtle-{n}',-60,(cx,cy+90),breath,6);s.fade(0)
    rig(who+'-sits',f'pond-turtle-{n}',z,(cx,cy+90),breath,6);s.fade(on,.02)
    holes=[p[1] for p in P]+([LEG[0]] if n==4 else [])
    def part(nm,pts,piv,f,dz=1):
        rig(f'{who}-{nm}h',f'pond-turtle-{n}',-60,piv,f,10);s.fade(0);rig(f'{who}-{nm}',f'pond-turtle-{n}',z+dz,piv,f,10);O_=ORG(f'pond-turtle-{n}');s.inside([(x-O_[0],y-O_[1]) for x,y in pts],of=f'{who}-{nm}h');s.fade(on,.02)
    for nm,pts,piv,M in P:
        h=lambda t,M=M:sum(k*ss(a,a+.5,t)*(1-ss(b,b+.7,t)) for a,b,k in M)
        part(nm,pts,piv,lambda t,h=h,n=n:dict(y=breath(t)['y'],turn=h(t),sx=1+.004*abs(h(t))))
    if n==4:part('leg',*LEG,lambda t:dict(y=breath(t)['y'],turn=-13*ss(4.6,6.8,t)*(1-ss(10.2,12,t))+1.5*sin(9*t)*ss(6.6,7,t)*(1-ss(8,8.6,t))))
    # it goes: the whole turtle, and only what is above the water shows
    def go(t,d=d,n=n):
        x,y,a=slide(d,t)
        if n==1 and t>55.8:
            v=climb(t);w=1-v;pull=sum(ss(a-.35,a,t)*(1-ss(b,b+.5,t)) for a,b in((59.4,59.8),(62.6,63.1),(66.0,66.5)))
            return dict(x=-20*w-10*sin(3.1*v),y=300*w+bob(t),turn=30*ss(0,.45,w)+7*pull+1.2*sin(11*t)*pull)
        return dict(x=x,y=y+bob(t)*(t<d['go']),turn=a)
    rig(who+'-goes',f'pond-turtle-{n}',z,(cx,cy),go,20);s.inside(CLIP(6));s.fade((lambda t,g=d['go']:1 if g-.62<=t<g+1.6 or t>56.1 else 0) if n==1 else (lambda t,g=d['go']:1 if g-.62<=t<g+1.6 else 0),.02)
    # its mirror image
    rig(f'mirror{n}',f'pond-mirror-{n}',-30,(cx,1330),lambda t,n=n:dict(x=2.2*noise(t,20+n,1.3),sx=1+.012*sin(2.1*t+n)+.03*gust(t,[(d_['go']+.8,d_['go']+1.3,d_['go']+4,1) for d_ in T])),5)
    s.fade((lambda t,g=d['go']:1-ss(g+.5,g+1.2,t)+(.35*ss(60,61,t)+.65*ss(66,68.5,t))) if n==1 else (lambda t,g=d['go']:1-ss(g+.5,g+1.2,t)),.2)
# rings, and a few drops
def ring(nm,x,y,t0,R,life,o,z=-24):
    f=lambda t:(lambda q:dict(x=x-1440,y=y-1080,sx=.05+R*(1-(1-q)**1.7)/100,sy=(.05+R*(1-(1-q)**1.7)/100)*.33))(max(0,min(1,(t-t0)/life)))
    g=lambda t:0 if t<t0 or t>t0+life else o*max(0,1-(t-t0)/life)**1.3*ss(0,.35,t-t0)
    for c,(r0,r1,q) in enumerate(((100,80,.34),(96,86,.34),(80,64,.5))):
        nm_=f'{nm}{c}';A=lambda r,d:[(1440+r*cos(d*2*pi*k/40)*(1+.012*sin(5*k)),1080+r*sin(d*2*pi*k/40)) for k in range(41)]
        s.paper(nm_+'h',1440,1080,1,-60,1,f,8);s.fade(0);pts=A(r0,1)+A(r1,-1)
        if c<2:s.paper(nm_,1440,1080,2.4,z,1);s.inside(pts,of=nm_+'h')
        else:black(nm_,z,pts,0,nm_+'h')
        s.fade(lambda t,q=q:g(t)*q,.12)
for i,(d,p) in enumerate(zip(T,PLOP)):
    x=d['c'][0]+d['dx']*1.3;y=wl(x)+34;p-=.18
    for j,(dt,R_,li,o) in enumerate(((0,330,3.6,.55),(.32,300,4.2,.42),(.75,260,4.6,.32),(1.3,210,4.6,.22))):ring(f'ring{i}{j}-',x,y,p+dt,R_,li,o)
    sz=(.86,1.0,1.0,1.12)[i];op=lambda t,p=p:ss(p-.16,p+.16,t)
    el=lambda a,b,jag=0,sd=0,n=44:[(1440+a*cos(2*pi*k/n),1080+b*sin(2*pi*k/n)-(jag*max(0,.35+.4*sin(k*.61+sd*3)+.35*sin(k*.29+sd*5+i)+.18*sin(k*1.7+sd))*(1 if sin(2*pi*k/n)<.2 else .12))) for k in range(n)]
    for j in range(4):          # the hole
        q=1-.17*j;f=lambda t,p=p,x=x,y=y,q=q,op=op:dict(x=x-1440,y=y-1080+10,sx=(.3+.75*op(t))*q,sy=(.35+.65*op(t))*q*(1-.75*ss(p+.25,p+.8,t)))
        s.paper(f'hole{i}{j}h',1440,1080,1,-60,1,f,15);s.fade(0);black(f'hole{i}{j}',27,el(94*sz,13*sz),0,f'hole{i}{j}h');s.fade(lambda t,p=p:.19*ss(p-.14,p,t)*(1-ss(p+.3,p+.85,t)),.05)
    for j in range(5):          # the wall of water round it
        f=lambda t,p=p,x=x,y=y,op=op,j=j:dict(x=x-1440,y=y-1080+10,sx=(.42+.72*op(t)+.25*ss(p+.1,p+.9,t))*(1-.03*j),sy=(.25+1.15*ss(p-.12,p+.1,t))*(1-.72*ss(p+.16,p+.7,t))*(1-.04*j))
        s.paper(f'splash{i}{j}h',1440,1080,1,-60,1,f,15);s.fade(0);O_=el(112*sz,21*sz,(30-4*j)*sz,i*2.1+j*.5,64);I_=el(100*sz,13*sz,0,0,64);s.paper(f'splash{i}{j}',1440,1080,2.4,28,1);s.inside(O_+[O_[0],I_[0]]+I_[1:][::-1]+[I_[0],O_[0]],of=f'splash{i}{j}h');s.fade(lambda t,p=p:.20*ss(p-.13,p-.02,t)*(1-ss(p+.22,p+.9,t)),.05)
    for j in range(20):
        a=RN.uniform(-2.7,-.45);v=RN.uniform(240,560);r=RN.uniform(2.5,6);t0=p+RN.uniform(-.05,.12);T_=2*v*-sin(a)/1500
        f=lambda t,a=a,v=v,t0=t0,x=x,y=y,T_=T_:(lambda q:dict(x=x-1440+v*cos(a)*.55*q,y=y-1080-20+v*sin(a)*q+750*q*q))(max(0,min(T_,t-t0)))
        s.paper(f'drop{i}{j}h',1440,1080,1,-60,1,f,15);s.fade(0);s.paper(f'drop{i}{j}',1440,1080,2.4,30,1);s.inside([(1440+r*cos(pi*k/4),1080+r*1.2*sin(pi*k/4)) for k in range(8)],of=f'drop{i}{j}h');s.fade(lambda t,t0=t0,T_=T_:.85 if t0<t<t0+T_ else 0,.04)
# a long nothing. Then a head
HP=[(2160,1213),(2174,1201),(2186,1196),(2200,1189),(2222,1180),(2240,1171),(2260,1167),(2270,1178),(2278,1196),(2273,1212),(2258,1232),(2240,1254),(2215,1266),(2198,1273),(2166,1272),(2152,1240)]
def head(nm,x,y,k,a,b,left):
    """the real head of the fourth turtle: the nose comes first, it looks, it turns a little, and it sinks"""
    O_=ORG('pond-turtle-4');piv=(2165,1240);up=lambda t:ss(a,a+1.8,t)*(1-ss(b,b+.9,t));m=-1 if left else 1
    dr=lambda t:m*4*(t-a)*.5+4*sin(t*.8)
    f=lambda t:dict(x=x-piv[0]+dr(t),y=y-piv[1]+16+(1-up(t))*135*k+2*sin(t*1.6),turn=m*(-24+7*ss(a+3,a+3.6,t)-11*ss(a+6,a+6.5,t)),sx=k*m,sy=k)
    g=lambda t:dict(x=x-piv[0]+dr(t),y=y-piv[1]-14-(1-up(t))*110*k,turn=m*(24-7*ss(a+3,a+3.6,t)+11*ss(a+6,a+6.5,t)),sx=k*m*(1+.05*sin(3*t)),sy=-k*.8)
    for q,(fn,z,o,cl) in enumerate(((g,11,.42,[(x-200,y+2),(x+200,y+2),(x+200,y+300),(x-200,y+300)]),(f,12,1,[(x-200,y-300),(x+200,y-300)]+[(x+200-20*i,y+1.6*sin(i)) for i in range(21)]))):
        rig(f'{nm}{q}h','pond-turtle-4',-60,piv,fn,12);s.fade(0)
        # the picture shows only the head: a copy of it that is cut by the water line has to be one outline, so the pose keeps the neck below it
        rig(f'{nm}{q}','pond-turtle-4',z,piv,fn,12);s.inside([(px-O_[0],py-O_[1]) for px,py in HP],of=f'{nm}{q}h');s.fade(lambda t,o=o:o*(1 if a+.25<t<b+.75 else 0)*(up(t) if o<1 else 1),.05)
    # the water in front of its neck
    for j,(o,c) in enumerate(((.5,0),(.7,8))):
        rig(f'{nm}w{j}','pond-log',13,(x,y+60));s.fade(lambda t,o=o:o if a-.5<t<b+2 else 0,.05);s.inside([(x-200+c,y+c*.5+2)]+[(x-200+c+i*(400-2*c)/16,y+c*.5+1.8*sin(i*1.4)) for i in range(17)]+[(x+200-c,y+190),(x-200+c,y+190)])
    for j,(dt,R_,li,o) in enumerate(((.2,150,3.2,.40),(1.0,190,3.8,.30),(2.6,170,4.2,.22),(5.2,170,4.2,.2),(b-a+.5,190,3.4,.36))):ring(nm+f'r{j}-',x+4,y+2,a+dt,R_,li,o,14)
head('head-a',1500,1640,1.42,37.0,47.5,True)
head('head-b',640,1520,1.16,43.2,52.0,False)
for j,(dt,R_,li,o) in enumerate(((0,230,4,.34),(1.0,200,4,.26),(3.3,260,4,.36),(4.0,200,4,.24),(6.5,280,4.4,.34),(10.0,240,5,.26))):ring(f'back{j}-',850,wl(850)+34,56.3+dt,R_,li,o)
# the water is not quite still: bands of it move a little to the side, each in its own time
for i in range(15):
    y0=-40+150*i;f=lambda t,i=i:dict(x=(3.2 if i<8 else 6+1.3*(i-7))*sin(2*pi*t/(3.1+.37*(i%5))+i*1.9)+2*noise(t,80+i,1.4));rig(f'band{i}h','pond-log',-60,(1440,y0+75),f,5);s.fade(0)
    rig(f'band{i}','pond-log',-48,(1440,y0+75),f,5);s.inside([(x,y0+16*sin(x/210+i)) for x in range(20,2870,95)]+[(x,y0+175+16*sin(x/190+i*2)) for x in range(2860,10,-95)],of=f'band{i}h');s.fade(.6 if i<8 else 1)
# what floats on the water drifts very slowly
for i,(x,y,a,b,v) in enumerate(((880,1605,300,75,1.5),(1560,1525,430,60,1.1),(1450,440,190,55,1.9),(2280,600,110,50,1.6),(2550,640,200,70,1.4),(1250,585,150,40,1.7),(330,1620,150,55,1.2),(2430,920,130,45,1.8),(1500,1800,300,80,1.3),(2300,1850,300,80,1.0))):
    f=lambda t,i=i,v=v:dict(x=v*(t-30)*.55+3*noise(t,40+i,3),y=2*noise(t,60+i,2.4));rig(f'float{i}h','pond-log',-60,(x,y),f,3);s.fade(0)
    for j,(o,c) in enumerate(((.4,1.25),(.5,1.05),(.6,.88))):rig(f'float{i}{j}','pond-log',-40,(x,y),f,3);s.fade(o);s.inside([(x+a*c*cos(2*pi*k/22),y+b*c*sin(2*pi*k/22)) for k in range(22)],of=f'float{i}h')
s.finish()

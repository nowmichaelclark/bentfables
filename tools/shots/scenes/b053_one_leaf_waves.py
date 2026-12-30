"""The script of scenes/quiet-one-leaf-waves.scene.json (B-053, B-054). It writes a draft, out/quiet-one-leaf-waves.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np
L=40;s=Quiet('one-leaf-waves',L);s.kind='../out/quiet';RN=random.Random(6)
s.cam=lambda t:(762,1362,5.6)
P0=lambda nm,z,f=None,rate=1,at=(1440,1080):s.photo(nm,'palmetto-woods',at,1,x=at[0],y=at[1],z=z,depth=1,f=f,rate=rate)
P0('background',-50)
def black(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(pts,of=of)
g=np.asarray(Image.open(R+'assets/bg-palmetto-woods/parts/bg.png').convert('L')).astype(float);c1=np.pad(g.cumsum(0).cumsum(1),((1,0),(1,0)));c2=np.pad((g*g).cumsum(0).cumsum(1),((1,0),(1,0)))
def under(P):
    # dark growth of the same photo, to lie where the finger was
    x0,y0=[int(min(p[i] for p in P)) for i in(0,1)];x1,y1=[int(max(p[i] for p in P)) for i in(0,1)];w,h=x1-x0,y1-y0;m=lambda c,X,Y:(c[Y+h,X+w]-c[Y,X+w]-c[Y+h,X]+c[Y,X])/(w*h);best=None
    for X in range(20,2860-w,12):
        for Y in range(700,2140-h,12):
            a=m(c1,X,Y);v=(max(0,m(c2,X,Y)-a*a))**.5;q=abs(a-52)+abs(v-19)
            if best is None or q<best[0]:best=(q,X-x0,Y-y0)
    return best[1:]
# the fingers: upper edge and lower edge, both from the tip to the fan (photo pixels)
F=dict(
f0=([(655,1496),(700,1477),(760,1463),(800,1454),(850,1440),(935,1433)],[(655,1498),(720,1481),(765,1473),(800,1469),(860,1465),(935,1454)]),
f1=([(583,1420),(640,1411),(700,1408),(760,1406),(850,1406),(930,1410)],[(584,1426),(640,1421),(700,1423),(760,1428),(850,1433),(930,1432)]),
f2=([(582,1344),(640,1346),(700,1349),(760,1360),(850,1372),(932,1386)],[(583,1348),(640,1353),(700,1375),(760,1388),(850,1404),(925,1408)]),
f3=([(598,1277),(650,1280),(700,1289),(760,1306),(850,1339),(936,1371)],[(600,1280),(640,1293),(700,1319),(760,1344),(850,1369),(928,1384)]),
f4=([(622,1217),(660,1220),(700,1231),(760,1256),(850,1296),(930,1334)],[(624,1220),(660,1233),(700,1254),(760,1291),(850,1333),(922,1358)]))
WIND=lambda t:gust(t,[(30.5,33,37,1)])*(1+.3*noise(t,8,.8))
# when a finger waves: (start, end, how far, how fast)
ON=dict(f0=[],f1=[],f2=[(2.6,15.2,.95,1.9),(24.2,29.4,.85,2.0)],f3=[(18.6,20.4,.35,1.8)],f4=[])
def swing(n,t,lag=0):
    v=0
    for a,b,k,q in ON[n]:
        if a<t<b+1.6:
            e=ss(a,a+1.4,t)*(1-ss(b-2.6,b+1.5,t))*(.30+.70*ss(-.55,.35,noise(t,ord(n[1]),1.5)))      # it comes in bursts, and dies away unevenly
            w=2*pi*q*(t-a)+.5*sin(.9*(t-a))-lag
            v+=k*e*(sin(w)+.16*sin(2*w+.7)+.18)
    v+=WIND(t)*(.16*sin(3.4*t+ord(n[1])*1.3-lag)-.10)
    return v
def finger(n,z):
    U,D=F[n];wide=[(x-3,y-3.5) for x,y in U[:4]]+[(U[4][0]-6,U[4][1]-1.5),(D[4][0]-6,D[4][1]+1.5)]+[(x-3,y+3.5) for x,y in D[:4][::-1]]
    dx,dy=under(wide);s.photo(n+'-under','palmetto-woods',(1440+dx,1080+dy),1,z=z,depth=1);s.inside(wide);act=lambda t:max([ss(a,a+.6,t)*(1-ss(b+.5,b+2.4,t)) for a,b,_,_ in ON[n]]+[ss(30.4,31.6,t)*(1-ss(35.8,37.6,t))])
    s.fade(act,.15);black(n+'-udim',z,wide,lambda t:.42*act(t));s.of_last(fade=(lambda t:.42*act(t),.15))
    C=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(U,D)]      # its middle line, tip first
    J=[C[4],C[3],C[2],C[1]];AMP=(5.2,6.4,8.4,11.0)              # the joints, from the fan to the tip, and the turn at each one
    def place(k):
        def f(t):
            a=0;x,y=J[0];px,py=J[0]
            for i in range(k+1):
                qx,qy=J[i];r=a*pi/180;x,y=x+(qx-px)*cos(r)-(qy-py)*sin(r),y+(qx-px)*sin(r)+(qy-py)*cos(r);px,py=qx,qy;a+=AMP[i]*swing(n,t,.5*i)
            return dict(x=x-J[k][0],y=y-J[k][1],turn=a,sy=1-.03*(k+1)*max(-.6,min(1,swing(n,t,.5*k+1.3))))
        return f
    for k in range(4):
        i1=4-k;i0=i1-1;O=[U[j] for j in range(i0,i1+1)]+[D[j] for j in range(i1,i0-1,-1)]
        jx,jy=J[k];ov=16           # a little longer on the side of the fan, so that no gap opens
        O=O[:i1-i0]+[(O[i1-i0][0]+ov,O[i1-i0][1]+(U[min(5,i1+1)][1]-U[i1][1])*16/(U[min(5,i1+1)][0]-U[i1][0])),(O[i1-i0+1][0]+ov,O[i1-i0+1][1]+(D[min(5,i1+1)][1]-D[i1][1])*16/(D[min(5,i1+1)][0]-D[i1][0]))]+O[i1-i0+2:]
        if k<3:                   # its end under the next piece is round, so that no corner shows
            tw=lambda p,q,d:(p[0]+(q[0]-p[0])*d/max(1,abs(q[0]-p[0])),p[1]+(q[1]-p[1])*d/max(1,abs(q[0]-p[0])))
            O=[C[i0],tw(O[0],O[1],9)]+O[1:-1]+[tw(O[-1],O[-2],9)]
        P0(f'{n}-{k}h',-60,place(k),20,J[k]);s.fade(0);P0(f'{n}-{k}',z+1+k,place(k),20,J[k]);s.inside(O,of=f'{n}-{k}h')
        if k:black(f'{n}-{k}t',z+6+k,O,lambda t,k=k:max(0,.10*k*swing(n,t,.5*k+1.2)),f'{n}-{k}h')
# the wind at the end: the growth round it moves
for i,(x,y,r,a) in enumerate(((740,1080,170,2.6),(1010,1090,150,2.4),(640,1470,95,2.2),(1190,1180,190,2.0),(700,1590,130,1.6),(1190,1560,130,2.6),(560,1250,90,2.4),(980,960,170,2.2),(1330,1400,170,2.4))):
    f=(lambda i,a:lambda t:dict(turn=.42*a*WIND(t)*(.5+.6*sin(2.3*t+i*1.7)),x=2*WIND(t)))(i,a)
    P0(f'bush{i}h',-60,f,8,(x,y+r));s.fade(0)
    for j in(0,1):P0(f'bush{i}-{j}',-49,f,8,(x,y+r));s.fade((.45,.92)[j]);s.inside([(x+r*(1-.22*j)*(1+.12*(k%2))*cos(2*pi*k/24),y+r*(1-.22*j)*(1+.12*(k%2))*sin(2*pi*k/24)) for k in range(24)],of=f'bush{i}h')
edge=[F['f4'][0],F['f4'][1]]
for j in range(6):
    G=[(300,1000+0*j)]+[(1500,1000)]+[(1500,1700)]+[(300,1700)];black(f'dim{j}',-46,G,.062)
for n in F:              # the fan itself stays light
    U,D=F[n];P0(f'light-{n}',-44);s.inside(U+[(1095,1424)]+D[::-1])
for i,n in enumerate(('f4','f3','f0','f1','f2')):finger(n,-30+11*i)
# light through the trees: it drifts over the plants very slowly
for tr,(x0,v,w,sl,o) in enumerate(((300,7.5,230,120,.066),(1040,8.5,190,150,.062))):
    for j in range(9):
        q=1.3-j*.13;P0(f'shade{tr}-{j}h',-60,(lambda v,tr:lambda t:dict(x=v*(t-20)+14*WIND(t)*sin(1.3*t+tr)+4*noise(t,30+tr,6)))(v,tr),2);s.fade(0)
        black(f'shade{tr}-{j}',40,[(x0-w*q/2+sl+22*sin(3*y/400+j*.2),600+y) if True else 0 for y in range(0,1300,100)]+[(x0+w*q/2+sl-(y/1300)*0+26*sin(4*y/400+1),600+y) for y in range(1200,-1,-100)],o,f'shade{tr}-{j}h')
# a spot of sun wanders over the fan
for j in range(9):
    q=1.35-j*.12;f=lambda t:dict(x=-78+1.2*t+7*noise(t,55,5),y=14-.3*t+5*noise(t,56,6),turn=4)
    s.paper(f'sun{j}h',1440,1080,1,-60,1,f,2);s.fade(0);s.paper(f'sun{j}',1440,1080,2.6,42,1);s.inside([(1440-600+190*q*cos(pi*k/14)*(1+.08*sin(k*2.1)),1080+285+34*q*sin(pi*k/14)*(1+.1*sin(k*1.3))) for k in range(28)],of=f'sun{j}h');s.fade(lambda t:.008*(.75+.25*noise(t,57,4)),1)
# one insect, far away in the dark: a small spot of light
bug=lambda t:(640+9*(t-12)+38*noise(t,50,1.1)+16*sin(1.7*t),1010+34*noise(t,51,1.3)+14*sin(2.3*t))
for j,(q,o) in enumerate(((2.6,.30),(1.5,.6))):
    f=lambda t:dict(x=bug(t)[0]-1440,y=bug(t)[1]-1080);s.paper(f'bug{j}h',1440,1080,1,-60,1,f,8);s.fade(0)
    s.paper(f'bug{j}',1440,1080,2.4,-20,1);s.inside([(1440+q*cos(pi*k/4),1080+q*sin(pi*k/4)) for k in range(8)],of=f'bug{j}h');s.fade(lambda t,o=o:o*(ss(11,13,t)*(1-ss(36,39,t))+ss(44,46,t))*(.75+.25*sin(t*3)),.25)
s.black('cloud',lambda t:.02+.03*noise(t,90,4),z=44)
s.finish()

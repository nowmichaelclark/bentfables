"""The script of scenes/quiet-two-clouds.scene.json (B-053, B-054). It writes a draft, out/quiet-two-clouds.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np
L=40;s=Quiet('two-clouds',L);s.kind='../out/quiet';RN=random.Random(3)
s.cam=lambda t:(mix(1125,1075,ss(2,38,t)),900,mix(1.31,1.36,ss(2,38,t)))
g=np.asarray(Image.open(R+'assets/bg-sky-cloud/parts/bg.png').convert('L')).astype(float)
W=lambda t:-9.5*t                       # the wind: the whole sky goes to the left
def rig(nm,which,z,at,f=None,rate=1,k=1,to=None):
    ox,oy=(0,0)
    if which!='bg-sky-cloud':
        p=json.load(open(f'{R}assets/{which}/{which}.rig.json'))['parts'][0];ox,oy=p['at'][0]-p['pin'][0],p['at'][1]-p['pin'][1]
    s.put(which,*(to or at),k,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate);s.pin(at[0]+ox,at[1]+oy);return ox,oy
rig('sky','bg-sky-cloud',-50,(1440,1080),lambda t:dict(x=W(t)))
el=lambda x,y,a,b,sd,n=30:[(x+a*(1+.09*sin(3*q+sd)+.07*sin(5*q+2*sd))*cos(q),y+b*(1+.10*sin(4*q+sd)+.07*sin(7*q+sd))*sin(q)) for q in [2*pi*i/n for i in range(n)]]
def lump(nm,which,z,c,f,g,k=1,to=None,n=5,o=.5,rate=2):
    """a soft piece of a cloud. g(t, j): how much of ring j is there; ring 0 is the outside"""
    x,y,a,b=c;ox,oy=rig(nm+'h',which,-60,(x,y),f,rate,k,to);s.fade(0)
    for j in range(n):
        rig(f'{nm}-{j}',which,z,(x,y),f,rate,k,to);q=1.12-.17*j;s.inside([(u+ox,v+oy) for u,v in el(x,y,a*q,b*q,len(nm)+x*.01+j*.35)],of=nm+'h');s.fade((lambda j:lambda t:o*g(t,j))(j),.5)
exec(open(S0+'dent.py').read().split('SH=(')[0])
def many(PP):
    o=[]
    for P in PP:o+=P+[P[0]]
    return o+[P[0] for P in PP[::-1]]
def region(M,x0,y0,Q,least=5):
    """the outline of all places where M is true, as one line"""
    PP=[]
    for c in comps(M,least):PP+=ringpts(c)
    return many([[(x0+(x+.5)*Q,y0+(y+.5)*Q) for x,y in P] for P in PP]) if PP else None
# the small cloud: its own shape, in the photo
Q=3;bx,by,bw,bh=250,520,640,520;C_=g[by:by+bh,bx:bx+bw];C_=C_[:bh//Q*Q,:bw//Q*Q].reshape(bh//Q,Q,bw//Q,Q).mean((1,3));near=soft(C_,2)
bgd=np.percentile(near,12);MK=near>bgd+13;lab=max(comps(MK),key=len)-2;MK=np.zeros_like(MK);MK[lab[:,0],lab[:,1]]=True
# clear sky lies under it: a piece of the same sky from above it, as light as the sky round it
hm=soft(MK.astype(float),7);DY=560;rim=(hm>.02)&(hm<.10)&(near<bgd+9);SRC=g[by-DY if by>=DY else 0:,bx:bx+bw]
yy,xx=np.nonzero(rim);t_=np.mean([C_[y,x] for y,x in zip(yy,xx)]);u_=np.mean([g[max(0,by+y*Q-DY),bx+x*Q] for y,x in zip(yy,xx)]);p_=max(0,(t_-u_)/(236-u_));print('sky',round(t_),round(u_),round(p_,3),'mask',MK.sum())
f=lambda t:dict(x=W(t),y=DY);LV=(.05,.09,.14,.20,.28,.38)
rig('clearh','bg-sky-cloud',-60,(565,230),f,1);s.fade(0)
for j,l in enumerate(LV):
    P=[(x,y-DY) for x,y in region(hm>l,bx,by,Q)];rig(f'clear{j}','bg-sky-cloud',-48,(565,230),f,1);s.inside(P,of='clearh');s.fade((.35,.4,.5,.6,.8,1)[j])
cu=pr=0
for j,l in enumerate(LV):
    cu=1-(1-cu)*(1-(.35,.4,.5,.6,.8,1)[j]);fd=1-(1-p_*cu)/(1-pr);pr=p_*cu
    P=[(x,y-DY) for x,y in region(hm>l,bx,by,Q)];s.paper(f'light{j}',1440,1080,2.8,-47,1);s.inside(P,of='clearh');s.fade(fd)
def layers(F,M,n):
    v=np.sort(F[M]);return [M&(F>=v[int(len(v)*k/n)]) if k else M for k in range(n)]
def depth(M):
    d=np.zeros(M.shape);m=M.copy()
    while m.any():d+=m;m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return d
nrm=lambda A,M:(A-A[M].min())/(A[M].max()-A[M].min()+1e-9)
# the first cloud thins out where it is thin, breaks, and the last bits go
def cover(T,k,n):
    """how much sheet k must add, so that all sheets up to k together cover T(k)"""
    def f(t):
        a=T(k,t);b=T(k-1,t) if k else 0;return 0 if b>=.999 else max(0,min(1,1-(1-a)/(1-b)))
    return f
def rings(M,least):
    out=[]
    for c in comps(M,least):
        c=c-2;y0,x0=c.min(0)-1;h,w=c.max(0)-c.min(0)+3;g_=np.zeros((h,w),bool);g_[c[:,0]-y0,c[:,1]-x0]=True;full=g_.copy();hs_=[]
        for b in comps(~g_,1):
            b=b-2
            if (b.min(0)>0).all() and b[:,0].max()<h-1 and b[:,1].max()<w-1:
                full[b[:,0],b[:,1]]=True
                if len(b)>9:hs_.append(b)
        p=np.argwhere(full)+[y0,x0];out+=ringpts(p+2)
        for b in hs_:out+=[q[::-1] for q in ringpts(b+[y0,x0]+2)]
    return out
line=lambda M,x0,y0,Q,least=5:(lambda PP:many([[(x0+(x+.5)*Q,y0+(y+.5)*Q) for x,y in P] for P in PP]) if PP else None)(rings(M,least))
F=.72*nrm(soft(depth(MK),3),MK)+.22*nrm(soft(near,3),MK)+.42*nrm(soft(nz((MK.shape[0]*2,MK.shape[1]),40,11)[::2],4),MK);N1=22;SO=.75
p1=lambda t:(1+SO)*ss(1.5,25,t);T1=lambda k,t:max(0,min(1,(k/(N1-1)+SO-p1(t))/SO))
move1=lambda t:(lambda u:dict(x=W(t)-14*u,y=8*u+2*noise(t,1,4),sx=1+.16*u,sy=1-.04*u+.012*noise(t,2,3),turn=-2.5*u))(ss(2,26,t))
rig('oldh','bg-sky-cloud',-60,(560,780),move1,3);s.fade(0)
for k,M in enumerate(layers(F,MK,N1)):
    P=line(M,bx,by,Q)
    if P:rig(f'old{k}','bg-sky-cloud',-46,(560,780),move1,3);s.inside(P,of='oldh');s.fade(cover(T1,k,N1),.4)
# the second cloud: it is born in the clear sky, from nothing
cb=Image.open(R+'assets/photo-cloud-big/parts/body.png').convert('RGBA');a_=np.asarray(cb).astype(float);Q=8;h_,w_=a_.shape[0]//Q,a_.shape[1]//Q;bl=lambda A:A[:h_*Q,:w_*Q].reshape(h_,Q,w_,Q).mean((1,3))
al=bl(a_[...,3])/255;br=bl(a_[...,0]);bn=soft(br*al,1.6);xx2=np.arange(w_)[None,:]*np.ones((h_,1));bn=bn*np.clip((w_-6-26*nz((h_,w_),13,6)-.010*(np.arange(h_)[:,None]-42)**2*1.0-xx2)/22,0,1);yy2=np.arange(h_)[:,None]*np.ones((1,w_));bn=bn*np.clip(1-((xx2>w_*.80)*(yy2-h_*.50))/9,0,1);M2=(bn>98)&(al>.9);lab=max(comps(M2),key=len)-2;M2=np.zeros_like(M2);M2[lab[:,0],lab[:,1]]=True
F=.66*nrm(soft(depth(M2),2.5),M2)+.24*nrm(soft(bn,2),M2)+.42*nrm(soft(nz(M2.shape,26,3),3),M2);N2=22
p2=lambda t:(1+SO)*(1-ss(6,31,t));edge2=lambda k:min(1,.18+.82*(k/4)**.8) if k<4 else 1
T2=lambda k,t:.98*edge2(k)*max(0,min(1,(k/(N2-1)+SO-p2(t))/SO))
KB=.45;AT=(800,470);TO=(905,360)
move2=lambda t:(lambda u,v:dict(x=W(t)+3*noise(t,41,6),y=34*(1-u)-12*v,turn=6*(1-u)+1.2*noise(t,42,7),sx=mix(.62,1,u)*(1+.08*v),sy=mix(.50,1,u)*(1+.10*v)))(ss(7,30,t),ss(22,L,t))
ox,oy=rig('newh','photo-cloud-big',-60,AT,move2,2,KB,TO);s.fade(0)
for k,M in enumerate(layers(F,M2,N2)):
    P=line(M,0,0,Q)
    if P:rig(f'new{k}','photo-cloud-big',-44,AT,move2,3,KB,TO);s.inside([(x+ox,y+oy) for x,y in P],of='newh');s.fade(cover(T2,k,N2),.4)
# the other clouds are alive too: pieces of them swell and give way to the next
for i,c in enumerate(((1130,575,170,95),(1400,560,150,90),(1760,505,150,75),(1290,850,190,85),(1800,720,190,110),(2110,660,170,100),(1560,860,180,90),(1700,1090,190,80),(1050,1040,180,75),(930,1240,190,70),(1250,1210,190,70),(1990,1050,190,75),(2350,1050,190,80),(560,1240,130,55))):
    for h in(0,1):
        P=9+i%3;ph=(i*.37+h*.5)%1;u=lambda t,P=P,ph=ph:(t/P+ph)%1
        f=lambda t,u=u,i=i:dict(x=W(t),y=5-14*u(t),sx=.975+.065*u(t),sy=.965+.10*u(t),turn=(-.8 if i%2 else .8)*(u(t)-.5)*2)
        lump(f'live{i}{"ab"[h]}','bg-sky-cloud',-47,c,f,lambda t,j,u=u:max(0,1-abs(2*u(t)-1))**.8,n=4,o=.40,rate=2)
# the land stands still. Its edge is found in the photo
HL=[(0,1400),(240,1402),(480,1405),(600,1425),(800,1425),(960,1420),(1100,1395),(1190,1378),(1230,1390),(1300,1398),(1500,1420),(1700,1445),(1830,1465),(1920,1460),(2050,1452),(2250,1480),(2340,1520),(2480,1545),(2700,1540),(2880,1545)]
def hl(x):
    for (a,b),(c,d) in zip(HL,HL[1:]):
        if x<=c:return b+(d-b)*(x-a)/(c-a)
E=[]
for x in range(2,2878,5):
    h=int(hl(x));col=g[:,x-1:x+2].mean(1);y1=h
    for y in range(h-48,h+30):
        if col[y:y+4].mean()<col[y-12:y-4].mean()-30 and col[y]<135:y1=y;break
    E.append((x,y1))
E=[(x,min(E[max(0,i-1):i+2],key=lambda p:p[1])[1]+1) for i,(x,_) in enumerate(E)]
rig('land','bg-sky-cloud',-20,(1440,1080));s.inside([(0,2160)]+[(0,E[0][1])]+E+[(2880,E[-1][1]),(2880,2160)])
# shade of clouds goes over the land with the wind
for j in range(4):
    s.paper(f'sunland{j}',1440,1080,2.8,-19,1);s.inside([(x,y+14+26*j) for x,y in E[::3]]+[(2880,2160),(0,2160)]);s.fade(.045)
for i,(x,y,a,b,o) in enumerate(((620,1560,330,230,.17),(1750,1570,400,240,.17),(2900,1560,350,230,.17),(4050,1570,420,240,.17))):
    for j in range(6):
        q=1.25-.17*j;f=lambda t,i=i:dict(x=-62*t+6*noise(t,80+i,6),sx=1+.10*noise(t,85+i,7));s.paper(f'shade{i}{j}h',1440,1080,1,-60,1,f,1);s.fade(0)
        s.black(f'shade{i}{j}',o,z=-18);m=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,m[3],lambda t:dict(sx=80,sy=20),{},False,1,1);P=[(u,max(v,1385+12*j)) for u,v in el(x,y,a*q,b*q,i+j*.2)];s.inside(P,of=f'shade{i}{j}h')
# the low sky lies over the shade
rig('lowsky','bg-sky-cloud',-17,(1440,1080),lambda t:dict(x=W(t)));s.inside([(0,1368)]+[(x,y-1) for x,y in E]+[(2880,1368)])
s.finish()

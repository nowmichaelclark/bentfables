"""The script of scenes/quiet-doe-looks.scene.json (B-053, B-054). It writes a draft, out/quiet-doe-looks.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=84;s=Quiet('doe-looks',L);s.kind='../out/quiet';RN=random.Random(2);GO=61.0
s.cam=lambda t:(mix(1510,1460,ss(6,54,t)),mix(925,905,ss(6,54,t)),mix(1.56,1.70,ss(6,54,t)))
def fig(nm,which,z,at,f=None,rate=10,k=1,to=None,parts={},flip=False):
    """a layer of this photo: `at` is a point of the photo, it turns there"""
    s.put(which,*(to or at),k,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate,parts=parts,flip=flip);s.pin(*at)
def black(nm,z,pts,g,of=None,step=.5):
    s.black(nm,0,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(pts,of=of);s.fade(g,step)
W='doe-woods';el=lambda x,y,a,b,sd=0,n=36:[(x+a*(1+.07*sin(3*q+sd)+.05*sin(5*q+2*sd))*cos(q),y+b*(1+.08*sin(4*q+sd)+.05*sin(7*q+sd))*sin(q)) for q in [2*pi*i/n for i in range(n)]]
fig('background',W,-50,(1440,1080))
# the boughs of the fir move a little
AIR=[(4,7,12,.7),(27,31,37,.8),(50,53,58,.5),(66,69,75,.8)]
kick=lambda t:0 if t<GO+.2 else 2.718**(-(t-GO-.2)*.55)*sin(2*pi*.75*(t-GO-.2))
for i,(x,y,a,b,px,py,am) in enumerate(((790,470,230,130,980,520,1),(880,720,190,110,1000,700,1.2),(700,930,190,130,860,900,.9),(1210,690,190,70,1050,680,1.5),(1130,400,150,120,1010,430,1),(2560,560,160,170,2760,520,1.1))):
    f=lambda t,i=i,am=am:dict(turn=am*(.55*noise(t,i,2.4)+1.5*gust(t-.3*i,AIR)*(.5+.5*sin(1.7*t+i))+(2.2*kick(t) if i in(3,4) else 0)))
    fig(f'bough{i}h',W,-60,(px,py),f,6);s.fade(0)
    for j in range(4):fig(f'bough{i}{j}',W,-48,(px,py),f,6);s.inside(el(x,y,a*(1.1-.17*j),b*(1.1-.17*j),i+j*.2),of=f'bough{i}h');s.fade((.3,.45,.65,.9)[j])
for j in range(4):black(f'trunk{j}',-30,el(1015,560,(150-27*j),(150-27*j),j*.3),.125)
# ---- the doe. She breathes; her head and ears live
br=lambda t:sin(2*pi*t/3.7)+.25*sin(2*pi*t/9.1)
crouch=lambda t:ss(GO-.20,GO-.05,t)
FOOT=(1680,1760);sy=lambda t:1+.0022*br(t)-.016*crouch(t)
on=lambda a,b:(lambda t:1 if a<=t<b else 0)
fig('body','doe-body',0,FOOT,lambda t:dict(sy=sy(t),x=.0+6*crouch(t)),12,parts={'tail':dict(rate=20,f=lambda t:dict(turn=sum(k*sin(pi*max(0,min(1,(t-a)/.5)))*(1 if (int((t-a)/.25)%2==0) else -.5) for a,k in((9.3,3.5),(9.9,-2.5),(26.4,4),(27,-3),(43.6,3.5),(54.8,3)))+(-3*ss(GO-1.3,GO-.7,t))))})
s.fade(on(-1,GO),.03)
# the side goes out and in, and once the skin twitches
tw=lambda t:sum(sin(2*pi*11*(t-a))*(1-(t-a)/.45) for a in(24.2,37.7,38.3) if a<t<a+.45)
for j in range(5):
    q=1.1-.16*j;f=lambda t:dict(sx=1+.010*br(t),sy=(1+.013*br(t))*sy(t),x=1.6*tw(t));fig(f'side{j}h','doe-body',-60,(1640,1010),f,15);s.fade(0);fig(f'side{j}','doe-body',1,(1640,1010),f,15);s.inside(el(1640,1000,230*q,125*q,.4*j),of=f'side{j}h');s.fade(lambda t,j=j:(.25,.3,.35,.4,.5)[j]*on(-1,GO)(t),.03)
NECK=(1190,930)
EYES=((1012,714),(1130,711.5))
# which head, from when, and to which side the next one is
PLAN=[('away',-1),('side',13.4),('away',16.6),('side',20.2),('look',21.9),('side',44.6),('away',47.1),('side',50.2),('look',52.0),('end',GO)]
SW=.11
def headpose(i,t):
    """a head comes with a swing and settles; it leaves with a start"""
    n,a=PLAN[i];b=PLAN[i+1][1];q=t-a;e=2.718**(-max(0,q)*7) if a>0 else 0;o=ss(b-SW,b,t) if i+2<len(PLAN) else 0
    dirn={'away':1,'side':-1,'look':.4}
    prev=dirn[PLAN[i-1][0]] if i else 0;nxt=dirn.get(PLAN[i+1][0],0);me=dirn[n]
    dx=26*(prev-me)*e*(1 if a>0 else 0)+22*(nxt-me)*o
    slow=dict(away=(1.1*noise(t,21,1.9),0),side=(1.2*noise(t,22,1.7),0),look=(.55*noise(t,23,2.6),0))[n][0]
    return dict(x=dx+6*crouch(t),y=-(FOOT[1]-NECK[1])*(sy(t)-1)-5*sin(pi*min(1,max(0,q/.35)))*(a>0),turn=slow+(1.6*(prev-me)*e if a>0 else 0)+1.4*(nxt-me)*o-3*crouch(t),sx=1-.07*e*(a>0)-.09*o)
EAR=dict(ear_right=[(3.2,4.4,-9),(6.1,8.0,7),(17.4,18.8,-10),(25.2,27.6,-11),(31.0,32.1,8),(35.2,39.4,-13),(41.5,42.6,7),(47.9,49.3,9),(54.2,56.8,-12),(58.6,60.4,9)],ear_left=[(4.9,6.6,4),(17.9,19.4,-4),(28.4,30.2,-4.5),(33.6,34.4,4),(36.6,40.2,-5),(48.4,49.6,4),(55.4,57.6,-4.5),(59.2,60.6,4)])
def ear(n):
    def f(t):
        v=sum(k*ss(a,a+.16,t)*(1-ss(b,b+.28,t)) for a,b,k in EAR[n]);fl=sum(sin(2*pi*8*(t-a))*(1-(t-a)/.4)*3 for a in(33.0,56.0) if a<t<a+.4) if n=='ear_right' else 0
        return dict(turn=v+fl,scale=(1-.012*abs(v),1))
    return dict(rate=20,f=f)
for i,(n,a) in enumerate(PLAN[:-1]):
    b=PLAN[i+1][1];fig(f'head{i}-{n}',f'doe-head-{n}',3,NECK,lambda t,i=i:headpose(i,max(PLAN[i][1],min(PLAN[i+1][1],t))),20,parts={} if n=='side' else {k:ear(k) for k in EAR})
    s.fade(lambda t,a=a,b=b,i=i:ss(a-.05,a+.01,t)*(1-ss(b,b+.06,t)) if i<len(PLAN)-2 else ss(a-.05,a+.01,t)*(t<b),.03)
    if n=='look':
        # the nose works, and she blinks
        f=lambda t,i=i:(lambda p:dict(p,x=p['x'],sx=1+.028*sin(2*pi*1.9*t)*max(0,noise(t,31,1.3)+.35),sy=1+.045*sin(2*pi*1.9*t+.5)*max(0,noise(t,31,1.3)+.35)))(headpose(i,max(PLAN[i][1],min(PLAN[i+1][1],t))))
        for j in range(3):fig(f'nose{i}{j}h','doe-head-look',-60,(1077,802),f,15);s.fade(0);fig(f'nose{i}{j}','doe-head-look',4,(1077,802),f,15);s.inside(el(1077,802,50-11*j,34-8*j),of=f'nose{i}{j}h');s.fade(lambda t,a=a,b=b,j=j:(.4,.5,.7)[j]*(a+.3<t<b-SW-.02),.04)
        BL=[(28.0,.12),(33.9,.10),(34.25,.12),(41.0,.16),(55.1,.12),(58.0,.11)]
        fig(f'lids{i}','doe-lids',5,NECK,lambda t,i=i:headpose(i,max(PLAN[i][1],min(PLAN[i+1][1],t))),20);s.fade(lambda t,a=a,b=b:max([0]+[1 if u<=t<u+d+.03 else 0 for u,d in BL if a<u<b]),.03)
# ---- she goes: one jump, the white tail, behind the birch, and once more far away
fig('leaps','doe-leaps',2,(1857,1100),lambda t:(lambda u:dict(x=-120+130*u,y=90-150*u,sx=1.08-.10*u,sy=1.06-.08*u))(max(0,min(1,(t-GO)/.22))),30);s.fade(lambda t:1 if GO<=t<GO+.20 else .5 if GO+.20<=t<GO+.235 else 0,.033)
fig('gone','doe-gone',2,(1730,1000),lambda t:(lambda u:dict(x=95-470*u*u,y=-50*sin(pi*u)+10,sx=1.05-.2*u,sy=1.05-.2*u))(max(0,min(1,(t-GO-.20)/.42))),30);s.inside([(1546,-200),(1552,700),(1566,1500),(3200,1500),(3200,-200)]);s.fade(lambda t:1 if GO+.20<=t<GO+.62 else 0,.033)
fig('far','doe-gone',-10,(1730,1000),lambda t:(lambda u:dict(x=1420-1730-360*u,y=850-1000-46*abs(sin(2*pi*u)),turn=-8+14*u))(max(0,min(1,(t-GO-.95)/.75))),30,k=.40);s.inside([(1072,300),(1426,300),(1430,1300),(1072,1300)]);s.fade(lambda t:.72*ss(GO+.95,GO+1.0,t)*(1-ss(GO+1.55,GO+1.7,t)),.033)
# dead leaves fly up where she was
LF=json.load(open(S0+'leaves.json'))
for i,(n,c) in enumerate((('J',(1375,955)),('M',(1650,1010)),('T',(1855,995)),('F',(1550,1085)),('J',(1375,955)),('T',(1855,995)))):
    x,vx,vy,k,w=RN.uniform(1500,1980),RN.uniform(-240,300),RN.uniform(-620,-330),RN.uniform(.26,.42),RN.uniform(-420,420);T_=-2*vy/1150;f=lambda t,x=x,vx=vx,vy=vy,w=w,T_=T_,k=k:(lambda q:dict(x=x-c[0]+vx*q,y=1560-c[1]+vy*q+575*q*q,turn=w*q,sx=k*(.4+.6*abs(sin(7*q+i))),sy=k))(max(0,min(T_,t-GO)))
    f=(lambda x,vx,vy,w,T_,k,c,i:lambda t:(lambda q:dict(x=x-c[0]+vx*q,y=1560-c[1]+vy*q+575*q*q,turn=w*q,sx=k*(.4+.6*abs(sin(7*q+i))),sy=k))(max(0,min(T_,t-GO))))(x,vx,vy,w,T_,k,c,i)
    s.photo(f'fly{i}h','leaves-ground',c,1,x=c[0],y=c[1],z=-60,depth=1,f=f,rate=20);s.fade(0);s.photo(f'fly{i}','leaves-ground',c,1,x=c[0],y=c[1],z=6,depth=1,f=f,rate=20);s.inside(LF[n],of=f'fly{i}h');s.fade(lambda t:.8*(t>GO)*(1-ss(GO+1.0,GO+2.2,t)),.05)
# one leaf comes down in the empty wood
f=lambda t:(lambda q:dict(x=1290-1375+140*sin(1.35*q*6)+90*q,y=mix(180,1480,q)-955,turn=40*sin(1.35*q*6+1)+200*q,sx=.36*(.35+.65*abs(cos(1.35*q*6))),sy=.36))(max(0,min(1,(t-71.5)/7.5)))
s.photo('leafh','leaves-ground',(1375,955),1,x=1375,y=955,z=-60,depth=1,f=f,rate=12);s.fade(0);s.photo('leaf','leaves-ground',(1375,955),1,x=1375,y=955,z=6,depth=1,f=f,rate=12);s.inside(LF['J'],of='leafh');s.fade(lambda t:.85*(t>71.5),.1)
# a hemlock twig close to us: she brushes it when she goes, and it swings for a long time
hs=lambda t:0 if t<GO+.05 else 17*2.718**(-(t-GO-.05)*.30)*sin(2*pi*.82*(t-GO-.05))+4*2.718**(-(t-GO-.05)*.8)*sin(2*pi*2.3*(t-GO))
s.put('hemlock-twig',2570,440,.50,whole=True,pivot=None,z=20,depth=1.08,name='twig',flip=True,rate=15,f=lambda t:dict(turn=8+hs(t)+.8*noise(t,71,2.1)+1.3*gust(t,AIR)*sin(1.9*t)),parts={'twig':dict(rate=12,f=lambda t:dict(turn=.16*hs(t-.12)+.5*noise(t,72,1.4)))});s.pin(20,770)
# ---- the sun on her: thin white sheets, only where the photo is light already, so that the dark stays dark
from PIL import Image
import numpy as np
exec(open(S0+'dent.py').read().split('SH=(')[0])
def many(PP):
    o=[]
    for P in PP:o+=P+[P[0]]
    return o+[P[0] for P in PP[::-1]]
def rings(M,least):
    """outlines of all pieces, and of their holes the other way round: nothing is cut, so no straight edge"""
    out=[]
    for c in comps(M,least):
        c=c-2;y0,x0=c.min(0)-1;h,w=c.max(0)-c.min(0)+3;g_=np.zeros((h,w),bool);g_[c[:,0]-y0,c[:,1]-x0]=True;full=g_.copy();hs_=[]
        for b in comps(~g_,1):
            b=b-2
            if (b.min(0)>0).all() and b[:,0].max()<h-1 and b[:,1].max()<w-1:
                full[b[:,0],b[:,1]]=True
                if len(b)>9:hs_.append(b)
        p=np.argwhere(full)+[y0,x0];o=[[(x,y) for x,y in q] for q in ringpts(p+2)]
        for b in hs_:o+=[q[::-1] for q in ringpts(b+[y0,x0]+2)]
        out+=o
    return out
def lit(nm,rig_,part,Q,sig,levels,z,g,f,at,rate,box=None,step=.5):
    p=[q for q in json.load(open(f'{R}assets/{rig_}/{rig_}.rig.json'))['parts'] if q['name']==part][0];im=np.asarray(Image.open(f"{R}assets/{rig_}/{p['file']}").convert('RGBA')).astype(float);ox,oy=p['at'][0]-p['pin'][0],p['at'][1]-p['pin'][1]
    if box:im=im[box[1]:box[3],box[0]:box[2]];ox,oy=ox+box[0],oy+box[1]
    h,w=im.shape[0]//Q,im.shape[1]//Q;bl=lambda A:A[:h*Q,:w*Q].reshape(h,Q,w,Q).mean((1,3));al=bl(im[...,3])/255;lu=soft(bl(im[...,0]*im[...,3]/255),sig)/np.maximum(.05,soft(al,sig))
    fig(nm+'h',rig_,-60,at,f,rate);s.fade(0)
    for j,(th,o) in enumerate(levels):
        PP=rings((lu>th)&(al>.93),14)
        if not PP:continue
        P=many([[(ox+(x+.5)*Q,oy+(y+.5)*Q) for x,y in q] for q in PP]);print(nm,th,len(P));s.paper(f'{nm}{j}',1440,1080,2.8,z,1);s.inside(P,of=nm+'h');s.fade(lambda t,o=o:o*g(t),step)
SUN=lambda t:ss(11,21,t)
her=lambda t:SUN(t)*(t<GO)
lit('sunbody','doe-body','body',6,2.2,((62,.085),(84,.10),(102,.10),(120,.10)),2,her,lambda t:dict(sy=sy(t),x=6*crouch(t)),FOOT,12,step=.03)
lit('sunwood',W,'body',9,1.3,((46,.045),(70,.055),(96,.075),(124,.11)),-40,lambda t:SUN(t)*(1-ss(GO+1,GO+8,t)),None,(1440,1080),1,box=(560,300,2520,1720))
for i,(n,a) in enumerate(PLAN[:-1]):
    b=PLAN[i+1][1];hp=lambda t,i=i:headpose(i,max(PLAN[i][1],min(PLAN[i+1][1],t)));on_=lambda t,a=a,b=b:SUN(t)*(1 if a-.01<=t<b+.01 and t<GO else 0)
    lit(f'sunhead{i}',f'doe-head-{n}','head',5,1.5,((70,.085),(92,.10),(112,.10),(132,.10)),6,on_,hp,NECK,20,step=.03)
    if n=='look':
        for e_,(ex,ey) in enumerate(EYES):
            s.paper(f'spark{i}{e_}',1440,1080,2.8,4,1);s.inside([(ex+3.4*cos(pi*k/4),ey+3.0*sin(pi*k/4)) for k in range(8)],of=f'sunhead{i}h');s.fade(lambda t,o=on_:.85*o(t),.03)
        s.paper(f'sunlids{i}',1440,1080,2.8,5,1);s.inside(el(1067,717,78,15),of=f'sunhead{i}h');s.fade(lambda t,o=on_,a=a,b=b:.22*o(t)*max([0]+[1 if u<=t<u+d+.03 else 0 for u,d in BL if a<u<b]),.03)
# ---- light. The wood lies in the shade. A patch of sun comes to her, stays, and goes
s.black('shade',lambda t:.02+.02*noise(t,90,6),z=30)
PX=lambda t:-1150*(1-ss(6,21,t))-26*sin(t/5)+950*ss(66,82,t)
N=11
for j in range(N):
    q=.60+.10*j;f=lambda t,j=j:dict(x=PX(t)+9*noise(t,100+j,2.2),y=12*sin(t/7)+8*noise(t,120+j,2.6),sx=1+.05*noise(t,140,4),sy=1+.05*noise(t,141,5))
    s.paper(f'patch{j}h',1440,1080,1,-60,1,f,3);s.fade(0);I_=el(1400,860,560*q,520*q,.5+j*.12,44);O_=[(-650,0),(-650,1900),(3700,1900),(3700,0)]
    black(f'patch{j}',31,O_+[O_[0],I_[0]]+I_[1:][::-1]+[I_[0],O_[0]] if False else O_+[O_[0]]+I_+[I_[0],O_[0]],.055,of=f'patch{j}h')
# the shade of leaves plays over her
for i,(x,y,k,a) in enumerate(((1500,760,.95,.05),(1950,1050,.8,.045),(1050,1000,.7,.04))):
    s.put('leaf-shade',x,y,k,whole=True,pivot=None,z=29,depth=1,name=f'dapple{i}',rate=3,f=lambda t,i=i:dict(x=34*noise(t,150+i,2.7)+40*gust(t,AIR)*sin(1.2*t+i),y=20*noise(t,160+i,3.1),turn=7*noise(t,170+i,3.6)));s.pin(1100,872);s.fade(a)
s.finish()

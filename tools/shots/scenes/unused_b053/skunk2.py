import os,sys;from pathlib import Path;R0=Path(__file__).resolve().parents[4];S0=str(R0/'tools/shots/scenes/parts_b053')+'/';sys.path[:0]=[str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import json,sys,subprocess
from math import sin,cos,pi
import numpy as np
from PIL import Image
pass
from quiet import noise,ss,few,mix
RP=str(R0)+'/';F=RP+'out/quiet-skunk-oaks.scene.json';S0=S0
d=json.loads(subprocess.run(['git','show','origin/main:scenes/quiet-skunk-oaks.scene.json'],capture_output=True,text=True,cwd=RP).stdout);C=d['cast'];K=d['keys'];L=d['length']
exec(open(S0+'dent.py').read().split('SH=(')[0])
PAPER=('../assets/bg-old-paper/bg-quiet.rig.json',[2.8,2.8],[1440,1080]);BLACK=('../assets/photo-pine-edge/photo-pine-edge.rig.json',[80,20],[156,988])
def add(n,kind,z,depth=1,pts=None,of=None,on=None,g=1,step=.5,at=(1440,1080),scale=None):
    m=dict(name=n,rig=kind[0],at=list(at),scale=scale or kind[1],z=z,pin=kind[2])
    if on:m['on']=on
    elif depth!=1:m['depth']=depth
    if pts:m['inside']=dict(**({'of':of} if of else {}),points=[[round(float(x),1),round(float(y),1)] for x,y in pts])
    C.append(m);f=g if callable(g) else (lambda t:g)
    for t,v in few(f,step,L):K.append(dict(t=t,who=n,fade=v,ease='linear' if t else 'step'))
SUN=lambda t:ss(9,25,t)
# ---- the wood behind: dark at the sides, open in the middle, and the sun comes down through it
for j in range(12):
    q=.50+.10*j;I=[(1180+640*q*cos(2*pi*k/40)*(1+.07*sin(3*2*pi*k/40+.09*j)),930+560*q*sin(2*pi*k/40)*(1+.07*sin(5*2*pi*k/40+.13*j))) for k in range(41)];O=[(-700,-600),(-700,2200),(3600,2200),(3600,-600),(-700,-600)]
    add(f'wood{j}',BLACK,-28,.5,O+I+[O[0]],g=.075)
add('woodall',BLACK,-29,.5,[(-700,-600),(3600,-600),(3600,2200),(-700,2200)],g=lambda t:.42-.17*SUN(t))
def beam(n,x,w,z,depth,a,ph,down=2000,N=9,lean=.34):
    for j in range(N):
        f=1-j/N;end=800+(down-800)*(.4+.6*f);Y=[-700+(end+700)*i/9 for i in range(10)];c=x+.02*w*sin(3*j+ph)
        side=lambda e:[(c-lean*(y+700)+e*w*f/2*(1+.5*(y+700)/2900)*(1-.25*(i/9)**4),y) for i,y in enumerate(Y)]
        add(f'{n}{j}',PAPER,z,depth,side(-1)+side(1)[::-1],g=lambda t:a/N*ss(9+ph,23+ph,t)*(.84+.16*sin(2*pi*t/7.3+ph+j*.2)))
beam('sun-a',1880,520,-24,.62,.50,0);beam('sun-b',2350,340,-24,.62,.30,1.5);beam('sun-c',1430,260,-24,.62,.24,2.4);beam('sun-front',1980,420,9,1,.13,.8)
add('shade',BLACK,40,0,[(-2500,-2500),(5500,-2500),(5500,4500),(-2500,4500)],g=lambda t:.40*(1-SUN(t))+.03+.02*noise(t,5,5))
# ---- the skunk: light on its fur, an eye that one finds, lids, and no tooth
def host(part):
    n='h-'+part;add(n,PAPER,20,on='skunk/'+part,g=0,at=(0,0),scale=[1,1]);C[-1]['pin']=[1000,1000];return n
def sheet(n,part,kind,pts,g,z=21,step=.5):add(n,kind,z,pts=[(1000+x,1000+y) for x,y in pts],of='h-'+part,on='skunk/'+part,g=g,step=step,at=(0,0),scale=[30,14.5] if kind is BLACK else [2.8,2.8])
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
for part,Q,lev in(('body',14,((26,.035),(36,.045),(52,.05))),('head',8,((19,.04),(26,.05),(36,.05)))):
    host(part);im=np.asarray(Image.open(RP+f'assets/skunk/parts/{part}.png').convert('RGBA')).astype(float);h,w=im.shape[0]//Q,im.shape[1]//Q;bl=lambda A:A[:h*Q,:w*Q].reshape(h,Q,w,Q).mean((1,3));al=bl(im[...,3])/255;lu=soft(bl(im[...,0]*im[...,3]/255),3)/np.maximum(.05,soft(al,3))
    print(part,im.shape,[round(np.percentile(lu[al>.95],p)) for p in(10,30,50,70,90)])
    # the upper side takes the sun
    top=np.array([np.nonzero(al[:,x]>.9)[0].min() if (al[:,x]>.9).any() else 0 for x in range(w)]);dist=np.arange(h)[:,None]-top[None,:]
    for j,(th,o) in enumerate(lev):
        PP=rings((lu>th)&(al>.93)&(dist<h*(.60-.10*j)+7*np.sin(np.arange(w)/9)[None,:]),40)
        if PP:sheet(f'fur-{part}{j}',part,PAPER,many([[((x+.5)*Q,(y+.5)*Q) for x,y in P] for P in PP]),lambda t,o=o:o*SUN(t))
el=lambda x,y,a,b,n=16,r=0:[(x+a*cos(2*pi*k/n)*cos(r)-b*sin(2*pi*k/n)*sin(r),y+a*cos(2*pi*k/n)*sin(r)+b*sin(2*pi*k/n)*cos(r)) for k in range(n)]
sheet('no-tooth','head',BLACK,el(188,512,19,20),.88)
BL=[(4.2,.12),(7.9,.10),(13.4,.12),(18.0,.7),(23.6,.12),(28.8,.10),(29.2,.12),(36.2,.12),(41.5,.9),(47.0,.12),(51.3,.12)]
SL=[(0,0),(53.4,0),(54.4,.45),(55.0,.3),(56.2,1),(L+1,1)]          # at the end it closes its eyes, and they stay shut
def shut(t):
    v=0
    for a,h in BL:
        e=.45 if h>.4 else .09;v=max(v,ss(a,a+e,t)*(1-ss(a+e+h,a+e+h+(.6 if h>.4 else .14),t)))
    for (a,p),(b,q) in zip(SL,SL[1:]):
        if a<=t<=b:v=max(v,mix(p,q,ss(a,b,t)))
    return v
EX,EY=418,303
arc=lambda y0,b,a0,a1,wd,n=12:[(EX+34*cos(a0+(a1-a0)*i/n),y0+b*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]+[(EX+34*cos(a1-(a1-a0)*i/n),y0+(b+wd*sin(pi*i/n)+.6)*sin(a1-(a1-a0)*i/n)) for i in range(n+1)]
lite=lambda t:.55+.45*SUN(t)
for j in range(3):sheet(f'rim{j}','head',PAPER,el(EX,EY,47-4*j,41-4*j),lambda t:.075*lite(t),21)
sheet('ball','head',BLACK,el(EX,EY,32,29,20),.90,22)
sheet('glow','head',PAPER,el(EX+7,EY+13,15,8,14,-.4),lambda t:.20*lite(t)*(1-shut(t)),23,.05)
sheet('spark','head',PAPER,el(397,290,7.5,7),lambda t:min(1,.75+.25*SUN(t))*(shut(t)<.55),24,.04)
# the lid: a piece of its own fur, from the cheek beside the eye. It comes down over the eye in six steps
HR=json.load(open(RP+'assets/skunk/skunk.rig.json'));HP=[p for p in HR['parts'] if p['name']=='head'][0];CH=(560,330)
json.dump(0,open('/dev/null','w'))
def world(p):                      # a point of the head's picture, in the pixels of the whole figure
    P={q['name']:q for q in HR['parts']};b=P['body'];return b['at'][0]-b['pin'][0]+HP['at'][0]-HP['pin'][0]+p[0],b['at'][1]-b['pin'][1]+HP['at'][1]-HP['pin'][1]+p[1]
FUR=('../assets/skunk/skunk.rig.json',[1,1],list(world(CH)))
ST=6
def lidpts(q):
    yb=EY-33+64*q;w=lambda y:39*max(0,1-((y-EY)/36)**2)**.5;up=[(EX+39*cos(a),EY-1+35*sin(a)) for a in [pi+pi*i/12 for i in range(13)]]
    if yb<EY:h=w(yb);return [p for p in up if p[1]<=yb]+[(EX+h-2*h*i/8,yb+5*sin(pi*i/8)) for i in range(9)]
    e=min(1,(yb-EY)/31);return up+[(EX+39*cos(a),EY+ (31*e)*sin(a)) for a in [pi*i/12 for i in range(1,12)]]
for j in range(ST):
    m=lidpts((j+1)/ST);n=f'lid{j}';g=lambda t,j=j:max(0,min(1,shut(t)*ST-j))
    C.append(dict(name=n,rig=FUR[0],at=[EX,EY],scale=[1,1],z=25,pin=FUR[2],on='skunk/head',inside=dict(of='h-head',points=[[round(1000+x,1),round(1000+y,1)] for x,y in m])))
    for t,v in few(g,.04,L):K.append(dict(t=t,who=n,fade=v,ease='linear' if t else 'step'))
    for p in('tail','body','jaw','front_leg','hind_leg'):K.append(dict(t=0,who=n,part=p,show=p=='body',ease='step'))
    sheet(f'lidlit{j}','head',PAPER,m,lambda t,g=g:.030*lite(t)*g(t),26,.04)
crease=lambda y0,b,wd,a0=.08*pi,a1=.92*pi,n=14:[(EX+38*cos(a0+(a1-a0)*i/n),y0+b*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]+[(EX+38*cos(a1-(a1-a0)*i/n),y0+b*sin(a1-(a1-a0)*i/n)+wd*sin(pi*i/n)+.7) for i in range(n+1)]
sheet('lashes','head',BLACK,crease(EY+2,22,8),lambda t:.92*max(0,shut(t)*ST-ST+1),27,.04)
sheet('lashlit','head',PAPER,crease(EY+13,22,4),lambda t:.20*lite(t)*max(0,shut(t)*ST-ST+1),27,.04)
K.sort(key=lambda k:k['t']);json.dump(d,open(F,'w'));print(len(C),len(K))

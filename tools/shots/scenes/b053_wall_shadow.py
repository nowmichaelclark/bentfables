"""The script of scenes/quiet-wall-shadow.scene.json (B-053, B-054). It writes a draft, out/quiet-wall-shadow.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np
src=open(S0+'reef.py').read();exec(src[src.index('def trace('):src.index('def sil(')])
L=72;s=Quiet('wall-shadow',L);s.kind='../out/quiet';RN=random.Random(20)
ON,OFF=26.0,47.0
s.photo('background','boards',(1440,1080),1.06,z=-50,depth=1)
sun=lambda t:(.12+.88*ss(1,7,t))*(1-.55*ss(15.5,17.5,t)*(1-ss(19,21.5,t)))*(1-.94*ss(59,71,t))
WS=[(3,6,11,.8),(14,17,21,.5),(33,35,39,.35),(52,55,60,.8)]
slide=lambda t:(150*(t/L)-60,70*(t/L)-20)
dip=lambda t:(ss(ON,ON+.16,t)*(1-ss(OFF-.05,OFF+.05,t)))+.75*spring(t-ON,1.5,1.5)*(t<OFF)-.9*spring(t-OFF,1.7,1.1)
TK=3.0;BX,BY=1500,1190      # where the bird sits
r0=mask('photo-tree')
PV=(781,1000)
def tf(t,dx=0,dy=0,par=1):
    g=gust(t,WS);a=par*(.35*noise(t,3,2.6)+1.1*g*(.6+.7*noise(t,5,.9)))+.85*dip(t);x,y=slide(t);return dict(x=x+dx,y=y+dy,turn=a)
OX=(1190,905)              # the point of the tree picture that lies on BX, BY
px,py=BX-(OX[0]-PV[0])*TK,BY-(OX[1]-PV[1])*TK
for j,(dx,dy) in enumerate(((-11,-4),(7,-10),(-3,5),(12,3),(-8,11),(3,-2),(5,12))):
    s.put('photo-tree',px,py,TK,whole=True,pivot=None,z=-30,depth=1,name=f'tree{j}',rate=5,f=(lambda dx,dy:lambda t:tf(t,dx,dy))(dx,dy),parts={'top':dict(rate=5,f=(lambda j:lambda t:dict(turn=.7*noise(t,20,1.6)+1.2*gust(t,WS)*noise(t,21,.8)))(j))});s.pin(*PV);s.fade(lambda t:.128*sun(t))
# a second bough, nearer to the wall's upper corner, out of focus
for j,(dx,dy) in enumerate(((-26,-14),(24,-18),(-16,24),(26,20))):
    s.put('photo-tree',2650,-700,3.6,whole=True,pivot=None,z=-31,depth=1,name=f'far{j}',rate=3,flip=True,f=(lambda dx,dy:lambda t:(lambda q:dict(x=q['x']*1.4+dx,y=q['y']*1.4+dy,turn=170+q['turn']*1.2-.85*dip(t)))(tf(t+1.3)))(dx,dy));s.pin(*PV);s.fade(lambda t:.10*sun(t))
QX,QY=1512,1508      # its feet, on the bough
# the bird: one outline for each pose, because a bird moves in quick stops
pt=parts('robin');print({k:(v[0].get('parent'),v[0]['at'],v[0]['pin'],v[1].size) for k,v in pt.items()})
def pose(ang):
    C=Image.new('RGBA',(2300,2000));
    def put(n,ox,oy):
        p,im=pt[n];T=Image.new('RGBA',C.size);x,y=ox+p['at'][0]-p['pin'][0],oy+p['at'][1]-p['pin'][1];T.paste(im,(int(x),int(y)));a=ang.get(n,0)
        if a:T=T.rotate(-a,center=(ox+p['at'][0],oy+p['at'][1]),resample=Image.BILINEAR)
        return T
    ox,oy=150,150;b=pt['body'][0];C=Image.alpha_composite(C,put('body',ox,oy));bx,by=ox+b['at'][0]-b['pin'][0],oy+b['at'][1]-b['pin'][1]
    for n in pt:
        if n!='body':C=Image.alpha_composite(C,put(n,bx,by))
    return trace(C,9,110)
hd=next(n for n in pt if 'head' in n);tl=[n for n in pt if 'tail' in n];tl=tl[0] if tl else None
def A(h,t=0):
    d={hd:h}
    if tl:d[tl]=t
    return d
PO={'rest':A(0),'up':A(-20),'down':A(20),'flick':A(-6,14),'low':A(10,-8)}
OL={k:pose(v) for k,v in PO.items()}
ys=max(y for x,y in OL['rest']);xs=[x for x,y in OL['rest'] if y>ys-60];FX=sum(xs)/len(xs);BK=.215
SEQ=[(ON,'low'),(ON+.35,'rest'),(ON+1.3,'up'),(ON+2.6,'flick'),(ON+2.85,'rest'),(ON+4.4,'down'),(ON+5.1,'rest'),(ON+6.3,'up'),(ON+6.7,'rest'),(ON+7.0,'up'),(ON+7.5,'flick'),(ON+7.75,'rest'),(ON+10.2,'up'),(ON+10.55,'rest'),(ON+10.9,'up'),(ON+11.25,'rest'),(ON+11.6,'up'),(ON+13.2,'rest'),(ON+14.6,'down'),(ON+15.6,'down'),(ON+16.2,'rest'),(ON+17.6,'flick'),(ON+17.85,'rest'),(ON+18.1,'flick'),(ON+18.35,'rest'),(ON+20.2,'low'),(OFF,None)]
def cur(t):
    v=None
    for a,k in SEQ:
        if t>=a-1e-6:v=k
    return v
FL=[(ON+4.4,'x')]
side=lambda t:-1 if ON+8.6<=t<ON+16.0 else 1      # it hops round
def bf(t):
    q=tf(t);a=q['turn']*pi/180;dx,dy=(QX-px),(QY-py);x=q['x']+dx*cos(a)-dy*sin(a)-dx;y=q['y']+dx*sin(a)+dy*cos(a)-dy
    h=sum(sin(pi*min(1,max(0,(t-c)/.14))) for c in(ON+8.6,ON+16.0));k=cur(t);return dict(x=x,y=y-34*h+(5 if k=='low' else 0),sx=BK*side(t),sy=BK*(1+.012*sin(2*pi*t*1.3)+(-.05 if k=='low' else 0)),turn=q['turn']*.5)
s.paper('bird-host',QX,QY,1,-60,1,bf,30);s.fade(0)
for k in PO:
    for j,g in enumerate((1.035,1.0,.965)):
        c=(FX,ys-620);P_=[(1440+(x-FX),1080+(y-ys)) for x,y in [((x-c[0])*g+c[0],(y-c[1])*g+c[1]) for x,y in OL[k]]]
        s.black(f'bird-{k}{j}',(lambda k:lambda t:.26*sun(t) if cur(t)==k else 0)(k),z=-28);q=s.cast[-1]['_'];s.cast[-1]['_']=q[:7]+(1,)+q[8:];s.inside(P_,of='bird-host')
CAM=[(0,(1440,1080,1.04)),(20,(1440,1080,1.12)),(36,(1530,1300,1.85)),(48,(1530,1295,1.92)),(62,(1470,1080,1.12)),(72,(1440,1080,1.05))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.5*(i-5)))) for i in range(11)]))
s.black('grey',lambda t:.24*(1-ss(1,7,t))+.10*ss(15.5,17.5,t)*(1-ss(19,21.5,t))+.42*ss(58,72,t),z=8)
s.paper('warm',1440,1080,2.4,9,1);s.fade(lambda t:.08*sun(t))
s.finish()
# the shadow flies in and out: one low pose that rushes along, very faint. And clean steps for the poses
fn=R+'out/quiet-wall-shadow.scene.json';d=json.load(open(fn))
d['keys']=[k for k in d['keys'] if not k['who'].startswith('bird-') or k['who']=='bird-host']
def key(t,who,ease='linear',**k):d['keys'].append(dict(t=round(max(0,t),3),who=who,**k,ease=ease))
for k in PO:
    for j in range(3):
        w=f'bird-{k}{j}';key(0,w,'step',fade=0)
        for (a,p),(b,q) in zip(SEQ,SEQ[1:]):
            if p==k:key(a,w,'step',fade=.27);key(b,w,'step',fade=0)
P_=[[round(1440+(x-FX)*1.0,1),round(1080+(y-ys)*1.0,1)] for x,y in OL['low']]
host=[m for m in d['cast'] if m['name']=='bird-host'][0];blk=[m for m in d['cast'] if m['name']=='bird-low1'][0]
for w,(t0,t1,p0,p1,a0,a1,sg) in dict(fin=(ON-.42,ON,(-1250,-760),(0,0),-34,-8,1),fout=(OFF,OFF+.5,(0,0),(1500,-900),-20,-30,1)).items():
    x,y=bf(ON if w=='fin' else OFF-.05)['x'],bf(ON if w=='fin' else OFF-.05)['y']
    h=json.loads(json.dumps(host));h['name']=w+'-host';h['scale']=1;d['cast'].insert(0,h);key(0,h['name'],'step',fade=0)
    b=json.loads(json.dumps(blk));b['name']=w;b['inside']=dict(of=h['name'],points=P_);d['cast'].append(b);key(0,w,'step',fade=0);key(t0,w,'step',fade=.42);key(t1,w,'step',fade=0)
    n=6
    for i in range(n+1):
        u=i/n;e=u*(2-u) if w=='fin' else u*u*.6+u*.4;key(t0+(t1-t0)*u,h['name'],'linear' if i else 'step',move=[round(x+mix(p0[0],p1[0],e)),round(y+mix(p0[1],p1[1],e))]);f=1 if i%2 else .55;key(t0+(t1-t0)*u,h['name'],'linear' if i else 'step',scale=[round(BK*1.25,3),round(BK*f,3)]);key(t0+(t1-t0)*u,h['name'],'linear' if i else 'step',turn=round(mix(a0,a1,u)))
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))

"""The kit of the photo stories of B-053 and B-054 (D47): it writes a scene from its story_NAME.py.

    python3 tools/shots/scenes/story_kit.py last-ice      writes a draft, out/quiet-last-ice.scene.json

The scene file is the original (plan/scenes.md). The script is here so that one
can make a big change to a story without a change to thousands of keys. Look at
the draft first, then copy it over the scene.

A script puts its pictures with fig(name, rig, x, y, size, z, on, f): `on` is a
list of (from, to) in seconds, f(t) gives x, y, turn, sx, sy. Out of its times a
picture has the fade 0, and then the renderer skips it. The pictures come from
rabbit_owl.py, wren_fox.py, the_stone.py and last_ice.py in tools/shots/.
story_sources.json names the photo behind each source file.
"""
import json,math,os,random,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.parent));os.environ['AGAIN']='1';(ROOT/'out').mkdir(exist_ok=True)
from quiet import *
LONG={'rabbit-clover':84,'wren-fox':86,'the-stone':86.5,'last-ice':94}
if len(sys.argv)!=2 or sys.argv[1] not in LONG:sys.exit(f'usage: story_kit.py {"|".join(LONG)}')
STORY=sys.argv[1];L=LONG[STORY];s=Quiet(STORY,L);s.kind='../out/quiet';e=lambda x:2.718281828**x
s.cam=lambda t:(1440,1080,1)
def fig(nm,rig,x,y,k,z,on,f=None,rate=6,flip=1,pin=(0,0),al=1,fy=1):
    """on: list of (from, to). f(t): x, y, turn, sx, sy"""
    g0=f or (lambda t:{});lo,hi=min(a for a,b in on),max(b for a,b in on);C={}
    def g(t):
        t=min(max(t,lo),hi)
        if t not in C:C[t]=dict(g0(t))
        return C[t]
    s.put(rig,x,y,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=lambda t:(lambda d:dict(d,sx=k*flip*d.get('sx',1),sy=k*fy*d.get('sy',1)))(g(t)),rate=rate);s.pin(*pin)
    s.fade((lambda t:al(t) if any(a-1e-3<=t<b-1e-3 for a,b in on) else 0) if callable(al) else (lambda t:al if any(a-1e-3<=t<b-1e-3 for a,b in on) else 0),1/30)
N=[0]
def nm(p):N[0]+=1;return f'{p}{N[0]}'
# ==== the ground: rows of grass, one behind the other. hor: where the far edge is. k0, k1: how large, far and near
END={'wide':2200,'high':2200,'near':2260}
def meadow(on,name,flip=1,k=1.4,back=0,front=0,x=1440):
    for s,z,dy in(('edge',-62,back),('back',-60,back),('front',12,front)):
        if dy is not None:fig(nm('m'),f'clover-{name}-{s}',x,END[name]+dy,k,z,on,flip=flip,rate=1)
def wood(on,hor,k,dark=.42,x=1440):
    fig(nm('w'),'walk-wood-2',x,hor-190*k,k,-90,on,pin=(0,0))
    fig(nm('wd'),'walk-dark',1440,1080,1,-85,on,lambda t:dict(sx=600,sy=500),al=dark)
    for i,(dy,al,v) in enumerate(((-230,.13,16),(-70,.17,-11))):
        fig(nm('mi'),'fog-ground',1440+300*i,hor+dy,2.4-.6*i,-80+i,on,lambda t,v=v:dict(x=v*(t-on[0][0])),3,flip=1-2*i,pin=(1500,224),al=al)
def night(on,cx,cy,al,k=6):fig(nm('ni'),'clover-dusk',cx,cy,k,60,on,al=al)
def shade(on,x,y,w,z,f=None,al=.75):fig(nm('sh'),'clover-shade',x,y,w/480,z,on,(lambda t:dict(x=f(t),sy=.42)) if f else (lambda t:dict(sy=.42)),30 if f else 1,al=al)
def tufts(on,L_,z,f=None,rate=5):
    for i,(kind,x,y,k,fl) in enumerate(L_):
        fig(nm('tu'),'clover-tuft-'+kind,x,y,k,z,on,lambda t,i=i,x=x:dict(turn=1.0*sin(.9*t+2*i)+(f(t,x) if f else 0)),rate,flip=fl)
def dusk(on,al,z=80):fig(nm('dk'),'walk-dark',1440,1080,1,z,on,lambda t:dict(sx=600,sy=500),al=al)
# ==== the rabbit. PIN: its place on the ground in the photo, EAR: where the ears turn
RAB={'low':((980,1010),[(1300,545)]),'half':((900,1215),[(1265,545)]),'high':((900,1390),[(1270,540)]),'face':((930,1480),[(1175,530),(1310,540)])}
def rabbit(pose,on,x,y,k,z,flip=1,ear=None,chew=(),nose=(),blink=(),lean=None,breath=.006):
    p,E=RAB[pose];ear=ear or (lambda t:(0,0));lean=lean or (lambda t:dict())
    def base(t):
        d=lean(t);b=breath*sin(2*pi*t/1.35);return dict(x=d.get('x',0),y=d.get('y',0),turn=d.get('turn',0),sx=d.get('sx',1),sy=d.get('sy',1)*(1+b))
    n=nm('r')
    shade(on,x+20*flip,y-6*k,1050*k,z-1)
    fig(n,f'clover-rabbit-{pose}',x,y,k,z,on,base,15,flip)
    def at(px,py):
        def f(t):
            d=base(t);X,Y=(px-p[0])*k*flip*d['sx'],(py-p[1])*k*d['sy'];a=math.radians(d['turn']);return dict(x=d['x']+X*cos(a)-Y*sin(a),y=d['y']+X*sin(a)+Y*cos(a))
        return f
    for i,(ex,ey) in enumerate(E):
        A=at(ex,ey);fig(n+f'e{i}',f'clover-rabbit-{pose}-ear-{i+1}',x,y,k,z+1 if pose!='face' else z-1+2,on,lambda t,A=A,i=i:dict(A(t),turn=(ear(t)[i] if i<len(ear(t)) else 0)*flip+base(t)['turn']),15,flip)
    cy=lambda t,T,fps,m:next((1+int((t-a)*fps)%m for a,b in T if a<=t<b),0)
    for i in(1,2,3):fig(n+f'c{i}',f'clover-rabbit-{pose}-chew-{i}',x,y,k,z+2,on,base,15,flip,al=lambda t,i=i:1 if cy(t,chew,9,4)==i else 0)
    for i in(1,2):fig(n+f'n{i}',f'clover-rabbit-{pose}-nose-{i}',x,y,k,z+3,on,base,15,flip,al=lambda t,i=i:1 if cy(t,nose,8,3)==i else 0)
    if pose!='face':
        for i in(1,2):fig(n+f'l{i}',f'clover-rabbit-{pose}-lid-{i}',x,y,k,z+4,on,base,15,flip,al=lambda t,i=i:1 if any((a+.066<=t<a+.166) if i==2 else (a<=t<a+.066 or a+.166<=t<a+.233) for a in blink) else 0)
    return at
exec(compile((HERE/f"story_{STORY.replace('-','_')}.py").read_text(),STORY+'.py','exec'))
s.finish()
# ==== a key that jumps gets a partner just before it, and keys of one moment go together
f=str(ROOT/'out'/f'quiet-{STORY}.scene.json');d=json.load(open(f));G={}
out=[]
for k in d['keys']:
    base={a:b for a,b in k.items() if a not in('turn','move','scale','show','fade')}
    for c in('turn','move','scale','show','fade'):
        if c in k: G.setdefault((k['who'],k.get('part'),c),{}).setdefault(k['t'],[]).append((base,k[c]))
M={}
def put(t,base,c,v):
    q=(t,base['who'],base.get('part'),base.get('ease'),base.get('take'))
    M.setdefault(q,{**base,'t':t})[c]=v
L=float(d['length'])
for (w,p,c),ts in G.items():
    for t in sorted(ts):
        g=ts[t]
        if len(g)>1 and t>.002: put(round(t-.002,3),g[0][0],c,g[0][1])
        put(t,g[-1][0],c,g[-1][1])
d['keys']=[{**{a:k[a] for a in k if a!='ease'},**({'ease':k['ease']} if 'ease' in k else {})} for k in M.values()]
d['keys'].sort(key=lambda k:k['t'])
ks=d.pop('keys');cs=d.pop('cast');cm=d.pop('camera',None)
with open(f,'w') as h:
    h.write('{\n')
    for a,b in d.items():h.write(f' {json.dumps(a)}: {json.dumps(b)},\n')
    for n,l in(('camera',cm),('cast',cs),('keys',ks)):
        if l:h.write(f' "{n}": [\n  '+',\n  '.join(json.dumps(c) for c in l)+'\n ]'+(',' if n!='keys' else '')+'\n')
    h.write('}\n')

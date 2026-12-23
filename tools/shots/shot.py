"""Shots: figures move by functions of time, seen by a camera. Bakes to plain scene keys."""
import json,math,random,os,glob
import numpy as np
from functools import lru_cache
from PIL import Image
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))+'/';pi=math.pi;sin=math.sin;cos=math.cos
@lru_cache(None)
def mask(rig):return Image.open(f'{R}assets/{rig}/mask.png').convert('L').point(lambda v:255*(v>127)).getbbox()
def clamp(v,a=0,b=1):return max(a,min(b,v))
def ss(a,b,t):
    """0 before a, 1 after b, smooth between."""
    u=clamp((t-a)/(b-a));return u*u*(3-2*u)
def lin(a,b,t):return clamp((t-a)/(b-a))
def mix(a,b,u):return a+(b-a)*u
def path(pts,t,smooth=True):
    """pts: (t, x, y...) ; eased between them."""
    if t<=pts[0][0]:return list(pts[0][1:])
    for p,q in zip(pts,pts[1:]):
        if t<=q[0]:
            u=(t-p[0])/(q[0]-p[0]);u=u*u*(3-2*u) if smooth else u
            return [mix(a,b,u) for a,b in zip(p[1:],q[1:])]
    return list(pts[-1][1:])
def spring(t,f=2.2,d=3.5):
    """A shake that starts at t = 0 and dies out."""
    return 0 if t<0 else math.exp(-d*t)*sin(2*pi*f*t)
def noise(t,seed,per=1):
    u=t/per+seed*17.3;i=math.floor(u);f=u-i;f=f*f*(3-2*f);r=lambda k:random.Random(k*7919+seed*104729).uniform(-1,1)
    return mix(r(i),r(i+1),f)
class Shot:
    kind='shot'
    def __init__(s,name,length,grey=.9,music=None,rate=15,fps=30,grain=.05):
        s.name=name;s.L=length;s.rate=rate;s.n=0;s.cast=[];s.keys=[];s.cam=lambda t:(1440,1080,1);s.cuts=[]
        s.d=dict(format='bentfables-scene 1',length=length,drawn_fps=fps,seed=1,paper=dict(grey=grey,grain=grain))
        if music:s.d['music']=dict(seed=music[0],request=f'bpm={music[1]}')
    def put(s,rig,x,y,h=None,pivot='foot',f=None,parts={},z=0,flip=False,depth=1,name=None,rate=None):
        """f(t) gives a dict: x y (added), sx sy (times), turn, show. parts: name -> f(t) of turn, or a dict."""
        name=name or rig
        while any(c['name']==name for c in s.cast):name+='_'
        if '/' in rig:p=rig;b=(0,0,0,0);k=h or 1
        else:
            p=f'../assets/{rig}/{rig}.rig.json';b=mask(rig);k=(h or b[3]-b[1])/(b[3]-b[1])
        if pivot=='foot':v=((b[0]+b[2])/2,b[3])
        elif pivot=='mid':v=((b[0]+b[2])/2,(b[1]+b[3])/2)
        elif pivot=='top':v=((b[0]+b[2])/2,b[1])
        elif pivot is None:v=(0,0)
        else:v=(b[0]+(b[2]-b[0])*pivot[0],b[1]+(b[3]-b[1])*pivot[1])
        s.cast.append(dict(name=name,rig=p));m=s.cast[-1];m['_']=(x,y,k,v,f or (lambda t:{}),parts,flip,depth,rate or s.rate);m['z']=z;return name
    def bg(s,which,quiet=True,depth=.35,scale=1.12,grow=None):
        s.put(f'../assets/bg-{which}/'+('bg-quiet' if quiet else 'bg-'+which)+'.rig.json',1440,1080,scale,pivot=None,z=-50,depth=depth);m=s.cast[-1];q=list(m['_']);q[3]=(1440,1080);m['_']=tuple(q);m['name']='background'
    def scroll(s,which,v,quiet=False,depth=.5,scale=1.12,y=0,z=-50,rig=None):
        """A background that runs past: mirrored copies side by side, so no seam shows. v is stage px a second (+ goes right)."""
        w=2880*scale;n=math.ceil((abs(v)*s.L*1+3600/.8)/w)+1
        for i in range(n):
            q=(i-1 if v<0 else 1-i)*(w-3)
            s.bg(which,quiet,depth,scale);m=s.cast[-1];m['name']=f'background{i or ""}';a=list(m['_']);a[0]=1440+q;a[1]=1080+y;a[4]=lambda t:dict(x=v*t);a[6]=bool(i%2);a[8]=30;m['_']=tuple(a);m['z']=z
    def rig(s,name,parts,z=0,depth=1,x=0,y=0,f=None,pf={},rate=None,pivot=(0,0)):
        """A figure of plain paper shapes. parts: (name, shape, grey, at, pin, z[, parent])."""
        out=[]
        for p in parts:
            q=dict(name=p[0],shape=p[1],grey=p[2],pin=list(p[4]),at=[round(a,2) for a in p[3]],z=p[5])
            if len(p)>6 and p[6]:q['parent']=p[6]
            out.append(q)
        fn=f'shots/{s.name}-{name}.rig.json';json.dump(dict(format='bentfables-rig 1',name=f'{s.name}-{name}',parts=out),open(f'{R}scenes/{fn}','w'),indent=1)
        s.put(fn,x,y,1,pivot=None,z=z,depth=depth,f=f,parts=pf,name=name,rate=rate);m=s.cast[-1];q=list(m['_']);q[3]=pivot;m['_']=tuple(q);return name
    def cut(s,shots):
        """shots: (start, cam function) in time order."""
        s.cuts=[a for a,_ in shots if a>0]
        def cam(t):
            g=shots[0][1]
            for a,c in shots:
                if t>=a-1e-6:g=c
            return g(t)
        s.cam=cam
    def place(s,m,t):
        """Where the member is on the stage. The camera is not in it: the scene file has the camera (B-042)."""
        x,y,k,v,f,_,flip,d,_r=m['_'];g=f(t)
        X,Y=x+g.get('x',0),y+g.get('y',0)
        sx=k*g.get('sx',1)*g.get('s',1)*(-1 if flip else 1);sy=k*g.get('sy',1)*g.get('s',1)
        return (X,Y,sx,sy,g.get('turn',0))
    def times(s,r):
        n=round(s.L*r);T={round(i/r,4) for i in range(n+1)}
        for c in s.cuts:T|={round(c,4),round(c-1/30,4)}
        return sorted(T)
    def thin(s,T,V,tol):
        """Few keys (index, ease), so that the lines and the smooth curves between them stay within tol of V."""
        V=np.asarray(V,float).reshape(len(T),-1);t=np.asarray(T);e=np.asarray(tol,float);n=len(T);out=[(0,'step')];i=0
        cut={k for k in range(n) if any(abs(T[k]-c)<1e-3 for c in s.cuts)}
        if (abs(V-V[0])<=e/4).all():return out
        while i<n-1:
            if i+1 in cut:i+=1;out.append((i,'step'));continue
            end=min([k for k in cut if k>i]+[n])-1;best=(i+1,'linear')
            for kind in('linear','inout'):
                miss=0
                for j in range(i+2,end+1):
                    u=((t[i+1:j]-t[i])/(t[j]-t[i]))[:,None];u=u*u*(3-2*u) if kind=='inout' else u
                    if (abs(V[i]+(V[j]-V[i])*u-V[i+1:j])<=e).all():
                        miss=0
                        if j>best[0]:best=(j,kind)
                    else:
                        miss+=1
                        if miss>(45 if kind=='inout' else 2):break
            i=best[0];out.append(best)
        return out
    def camera(s):
        T=s.times(30);V=[tuple(s.cam(t)[:3]) for t in T];s.close=max(1,*(v[2] for v in V))
        if all(abs(a-b)<e for v in V for a,b,e in zip(v,(1440,1080,1),(.01,.01,1e-5))):return []
        out={}
        for ch,a,b,tol in(('at',0,2,.5),('zoom',2,3,.0005)):
            W=[v[a:b] for v in V]
            for i,e in s.thin(T,W,tol):out.setdefault((T[i],e),dict(t=T[i]))[ch]=[round(x,2) for x in W[i]] if ch=='at' else round(W[i][0],4)
        return [dict(**k,ease=e) for (t,e),k in sorted(out.items(),key=lambda q:q[0][0])]
    def save(s):
        fn=f'{R}scenes/{s.kind}-{s.name}.scene.json'
        if os.path.exists(fn) and os.environ.get('AGAIN')!='1':raise SystemExit(f'{fn} is there already. The scene file is the original: edit it with `bent scene` or the app. To write it again from the script and lose those edits: AGAIN=1')
        s.d['camera']=s.camera();out=[];ks=[];st=lambda t:'step' if any(abs(t-c)<1e-3 for c in s.cuts) else 'linear'
        for m in s.cast:
            parts,r=m['_'][5],m['_'][8];T=s.times(r);V=[s.place(m,t) for t in T];on=[m['_'][4](t).get('show',True) for t in T]
            if any(on) and not all(on):  # hidden figures hold still, so they need no keys
                hold=V[on.index(True)]
                for i,q in enumerate(on):
                    if q or (i and on[i-1]):hold=V[i]
                    else:
                        nx=on[i+1:].index(True)+i+1 if True in on[i+1:] else None;hold=V[nx] if nx else hold
                        V[i]=hold
            o=V[0];w=m['name']
            out.append({'name':w,'rig':m['rig'],'at':[round(o[0],2),round(o[1],2)],'turn':round(o[4],2),'scale':[round(o[2],5),round(o[3],5)],'z':m['z'],**({'pin':[round(x,2) for x in m['_'][3]]} if any(m['_'][3]) else {}),**({'depth':m['_'][7]} if m['_'][7]!=1 else {})})
            for ch,W,tol,dec in(('move',[(a[0]-o[0],a[1]-o[1]) for a in V],.8/s.close,1),('scale',[(a[2]/o[2],a[3]/o[3]) for a in V],.002,4),('turn',[(a[4]-o[4],) for a in V],.12,2)):
                K=s.thin(T,W,tol)
                if len(K)>1:
                    for i,e in K:
                        q=[round(x,dec) for x in W[i]];ks.append({'t':T[i],'who':w,ch:q[0] if len(q)==1 or ch=='scale' and q[0]==q[1] else q,'ease':e})
            sh=None
            for t in T:
                g=m['_'][4](t).get('show',True)
                if g!=sh and not(sh is None and g):
                    for p in json.load(open(os.path.normpath(R+'scenes/'+m['rig'])))['parts']:
                        if 'parent' not in p:ks.append(dict(t=t,who=w,part=p['name'],show=g,ease='step'))
                sh=g
            lim={p['name']:p.get('limit') for p in json.load(open(os.path.normpath(R+'scenes/'+m['rig'])))['parts']}
            for p,f in parts.items():
                if isinstance(f,dict):r2=f.get('rate',r);f2=f['f']
                else:r2=r;f2=f
                T2=s.times(r2);G=[f2(t) for t in T2];G=[g if isinstance(g,dict) else dict(turn=g) for g in G]
                if lim.get(p):G=[{**g,'turn':clamp(g['turn'],*lim[p])} if 'turn' in g else g for g in G]
                ch=G[0].keys()
                for c,tol in(('turn',.2),('scale',.004),('move',.5)):
                    if c not in ch:continue
                    W=[(g['turn'],) if c=='turn' else tuple(g.get(c) or ((1,1) if c=='scale' else (0,0))) for g in G]
                    for i,e in s.thin(T2,W,tol):ks.append({'t':T2[i],'who':w,'part':p,c:round(W[i][0],2) if c=='turn' else [round(x,4 if c=='scale' else 1) for x in W[i]],'ease':e})
                if 'show' in ch:
                    h=None
                    for i,g in enumerate(G):
                        if g.get('show')!=h:h=g.get('show');ks.append(dict(t=T2[i],who=w,part=p,show=h,ease='step'))
        ks.sort(key=lambda k:k['t']);s.d['cast']=out;s.d['keys']=ks
        with open(fn,'w') as h:
            q=dict(s.d);h.write('{\n');ks=q.pop('keys');cs=q.pop('cast');cm=q.pop('camera')
            for a,b in q.items():h.write(f' {json.dumps(a)}: {json.dumps(b)},\n')
            if cm:h.write(' "camera": [\n  '+',\n  '.join(json.dumps(c) for c in cm)+'\n ],\n')
            h.write(' "cast": [\n  '+',\n  '.join(json.dumps(c) for c in cs)+'\n ],\n "keys": [\n  '+',\n  '.join(json.dumps(k) for k in ks)+'\n ]\n}\n')
        print(s.name,len(cs),'cast',len(ks),'keys')
rect=lambda w,h:dict(kind='rect',size=[w,h])
ell=lambda w,h:dict(kind='ellipse',size=[w,h])
poly=lambda *p:dict(kind='polygon',points=[[round(a,1),round(b,1)] for a,b in p])
LV=sorted(p[len(R)+7:].replace('.rig.json','') for p in glob.glob(R+'assets/leaves-*/props/*.rig.json'))
@lru_cache(None)
def leafsize(p):
    d=os.path.dirname(R+'assets/'+p);g=json.load(open(R+'assets/'+p+'.rig.json'));im=Image.open(os.path.join(d,g['parts'][0]['file'])).size;return im,g['parts'][0]['pin']
def leaf(s,p,x,y,size,f=None,z=0,depth=1,name=None):
    im,pin=leafsize(p);s.put('../assets/'+p+'.rig.json',x,y,size/max(im),pivot=None,f=f,z=z,depth=depth,name=name or 'leaf');m=s.cast[-1];q=list(m['_']);g=json.load(open(R+'assets/'+p+'.rig.json'))['parts'][0];a=g.get('at',[0,0]);q[3]=(a[0]-g['pin'][0]+im[0]/2,a[1]-g['pin'][1]+im[1]/2);m['_']=tuple(q)

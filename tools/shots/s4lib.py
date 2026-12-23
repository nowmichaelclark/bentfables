"""Helpers of s4: parts cut again from pictures that are in the library (no drawn pixels)."""
from a import *
from PIL import ImageDraw,ImageFilter,ImageChops
import numpy as np
W.clear()
_S=Shot
def Shot(name,length,*a,**k):return _S(name,round(length*5)/5,*a,**k)
def bgmove(s,dx,dy):m=s.cast[-1];q=list(m['_']);q[0]+=dx;q[1]+=dy;m['_']=tuple(q)
A=R+'assets/'
def flat(n):
    """The whole figure at rest, as one RGBA picture in figure space."""
    P=json.load(open(f'{A}{n}/{n}.rig.json'))['parts'];w,h=Image.open(f'{A}{n}/mask.png').size;o=Image.new('RGBA',(w,h))
    B={p['name']:p for p in P}
    def org(p):
        if 'parent' not in p:return p['at'][0]-p['pin'][0],p['at'][1]-p['pin'][1]
        a,b=org(B[p['parent']]);return a+p['at'][0]-p['pin'][0],b+p['at'][1]-p['pin'][1]
    for p in sorted(P,key=lambda p:p['z']):
        q=Image.open(f"{A}{n}/{p['file']}").convert('RGBA');l=Image.new('RGBA',(w,h));x,y=org(p);l.paste(q,(round(x),round(y)));o.alpha_composite(l)
    return o
def bgpic(n,quiet=False):return Image.open(f"{A}bg-{n}/parts/{'bg-quiet' if quiet else 'bg'}.png").convert('L').convert('RGBA')
def cutpoly(im,pts,invert=False):
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).polygon([tuple(p) for p in pts],fill=255)
    if invert:m=ImageChops.invert(m)
    o=im.copy();o.putalpha(ImageChops.multiply(im.getchannel('A'),m));return o
def pic(s,name,cuts,**k):
    """A figure from pictures: parts = (name, picture in a common space, pin xy, z[, parent[, limit]])."""
    out=[]
    for p in cuts:
        im=p[1];b=im.getchannel('A').getbbox();fn=f'{s.name}-{name}-{p[0]}.png';im.crop(b).save(f'{R}scenes/shots/{fn}',optimize=True)
        q=dict(name=p[0],file=fn,pin=[p[2][0]-b[0],p[2][1]-b[1]],at=list(p[2]),z=p[3])
        if len(p)>4 and p[4]:
            q['parent']=p[4];e=next(z for z in cuts if z[0]==p[4])[1].getchannel('A').getbbox();q['at']=[p[2][0]-e[0],p[2][1]-e[1]]
        if len(p)>5:q['limit']=p[5]
        out.append(q)
    fn=f'shots/{s.name}-{name}.rig.json';json.dump(dict(format='bentfables-rig 1',name=f'{s.name}-{name}',parts=out),open(f'{R}scenes/{fn}','w'),indent=1)
    x,y,h,piv=k.pop('x'),k.pop('y'),k.pop('h',None),k.pop('pivot','foot')
    u=None
    for p in cuts:
        b=p[1].getchannel('A').getbbox();u=b if u is None else (min(u[0],b[0]),min(u[1],b[1]),max(u[2],b[2]),max(u[3],b[3]))
    K=(h or u[3]-u[1])/(u[3]-u[1]);fx,fy={'foot':(.5,1),'mid':(.5,.5),'top':(.5,0)}.get(piv,piv)
    v=(u[0]+(u[2]-u[0])*fx,u[1]+(u[3]-u[1])*fy)
    s.put(fn,x,y,1,pivot=None,name=name,**k);m=s.cast[-1];q=list(m['_']);q[2]=K;q[3]=v;m['_']=tuple(q);return name
def partfig(s,name,fig,part,**k):
    """One part of a library figure as a figure of its own."""
    p=next(p for p in json.load(open(f'{A}{fig}/{fig}.rig.json'))['parts'] if p['name']==part);im=Image.open(f"{A}{fig}/{p['file']}").convert('RGBA')
    pic(s,name,[(part,im,tuple(p['pin']),0)],**k);return p
def wide(s,rig,w,y,x=1440,**k):
    b=mask(rig);s.put(rig,x,y,w*(b[3]-b[1])/(b[2]-b[0]),'top',**k)
def pulse(t,q,d):return math.exp(-d*(t-q)) if t>=q else 0
def puff(s,rig,t0,x,y,h,vx,vy,life=1.1,grow=1.6,z=6,spin=30,**k):
    s.put(rig,x,y,h,'mid',f=lambda t:(lambda u:dict(x=vx*u*(1-.3*u),y=vy*u*(1-.25*u),s=max(.02,(.25+grow*u/life)*(1-ss(.65*life,life,u))),turn=spin*u,show=0<=t-t0<life))(max(0,t-t0)),z=z,rate=30,**k)
def rigof(n):return json.load(open(f'{A}{n}/{n}.rig.json'))['parts']
def att(x,y,h,pivot,fig,part,f):
    """Where a part's pin of a placed library figure is: t -> (X, Y, scale, turn)."""
    b=mask(fig);k=h/(b[3]-b[1]);B={p['name']:p for p in rigof(fig)};p=B[part];q=B[p['parent']]
    a=(q['at'][0]-q['pin'][0]+p['at'][0],q['at'][1]-q['pin'][1]+p['at'][1])
    fx,fy={'foot':(.5,1),'mid':(.5,.5),'top':(.5,0)}.get(pivot,pivot);v=(b[0]+(b[2]-b[0])*fx,b[1]+(b[3]-b[1])*fy)
    def g(t):
        d=f(t);T=math.radians(d.get('turn',0));sc=d.get('s',1);dx=(a[0]-v[0])*k*sc*d.get('sx',1);dy=(a[1]-v[1])*k*sc*d.get('sy',1)
        return x+d.get('x',0)+dx*cos(T)-dy*sin(T),y+d.get('y',0)+dx*sin(T)+dy*cos(T),k*sc,d.get('turn',0)
    return g
def loose(s,name,fig,part,f,z,rate=30):
    """A part on its own, pinned at its pin: f(t) = (X, Y, scale, turn)."""
    p=next(p for p in rigof(fig) if p['name']==part);im=Image.open(f"{A}{fig}/{p['file']}").convert('RGBA');b=im.getchannel('A').getbbox()
    pic(s,name,[(part,im,tuple(p['pin']),0)],x=0,y=0,h=b[3]-b[1],pivot=((p['pin'][0]-b[0])/(b[2]-b[0]),(p['pin'][1]-b[1])/(b[3]-b[1])),z=z,rate=rate,f=lambda t:(lambda q:dict(x=q[0],y=q[1],s=q[2],turn=q[3]))(f(t)));return b[3]-b[1]
def onbeat(s,*hits):
    """Bend the clock of the shot a little, so that each hit (its time as seen now) comes on the nearest half beat of the sound. The first beat sounds at 0.085 s."""
    h=30/float(s.d['music']['request'].split('=')[1]);P=[(0,0)]
    for t in hits:
        n=.085+round((t-.085)/h)*h;a,b=P[-1]
        if n>a+.05 and .7<(t-b)/(n-a)<1.45:P.append((n,t))
    def g(t):
        for (a,b),(c,d) in zip(P,P[1:]):
            if t<=c:return b+(d-b)*(t-a)/(c-a)
        return P[-1][1]+t-P[-1][0]
    sh=lambda f:(lambda t:f(g(t)))
    for m in s.cast:
        a=list(m['_']);a[4]=sh(a[4]);a[5]={k:({**v,'f':sh(v['f'])} if isinstance(v,dict) and 'f' in v else sh(v) if callable(v) else v) for k,v in a[5].items()};m['_']=tuple(a)
    s.cam=sh(s.cam);Q=[(b,a) for a,b in P]
    s.cuts=[next((a+(c-a)*(q-b)/(d-b) for (b,a),(d,c) in zip(Q,Q[1:]) if q<=d),q-Q[-1][0]+Q[-1][1]) for q in s.cuts]

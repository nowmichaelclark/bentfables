"""The script of scenes/quiet-snail-out.scene.json (B-053, B-054). It writes a draft, out/quiet-snail-out.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json,re,cmath;sys.argv=sys.argv[:1]
from quiet import *
import numpy as np
L=96;s=Quiet('snail-out',L);s.kind='../out/quiet'
s.cam=lambda t:(mix(1440,1462,ss(0,L,t)),mix(1080,1084,ss(0,L,t)),mix(1.0,1.03,ss(0,L,t)))
k=2880/1960;sp=lambda x,y:((x-345)*k,(y+34)*k);C=lambda x,y:complex(*sp(x,y))
src=open(R+'tools/shots/snail_out.py').read();PT=np.array(eval('['+src.split('POINTS = np.array([')[1].split('], float)')[0]+']'),float)[:16]
PT=[[C(p[2*i],p[2*i+1]) for p in PT] for i in range(3)]          # photos 2, 3, 0
def tw(t,ks):
    """(time, value) with slow starts and stops"""
    for (a,v),(b,w) in zip(ks,ks[1:]):
        if a<=t<b:return mix(v,w,ss(a,b,t))
    return ks[0][1] if t<ks[0][0] else ks[-1][1]
# ---- the times
OUT=[(11.5,0),(14.6,.30),(15.6,.29),(19.2,.62),(20.0,.60),(25.2,1)]          # the body slides out from under the shell
LIFT=[(8.7,9),(9.2,8.5),(10.9,8.7),(14.8,6.4),(19.4,3.0),(25.4,.4),(30,0)]     # the shell lies flat, then the body lifts it
STEP=[(31,0),(35.4,6),(38.2,6),(44.2,13),(45.4,13),(52,22)]                   # 0 photo 2, 6 photo 3, 22 photo 0
F1=[(25.4,0),(27.6,.45),(28.3,.42),(31.4,1),(59.2,1),(59.8,.62),(61.2,.66),(64,1)]
F2=[(50.6,.0),(53.4,.4),(54.1,.36),(57.6,1),(74,1),(74.6,.7),(77,1)]
def creep(t):
    u=0
    for a,b,d in((64,70.5,88),(69.5,77,84),(76,84,92),(83,90,44)):u+=d*ss(a,b,t)
    return u
def G(t):
    th=tw(t,LIFT)+.35*noise(t,5,3.1)*ss(12,16,t)+.5*sin(creep(t)/308*2*pi*4)*ss(64,66,t)*(1-ss(88,90,t))
    g=cmath.rect(1,math.radians(th)) if 0 else cmath.exp(1j*th*pi/180)
    P=C(650,756);return g,P-g*P+creep(t)*k*complex(1,.1)
def member(q,t,c=1,d=0):
    """similarity z -> c z + d in the shell's space, then the shell's own move; q is the pin"""
    g,h=G(t);w=g*(c*q+d)+h-q;e=g*c
    return dict(x=w.real,y=w.imag,turn=cmath.phase(e)*180/pi,sx=abs(e),sy=abs(e))
def put(nm,which,z,q,f,rate):
    s.put('snailout-'+which,q.real,q.imag,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate);s.pin(q.real,q.imag)
put('background','place',-50,1440+1080j,None,1)
put('shell','shell',12,C(650,756),lambda t:member(C(650,756),t),10)
LINE=[sp(*p) for p in[(1400,200),(1400,480),(1280,514),(1244,536),(1180,580),(1110,622),(1030,650),(950,668),(870,670),(790,664),(760,690),(772,712),(740,738),(690,752),(640,1500),(2600,1500),(2600,200)]]
SL=-complex(500,190)*k
def place(u):
    a,b,v=(0,1,u/6) if u<=6 else (1,2,(u-6)/16)
    return [x*(1-v)+y*v for x,y in zip(PT[a],PT[b])]
def fit(n,u):
    """the turn, size and place that bring step n nearest to where the body is at u"""
    a,b=np.array(place(n)),np.array(place(u));ma,mb=a.mean(),b.mean()
    c=((b-mb)*np.conj(a-ma)).sum()/(abs(a-ma)**2).sum();return complex(c),complex(mb-c*ma)
U=lambda t:tw(t,STEP);N=lambda t:int(round(U(t)))
T=[q/30 for q in range(int(L*30)+1)];Q=C(1180,640)
SEEN=lambda n,t:n-1<U(t)<n+1.7 or n in(0,22) and U(t)==n       # step n grows in over step n-1, and that goes after it
ALPHA=lambda n,t:round(min(1,max(0,U(t)-n+1))*(1-min(1,max(0,U(t)-n-1)/.7)),3) if n<22 else round(min(1,max(0,U(t)-21)),3)
WIN={n:(min(t for t in T if SEEN(n,t)),max(t for t in T if SEEN(n,t))) for n in range(23)}
def body(n):
    a,b=WIN[n]
    def f(t):
        t=max(a-.2,min(b+.2,t));c,d=fit(n,U(t))
        w=1+.010*sin(2*pi*t/2.9)*ss(20,24,t)*(1.4 if 64<t<90 else 1)      # it breathes, and pulls itself on
        c2=c*w;d2=d+c*Q*(1-w)
        return member(Q,t,c2,d2+SL*(1-tw(t,OUT)))
    return f
for n in range(23):
    put(f'b{n}',f'body-{n}',10,Q,body(n),10);s.inside(LINE,of='shell');s.fade(lambda t,n=n:ALPHA(n,t),.0667)
def feeler(q,base,deg,ax,ln,F,seed):
    def f(t):
        u=U(t);a,b,v=(0,1,u/6) if u<=6 else (1,2,(u-6)/16)
        B=base[a]*(1-v)+base[b]*v;r=deg[a]*(1-v)+deg[b]*v+(2.6*noise(t,seed,2.6)+1.2*noise(t,seed+4,1.1))*tw(t,F)
        e=cmath.exp(1j*r*pi/180);return member(q,t,e,B-e*q-e*ax*ln*k*(1-tw(t,F))+SL*(1-tw(t,OUT)))
    return f
put('feeler1','feeler-1',7,C(1368,612),feeler(C(1368,612),[C(1380,588),C(1368,612),C(1524,752)],[1,0,6],complex(.872,-.489),330,F1,3),10);s.inside(LINE,of='shell');s.fade(lambda t:1 if t>24.6 else 0,.1)
put('feeler2','feeler-2',7,C(1490,880),feeler(C(1490,880),[C(1432,740),C(1410,772),C(1490,880)],[0,0,0],complex(.246,.969),300,F2,11),10);s.inside([sp(*p) for p in[(1200,620),(1400,715),(1500,800),(1580,850),(2600,850),(2600,1500),(1000,1500)]],of='shell');s.fade(lambda t:1 if t>50.5 else 0,.1)
# ---- shade
def sh(q,sx,sy,al,tn,nm):
    s.put('walk-shade',q.real,q.imag,1,whole=True,pivot=None,z=4,depth=1,name=nm,rate=5,f=lambda t:(lambda h:dict(x=h.real,y=h.imag,sx=sx(t),sy=sy,turn=tn(t)))(creep(t)*k*complex(1,.1)));s.pin(0,0);s.fade(al,.2)
sh(C(850,738),lambda t:6.5,3.3,lambda t:.95,lambda t:-3,'shade')
sh(C(1120,772),lambda t:2.2+2.9*tw(t,OUT)+.4*ss(40,52,t),2.4,lambda t:.85*tw(t,OUT),lambda t:tw(t,STEP)*.6,'shade2')
s.black('dusk',lambda t:.05+.04*noise(t,9,8))
s.finish()
fn=R+'out/quiet-snail-out.scene.json';d=json.load(open(fn))
K=[q for q in d['keys'] if not(re.fullmatch(r'b\d+',q['who']) and 'show' in q)]
for n in range(23):
    last=None
    for q in range(int(L*30)+1):
        v=bool(SEEN(n,q/30))
        if v!=last:last=v;K.append(dict(t=max(0,round(q/30-.004,4)),who=f'b{n}',part='body',show=v,ease='step'))
d['keys']=sorted(K,key=lambda q:q['t']);json.dump(d,open(fn,'w'))

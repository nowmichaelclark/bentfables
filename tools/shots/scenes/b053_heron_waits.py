"""The script of scenes/quiet-heron-waits.scene.json (B-053, B-054). It writes a draft, out/quiet-heron-waits.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os;sys.argv=sys.argv[:1]
from quiet import *
from math import atan2,degrees
L=51;s=Quiet('heron-waits',L);s.kind='../out/quiet'
s.cam=lambda t:(mix(1440,1452,ss(0,L,t)),1080,1.02)
DOT='../assets/toys-night/toys-night.rig.json'
only=lambda *w,al=('body','head'):{p:(lambda t,v=p in w:dict(show=v)) for p in al}
def key(t,P):
    if t<=P[0][0]:return P[0][1]
    for (a,p),(b,q) in zip(P,P[1:]):
        if t<=b:return mix(p,q,ss(a,b,t))
    return P[-1][1]
def fig(nm,which,z,at=(1440,1080),f=None,rate=6,parts={},show=None):
    g=f or (lambda t:{});h=(lambda t:dict(g(t),show=any(a<=t<b for a,b in show))) if show else f
    s.put(which,*at,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=h,rate=rate,parts=parts);s.pin(*at)
# ---- the times: she strikes, her head comes up, the catch, it is gone
TS=21.6;T0=TS+.134;T1=T0+.80;T2=T1+2.0;T3=T2+1.0;T4=T3+.40;T5=T4+.8;T6=T5+.7
TS,T0,T1,T2,T3,T4,T5,T6=[round(x*30)/30 for x in(TS,T0,T1,T2,T3,T4,T5,T6)]
STR=[(T0,T1)];WEED=[(T1,T2)];CAT=[(T2,T3),(T4,T5)];HIGH=[(T3,T4),(T5,T6)];WAIT=[(0,T0),(T6,L+1)]
# ---- the water drifts to us, slowly
fig('background','heron-water',-50,rate=1)
for i in range(3):
    P=5.6;ph=lambda t,i=i:((t/P+i/3)%1)
    fig(f'far{i}','heron-water-far',-49+i,f=lambda t,ph=ph:dict(x=-40+80*ph(t),y=-8+18*ph(t),sx=1.03,sy=1.0),rate=4);s.fade(lambda t,ph=ph:.75*sin(pi*ph(t))**2,.4)
for i in range(2):
    fig(f'near{i}','heron-water-near',-46+i,f=lambda t,i=i:dict(x=8*sin(2*pi*t/5.1+i*2),y=3.5*sin(2*pi*t/4.3+i)),rate=3);s.fade(lambda t,i=i:.42+.3*sin(2*pi*t/(4.7+i)+i*2),.5)
for g in range(6):
    fig(f'spark{g}','heron-sparks',-43,f=lambda t,g=g:dict(x=9*sin(t/2.1+g),y=4*sin(t/1.7+2*g)),rate=2,parts=only(f's{g}',al=[f's{k}' for k in range(6)]))
    s.fade(lambda t,g=g:max(0,.42+.62*noise(t,50+g,.55))*(.55+.45*noise(t,60+g,5)),.2)
# ---- her dark picture on the water, in bands that go to and fro
def shade(nm,which,when,z):
    fig(nm+'0h',which,-60,rate=1)
    for i in range(7):
        y0,y1=1370+i*115,1370+(i+1)*115;am=2.0+1.3*i
        kick=lambda t:1+5*(ss(T0,T0+.4,t)*(1-ss(T0+1,T0+9,t)))
        f=lambda t,i=i,am=am:dict(x=am*kick(t)*(sin(2*pi*(t/2.7-i*.23))*.7+.5*noise(t,80+i,1.1)),show=any(a<=t<b for a,b in when))
        s.put(DOT,1440,y0,1,pivot=None,z=-60,name=f'{nm}{i}h_',f=f,rate=5);s.pin(1440,y0)
        s.put(which,0,0,1,whole=True,pivot=None,z=z,name=f'{nm}{i}',rate=1);s.on(f'{nm}{i}h_/body')
        s.inside([(-200,y0-1),(3000,y0-1),(3000,y1+1),(-200,y1+1)],of=f'{nm}{i}h_');s.fade(.93)
shade('shw','heron-shade-wait',WAIT+CAT+HIGH,-30);shade('shd','heron-shade-weed',WEED,-30);shade('shs','heron-shade-strike',STR,-30)
# ---- she waits. NX, NY: how far the top of the neck is from the pose of the photo. HT: how far the bill points down
still=lambda t:1-ss(TS-4.2,TS-2.6,t)*(1-ss(TS,TS+.1,t))
NX=lambda t:key(t,[(0,0),(6,4),(9.5,-6),(13,-4),(17.6,34),(TS-1.0,38),(TS,40)]) +(70*((t-TS)/.134)**1.3 if TS<t<T0 else 0) if t<T0 else key(t,[(T6,-6),(T6+.5,-26),(T6+1.4,-18),(T6+3.5,-2),(41,2),(46,-6),(L,-4)])
NY=lambda t:key(t,[(0,0),(6,4),(9.5,10),(13,8),(17.6,66),(TS-1.0,74),(TS,76)])+(74*((t-TS)/.134)**1.3 if TS<t<T0 else 0) if t<T0 else key(t,[(T6,-4),(T6+.45,-14),(T6+.9,8),(T6+1.4,-8),(T6+3.5,14),(41,18),(46,2),(L,4)])
HT=lambda t:(key(t,[(0,-2),(5,-1),(6.2,5),(9.8,6),(12.6,3),(17.6,15),(TS-1.0,18),(TS,18)])+(15*(t-TS)/.134 if TS<t<T0 else 0) if t<T0 else key(t,[(T6,8),(T6+.35,-13),(T6+1.5,-12),(T6+2.4,2),(T6+4,5),(37,4),(38.2,-3),(44,-2),(45.5,6),(L,5)])+4.5*sin(2*pi*5.2*(t-34.0))*ss(34.0,34.12,t)*(1-ss(34.3,34.75,t)))
lift=lambda t:1.4*noise(t,3,3.0)*still(t)
YT,YB=318,775;wt=lambda y:(lambda u:u*u*(3-2*u))(min(1,max(0,(YB-y)/(YB-YT))))
def warp(y,t):
    return (NX(t)+lift(t))*wt(y)+10*sin(pi*wt(y))*(-NY(t)/70),NY(t)*wt(y)**.9
FIG='heron-wait';br=lambda t:sin(2*pi*t/3.6)
show=lambda t:any(a<=t<b for a,b in WAIT)
s.put(FIG,1440,1400,1,whole=True,pivot=None,z=0,name='rest',rate=4,parts=dict(head=lambda t:dict(show=False),body=lambda t:dict(show=show(t))));s.pin(1440,1400)
s.inside([(-100,0),(1070,0),(1070,480),(1150,540),(1150,YB+2),(2900,YB+2),(2900,2200),(-100,2200)],of='background')
N=8;XC=1230
for i in range(N):
    a=YT-60 if i==0 else YT+(YB-YT)*i/N;b=YT+(YB-YT)*(i+1)/N
    def f(t,a=max(a,YT),b=b):
        (p,q),(u,v)=warp(a,t),warp(b,t);return dict(x=u,y=v,sy=(b+v-a-q)/(b-a),turn=degrees(atan2(p-u,b-a)),show=show(t))
    nm=f'neck{i}';s.put(DOT,XC,b,1,pivot=None,z=-60,name=nm+'h',f=f,rate=30);s.pin(XC,b)
    s.put(FIG,0,0,1,whole=True,pivot=None,z=10-i,name=nm,rate=1,parts=only('body'));s.on(nm+'h/body')
    xl=1060 if a<500 else 1148;s.inside([(xl,a-14),(1500,a-14),(1500,b+16),(xl,b+16)],of=nm+'h')
J=(1202,318)
s.put(FIG,*J,1,whole=True,pivot=None,z=20,name='head',rate=30,parts=dict(body=lambda t:dict(show=False),head=lambda t:dict(show=show(t))),f=lambda t:(lambda p:dict(x=p[0],y=p[1],turn=HT(t)))(warp(J[1],t)));s.pin(*J)
# ---- the strike, the weed, the catch
FT=(850,1400)
jerk=lambda t,a,k:k*2.718**(-(t-a)*9)*(t>=a)
fig('strike','heron-strike',5,FT,lambda t:dict(turn=0,x=1),30,show=STR)
fig('weed','heron-weed',5,FT,lambda t:dict(turn=jerk(t,T1,4.5)+.35*noise(t,20,1.2)-2.2*ss(T2-.1,T2,t)),15,show=WEED)
fig('catch','heron-catch',5,FT,lambda t:dict(turn=jerk(t,T2,2.2)+jerk(t,T4,-1)+.3*noise(t,21,1)-.8*ss(T3-.07,T3,t)-.8*ss(T5-.07,T5,t)),15,show=CAT)
fig('high','heron-catch-high',5,FT,lambda t:dict(turn=jerk(t,T3,.9)+jerk(t,T5,.9)+.3*noise(t,22,1)+.6*ss(T4-.07,T4,t)),15,show=HIGH)
SP=(1757,1372)
fig('churn','heron-churn',8,SP,rate=1,show=STR)
q=lambda t:t-T0
s.put('heron-splash',*SP,1,whole=True,pivot=None,z=-5,name='splash',rate=30,f=lambda t:dict(sy=(.30+.78*ss(0,.13,q(t)))*(1-.74*ss(.20,.78,q(t))),sx=.86+.14*ss(0,.1,q(t))+.16*ss(.2,.8,q(t)),show=T0<=t<T1+.8));s.pin(*SP);s.fade(lambda t:(1-.45*ss(.42,.8,q(t))-.55*ss(T1-T0,T1-T0+.6,q(t))),.05)
s.finish()
# one pose goes and the next one comes in the same frame
fn=R+'out/quiet-heron-waits.scene.json';d=json.load(open(fn));W=lambda *n:{x:p for x,p in n}
PL={('splash','body'):[(T0,T1+.8)],('churn','body'):STR,('rest','body'):WAIT,('head','head'):WAIT,('strike','body'):STR,('weed','body'):WEED,('catch','body'):CAT,('high','body'):HIGH}
for i in range(N):PL[f'neck{i}h','body']=WAIT
for n,w in(('shw',WAIT+CAT+HIGH),('shd',WEED),('shs',STR)):
    for i in range(7):PL[f'{n}{i}h_','body']=w
K=[]
for k in d['keys']:
    if (k['who'],k.get('part')) in PL and 'show' in k:
        k={a:b for a,b in k.items() if a!='show'}
        if not set(k)&{'turn','move','scale'}:continue
    K.append(k)
for (w,p),when in PL.items():
    see=lambda t:any(a<=t+1e-6<b for a,b in when);last=None
    for t in sorted({0}|{a for ab in when for a in ab if 0<=a<=L}):
        if see(t)!=last:last=see(t);K.append(dict(t=max(0,round(t-.004,4)),who=w,part=p,show=last,ease='step'))
d['keys']=sorted(K,key=lambda k:k['t']);json.dump(d,open(fn,'w'))

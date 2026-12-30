"""The script of scenes/quiet-frog-calls.scene.json (B-053, B-054). It writes a draft, out/quiet-frog-calls.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os;sys.argv=sys.argv[:1]
from quiet import *
L=49;s=Quiet('frog-calls',L);s.kind='../out/quiet';RQ=random.Random(3)
s.cam=lambda t:(1549,1052,1.1)
DOT='../assets/toys-night/toys-night.rig.json'
def fig(nm,which,z,f=None,rate=1,at=(1440,1080)):
    s.put(which,*at,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate);s.pin(*at)
fig('background','treefrog-place',-50)
fig('wet','treefrog-wet',-40,lambda t:dict(x=2.5*sin(t/2.3),y=3*sin(t/1.7)),2);s.fade(lambda t:.46+.34*sin(2*pi*t/4.1)+.2*noise(t,1,1.1),.3)
for i in range(3):   # the light plays on the wet bark, not all of it at once
    s.put(DOT,1440,1080,1,pivot=None,z=-60,name=f'wet{i}h',rate=4,f=lambda t,i=i:dict(y=-500+((t*(26+9*i)+i*430)%1300),x=60*i+(t*(26+9*i)+i*430)%1300*.22));s.pin(1440,1080)
    X=250+260*i
    fig(f'wet{i}','treefrog-wet',-39);s.inside([(X+130*cos(q/16*2*pi),900+250*sin(q/16*2*pi)) for q in range(16)],of=f'wet{i}h');s.fade(lambda t,i=i:1.0*sin(pi*(((t*(26+9*i)+i*430)%1300)/1300)),.4)
# ---- the calls: (start, how long it sings, how full)
CALL=[(6.6,.85,1),(11.0,.95,1),(15.2,.80,1),(30.6,.22,.55),(33.0,.90,1),(37.2,1.0,1),(41.3,.75,1)]
STEPS=(0,.05,.1,.2,.32,.45,.58,.7,.82,.91,1)
def full(t):
    v=0
    for a,h,k in CALL:
        if a-.9<t<a+h+2.4:
            u=.17*ss(a-.9,a-.25,t)
            if t>=a:u=mix(.17,1,ss(a,a+.17,t))
            if a+.13<t<a+h:u=.95+.05*(1 if int(round(t*30))%2 else -1)*(1 if t>a+.2 else .3)-.04*((t-a)/h)
            if t>=a+h:u=mix(.9,.24,ss(a+h,a+h+.34,t))*(1-ss(a+h+.5,a+h+2.2,t))
            v=max(v,k*u)
    # between the calls the skin under the chin goes up and down
    br=(.045+.045*sin(2*pi*1.35*t+.8*sin(t)))*(.55+.45*sin(2*pi*t/5.7+1))
    return max(v,min(1,v*.98+br*(1-min(1,4*v))))
idx=lambda t:min(range(11),key=lambda i:abs(STEPS[i]-full(t)))
F=round(L*30);S_=[idx(k/30) for k in range(F+1)]
for i in range(11):fig(f'frog{i}',f'treefrog-{i}',10)
# ---- the eye: the lower lid comes up
EY=(1620,568);R1=88
BL=[(2.9,.10),(9.2,.08),(14.0,.07),(19.6,.25),(26.4,.10),(31.9,.08),(36.0,.07),(40.2,.08),(45.4,.5)]
lid=lambda t:max([0]+[ss(a,a+.10,t)*(1-ss(a+.10+h,a+.27+h,t)) for a,h in BL])
s.put(DOT,EY[0],EY[1]+R1,1,pivot=None,z=-60,name='lidh',rate=30,f=lambda t:dict(sy=max(.02,lid(t))));s.pin(EY[0],EY[1]+R1)
s.put('treefrog-0',EY[0],EY[1],1,whole=True,pivot=None,z=12,depth=1,name='lid',rate=30,f=lambda t:dict(show=lid(t)>.03));s.pin(EY[0]-52,EY[1]+262)
s.inside([(EY[0]+(R1-2)*cos(q/24*2*pi),EY[1]+(R1-2)*sin(q/24*2*pi)) for q in range(24)],of='lidh')
# ---- the drop at the tip of the leaf lets go
DT=(2711,1473);TD=24.2
drop=lambda t:t-TD
fig('drop','treefrog-drop',20,lambda t:dict(y=(9*ss(TD-1.6,TD,t) if t<TD else 9+2600*drop(t)**2),sy=1+.10*ss(TD-1.6,TD,t)-.18*ss(TD,TD+.1,t),sx=1-.04*ss(TD-1.6,TD,t),show=TD-1.7<t<TD+.75),30,at=(DT[0],DT[1]-60))
# less water stays at the tip, and it gathers again
for n,(k,o) in enumerate(((1,.35),(.86,.45),(.72,.6),(.58,1))):
    s.put('treefrog-place',1440,1080,1,whole=True,pivot=None,z=15,depth=1,name=f'tip{n}',f=lambda t:dict(x=110),rate=1);s.pin(1440,1080)
    s.inside([(2729+44*k*cos(q/20*2*pi),1568+70*k*sin(q/20*2*pi)) for q in range(20)],of='background');s.fade(lambda t,o=o:0 if t<TD else o*ss(TD,TD+.1,t)*(1-ss(TD+4,TD+20,t)),.1)
s.finish()
fn=R+'out/quiet-frog-calls.scene.json';d=json.load(open(fn));d['keys']=[k for k in d['keys'] if not(k['who'].startswith('frog') and 'show' in k)]
for i in range(11):
    last=None
    for k in range(F+1):
        v=S_[k]==i
        if v!=last:last=v;d['keys'].append(dict(t=max(0,round(k/30-.004,4)),who=f'frog{i}',part='body',show=v,ease='step'))
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'))

import os,sys;from pathlib import Path;R0=Path(__file__).resolve().parents[4];S0=str(R0/'tools/shots/scenes/parts_b053')+'/';sys.path[:0]=[str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import json,sys,subprocess
from math import sin,pi
pass
from quiet import noise,ss
F=str(R0)+'/out/quiet-owl-moon.scene.json'
d=json.loads(subprocess.run(['git','show','origin/main:scenes/quiet-owl-moon.scene.json'],capture_output=True,text=True,cwd=str(R0)).stdout);C=d['cast'];K=d['keys']
for m in C:
    n=m['name']
    if n.startswith('cloud') or n.startswith('thick'):
        i=int(n[5:]);m['rig']='../assets/fog-ground/fog-ground.rig.json';m['pin']=[1500,224];x,y=m['scale'];t=n[0]=='t'
        m['scale']=[round(x*(.50 if t else .62+.1*(i%3)),4),round(y*(1.15 if t else .55+.22*(i%4)),4)];m['turn']=round((i*37%9-4)*.9,1)
    if n in('pines-far','pines-near'):pass
old={k['who'] for k in K}
b=next(i for i,m in enumerate(C) if m['name']=='background')
C.insert(b+1,dict(name='dim-stars',rig='../assets/photo-pine-edge/photo-pine-edge.rig.json',at=[1440,1080],scale=[30,14.5],z=-49,pin=[156,988],depth=0));K.append(dict(t=0,who='dim-stars',fade=.42,ease='step'))
G=lambda t:sum(k*ss(a,p,t)*(1-ss(p,e,t)) for a,p,e,k in((3,5,10,.7),(20,22.5,29,1),(43,46,52,.9),(63,66,73,.8)))
for n,x,y,k,z,sg,ph in(('twig-left',1822,235,.34,4,-1,0),('twig-right',1930,905,.36,4,1,2.1)):
    C.append(dict(name=n,rig='../assets/hemlock-twig/hemlock-twig.rig.json',at=[x,y],scale=[sg*k,k],z=z,pin=[20,770]))
    f=lambda t:sg*((9 if sg>0 else 3)+1.1*noise(t,40+ph,2.2)+G(t)*(3.2*sin(2*pi*.62*t+ph)+1.8));g=lambda t:max(-3,min(3,.6*noise(t,50+ph,1.4)+G(t-.15)*1.9*sin(2*pi*.62*(t-.15)+ph)))
    for j in range(int(76*8)+1):
        t=j/8;e='linear' if j else 'step';K.append(dict(t=t,who=n,turn=round(f(t),2),ease=e));K.append(dict(t=t,who=n,part='twig',turn=round(g(t),2),ease=e))
K.sort(key=lambda k:k['t']);json.dump(d,open(F,'w'))
print('ok')

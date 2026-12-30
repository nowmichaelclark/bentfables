import os,sys;from pathlib import Path;HERE=Path(__file__).resolve().parent;ROOT=str(HERE.parents[3])+'/';sys.path.insert(0,ROOT+'tools/shots');os.environ['AGAIN']='1';(HERE.parents[3]/'out').mkdir(exist_ok=True)
import json,math,os,sys
from bisect import bisect_right
R=ROOT
import subprocess
old_=lambda c,n:json.loads(subprocess.run(['git','show',f'{c}:scenes/{n}.scene.json'],capture_output=True,text=True,cwd=R,check=True).stdout)   # an older state of a scene, from git
old=old_('ee0936a6','quiet-mephitis');ow=old_('fd665795','quiet-mephitis-walk');w=json.load(open(R+'scenes/quiet-mephitis-walk.scene.json'))
E0,A,B=60.0,73.0,100.0;L=150
WN={c['name'] for c in ow['cast']};D=[c for c in old['cast'] if c['name'] not in WN and not c['name'].startswith(('z-w4','si'))]
N={c['name'] for c in D};K=[k for k in old['keys'] if k['who'] in N]
CH=('move','scale','turn','fade')
by={};rest=[]
for k in K:
    r={a:b for a,b in k.items() if a not in CH}
    for c in CH:
        if c in k:by.setdefault((k['who'],k.get('part'),c),[]).append((k['t'],k[c],k.get('ease','step')))
    if 'show' in k:rest.append({a:b for a,b in k.items() if a not in CH})
def val(ks,t):
    i=bisect_right([k[0] for k in ks],t+1e-6)-1
    if i<0:return ks[0][1]
    if i+1>=len(ks) or ks[i+1][2]=='step':return ks[i][1]
    a,b=ks[i],ks[i+1];u=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1;u=u*u*(3-2*u) if b[2]=='inout' else u
    p,q=a[1],b[1]
    if isinstance(p,list) or isinstance(q,list):
        p=p if isinstance(p,list) else [p,p];q=q if isinstance(q,list) else [q,q];return [round(x+(y-x)*u,4) for x,y in zip(p,q)]
    return round(p+(q-p)*u,4)
BREATH=lambda t:.5*(1-math.cos(2*math.pi*(t-48)/3.5+.5*math.sin(t/5)))*min(1,max(0,(t-A)/2.5))
out=[]
for (who,part,c),ks in by.items():
    ks.sort(key=lambda k:k[0]);first=who[0]=='p' and not who.startswith('pbank_')
    prof=who.startswith('p') ; F_=[]
    put=lambda t,v,e:F_.append(dict({'t':round(t,4),'who':who,c:v,'ease':e},**({'part':part} if part else {})))
    if prof:
        for t,v,e in ks:
            if who.startswith('pleaf') and c in('move','turn','scale') and t>B+.01:continue   # life only in her
            put(t,v,e)
    else:
        lidlike=c=='fade' and who=='lids'
        for t,v,e in ks:
            if t<=60.0001 or lidlike or (c=='fade' and t<72 and v==0):put(t,v,e)   # the far view stands still
        if not lidlike:
            near=val(ks,86.6)
            base=val(ks,85.0) if False else near
            if who in [f'her{i}' for i in range(7)]+['lids','nose1','nose2'] and c=='scale':
                old_g=.5*(1-math.cos(2*math.pi*(86.6-48)/3.5+.5*math.sin(86.6/5)))*1
                b=[near[0]/(1+.006*old_g),near[1]/(1+.016*old_g)]
                put(A,[round(b[0],5),round(b[1],5)],'step')
                for q in range(1,int((B-A)*10)+1):
                    t=A+q/10;g=BREATH(t);put(t-.0001 if t>=B else t,[round(b[0]*(1+.006*g),5),round(b[1]*(1+.016*g),5)],'linear')
            else:
                put(A,near,'step')
                if who.startswith(('her','nose')) or c=='fade':
                    for t,v,e in ks:
                        if t>86.7:put(t,v,e)
    out+=F_
out+=rest
add=[]
for c in w['cast']:add.append(dict(t=A,who=c['name'],fade=0,ease='step'))   # the far view is the last picture of the walk
wk=[k for k in w['keys'] if not('fade' in k and k['fade']==0 and k['t']>59.9)]
# the eye: it does not move. The cuts are plain. Far view, face in profile, near view, whole body in profile
CAM=[(0,1440,1080,1.0),(60,1440,1080,1.0),(73.0,560,1175,2.95),(94.0,1238,1120,1.18),(118.0,1440,1080,1.0)]
cam=[dict(t=t,at=[x,y],zoom=z,ease='step') for t,x,y,z in CAM]
DARK=float(os.environ.get('DARK','.5'))
for k in out:
    if k['who'] in('pale','pmist2') and 'fade' in k:k['fade']=0
D.append(dict(name='pdark',rig='../assets/walk-dark/walk-dark.rig.json',at=[1440,1080],scale=[600,500],z=-43,depth=0));out+=[dict(t=0,who='pdark',fade=0,ease='step'),dict(t=B,who='pdark',fade=DARK,ease='step')]
exec(open(HERE/'film_ground.py').read())
# ---- the order of the shots: (from, to, the time in the first order)
SEG=[(73.0,94.0,100.0),(94.0,118.0,73.0),(118.0,150.0,118.0)]
lanes={};new=[]
for k in out:
    for c in CH+('show',):
        if c in k:lanes.setdefault((k['who'],k.get('part'),c),[]).append((k['t'],k[c],k.get('ease','step')))
for (who,part,c),ks in lanes.items():
    ks.sort(key=lambda k:k[0]);P=dict({'who':who},**({'part':part} if part else {}));last=None
    def st(x):
        if c!='show':return val(ks,x)
        q=[v for a,v,_ in ks if a<=x+1e-6];return q[-1] if q else ks[0][1]
    if c=='fade':new.append(dict(P,t=0,fade=0 if who!='x' else 1,ease='step'));last=0
    for a,b,o in SEG:
        v=st(o+(.0 if c!='fade' else .001))
        if v!=last:new.append(dict(P,t=a,**{c:v},ease='step'));last=v
        for i,(t,v,e) in enumerate(ks):
            if o+.0011<t<o+(b-a)-.012:
                if v==last and (i+1>=len(ks) or ks[i+1][1]==v) and e!='step':continue
                if e!='step' and last is not None and i and ks[i-1][0]<t and last==ks[i-1][1] and ks[i-1][0]>o:pass
                new.append(dict(P,t=round(t-o+a,4),**{c:v},ease=e));last=v
        nx=[k for k in ks if k[0]>=o+(b-a)-.012]
        if nx and nx[0][2]!='step' and c!='show':
            v=st(o+(b-a)-.012)
            if v!=last:new.append(dict(P,t=round(b-.012,4),**{c:v},ease=nx[0][2]));last=v
out=new
f={k:v for k,v in old.items() if k not in('cast','keys','camera')};f['camera']=cam;f['cast']=w['cast']+D;f['keys']=sorted(wk+add+out,key=lambda k:(k['t'],0))
assert not {c['name'] for c in w['cast']}&N
rows=[f' {json.dumps(a)}: {json.dumps(b)}' for a,b in f.items() if a not in('camera','cast','keys')]
rows+=[f' "{n}": [\n  '+',\n  '.join(map(json.dumps,f[n]))+'\n ]' for n in('camera','cast','keys')]
fo=R+'out/quiet-mephitis.scene.json';open(fo,'w').write('{\n'+',\n'.join(rows)+'\n}\n');print(len(f['cast']),len(f['keys']),os.path.getsize(fo)//1024,'KB')

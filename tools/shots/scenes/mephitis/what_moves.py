import json,sys;from pathlib import Path
from bisect import bisect_right
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[4]/'scenes/quiet-mephitis.scene.json'));L={}
for k in d['keys']:
    for c in('move','scale','turn'):
        if c in k:L.setdefault((k['who'],k.get('part'),c),[]).append((k['t'],k[c],k['ease']))
def val(ks,t):
    i=bisect_right([k[0] for k in ks],t)-1
    if i<0:return ks[0][1]
    if i+1>=len(ks) or ks[i+1][2]=='step':return ks[i][1]
    a,b=ks[i],ks[i+1];u=(t-a[0])/(b[0]-a[0]);f=lambda v:v if isinstance(v,list) else [v]
    return [round(p+(q-p)*u,4) for p,q in zip(f(a[1]),f(b[1]))]
for a,b in((0,12.95),(26.25,28.95),(59.02,72.9),(73.1,93.9),(94.1,117.9),(118.1,150)):
    m={}
    for (w,p,c),ks in L.items():
        ks.sort(key=lambda k:k[0]);V=[val(ks,a+(b-a)*i/40) for i in range(41)];V=[v if isinstance(v,list) else [v] for v in V];z=max(max(x)-min(x) for x in zip(*V))
        if z>.0002:m[w]=(c,round(z,3))
    print((a,b),'moving:',len(m),dict(list(m.items())[:14]))

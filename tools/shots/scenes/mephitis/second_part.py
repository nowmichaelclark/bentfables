import os,sys;from pathlib import Path;HERE=Path(__file__).resolve().parent;ROOT=str(HERE.parents[3])+'/';sys.path.insert(0,ROOT+'tools/shots');os.environ['AGAIN']='1';(HERE.parents[3]/'out').mkdir(exist_ok=True)
exec(open(HERE/'world.py').read())
ZS=5.83;XS=1.3846;S60=6.02;DN=ZS/6.6
A0,CUT,L=60,100,150
NAME=os.environ.get('NAME','mephitis-draft')
import math
s=Quiet(NAME,L-A0);s.kind='../out/quiet'
def cam(T):
    t=T+A0
    if t<CUT:return 1440,1080,1
    z=exp(key(t,[(108,0),(130.5,log(2.25)),(132.0,log(2.25)),(132.45,log(2.08)),(135.4,log(2.08)),(144,log(2.95))]))
    u=log(z)/log(2.95);j=0 if t<132 else 9*exp(-(t-132)*3.2)*sin((t-132)*15)
    return mix(1440,560,ss(0,1,u)**.8),mix(1080,1175,u)+j,z
s.cam=cam
U=lambda t:key(t,[(72,0),(86,1)])
CREST=1.6-555*ZS/F
def eye(t):
    u=U(t);D=exp(mix(log(ZS),log(DN),u));h=mix(1.6,.61,u**.8)
    X=mix(2010,1560,ss(0,1,u));Y=mix(1455,1420,u);a=(1-ss(66,72,t))*ss(60,62,t)
    x=XS-(X-1440)*D/F+.004*sin((t-60)*.5)*a
    return x,h,Y-F*(h-CREST)/D,ZS-D          # to the side, height, horizon in the picture, way gone
def at(t,X,Z):
    x,h,H,g=eye(t);d=max(.12,Z-g);return 1440+(X-x)*F/d,H+F*(h-ground(Z))/d,F/d
def hill(X,Z):
    """low rises and hollows, in metres. Flat where she lies"""
    q=min(1,max(0,(abs(X-1.64)-1.9)/1.5)) if 6.2<Z<8.6 else min(1,abs(X-1.64)/9+min(abs(Z-6.2),abs(Z-8.6))/1.2);q*=1-min(1,max(0,(Z-15)/8))
    return q*(.085*sin(.95*X+1.7*Z)+.06*sin(1.9*X-1.1*Z+1.2))
def seen(X0,X1,Z):
    """the times at which something from X0 to X1 (metres) at Z is in the picture"""
    T=[q/5 for q in range(A0*5,CUT*5+1) if Z-eye(q/5)[3]>.36 and at(q/5,X1,Z)[0]>-60 and at(q/5,X0,Z)[0]<2940];return (min(T),max(T)) if T else None
n_=0
def fig(nm,rig,z,pin,X,Z,ppm,flip=1,rate=6,f=None,fy=1,span=None,to=CUT,al=1):
    w=seen(X-span,X+span,Z) if span else (A0,CUT)
    if not w:return False
    lo=max(A0,w[0]-.25);hi=min(to,w[1]+.25)
    def g(t):
        T=min(max(t+A0,lo),hi);x,y,k=at(T,X,Z);d=f(t+A0) if f else {}
        return dict(x=x+d.get('x',0)*k,y=y+d.get('y',0)*k,sx=k/ppm*flip*d.get('sx',1),sy=k/ppm*fy*d.get('sy',1),turn=d.get('turn',0))
    s.put(rig,0,0,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=g,rate=rate);s.pin(*pin)
    s.fade(lambda t:al if lo-1e-3<=t+A0<hi-1e-3 else 0,.05);return True
# ==== 60-100: the last place of the walk, taken over as it stands at 60.0 s
END=eye(90)[3];rr=random.Random(5)
w=json.load(open(R+'scenes/quiet-mephitis-walk.scene.json'));ST_={}
for q in w['keys']:
    if q['t']<=A0-.02 and q.get('part')=='leaf' and 'turn' in q:ST_.setdefault(q['who'],{})['leaf']=q['turn']
    if q['t']<=A0-.02 and 'part' not in q:
        for c in('move','scale','fade','turn'):
            if c in q:ST_.setdefault(q['who'],{})[c]=q[c]
ROWZ=[];ROWH=[];LEAFT={}
def thing(nm,rig,z,X,hh,d0,kx,ky,turn=0,run=False,al=1,low=0,rate=6):
    """X, hh: metres to the side and up. d0: metres from the eye at 60.0 s. kx, ky: size at one metre. low: it rises from there"""
    T0=[q/10 for q in range(A0*10,CUT*10+1)];out=min([q for q in T0 if d0-eye(q)[3]<.36] or [CUT])
    def g(t):
        T=min(t+A0,out,CUT);x,h,H,way=eye(T);d=max(.12,d0-way);m=F/d
        return dict(x=1440+(X-x)*m,y=H+(h-hh+low*(1-ss(0,.8,U(T))))*m,sx=kx*m,sy=ky*m,turn=turn)
    s.put(rig,0,0,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=g,rate=rate);s.pin(0,0)
    if run:s.run(0)
    s.fade(lambda t:al if t+A0<out-1e-3 else 0,.05)
for c in w['cast']:
    n=c['name'];q=ST_.get(n,{});rig=c['rig'].split('/')[2]
    if q.get('fade',1)<=0 or n.startswith('mephitis') or '4' not in n[:3]:continue
    x,y=q['move'];sc=q['scale'];sc=sc if isinstance(sc,list) else [sc,sc];z=c['z'];al=q.get('fade',1)
    if n=='b4':
        s.put(rig,0,0,1,whole=True,pivot=None,z=z,depth=1,name='z-'+n,f=lambda t,x=x,y=y,sc=sc:(lambda e:dict(x=x-e[0]*F/(18-e[3]),y=e[2]+(e[1]-1.6)*F/(18-e[3])+(y-900)+230*ss(0,1,U(min(t+A0,CUT))),sx=sc[0]*18/(18-e[3]),sy=sc[1]*18/(18-e[3])))(eye(min(t+A0,CUT))),rate=6);s.pin(0,0);s.fade(lambda t:1 if t+A0<CUT-1e-3 else 0,.05);continue
    if n[0]=='m':
        s.put(rig,0,0,1,whole=True,pivot=None,z=z,depth=1,name='z-'+n,f=lambda t,x=x,y=y,sc=sc,z=z:dict(x=x-eye(min(t+A0,CUT))[0]*F/(-z/100),y=eye(min(t+A0,CUT))[2]+y-900,sx=sc[0],sy=sc[1]),rate=6);s.pin(0,0)
        if 'run' in c:s.run(0)
        s.fade(lambda t,al=al:al if t+A0<CUT-1e-3 else 0,.05);continue
    d0=-z/100+{'d':.5,'w':.35,'q':-.2}.get(n[0],0)-S60
    if n[0]=='t' and x<-1200:continue
    if n[0]=='r':ROWZ.append(d0);ROWH.append(1.6-(y-900)*d0/F)
    if 'leaf' in q:LEAFT['z-'+n]=q['leaf']
    thing('z-'+n,rig,z,(x-1440)*d0/F,1.6-(y-900)*d0/F,d0,sc[0]*d0/F,sc[1]*d0/F,q.get('turn',c.get('turn',0)),'run' in c,al)
for nm_,z,pin,x,y,k_ in (('mephitis-shade',-1187,(880,1120),2010,1455,.21875),('mephitis-hem',-1185,(1024,970),2050,1427,.235)):
    d0=ZS;X,hh=(x-1440)*d0/F,1.6-(y-900)*d0/F
    s.put(nm_,0,0,1,whole=True,pivot=None,z=z,depth=1,name='z-'+nm_,f=lambda t,X=X,hh=hh,k_=k_:(lambda e:dict(x=1440+(X-e[0])*F/(ZS-e[3]),y=e[2]+F*(e[1]-hh)/(ZS-e[3]),sx=k_*ZS/(ZS-e[3]),sy=k_*ZS/(ZS-e[3])))(eye(min(t+A0,CUT))),rate=6);s.pin(*pin)
    s.fade((lambda t:1 if t+A0<CUT-1e-3 else 0) if 'shade' in nm_ else (lambda t:1-ss(72.5,77,t+A0)),.1)
print('taken over:',len(s.cast),'rows at',[round(q,2) for q in ROWZ])
for j,d in enumerate((.46,.60,.70,.79,.86,.95,1.07,1.21,1.36,1.52,1.80,2.0,2.25,2.55,3.25,3.75,5.0)):
    d0=END+d;front=max(q for q in ROWZ if q<d0);kind='near' if d<2.1 else 'wide';ppm=KINDS[kind][0]
    hh=sum((h1+(h2-h1)*(d0-a_)/(b_-a_)) for a_,b_,h1,h2 in zip(ROWZ,ROWZ[1:],ROWH,ROWH[1:]) if a_<=d0<b_);fl=rr.choice((1,-1));z_=-round((d0+S60)*100);lo=1.45*(d0/front-1)+.08
    if kind=='wide':thing(f'row{j}',f'bank-wide-{1+j%2}',z_,rr.uniform(-1,1),hh,d0,fl/ppm,1/ppm,run=True,low=lo);continue
    off=1.34+rr.uniform(-.5,.5)                # plain copies near her, no mirrored ones. Beyond them a wide bank goes on
    thing(f'row{j}w',f'bank-wide-{1+j%2}',z_-1,rr.uniform(-1,1),hh-.03,d0+.01,fl/1000,1/1000,run=True,low=lo)
    for q in ((-1,0,1) if d<1.0 else (-2,-1,0,1,2)):thing(f'row{j}n{q+2}',f'bank-near-{1+j%2}',z_,off+q,hh+(.075 if .75<d<.9 else 0),d0,fl/ppm,1/ppm,low=lo)
TW_=1600;SP=F/(ZS*.21875);zs=-1186
br=lambda t:.5-.5*sin(2*pi*(t-48)/3.5+.5*sin(t/5))
BREATH=lambda t:.5*(1-cos(2*pi*(t-48)/3.5+.5*sin(t/5)))*ss(82,86,t)
for i in range(7):fig(f'her{i}',f'mephitis-{i}',zs+1,(880,1120),XS,ZS,SP,rate=12,f=lambda t:dict(y=-CREST,sy=1+.016*BREATH(t),sx=1+.006*BREATH(t)))
BL=[(70.6,.10),(79.6,.12),(92.0,.10),(92.45,.10),(98.1,.16)]
lid=lambda t:max([0]+[ss(a,a+.07,t)*(1-ss(a+.07+h,a+.2+h,t)) for a,h in BL])
fig('lids','mephitis-lids',zs+3,(880,1120),XS,ZS,SP,rate=12,f=lambda t:dict(y=-CREST,sy=1+.016*BREATH(t),sx=1+.006*BREATH(t)));s.fade(lambda t:lid(t+A0),.0334)
NO=[(75.4,.5),(84.6,.35),(88.1,.6),(96.8,.4)]
nose=lambda t:next((1+int((t-a)*9)%2 for a,h in NO if a<=t<a+h),0)
for i in(1,2):fig(f'nose{i}',f'mephitis-nose-{i}',zs+2,(880,1120),XS,ZS,SP,rate=12,f=lambda t:dict(y=-CREST,sy=1+.016*BREATH(t),sx=1+.006*BREATH(t)))
# ---- the leaves beside her move a little, twice
BEAT=((0,1),(.36,.55),(.80,.9),(1.18,.5))
stir=lambda t,w,d:sum(a*2.718**(-(t-w-b-d)*4.6)*sin(min(pi,(t-w-b-d)*2*pi*1.6)) for b,a in BEAT if t>w+b+d)
for j,(X,dz,n,r,am,k) in enumerate(((-.29,-.03,1,28,24,.75),(-.22,-.07,2,200,30,.75),(-.35,-.09,4,-40,26,.9),(-.15,-.10,3,95,18,.7))):
    v=lambda t,j=j:stir(t,94.0,.05*j)
    fig(f'stir{j}',f'bank-leaf-{n}',zs+8+j,(0,0),XS+X,ZS+dz,3000/k,f=lambda t,v=v,r=r,am=am,j=j:dict(turn=r+am*v(t)*(1 if j%2 else -1),y=-.20-.020*v(t),x=.004*v(t),sy=.62+.22*v(t)),rate=15);s.fade(lambda t:ss(73,76,t+A0) if t+A0<CUT-1e-3 else 0,.2)
for j,(X,d,n,r_,k) in enumerate(((-.24,.50,1,25,1.0),(.27,.52,2,-50,1.0),(.05,.46,3,100,.9))):
    fig(f'near{j}',f'soft-leaf-{n}',-round((END+d+S60)*100)+2,(0,0),1.42+X,END+d,1500/k,f=lambda t,r_=r_:dict(y=-.17,turn=r_,sy=.55));s.fade(lambda t:ss(73,76,t+A0) if t+A0<CUT-1e-3 else 0,.2)
# ---- two late leaves come down
for j,(X,Z_,n,r,t0,dur) in enumerate(((.10,4.7,3,20,62.6,5.4),(2.25,5.3,1,140,63.9,5.8))):
    v=lambda t,t0=t0,dur=dur:max(0,min(1,(t-t0)/dur))
    top=1.6+900/F*Z_+.25
    fig(f'late{j}',f'bank-leaf-{n}',-round((Z_+S60)*100)+4,(0,0),X,Z_,3000/1.15,f=lambda t,v=v,j=j,top=top,r=r:(lambda u:dict(x=.42*u+.16*sin(2.0*t+j*2)*(1-ss(.93,1,u)),y=-.16-top*(1-u),turn=r+38*sin(1.5*t+j)*(1-ss(.93,1,u)),sy=.5+.4*abs(sin(1.9*t+j))*(1-ss(.9,1,u))))(v(t)),rate=12)
# ==== 100-150: her profile, near
def pr(nm,rig,x,y,k,z,D,flip=1,al=1,fy=1):
    a=(1440,1080)          # placed in the picture of 100 s
    s.put(rig,1440+(x-1440),1080+(y-1080),1,whole=True,pivot=None,z=z,depth=D,name=nm,f=lambda t:dict(sx=k*flip,sy=k*fy),rate=1);s.pin(0,0)
    s.fade(lambda t:al if t+A0>CUT-1e-3 else 0,.05)
for nm_ in('pwoodh','pwood'):
    s.put('soft-wood',1500,1290,5.0,whole=True,pivot=None,z=-70,depth=.2,name=nm_,rate=1);s.pin(0,0);s.fade((lambda t:.75 if t+A0>CUT-1e-3 else 0) if nm_=='pwood' else 0,.05)
s.inside([(-900,-800),(900,-800),(900,-35),(-900,-35)],of='pwoodh')
def ptree(nm,k,x,y,w,z,D,lean,fl):
    s.put(f'soft-tree-{k}',x,y,1,whole=True,pivot=None,z=z,depth=D,name=nm,f=lambda t:dict(sx=w*fl,sy=max(w,1.15)*1.7,turn=lean),rate=1);s.pin(0,0);s.fade(lambda t:1 if t+A0>CUT-1e-3 else 0,.05)
q=0
for x0,k,w,lay_ in((-420,'168',.9,0),(345,'467',1.25,1),(1290,'168',1.35,1),(1950,'467',1.0,0),(2390,'262',1.3,1),(2790,'467',.8,0),(3060,'168',1.1,0),(3300,'25',.8,0)):
    ptree(f'ptree{q}',k,x0,1262+46*lay_,w,(-60 if not lay_ else -47)+0,.30 if not lay_ else .45,rr.uniform(-3.5,3.5)*(1 if w<.9 else .4),rr.choice((1,-1)));q+=1
for i,(y,o) in enumerate(((1190,.6),(1235,.55),(1290,.4))):
    s.put('walk-mist',1440,y-40,1,whole=True,pivot=None,z=(-49,-43,-39)[i],depth=(.32,.47,.6)[i],name=f'pmist{i}',f=lambda t:dict(sx=520,sy=12),rate=1);s.pin(0,0);s.fade(lambda t,o=o:o if t+A0>CUT-1e-3 else 0,.05)
s.put('../assets/bg-old-paper/bg-quiet.rig.json',1440,1080,1,pivot=None,z=-41,depth=0,name='pale',f=lambda t:dict(sx=1.4,sy=1.4),rate=1);s.pin(1440,1080);s.fade(lambda t:.16 if t+A0>CUT-1e-3 else 0,.05)
BANK=[('far',1215,.9,-42,.5),('mid',1262,.36,-38,.62),('mid',1320,.52,-36,.72),('near',1400,.26,-34,.84),('near',1470,.34,-32,.93),
      ('near',1585,.40,30,1.03),('near',1700,.50,32,1.10),('near',1850,.64,34,1.2),('near',2060,.84,36,1.34),('near',2200,.96,37,1.42),('near',2350,1.1,38,1.5),('near',2480,1.2,39,1.56)]
for i,(kind,y,k,z,D) in enumerate(BANK):
    w=3000*k;off=rr.uniform(0,1) if i not in(8,10) else {8:.35,10:.8}[i];c=int(2600/w)+1
    for q in range(-c,c+1):
        x=1440+(q+off)*w
        if abs(x-1440)<2600+w/2:pr(f'pbank{i}-{q+c}',f'bank-{kind}-{1+i%2}',x,y,k,z,D)
pl=[(1655,1405,2,.62,-14,29,0),(1530,1440,1,.60,60,29,0),(1850,1440,3,.60,-60,29,0),(2280,1420,1,.62,200,29,0),(2420,1450,2,.6,30,29,0),(1080,1425,1,.62,170,29,0),(1220,1450,3,.55,80,29,0),
    (640,1400,1,.62,8,29,0),(745,1425,3,.60,-35,29,0),(545,1440,2,.58,150,29,0),
    (300,1425,1,.52,20,31,1),(400,1440,4,.66,-50,31,1),(480,1455,2,.50,190,31,1),(215,1450,3,.50,100,31,.7)]
for j,(x,y,n,k,r,z,am) in enumerate(pl):
    v=lambda t,j=j,am=am:am*stir(t+A0,118.0,.05*j)
    s.put(f'bank-leaf-{n}',x,y,1,whole=True,pivot=None,z=int(z*1) if z<30 else 31,depth=1 if z<30 else 1.05,name=f'pleaf{j}',f=lambda t,v=v,k=k,r=r,j=j:dict(sx=k,sy=k*((.66 if am else .85)+.24*v(t)),turn=r+26*v(t)*(1 if j%2 else -1),y=-30*v(t),x=5*v(t)),rate=15 if am else 1);s.pin(0,0);s.fade(lambda t:1 if t+A0>CUT-1e-3 else 0,.05)
s.finish()
# ---- her figure of the profile, with its fur, lids and light, from quiet-skunk-oaks
fn=R+f'out/{"quiet-"+NAME}.scene.json';d=json.load(open(fn));o=json.load(open(R+'scenes/quiet-skunk-oaks.scene.json'))
TAKE=[c for c in o['cast'] if c['name']=='skunk' or c['name'].startswith(('h-','fur-','no-tooth','rim','ball','glow','spark','lid','lash'))]
nm={c['name']:'p-'+c['name'] for c in TAKE};C0=CUT-A0
for c in TAKE:
    c=json.loads(json.dumps(c));c['name']=nm[c['name']];c['z']=c['z'] if c['z']>1 else 1
    if 'on' in c:c['on']='p-'+c['on']
    if c.get('inside',{}).get('of') in nm:c['inside']['of']=nm[c['inside']['of']]
    d['cast'].append(c)
K=d['keys']
for n_,v_ in LEAFT.items():K.append(dict(t=0,who=n_,part='leaf',turn=v_,ease='step'))
who={f'her{i}' for i in range(7)}|{'nose1','nose2'};K[:]=[q for q in K if not(q['who'] in who and 'show' in q)]
def swap(names,f,fps=15):
    for i,n in enumerate(names):
        last=None
        for q in range(0,(CUT-A0)*fps+1):
            v=f(q/fps+A0)==i
            if v!=last:last=v;K.append(dict(t=max(0,round(q/fps-.004,4)),who=n,part='body',show=v,ease='step'))
swap([f'her{i}' for i in range(7)],lambda t:round(6*br(t)));swap(['nose1','nose2'],lambda t:nose(t)-1,30)
# first state, then two blinks taken over
STILL={}
for q in o['keys']:
    if q['who'] in nm and q['who']!='skunk' and q['t']<=2:STILL[(q['who'],q.get('part'),'show' if 'show' in q else 'fade')]=q
for (w,p,c),q in STILL.items():
    v=q[c]
    if c=='fade':K+=[dict(t=0,who=nm[w],fade=0,ease='step'),dict(t=C0-.005,who=nm[w],fade=v,ease='step')]
    else:K.append(dict(t=0,who=nm[w],part=p,show=v,ease='step'))
BLINK=[q for q in o['keys'] if q['who'].startswith(('lid','lash','spark','glow')) and 4.16<=q['t']<=4.75 and 'fade' in q]
for b in(105.6,126.2):
    for q in BLINK:K.append(dict(q,who=nm[q['who']],t=round(b-A0+q['t']-4.16,4)))
# nose and ear: a piece of her own head on her head, moved a little
def piece(nm_,px,pts,z,f):
    d['cast'].append(dict(name=nm_,rig='../assets/skunk/skunk.rig.json',at=list(px),scale=[1,1],z=z,pin=[308+px[0],1726+px[1]],on='p-skunk/head',inside=dict(of='p-h-head',points=[[1000+a,1000+b] for a,b in pts])))
    for p in('tail','body','jaw','front_leg','hind_leg','mouth'):
        K.append(dict(t=0,who=nm_,part=p,show=False,ease='step'))
    K.append(dict(t=0,who=nm_,part='head',show=True,ease='step'));K.extend([dict(t=0,who=nm_,fade=0,ease='step'),dict(t=C0-.005,who=nm_,fade=1,ease='step')]);last=None
    for q in range(int((L-CUT)*30)+1):
        v=f(CUT+q/30)
        if v!=last:
            if last is not None and q-lq>1:K.append(dict(t=round(C0+(q-1)/30,4),who=nm_,**last,ease='linear'))
            K.append(dict(t=round(C0+q/30,4),who=nm_,**v,ease='linear'));last=v;lq=q
PN=[(103.2,.6),(109.8,.45),(115.3,.7),(121.9,.5),(129.0,.6),(138.6,.7)]
def nz(t):
    v=next((sin(pi*(t-a)/h)*sin(2*pi*4.3*(t-a)) for a,h in PN if a<t<a+h),0);return dict(move=[round(-2.2*v,2),round(-5.5*v,2)],turn=round(1.6*v,2))
piece('p-nose',(120,390),[(-40,300),(70,285),(150,330),(150,440),(95,452),(-40,452)],28,nz)
def er(t):
    v=max([ss(a,a+.09,t)*(1-ss(a+.16,a+.55,t)) for a in(112.6,112.95,133.1)]);return dict(turn=round(-3.2*v,2),move=[round(5*v,2),round(-3*v,2)])
piece('p-ear',(840,430),[(735,230),(790,180),(880,175),(945,230),(955,340),(915,440),(830,455),(790,380),(745,320)],28,er)
K+=[dict(t=0,who='p-skunk',fade=0,ease='step'),dict(t=C0-.005,who='p-skunk',fade=1,ease='step')]
for q in range(int((L-CUT)*6)+1):
    t=q/6;b=.5-.5*sin(2*pi*t/4.1+.4*sin(t/4))
    K.append(dict(t=round(C0+t,4),who='p-skunk',scale=[round(1+.004*b,4),round(1+.018*b,4)],ease='linear'))
    K.append(dict(t=round(C0+t,4),who='p-skunk',part='head',turn=round(-2.0+.5*sin(t/3.1)+.25*b,3),ease='linear'))
    for p,a,ph in(('tail',.7,0),('tail_2',1.0,.5),('tail_3',1.4,1.0),('tail_tip',2.0,1.5)):K.append(dict(t=round(C0+t,4),who='p-skunk',part=p,turn=round(a*sin(t*.55-ph),3),ease='linear'))
d['keys']=sorted(K,key=lambda q:q['t']);json.dump(d,open(fn,'w'));print(len(d['cast']),len(K),os.path.getsize(fn)//1024,'KB')

# ==== the whole film: the walk first, held in its last picture up to 60
if os.environ.get('JOIN'):
    w=json.load(open(os.environ['JOIN']));out=json.loads(json.dumps(w));E_=A0
    for q in d['keys']:q['t']=round(q['t']+E_,4)
    first={}
    for q in d['keys']:
        if 'part' not in q and 'fade' in q and q['who'] not in first:first[q['who']]=q
    add=[]
    for c in d['cast']:
        n=c['name'];q=first.get(n);v=q['fade'] if q and q['t']<=E_+1e-6 else 1
        add.append(dict(t=0,who=n,fade=0,ease='step'));
        if q and q['t']<=E_+1e-6:q['ease']='step'
        else:add.append(dict(t=E_,who=n,fade=1,ease='step'))
    for q in d['camera']:q['t']=round(q['t']+E_,4)
    d['camera'][0]['ease']='step'
    for c in w['cast']:add.append(dict(t=E_,who=c['name'],fade=0,ease='step'))
    assert not {c['name'] for c in w['cast']}&{c['name'] for c in d['cast']}
    out['length']=L;out['cast']=w['cast']+d['cast'];out['camera']=[q for q in w['camera'] if q['t']<E_]+d['camera'];out['keys']=sorted([q for q in w['keys'] if q['t']<E_]+add+d['keys'],key=lambda q:q['t'])
    rows=[f' {json.dumps(a)}: {json.dumps(b)}' for a,b in out.items() if a not in('camera','cast','keys')]
    rows+=[f' "{n}": [\n  '+',\n  '.join(map(json.dumps,out[n]))+'\n ]' for n in('camera','cast','keys')]
    fo=R+'out/quiet-mephitis-joined.scene.json';open(fo,'w').write('{\n'+',\n'.join(rows)+'\n}\n');print('film',len(out['cast']),len(out['keys']),os.path.getsize(fo)//1024,'KB')

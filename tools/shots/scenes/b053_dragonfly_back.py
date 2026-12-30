"""The script of scenes/quiet-dragonfly-back.scene.json (B-053, B-054). It writes a draft, out/quiet-dragonfly-back.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=44;s=Quiet('dragonfly-back',L);s.kind='../out/quiet';RN=random.Random(8)
# she goes at these times and is back on the stick at these
TRIP=[(8.6,11.7,1),(18.9,20.7,.3),(28.2,34.9,1)]
s.cam=lambda t:(mix(1450,1500,ss(28.9,33.2,t)),mix(1080,1045,ss(28.9,33.2,t)),mix(1.05,1.2,ss(28.9,33.2,t)))
BASE=(1864,2700)
def fig(nm,which,z,at,f=None,rate=10,parts={}):
    s.put(which,*at,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate,parts=parts);s.pin(*at)
el=lambda x,y,a,b,sd=0,n=32:[(x+a*(1+.07*sin(3*q+sd)+.05*sin(5*q+2*sd))*cos(q),y+b*(1+.08*sin(4*q+sd)+.05*sin(7*q+sd))*sin(q)) for q in [2*pi*i/n for i in range(n)]]
AIR=[(2.5,4.6,7.5,.7),(8.8,10.2,13,.8),(22,24.5,27.5,.9),(28.8,31,35,1.2),(38.5,40.5,44,.7)]
fig('background','dasher-ground',-50,(1440,1080),lambda t:dict(sx=1.04,sy=1.04,x=16*noise(t,1,5)+5*sin(t/3),y=9*noise(t,2,6)),3)
# far growth out of focus: soft pieces of it sway
for i,(x,y,a,b) in enumerate(((640,1660,420,330),(150,1980,330,260),(2080,1850,300,360),(1200,480,520,380),(2450,700,400,460))):
    f=lambda t,i=i:dict(turn=2.6*noise(t,10+i,2.2)+6.0*gust(t-.3*i,AIR)*(.4+.6*sin(1.3*t+i)),x=20*noise(t,15+i,2.6)+55*gust(t-.3*i,AIR)*(.4+.6*sin(1.3*t+i)));fig(f'far{i}h','dasher-ground',-60,(x,y+b),f,5);s.fade(0)
    for j in range(5):fig(f'far{i}{j}','dasher-ground',-48,(x,y+b),f,5);s.inside(el(x,y,a*(1.15-.17*j),b*(1.15-.17*j),i+j*.2),of=f'far{i}h');s.fade((.2,.3,.4,.55,.75)[j])
kick=lambda t:sum(-1.1*d*2.718**(-(t-a)*2.6)*sin(2*pi*2.3*(t-a))*(t>a)+.8*2.718**(-(t-b)*2.4)*sin(2*pi*2.1*(t-b))*(t>b) for a,b,d in TRIP)
stick=lambda t:.12*noise(t,20,2.1)+.75*gust(t,AIR)*(.35+.65*sin(1.5*t))+.55*kick(t)
fig('stick','dasher-stick',-5,BASE,lambda t:dict(turn=stick(t)),12)
sit=lambda t:not any(a<=t<b for a,b,_ in TRIP)
OUT,IN=.30,1.15
def fly(t,lag=0):
    """where she is, off the stick: (dx, dy, turn, seen)"""
    t-=lag
    for a,b,d in TRIP:
        if a<=t<a+OUT:
            q=(t-a)/OUT;return d*(60*q+2900*q**2.4),-70*min(1,q*3)-1500*q**2.0,(-16 if d>0 else 12)*min(1,q*2.5),1
        if a+OUT<=t<b-IN:return d*3600,-1900,0,0
        if b-IN<=t<b:
            q=(t-b+IN)/IN;m=1 if d>0 else 1      # she comes from the right each time, stops in the air, and sets down
            e=min(1,q/.34);far=(1-e)**2.2;hv=ss(.30,.40,q)*(1-ss(.80,1,q));dn=ss(.72,1,q)
            return 2700*far*m+(70*(1-dn))+16*hv*sin(17*t),-900*far-150*(1-dn)*min(1,e*1.2)+13*hv*sin(23*t+1),-7*far*2-5*(1-dn),1
    return 0,0,0,1
land=lambda t:sum(2.718**(-(t-b)*5)*sin(2*pi*3.1*(t-b))*(t>b) for _,b,_ in TRIP)
C0=(1500,1100)
def place(lag=0):
    def f(t):
        dx,dy,tn,_=fly(t,lag);th=stick(t)*(1 if sit(t) else 0);r=th*pi/180;vx,vy=C0[0]-BASE[0],C0[1]-BASE[1]
        return dict(x=BASE[0]+vx*cos(r)-vy*sin(r)-C0[0]+dx,y=BASE[1]+vx*sin(r)+vy*cos(r)-C0[1]+dy+9*land(t),turn=th+tn-2.2*land(t))
    return f
# she looks: quick turns of the head, with stops
HD=[(0,3),(1.2,-9),(2.2,6),(2.8,11),(4.4,-4),(5.5,-13),(6.1,2),(7.0,9),(7.7,-6),(8.2,-15),(12.4,4),(13.3,-10),(14.0,8),(15.3,-3),(16.4,12),(17.2,-8),(18.0,7),(18.6,13),(21.4,-6),(22.5,5),(23.6,-12),(24.8,9),(25.7,-2),(26.6,-14),(27.4,4),(27.9,-13),(35.6,2),(39.2,-8),(40.5,6),(41.8,-4),(43.1,3)]
def head(t):
    v=HD[0][1];sq=0
    for (a,p),(b,q) in zip(HD,HD[1:]):
        if t>=b:v=q
        elif t>b-.10:v=mix(p,q,ss(b-.10,b,t));break
        else:break
    for b,_ in HD[1:]:
        if abs(t-b+.05)<.11:sq=max(sq,1-abs(t-b+.05)/.11)
    ch=ss(35.5,35.9,t)*(1-ss(38.7,39.1,t))                 # she eats what she has caught
    return dict(turn=v+ch*2.6*sin(2*pi*3.4*t)+.5*noise(t,30,.8),scale=(1-.10*sq-.03*ch*(1+sin(2*pi*3.4*t)),1+.02*ch*sin(2*pi*3.4*t)))
flap=lambda t:0 if sit(t) else 1
abd=lambda t:dict(turn=1.0*noise(t,40,2.3)+1.1*sin(2*pi*1.25*t)*max(0,noise(t,41,2.1)+.15)-1.3*stick(t)*(sit(t))+6*land(t)+(9 if not sit(t) else 0),scale=(1+.006*sin(2*pi*1.25*t),1+.022*sin(2*pi*1.25*t)))
def low(k):return dict(rate=30,f=lambda t:dict(turn=(k*(34+26*sin(2*pi*11.3*t)) if not sit(t) else .7*noise(t,45+k,2.3)+1.2*k*gust(t,AIR)*sin(3.1*t))))
fig('dasher','dasher',1,C0,place(),30,parts=dict(abdomen=dict(rate=12,f=abd),head=dict(rate=30,f=head),wing_near=low(-1),wing_far=low(-1)))
# the upper wings: straight up, then in one quick step forward. She does it again and again
STEP=[(-1,'up'),(1.6,'forward'),(4.3,'up'),(4.65,'forward'),(7.2,'up'),(11.7,'up'),(12.8,'forward'),(14.6,'up'),(14.95,'forward'),(17.6,'up'),(20.7,'up'),(21.5,'forward'),(23.9,'up'),(24.25,'forward'),(26.9,'up'),(34.9,'up'),(36.8,'forward'),(39.8,'up'),(40.2,'forward'),(99,'')]
def wingf(kind,i,lag=0):
    a=STEP[i][0];b=STEP[i+1][0]
    def f(t):
        same=STEP[i+1][1]==kind or b>90;d=1 if kind=='up' else -1
        v=(-d*9*2.718**(-max(0,t-a)*16) if i and STEP[i-1][1]!=kind else 0)+(0 if same else d*9*ss(b-.07,b,t))
        return dict(turn=v+.6*noise(t,50+lag,2.1)+1.7*gust(t,AIR)*sin(3.3*t+lag)+5*land(t))
    return dict(rate=30,f=f)
seg=[]
for i,(a,k) in enumerate(STEP[:-1]):
    b=min([STEP[i+1][0]]+[g for g,_,_ in TRIP if a<g]);seg.append((i,a,b));nm=f'wings{i}';cl=lambda f,a=a,b=b:(lambda t:f(max(a,min(b,t))))
    fig(nm,f'dasher-wings-{k}',0,C0,cl(place()),12,parts={w:dict(rate=30,f=cl(wingf(k,i,j)['f'])) for j,w in enumerate(('wing_left','wing_right'))});s.fade(1)
# in the air the wings are a blur: some pale copies, each at its own angle
def held(f):             # it moves only while she is in the air; else it holds still, so it needs no keys
    W_=[(a,a+OUT) for a,_,_ in TRIP]+[(b-IN,b) for _,b,_ in TRIP];W_.sort()
    def g(t):
        for a,b in W_:
            if t<=b:return f(max(a,t))
        return f(W_[-1][1])
    return g
for j in range(6):
    f=lambda t,j=j:dict(turn=8+44*sin(2*pi*10.7*t+j*pi/3+.4*j));fig(f'blur{j}','dasher-wings-up',0 if j%2 else 2,C0,held(place()),30,parts=dict(wing_left=dict(rate=30,f=held(f)),wing_right=dict(rate=30,f=held(f))))
for j in range(1,4):         # she is faster than the eye
    fig(f'trail{j}','dasher',0,C0,held(place(.012*j)),30)
s.finish()
fn=R+'out/quiet-dragonfly-back.scene.json';d=json.load(open(fn));K=d['keys']
def steps(who,iv,v):
    global K
    K=[k for k in K if not(k['who']==who and 'fade' in k and 'part' not in k)];K.append(dict(t=0,who=who,fade=v if any(a<=0<b for a,b in iv) else 0,ease='step'))
    for a,b in iv:
        if a>0:K.append(dict(t=round(a,3),who=who,fade=v,ease='step'))
        if b<L:K.append(dict(t=round(b,3),who=who,fade=0,ease='step'))
air=[(a,a+OUT) for a,_,_ in TRIP]+[(b-IN,b) for _,b,_ in TRIP]
steps('dasher',[(0,TRIP[0][0]+OUT)]+[(b-IN,(TRIP[i+1][0]+OUT if i+1<len(TRIP) else L+1)) for i,(_,b,_) in enumerate(TRIP)],1)
for i,a,b in seg:steps(f'wings{i}',[(a,b)],1)
for j in range(6):steps(f'blur{j}',air,.30)
for j in range(1,4):steps(f'trail{j}',[(a,a+OUT) for a,_,_ in TRIP]+[(b-IN,b-IN*.62) for _,b,_ in TRIP],.34-.07*j)
K.sort(key=lambda k:k['t']);d['keys']=K;json.dump(d,open(fn,'w'))

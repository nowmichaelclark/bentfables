import os,sys;from pathlib import Path;R0=Path(__file__).resolve().parents[4];S0=str(R0/'tools/shots/scenes/parts_b053')+'/';sys.path[:0]=[str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys
pass
SHOT=R0/'tools/shots/shot.py'
src=open(SHOT).read().replace('scenes/shot-','out/quiet-').replace("os.path.dirname(__file__)","str(R0/'tools/shots')")
exec(src)
def breathe(per,a,ph=0):return lambda t:dict(sy=1+a*(.5-.5*cos(2*pi*t/per+ph)),sx=1+a*.3*(.5-.5*cos(2*pi*t/per+ph)))
def gust(t,ws):
    """wind: ws = (start, peak, end, strength)"""
    return sum(k*ss(a,b,t)*(1-ss(b,c,t)) for a,b,c,k in ws)
def sway(seed,ws,amp=1,base=.35):
    return lambda t:dict(turn=amp*(base*noise(t,seed,1.9)+gust(t,ws)*(1+.35*noise(t,seed+3,.45))))


def bg2(s,which,c,k,quiet=False,depth=.5):
    """background with photo point c in the middle of the stage, k times as big"""
    s.bg(which,quiet,depth,k);m=s.cast[-1];q=list(m['_']);q[3]=c;m['_']=tuple(q);s.b=(which,c,k,depth)
CL={};ON={};FD={};OF={};RUN={}
def fade(s,g,dt=.25):FD[s.cast[-1]['name']]=(g if callable(g) else (lambda t:g),dt)
def piece(s,name,pts,pin,f,quiet=False,z=-49):
    """a plant of the photo itself, that moves inside its own outline"""
    which,c,k,d=s.b;S=lambda p:(1440+(p[0]-c[0])*k,1080+(p[1]-c[1])*k)
    s.put(f'../assets/bg-{which}/'+('bg-quiet' if quiet else 'bg-'+which)+'.rig.json',*S(pin),k,pivot=None,z=z,depth=d,f=f,name=name)
    m=s.cast[-1];q=list(m['_']);q[3]=pin;m['_']=tuple(q);CL[name]=[[round(v) for v in S(p)] for p in pts]
def finish(s):
    s.save();fn=f'{R}out/quiet-{s.name}.scene.json';d=json.load(open(fn))
    for m in d['cast']:
        if m["name"] in CL:m['inside']=dict(**({'of':OF[m['name']]} if m['name'] in OF else {}),points=CL[m['name']])
        if m['name'] in RUN:m['run']=RUN[m['name']]
        if m['name'] in ON:m['on']=ON[m['name']];m.pop('depth',0)
    for w,(g,dt) in FD.items():
        n=round(s.L/dt);T=[min(s.L,i*dt) for i in range(n+1)];V=[max(0,min(1,g(t))) for t in T];i=0;out=[0]
        while i<n:
            j=i+1
            while j<n and all(abs(V[i]+(V[j+1]-V[i])*(k-i)/(j+1-i)-V[k])<.006 for k in range(i+1,j+1)):j+=1
            out.append(j);i=j
        if max(V)-min(V)<.004:out=[0]
        for k in out:d['keys'].append(dict(t=round(T[k],3),who=w,fade=round(V[k],3),ease='step' if k==0 else 'linear'))
    d['keys'].sort(key=lambda k:k['t'])
    json.dump(d,open(fn,'w'))
FEET=[(1036,1811,75,52),(1010,1755,45,34),(1290,1777,60,46),(1640,1780,75,46)]
FL={'a':('sand-surf',(1440,1080),1.25),'b':('old-paper',(1440,1080),1.25),'c':('ga-woods',(1500,1900),1.9),'d':('hay-field',(1440,1800),1.3)}[os.environ.get('FL','a')]
def snow():
    s=Shot('snow-fox',16)
    s.cam=lambda t:(mix(1330,1420,ss(1,15,t)),mix(1130,1160,ss(1,15,t)),mix(1.06,1.16,ss(1,15,t)))
    bg2(s,'ga-woods',(585,1230),2.5,False,.6)
    # each paw stands in the leaves: a small piece of the same floor lies in front of it
    R=random.Random(3);B=lambda x,y:(585+(x-1440)/2.5,1230+(y-1080)/2.5)
    for i,(x,y,w,h) in enumerate(FEET):
        m=[(x-w+2*w*j/16,y+30-h*(sin(pi*j/16)**.5)*R.uniform(.55,1)) for j in range(17)]+[(x+w,y+60),(x-w,y+60)]
        piece(s,f'leaves{i}',[B(*q) for q in m],(585,1230),lambda t:{},z=6)
    look=[(0,2),(2.2,2),(3.0,-5),(5.6,-4),(6.1,-8),(8.6,-7),(9.6,6),(11.2,8),(12.0,7),(12.7,-3),(16,-4)]
    s.put('photo-red-fox',1180,1830,600,f=breathe(2.6,.008),z=5,depth=.6,parts={
        'head':lambda t:path(look,t)[0],
        'tail':lambda t:2.5*noise(t,4,1.6)+7*ss(6.2,6.8,t)*(1-ss(7.4,8.6,t)),
        })
    ws=[(6.0,6.9,8.8,.5),(12.6,13.2,14.6,.3)]
    s.put('photo-pine-edge',170,2900,3000,f=sway(2,ws,.6),z=20,depth=1.35)
    finish(s)
def rain():
    s=Shot('rain-woods',16)
    s.cam=lambda t:(mix(1330,1430,ss(0,16,t)),mix(1230,1180,ss(0,16,t)),mix(1.12,1.24,ss(0,16,t)))
    bg2(s,'palmetto-woods',(1440,1080),1.15,False,.7)
    w=[(8.8,10,12.4,1.2)]
    def nod(times,amp,seed,wind=1):
        return lambda t:dict(turn=sum(amp*spring(t-d,1.1,1.7) for d in times)+.25*noise(t,seed,1.4)+wind*gust(t,w)*(.8+.5*noise(t,seed+2,.5)))
    piece(s,'frond',[(1120,1450),(1000,1580),(780,1600),(600,1480),(560,1250),(660,1000),(800,940),(960,1080),(1110,1330)],(1105,1425),nod([1.4,4.6,8.0,13.2],-1.5,1))
    piece(s,'frond2',[(1810,1560),(1700,1430),(1650,1250),(1740,1120),(1900,1130),(1975,1230),(1950,1400),(1870,1540)],(1800,1540),nod([3.0,6.4,11.0,14.2],1.6,2,1.2))
    piece(s,'frond3',[(880,1720),(600,1760),(400,1600),(400,1420),(560,1400),(900,1610)],(870,1665),nod([2.3,7.1,12.4],-1.4,3))
    piece(s,'branch',[(160,320),(640,300),(680,500),(560,650),(200,650)],(600,420),nod([.8,3.9,6.9,10.4,14.8],1.2,4,1.3))
    piece(s,'branch2',[(1290,210),(1500,200),(1720,260),(1740,420),(1500,420),(1300,400)],(1300,330),nod([1.9,5.6,9.4,13.8],1.3,5,1.4))
    S1=lambda p:(1440+(p[0]-1440)*1.15,1080+(p[1]-1080)*1.15)
    for i,(t0,tip) in enumerate([(1.4,(650,1310)),(3.0,(1740,1150)),(4.6,(690,1160)),(8.0,(650,1310)),(6.4,(1950,1230)),(13.2,(690,1160)),(11.0,(1740,1150))]):
        x,y=S1(tip)
        s.put('../assets/rain-drop/rain-drop.rig.json',x,y,.17,pivot=None,z=1,depth=.7,name=f'drip{i}',rate=30,f=lambda t,t0=t0:dict(y=2600*max(0,t-t0)**2,sx=.8,show=t0-.25<t<t0+.55,sy=ss(t0-.25,t0,t)+.05))
    finish(s)
def squirrel():
    s=Shot('sun-squirrel',14)
    s.cam=lambda t:(mix(1450,1400,ss(1,13,t)),1120,mix(1.0,1.1,ss(1,13,t)))
    bg2(s,'night-path',(1400,475),2.6,False,.4)
    s.put('rock-mossy',1330,2440,1080,z=3)
    chew=lambda t:.5+.5*sin(2*pi*4.2*t)
    eat=lambda t:max(0,1-ss(4.3,4.5,t)+ss(6.9,7.2,t)*(1-ss(10.4,10.6,t))+ss(11.8,12,t))
    s.put('photo-squirrel-cone',1650,1590,800,z=5,rate=30,
        f=lambda t:dict(sy=1+.006*eat(t)*chew(t)+.006*(.5-.5*cos(2*pi*t/1.1)),turn=-.5*eat(t)*chew(t)),
        parts={'tail':dict(rate=30,f=lambda t:-3+1.2*noise(t,2,1.3)-5*sum(spring(t-a,2.6,3) for a in(4.6,5.3,10.8)))})
    w=[(4.8,6,8.4,1.0)]
    for t0,x,sz,sd in((.4,900,150,1),(3.1,2350,130,2),(5.0,1150,120,3),(5.6,500,190,4),(6.4,2450,170,5),(9.3,700,130,6),(10.0,2500,180,7)):
        p=[q for q in LV if 'birch' in q];p=p[sd%len(p)]
        near=sd%3==1
        def f(t,t0=t0,sd=sd):
            u=max(0,t-t0);return dict(x=-60*u+150*sin(1.9*u+sd)-150*sin(sd),y=390*u+45*sin(3.8*u),turn=sd*40+38*sin(1.9*u+sd),sx=.55+.4*sin(2.3*u+sd),show=0<t-t0<7.0)
        leaf(s,p,x,-150,sz*(1.7 if near else 1),f=f,z=18 if near else 2,depth=1.3 if near else .8,name=f'fall{sd}')
    finish(s)
def bear():
    s=Shot('fog-bear',18)
    s.cam=lambda t:(mix(1420,1500,ss(0,18,t)),mix(1080,1160,ss(0,18,t)),mix(1.02,1.16,ss(0,18,t)))
    bg2(s,'ridge-fog',(1440,1080),1.12,False,.5)
    w=[(.6,2,4.2,.9),(6.5,8,10.5,1.2),(12.6,14,17,1.1)]
    sw=lambda a,sd:(lambda t:dict(turn=a*(.35*noise(t,sd,1.7)+gust(t,w)*(.8+.4*noise(t,sd+5,.6)))))
    piece(s,'tree1',[(330,1800),(220,1500),(40,1300),(40,640),(260,560),(470,640),(560,1000),(520,1300),(420,1500)],(330,1780),sw(.7,1))
    piece(s,'tree2',[(1600,1560),(1530,1400),(1480,900),(1700,900),(1710,1300),(1680,1450)],(1600,1540),sw(1.1,2))
    s.put('photo-bear',1640,2010,600,z=5,depth=.8,f=breathe(4.2,.012),parts={
        'head':lambda t:path([(0,3),(3,3),(4.4,-4),(5.0,-3),(5.4,-5),(5.8,-3.4),(6.2,-5),(9.5,-4),(11,4),(14.5,4),(15.6,-1),(18,-1)],t)[0]})
    s.put('grass-photo-long',2850,2700,900,z=8,depth=.9)
    s.put('photo-tree',-900,500,3300,pivot='mid',f=sway(3,w,.9),z=20,depth=1.4)
    finish(s)

from a import *
W.clear()
def wide(s,rig,w,y,x=1440,**k):
    """A strip as wide as w, its top edge at y."""
    b=mask(rig);s.put(rig,x,y,w*(b[3]-b[1])/(b[2]-b[0]),'top',**k)
@shot
def whale_sloop():
    s=Shot('whale-sloop',11,.1,(52,66));b=60/66
    s.bg('night-lake',quiet=False,depth=.15,scale=1.2)
    s.put('moon-face',2250,560,620,'mid',f=lambda t:dict(turn=4*sin(t*.7)-10*ss(6.6,7.2,t),y=8*sin(t*.9)),z=-45,depth=.1)
    s.put('cloud-hollar',700,560,260,'mid',f=lambda t:dict(x=45*t),z=-44,depth=.2);s.put('cloud-hollar',2500,820,200,'mid',f=lambda t:dict(x=-28*t),z=-43,depth=.25,flip=True)
    R0,R1=3.6,6.0
    rise=lambda t:ss(R0,R1,t)
    sw=lambda t,k,a:a*sin(t*2*pi/(b*4)+k)
    def wh(t):return 1150-1730*rise(t)+16*sin(t*1.2)*rise(t)-40*spring(t-R1,.7,1.5)
    def boat(t):
        q=22*sin(t*1.75);r=min(q,wh(t)+80);up=1 if wh(t)+80<q else 0
        return dict(x=330-330*ss(0,3.6,t),y=r,turn=5*sin(t*1.75+.6)*(1-rise(t))+9*spring(t-4.35,.8,.9)+2.5*sin(t*1.2+1)*rise(t))
    s.put('sloop',1560,1600,860,(.5,.97),f=boat,z=-3,rate=30)
    s.put('sperm-whale',1480,1600,900,(.47,.06),f=lambda t:dict(y=wh(t),turn=mix(-9,0,ss(R0,R1+.4,t))+2.2*sin(t*1.2)*rise(t)),parts=dict(tail=lambda t:7*sin(t*2.2),jaw=lambda t:2+4*sin(t*1.4),fin=lambda t:5*sin(t*2.2)),z=-4,rate=30)
    # paper seas: each row moves against the next
    sea=lambda i,ax,ay,lift:lambda t:dict(x=ax*sin(t*2*pi/(b*8)+i*1.7),y=ay*sin(t*2*pi/(b*4)+i*1.3)-lift*sin(pi*lin(R0,R1+.5,t)),turn=.8*sin(t*2*pi/(b*8)+i))
    wide(s,'sea-swell',4000,1330,f=sea(0,60,12,0),z=-20,depth=.6)
    wide(s,'sea-hollar',3700,1490,f=sea(1,90,20,70),z=-2,depth=1)
    wide(s,'photo-sea-gale',3700,1760,f=sea(2,110,24,50),z=2,depth=1.1)
    wide(s,'sea-storm',4300,1780,f=sea(3,150,30,0),z=6,depth=1.35)
    # splashes where the whale breaks out
    for i,(n,x,h,t0) in enumerate((('splash-wing',620,620,4.35),('splash-swoop',2380,560,4.5),('splash-fan',980,420,4.7),('splash-burst',2050,460,4.8))):
        s.put(n,x,1640,h,f=(lambda t0,i:lambda t:(lambda u:dict(sy=max(.02,1.25*sin(pi*min(1,u/1.1))**.6),sx=.7+.5*u,x=(-120 if i%2==0 else 120)*u,show=0<=t-t0<1.1))(max(0,t-t0)))(t0,i),flip=i in(1,2) and False,z=0,rate=30)
    # it blows: a geyser from an old engraving, and the moon looks down
    for t0,h in ((6.7,760),(8.7,980)):
        s.put('geyser',560,1080,h,f=(lambda t0:lambda t:(lambda u:dict(sy=max(.02,ss(0,.25,u)*(1-ss(.9,1.5,u))*(1+.05*sin(t*30))),sx=1+.25*u+.05*sin(t*23),turn=-6+2*sin(t*9),show=0<=t-t0<1.5))(max(0,t-t0)))(t0),z=-5,rate=30)
    s.cam=lambda t:(mix(1560,1440,rise(t)),mix(1210,1060,rise(t)),mix(1.45,1.0,ss(R0-.4,R1-.2,t)));s.save()
if __name__=='__main__':
    for n in sys.argv[1:] or W:W[n]()

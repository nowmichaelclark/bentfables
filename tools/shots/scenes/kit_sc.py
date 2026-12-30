"""What the scene scripts in this folder share: a scene that collects its cast and keys, and writes its file.
The functions at the end are the first small quiet scenes: `python3 kit_sc.py NAME`."""
import json,math,random,sys
from pathlib import Path
from PIL import Image
R=str(Path(__file__).resolve().parents[3])+"/"  # the root of the repo
class Sc:
    def __init__(s,name,bg,seed,length=7,quiet=True,bgk=1.1,cam=((1440,1080,1.0),(1440,1080,1.06)),depth=.7,bgat=(1440,1080)):
        s.n=name;s.L=length;s.r=random.Random(seed);s.keys=[]
        s.d={"format":"bentfables-scene 1","length":length,"drawn_fps":30,"seed":seed,"paper":{"grey":.8,"grain":.05},"music":{"seed":seed,"request":"bpm=68"},
         "camera":[{"t":0,"at":list(cam[0][:2]),"zoom":cam[0][2],"ease":"step"},{"t":length,"at":list(cam[1][:2]),"zoom":cam[1][2],"ease":"inout"}],
         "cast":[{"name":"background","rig":f"../assets/{bg}/{'bg-quiet' if quiet else bg}.rig.json","at":list(bgat),"scale":bgk,"z":-50,"pin":[1440,1080],"depth":depth}]}
    def add(s,rig,at,scale,pin,z=1,flip=False,name=None,turn=0,depth=None):
        w=Image.open(R+f"assets/{rig}/mask.png").width/1000; n=name or rig
        m={"name":n,"rig":f"../assets/{rig}/{rig}.rig.json","at":list(at),"scale":[-scale,scale] if flip else scale,"z":z,"pin":[round(pin[0]*w),round(pin[1]*w)]}
        if turn: m["turn"]=turn
        if depth: m["depth"]=depth
        s.d["cast"].append(m); return n
    def key(s,t,who,**k):
        s.keys.append({"t":round(t,3),"who":who,**k,"ease":k.pop("ease","inout")} if False else dict({"t":round(t,3),"who":who},**k,ease="inout"))
    def wave(s,who,part,ch,mid,amp,per,wob=.25,ph=0.):
        """slow and uneven, back and forth"""
        t=0;up=1
        def val(x): return round(x,3)
        s.put(0,who,part,ch,mid+amp*ph)
        t=per*(.3+.3*s.r.random())
        while t<s.L:
            s.put(t,who,part,ch,mid+up*amp*(1-wob*s.r.random())); up=-up; t+=per/2*(1+wob*(2*s.r.random()-1))
    def put(s,t,who,part,ch,v):
        k={"t":round(t,3),"who":who}
        if part: k["part"]=part
        k[ch]=v if isinstance(v,list) else round(v,2 if s.n=="shepherds" else 3); k["ease"]="inout"; s.keys.append(k)
    def breathe(s,who,per=3.6,a=.006):
        t=0;i=0
        while t<s.L: s.put(t,who,None,"scale",[1,1+a*(i%2)]); t+=per/2; i+=1
    def looks(s,who,part,pts):
        for t,v in pts: s.put(t,who,part,"turn",v)
    def save(s):
        s.d["keys"]=sorted([k for k in s.keys if k["t"]<=s.L],key=lambda k:k["t"])
        d=s.d; out=["{"]; items=list(d.items())
        for i,(k,v) in enumerate(items):
            c="," if i<len(items)-1 else ""
            if isinstance(v,list): out.append(f' "{k}": ['); out+=["  "+json.dumps(x)+("," if j<len(v)-1 else "") for j,x in enumerate(v)]; out.append(" ]"+c)
            else: out.append(f' "{k}": {json.dumps(v)}{c}')
        (Path(R+"out").mkdir(exist_ok=True),open(R+f"out/quiet-{s.n}.scene.json","w"))[1].write("\n".join(out+["}"])+"\n")
def grass(s,items,z=20):
    for i,(x,k,tr) in enumerate(items):
        n=s.add("bluestem",(x,2330),k,(140,3000),z,name=f"grass{i+1}",turn=tr,flip=i%2==1)
        s.wave(n,None,"turn",0,1.6,3.4+.5*(i%3)); s.wave(n,"top","turn",0,2.5,2.6+.4*(i%3))

def porch():
    s=Sc("porch","bg-porch",31,7,cam=((1500,1150,1.0),(1560,1180,1.07)))
    w=s.add("mountain-knitter",(1980,2100),1.15,(400,1390),3)
    g=s.add("dog-lying",(880,2110),.5,(500,660),4)
    s.breathe(w); s.looks(w,"head",[(0,1),(2.2,2),(3.2,-1),(5,-.5),(6.4,1.5)])
    s.wave(w,"hand_left","turn",0,2.4,1.1); s.wave(w,"hand_right","turn",0,2.2,1.0)
    s.breathe(g,3.0,.012); s.looks(g,"head",[(0,0),(3.4,0),(4.1,1.8),(5.6,1.2),(6.6,0)]); s.looks(g,"ear_left",[(0,0),(1.8,0),(1.95,-7),(2.15,0),(4,0),(4.12,-5),(4.4,0)]); s.looks(g,"ear_right",[(0,0),(2.9,0),(3.05,7),(3.3,0)])
    s.save()
def reader():
    s=Sc("reader","bg-attic-room",32,7,cam=((1440,1080,1.0),(1460,1040,1.06)))
    w=s.add("old-reader",(1430,2230),1.3,(500,1100),3)
    s.breathe(w,3.8,.005); s.looks(w,"head",[(0,0),(1.6,1),(3.0,-1.5),(4.2,-1),(5.6,1.8),(7,1)]); s.wave(w,"book","turn",0,.7,3.0); s.save()
def hands():
    s=Sc("hands","bg-porch",33,6,cam=((1440,1080,1.0),(1440,1040,1.05)))
    w=s.add("knitting-hands",(1440,2240),1.72,(500,815),3)
    s.breathe(w,3.4,.004); s.wave(w,"hand_left","turn",.3,.9,.9); s.wave(w,"hand_right","turn",-.2,.9,.85); s.save()
def churn():
    s=Sc("churn","bg-ga-cabin",34,7,cam=((1440,1080,1.0),(1400,1120,1.06)))
    s.add("photo-hay-bale",(1400,1990),1.02,(500,736),2,name="bale"); w=s.add("churn-woman",(1300,2020),1.0,(500,1270),3)
    s.breathe(w); s.looks(w,"head",[(0,0),(2.4,0),(3.3,-3),(5.2,-2.5),(6.2,1)])
    t=0
    while t<s.L: s.put(t,w,"dasher","move",[0,0]); s.put(t+.55,w,"dasher","move",[0,26]); t+=1.15
    f=s.add("fern-rosette",(2560,2220),.75,(500,500),10); s.wave(f,"frond_low","turn",0,2,3); s.wave(f,"frond_left","turn",0,2.4,2.7); s.wave(f,None,"turn",0,.8,4)
    s.save()
def kitchen():
    s=Sc("kitchen","bg-kitchen",35,7,cam=((1440,1080,1.0),(1400,1120,1.07)))
    w=s.add("door-churner",(1480,2060),1.5,(560,1235),3)
    s.breathe(w); s.looks(w,"head",[(0,0),(2.0,-1.5),(3.4,-1),(4.6,2),(6.4,.5)]); s.wave(w,"book_hand","turn",0,1.2,3)
    t=0
    while t<s.L: s.put(t,w,"dasher","move",[0,0]); s.put(t+.6,w,"dasher","move",[0,18]); t+=1.25
    s.save()
def field():
    s=Sc("field","bg-hay-field",36,7,cam=((1440,1080,1.0),(1500,1100,1.05)))
    a=s.add("old-walker",(2130,1960),.78,(550,1870),3); g=s.add("two-gleaners",(1010,2000),.8,(500,680),4)
    s.breathe(a); s.breathe(g); s.looks(a,"head",[(0,-1),(2,-2),(3.6,2.5),(5.8,2),(7,0)]); s.wave(a,"stick","turn",0,.6,3.5)
    s.looks(g,"head_left",[(0,0),(1.4,0),(2.4,2.5),(4.4,2),(5.4,-1)]); s.looks(g,"head_right",[(0,0),(2.8,-1),(3.8,2.5),(6,1)]); s.wave(g,"arm_left","turn",0,1.2,2.2)
    grass(s,[(180,.62,-4),(420,.5,3),(2700,.66,4),(2480,.45,-3)]); s.save()
def spinner():
    s=Sc("spinner","bg-ga-barn",37,7,cam=((1440,1080,1.0),(1420,1120,1.07)))
    a=s.add("spindle-woman",(1300,2080),.95,(400,1360),3)
    s.breathe(a); s.looks(a,"head",[(0,0),(2,1.5),(3.6,-2),(5.2,0),(6.6,1.5)]); s.wave(a,"spindle","turn",0,2.6,1.5); s.wave(a,"far_hand","turn",1,2.2,1.9); s.save()
def straw():
    s=Sc("straw","bg-hay-fog",38,7,cam=((1440,1080,1.0),(1460,1160,1.08)))
    a=s.add("girl-on-straw",(1400,1960),1.05,(500,575),3)
    s.breathe(a,3.4,.008); s.looks(a,"head",[(0,0),(2.4,0),(3.4,1.6),(5,1.4),(6.2,-.5)]); s.looks(a,"foot",[(0,0),(1,4),(1.7,-3),(2.4,4),(3.2,0),(4.8,0),(5.5,5),(6.3,0)])
    grass(s,[(240,.55,-3),(2640,.6,4),(2420,.42,-2)]); s.save()
def shore():
    s=Sc("shore","bg-ga-lake",39,7,cam=((1440,1080,1.0),(1480,1100,1.06)))
    s.add("photo-sea-rock",(1880,2130),1.32,(510,405),2,name="rock"); a=s.add("fishwife-seated",(1800,2110),1.02,(300,1700),3)
    s.breathe(a); s.looks(a,"head",[(0,0),(2,0),(3.2,-2.4),(5,-2),(6.4,1)])
    r=s.add("reed-plume",(-120,560),.85,(1000,40),20,flip=True); s.wave(r,None,"turn",0,2,3.4); s.wave(r,"plume","turn",0,4,2.7); s.save()
def woods():
    s=Sc("woods","bg-ga-woods",40,7,cam=((1440,1080,1.0),(1400,1160,1.08)))
    a=s.add("rabbit-resting",(1500,2010),.72,(500,880),3)
    s.breathe(a,1.5,.007); s.looks(a,"ear",[(0,0),(1.6,0),(1.8,6),(2.2,-3),(2.6,0),(4.9,0),(5.1,-7),(5.6,0)]); s.looks(a,"head",[(0,0),(2.8,0),(3.3,-2.2),(5.4,-1.8),(6.0,.5)])
    f=s.add("fern-rosette",(420,2080),.95,(500,500),10); g=s.add("fern-rosette",(2560,2190),.8,(500,500),10,flip=True,name="fern2")
    for x in (f,g):
        s.wave(x,"frond_low","turn",0,2,3.1); s.wave(x,"frond_left","turn",0,2.6,2.7); s.wave(x,"frond_right","turn",0,2.6,2.9); s.wave(x,None,"turn",0,.9,4)
    h=s.add("hemlock-twig",(2980,60),.95,(0,420),20,flip=True,turn=-14); s.wave(h,None,"turn",0,1.6,3.6); s.wave(h,"twig","turn",0,2,2.6); s.save()
def pasture():
    s=Sc("pasture","bg-rail-fence",41,7,cam=((1440,1080,1.0),(1440,1130,1.06)))
    a=s.add("horse-grazing-photo",(1900,1790),.66,(450,460),2); b=s.add("sheep-lying",(860,2050),.62,(600,485),4)
    s.breathe(a,4,.005); s.breathe(b,3,.01); s.looks(a,"head",[(0,0),(1.2,2),(2.3,-1.5),(3.4,2.5),(4.8,-1),(6.2,2)]); s.wave(a,"tail","turn",-1,3.5,1.9); s.looks(b,"head",[(0,0),(3,0),(4,2),(5.8,1.6),(6.8,0)])
    w=s.add("willow-twig",(2720,2440),.95,(445,740),20,turn=-10,flip=True); s.wave(w,None,"turn",0,1.6,3.3); s.wave(w,"top","turn",0,2,2.6); s.wave(w,"right_leaves","turn",0,2.4,2.3); s.save()
def moss():
    s=Sc("moss","bg-moss",42,6,cam=((1440,1080,1.0),(1380,1100,1.06)),depth=1)
    a=s.add("hand-woman",(3210,1310),1.6,(790,500),3,turn=-6)
    for t,x,y in [(0,0,0),(1.6,-150,40),(3.0,-40,10),(4.5,-170,60),(6,-60,20)]: s.put(t,a,None,"move",[x,y])
    s.looks(a,None,[(0,0),(1.6,-3),(3,0),(4.5,-4),(6,-1)]); s.wave(a,"finger","turn",0,2.2,1.3); s.save()
def girl():
    s=Sc("girl","bg-ga-oaks",43,6,cam=((1440,1080,1.0),(1420,1040,1.06)))
    a=s.add("knitting-girl",(1500,2290),1.18,(480,1240),3)
    s.breathe(a,3.3,.006); s.looks(a,"head",[(0,0),(1.8,-.5),(2.8,2.6),(4.4,2),(5.4,-1)]); s.wave(a,"hand_left","turn",.4,1.1,1.0); s.save()
if __name__=="__main__":
    A=[girl,porch,reader,hands,churn,kitchen,field,spinner,straw,shore,woods,pasture,moss]
    for f in A:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()

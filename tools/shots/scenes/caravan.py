"""It writes the scene `quiet-caravan` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
L=46; r=random.Random(61); K=2.88; k0=2880/2720
s=Sc("caravan","bg-quay-men",106,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=60"
B="../assets/caravan-family/caravan-family.rig.json"
s.d["cast"]=[{"name":"photo","rig":B,"at":[0,0],"scale":k0,"pin":[0,0],"z":-50}]
C=lambda x,y:[round(x*K),round(y*K)]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,C(665,395),2.4),(9.5,C(665,395),2.4),(14,C(352,815),1.46),(21.5,C(352,815),1.46),(26,C(690,695),1.78),(32.5,C(690,695),1.78),(38.5,C(500,745),1.0),(L,C(500,745),1.0)]]
G=[(5,2.4),(17.5,2.6),(29.5,2.4),(42,2.6)]
def wind(t): return .45+sum(1.15*math.exp(-((t-a)/b)**2) for a,b in G)
def copy(n,pts,pin,z):
    P=[pin[0]*K,pin[1]*K]; s.d["cast"].append({"name":n,"rig":B,"at":[round(v,1) for v in P],"scale":k0,"pin":[round(v/k0,1) for v in P],"z":z,"inside":{"points":[[round(x*K,1),round(y*K,1)] for x,y in pts]}})
def lin(who,ch,f,step=.12):
    t=0
    while t<=L: s.put(t,who,None,ch,f(t)); s.keys[-1]["ease"]="linear"; t+=step
def sway(n,pts,pin,am,per,z,lean=0):
    copy(n,pts,pin,z); ph=r.uniform(0,6); d=pin[0]/1000*.8
    lin(n,"turn",lambda t:am*wind(t-d)*(math.sin(t*6.283/per+ph)*.7+.3*math.sin(t*6.283/(per*.57)+2*ph))+lean*(wind(t-d)-.45))
def breath(n,pts,pin,z,a,per,ph): copy(n,pts,pin,z); lin(n,"scale",lambda t:[round(1+a*.6*(.5-.5*math.cos(t*6.283/per+ph)),5),round(1+a*(.5-.5*math.cos(t*6.283/per+ph)),5)],.25)
sway("cage",[(774,281),(836,281),(840,352),(774,356)],(806,283),3.0,1.9,-20); sway("jugs",[(694,300),(772,300),(772,378),(694,375)],(734,300),2.6,1.55,-20)
sway("canvas",[(8,600),(40,540),(100,488),(184,474),(184,512),(130,555),(70,640),(10,670)],(184,492),1.3,2.9,-30); sway("curtain",[(0,650),(58,655),(76,895),(0,905)],(28,648),.6,3.2,-30)
sway("apron",[(163,930),(248,922),(252,1000),(242,1086),(143,1072)],(215,920),.9,2.3,-20); sway("skirt-l",[(165,955),(152,1062),(112,1072),(52,1114),(75,1045)],(168,952),.7,2.7,-21)
sway("skirt-r",[(252,950),(372,935),(388,1098),(330,1118),(222,1116),(246,1064)],(318,930),.6,3.0,-21); sway("kerchief",[(258,832),(304,842),(294,918),(260,918)],(282,834),.5,1.7,-19); sway("bundle",[(372,940),(456,932),(448,1042),(398,1046)],(418,930),1.2,2.1,-19)
sway("coat",[(396,835),(462,828),(458,938),(394,928)],(438,800),1.1,2.6,-22); sway("skirt-step",[(598,735),(752,735),(778,842),(648,852)],(672,705),.95,2.5,-22); sway("rope",[(745,742),(992,556),(998,582),(752,770)],(994,570),.65,1.3,-31)

# a cloud lies over them and goes, a small one follows
for i,(xs,y,k,f) in enumerate([([(0,1300),(11,1300),(24,6300)],1900,6.6,.40),([(0,-3200),(24.5,-3200),(41.5,5600)],2100,4.4,.42)]):
    n=f"shade{i+1}"; s.d["cast"].append({"name":n,"rig":"../assets/cloud-shade/cloud-shade.rig.json","at":[0,y],"scale":[k,k*1.05],"pin":[450,350],"z":10}); s.put(0,n,None,"fade",f)
    for t,x in xs+[(L,xs[-1][1])]: s.put(t,n,None,"move",[x,0])
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))

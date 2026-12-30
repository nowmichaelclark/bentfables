import json,sys
from PIL import Image
V=dict(far=(215,30,6100),near=(1750,420,2880)); B={"tail":(520,2640),"eye":(2740,1270)}; Q={"far":(2250,1950),"near":(2700,1700)}
def at(v,n): x,y,w=V[v]; a,b=Q[v] if n=="breath" else B[n]; return round((a-x)*2880/w),round((b-y)*2880/w)
def comp(v,parts):
    p=Image.open(f"assets/lion-{v}/parts/body.png").convert("L")
    for n,k in parts:
        f=f"lion-tail-{k:02d}" if n=="tail" else f"lion-{v}-{n}-{k}"; r=json.load(open(f"assets/{f}/{f}.rig.json"))["parts"][0]; i=Image.open(f"assets/{f}/parts/body.png").convert("LA"); o=at(v,n)
        p.paste(i.getchannel(0),(o[0]-r["pin"][0],o[1]-r["pin"][1]),i.getchannel(1))
    return p
if __name__=="__main__":
    O=Image.new("L",(1800,1700))
    for j,k in enumerate((None,2,4,7)): O.paste(comp("near",[("eye",k)] if k else []).crop((950,820,1300,1120)).resize((448,384),3),(j*450,0))
    for j,k in enumerate((None,14,26,34,44,54)): O.paste(comp("far",[("tail",k)] if k else []).crop((60,1080,960,1700)).resize((598,412)),(j%3*600,390+j//3*420))
    for j,k in enumerate((None,3,5)): O.paste(comp("far",[("breath",k)] if k else []).resize((598,449)),(j*600,1240))
    O.save(sys.argv[1])

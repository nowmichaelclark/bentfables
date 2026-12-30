import json,sys
from PIL import Image
V=dict(far=(645,490,4290),near=(1230,2240,2040)); B={"left":(1230,140),"right":(3120,140),"end":(900,2800)}
def ka(v,n): x,y,w=V[v]; a,b=B[n]; return max(0,round((a-x)*2880/w)),max(0,round((b-y)*2880/w))
def comp(v,parts):
    p=Image.open(f"assets/parlor-{v}/parts/body.png").convert("L")
    for n,k in parts:
        if not k: continue
        f=f"parlor-{v}-{n}-{k:02d}"; r=json.load(open(f"assets/{f}/{f}.rig.json"))["parts"][0]; i=Image.open(f"assets/{f}/parts/body.png").convert("LA"); o=ka(v,n)
        p.paste(i.getchannel(0),(o[0]-r["pin"][0],o[1]-r["pin"][1]),i.getchannel(1))
    return p
if __name__=="__main__":
    O=Image.new("L",(1800,2030))
    for j,(v,q) in enumerate((("far",()),("far",(("left",8),("right",5),("end",7))),("far",(("left",16),("right",10),("end",14))),("near",()),("near",(("end",7),)),("near",(("end",14),)))):
        O.paste(comp(v,q).resize((900,675),Image.LANCZOS),(j%2*900,j//2*677))
    O.save(sys.argv[1])

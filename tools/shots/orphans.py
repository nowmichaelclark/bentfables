# files in scenes/shots that nothing uses: a name must be missing from every scene and from every rig that is in use
import glob,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../scenes'))
t='\n'.join(open(f).read() for f in glob.glob('*.scene.json'))
rigs={f:open(f).read() for f in glob.glob('shots/*.rig.json')}
live={f for f in rigs if os.path.basename(f)[:-9] in t}
r='\n'.join(rigs[f] for f in live)
o=[]
for f in sorted(glob.glob('shots/*')):
    if os.path.isdir(f): continue
    b=os.path.basename(f)
    if f in live or (f not in rigs and (os.path.splitext(b)[0] in t or os.path.splitext(b)[0] in r)): continue
    o.append(f)
for f in o: print(os.path.getsize(f)//1024,'KB',f)
print(len(o),'files',sum(map(os.path.getsize,o))//2**20,'MB; rigs in use',len(live),'of',len(rigs))

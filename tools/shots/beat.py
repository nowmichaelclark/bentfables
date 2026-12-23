"""beat.py NAME... or sN: how far the big hits of the picture are from the beats of the sound.
Reads the video that `kit.py render NAME` made, and the bpm in the scene file. Three processes at most.
Sound: onsets are peaks of the spectral flux. The beat grid is 60/bpm; its start is fitted to the onsets.
Picture: a hit is a peak in the rise of the frame-to-frame change (a small grey picture, 30 a second)."""
import sys,json,re,subprocess
from multiprocessing import Pool
import numpy as np
import pathlib;HERE=pathlib.Path(__file__).resolve();SC=str(HERE.parents[2])+"/scenes/shot-%s.scene.json";WORK=str(pathlib.Path.home())+"/.cache/bentfables/shots/";HOP=.005
def raw(*a):return subprocess.run(['ffmpeg','-v','error','-threads','1',*a,'-'],capture_output=True).stdout
def onsets(fn):
    a=np.frombuffer(raw('-i',fn,'-vn','-ac','1','-ar','16000','-f','s16le'),'<i2')/32768.;w=512;h=int(16000*HOP);a=np.pad(a,(w//2,w))
    n=(len(a)-w)//h;I=np.arange(w)[None]+h*np.arange(n)[:,None];M=np.log1p(100*np.abs(np.fft.rfft(a[I]*np.hanning(w),axis=1)))
    f=np.maximum(0,M[3:]-M[:-3]).sum(1);f=np.concatenate([np.zeros(3),f]);return f
def peaks(v,gap,lo):
    o=[]
    for i in np.argsort(-v):
        if v[i]<lo:break
        if all(abs(i-j)>=gap for j in o):o.append(int(i))
    return sorted(o)
def phase(f,b):
    """The start of the beat grid (0 to b) that has the most onset strength on it."""
    T=np.arange(len(f))*HOP;best=[]
    for p in np.arange(0,b,HOP):
        k=np.round((np.arange(p,T[-1],b))/HOP).astype(int);best.append(np.mean([max(f[max(0,i-2):i+3]) for i in k if i<len(f)]))
    return best
def picture(fn):
    W,H=96,72;v=np.frombuffer(raw('-i',fn,'-an','-vf',f'scale={W}:{H}:flags=area,format=gray','-f','rawvideo'),np.uint8).reshape(-1,H,W).astype(float)
    d=np.concatenate([[0],np.abs(np.diff(v,axis=0)).mean((1,2))]);r=np.zeros(len(d))
    for i in range(3,len(d)):r[i]=d[i]-np.median(d[max(1,i-4):i])
    return d,np.maximum(0,r)
def hits(fn):
    """(time, size): a sudden start of motion; or, when the motion stops at once after it (a landing), that stop."""
    d,r=picture(fn);dd=np.concatenate([np.maximum(0,d[:-1]-d[1:]),[0]]);o=[]
    for i in peaks(r,8,.30*max(r)):
        j=i+int(np.argmax(dd[i:i+5]));o.append(((j+1 if dd[j]>.8*r[i] and j>i else i)/30,float(r[i])))
    return sorted(sorted(o,key=lambda q:-q[1])[:12])
def one(n):
    fn=WORK+n+'.raw.mp4';bpm=float(re.search(r'bpm=([\d.]+)',json.load(open(SC%n))['music']['request'])[1]);b=60/bpm;f=onsets(fn);B=phase(f,b)
    near=[i for i in range(len(B)) if .04<=i*HOP<=.125];P=near[int(np.argmax([B[i] for i in near]))]*HOP;s=B[int(round(P/HOP))]/max(B)
    on=[i*HOP for i in peaks(f,16,.35*np.percentile(f,99.5))];h=b/2;out=[]
    for t,z in hits(fn):
        k=round((t-P)/h);out.append((t,z,t-P-k*h,min(((abs(t-x),t-x) for x in on),default=(9,9))[1],k/2))
    return n,bpm,b,P,s,on,out
if __name__=='__main__':
    A=sys.argv[1:];v='-v' in A;A=[a for a in A if a[0]!='-'];N=[];tot=0
    for a in A:N+=re.findall(r"Shot\('([\w-]+)'",open(str(HERE.parent)+"/"+a+'.py').read()) if re.fullmatch(r's\d\w?',a) else [a]
    print('* = main hit (at least half of the biggest). OFF = more than 0.08 s from a half beat and 0.05 s from an onset.')
    with Pool(3) as p:
        for n,bpm,b,P,s,on,out in p.imap(one,N):
            top=max(y[1] for y in out);bad=[x for x in out if x[1]>=.5*top and abs(x[2])>.08 and abs(x[3])>.05];tot+=bool(bad)
            print(f"{n}: bpm {bpm:g}, first beat {P:.3f} s (strength {s:.2f}), OFF {len(bad)}")
            if v or bad:print('   '+'  '.join(f"{'*' if x[1]>=.5*top else ''}{x[0]:.2f} (beat {x[4]:g} {x[2]:+.2f}, sound {x[3]:+.2f}){' OFF' if x in bad else ''}" for x in out))
    print(f'{tot} of {len(N)} shots have a main hit off the beat')

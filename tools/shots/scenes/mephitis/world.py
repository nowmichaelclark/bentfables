# the world of the walk, in metres: F, the horizon and the eye as in tools/shots/mephitis_walk_scene.py
import sys,os,json,random;sys.argv=sys.argv[:1]
from quiet import *
from rows import ground,spread,KINDS
from math import log,exp
F=2400;ZS=6.92;XS=1.755      # where she lies
def key(t,P):
    if t<=P[0][0]:return P[0][1]
    for (a,p),(b,q) in zip(P,P[1:]):
        if t<=b:return mix(p,q,ss(a,b,t))
    return P[-1][1]
PPM={'158':434,'262':335,'467':434,'440':600,'25':250,'168':250}

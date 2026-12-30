# The last piece of ice: read by tools/shots/story_kit.py, which has fig(), night() and the others.
# ==== the swell: six pictures that go over into each other, one after the other
PT=.85
def turnw(i,opaque):
    """how strong picture i (0 to 5) is at time t"""
    def g(t):
        u=(t/PT)%6;n=int(u);f=u-n
        if not opaque:return (1-f if i==n else f if i==(n+1)%6 else 0)
        if n<5:return 1 if i==n else f if i==n+1 else 0
        return 1 if i==0 else 1-f if i==5 else 0
    return g
def water(on,x=1440,y=1080,k=2.05,cx=1024,cy=528,z=-60):
    for i in range(6):fig(nm('wa'),f'lastice-water-{i+1}',x+(0-cx)*k,y+(0-cy)*k,k,z+i,on,al=turnw(i,True))
def mirr(on,what,x,y,k,z,f=None,flip=1,a=1):
    for i in range(6):
        w=turnw(i,False);fig(nm('mi'),f'lastice-{what}-mirror-{i+1}',x,y,k,z,on,f,15,flip=flip,al=lambda t,w=w:a*w(t))
# the water line of the floe, from its middle (last_ice.py, floe() writes it)
LINE=[[-1120.0, 0.0], [-1083.0, 0.0], [-1045.0, 0.0], [-1007.0, 38.66505005944276], [-969.0, 95.92479629472632], [-931.0, 140.30286028571646], [-893.0, 164.38934906772647], [-855.0, 191.96462971951428], [-817.0, 207.30553475723673], [-779.0, 218.06086172118944], [-741.0, 221.0266765409251], [-703.0, 226.13634272381785], [-665.0, 229.52869276575825], [-627.0, 233.45984277456898], [-589.0, 243.4488101300442], [-551.0, 246.70147642795098], [-513.0, 244.371189202476], [-475.0, 240.19234865153874], [-437.0, 228.2318255546129], [-399.0, 234.60147079805563], [-362.0, 232.94522313591438], [-324.0, 227.38559979877982], [-286.0, 223.7234944158082], [-248.0, 224.2695454761008], [-210.0, 230.43768971452744], [-172.0, 226.99147772817673], [-134.0, 223.85414495652708], [-96.0, 227.77783741803137], [-58.0, 218.66538958078888], [-20.0, 211.64049664065192], [18.0, 209.05419096816604], [56.0, 211.11009060898664], [94.0, 211.24966308434216], [132.0, 209.03917497968348], [170.0, 212.45139731545805], [208.0, 219.08793112849798], [246.0, 229.92179656201347], [284.0, 235.2330473047582], [322.0, 239.9399109651464], [360.0, 239.10473613789657], [397.0, 237.91101390664187], [435.0, 238.73208052897303], [473.0, 236.48762224236452], [511.0, 231.69936939466186], [549.0, 229.7175558927379], [587.0, 220.7526062423243], [625.0, 222.05295278222206], [663.0, 227.8718064157963], [701.0, 226.968452984475], [739.0, 227.30492869192028], [777.0, 230.00824845771854], [815.0, 230.43206304336877], [853.0, 224.25868663183746], [891.0, 212.5368089992645], [929.0, 198.29640107798923], [967.0, 176.41854850321886], [1005.0, 143.52141799067272], [1043.0, 112.55963616331132], [1081.0, 76.73449645029052], [1119.0, 0.0]]
SK={'looks':.88,'faces':.98,'shuts':.93,'lies':.84}
def last():return s.cast[-1]['name']
def cut(c0,of,P):
    for m in s.cast[c0:]:s.more.setdefault(m['name'],{}).update(inside=dict(of=of,points=[[float(a),float(b)] for a,b in P]))
def clip_(c0,Y,above):
    P=[(-900,-900),(3800,-900),(3800,Y),(-900,Y)] if above else [(-900,Y),(3800,Y),(3800,3200),(-900,3200)]
    for m in s.cast[c0:]:s.more.setdefault(m['name'],{}).update(inside=dict(points=[[float(a),float(b)] for a,b in P]))
br=lambda t,p=0:.5-.5*cos(2*pi*(t+p)/3.9)
def rimf(on,x,y,w,z,f=None):
    k=w/1500
    for i in range(6):fig(nm('ri'),f'lastice-rim-{i+1}',x,y,1,z,on,(lambda t:dict(f(t),sx=k,sy=max(.7,min(1.2,k)))) if f else (lambda t:dict(sx=k,sy=max(.7,min(1.2,k)))),15,al=turnw(i,False))
def ice(on,x,y,k,part='',go=None,rock=None,z=0,tips=None):
    """a floe or a half: the middle of its top (of the whole one) on x, y. The water line stays in the water, the ice tips in it"""
    z+=10 if part=='-right' else 0
    r=rock or calm;g=go or (lambda t:0);n='floe'+part;mid={'':0,'-left':-520*k,'-right':560*k}[part]
    def way(sgn):
        def h(t):a=math.radians(sgn*r(t)[0]);return dict(x=g(t)+mid-mid*cos(a),y=sgn*r(t)[1]-mid*sin(a),turn=sgn*r(t)[0])
        return h
    still=lambda t:dict(x=g(t))
    tips=(rock is not None) if tips is None else tips            # calm: the wet edge hides the little that it moves
    if tips:fig(nm('host'),'lastice-crack',x,y,k,z-9,on,still,24,al=0)
    H=last()
    up=LINE and [(-1300,-900)]+[(a,b+2) for a,b in LINE]+[(1300,-900)];dn=[(-1300,900)]+[(-1300,LINE[0][1])]+[(a,b) for a,b in LINE]+[(1300,LINE[-1][1]),(1300,900)]
    fig(nm('ft'),f'lastice-{n}-foot',x,y,k,z-5,on,way(1),24)
    for i in range(6):
        w=turnw(i,False);fig(nm('mi'),f'lastice-{n}-mirror-{i+1}',x,y,k,z-4,on,way(-1),15,al=w)
    if tips:c0=len(s.cast);fig(nm('su'),'lastice-'+n,x,y,k,z-3,on,way(1),24,al=.30);cut(c0,H,dn)                       # what is under the water
    c0=len(s.cast)
    if tips:fig(nm('lo'),f'lastice-{n}-low',x,y,k,z-1,on,way(1),24)
    fig(nm('fo'),'lastice-'+n,x,y,k,z,on,way(1),24)
    if tips:cut(c0,H,up)
    for i in range(6):fig(nm('we'),f'lastice-{n}-wet-{i+1}',x,y,k,z+5,on,lambda t:dict(x=g(t),y=.25*r(t)[1]),24,al=turnw(i,False))
    return dict(x=x,y=y,k=k,g=g,r=r,mid=mid,z=z)
def on_ice(on,F,pose,sx,f=None,flip=1,who='dark',size=1,deep=44,p0=0):
    """a seal on the floe F. sx: its place from the middle. deep: how far it lies to the front"""
    k=F['k'];sk=(SK[pose] if who=='dark' else .98)*k*size;X,Y=F['x'],F['y']
    def put(sgn):
        def h(t):
            d=f(t) if f else {};a=math.radians(sgn*F['r'](t)[0]);px=sx*k+d.get('x',0)*k-F['mid']
            return dict(x=F['g'](t)+F['mid']+px*cos(a)-sx*k,y=sgn*F['r'](t)[1]+px*sin(a)+sgn*(d.get('y',0)*k),turn=sgn*F['r'](t)[0]+sgn*d.get('turn',0))
        return h
    mirr(on,f"{who}-{'looks' if who=='pale' else pose}",X+sx*k,Y+(deep+2*128+20)*k,sk,F['z']-6,put(-1),flip,.8)
    p=put(1)
    for w,v,al in((1150,.15,.95),(900,.10,.9)):fig(nm('sh'),'clover-shade',X+sx*k,Y+(deep-2)*k,w*sk/480,F['z']+1,on,lambda t,v=v:dict(p(t),sy=v),15,al=al)
    yy=Y+(deep+6)*k
    fig(nm('se'),f'lastice-{who}-{pose}',X+sx*k,yy,sk,F['z']+2,on,p,24,flip=flip);fig(nm('sb'),f'lastice-{who}-{pose}-in',X+sx*k,yy,sk,F['z']+3,on,p,24,flip=flip,al=lambda t:br(t,p0))
def head(on,pose,x,y,k,f=None,flip=1,z=20):
    g=lambda t:(f(t) if f else {});b=lambda t:6*sin(2*pi*t/3.3)
    c0=len(s.cast);mirr(on,'pale-'+pose,x,y,k,z-2,lambda t:dict(x=g(t).get('x',0),y=-g(t).get('y',0)-b(t)*.6),flip);clip_(c0,y-2,False)
    c0=len(s.cast);fig(nm('hd'),'lastice-pale-'+pose,x,y,k,z,on,lambda t:dict(x=g(t).get('x',0),y=g(t).get('y',0)+b(t)+4,turn=g(t).get('turn',0)+.7*sin(2*pi*t/4.7)),24,flip=flip);clip_(c0,y+3,True)
def hrim(on,x,y,w,z=22,f=None):rimf(on,x,y+2,w,z,f)
def ring(at,x,y,k0,k1,long=3.0,z=18,al=.9,flip=1):
    """one ring: young, then old and wide, uneven, it fades out"""
    A=[(at,at+long)];u=lambda t:min(1,max(0,(t-at)/long));sz=lambda t:k0+(k1-k0)*u(t)**.75
    fig(nm('rg'),'lastice-ring-1',x,y,1,z,A,lambda t:dict(sx=sz(t),sy=sz(t)),15,flip=flip,al=lambda t:al*min(1,u(t)*9)*(1-ss(.25,.6,u(t))))
    fig(nm('rh'),'lastice-ring-2',x,y,1,z,A,lambda t:dict(sx=sz(t),sy=sz(t)),15,flip=-flip,al=lambda t:al*ss(.2,.55,u(t))*(1-ss(.6,1,u(t))))
dk=lambda t,a,w=1.0,d=.9:(e(-(t-a)*d)*sin(2*pi*w*(t-a)) if t>a else 0)
calm=lambda t:(.75*sin(2*pi*t/5.1),5*sin(2*pi*t/4.3+1))
def view(on,name,k,x=1440,y=1080,f=None,flip=1,pic=None):
    """a whole photo, near: very slow, never quite still"""
    m=lambda t:dict(x=7*sin(2*pi*t/7.3),y=6*sin(2*pi*t/5.2+1),turn=.35*sin(2*pi*t/6.1),**({} if not f else f(t)))
    if name in('head','front'):
        for i in range(6):fig(nm('vw'),f'lastice-view-{name}-{i+1}',x,y,k,50+i,on,m,15,flip=flip,al=turnw(i,True))
    else:
        fig(nm('vw'),'lastice-view-'+name,x,y,k,50,on,m,15,flip=flip);fig(nm('vi'),f'lastice-view-{name}-in',x,y,k,51,on,m,15,flip=flip,al=lambda t:br(t))
        fig(nm('vn'),f'lastice-view-{name}-nose',x,y,k,52,on,m,15,flip=flip,al=lambda t:ss(.55,.9,br(t,.5)))
    return m
def lids(on,k,m,T,x=1440,y=1080,flip=1):
    """T: list of (from, to) with the eye shut"""
    st=lambda t:max([0]+[2 if a<=t<b else 1 if a-.08<=t<a or b<=t<b+.10 else 0 for a,b in T])
    for i in(1,2):fig(nm('vl'),f'lastice-view-awake-lid-{i}',x,y,k,53,on,m,30,flip=flip,al=lambda t,i=i:1 if st(t)==i else 0)
FA=dict(cy=640)
# ==== 1. one seal, one piece of ice (0-10.5)
A=[(0,5.6)];water(A);F=ice(A,1480,1290,.86);on_ice([(0,2.2)],F,'looks',-60);on_ice([(2.2,4.2)],F,'lies',-60);on_ice([(4.2,5.6)],F,'shuts',-60)
A=[(5.6,10.5)];view(A,'asleep',4.05,x=1530)
# ==== 2. a head (10.5-21)
HX,HY=960,1740;rise=lambda t:dict(y=600*(1-ss(12.6,14.2,t))-12*sin(pi*ss(14.0,15.0,t)))
A=[(10.5,16.6)];water(A,k=2.6,cy=640);F=ice(A,1930,930,.55);on_ice(A,F,'shuts',-60)
ring(11.1,HX,HY,.10,.8,2.6);ring(12.0,HX,HY,.15,1.1,2.8,flip=-1)
for i in range(3):ring(13.0+1.5*i,HX,HY+8,.75,1.45,3.2,17,.8,(-1)**i)
head([(12.5,16.6)],'near',HX,HY,.80,rise,flip=-1);hrim([(13.2,16.6)],HX-20,HY,1200)
A=[(16.6,21)];view(A,'head',1.58,x=1400,y=1020,flip=-1)
# ==== 3. it opens its eye, and shuts it (21-30)
A=[(21,26.4)];m=view(A,'awake',3.35);lids(A,3.35,m,[(20,21.9),(23.9,24.05),(25.2,27)])
A=[(26.4,30)];water(A,k=2.6,cy=640);F=ice(A,1930,930,.55);on_ice(A,F,'shuts',-60)
head([(26.4,28.6)],'near',HX,HY,.80,lambda t:dict(y=620*ss(27.4,28.6,t)),flip=-1);hrim([(26.4,28.1)],HX-20,HY,1200)
ring(26.4,HX,HY+8,.8,1.4,2.6,17,.8);ring(27.8,HX,HY,.55,1.5,2.2);ring(28.4,HX,HY,.15,1.2,1.6,flip=-1)
# ==== 4. three pushes (30-50.4)
P1,P2,P3=32.6,37.0,45.2;W4=[(30,40.3),(43.4,49.0)];A=[(30,40.3),(43.4,50.4)];water(A,k=2.42,cy=606)
RK=lambda t:(calm(t)[0]+6.5*dk(t,P1,.50,.75)-8*dk(t,P2,.46,.7)+11*dk(t,P3,.45,.8),calm(t)[1]-30*dk(t,P1,.50,.8)-36*dk(t,P2,.46,.75)-52*dk(t,P3,.45,.8))
F=ice(W4,1440,1230,1.02,rock=RK);slip=lambda t:60*ss(P2+.3,P2+1.2,t)
on_ice([(30,32.8),(43.4,45.35)],F,'shuts',-80,lambda t:dict(x=slip(t)));on_ice([(32.8,35.4)],F,'faces',-80);on_ice([(35.4,37.15)],F,'shuts',-80,lambda t:dict(x=slip(t)))
on_ice([(37.15,40.3)],F,'looks',-80,lambda t:dict(x=slip(t),turn=2*dk(t,P2+.1,1.1,1.3)));on_ice([(45.35,49.0)],F,'faces',-80,lambda t:dict(x=slip(t),turn=2.5*dk(t,P3+.15,1.0,1.1)))
def under(a,b,x0,x1,y,k=.9,flip=1):fig(nm('us'),'lastice-pale-side',0,y,k,-20,[(a,b)],lambda t:dict(x=x0+(x1-x0)*(t-a)/(b-a),sy=-.55,turn=2*sin(3*t)),15,flip=flip,al=lambda t:.20*min(1,(t-a)*2,(b-t)*2))
under(30.6,32.7,-500,900,1850);ring(30.4,420,1830,.15,1.0,2.6,-19);ring(P1+.1,1050,1560,.7,1.7,3.0,6);ring(P1+.9,1100,1570,.6,1.6,2.8,6,.7,-1)
under(34.9,37.1,3300,2050,1860,flip=-1);ring(34.7,2560,1840,.15,1.0,2.6,-19);ring(P2+.1,1880,1560,.7,1.7,3.0,6,.9,-1)
under(43.4,45.3,1420,1500,1930,1.25);ring(43.6,1480,1900,.2,1.2,2.4,-19);ring(P3+.1,1460,1560,1.0,2.0,3.0,6,1);ring(P3+.8,1460,1570,.9,1.9,3.0,6,.8,-1)
# between them it scratches (40.3-43.4)
A=[(40.3,43.4)];m=view(A,'awake',3.35);lids(A,3.35,m,[(40,40.7),(42.6,43.5)])
sc=lambda t:.5+.5*sin(2*pi*3.1*t) if 41.0<=t<42.4 else -1
for i in(1,2):fig(nm('vs'),f'lastice-view-awake-scratch-{i}',1440,1080,3.35,52,A,m,30,al=lambda t,i=i:0 if sc(t)<0 else (sc(t) if i==2 else 1-sc(t)))
# the line
def withF(t):r=RK(t);return dict(turn=r[0],y=r[1])
for a,b,al in((47.5,47.7,.45),(47.7,49.0,1)):fig(nm('ck'),'lastice-crack',1440,1230,1.02,1,[(a,b)],withF,24,al=al)
part=lambda t:95*ss(49.0,50.4,t);R4=lambda t:(RK(t)[0]-2.2*ss(49.0,49.5,t)*(1-ss(49.6,50.4,t)),RK(t)[1]);Lf=ice([(49.0,50.4)],1440,1230,1.02,'-left',lambda t:-part(t),R4);ice([(49.0,50.4)],1440,1230,1.02,'-right',lambda t:part(t)*.7,lambda t:(RK(t)[0]+2.2*ss(49.0,49.5,t)*(1-ss(49.6,50.4,t)),RK(t)[1]))
on_ice([(49.0,50.4)],dict(Lf,z=12),'faces',-80,lambda t:dict(x=60-120*ss(49.05,49.5,t),turn=-3*ss(49.05,49.35,t)*(1-ss(49.5,50.1,t))));ring(49.2,1640,1560,.3,1.4,2.0,6,.9)
# ==== 5. near: it holds on. Then it drifts, and looks back (50.4-65)
A=[(50.4,51.6)];water(A,k=4.4,cy=600);N5=lambda t:(calm(t)[0]-5*dk(t,50.4,.8,1.2),calm(t)[1]*2-40*dk(t,50.45,.9,1.4));F=ice(A,2750,1120,2.5,'-left',lambda t:-60*(t-50.4),N5);on_ice(A,F,'faces',-560,lambda t:dict(x=-30*ss(50.5,50.9,t)))
rl=lambda t:(calm(t)[0]*2+2.5*dk(t,51.0,.4,.35),calm(t)[1]);rr_=lambda t:(-calm(t+1.7)[0]*2-2*dk(t,51.0,.38,.35),calm(t+1.7)[1])
A=[(51.6,56.0)];water(A);gl=lambda t:-110-58*(t-51.6);gr=lambda t:150+14*(t-51.6)
F=ice(A,1500,1290,.86,'-left',gl,rl);on_ice([(51.6,53.2)],F,'faces',-520);on_ice([(53.2,56.0)],F,'lies',-500,flip=-1);ice(A,1500,1290,.86,'-right',gr,rr_,tips=False)
A=[(56.0,61.6)];m=view(A,'awake',3.35,flip=-1);lids(A,3.35,m,[(57.9,58.05),(60.3,60.5)],flip=-1)
A=[(61.6,65.2)];water(A);F=ice(A,1500,1290,.86,'-left',lambda t:-560-30*(t-61.6),rl,tips=False);on_ice(A,F,'lies',-500,flip=-1);ice(A,1500,1290,.86,'-right',lambda t:gr(56)+10*(t-61.6),rr_,tips=False)
head([(62.6,65.2)],'front',1500,1760,.64,lambda t:dict(y=270*(1-ss(62.7,63.7,t))),z=20);hrim([(63.1,65.2)],1500,1760,440)
ring(61.9,1500,1760,.08,.6,2.0);ring(63.1,1500,1762,.25,.85,2.0,17)
# ==== 6. the empty half (65.2-75)
A=[(65.2,68.4)];view(A,'front',3.15,x=1300,y=1050)
A=[(68.4,75)];water(A,k=2.5,cy=620);CL=71.0
rq=lambda t:(calm(t)[0]-9*dk(t,CL,.40,.6),calm(t)[1]+46*dk(t,CL,.40,.65));F=ice(A,760,1230,1.18,'-right',None,rq)
head([(68.4,70.6)],'side',480,1780,.62,lambda t:dict(y=560*ss(69.7,70.5,t),x=60*ss(68.6,69.6,t)),z=20);hrim([(68.4,70.2)],480,1780,820,f=lambda t:dict(x=60*ss(68.6,69.6,t)))
ring(68.4,520,1786,.45,1.0,2.2,17,.8);ring(70.0,560,1780,.4,1.4,2.4);ring(CL,1200,1640,.5,1.7,3.0,6,1);ring(CL+.7,1250,1650,.4,1.6,3.0,6,.8,-1)
on_ice([(CL,75)],F,'looks',600,lambda t:dict(x=-110*(1-ss(CL,CL+.6,t)),y=70*(1-ss(CL,CL+.45,t)),turn=-5*(1-ss(CL,CL+.8,t))),flip=-1,who='pale',size=.92,p0=1.3)
# ==== 7. side by side (75-93)
A=[(75,83.6)];water(A);T7=81.4;c7=lambda t:max(0,1-min(1,max(0,(t-75)/(T7-75)))**.9)
ga=lambda t:-430*c7(t)-5*dk(t,T7,.5,.6);gb=lambda t:190*c7(t)+8*dk(t,T7,.5,.6)
same=lambda t:ss(T7,T7+2,t);ra=lambda t:(calm(t)[0]*(2-same(t))+1.8*dk(t,T7,.5,.6),calm(t)[1]);rb=lambda t:(calm(t+1.7*(1-same(t)))[0]*(2-same(t))-1.8*dk(t,T7,.5,.6),calm(t+1.7*(1-same(t)))[1])
F=ice(A,1440,1290,.86,'-left',ga,ra,tips=False);on_ice(A,F,'lies',-500,flip=-1);G=ice(A,1440,1290,.86,'-right',gb,rb,tips=False);on_ice(A,G,'looks',590,flip=-1,who='pale',size=.92,p0=1.3);ring(T7,1500,1520,.15,.8,2.2,6)
A=[(83.6,88.4)];water(A,k=4.6,cy=590);F=ice(A,1470,1330,2.35,'-left',None,lambda t:(calm(t)[0]*.6,calm(t)[1]*2),tips=False);G=ice(A,1470,1330,2.35,'-right',None,lambda t:(calm(t)[0]*.6,calm(t)[1]*2),tips=False)
on_ice([(83.6,85.4)],F,'lies',-500,flip=-1);on_ice([(85.4,88.4)],F,'shuts',-470,flip=-1);on_ice([(83.6,86.9)],G,'looks',590,flip=-1,who='pale',size=.92,p0=1.3);on_ice([(86.9,88.4)],G,'rests',590,flip=-1,who='pale',size=.92,p0=1.3)
A=[(88.4,L)];water(A);F=ice(A,1440,1290,.86,'-left',None,calm,tips=False);G=ice(A,1440,1290,.86,'-right',None,calm,tips=False);on_ice(A,F,'shuts',-470,flip=-1);on_ice(A,G,'rests',590,flip=-1,who='pale',size=.92,p0=1.3)
rs=random.Random(3)
for j,(kd,n_,k_,v,al,t0) in enumerate((('far',1,1.6,150,.55,80),('far',2,2.0,200,.60,82),('mid',1,2.2,290,.45,84))):
    tall=1720*k_;span=max(tall*2,tall+2300)
    for q in range(2):
        pos=lambda t,q=q,v=v,span=span:(t*v/span+q/2)%1
        fig(nm('sn'),f'snowfall-{kd}-{n_}',1440,0,k_,80+j,[(t0,L)],lambda t,pos=pos,tall=tall,span=span,j=j:dict(x=120*(pos(t)-.5)+30*sin(.5*t+j),y=-tall/2-70+pos(t)*span),6,al=lambda t,pos=pos,al=al,t0=t0,v=v,span=span:0 if pos(t)<1.05*v/span/3 or pos(t)>1-1.05*v/span/3 else al*ss(t0,t0+4,t))

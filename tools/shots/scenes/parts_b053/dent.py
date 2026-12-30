# dents in snow: a height map, lit by the sun from the upper left, cut into soft levels of shade and light
def box(A,r):
    r=max(1,int(round(r)))
    for ax in(0,1):
        P=np.pad(A,[(r+1,r) if a==ax else (0,0) for a in(0,1)],mode='edge');C=np.cumsum(P,axis=ax);n=A.shape[ax];hi=np.take(C,np.arange(2*r+1,2*r+1+n),axis=ax);lo=np.take(C,np.arange(0,n),axis=ax);A=(hi-lo)/(2*r+1)
    return A
soft=lambda A,r:box(box(box(A,r*.6),r*.6),r*.6)
def nz(shape,per,seed):
    q=np.random.RandomState(seed);h,w=shape;c=q.rand(int(h/per)+3,int(w/per)+3);return soft(np.asarray(Image.fromarray(c.astype(np.float32)).resize((w,h),Image.BICUBIC)).astype(float),2)
def comps(M,least=7):
    M=np.pad(M,2);lab=np.zeros(M.shape,bool);out=[]
    for y0,x0 in zip(*np.nonzero(M)):
        if lab[y0,x0]:continue
        st=[(int(y0),int(x0))];lab[y0,x0]=True;c=[]
        while st:
            y,x=st.pop();c.append((y,x))
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                if M[y+a,x+b] and not lab[y+a,x+b]:lab[y+a,x+b]=True;st.append((y+a,x+b))
        if len(c)>=least:out.append(np.array(c))
    return out
def ringpts(c):
    y0,x0=c.min(0)-2;h,w=c.max(0)-c.min(0)+5;g=np.zeros((h,w),bool);g[c[:,0]-y0,c[:,1]-x0]=True
    # a hole inside? cut the piece in two, so that no hole is filled
    o=np.zeros_like(g);st=[(0,0)];o[0,0]=True
    while st:
        y,x=st.pop()
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if 0<=y+a<h and 0<=x+b<w and not g[y+a,x+b] and not o[y+a,x+b]:o[y+a,x+b]=True;st.append((y+a,x+b))
    H=~g&~o
    if H.sum()>5 and len(c)>24:
        hy,hx=np.argwhere(H).mean(0);L_=[];cut=(c[:,1]-x0)<hx if w>=h else (c[:,0]-y0)<hy
        for part in(c[cut],c[~cut]):
            if len(part)>=7:
                m=np.zeros((h+4,w+4),bool);m[part[:,0]-y0,part[:,1]-x0]=True
                for q in comps(m):L_+=ringpts(q-2+np.array([y0,x0]))
        return L_
    ys,xs=np.nonzero(g);p0=p=(int(ys[0]),int(xs[0]));D=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)];d=0;P=[p]
    for _ in range(6000):
        for e in range(8):
            q=(d+6+e)%8;m=(p[0]+D[q][0],p[1]+D[q][1])
            if g[m]:p=m;d=q;break
        if p==p0 and len(P)>3:break
        P.append(p)
    n=len(P);z=3 if n>40 else 2;P=[(sum(P[(i+j)%n][1] for j in(-1,0,1))/3+x0-2,sum(P[(i+j)%n][0] for j in(-1,0,1))/3+y0-2) for i in range(0,n,z)];return [P] if len(P)>2 else []
SH=(.10,.20,.32,.46,.62,.80);LT=(.12,.28,.50)
def press(nm,H,X0,Y0,Q,gain,plan,shade=.075,lit=.34):
    """H: depth in snow (1 = deep, below 0 = thrown snow). plan: (how full, from, to) for each state"""
    tot=0
    for si,(fill,t0,t1,t2,t3) in enumerate(plan):
        h=np.where(H>0,np.maximum(0,H-fill*.95)*(1-.25*fill),H*(1-fill));h=soft(h,1+2.2*fill)
        gy,gx=np.gradient(h);sl=(gx+gy)*.7071*gain;g=(lambda t0,t1,t2,t3:lambda t:(ss(t0,t1,t) if t1>t0 else 1)*(1-ss(t2,t3,t)))(t0,t1,t2,t3)
        sl=sl+np.clip(h,0,1)*.10*gain/6          # the floor of a deep dent sees less sky
        for li,(lv,sign) in enumerate([(v,1) for v in SH]+[(v,-1) for v in LT]):
            PP=[]
            for c in comps(sl*sign>lv):PP+=ringpts(c)
            if not PP:continue
            PP=[[(round(X0+x*Q,1),round(Y0+y*Q,1)) for x,y in P] for P in PP];tot+=sum(map(len,PP))
            (blk if sign>0 else pap)(f'{nm}-{si}-{li}',-40 if sign>0 else -41,many(PP),(lambda g,a:lambda t:a*g(t))(g,shade if sign>0 else lit))
    print(nm,'points',tot)
PLAN=[(0,0,0,49,55),(.30,49,55,55,61),(.58,55,61,61,67),(.80,61,67,66,72)]

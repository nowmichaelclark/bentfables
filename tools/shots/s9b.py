@shot
def long_catch():
    s=Shot('long-catch',9,.1,(909,120));b=.5;WL=1640;dk(s,'ga-lake',.7,1.15,depth=.3,scale=1.3)
    BX,BH=760,1050;J=[1.2+.5*i for i in range(12)]
    pull=lambda t:sum(ss(q,q+.22,t)*430 for q in J if q<6.6)
    tug=lambda t:sum(sin(pi*lin(q-.12,q+.3,t)) for q in J if q<6.6)
    w=BH*1047/850
    bf=lambda t:dict(turn=-9*tug(t)+2*sin(t*40)*(0.8<t<1.2),sy=1-.04*tug(t))
    s.put('photo-sea-rock',BX-40,WL-90,760,(.5,0),z=3);setf(s,k=1700/(mask('photo-sea-rock')[2]-mask('photo-sea-rock')[0]))
    s.put('fishing-boy',BX,WL+20,BH,(.5,1),f=bf,parts=P30(head=lambda t:5*tug(t)+6*ss(7.2,7.4,t)),z=5,rate=30)
    def tip(t):a=math.radians(bf(t)['turn']);vx,vy=.485*w,-BH*.985;return BX+vx*cos(a)-vy*sin(a),WL+20+vx*sin(a)+vy*cos(a)
    LX=1900;IT=[('pollock',330,90,(.02,.5),760),('tuba',760,0,(.62,.0),720),('holstein',800,-78,(.98,.25),1050),('church-bell',620,0,(.5,.0),600),('sturgeon',300,90,(.02,.5),1230)]
    im=tn(flat('rope-length'),.6,1).rotate(32,expand=True,resample=Image.BICUBIC);B=im.getchannel('A').getbbox();im=im.crop(B);c=im.height//2;im=im.crop((80,c-26,im.width-80,c+26))
    def seg(t):x,y=tip(t);return x,y
    fig(s,'line-a',im,0,0,16,(0,.5),f=lambda t:(lambda p:dict(x=p[0],y=p[1],sx=math.hypot(LX-p[0],-300-p[1])/(16*im.width/im.height),turn=math.degrees(math.atan2(-300-p[1],LX-p[0]))))(tip(t)),z=4,rate=30)
    sw=lambda t:30*sin(t*2.4)
    fig(s,'line-b',im,LX,0,16,(0,.5),f=lambda t:dict(x=sw(t),y=-320,sx=(WL+500)/(16*im.width/im.height) if t<1.3 else max(.01,(WL+330-pull(t)+430)/(16*im.width/im.height)),turn=90),z=2,rate=30)
    y0=WL+140
    for i,(n,h,tu,pv,ln) in enumerate(IT):
        off=y0+sum(q[4] for q in IT[:i])
        s.put(n,LX,0,h,pv,f=(lambda off,tu,i:lambda t:dict(x=sw(t)*(1-.1*i)+10*tug(t)*sin(t*40),y=off-pull(t)*(1),turn=tu+6*sin(t*3-i)+7*tug(t)*(-1)**i,show=-1500<off-pull(t)<WL+1300))(off,tu,i),z=2+(i%2),rate=30)
    # at the end of the line: the one who fishes from below
    end=y0+sum(q[4] for q in IT)
    s.put('fishing-boy',LX+120,0,980,(.5,.0),flip=True,f=lambda t:dict(x=sw(t),y=mix(2600,WL-690,ss(6.7,7.0,t))+40*spring(t-7.0,2,2.5),turn=5*sin(t*3)*(t>7)-8*sin(pi*lin(8.0,8.4,t)),show=t>6.7),parts=P30(head=lambda t:-6*ss(7.2,7.4,t)),z=3,rate=30,name='other')
    wat(s,WL,6)
    for i,q in enumerate(J[:11]):s.put('splash-fan',LX,WL+90,380,(.5,1),f=(lambda q:lambda t:(lambda u:dict(sx=.7+.6*u,sy=max(.03,1.1*max(0,sin(pi*clamp(u/.42)))**.6),show=0<=u<.42))(t-q))(q),z=5,rate=30,name=f'sp{i}')
    s.cam=lambda t:(1440,1060,mix(1.16,1.0,ss(1.2,2.4,t))+.07*ss(7,8.6,t));s.save()

@shot
def leaf_return():
    s=Shot('leaf-return',9,.8,(913,112));G=1950
    s.bg('orchard',quiet=True,depth=.3,scale=1.25);slab(s,'hay-field',5000,-20) if 0 else None
    TX,TH=850,1950;fig(s,'tree',tn(flat('winter-tree'),.0,.6),TX,G+40,TH,(.5,1),f=lambda t:dict(turn=.8*sin(t*1.2)+1.2*spring(t-6.9,2.5,3)),z=2,rate=30)
    slab(s,'leaves-ground',G-60,1,scale=1.2)
    look=[(3.0,3.9),(5.3,6.2)];n=46;trap=6.9
    # clock of the leaves: it stops while he looks
    def lk(t):return sum(max(0,min(t,c)-a) for a,c in look)
    away=lambda t:not any(a<=t<c for a,c in look)
    r_=random.Random(3);TGT=[]
    for i in range(n):a=r_.uniform(0,2*pi);q=r_.random()**.5;TGT.append((TX+560*q*cos(a),G-1330+480*q*sin(a)))
    PX=1330;MX0=2050
    for i in range(n):
        x0=PX+r_.uniform(-330,330)*(1-.3*(i%3)/3);y0=G+20-r_.uniform(0,1)*230*(1-abs(x0-PX)/430);st=1.0+.085*i;sz=ru(i+3,190,270)
        def f(t,i=i,x0=x0,y0=y0,st=st):
            c=t-lk(t);u=ss(0,.9,(c-st)/1.0);tx,ty=TGT[i];w=0 if not away(t) else 1
            x=mix(x0,tx,u)+110*sin(u*6+i)*sin(pi*u);y=mix(y0,ty,u);tu=i*47+260*u
            if 0<u<1 and not away(t):   # caught in the air: they try to look like nothing
                e=[a for a,cc in look if a<=t<cc][0];x+=2.5*sin(t*50+i)
            if t>trap+.012*i:v=t-trap-.012*i;T=.55;q=min(1,v/T);bx=MX0-150+ru(i+7,-430,430);by=G+40-ru(i+17,0,820)*(1-abs(bx-MX0+150)/560);x=mix(tx,bx,q);y=mix(ty,by,q*q)-420*sin(pi*q);tu+=400*q
            return dict(x=x,y=y,turn=tu)
        leaf(s,LV[i%14],0,0,sz,f,z=7 if i%3 else 3)
    def man(t):
        d=about(t,*[q for a,c in look for q in(a,c)],d=.06);x=path([(0,1650),(.9,2050),(9,2050)],t)[0]
        g=dict(x=x,sx=d,y=-40*abs(sin(t*8))*(t<.9),turn=4*sin(t*8)*(t<.9)+3*sin(t*5)*(t>.9 and away(t) and t<6.2),sy=1+.05*sum(spring(t-a,3,5) for a,_ in look))
        if t>6.2:g.update(sx=about(t,3.0,3.9,5.3,6.2,6.45,d=.06),y=-90*abs(sin((t-6.45)*20))*(6.45<t<trap+.2));
        if t>trap+.35:g['sy']=1-.35*ss(trap+.35,trap+.6,t)
        return g
    s.put('irate-gent',0,G+30,1150,(.5,1),f=man,parts=P30(arm=lambda t:9*sin(t*19)*(6.4<t<7.3),leg=lambda t:7*sin(t*8)*(t<.9)),z=5,rate=30)
    s.put('photo-squirrel',TX-160,G-330,1) if 0 else None
    # one leaf comes last, and sits down on top
    leaf(s,LV[2],0,0,300,lambda t:(lambda u:dict(x=mix(TX+200,MX0-150,u)+260*sin(u*9)*(1-u),y=mix(300,G-860,u),turn=60*sin(u*9)*(1-u)+20,show=t>7.4))(lin(7.4,8.5,t)),z=9)
    s.cam=lambda t:(1440+90*ss(7.2,8.5,t),1090,1.02+.09*ss(7.2,8.6,t));s.save()

@shot
def pecan_bank():
    s=Shot('pecan-bank',8.8,.05,(914,120));dk(s,'trail-leaves',.36,1.2,depth=.35);G=2060
    s.put('trunk-fir',1560,G+260,3000,(.5,1),z=0);setf(s,k=2400/1057)
    DX,DY,DH=1640,1700,1250
    P=rigof('iron-bound-door');im=flat('iron-bound-door');bb=mask('iron-bound-door');q=next(p for p in P if p['name']=='door');bd=next(p for p in P if p['name']=='body')
    ox,oy=bd['at'][0]-bd['pin'][0]+q['at'][0]-q['pin'][0],bd['at'][1]-bd['pin'][1]+q['at'][1]-q['pin'][1];dim=Image.open(A+'iron-bound-door/'+q['file']).convert('RGBA');l=Image.new('RGBA',im.size);l.paste(dim,(round(ox),round(oy)));db=l.getchannel('A').getbbox();k=DH/(bb[3]-bb[1]);c=((bb[0]+bb[2])/2,bb[3])
    one(s,'frame',im,c,DX,DY,k,z=2);W2=lambda px,py:(DX+(px-c[0])*k,DY+(py-c[1])*k)
    one(s,'dark',ink(l,.03),c,DX,DY,k,z=3)
    boom=5.085;shut=8.085
    str_=lambda t:sin(t*48)*(ss(3.7,boom,t)*(t<boom))
    op=lambda t:ss(1.0,1.3,t)*(1-ss(2.38,2.585,t))+ss(boom,boom+.06,t)*(1-ss(shut-.12,shut,t))
    hx,hy=db[2],(db[1]+db[3])/2;HX,HY=W2(hx,hy)
    one(s,'door',l,(hx,hy),HX,HY,k,f=lambda t:dict(sx=max(.12,1-.9*op(t))+.02*str_(t)+.05*spring(t-2.585,4,6)+.05*spring(t-shut,4,6)*(t>shut)+.10*max(0,str_(t))*ss(4.2,boom,t),sy=1+.05*op(t),turn=.7*str_(t)),z=6,rate=30)
    dw,dh=(db[2]-db[0])*k,(db[3]-db[1])*k;x0,y0=W2(db[0],db[1])
    NM=['acorn','walnut','pine-cone','acorn','photo-acorn','acorn'];SZ=[250,0,360,230,270,250]
    for i in range(25):
        n=NM[i%6]
        if n=='walnut':n='acorn'
        h=SZ[i%6] or 200;cx_=x0+dw*(.16+.17*(i%5));cy_=y0+dh-90-(i//5)*150-30*(i%2)
        def f(t,i=i,cx_=cx_,cy_=cy_):
            g=dict(x=cx_,y=cy_,turn=(i*67)%80-40,show=t<2.5 or t>=boom)
            if t>=boom:
                u=t-boom-.012*(i%9);u=max(0,u);vx=ru(i,-1900,500);vy=-ru(i+40,200,1500);x=cx_+vx*u;y=cy_+vy*u+2600*u*u;fl=G+60-ru(i+60,0,330)*max(0,1-abs(x-1000)/900)
                if y>fl and u>.2:
                    T=(-vy+math.sqrt(max(0,vy*vy+4*2600*(fl-cy_))))/5200;x=cx_+vx*T;y=fl;g['turn']+=300*T
                else:g['turn']+=300*u
                g.update(x=x,y=y)
            return g
        s.put(n,0,0,h,'mid',f=f,z=4 if i%2 else 5,rate=30,name=f'n{i}')
    sx=lambda t:path([(0,-600),(.8,620),(1.4,620),(1.8,930),(2.3,930),(2.7,860),(3.2,640),(9,640)],t)[0]
    hold=lambda t:t<1.95
    def sqr(t):
        mv=abs(sx(t+.03)-sx(t-.03))>3;g=dict(x=sx(t),y=-50*abs(sin(t*15))*mv,turn=-6*ss(1.4,1.6,t)*(1-ss(2.2,2.4,t))+4*sin(t*15)*mv,sx=1+.10*sin(pi*lin(2.45,2.85,t)),show=True)
        if t>3.3:g['sx']=about(t,3.35,4.1,d=.08);g['y']-=20*abs(sin(t*3))*(t<4)
        if t>boom:u=ss(boom+.1,boom+.3,t);g.update(x=640-120*u,y=320*u,turn=-24*u)
        g['show']=t<6.15
        return g
    s.put('photo-squirrel',0,G+40,680,(.5,1),f=sqr,parts=P30(tail=lambda t:8*sin(t*5),head=lambda t:5*sin(t*7)*(t<1)),z=5,rate=30)
    s.put('photo-acorn',0,0,230,'mid',f=lambda t:(lambda g:dict(x=g['x']+390+(260*ss(1.8,1.95,t)),y=G-330+g['y']-(120*ss(1.8,1.95,t)),turn=90,show=t<2.6))(sqr(min(t,1.95))),z=5,rate=30,name='mine')
    # out of the heap: ears, then the tail; and the one who sat inside
    s.put('photo-squirrel',640,G+40,680,(.5,1),f=lambda t:(lambda u:dict(y=mix(700,-250,u),turn=-8*(1-u)-13*spring(t-7.9,1.6,2.5),x=-60,sy=1+.06*spring(t-6.45,2.4,3),show=t>6.1))(ss(6.15,6.45,t)),parts=P30(tail=lambda t:8*sin(t*5),head=lambda t:5*sin(t*3)-9*spring(t-7.9,3,3)),z=3,rate=30,name='again')
    s.put('photo-palm-squirrel',x0+dw*.55,y0+dh-20,420,(.45,1),f=lambda t:dict(y=700*0,s=ss(6.7,6.85,t),turn=3*sin(t*4),show=t>6.7),parts=P30(head=lambda t:6*sin(t*21)),z=3,rate=30) if 0 else s.put('photo-squirrel-cone',x0+dw*.5,y0+dh-10,400,(.5,1),f=lambda t:dict(x=700*(1-ss(6.7,7.1,t))*0,y=520*(1-ss(6.8,7.05,t)),sy=1+.04*sin(t*17),show=t>6.8),parts=P30(tail=lambda t:9*sin(t*5)),z=4,rate=30)
    s.put('photo-acorn',0,0,200,'mid',f=lambda t:(lambda u:dict(x=x0+dw*.3-1000*u,y=y0+dh*.5-300*u+500*u*u-(700*(u-.55) if u>.55 else 0),turn=-500*u,show=0<u<1.2))(t-7.35),z=9,rate=30,name='shot')
    s.cam=lambda t:(mix(1250,1230,ss(4,5,t))+26*str_(t)*.3,mix(1230,1180,ss(boom-.1,boom+.4,t))+30*spring(t-boom,4,4),mix(1.22,1.06,ss(boom,boom+.5,t))+.10*ss(6.5,8.2,t));s.save()

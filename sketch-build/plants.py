"""Pencil-style plant sketches for /page/living-wall/. Run: python3 plants.py [key ...]; writes to ./out/"""
import sys
from sketch import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out/')
import os;os.makedirs(OUT,exist_ok=True)
def green(base,vein,n=7,mw=1.6,sw=.7,vk=.6,**k):
    b,ve=C(base),C(vein)
    def f(u,v,x):
        c=np.broadcast_to(b,u.shape+(3,)); c=mix(c,ve,line(pinn(u,v,x,n,**k),sw)*vk*(np.abs(v)<.93)); return mix(c,ve,line(mid(v,x),mw*(1.15-u)))
    return f
def zz():
    s=Sk(1);lf=lambda b:green(b,'7fae6a',5,1.2,.4,.25)
    fr=[([(430,1040),(330,800),(300,560),(150,330)],8,.0),([(470,1040),(600,820),(610,560),(750,350)],8,.0),([(445,1045),(440,760),(400,480),(470,130)],9,0),([(415,1045),(290,930),(230,800),(95,690)],6,0),([(490,1045),(620,930),(690,830),(815,740)],6,0)]
    for i,(P,n,_) in enumerate(fr):
        s.stem(P,8.5 if n>6 else 6.5,'4f6b3c','6f9a52',.35)
        for k in range(n):
            t=.34+.62*k/(n-1);p,a=bez(P,t);L=(118 if n>6 else 88)*(1-.35*abs(t-.55)/.45)
            for sg in(1,-1):
                b=['2f6b3a','35743f','2a6236'][int(s.r.integers(3))]
                s.shape(leafpts(*p,a+sg*(52-14*t)+s.r.uniform(-5,5),L,-sg*10),L*.19,ov(.75,.85),lf(b),hl=.6)
        p,a=bez(P,1);s.shape(leafpts(*p,a,(105 if n>6 else 80)),19 if n>6 else 15,ov(.75,.85),lf('3f8446'),hl=.55)
    P=[(505,1045),(520,980),(530,930),(540,880)];s.stem(P,7,'86a85a','a5c95c',.8)
    for d in(-9,8,0): s.shape(leafpts(540,893,82+d,88,d),11,ov(.8,1),green('a3cc58','d6e8a0',5,1,.4,.3))
    for i in range(9): s.stem([(455,1042),(400+i*14,1062),(380+i*18,1078+s.r.uniform(-6,10))],1.6,'a08a66',taper=.3)
    s.shape([(385,1046),(535,1046)],17,ov(.4,.4),lambda u,v,x:C('8d6f4c'),hl=.15)
    s.save(OUT+'zz-plant.jpg','Zamioculcas zamiifolia','ZZ Plant')
def ficus():
    s=Sk(2);lf=lambda b:green(b,'e2e6a4',8,2.6,1.15,.85,slope=.35,curve=.1)
    P=[(455,1060),(470,830),(430,600),(455,300)];s.stem(P,13,'8a7a5c','7f9455',.55,rings=9)
    L=[(.27,205,225),(.36,-14,240),(.50,176,265),(.61,8,265),(.76,156,245),(.88,28,245)]
    for i,(t,a,l) in enumerate(L):
        p,_=bez(P,t);q=pol(*p,a+(12 if cos(radians(a))<0 else -12)*-1,58);s.stem([tuple(p),q],4.5,'b8c07a',taper=.9)
        s.shape(leafpts(*q,a,l,8 if a>90 else -8),l*.285,ov(.55,.62),lf(['3f7d3a','478a3e','3a7538'][i%3]),wav=.012,wn=4,hl=.38)
    p,_=bez(P,1);s.shape(leafpts(*p,96,205),58,ov(.6,.7),lf('6aa845'),hl=.4);s.shape(leafpts(p[0]+6,p[1]+4,70,95),11,ov(.8,1),green('b9cf7c','dfe6b0',3))
    for pts in([(462,900),(520,930),(515,1055)],[(466,860),(400,900),(408,1062)]): s.stem(pts,3.4,'a57f55','c09a6a',.6)
    s.save(OUT+'ficus-audrey.jpg',"Ficus benghalensis 'Audrey'",'Ficus Audrey')
def net(base,vein,n=70,w=.055,mw=2.6,kk=.92):
    b,ve=C(base),C(vein)
    def f(u,v,x):
        r=x['r'];au=x['len']/ (2*x['hw'].max())
        pu=r.uniform(0,1,n);pv=r.uniform(-1.05,1.05,n)
        from scipy.spatial import cKDTree
        wv=x['hw']/x['hw'].max()
        D,_=cKDTree(np.stack([(pu)*au*2.4,pv],1)).query(np.stack([((u-.22*np.abs(v))*au*2.4).ravel(),(v*(.35+.65*wv)).ravel()],1),k=2)
        g=(D[:,1]-D[:,0]).reshape(u.shape)
        c=np.broadcast_to(b,u.shape+(3,));k=np.clip(1.6-g/w,0,1)*(np.abs(v)<.9);c=mix(c,ve,k*kk)
        c=mix(c,ve,line(pinn(u,v,x,6,slope=.4),1.5)*(np.abs(v)<.86));return mix(c,ve,line(mid(v,x),mw*(1.2-u)))
    return f
def fittonia(name,base,vein,stem,cap,seed,young):
    s=Sk(seed);lf=lambda b=base:net(b,vein,*((70,.055) if seed==3 else (75,.026,2.4,.8)))
    ST=[([(450,1060),(420,860),(440,640),(450,420)],1.0),([(440,1060),(330,960),(250,880),(215,690)],.82),([(460,1060),(570,960),(650,880),(690,680)],.82)]
    for P,k in ST:
        s.stem(P,7*k+1,stem,taper=.75)
        for j,t in enumerate((.42,.74) if k==1 else (.55,)):
            p,_=bez(P,t)
            for a in((184,-4) if j%2==0 else (200,-20)): s.shape(leafpts(*p,a,215*k,-10 if cos(radians(a))>0 else 10),66*k,ov(.65,.72),lf(),wav=.015,wn=5)
    for (P,k) in ST[1:]+ST[:1]:
        p,_=bez(P,1)
        for a in(90,205,-25): s.shape(leafpts(*p,a,205*k),66*k,ov(.65,.72),lf(),wav=.015,wn=5)
        s.shape(leafpts(*p,270,170*k),56*k,ov(.65,.72),lf(),wav=.015,wn=5)
        for a in(45,135,225,315): s.shape(leafpts(*p,a,70*k),23*k,ov(.65,.72),net(young,vein,30,.07,1.6))
    for i in range(6): s.stem([(450,1052),(420+i*12,1068),(405+i*18,1086)],1.4,'a08a66',taper=.3)
    s.save(OUT+name+'.jpg','Fittonia albivenis',cap)
def hometree():
    s=Sk(4);T=[(455,1065),(450,900),(462,760),(445,640)];s.stem(T,17,'8b7a60','94866a',.8,rings=12)
    B=[([(447,660),(430,520),(330,400),(320,210)],9),([(450,690),(560,590),(620,480),(640,330)],9),([(452,740),(330,680),(240,620),(190,520)],7),([(454,720),(600,690),(700,640),(745,560)],7),([(446,640),(470,500),(470,380),(480,250)],8)]
    cl=[]
    for P,w in B:
        s.stem(P,w,'8b7a60','7f9455',.45)
        for t in(.45,.63,.82,1): 
            p,a=bez(P,t);cl.append((p,a,t))
    for i,(p,a,t) in enumerate(sorted(cl,key=lambda z:z[2])):
        aa=a if t==1 else a+(62 if i%2 else -62);q=pol(*p,aa,34 if t==1 else 62);s.stem([tuple(p),q],2.8,'8fae5c',taper=.8)
        R=78+s.r.uniform(-8,8);b=['3f8a3c','4c9645','357a37'][i%3] if t<1 else '7dbb4c';o=s.r.uniform(0,50)
        for k in range(7): 
            an=o+k*360/7;s.shape(leafpts(*q,an,R*(.86+.14*sin(radians(an+90)))),R*.2,ov(1.0,.5),green(b,'a9d07c',5,1.1,.4,.35),hl=.35)
    s.save(OUT+'hometree.jpg','Schefflera arboricola','Hometree (umbrella tree)')
def orchid():
    s=Sk(5)
    for P in([(440,850),(350,900),(330,1000),(250,1050)],[(455,860),(450,940),(420,990),(430,1075)],[(465,855),(540,920),(560,1000),(640,1040)],[(435,845),(300,850),(230,900),(170,890)],[(470,850),(600,860),(640,930),(730,930)]): s.stem(P,9,'aebb9c','c5cdb4',.75)
    def lf(b):
        b=C(b)
        def f(u,v,x):
            c=np.broadcast_to(b,u.shape+(3,));c=c*(1-.38*line(mid(v,x),2.6))[...,None];return mix(c,C('8fbf6a'),line(np.abs(x['sd']-4),1.1)*.7)
        return f
    pr=ov(.42,.36)
    s.shape([(445,830),(300,850),(130,720)],62,pr,lf('3a7238'),hl=.35);s.shape([(455,830),(620,850),(780,740)],60,pr,lf('3a7238'),hl=.35)
    s.shape([(440,815),(290,640),(110,440)],82,pr,lf('3f7f3c'),hl=.42);s.shape([(460,815),(590,600),(770,390)],84,pr,lf('458742'),hl=.42)
    s.shape([(448,800),(440,660),(470,560)],40,pr,lf('63a24c'),hl=.42)
    s.shape([(450,870),(450,775)],30,ov(.3,.5),lambda u,v,x:C('7f9a58')*np.where(np.abs((u*4)%1-.5)>.46,.7,1)[...,None])
    s.save(OUT+'orchid.jpg','Phalaenopsis hybrid','Moth Orchid')
def callisia():
    s=Sk(6);g,pk,ed=C('6f9a72'),C('d9c3d3'),C('c79ec2')
    def f(u,v,x):
        w=.5+.5*np.cos(v*pi*3.1+.4*np.sin(u*3));c=mix(np.broadcast_to(g,u.shape+(3,)),pk,np.clip((w-.45)*3,0,1)*.85);c=mix(c,C('557f5c'),line(mid(v,x),1.1)*.6);return mix(c,ed,np.clip((np.abs(v)-.78)*6,0,1)*.8)
    und=lambda u,v,x:mix(np.broadcast_to(C('b277ae'),u.shape+(3,)),C('8d558c'),line(mid(v,x),1.2)*.6)
    ST=[[(450,520),(300,380),(170,420),(110,640)],[(450,520),(600,380),(740,430),(795,650)],[(450,520),(340,440),(250,560),(235,860)],[(450,520),(560,440),(655,560),(665,850)],[(450,520),(420,560),(370,760),(385,985)],[(450,520),(480,560),(535,760),(515,960)],[(450,520),(400,390),(330,300),(260,230)],[(450,520),(500,390),(570,290),(650,220)],[(450,520),(440,400),(455,280),(450,140)]]
    for P in ST:
        s.stem(P,4.2,'8a5a80','a874a0',.6);n=9
        for k in range(n):
            t=.12+.85*k/(n-1);p,a=bez(P,t);L=68*(1-.3*t)
            for sg in((1,-1)): s.shape(leafpts(*p,a+sg*(58+s.r.uniform(-9,9)),L*s.r.uniform(.9,1.08),-sg*6),L*.29,ov(.5,.75),und if s.r.random()<.1 else f,hl=.28)
        p,a=bez(P,1);s.shape(leafpts(*p,a,46),12,ov(.5,.8),f)
    for a in range(20,380,60): s.shape(leafpts(450,515,a,70),21,ov(.5,.75),f)
    for a in(50,170,290): s.shape(leafpts(450,515,a,40),12,ov(.5,.75),f)
    s.save(OUT+'callisia.jpg',"Callisia repens 'Rosato'",'Callisia (turtle vine)')
def cten():
    s=Sk(7)
    def top(u,v,x):
        c=np.broadcast_to(C('b4cbb4'),u.shape+(3,));k=line(pinn(u,v,x,7,slope=.55,curve=.15),2.6)*(np.abs(v)<.9)*(1-.25*np.abs(v));c=mix(c,C('4d7a5a'),k*.95);c=mix(c,C('4d7a5a'),np.clip((np.abs(v)-.88)*8,0,1)*.7);return mix(c,C('3f6b4b'),line(mid(v,x),2.6*(1.2-u)))
    def bot(u,v,x):
        c=np.broadcast_to(C('80506c'),u.shape+(3,));c=mix(c,C('5e3650'),line(pinn(u,v,x,14,slope=.55),.6)*.5);return mix(c,C('55614a'),line(mid(v,x),2))
    L=[(300,520,120,230,0),(610,540,60,230,0),(210,760,160,200,0),(700,770,22,205,0),(395,400,105,250,1),(520,370,80,255,0),(300,700,140,215,0),(600,690,38,220,1),(455,560,95,240,0),(350,860,165,185,0),(565,870,14,190,0),(470,740,62,205,0)]
    for x,y,a,l,b in L:
        s.stem([(450+(x-450)*.12,1060),(450+(x-450)*.5,900),(x,y)],4.6,'6b5a4e','7d8a62',.7)
    for x,y,a,l,b in L: s.shape(leafpts(x,y,a,l,-8 if a>90 else 8),l*.2,ov(.45,.5),bot if b else top,hl=.3)
    s.shape(leafpts(455,420,92,180),13,ov(.5,.8),bot)
    s.shape([(390,1056),(515,1056)],14,ov(.4,.4),lambda u,v,x:C('7d6448'),hl=.1)
    s.save(OUT+'ctenanthe.jpg',"Ctenanthe setosa 'Grey Star'",'Ctenanthe')
def drac():
    s=Sk(8)
    def f(u,v,x):
        c=mix(np.broadcast_to(C('2f5a34'),u.shape+(3,)),C('c3cf5a'),np.clip((.50-np.abs(v+.05))*5,0,1)*.95);c=mix(c,C('86a848'),line(mid(v,x),.8)*.7);return mix(c,C('8f4a56'),np.clip((np.abs(v)-.8)*8,0,1)*.9)
    s.stem([(450,1065),(445,930),(380,760),(375,500)],17,'9a8468','a8967a',.75,rings=20);s.stem([(448,930),(560,860),(590,760),(600,690)],13,'9a8468','a8967a',.8,rings=11)
    for (x,y,R,n) in((600,690,265,30),(375,480,335,38)):
        A=np.linspace(-68,248,n);o=np.argsort(-np.abs(A-90))
        for i in o:
            a=A[i]+s.r.uniform(-4,4);l=R*s.r.uniform(.85,1.05);dr=abs(cos(radians(a)));e=pol(x,y,a,l);m=pol(x,y,a+(18 if cos(radians(a))<0 else -18)*-1*.8,l*.55)
            yo=y-s.r.uniform(-28,28) ;s.shape([(x,yo),m,(e[0],e[1]+dr*75)],8.5,lambda u:np.clip(1-u,0,1)**.55*(.75+.25*np.sin(pi*u)),f,hl=.12,shadow=.16)
    s.save(OUT+'dracaena.jpg',"Dracaena marginata 'Sunray'",'Dragon Tree')
def network():
    s=Sk(9)
    def f(u,v,x):
        a=(u-.30*np.abs(v)-.08*v*v)*x['len'];b=x['sd'];r=x['r']
        row=np.floor(a/4.6);cell=np.floor(np.abs(b)/8.5+.5*(row%2)+.31*row);k=(np.sin(row*12.9898+cell*78.233+(v>0)*3.1)*43758.5453)%1
        gap=(np.abs((a/4.6)%1-.5)<.30)&(np.abs((np.abs(b)/8.5+.5*(row%2)+.31*row)%1-.5)<.40)
        c=np.broadcast_to(C('2f7038'),u.shape+(3,));c=mix(c,C('a8cf55'),gap*(.35+.6*k)*(np.abs(v)<.96));return mix(c,C('5f9a45'),line(mid(v,x),2.4*(1.2-u)))
    L=[(300,600,128,290),(610,590,55,300),(455,470,92,320),(255,810,165,215),(660,800,14,225),(370,720,146,240),(545,730,34,240),(455,760,82,250),(380,930,192,170),(535,930,-10,175)]
    for x,y,a,l in L: s.stem([(450+(x-450)*.1,1062),(450+(x-450)*.45,930),(x,y)],5,'7f9a55','8fae5c',.75)
    for x,y,a,l in L: s.shape(leafpts(x,y,a,l,-7 if a>90 else 7),l*.30,ov(.5,.62),f,wav=.03,wn=4,hl=.28)
    s.shape(leafpts(470,560,84,170),10,ov(.5,.8),f);s.shape([(385,1058),(515,1058)],15,ov(.4,.4),lambda u,v,x:C('7d6448'),hl=.1)
    s.save(OUT+'network-calathea.jpg','Goeppertia kegeljanii','Network Calathea')
def palm():
    s=Sk(10)
    def lf(b):
        b=C(b);return lambda u,v,x:mix(np.broadcast_to(b,u.shape+(3,))*(1-.12*(np.abs((v*2.5)%1-.5)<.1))[...,None],C('9cc472'),line(mid(v,x),.9)*.6)
    F=[[(425,1050),(390,800),(300,560),(120,430)],[(475,1050),(520,800),(610,560),(785,430)],[(440,1050),(430,780),(380,470),(290,200)],[(460,1050),(480,780),(530,470),(625,210)],[(415,1050),(350,880),(250,740),(95,720)],[(485,1050),(560,880),(660,740),(810,730)],[(450,1050),(452,760),(448,480),(455,170)]]
    for i,P in enumerate(F):
        s.stem(P,6.5,'6f8a4a','94b460',.35);n=8
        for k in range(n):
            t=.50+.48*k/(n-1);p,a=bez(P,t);l=(205 if i!=4 and i!=5 else 165)*(1-.42*abs(t-.68)/.32*.8)
            for sg in(1,-1):
                q=a+sg*(50-20*(t-.5)*2)+s.r.uniform(-4,4);e=pol(*p,q,l);m=pol(*p,q+sg*4,l*.5);s.shape([tuple(p),m,(e[0],e[1]+22*abs(cos(radians(q))))],8.2,ov(.45,.85),lf(['3b7d3d','458a42','337137'][int(s.r.integers(3))]),hl=.25,shadow=.14)
    for j,x in enumerate((415,432,450,468,486)): s.stem([(x,1066),(x,1020),(425+j*12,940)],9,'94603f','8a9a58',.6)
    for i in range(8): s.stem([(450,1060),(405+i*13,1074),(385+i*19,1086)],1.5,'a08a66',taper=.3)
    s.save(OUT+'palm.jpg','Chamaedorea sp.','Palm')
def rattle():
    s=Sk(11)
    def f(u,v,x):
        c=np.broadcast_to(C('86b45a'),u.shape+(3,));dk=C('24503a');c=mix(c,C('5c8f45'),line(pinn(u,v,x,24,slope=.4),.45)*.35);k=np.zeros(u.shape);wm=x['hw'].max();N=10
        for i in range(N):
            for sg in(1,-1):
                big=(i%2==0);uc=.09+.84*(i+(.5 if sg>0 else 0))/N;L=x['len'];h=np.interp(uc,np.linspace(0,1,9),ov(.5,.6)(np.linspace(0,1,9)))*wm
                a0=(.60 if big else .34)*h;b0=(.030 if big else .017)*L;du=(u-uc)*L;dv=x['sd']*sg-(.52 if big else .36)*h;th=.85;p=dv*cos(th)+du*sin(th);q=-dv*sin(th)+du*cos(th)
                k=np.maximum(k,np.clip((1.06-np.sqrt((p/max(a0*.62,1))**2+(q/max(b0,1))**2))*9,0,1))
        c=mix(c,dk,k*.93);c=mix(c,dk,np.clip((np.abs(v)-.88)*9,0,1)*.75);return mix(c,C('b7d37c'),line(mid(v,x),1.5*(1.2-u)))
    und=lambda u,v,x:mix(mix(np.broadcast_to(C('7a3f5c'),u.shape+(3,)),C('5a2b45'),line(pinn(u,v,x,16,slope=.4),.8)*.5),C('a86f83'),line(mid(v,x),1.8))
    L=[(400,760,132,440,0),(505,760,50,440,0),(385,850,160,320,0),(520,850,20,320,0),(420,740,112,520,0),(490,740,68,510,1),(455,800,92,600,0),(410,930,176,275,1),(500,930,6,285,0)]
    for x,y,a,l,b in L: s.stem([(450+(x-450)*.3,1062),(450+(x-450)*.7,960),(x,y)],5,'8a5a55','9aa862',.8)
    for x,y,a,l,b in L: s.shape(leafpts(x,y,a,l,-7 if a>90 else 7),l*.125 if l>300 else l*.15,ov(.42,.5),und if b else f,wav=.075,wn=5,hl=.2)
    s.shape([(385,1060),(515,1060)],15,ov(.4,.4),lambda u,v,x:C('7d6448'),hl=.1)
    s.save(OUT+'rattlesnake-plant.jpg','Goeppertia insignis','Rattlesnake Plant')
def pep():
    s=Sk(12)
    def f(u,v,x):
        n=.012*np.sin(u*40+np.sign(v)*2);k=np.zeros(u.shape)
        for c0 in(0,.36,.70,1.0): k=np.maximum(k,np.clip((.075+.10*np.exp(-(u/.10)**2)-np.abs(np.abs(v)-c0+n))*16,0,1))
        side=line(pinn(u,v,x,9,slope=.5),1.0)*.55;c=mix(np.broadcast_to(C('cad8c6'),u.shape+(3,)),C('3f8a3c'),side);return mix(c,C('2f7a35'),k)
    L=[(300,420,205,1.0,215),(620,400,-30,1.0,215),(455,290,85,1.0,215),(210,680,215,.9,205),(700,660,-38,.92,205),(370,610,235,1.0,210),(560,600,-60,1.0,215),(455,800,268,.95,205)]
    for x,y,a,k,l in L: s.stem([(450+(x-450)*.08,1050),(450+(x-450)*.35,(1050+y)/2),(x,y)],6,'a34f45','b5685a',.8)
    for x,y,a,k,l in L:
        p=pol(x,y,a+180,l*.10);s.shape(leafpts(*p,a,l*1.12),l*.45,lambda u:np.where(u<.40,np.sqrt(np.clip(1-((.40-u)/.40)**2,0,1)),np.clip(1-((u-.40)/.60)**2,0,1)**.95),f,hl=.36);s.shape([pol(x,y,a+180,7),pol(x,y,a,9)],7,ov(.5,.5),lambda u,v,x:C('a9c46f'),outline=0,hl=.1)
    for i in range(9): s.stem([(450,1045),(405+i*11,1064),(380+i*18,1084)],1.6,'a08a66',taper=.3)
    s.shape([(415,1048),(485,1048)],12,ov(.4,.4),lambda u,v,x:C('8f6a4c'),hl=.1)
    s.save(OUT+'watermelon-peperomia.jpg','Peperomia argyreia','Watermelon Peperomia')
def kal():
    s=Sk(13)
    def lf(b):
        b=C(b);return lambda u,v,x:mix(mix(np.broadcast_to(b,u.shape+(3,)),C('8fb27a'),line(mid(v,x),1.6*(1.1-u))*.55),C('8a4b42'),np.clip((np.abs(v)-.90)*10,0,1)*.45)
    sp=lambda u:np.where(u<.62,.20+.80*np.sin(np.clip(u/.62,0,1)*pi/2)**1.7,np.sqrt(np.clip(1-((u-.62)/.38)**2,0,1)))
    A=[(450,1060),(445,860),(455,640),(450,400)];s.stem(A,12,'7c8a5a','86a05e',.5)
    U=[(A,1),([(450,650),(400,540),(320,470),(290,350)],1),([(452,650),(520,540),(600,480),(625,360)],1)]
    for P,_ in U[1:]: s.stem(P,6,'7f9a5a','93ad68',.6)
    L=[(.80,180,95),(.80,0,95),(.66,160,150),(.66,22,150),(.50,192,205),(.50,-10,205),(.36,152,235),(.36,30,235),(.20,196,225),(.20,-14,225)]
    for i,(t,a,l) in enumerate(L):
        p,_=bez(A,t);s.shape(leafpts(*p,a,l,10 if a>90 else -10),l*.33,sp,lf(['3f6f47','47794c','396742'][i%3]),wav=.05,wn=6,hl=.42)
    def fl(x,y,r,o,b):
        for k in range(4): s.shape(leafpts(x,y,o+90*k,r),r*.37,ov(.7,.45),lambda u,v,z:mix(np.broadcast_to(C(b),u.shape+(3,)),C('8e1630'),line(mid(v,z),.8)*.5+np.exp(-u/.12)*.5),hl=.3,shadow=.2)
        s.shape([(x-4,y),(x+4,y)],4,ov(.4,.4),lambda u,v,z:C('f0c45a'),hl=.1)
    for (P,_),R in zip(U,(105,82,82)):
        cx,cy=P[-1];pts=[]
        for k in range(15 if R>100 else 10):
            q=k*2.399;rr=R*np.sqrt((k+.4)/(15 if R>100 else 10));pts.append((cx+rr*cos(q),cy-35+rr*.72*sin(q)))
        for x,y in pts: s.stem([(cx,cy+45),((cx+x)/2,(cy+y)/2+22),(x,y)],2,'8aa35e',taper=.8)
        for i,(x,y) in enumerate(sorted(pts,key=lambda z:z[1])):
            if i%6==5: s.shape(leafpts(x,y+12,90,28),7,ov(.5,.6),lambda u,v,z:C('c22a45'))
            else: fl(x,y,29,s.r.uniform(0,90),['d2264a','c61f40','dc3a58'][i%3])
    for i in range(8): s.stem([(450,1055),(410+i*12,1072),(388+i*18,1086)],1.6,'a08a66',taper=.3)
    s.save(OUT+'kalanchoe.jpg','Kalanchoe blossfeldiana','Kalanchoe')
def passion():
    s=Sk(14);pu=C('8a3f9a')
    def lf(b):
        b=C(b)
        def f(u,v,x):
            c=mix(np.broadcast_to(b,u.shape+(3,)),C('8d5a9c'),.16+.12*np.sin(u*31+v*9));c=mix(c,C('9a55a8'),line(pinn(u,v,x,6,slope=.4),1.3)*.7)
            c=mix(c,pu,np.clip((np.abs(v)-.86)*8,0,1)*.9);return mix(c,C('8f489e'),line(mid(v,x),2.6*(1.2-u)))
        return f
    env=ov(.55,.8);T=6
    pr=lambda u:env(u)*(1-.24*((u*T)%1)**1.3*(u>.12)*(u<.95))
    def leaf(x,y,a,l,b,bend,w=.27):
        P=leafpts(x,y,a,l,bend)
        for k in range(int(l*.42)):              # fringe of purple hairs
            u=s.r.uniform(.03,.98);p,an=bez(P,u);sg=s.r.choice((-1,1));h=l*w*float(pr(np.array(u)));q=pol(*p,an+sg*90,h*.93);s.stem([q,pol(*q,an+sg*s.r.uniform(45,95),s.r.uniform(8,13))],.8,'8a3f9a',taper=.4,shadow=0)
        s.shape(P,l*w,pr,lf(b),hl=.24)
    A=[(450,1060),(440,900),(455,700),(450,430)];s.stem(A,10,'7a4a80','8f55a0',.6)
    B=[([(447,900),(370,850),(290,830),(235,770)],.8),([(450,860),(540,810),(620,790),(680,725)],.8)]
    for P,_ in B: s.stem(P,6,'7a4a80','8f55a0',.7)
    G_=['4f7f48','578a4e','487542']
    for i,(t,a,l) in enumerate([(.18,198,190),(.16,-16,190),(.42,186,270),(.42,-6,270),(.58,152,275),(.58,28,275),(.76,172,235),(.76,10,235),(.90,128,215),(.90,52,215)]):
        p,_=bez(A,t);leaf(*p,a,l,G_[i%3],12 if a>90 else -12)
    for P,_ in B:
        p,_=bez(P,1)
        for a in(190,-10,140,40,90): leaf(*p,a,120 if a!=90 else 95,G_[a%3],6 if a>90 else -6)
    p,_=bez(A,1)
    for a in(205,-25,115,65): leaf(*p,a,135,'5d7a52',8 if a>90 else -8)
    for a in(75,105,90): s.shape(leafpts(*p,a,82),13,ov(.6,.8),lambda u,v,x:mix(np.broadcast_to(C('8d3f9e'),u.shape+(3,)),C('6a2a7a'),line(mid(v,x),1.2)*.6))
    for i in range(8): s.stem([(450,1055),(410+i*12,1072),(388+i*18,1086)],1.6,'a08a66',taper=.3)
    s.save(OUT+'purple-passion.jpg','Gynura aurantiaca','Purple Passion')
def prayer():
    s=Sk(15)
    def f(u,v,x):
        n=7;a=np.abs(v);q=(u-.30*a*.6-.12*a*a)*n+.5*(v>0);fr=np.abs(q%1-.5)
        c=mix(np.broadcast_to(C('4f8a45'),u.shape+(3,)),C('86b562'),np.clip((a-.62)*2.2,0,1)*.6)
        c=mix(c,C('24472f'),np.clip((.36-fr)*9,0,1)*np.clip((.74-a+.10*np.sin(q*6.28))*7,0,1)*.9)
        c=mix(c,C('a9cc6a'),np.exp(-(a/.13)**2)*.85);c=mix(c,C('c3dc84'),line((.5-fr)*x['len']/n,1.25)*(a<.94)*.95)
        return mix(c,C('d3e597'),line(mid(v,x),2.4*(1.2-u)))
    und=lambda u,v,x:mix(mix(np.broadcast_to(C('a9b79a'),u.shape+(3,)),C('8a9a80'),line(pinn(u,v,x,9),.7)*.6),C('8a9a80'),line(mid(v,x),2))
    L=[(270,560,140,235,0),(620,540,42,235,0),(445,430,95,250,0),(190,790,186,150,0),(715,770,-8,155,0),(330,400,125,190,1),(585,390,62,190,0),(330,720,165,235,0),(580,710,18,235,0),(455,640,88,240,0),(330,900,205,195,0),(585,900,-26,195,0),(455,830,262,190,0)]
    for x,y,a,l,b in L: s.stem([(450+(x-450)*.12,1058),(450+(x-450)*.5,900),(x,y)],5,'8a6a55','8fae5c',.75)
    s.stem([(455,1040),(490,700),(500,420),(520,170)],3.2,'93ad68',taper=.7)
    for x,y,a,l,b in L: s.shape(leafpts(x,y,a,l,-7 if a>90 else 7),l*.31,ov(.42,.42),und if b else f,wav=.012,wn=3,hl=.24)
    s.shape(leafpts(512,215,80,60),7,ov(.5,.7),green('a5bd7a','d0dfa5',3));s.shape(leafpts(518,170,100,52),6,ov(.5,.7),green('b5c98c','d0dfa5',3))
    for a in(20,75,150,215,300): s.shape(leafpts(548,180,a,34),11,ov(.7,.45),lambda u,v,x:mix(np.broadcast_to(C('efeaf2'),u.shape+(3,)),C('a78cc4'),line(mid(v,x),1.5)*.6*(u<.6)),hl=.2)
    for i in range(8): s.stem([(450,1052),(410+i*12,1070),(388+i*18,1086)],1.6,'a08a66',taper=.3)
    s.save(OUT+'prayer-plant.jpg',"Maranta leuconeura 'Lemon Lime'",'Prayer Plant')
def sundew():
    s=Sk(16);st=lambda u:np.where(u<.45,.42+.1*u,np.clip(.46+(u-.45)*3.2,0,1))*np.sqrt(np.clip(1-np.clip((u-.88)/.12,0,1)**2,0,1))
    lf=lambda u,v,x:mix(mix(np.broadcast_to(C('8fb04a'),u.shape+(3,)),C('c07a48'),np.clip((u-.5)*1.4,0,1)*.45),C('b9cf78'),line(mid(v,x),1.5)*.7)
    def drop(x,y,r): s.shape([(x-r,y),(x+r,y)],r,lambda u:np.sqrt(np.clip(1-(2*u-1)**2,0,1)),lambda u,v,z:mix(np.broadcast_to(C('c8385a'),u.shape+(3,)),C('ffffff'),np.exp(-((u-.35)**2+(v+.35)**2)/.05)),hl=0,shadow=0,hat=0)
    def leaf(P,w=13):
        for front in(0,1):
            if front: s.shape(P,w,st,lf,hl=.25)
            for k in range(30 if not front else 13):
                u=s.r.uniform(.47,.99);p,a=bez(P,u);sg=s.r.choice((-1,1))
                if front: q=pol(*p,a+90,s.r.uniform(-.6,.6)*w);e=pol(*q,a+s.r.uniform(-60,60),s.r.uniform(6,11))
                else: q=pol(*p,a+sg*90,w*.8);e=pol(*q,a+sg*s.r.uniform(45,95),s.r.uniform(15,25))
                s.stem([q,e],.95,'b8405a',taper=.6,shadow=0);drop(*e,2.7)
    F=[[(455,930),(470,650),(500,420),(590,330)],[(445,930),(420,600),(300,320),(255,180)]]
    for P in F: s.stem(P,4.2,'8aa04e','a88a50',.6)
    LV=[(172,300,40),(8,300,-40),(150,370,30),(30,370,-30),(128,400,22),(52,400,-22),(108,440,12),(72,430,-12),(198,250,40),(-18,250,-40),(90,370,8)]
    for a,l,b in LV:
        x,y=450+10*cos(radians(a)),942-5*sin(radians(a));e=pol(x,y,a,l);dr=60*abs(cos(radians(a)))
        leaf([(x,y),pol(x,y,a+b*.7,l*.4),pol(x,y,a+b*.7,l*.85),(e[0],e[1]+dr)])
    leaf([(470,935),(600,760),(760,640),(700,560)],12)
    for a in range(200,345,20): s.shape(leafpts(450,945,a,70),9,ov(.8,.4),lf)
    for P in F:
        for k,t in enumerate((.72,.79,.86,.93,1)):
            p,a=bez(P,t);s.shape(leafpts(*p,a+(48 if k%2 else -48),30-2*k),8,ov(.6,.6),green('93a85a','c98aa0',3),hl=.3)
    p,_=bez(F[1],.90);x,y=p[0]+34,p[1]-6;s.stem([tuple(p),(x,y)],2.6,'a88a50')
    for k in range(5): s.shape(leafpts(x,y,18+72*k,58),23,lambda u:np.clip(u*1.5,0,1)**.8*np.sqrt(np.clip(1-np.clip((u-.62)/.38,0,1)**2,0,1)),lambda u,v,z:mix(mix(np.broadcast_to(C('d96fc0'),u.shape+(3,)),C('b2479c'),line(pinn(u,v,z,7,slope=.9),.5)*.4),C('f4d3ea'),np.exp(-u/.13)),hl=.3)
    for k in range(5): e=pol(x,y,54+72*k,14);s.stem([(x,y),e],1.2,'e8d06a',shadow=0);s.shape([(e[0]-4,e[1]),(e[0]+4,e[1])],3.5,ov(.4,.4),lambda u,v,z:C('eec94e'),hl=.1)
    for i in range(9): s.stem([(450,955),(405+i*11,1000),(385+i*16,1050+s.r.uniform(-8,16))],1.7,'5a4a3a',taper=.3)
    s.save(OUT+'sundew.jpg','Drosera capensis','Sundew')
J=dict(zz=zz,ficus=ficus,wf=lambda:fittonia('white-fittonia','3f7a45','eef1e2','a9a884','White Fittonia',3,'6fa060'),rf=lambda:fittonia('red-fittonia','4d6f38','e0566a','b57a66','Red Fittonia',33,'8a7a48'),hometree=hometree,orchid=orchid,callisia=callisia,cten=cten,drac=drac,network=network,palm=palm,rattle=rattle,pep=pep,kal=kal,passion=passion,prayer=prayer,sundew=sundew)
if __name__=='__main__':
    from multiprocessing import Pool
    ks=sys.argv[1:] or list(J)
    import subprocess
    if len(ks)==1: J[ks[0]]()
    else:
        ps=[(k,subprocess.Popen([sys.executable,__file__,k])) for k in ks]
        print([(k,p.wait()) for k,p in ps])

import sys,numpy as np
from math import sin,cos,pi,radians
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as G, rotate, uniform_filter1d
SC=2;W,H=900*SC,1200*SC
import os
SITE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../static/img/living-wall/drawings/')
C=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def paper():
    a=np.asarray(Image.open(SITE+'croton.jpg').convert('RGB'),float)
    yy,xx=np.mgrid[0:1200,0:900]; x=(xx/450-1);y=(yy/600-1)
    m=np.ones((1200,900),bool); m[90:1180,60:840]=False
    m&=a.mean(-1)>225
    B=np.stack([np.ones_like(x),x,y,x*x,y*y,x*y],-1)
    out=np.stack([B@np.linalg.lstsq(B[m],a[...,c][m],rcond=None)[0] for c in range(3)],-1)
    r=np.random.default_rng(1); n=G(r.normal(size=(1200,900)),.8);n/=n.std();n2=G(r.normal(size=(1200,900)),2.5);n2/=n2.std()
    out+= (n*1.1+n2*.7)[...,None]
    return np.asarray(Image.fromarray(out.clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC),float)
_r=np.random.default_rng(5);HATCH={}
def hatch(deg):
    k=int(round(deg/15))%12
    if k not in HATCH:
        n=_r.normal(size=(900,900));n=uniform_filter1d(n,46,axis=1,mode='wrap');n=G(n,(.9,.5),mode='wrap')
        big=np.tile(n,(3,3));big=rotate(big,-k*15,reshape=False,order=1)[900:1800,900:1800];HATCH[k]=big/big.std()
    return HATCH[k]
class Sk:
    def __init__(s,seed=0): s.a=paper();s.r=np.random.default_rng(seed)
    def shape(s,pts,w,prof,col,hl=.32,edge=.30,shadow=.22,wav=0,wn=9,outline=1,hat=.055,flat=False):
        """pts: midrib control points (900x1200 units). w: half width. prof(u)->0..1. col(u,v,ctx)->rgb"""
        P=np.array(pts,float)*SC;w=w*SC;n=len(P)
        t=np.linspace(0,1,220)[:,None]
        if n==2: M=P[0]*(1-t)+P[1]*t
        elif n==3: M=P[0]*(1-t)**2+2*P[1]*t*(1-t)+P[2]*t*t
        else: M=P[0]*(1-t)**3+3*P[1]*t*(1-t)**2+3*P[2]*t*t*(1-t)+P[3]*t**3
        d=np.gradient(M,axis=0);L=np.hypot(*d.T);d/=np.maximum(L,1e-6)[:,None];cum=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(M,axis=0).T))]);U=cum/cum[-1];LEN=cum[-1]
        x0,y0=np.maximum(np.floor(M.min(0)-w-10),0).astype(int);x1,y1=np.minimum(np.ceil(M.max(0)+w+10),[W,H]).astype(int)
        if x1<=x0 or y1<=y0:return
        yy,xx=np.mgrid[y0:y1,x0:x1].astype(float);px=np.stack([xx.ravel(),yy.ravel()],1)
        from scipy.spatial import cKDTree
        D,I=cKDTree(M).query(px)
        rel=px-M[I];al=(rel*d[I]).sum(1);sd=rel[:,0]*-d[I][:,1]+rel[:,1]*d[I][:,0]
        u=np.clip(U[I]+al/LEN,-.05,1.05);
        ph=s.r.uniform(0,6);hw=w*prof(np.clip(u,0,1))*(1+wav*np.sin(u*wn*2*pi+ph+np.sign(sd)*.8))
        ins=(np.abs(sd)<=hw)&(u>=0)&(u<=1)&(np.abs(al)<max(4,LEN/60))
        sh=yy.shape;ins=ins.reshape(sh);
        if ins.sum()<4:return
        u=u.reshape(sh);hw=np.maximum(hw.reshape(sh),1e-3);sd=sd.reshape(sh);v=np.clip(sd/hw,-1,1)
        ang=np.degrees(np.arctan2(-(M[-1]-M[0])[1],(M[-1]-M[0])[0]))
        ctx=dict(r=s.r,sd=sd/SC,hw=hw/SC,x=xx/SC,y=yy/SC,len=LEN/SC,px=1/SC)
        c=np.broadcast_to(np.asarray(col(u,v,ctx),float),sh+(3,)).copy()
        ax=d[len(d)//2];nx,ny=-ax[1],ax[0];side=-1 if (nx*-.5+ny*-.85)<0 else 1   # lit side
        if flat: sv=v*side;g=1+.22*(np.exp(-((sv-.35)/.4)**2))-.26*np.clip(-sv,0,1);c*=g[...,None]
        else:
            h=hl*np.exp(-((v*side-.38)/.27)**2-((u-.48)/.26)**2);c=c+(255-c)*h[...,None]*.75
            g=1-.20*np.clip(-v*side,0,1)*np.sin(pi*np.clip(u,0,1))-.16*np.exp(-u/.14)-.10*np.abs(v)**4;c*=g[...,None]
        T=hatch(ang+38);T2=hatch(ang-30);iy=(yy.astype(int))%900;ix=(xx.astype(int))%900
        c*=(1+hat*T[iy,ix]+hat*.45*T2[iy,ix]*(v*side<0))[...,None]
        if outline:
            m=G(ins.astype(float),.7);inn=G(ins.astype(float),2.2)
            e=np.clip((1-inn)*2.0,0,1)*ins;c=c*(1-(e*(.62))[...,None])+np.array([48,52,54.])*(e*.62)[...,None]
        else:m=G(ins.astype(float),.6)
        reg=s.a[y0:y1,x0:x1]
        if shadow:
            q=np.pad(ins.astype(float),14);q=G(np.roll(q,(5,3),(0,1)),5)[14:-14,14:-14]
            # only over things already drawn, not on bare paper
            drawn=np.clip((228-reg.mean(-1))/40,0,1);reg*=(1-shadow*2*q*drawn)[...,None]
        a=np.clip(m*1.15,0,1)[...,None]*ins[...,None]+0*m[...,None]
        a=np.where(ins[...,None],np.clip(m*1.4,0,1)[...,None],0)
        reg[:]=reg*(1-a)+c.clip(0,255)*a
        if outline and w>12:   # loose second pencil line
            o=(np.abs(np.abs(sd)-hw*(1+.02*np.sin(u*5+ph))-2.4)<.75)&(u>.03)&(u<.99)&(np.sin(u*7+ph*2+np.sign(sd))>-.1)&~ins&(np.abs(sd)>hw)&((np.abs(al).reshape(sh))<3)
            q=G(o.astype(float),.6)[...,None]*.5;reg[:]=reg*(1-q)+np.array([90,92,96.])*q
    def stem(s,pts,w,c,c2=None,taper=.75,rings=0,shadow=.15):
        c=C(c);c2=C(c2) if c2 else c
        def col(u,v,x):
            b=c*(1-u[...,None])+c2*u[...,None]
            if rings:
                k=np.abs(((u*rings+.03*v*v)%1)-.5)<.5*(1.7/(x['len']/rings));b=b*np.where(k,.62,1)[...,None]
            return b
        s.shape(pts,w,lambda u:1-(1-taper)*u,col,flat=True,shadow=shadow,hat=.07)
    def save(s,name,latin,common):
        im=Image.fromarray(s.a.clip(0,255).astype('uint8')).resize((900,1200),Image.LANCZOS);caption(im,latin,common);im.save(name,quality=90,optimize=True,progressive=True)
def caption(im,latin,common):
    d=ImageDraw.Draw(im);F='/System/Library/Fonts/Supplemental/Times New Roman'
    f1=ImageFont.truetype(F+' Italic.ttf',36);f2=ImageFont.truetype(F+'.ttf',24)
    d.text((450,1120),latin,font=f1,fill=(42,42,48),anchor='ms');d.line((420,1134,480,1134),fill=(150,148,142),width=1)
    t=common.upper();sp=4.3;x=450-(sum(d.textlength(c,font=f2) for c in t)+sp*(len(t)-1))/2
    for c in t: d.text((x,1158),c,font=f2,fill=(105,103,110),anchor='ls');x+=d.textlength(c,font=f2)+sp
# ---- leaf profiles
def ov(a=.6,b=.9,pk=None):
    m=a/(a+b);k=m**a*(1-m)**b
    return lambda u:np.clip(u,0,1)**a*np.clip(1-u,0,1)**b/k
def mix(base,colr,k): k=np.clip(k,0,1)[...,None];return base*(1-k)+colr*k
def line(d,w): return np.clip(1.5-d/w,0,1)          # d distance in units, w half-width
def pinn(u,v,x,n,slope=.30,curve=.12,w=.9):         # distance to herringbone side veins, in units
    q=(u-slope*np.abs(v)*.6-curve*np.abs(v)**2)*n; f=np.abs((q+.5*(v>0))%1-.5)
    return (.5-f)*x['len']/n
def mid(v,x): return np.abs(x['sd'])
def pol(x,y,a,l): return (x+l*cos(radians(a)),y-l*sin(radians(a)))
def leafpts(x,y,a,l,bend=0):
    e=pol(x,y,a,l);m=pol(x,y,a+bend,l*.55);return [(x,y),m,e]
def bez(P,t):
    P=[np.array(p,float) for p in P]
    if len(P)==3:p=P[0]*(1-t)**2+2*P[1]*t*(1-t)+P[2]*t*t;d=2*(1-t)*(P[1]-P[0])+2*t*(P[2]-P[1])
    else:p=P[0]*(1-t)**3+3*P[1]*t*(1-t)**2+3*P[2]*t*t*(1-t)+P[3]*t**3;d=3*(1-t)**2*(P[1]-P[0])+6*t*(1-t)*(P[2]-P[1])+3*t*t*(P[3]-P[2])
    return p,np.degrees(np.arctan2(-d[1],d[0]))

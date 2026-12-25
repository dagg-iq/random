"""عُدّة النسخة السينمائية: لقطات مرفوعة الدقة + لوحات Blender فوق أدوات motion/core."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motion'))
from core import *
import core
P=None
def init(s): global P;P=s
core.WARM[:]=lut((0,(.022,.014,.012)),(.28,(.225,.150,.100)),(.60,(.70,.545,.375)),(1,(1.,.955,.84)))
@functools.lru_cache(12)
def up(n): return np.load(f'{P}/up/f/{n}.npy',mmap_mode='r')
@functools.lru_cache(6)
def flow(n,i):                                            # حركة بين إطارين: بطء ناعم بلا أشباح
    m=up(n);a,b=(cv2.GaussianBlur(cv2.resize(m[j],(640,480),interpolation=cv2.INTER_AREA),(0,0),1.2) for j in(i,i+1));d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);w=m.shape[2]
    F=lambda p,q:cv2.resize(cv2.GaussianBlur(d.calc(p,q,None),(0,0),2),(w,m.shape[1]),interpolation=cv2.INTER_LINEAR)*(w/640);return F(a,b),F(b,a)
@functools.lru_cache(2)
def grid(h,w): return tuple(np.meshgrid(np.arange(w,dtype=f32),np.arange(h,dtype=f32)))
def slowf(n,x):
    m=up(n);x=min(max(x,0),len(m)-1);i=int(x);k=x-i
    if k<.03 or i+1>=len(m): return m[i].astype(f32)/255
    u,v=flow(n,i);X,Y=grid(*m.shape[1:]);w=lambda g,f,q:cv2.remap(g,X-f[...,0]*q,Y-f[...,1]*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(f32)
    return (w(m[i],u,f32(k))*f32(1-k)+w(m[i+1],v,f32(1-k))*f32(k))/255
def shotf(n,x):                                           # إطار عائم من لقطة مرفوعة
    m=up(n);x=min(max(x,0),len(m)-1);i=int(x);k=x-i;return (m[i].astype(f32) if k<.03 else m[i]*f32(1-k)+m[min(i+1,len(m)-1)]*f32(k))/255
def crisp(g): return cl(g+.35*(g-cv2.GaussianBlur(g,(0,0),1.6))+.22*(g-cv2.GaussianBlur(g,(0,0),14)))
GD=lut((0,(.20,.095,.03)),(.35,(.58,.33,.12)),(.68,(.97,.68,.32)),(1,(1.,.93,.74)))
def gild(a):                                              # تذهيب: يوسّع تدرّج المعدن المحروق ويضيف ميل ضوء
    h,w=a.shape[:2];l=a[...,:3].mean(2);m=a[...,3]>.9;lo,hi=np.quantile(l[m],[.03,.985]);l=cl((l-lo)/(hi-lo));y,x=np.mgrid[0:h,0:w].astype(f32);v=.5+.5*np.sin(x/w*9+y/h*2.6);k=cl(.16+.52*l+.36*v*(1-.55*y/h))
    d=cv2.GaussianBlur(a[...,3],(0,0),5);e=cl((d-np.roll(d,(7,7),(0,1)))*1.1);k=cl(k+.5*e-.35*cl(np.roll(d,(-7,-7),(0,1))*-1+d)*0);return np.dstack([GD[(k*255).astype(np.uint8)],a[...,3]]).astype(f32)
def sheen(p,t,w=.10,k=.55):                               # لمعة مائلة تعبر المعدن
    u=(GX/W+.35*GY/H);c=1.55-((t*.30)%1)*1.75;return np.dstack([p[...,:3]*(1+k*1.6*np.exp(-((u-c)/w)**2))[...,None],p[...,3]])
@functools.lru_cache(40)
def plate(p):                                             # RGBA مضروبة + صندوق النص
    a=cv2.imread(f'{P}/3d/{p}.png',-1);a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA).astype(f32)/255;a=gild(a) if p[0]=='v' else a;a[...,:3]*=a[...,3:];ys=np.where(a[...,3].max(1)>.3)[0];xs=np.where(a[...,3].max(0)>.3)[0];return a,(xs[0],ys[0],xs[-1]+1,ys[-1]+1)
def lit(n,l):                                             # l: 0..1 موضع شريط الضوء بين 5 لوحات
    x=min(max(l,0),1)*4;i=min(int(x),3);k=x-i;a,b=plate(f'w/{n}_{i}');return (a if k<.02 else a*f32(1-k)+plate(f'w/{n}_{i+1}')[0]*f32(k)),b
def stamp(im,box,cx,cy,wpx,rot=0.,blur=0.,sx=1.):         # يضع اللوحة: عرض النص بالبكسل على الشاشة
    x0,y0,x1,y1=box;s=wpx/(x1-x0);mx,my=(x0+x1)/2,(y0+y1)/2
    if s<.6: q=max(.12,s*1.5);im=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA);s/=q;mx*=q;my*=q
    c,n=np.cos(rot)*s,np.sin(rot)*s;o=cv2.warpAffine(im,f32([[c*sx,-n,cx-c*sx*mx+n*my],[n*sx,c,cy-n*sx*mx-c*my]]),(W,H),flags=cv2.INTER_LINEAR);return cv2.GaussianBlur(o,(0,0),blur) if blur>.4 else o
def iron(p,k):                                            # يبرد المعدن
    if k<=0: return p
    l=(p[...,:3]@f32([.3,.55,.15]))[...,None]*f32([.50,.56,.66]);return np.dstack([p[...,:3]*f32(1-k)+l*f32(k),p[...,3]])
def lay(a,p,al=1.,sh=.75,gl=.0,col=AMB,so=(10,26),dark=1.):   # ظل على المشهد + الكلمة + وهج خفيف
    if al<=0: return a
    m=p[...,3];s=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA);s=cv2.GaussianBlur(s,(0,0),7);s=np.roll(s,(so[1]//4,so[0]//4),(0,1));a=a*(1-sh*al*cl(cv2.resize(s,(W,H))*1.25))[...,None]
    if gl: a=a+(glow(m,70)*gl*al)[...,None]*f32(col)
    q=p*f32(al);return a*(1-q[...,3:])+q[...,:3]*f32(dark)
def big(a,n,t,t0,cx,cy,wf,t1=99,cold=0.,al=1.,push=.035,gl=.10,col=AMB,sh=.8,slam=False,l=None):   # دخول كلمة مجسّمة ولمعتها
    if t<t0-.05 or t>t1+.30: return a
    u=out(t,t0-.05,t0+(.16 if slam else .50),3 if slam else 4);e=ss(t,t1,t1+.28);im,b=lit(n,l if l is not None else .02+.96*ss(t,t0-.05,t0+1.25));s=wf*W*(1+(1.1 if slam else .30)*(1-u)+push*(t-t0)+.20*e)
    p=iron(stamp(im,b,cx*W,cy*H+(0 if slam else 46*(1-u)),s,0,(26 if slam else 15)*(1-u)**1.5+18*e),cold);return lay(a,p,min(1,u*1.6)*(1-e)*al,sh,gl,col,dark=((.98 if not slam else .85 if n=='almawt' else .60) if col is RED else 1)*(1+.55*np.exp(-max(0,t-t0)*5)))
def small(a,t,ws,xr,y,size,t1=99,col=None,gap=.30,center=False,k='m'):   # سطر مرافق رفيع، محاذاة يمين
    B=[word(s,k,size,24) for s,_ in ws];g=size*gap;tot=sum(b.shape[1]-48 for b in B)+g*(len(B)-1);x=xr*W+(tot/2 if center else 0);e=ss(t,t1,t1+.25);base=font(k,size)
    for (s,t0),b in zip(ws,B):
        u=out(t,t0-.05,t0+.38);bb=base.getbbox(s,**KW);w=b.shape[1]-48;cy=y*H+(bb[1]+bb[3])/2-size*.72    # خط أساس واحد
        if u>0 and e<1: m=place(b,x-w/2,cy+20*(1-u),1,0,8*(1-u)+10*e);a=a*(1-.75*(cl(glow(m,26)*1.7)*u*(1-e))[...,None]);a=over(a,m,BONE if col is None else col,u*(1-e))
        x-=w+g
    return a

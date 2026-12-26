"""انواع المشاهد + الانتقالات."""
from engine import *
from engine import _x,_y,_u,_v
import json
_J=json.load(open(f"{WORK}/{os.environ.get('FATENA_BEATS','beats.json')}")); BEATS=_J['beats']; _s=BEATS[-1]-BEATS[-2]
while BEATS[-1]<300: BEATS.append(BEATS[-1]+.6503)
BEATS=np.array(BEATS); ONS=np.load(f'{WORK}/onset.npy'); END=_J.get('end',294.0); HOOK=[]; BARS=[]
def pulse(t,k=9):
    i=max(0,np.searchsorted(BEATS,t+.01)-1); return math.exp(-k*max(0,t-BEATS[i])),i
def halfpulse(t,k=12):
    i=max(0,np.searchsorted(BEATS,t+.01)-1); h=(BEATS[i+1]-BEATS[i])/2; return math.exp(-k*max(0,(t-BEATS[i])%h))

def stick(img,i,k,x,y,s,rot=0,op=1,shade=1,out=0,outcol=(245,245,245),tint=None):
    p=photo(i); fx,fy,_=FACE[i]; c,n=math.cos(rot)*s,math.sin(rot)*s; M=np.float32([[c,-n,x-c*fx+n*fy],[n,c,y-n*fx-c*fy]])
    src=p.fg4[0] if k<=0 else p.fg4[1] if k>=1 else mix(p.fg4[0],p.fg4[1],k)
    o=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); a=o[:,:,3:].astype(np.float32)/255; f=o[:,:,:3].astype(np.float32)*shade
    if tint is not None: f=f.mean(2,keepdims=True)*np.float32(tint)/160
    if out:
        d=cv2.dilate(o[:,:,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*out+1,)*2)); d=cv2.GaussianBlur(d,(0,0),1)[:,:,None]/255.
        sh=cv2.GaussianBlur(cv2.resize(np.roll(d,(18,22),(0,1)),(W//4,H//4)),(0,0),5); img=img*(1-.45*cv2.resize(sh,(W,H))[:,:,None]*op)
        img=img*(1-d*op)+np.float32(outcol)*d*op
    return img*(1-a*op)+f*op

def outline(img,p,cam,prog,op=1,head=.25,th=3):
    if prog<=0: return img
    pts=p.contour[::3]; M=cam.fgM(); q=(pts@M[:,:2].T+M[:,2]); n=len(q); L=np.zeros((H//2,W//2),np.uint8)
    e=int(n*min(1,prog)); seg=q[:e]/2
    if len(seg)>2: cv2.polylines(L,[(seg*8).astype(np.int32)],False,255,max(1,th//2+1),cv2.LINE_AA,3)
    L=L.astype(np.float32)/255; g=cv2.GaussianBlur(L,(0,0),4)*2+cv2.GaussianBlur(L,(0,0),18)*4+L
    return img+cv2.resize(g,(W,H))[:,:,None]*GOLD*op*.8

def shot(o,t,x,u):
    """مشهد 2.5D. t: زمن مطلق، x: تقدم 0..1، u: ثوان منذ البداية"""
    i=o['p']; p=photo(i); b,bi=pulse(t); E=o.get('en',0); k=o.get('k',0)
    cam=Cam(i,o['fr'],o['mv'],x,punch=.045*E*b,rot=o.get('rot',0)*(x-.5)+(.004*E*b*(1 if bi%2 else -1)))
    if k=='beat': k=1 if (bi-o['b0'])%2 else 0
    kb,kf=(0,1) if k=='sel' else (1,0) if k=='rsel' else (k,k)
    blur=o.get('blur',0)
    fblur=0
    if o.get('rack'): r=ease(x*2.2-.35); blur=9*r; fblur=11*(1-r)
    def comp(kb,kf):
        im=render_bg(p,cam,kb,blur)
        if o.get('dark'):
            c=cam.pt(FACE[i][0],FACE[i][1]+150); d=((_x*W/2+W/2-c[0])**2+(_y*H/2+H/2-c[1])**2)/(620*(1+.1*b))**2; im=im*(.10+.75*np.exp(-d)[:,:,None]*(1-o['dark']*.7))
        elif o.get('dim'): im=im*o['dim']
        if o.get('rays'): im=im+rays(t,*(o.get('rp',(.78,-.12))))*np.float32([150,205,255])*o['rays']*(.75+.5*b*E)
        if o.get('txt'):
            s,sz,tx,ty=o['txt'][:4]; im=put(im,s,tx,ty,sz,o.get('font','ruqaa'),eout(u/.9),1,o.get('tw',0),sc=1+.05*x+.03*b*E,t=u)
        if o.get('fog'): f=fogmap(t)*o['fog']; im=im*(1-f)+np.float32([205,212,218])*f*(.55 if o.get('dark') else .9)
        fg=render_fg(p,cam,kf)
        if o.get('echo'):
            for q in (3,2,1):
                for sd in(-1,1):
                    f=render_fg(p,cam,0,ox=sd*q*(110+60*eout(u/.8)+26*b)*cam.z/1.5,sc=1-.035*q); im=over(im,(f[0]*(np.float32([.55,.85,1.2]) if o['echo']=='gold' else .55),f[1]),.62-.14*q)
        if o.get('out'): im=outline(im,p,cam,o['out']*u/max(.1,o['dur']*.75) if o['out']<5 else 1,op=.7+.5*b*E,th=4)
        if fblur>.5:
            Z=np.dstack(fg); Z=cv2.resize(cv2.GaussianBlur(cv2.resize(Z,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),fblur/4+.2),(W,H)); fg=(Z[:,:,:3],Z[:,:,3:])
        if o.get('dark'): fg=(fg[0]*(1-.25*o['dark']),fg[1])
        return over(im,fg)
    if k=='in' or k=='out':
        A,B=comp(0,0),comp(1,1); c=cam.pt(FACE[i][0],FACE[i][1]); q=(u-o.get('kd',0))/o.get('ks',1.3); q=max(0,q)
        d=np.sqrt((_x*W/2+W/2-c[0])**2+(_y*H/2+H/2-c[1])**2)/1500+.42*(INK-.5); v=q*1.45-.25-d
        m=(v/.05).clip(0,1)[:,:,None]; m=1-m if k=='out' else m; im=A*(1-m)+B*m+np.exp(-(v/.035)**2)[:,:,None]*GOLD*.9*(0<q<1.3)
    elif k=='split':
        A,B=comp(0,0),comp(1,1); c=cam.pt(FACE[i][0],0)[0]+ (W*.9)*(1-eout(u/.7)); m=((_x*W/2+W/2-c+_y*90)/3).clip(0,1)[:,:,None]; im=A*(1-m)+B*m+np.exp(-((_x*W/2+W/2-c+_y*90)/5)**2)[:,:,None]*GOLD
    else: im=comp(kb,kf)
    if o.get('ftxt'):
        s,sz,tx,ty=o['ftxt'][:4]; im=put(im,s,tx-14*x,ty,sz,o.get('font','ruqaa'),eout((u-.15)/1.1),1-ease((x-.86)/.14)*(o.get('tr2',1)),o.get('tw',0),sc=1+.03*x,t=u)
    if o.get('leak'): im=screen(im,leak(t,o['leak']))
    if o.get('dust'): im=im+dust(t,int(130*o['dust']),E*.6)*.75
    return im

# ---- لوحات ----
def tri(o,t,x,u):
    im=np.full((H,W,3),8.,np.float32); b,bi=pulse(t); ph=o['ps']; n=len(ph); g=10; w=(W-g*(n-1))//n; sp=BEATS[bi+1]-BEATS[bi]
    for j,i in enumerate(ph):
        s=eout((u-j*sp*o.get('st',.5))/.42)
        if s<=0: continue
        k=o.get('k',0); k=(1 if (bi+j)%2 else 0) if k=='alt' else k
        c=Cam(i,o['fr'],o['mv'],x,(w,H),punch=.03*b); c.S*=1; p=photo(i)
        c.cx=min(p.w-w/2/c.S,max(w/2/c.S,FACE[i][0]+(20 if i in(3,1) else 0)))
        q=over(render_bg(p,c,k),render_fg(p,c,k)); y=int((1-s)*H*(1 if j%2 else -1)); xx=j*(w+g)
        q=np.roll(q,y,0); 
        if y>0: q[:y]=8
        elif y<0: q[y:]=8
        im[:,xx:xx+w]=q
    if o.get('ftxt'): s,sz,tx,ty=o['ftxt']; im=put(im*(.72),s,tx,ty,sz,'ruqaa',eout((u-.3)/.8),t=u,sc=1+.03*x)
    return im+dust(t,70)*.6

CARD={}
def card(i,k):
    if (i,k) not in CARD:
        p=photo(i); a=p.a[:,:,None]/255.; c=(p.bg[k]*(1-a)+p.fg4[k][:,:,:3]).clip(0,255).astype(np.uint8); c=cv2.resize(c,(920,500),interpolation=cv2.INTER_AREA)
        c=cv2.copyMakeBorder(c,16,16,16,16,cv2.BORDER_CONSTANT,value=(236,240,243)); CARD[i,k]=cv2.copyMakeBorder(c,3,3,3,3,cv2.BORDER_CONSTANT,value=(0,0,0))
    return CARD[i,k]
def wall(o,t,x,u):
    """معرض صور ثلاثي الابعاد تطير الكاميرا داخله"""
    b,_=pulse(t); g=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; im=np.broadcast_to(np.float32([26,20,16])*(1-.5*g),(H,W,3)).copy(); im=im+rays(t,.5,-.2)*np.float32([110,150,190])*.8
    cs=[]; F=1250; m=o.get('mode','tunnel'); cx,cy,yaw=0,0,0
    if m=='tunnel':
        cz=lerp(-1500,3900,x**1.15)+30*b; yaw=.10*math.sin(x*5); cx=90*math.sin(x*4)
        for j in range(24): sd=-1 if j%2 else 1; cs.append(((j*4)%9+1,sd*(560+60*math.sin(j*1.7)),(-250 if (j//2)%2 else 235),-700+j*235,sd*-.5,(j%3==0)*1))
    else:
        cz=lerp(-3700,-1900,ease(x)); cx=lerp(-900,250,ease(x)); yaw=lerp(-.35,.08,ease(x)); cy=lerp(-250,0,x)
        for j in range(15): cs.append((j%9+1 if j!=7 else o.get('hero',6),(j%5-2)*1010,(j//5-1)*580,120*math.sin(j*2.1),0,1 if (j+int(u/1.3))%3==0 else 0))
    R=np.array([[math.cos(yaw),0,-math.sin(yaw)],[0,1,0],[math.sin(yaw),0,math.cos(yaw)]])
    for (i,X,Y,Z,ry,k) in sorted(cs,key=lambda c:-c[3]):
        hw,hh=479,269; P=[]
        for a,q in((-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)): P.append(R@np.array([X+a*math.cos(ry)-cx,Y+q-cy,Z+a*math.sin(ry)-cz]))
        P=np.array(P)
        if P[:,2].min()<130: continue
        c=card(i,k); hh_,ww_=c.shape[:2]; d=P[:,:2]/P[:,2:]*F+[W/2,H/2]
        if d[:,0].max()<0 or d[:,0].min()>W or d[:,1].max()<0 or d[:,1].min()>H: continue
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[ww_,0],[ww_,hh_],[0,hh_]]),np.float32(d)); f=cv2.warpPerspective(c,M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32); a=cv2.warpPerspective(np.full((hh_,ww_),255,np.uint8),M,(W,H))[:,:,None]/255.
        z=P[:,2].mean(); s=min(1,1900/z)*min(1,(z-130)/350+.2); im=im*(1-a)+f*(.12+.95*s)*a
    return im+dust(t,150,.5)*.7
def strip(o,t,x,u):
    """شريط سينمائي مائل"""
    b,bi=pulse(t); im=np.full((H,W,3),(18,16,15),np.float32)
    for r,(sp,y,sc) in enumerate([(420,-10,.72),(-560,375,.88),(420,820,.72)]):
        w,h=int(958*sc),int(538*sc); off=(u*sp+r*400+2000); 
        for j in range(-2,5):
            J=j-int(off//w) if False else j; X=int(J*w+(off%w)-w*.5); idx=(J-int(off//w))%9+1; k=1 if (idx+bi)%3==0 else 0; c=cv2.resize(card(idx,k),(w-14,h-70),interpolation=cv2.INTER_AREA)
            x0,x1=max(0,X),min(W,X+w-14); y0,y1=max(0,y+35),min(H,y+35+c.shape[0])
            if x1>x0 and y1>y0: im[y0:y1,x0:x1]=c[y0-y-35:y1-y-35,x0-X:x1-X]
            for q in range(0,w,58):
                for yy in(y+8,y+h-26):
                    xx=X+q
                    if 0<=xx<W-30 and 0<=yy<H-18: im[yy:yy+18,xx:xx+30]=205
    return warp(im,1.24+.04*b,rot=-.085)
PAL={'gold':((60,165,235),(20,60,110)),'cream':((205,225,238),(40,40,46)),'red':((38,30,172),(20,12,60)),'ink':((30,24,20),(80,190,245)),'teal':((96,82,24),(180,215,235))}
def cutout(o,t,x,u):
    """كولاج بوب: قصاصة + هالفتون + نص عملاق"""
    b,bi=pulse(t); c1,c2=[np.float32(c) for c in PAL[o['pal']]]; im=np.broadcast_to(c1,(H,W,3)).copy()
    th=np.arctan2(_y*H,_x*W+300); im=im*(1-.10*((np.sin(th*18+t*1.2)>0)[:,:,None]))
    X=_x*W/2+W/2; Y=_y*H/2+H/2; dots=(np.sin((X+Y)*math.pi/22)*np.sin((X-Y+t*40)*math.pi/22)); lv=(Y/H*1.5-.65); m=((dots-(1-lv*1.2))*4).clip(0,1)[:,:,None]; im=im*(1-m*.55)+c2*m*.55
    cv2.circle(im,(int(o.get('x',960)),470),int(330+60*eout(u/.4)+22*b),tuple(float(v) for v in c2),-1,cv2.LINE_AA)
    if o.get('txt'): s,sz,tx,ty=o['txt']; im=put(im,s,tx+(1-eout(u/.35))*700,ty,sz,'lale',1.2,1,1,glow=0,sc=1+.03*b)
    s=o.get('s',1.0)*(1+.10*(1-eout(u/.3))+.025*b+.03*x); i=o['p']
    st=int(u*12)/12; return stick(im,i,o.get('k',0),o.get('x',960),o.get('y',330),s,rot=.02*math.sin(st*9),out=9)
def lineup(o,t,x,u):
    """تسع نسخ منه على مسرح مظلم"""
    b,bi=pulse(t); im=np.zeros((H,W,3),np.float32)+np.float32([20,15,12]); im=im+rays(t,.5,-.25)*np.float32([140,195,250])*(1.1+.5*b)+rays(t+40,.15,-.2)*np.float32([170,140,90])*.7
    if o.get('txt'): s,sz,tx,ty=o['txt']; im=put(im,s,tx,ty,sz,'ruqaa',eout(u/.9),t=u,sc=1+.04*x)
    pan=lerp(150,-150,x); f=fogmap(t)
    for row,(ids,s,y,sh,pm) in enumerate([((1,5,6,4),.62,400,.42,.5),((2,3,7,9),.80,440,.68,.85),((8,),1.08,400,1.0,1.25)]):
        n=len(ids); xs=[-760,-330,330,760] if row==0 else [-880,-455,455,880] if row==1 else [0]
        for j,i in enumerate(ids):
            e=eout((u-.12*(2-row)-.07*j)/.6); im=stick(im,i,o.get('k',0),W/2+xs[j]*(1.0)+pan*pm,y+(1-e)*500,s*(1+.02*b*(row==2))*(1+.05*x*pm),op=min(1,e*1.4),shade=sh)
        im=im*(1-f*.22)+np.float32([190,200,215])*f*.22*(.4+.3*row)
    return im+dust(t,150,.4)
def dbl(o,t,x,u):
    """تعريض مزدوج: مشهد الحرم داخل ملامحه"""
    i=o['p']; p=photo(i); b,_=pulse(t); s=o.get('s',2.6)*(1+.07*x); fx,fy,_h=FACE[i]; X,Y=o.get('x',980),o.get('y',470); M=np.float32([[s,0,X-s*fx],[0,s,Y-s*fy]])
    f=cv2.warpAffine(p.fg4[0],M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=f[:,:,3:].astype(np.float32)/255; f=f[:,:,:3].astype(np.float32)
    q=photo(o['q']); c=Cam(o['q'],'wide','truckL',x); sc=render_bg(q,c,o.get('k',0))
    X_,Y_=_x*W/2+W/2,_y*H/2+H/2; base=np.full((H,W,3),(228,234,238),np.float32)*(1-.12*fogmap(t)) if o.get('light',1) else np.full((H,W,3),(18,14,12),np.float32)
    v=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; r=((X_-X)**2+(Y_-Y)**2)/(s*o.get('fr_',95))**2; w=(1-.72*np.exp(-r*r))[:,:,None]*(.75+.25*v)
    ins=screen(f*1.05,sc*w*.95) if o.get('light',1)==0 else (f*(1-w)+screen(f*.65,sc)*w)
    im=base*(1-a)+ins*a
    if o.get('ftxt'): z,sz,tx,ty=o['ftxt']; im=put(im,z,tx,ty,sz,'ruqaa',eout((u-.2)/1),t=u,glow=.35 if o.get('light',1) else .8)
    return im+dust(t,60)*.5
def slices(o,t,x,u):
    """شرائح عمودية تتجمع على الايقاع"""
    im=shot(o,t,x,u); n=9; w=W//n+1; b,_=pulse(t,6); e=1-eout(u/.55); out=im.copy()
    for j in range(n):
        d=int(((j%2)*2-1)*(e*620+46*b*o.get('amp',1)*(1 if u>.6 else 0))); out[:,j*w:(j+1)*w]=np.roll(im[:,j*w:(j+1)*w],d,0)
    return out
def mirror(o,t,x,u):
    im=shot(o,t,x,u); h=im[:,W//2:]; l=im[:,:W//2]; return np.concatenate([l,l[:,::-1]],1)
def multi(o,t,x,u):
    """وميض لقطات متتابعة على كل نصف ضربة"""
    b,bi=pulse(t); h=1 if t-BEATS[bi]>(BEATS[bi+1]-BEATS[bi])/2 else 0; j=((bi-o['b0'])*2+h)//o.get('div',1); a=o['seq'][j%len(o['seq'])]
    q=dict(o,p=a[0],fr=a[1],mv='fast',k=a[2] if len(a)>2 else j%2); hh=halfpulse(t); im=shot(q,t,min(1,(1-hh)),.5); return ca(im,16*hh)
def opening(o,t,x,u):
    im=np.zeros((H,W,3),np.float32); p=photo(3); cam=Cam(3,'close','push',x); f=render_fg(p,cam,0)
    r=ease((u-2.2)/2.6); lx=lerp(1.5,-.05,ease((u-1.2)/3.6)); li=np.exp(-((_x-lx+_y*.25)/.42)**2)[:,:,None]
    im=im+rays(t,.8,-.2)*np.float32([120,165,210])*ease(u/3)*.8; fo=fogmap(t)*.35*ease(u/2); im=im+fo*np.float32([90,92,96])
    im=im*(1-f[1])+f[0]*(li*.95+.25*r); im=outline(im,p,cam,ease((u-.5)/3.4)*1.0,op=1-.75*ease((u-3.8)/1.2)); return im+dust(t,130)*ease(u/1.5)
def endcard(o,t,x,u):
    p=photo(1); cam=Cam(1,'full','truckL',x); im=over(render_bg(p,cam,0,5*ease((x-.3)*2)),render_fg(p,cam,0)); im=im*(1-.72*ease((x-.25)*2.2)); im=im+rays(t,.8,-.1)*np.float32([120,170,220])*.6
    im=put(im,'الفاتنة',960,430,300,'ruqaa',eout((u-2.6)/1.6),t=u,sc=1+.03*x)
    im=put(im,'غناء  ماجد المهندس',960,680,58,'kufi',eout((u-3.8)/1.2),white=1,glow=.2); im=put(im,'ألحان  أحمد الهرمي',960,770,44,'kufi',eout((u-4.4)/1.2),.8,white=1,glow=.2)
    return im+dust(t,170)*.9
KIND=dict(shot=shot,tri=tri,wall=wall,strip=strip,cutout=cutout,lineup=lineup,dbl=dbl,slices=slices,mirror=mirror,multi=multi,opening=opening,endcard=endcard)

# ---- الانتقالات ----
BLEND={'ink':1.0,'diss':1.1,'sil':.75,'blinds':.55,'circle':.55}; SELF={'whip':.17,'whipR':.17,'zoom':.18,'glitch':.13,'spin':.18}
def drawraw(sh,t): u=t-sh['t0']; return KIND[sh['kind']](sh,t,min(1.25,u/sh['dur']),u)
def frame(TL,n):
    t=n/FPS; n=int(t*30); j=max(0,int(np.searchsorted([s['t0'] for s in TL],t+1e-6))-1); s=TL[j]; u=t-s['t0']; im=drawraw(s,t); tr=s.get('tr','cut'); fl=0; cab=0
    b,bi=pulse(t); E=s.get('en',0)
    if tr in BLEND and u<BLEND[tr] and j:
        q=u/BLEND[tr]; A=drawraw(TL[j-1],t)
        if tr=='diss': m=ease(q); im=A*(1-m)+im*m
        elif tr=='ink': v=q*1.3-.12-INK; m=(v/.06).clip(0,1)[:,:,None]; im=A*(1-m)+im*m+np.exp(-(v/.03)**2)[:,:,None]*GOLD*1.1
        elif tr=='circle': r=np.sqrt(_x**2*3.16+_y**2); v=eout(q)*2.2-r; m=(v/.01).clip(0,1)[:,:,None]; im=A*(1-m)+im*m+np.exp(-(v/.03)**2)[:,:,None]*GOLD
        elif tr=='blinds': v=((_x*8+_y*1.2)%1); m=((eout(q)*1.15-v)/.05).clip(0,1)[:,:,None]; im=A*(1-m)+im*m
        elif tr=='sil' and 'p' in TL[j-1]:
            i=TL[j-1]['p']; p=photo(i); z=.9+q**2.4*26; fx,fy,_=FACE[i]; a=cv2.warpAffine(p.a,np.float32([[z,0,960-z*fx],[0,z,lerp(400,540,q)-z*(fy+lerp(0,300,q))]]),(W,H),borderMode=cv2.BORDER_REPLICATE)[:,:,None]/255.
            a=a*min(1,q*5); im=A*(1-a)+im*a
    for h in HOOK: im=h(TL,j,im,t)
    nx=TL[j+1].get('tr','cut') if j+1<len(TL) else ''; rem=s['t0']+s['dur']-t
    for T,q,sg in((tr,1-u/SELF.get(tr,1),1),(nx,1-rem/SELF.get(nx,1),-1)):
        if T in SELF and 0<q<=1.01:
            e=q**2
            if T in('whip','whipR'): d=(1 if T=='whip' else -1)*sg; im=warp(im,1,dx=d*e*900); kx=int(e*330)|1; im=cv2.blur(im,(kx,1))
            elif T=='zoom': im=zoomblur(warp(im,1+(e*.6 if sg<0 else e*.35)),.45*e+.01); cab=max(cab,18*e)
            elif T=='spin': im=zoomblur(warp(im,1+.5*e,rot=sg*-e*.9),.25*e)
            elif T=='glitch': im=glitch(im,q,n//2)
    if tr in('flash','zoom','whip','whipR','spin'): fl=max(fl,(.85 if tr=='flash' else .16)*math.exp(-u*9))
    if tr=='flash' and u<.5: cab=max(cab,14*math.exp(-u*8))
    if E: 
        on=ONS[min(n,len(ONS)-1)]; cab=max(cab,E*5*b*b); a=E*5*b*b; im=warp(im,1.006,dx=a*math.sin(t*69),dy=a*math.cos(t*93)) if a>.6 else im
    im=ca(im,cab)
    # اشرطة سينمائية تنفتح مع اللازمة
    lv=0
    for a,c in (BARS or ((0,138),(BEATS[130]-.5,0),(BEATS[256]-.6,138),(BEATS[306],70),(BEATS[352]-.5,0),(BEATS[416],138))): lv=lerp(lv,c,ease((t-a)/1.0)) if t>=a else lv
    if t<1: lv=BARS[0][1] if BARS else 138
    if s['kind'] in('cutout','strip','tri','multi') : lv=0 if BARS or t>BEATS[130] else lv
    return finish(im,n,bars=lv,flash=fl,fade=min(ease(t/.8+.02),ease((END-t)/2.2)),bloom=.0 if s.get('pal') else .38,expo=1+.07*E*b)

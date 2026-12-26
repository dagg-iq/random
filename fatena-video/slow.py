"""النسخة البطيئة: كل صورة فصل واحد، كل مؤثر مرة واحدة، حركة كاميرا بطيئة باتجاه واحد بلا نبض. خط ثمانية مع تمديد حي للحروف."""
from engine import *
from engine import _x,_y,_u,_v
import json
J=json.load(open(f'{WORK}/beats_slow.json')); B=J['beats']; END=J['end']; NF=int(END*FPS); BAR=104
IV=np.float32([214,232,243])                       # عاجي دافئ
TH=lambda fam,w:f'{FONTS}/thm/thmanyah{fam}-{w}.otf'
sm=lambda a,b,x:ease((x-a)/(b-a))
soft=lambda x:.5-.5*math.cos(math.pi*min(1,max(0,x)))

# ---------------- نص يتمدد: "_" موضع الكشيدة، sw: نهاية ممدودة ----------------
class Word:
    def __init__(s,txt,size,fam='serifdisplay',w='Bold',sw=False,kn=3):
        f=ImageFont.truetype(TH(fam,w),size); n=txt.count('_'); pad=int(size*.30)
        asc,H0=int(size*1.25),int(size*2.05)
        def R(k,swf):
            t='';i=0
            for c in txt:
                if c=='_': t+='ـ'*k[i]; i+=1
                else: t+=c
            fe=['swsh'] if swf else None; L=f.getbbox(t,direction='rtl',language='ar',features=fe,anchor='ls'); im=Image.new('L',(int(L[2]-L[0])+2*pad,H0)); ImageDraw.Draw(im).text((pad-L[0],asc),t,font=f,fill=255,direction='rtl',language='ar',features=fe,anchor='ls'); return np.asarray(im,np.float32)/255
        full=R([kn]*n,sw); W0=full.shape[1]
        def cl(a,b):                                   # عدد الاعمدة المتطابقة من اليسار مع سماح بكسلين
            m=min(a.shape[1],b.shape[1]); k=np.ones((5,5),np.uint8); a,b=a[:,:m],b[:,:m]; d=((a-cv2.dilate(b,k)>.45)|(b-cv2.dilate(a,k)>.45)).any(0); return int(np.argmax(d)) if d.any() else m
        reg=[]
        for i in range(n):
            k=[kn]*n; k[i]=1; v=R(k,sw); l=cl(full,v); r=cl(full[:,::-1],v[:,::-1]); reg.append((l,max(l+4,W0-r),'k'))
        if sw: v=R([kn]*n,False); r=cl(full[:,::-1],v[:,::-1]); reg.append((pad,W0-r,'s'))
        s.order=sorted(range(len(reg)),key=lambda i:reg[i][0]); s.reg=[reg[i] for i in s.order]
        nl,lab,st,_=cv2.connectedComponentsWithStats((full>.12).astype(np.uint8)); s.dots=[]; base=full.copy()
        for j in range(1,nl):
            x,y,w_,h_,ar=st[j]
            for (a,b,_t) in s.reg:
                if x+w_/2>a-size*.5 and x+w_/2<b+size*.5 and w_<size*.42 and h_<size*.30:
                    s.dots.append((x+w_/2,x,y,w_,h_,np.where(lab[y:y+h_,x:x+w_]==j,full[y:y+h_,x:x+w_],0))); base[y:y+h_,x:x+w_][lab[y:y+h_,x:x+w_]==j]=0; break
        T=(base>.5).sum(0); R2_=[]                         # نحصر التمديد في اطول امتداد رفيع: الكشيدة نفسها لا الحروف
        for (a,b,t_) in s.reg:
            if t_=='k':
                a0,b0=max(0,int(a-size*.25)),min(W0,int(b+size*.25)); thin=(T[a0:b0]>0)&(T[a0:b0]<size*.20); best=(0,0); c0=None
                for q in range(len(thin)+1):
                    if q<len(thin) and thin[q]: c0=q if c0 is None else c0
                    elif c0 is not None:
                        if q-c0>best[1]-best[0]: best=(c0,q)
                        c0=None
                g=max(2,int(size*.02)); a,b=a0+best[0]+g,a0+best[1]-g
            R2_.append((a,max(a+6,b),t_))
        s.reg=R2_
        s.base=base; s.W0=W0; s.H=H0; s.asc=asc; s.pad=pad; s.size=size
    def draw(s,fac):
        """fac: معامل التمديد لكل منطقة بترتيب ظهورها في النص"""
        f=[fac[i] for i in s.order]; xs=[0.];xo=[0.]
        for (a,b,_),k in zip(s.reg,f): xo.append(xo[-1]+a-xs[-1]); xs.append(a); xo.append(xo[-1]+(b-a)*k); xs.append(b)
        xo.append(xo[-1]+s.W0-xs[-1]); xs.append(s.W0); Wn=int(math.ceil(xo[-1])); q_=np.arange(s.W0+1,dtype=np.float64); den=np.ones(s.W0)     # كثافة تمديد ناعمة كي تبقى الكشيدة منحنى واحدا بلا كسرة
        for (a,b,t_),k in zip(s.reg,f):
            a,b=int(a),int(b); u_=(np.arange(b-a)+.5)/(b-a); w_=np.sin(np.pi*u_)**1.5; w_/=w_.mean(); den[a:b]=np.maximum(.12,1+(k-1)*w_) if k>1 else k; den[a:b]*=k*(b-a)/den[a:b].sum()
        cum=np.concatenate([[0],np.cumsum(den)]); xs,xo=q_,cum; Wn=int(math.ceil(cum[-1])); X=np.interp(np.arange(Wn)+.5,xo,xs).astype(np.float32)-.5
        m=np.broadcast_to(X[None],(s.H,Wn)).copy(); y=np.broadcast_to(np.arange(s.H,dtype=np.float32)[:,None],(s.H,Wn)).copy(); o=cv2.remap(s.base,m,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        for cx,x,yy,w,h,a in s.dots:
            q=None
            for (a_,b_,t_) in s.reg:                        # النقطة تتبع حرفها لا الكشيدة
                if t_=='k' and a_<cx<b_: e_=a_ if cx-a_<b_-cx else b_; q=float(np.interp(e_,xs,xo))+cx-e_-w/2
            q=float(np.interp(cx,xs,xo))-w/2 if q is None else q; x0=int(math.floor(q)); fr=q-x0; a2=cv2.warpAffine(np.pad(a,((0,0),(0,1))),np.float32([[1,0,fr],[0,1,0]]),(w+1,h)); x1=max(0,x0); e=min(Wn,x0+w+1)
            if e>x1: o[yy:yy+h,x1:e]=np.maximum(o[yy:yy+h,x1:e],a2[:,x1-x0:e-x0])
        return o,xo[-1]
    def grow(s,target,e,f0=.8,s1=1.12):
        """معاملات التمديد بحيث يصل عرض الكلمة الى target عند e=1"""
        L=[(b-a,t) for a,b,t in s.reg]; k=[l for l,t in L if t=='k']; sw=sum(l for l,t in L if t=='s'); fix=s.W0-2*s.pad-sum(l for l,_ in L); K=max(.5,(target-fix-sw*s1)/max(1,sum(k))) if k else 0
        o=[0]*len(L)
        for n,i in enumerate(s.order): o[i]=lerp(f0,K,e) if L[n][1]=='k' else lerp(min(.55,s1),s1,e)
        return o
@functools.lru_cache(None)
def word(*a): return Word(*a)

def lay(w,fac,xr,y,sc=1,rev=1,op=1,quad=None):
    """قناع النص على الشاشة. xr: الحافة اليمنى، y: خط الاساس. rev: كشف ناعم من اليمين"""
    if op<=0 or rev<=0: return None
    a,wn=w.draw(fac)
    if rev<1:
        X=np.linspace(1,0,a.shape[1],dtype=np.float32)[None]; m=((rev*1.45-X)/.45).clip(0,1); a=a*(m*m*(3-2*m))
        k=(1-rev)**1.5*9
        if k>.4: a=cv2.GaussianBlur(a,(0,0),k)
    if quad is not None:
        cw=int(quad[1]); quad=quad[0]; a=a[:,-cw:]; a=np.pad(a,((0,0),(cw-a.shape[1],0)))
        M=cv2.getPerspectiveTransform(np.float32([[0,w.asc-w.size*.95],[a.shape[1],w.asc-w.size*.95],[a.shape[1],w.asc+w.size*.42],[0,w.asc+w.size*.42]]),np.float32(quad)); o=cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_AREA)
    else: o=cv2.warpAffine(a,np.float32([[sc,0,xr-(wn-w.pad)*sc],[0,sc,y-w.asc*sc]]),(W,H),flags=cv2.INTER_LINEAR)
    return (o*op)[:,:,None]
def ink(im,a,col=IV,glow=.16,sh=.35,lit=None):
    if a is None: return im
    q=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))[:,:,None]
    c=col if lit is None else col*lit; return (im*(1-sh*q)+q*IV*glow*.5)*(1-a)+c*a

# ---------------- الكاميرا والطبقات ----------------
FR.update({'c1':(-40,None,1.13),'c2':(-330,165,1.42),'c3':(330,120,1.50),'c4':(0,235,1.34),'c5':(230,190,1.40),'c6':(0,None,1.12),'c7':(-250,215,1.40),'c8':(0,175,1.50),'c9':(0,190,1.24)})
_fr=framing
def fr2(i,n):
    if n=='c1': return FACE[1][0]-40,598,1.13
    if n=='c6': return FACE[5][0]-20,744,1.12
    return _fr(i,n)
import engine as EN
EN.framing=fr2
def cam(i,n,mv,x): MV['_']=mv; return Cam(i,n,'_',x)
def wrap(bg,a):
    q=lambda v:cv2.resize(v,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q(bg),(0,0),9); e=1-cv2.GaussianBlur(q(a),(0,0),4)
    return cv2.resize(b,(W,H))*(cv2.resize(e,(W,H))[:,:,None]*a*.55)
def dmap(p,c): X=_u/c.S; Y=_v/c.S; return cv2.resize(cv2.remap(p.d,(X+c.cx-.3*c.T[0])/4,(Y+c.cy)/4,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(W,H))
def defocus(v,r):
    if r<.6: return v
    q=cv2.resize(v,(W//2,H//2),interpolation=cv2.INTER_AREA); k=int(r)|1; ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)).astype(np.float32); ker/=ker.sum(); q=cv2.filter2D(q,-1,ker); q=cv2.GaussianBlur(q,(0,0),.8); return cv2.resize(q,(W,H)).reshape(v.shape)
MUTE=.74                                            # الوان هادئة: مزيج مع الاصل الاحادي
def sun(x,y,r,s,col=(120,190,255)):
    g=np.exp(-(((_x*W/2+W/2-x)**2+(_y*H/2+H/2-y)**2)/(r*r)))[:,:,None]; return g*np.float32(col)*s

# كل فصل: دالة (t مطلق، u ثوان منذ بداية الفصل، x تقدم 0..1) -> (خلفية مع النص، لون الشخص، قناعه، اضافة امامية)
def c1(t,u,x):                                      # يمشي وحيداً. الضوء يصل من البعيد. العنوان يمر من خلفه
    p=photo(1); c=cam(1,'c1',(1,1.07,-110,110,0,0,-.03,-.07,75,-75),x); bg=render_bg(p,c,0); fg=render_fg(p,c,0)
    d=dmap(p,c); l=sm(.2,4.6,u); g=((l*1.5-d*.75)/.5).clip(0,1)[:,:,None]; bg=bg*(.03+.97*g)*.80; f=fg[0]*(.02+.98*sm(1.8,5.6,u))
    w=word('الفاتن_ة',300); e=soft((u-5.9)/4.2); a=lay(w,w.grow(1640,e),1850-26*x,640,1,sm(5.7,7.6,u),1); bg=ink(bg,a,glow=.3); return bg,f,fg[1],0
def c2(t,u,x):                                      # التركيز ينتقل من الطلاب اليه
    p=photo(7); c=cam(7,'c2',(1,1.05,-70,60,0,0,-.03,-.06,-22,22),x); r=sm(.7,3.0,u); bg=defocus(render_bg(p,c,0),17*r); fg=render_fg(p,c,0); k=15*(1-r)
    if k>.6: q=defocus(np.dstack(fg),k); fg=(q[:,:,:3],q[:,:,3:])
    bg=bg*(1-.28*r); A=None
    w1,w2=word('صب_اح',235),word('الخي_ر',235); a=lay(w1,w1.grow(800,soft((u-1.9)/4.4)),985+10*x,455,1,sm(1.7,3.2,u)); b=lay(w2,w2.grow(860,soft((u-2.6)/4.4)),985+10*x,735,1,sm(2.4,4.0,u)); bg=ink(ink(bg,a,sh=.5),b,sh=.5); return bg,fg[0],fg[1],0
def c3(t,u,x):                                      # اقتراب بطيء من العينين
    p=photo(8); c=cam(8,'c3',(1,1.17,60,-60,0,0,-.03,-.10,0,-60),x); bg=defocus(render_bg(p,c,0),5)*.74; fg=render_fg(p,c,0)
    w=word('العيون',285,'serifdisplay','Bold',True); a=lay(w,w.grow(0,soft((u-1.1)/4.6),s1=1.75),1820+14*x,600,1,sm(.9,2.6,u),1-sm(5.6,6.4,u)); bg=ink(bg,a,sh=.55); return bg,fg[0],fg[1],0
def c4(t,u,x):                                      # الزحام يمر كتعريض طويل وهو ثابت
    p=photo(9); c=cam(9,'c4',(1,1.06,0,0,20,-10,-.02,-.10,0,0),x); bg=render_bg(p,c,0); fg=render_fg(p,c,0); s=sm(.8,3.2,u)
    y0=c.pt(0,(285-40)*1.288)[1]; y1=c.pt(0,(520-40)*1.288)[1]; Y=_y*H/2+H/2; m=(((Y-y0)/60).clip(0,1)*((y1-Y)/50).clip(0,1))[:,:,None]
    k=int(150*c.S)|1; o=u*46; sh=lambda v,d:cv2.warpAffine(v,np.float32([[1,0,d],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT); g=cv2.blur(bg,(k,1)); mv=.5*sh(g,o-160)+.5*sh(cv2.blur(bg,(k//3|1,1)),160-o*.7); bg=bg*(1-m*s*.86)+mv*m*s*.86; bg=bg*.78
    w=word('الدن_يا',330); e=soft((u-.9)/5.2); a=lay(w,w.grow(1500,e),1715,600,1,sm(.8,2.6,u)); bg=ink(bg,a,sh=.55); return bg,fg[0],fg[1],0
def c5(t,u,x):                                      # عتمة وبقعة ضوء، ثم سكون قبل اللازمة
    p=photo(3); c=cam(3,'c5',(1,1.08,80,-80,0,0,-.03,-.09,30,-10),x); bg=defocus(render_bg(p,c,0),7); fg=render_fg(p,c,0); l=sm(.1,2.0,u)*(1-sm(6.7,7.85,u))
    P=c.pt(FACE[3][0],FACE[3][1]+170); g=np.exp(-(((_x*W/2+W/2-P[0])/620)**2+((_y*H/2+H/2-P[1])/560)**2))[:,:,None]; bg=bg*(.04+.42*g)*l; ry=rays(t*.4,.30,-.35); bg=bg+ry*np.float32([190,205,220])*.75*l
    f=fg[0]*(.16+.9*g)*l
    w1,w2=word('فزّ',250),word('قل_بي',300,'serifdisplay','Bold',True); o=1-sm(6.5,7.6,u); a=lay(w1,[],1800,430,1,sm(3.3,4.4,u),o); b=lay(w2,w2.grow(960,soft((u-3.9)/3.2)),1800,740,1,sm(3.8,5.2,u),o); bg=ink(ink(bg,a),b); return bg,f,fg[1],0
def c6(t,u,x):                                      # اللون يجري في عمق المكان. الكلمة مرسومة على الارض
    p=photo(5); c=cam(5,'c6',(1,1.10,-60,60,0,0,-.02,-.08,0,0),x); d=dmap(p,c)+.05*(INK-.5); s=1.12-1.35*soft((u-.25)/4.2); m=((d-s)/.16).clip(0,1)[:,:,None]*MUTE; bg=render_bg(p,c,0)*(1-m)+render_bg(p,c,1)*m; bg=bg+np.exp(-((d-s)/.05)**2)[:,:,None]*np.float32([90,170,235])*.30*(s>-.1); q=soft((u-.2)/1.6)*MUTE; f0,f1=render_fg(p,c,0),render_fg(p,c,1); f=f0[0]*(1-q)+f1[0]*q
    w=word('كل الوج_ود',300); e=soft((u-2.6)/4.6); Q=lambda X,Y:c.pt((X-40)*1.288,(Y-40)*1.288); gf=w.grow(1900,e); quad=([Q(395,800),Q(1625,800),Q(1800,968),Q(205,968)],1900+2*w.pad); a=lay(w,gf,0,0,1,sm(2.4,4.6,u),.90,quad)
    if a is not None: tex=(bg.mean(2,keepdims=True)/150).clip(.35,1.35); bg=bg*(1-a)+(IV*1.02*tex).clip(0,255)*a
    return bg,f,f0[1],0
def c7(t,u,x):                                      # شمس تعبر خلف المبنى
    p=photo(2); c=cam(2,'c7',(1.08,1.0,90,-90,0,0,-.08,-.02,-30,40),x); bg=mix(render_bg(p,c,0),render_bg(p,c,1),MUTE); fg=render_fg(p,c,1); sx=lerp(1500,420,x); sy=lerp(250,150,x); S_=sm(0,2,u)
    bg=bg*.80+sun(sx,sy,520,.42*S_)+sun(sx,sy,150,.55*S_,(190,225,255)); fr=sun(sx,sy,760,.13*S_)
    w1,w2=word('أغلى',200),word('البش_ر',320); a=lay(w1,[],1850-16*x,345,1,sm(1.3,2.8,u),1-sm(9.8,11.2,u)); b=lay(w2,w2.grow(1560,soft((u-2.0)/6)),1850-16*x,740,1,sm(1.9,3.7,u),1-sm(9.8,11.2,u)); lit=(.86+.35*np.exp(-((_x*W/2+W/2-sx)/520)**2))[:,:,None]; bg=ink(ink(bg,a,lit=lit,sh=.8),b,lit=lit,sh=.5); return bg,fg[0],fg[1],fr
def c8(t,u,x):                                      # هو ثابت والمكان يقترب خلفه
    p=photo(4); c=cam(4,'c8',(1,1.03,0,0,0,0,.04,-.40,0,0),soft(x)); bg=defocus(mix(render_bg(p,c,0),render_bg(p,c,1),MUTE),3)*.78; fg=render_fg(p,c,1); o=1-sm(10.1,11.3,u)
    w1,w2=word('ملام_ح',225),word('فرحت_ي',225,'serifdisplay','Bold',True); a=lay(w1,w1.grow(610,soft((u-4.6)/5)),1860,560,1,sm(4.4,5.8,u),o); b=lay(w2,w2.grow(630,soft((u-5.4)/5),s1=.8),715,560,1,sm(5.3,6.9,u),o); bg=ink(ink(bg,a,sh=.55),b,sh=.55); return bg,fg[0],fg[1],0
def c9(t,u,x):                                      # الابتسامة
    p=photo(6); z=soft(x); c=cam(6,'c9',(1,1.62,0,0,0,24,-.02,-.20,0,0),z); bg=defocus(mix(render_bg(p,c,0),render_bg(p,c,1),MUTE),9*z)*(.95-.14*z); fg=render_fg(p,c,1)
    w=word('دنيت_ي',330,'serifdisplay','Bold',True); o=1-sm(10.2,11.6,u); a=lay(w,w.grow(1700,soft((u-4.4)/5.4),s1=1.0),1840,600,1,sm(4.2,6.2,u),o); bg=ink(bg,a,sh=.5); return bg,fg[0],fg[1],dust(t*.45,110)*.5*sm(1,5,u)+leak(t*.35,.22)*sm(3,9,u)
def c10(t,u,x):                                     # الخاتمة: خط ضوء يصير كلمة
    im=np.zeros((H,W,3),np.float32)+np.float32([13,12,11])
    w=word('الفاتن_ة',300); e=soft((u-.9)/5.5); f=w.grow(1500,e,.8); a_,wn=w.draw(f); a=lay(w,f,W/2+(wn-2*w.pad)/2,600,1,sm(.8,3.0,u)); im=ink(im,a,glow=.35)
    s=word('غناء ماجد المهندس',50,'sans','Regular'); _,wn=s.draw([]); im=ink(im,lay(s,[],W/2+(wn-2*s.pad)/2,770,1,sm(3.4,4.8,u),.9),sh=0); s=word('ألحان أحمد الهرمي',38,'sans','Light'); _,wn=s.draw([]); im=ink(im,lay(s,[],W/2+(wn-2*s.pad)/2,838,1,sm(3.9,5.3,u),.7),sh=0)
    return im,im*0,np.zeros((H,W,1),np.float32),0
# ---------------- التسلسل: (دالة، ضربة البداية، الانتقال اليها، مدته) ----------------
CH=[(c1,0,None,0),(c2,14,'light',1.7),(c3,24,'column',1.5),(c4,34,'lens',1.7),(c5,46,'dark',1.5),(c6,58,'dawn',.0),(c7,73,'soul',2.0),(c8,90,'pan',2.4),(c9,108,'ink',2.2),(c10,130,'stay',2.4)]
T0=[0.]+[float(B[c[1]])-(.42 if c[2]=='dawn' else .02) for c in CH[1:]]; T1=T0[1:]+[END]
def layers(j,t):
    D=CH[j][3]; a=T0[j]-D/2; D2=CH[j+1][3] if j+1<len(CH) else 0; b=T1[j]+D2/2; return CH[j][0](t,t-a,min(1.,max(0.,(t-a)/(b-a))))
def comp(L,wr=True):
    bg,f,a,add=L; im=bg*(1-a)+f*a
    if wr and a.any(): im=im+wrap(bg,a)
    return im+add
LENS8=(985,263,19,14)
def frame(_TL,n):
    t=n/FPS; j=max(k for k in range(len(CH)) if t>=T0[k]); tr=None
    for k in range(1,len(CH)):
        D=CH[k][3]
        if D and abs(t-T0[k])<D/2: tr=CH[k][2]; q=(t-T0[k])/D+.5; j=k; break
    ex=1.
    if tr is None:
        im=comp(layers(j,t))
        # شروق ناعم يبلغ ذروته مع الضربة
        if CH[j][2]=='dawn': u=t-T0[j]; ex=(1+.5*math.exp(-u*1.9))*soft(u/.62)**1.6; im=im+(np.float32([225,238,250])-im).clip(0)*.35*math.exp(-u*2.0)
    else:
        LA=layers(j-1,t); cA=dict(MV)['_'];
        if tr=='lens':
            c=cam(8,'c3',(1,1.17,60,-60,0,0,-.03,-.10,0,-60),min(1.,max(0.,(t-(T0[j-1]-CH[j-1][3]/2))/(T1[j-1]+CH[j][3]/2-(T0[j-1]-CH[j-1][3]/2)))))
        A=comp(LA); LB=layers(j,t); Bm=comp(LB); e=soft(q)
        if tr=='light': l=cv2.GaussianBlur(cv2.resize(Bm.mean(2),(240,135),interpolation=cv2.INTER_AREA),(0,0),3)/255; m=((q*1.9-(1-cv2.resize(l,(W,H)).clip(0,1)))/.9).clip(0,1)[:,:,None]; m=m*m*(3-2*m); im=A*(1-m)+Bm*m
        elif tr=='column': X=lerp(-900,W+900,soft(q)); d=(_x*W/2+W/2-X); m=(d<0).astype(np.float32)[:,:,None]; k=((np.abs(d)-330)/420).clip(0,1); k=(k*k*(3-2*k))[:,:,None]; im=(A*(1-m)+Bm*m)*k+np.float32([9,9,10])*(1-k)
        elif tr=='lens':
            lx,ly,hw,hh=LENS8; cx,cy=c.pt((lx-40)*1.288,(ly-40)*1.288); hw,hh=hw*1.288*c.S,hh*1.288*c.S; z=math.exp(soft(q)**1.25*math.log(1550/hw)); e=soft(q*1.15); ox,oy=lerp(cx,W/2,e),lerp(cy,H/2,e); A=cv2.warpAffine(A,np.float32([[z,0,ox-z*cx],[0,z,oy-z*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); a,h=hw*z,hh*z
            r=np.abs((_x*W/2+W/2-ox)/a)**3+np.abs((_y*H/2+H/2-oy)/h)**3; m=((1-r)*min(20,a/12)).clip(0,1)[:,:,None]*sm(.08,.42,q); s=min(1,max(a/(W/2),h/(H/2))*1.06); s=lerp(s,1,ease((q-.7)/.3)); Bm=cv2.warpAffine(Bm,np.float32([[s,0,ox-s*W/2],[0,s,oy-s*H/2]]),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101); im=A*(1-m)+Bm*m
        elif tr=='dark': im=A*(1-sm(0,.55,q))+Bm*sm(.5,1,q)
        elif tr=='soul': m1,m2=sm(0,.62,q),sm(.38,1,q); bg=LA[0]*(1-m1)+LB[0]*m1; bg=bg*(1-LA[2]*(1-m2))+LA[1]*LA[2]*(1-m2); im=bg*(1-LB[2]*m2)+LB[1]*LB[2]*m2+(LB[3] if not np.isscalar(LB[3]) else 0)*m1
        elif tr=='pan':                                 # الكاميرا تنزلق جانبيا: كل طبقة بسرعتها
            mvx=lambda v,d,b:cv2.warpAffine(v,np.float32([[1,0,d],[0,1,0]]),(W,H),borderMode=b).reshape(v.shape); C,R=cv2.BORDER_CONSTANT,cv2.BORDER_REFLECT_101
            ea,eb=soft(q/.78),soft((q-.22)/.78); X=lerp(-560,W+560,e); m=((X-(_x*W/2+W/2))/1000+.5).clip(0,1); m=(m*m*(3-2*m)).astype(np.float32)[:,:,None]
            da,db=1350*ea,-1450*(1-eb); aA,aB=mvx(LA[2],da,C),mvx(LB[2],db,C); bg=mvx(LA[0],320*e,R)*(1-m)+mvx(LB[0],-320*(1-e),R)*m
            im=bg*(1-aA)+mvx(LA[1],da,R)*aA; im=im*(1-aB)+mvx(LB[1],db,R)*aB; im=im+(LA[3]*(1-e) if not np.isscalar(LA[3]) else 0)
        elif tr=='ink': m=((q*1.5-INK[:H,:W].reshape(H,W))/.5).clip(0,1)[:,:,None]; m=m*m*(3-2*m); im=A*(1-m)+Bm*m
        elif tr=='stay': bg=LA[0]*(1-sm(0,.42,q))+LB[0]*sm(.3,.8,q); k=1-sm(.45,.95,q); a=LA[2]*k; im=bg*(1-a)+LA[1]*a*(.35+.65*k)+LA[3]*(1-q)
    n30=int(t*30); q=cv2.resize(im.astype(np.float32),(W//8,H//8),interpolation=cv2.INTER_AREA); q=np.maximum(q-165,0)*1.2; q=cv2.GaussianBlur(q,(0,0),8)*np.float32([.85,.95,1.06]); im=im+cv2.resize(q,(W,H))*.32
    im=im*(.45+.55*VIG)*ex+GR[n30%6]*2.0*(1 if n30%2 else -1); im=im*min(ease(t/1.2),ease((END-.2-t)/2.6)); im[:BAR]=0; im[H-BAR:]=0
    return im.clip(0,255).astype(np.uint8)
TL=None

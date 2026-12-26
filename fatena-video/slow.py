"""النسخة البطيئة: كل صورة فصل واحد، كل مؤثر مرة واحدة، كاميرا بطيئة بلحظة قوة واحدة تذهب ولا ترجع. خط ثمانية: كل حرف يظهر لحظة نطقه (التوقيت من prep/align_vocal.py)."""
from engine import *
from engine import _x,_y,_u,_v
import json
import uharfbuzz as hb
J=json.load(open(f'{WORK}/beats_slow.json')); B=J['beats']; END=J['end']; NF=int(END*FPS); BAR=104
IV=np.float32([214,232,243])                       # عاجي دافئ
TH=lambda fam,w:f'{FONTS}/thm/thmanyah{fam}-{w}.otf'
sm=lambda a,b,x:ease((x-a)/(b-a))
soft=lambda x:.5-.5*math.cos(math.pi*min(1,max(0,x)))

# ---------------- نص يتمدد: "_" موضع الكشيدة، sw: نهاية ممدودة ----------------
@functools.lru_cache(None)
def _face(p): return hb.Face(hb.Blob.from_file_path(p))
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
        # حواف كل حرف في الصورة الاساس (من تشكيل الخط نفسه) كي يتبع الظهور صوت المغني حرفا حرفا
        t='';own=[];i=0
        for c in txt:
            if c=='_': t+='ـ'*kn; own+=[None]*kn
            else: own.append(i if c!=' ' else None); i+=c!=' '; t+=c
        fe=['swsh'] if sw else None; L=f.getbbox(t,direction='rtl',language='ar',features=fe,anchor='ls'); fc=_face(TH(fam,w)); hf=hb.Font(fc); bf=hb.Buffer(); bf.add_str(t); bf.guess_segment_properties(); hb.shape(hf,bf,{'swsh':True} if sw else {}); x=pad-L[0]; k=size/fc.upem; ed={}
        for g,ps in zip(bf.glyph_infos,bf.glyph_positions):
            if ps.x_advance and own[g.cluster] is not None: ed[own[g.cluster]]=(x+ps.x_advance*k,x)
            x+=ps.x_advance*k
        s.n=i; s.edge=[]
        for j in range(i): s.edge.append(ed.get(j) or (s.edge[-1] if s.edge else (W0-pad,W0-pad)))
        kj=[len(txt[:q].replace('_','').replace(' ',''))-1 for q,c in enumerate(txt) if c=='_']; s.hold=kj[0] if kj else i-1
        s.base=base; s.W0=W0; s.H=H0; s.asc=asc; s.pad=pad; s.size=size
    def draw(s,fac,front=None):
        """fac: معامل التمديد لكل منطقة بترتيب ظهورها في النص"""
        f=[fac[i] for i in s.order]; xs=[0.];xo=[0.]
        for (a,b,_),k in zip(s.reg,f): xo.append(xo[-1]+a-xs[-1]); xs.append(a); xo.append(xo[-1]+(b-a)*k); xs.append(b)
        xo.append(xo[-1]+s.W0-xs[-1]); xs.append(s.W0); Wn=int(math.ceil(xo[-1])); q_=np.arange(s.W0+1,dtype=np.float64); den=np.ones(s.W0)     # كثافة تمديد ناعمة كي تبقى الكشيدة منحنى واحدا بلا كسرة
        for (a,b,t_),k in zip(s.reg,f):
            a,b=int(a),int(b); u_=(np.arange(b-a)+.5)/(b-a); w_=np.sin(np.pi*u_)**1.5; w_/=w_.mean(); den[a:b]=np.maximum(.12,1+(k-1)*w_) if k>1 else k; den[a:b]*=k*(b-a)/den[a:b].sum()
        cum=np.concatenate([[0],np.cumsum(den)]); xs,xo=q_,cum; Wn=int(math.ceil(cum[-1])); X=np.interp(np.arange(Wn)+.5,xo,xs).astype(np.float32)-.5
        m=np.broadcast_to(X[None],(s.H,Wn)).copy(); y=np.broadcast_to(np.arange(s.H,dtype=np.float32)[:,None],(s.H,Wn)).copy(); bs=s.base
        if front is not None:                              # ما على يمين الجبهة ظاهر
            sf=s.size*.34; vis=lambda c:np.clip((c-front)/sf+.5,0,1); k=vis(np.arange(s.W0,dtype=np.float32)); bs=bs*(k*k*(3-2*k))[None]
        o=cv2.remap(bs,m,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        for cx,x,yy,w,h,a in s.dots:
            if front is not None: a=a*float(vis(cx))
            if not a.any(): continue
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
    if n=='c6': return FACE[5][0]-20,C6Y,1.12
    return _fr(i,n)
import engine as EN
C6Y=744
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

# ---------------- الصوت: لحظة نطق كل حرف (ثوان). التكرار الثاني للازمة بعد 20.87 ث ----------------
VO={'الكلام':[31.08, 31.18, 31.32, 31.56, 31.66, 31.96],
    'العذب':[32.18, 32.28, 32.4, 32.64, 32.78],
    'الفاتنة':[7.38, 7.46, 7.56, 7.66, 7.82, 8.08, 8.16],
    'صباح':[11.74, 12.0, 12.1, 12.38],
    'الخير':[12.56, 12.64, 12.8, 12.92, 13.18],
    'ناظرتني':[15.42, 15.5, 15.66, 15.9, 16.12, 16.3, 16.38],
    'العيون':[18.14, 18.18, 18.3, 18.48, 18.58, 19.0],
    'الدنيا':[25.22, 25.28, 25.38, 25.62, 25.74, 25.94],
    'فز':[36.3, 36.52, 36.52],
    'قلبي':[36.78, 37.02, 37.18, 37.28],
    'كل الوجود':[42.4, 42.64, 42.86, 42.92, 43.06, 43.3, 43.42, 43.8],
    'أغلى':[47.28, 47.42, 47.6, 47.72],
    'البشر':[48.02, 48.1, 48.26, 48.48, 48.86],
    'محبتها':[52.16, 52.4, 52.82, 53.0, 53.08, 53.14],
    'شهود':[53.44, 53.76, 53.86, 54.24],
    'ملامح':[44.38, 44.58, 44.68, 45.0, 45.12],
    'فرحتي':[45.22, 45.52, 45.62, 45.88, 46.0],
    'دنيتي':[55.7, 55.9, 56.0, 56.3, 56.44],
    'كل':[58.04, 58.3],
    'النظر':[58.48, 58.54, 58.68, 58.94, 59.46]}
for _k in ('ملامح','فرحتي','دنيتي','كل','النظر'): VO[_k]=[x+20.87 for x in VO[_k]]
def kick(t,t0,d):
    """اندفاعة واحدة: بداية ناعمة وسريعة ثم استقرار طويل. لا ترجع ابدا"""
    p=(2.2*max(0,t-t0)/d)**2.4; return p/(1+p)
LEAD=.06                                            # العين تحتاج الحرف قبل الاذن بثلاثة اطارات تقريبا
def say(w,key,t,target,xr,y,out,hold=.9,s1=1.12,quad=None,sc=1):
    """الكلمة مع الصوت: الحروف تظهر حرفا حرفا، والكشيدة تنسحب اثناء مدّة الصوت"""
    T=VO[key]; tt=t+LEAD
    if tt<T[0]-.12 or t>out+.6: return None
    assert len(T)==w.n,(key,len(T),w.n)
    T=[max(a,T[0]+.012*i) for i,a in enumerate(T)]; ts=[T[0]-.10]+T[1:]+[T[-1]+.20]; es=[w.edge[0][0]+w.size*.2]+[e[0] for e in w.edge[1:]]+[-w.size*.25]; front=float(np.interp(tt,ts,es)); t0=T[w.hold]
    e=.86*kick(tt,t0-.03,hold)+.14*soft((tt-t0)/5); f=w.grow(target,e,s1=s1)
    a,wn=w.draw(f,front if front>-w.size*.2 else None); op=1-sm(out,out+.55,t)
    if quad is not None:
        cw=int(quad[1]); a=a[:,-cw:]; a=np.pad(a,((0,0),(cw-a.shape[1],0))); M=cv2.getPerspectiveTransform(np.float32([[0,w.asc-w.size*.95],[cw,w.asc-w.size*.95],[cw,w.asc+w.size*.42],[0,w.asc+w.size*.42]]),np.float32(quad[0])); o=cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_AREA)
    else: o=cv2.warpAffine(a,np.float32([[sc,0,xr-(wn-w.pad)*sc],[0,sc,y-w.asc*sc]]),(W,H),flags=cv2.INTER_LINEAR)
    return (o*op)[:,:,None]
def gl(key,t,b=.16): return b+.30*math.exp(-max(0,t-VO[key][0])*1.1)      # توهج يرافق النطق ثم يهدأ

# ---------------- الفصول: دالة (t مطلق، u منذ البداية، x تقدم 0..1) -> (خلفية مع النص، لون الشخص، قناعه، اضافة) ----------------
def c1(t,u,x):                                      # يمشي وحيداً والضوء يصل من البعيد. مع كلمة الفاتنة تنطلق الكاميرا معه
    p=photo(1); c=cam(1,'c1',(1,1.14,-210,210,0,0,-.03,-.14,110,-130),.60*x+.40*kick(t,7.45,1.9)); bg=render_bg(p,c,0); fg=render_fg(p,c,0)
    d=dmap(p,c); l=sm(.2,4.6,u); g=((l*1.5-d*.75)/.5).clip(0,1)[:,:,None]; bg=bg*(.03+.97*g)*.80; f=fg[0]*(.02+.98*sm(1.8,5.6,u))
    a=say(word('الفاتن_ة',300),'الفاتنة',t,1640,1850,640,99,1.1); bg=ink(bg,a,glow=gl('الفاتنة',t,.2)); return bg,f,fg[1],0
def c2(t,u,x):                                      # التركيز ينتقل من الطلاب اليه مع اول كلمة
    p=photo(7); c=cam(7,'c2',(1,1.12,-90,80,0,0,-.03,-.08,-22,22),.4*x+.6*kick(t,11.5,1.3)); r=sm(11.05,12.1,t); bg=defocus(render_bg(p,c,0),17*r); fg=render_fg(p,c,0); k=15*(1-r)
    if k>.6: q=defocus(np.dstack(fg),k); fg=(q[:,:,:3],q[:,:,3:])
    bg=bg*(1-.28*r); a=say(word('صب_اح',235),'صباح',t,800,985,455,99,.8); b=say(word('الخي_ر',235),'الخير',t,860,985,735,99,.8); bg=ink(ink(bg,a,sh=.5,glow=gl('صباح',t)),b,sh=.5,glow=gl('الخير',t)); return bg,fg[0],fg[1],0
def c3(t,u,x):                                      # ناظرتني: الكاميرا تندفع نحو عينيه
    p=photo(8); c=cam(8,'c3',C3,.3*x+.7*kick(t,15.45,1.3)); bg=defocus(render_bg(p,c,0),5)*.74; fg=render_fg(p,c,0)
    a=say(word('ناظرتني',235,'serifdisplay','Bold',True),'ناظرتني',t,0,1830,600,17.45,.8,1.0); b=say(word('العيون',285,'serifdisplay','Bold',True),'العيون',t,0,1830,600,21.6,1.0,1.75); bg=ink(ink(bg,a,sh=.55,glow=gl('ناظرتني',t)),b,sh=.55,glow=gl('العيون',t)); return bg,fg[0],fg[1],0
C3=(1,1.24,90,-90,0,0,-.03,-.14,0,-70)
def c4(t,u,x):                                      # هو ثابت والدنيا تجري خلفه، ومع الكلمة تلتف الكاميرا حوله
    p=photo(9); k_=kick(t,25.25,1.9); c=cam(9,'c4',(1,1.10,-190,210,20,-10,-.02,-.14,-30,30),.35*x+.65*k_); bg=render_bg(p,c,0); fg=render_fg(p,c,0); s=sm(23.2,24.6,t)
    y0=c.pt(0,(285-40)*1.288)[1]; y1=c.pt(0,(520-40)*1.288)[1]; Y=_y*H/2+H/2; m=(((Y-y0)/60).clip(0,1)*((y1-Y)/50).clip(0,1))[:,:,None]
    k=int(150*c.S)|1; o=u*46+190*k_; sh=lambda v,d:cv2.warpAffine(v,np.float32([[1,0,d],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT); g=cv2.blur(bg,(k,1)); mv=.5*sh(g,o-160)+.5*sh(cv2.blur(bg,(k//3|1,1)),160-o*.7); bg=bg*(1-m*s*.86)+mv*m*s*.86; bg=bg*.78
    a=say(word('الدن_يا',330),'الدنيا',t,1500,1715,600,99,1.1); bg=ink(bg,a,sh=.55,glow=gl('الدنيا',t)); return bg,fg[0],fg[1],0
def c5(t,u,x):                                      # عتمة، ثم مع "فز" يضرب الضوء ويندفع المشهد
    p=photo(3); h=kick(t,36.24,.42); c=cam(3,'c5',(1,1.20,90,-90,0,0,-.03,-.14,30,-10),.3*x+.7*kick(t,36.2,1.1)); bg=defocus(render_bg(p,c,0),7); fg=render_fg(p,c,0); l=(.56*sm(30.2,32.2,t)+.68*h)*(1-sm(37.85,38.28,t))
    P=c.pt(FACE[3][0],FACE[3][1]+170); g=np.exp(-(((_x*W/2+W/2-P[0])/(620+260*h))**2+((_y*H/2+H/2-P[1])/(560+200*h))**2))[:,:,None]; bg=bg*(.04+.42*g)*l; ry=rays(t*.4,.30,-.35); bg=bg+ry*np.float32([190,205,220])*(.55+.55*h)*l
    f=fg[0]*(.16+.9*g)*l; o=37.72
    for (w,k_,y,ta) in ((word('الك_لام',230),'الكلام',450,800),(word('الع_ذب',230),'العذب',720,800)): bg=ink(bg,say(w,k_,t,ta,1800,y,34.7,.8),glow=gl(k_,t))
    a=say(word('فزّ',270),'فز',t,0,1800,430,o,.3); b=say(word('قل_بي',310,'serifdisplay','Bold',True),'قلبي',t,960,1800,745,o,.6); bg=ink(ink(bg,a,glow=gl('فز',t)),b,glow=gl('قلبي',t)); return bg,f,fg[1],0
def c6(t,u,x):                                      # اللازمة: الكاميرا تنسحب بقوة وتنفتح الشاشة. ومع "كل الوجود" يفيض اللون
    global C6Y
    p=photo(5); k=.93*(1-math.exp(-max(0,t-38.3)*1.55))+.07*x; C6Y=lerp(FACE[5][1]+150,744,k); c=cam(5,'c6',(1.85,1.0,-90,90,0,0,-.30,-.02,0,0),k); d=dmap(p,c)+.05*(INK-.5); z=kick(t,42.36,1.25); s=1.12-1.35*z; m=((d-s)/.16).clip(0,1)[:,:,None]*MUTE; bg=render_bg(p,c,0)*(1-m)+render_bg(p,c,1)*m; bg=bg+np.exp(-((d-s)/.05)**2)[:,:,None]*np.float32([90,170,235])*.42*(z>.002)*(1-z); q=kick(t,42.3,.6)*MUTE; f0,f1=render_fg(p,c,0),render_fg(p,c,1); f=f0[0]*(1-q)+f1[0]*q
    w=word('كل الوج_ود',300); Q=lambda X,Y:c.pt((X-40)*1.288,(Y-40)*1.288); a=say(w,'كل الوجود',t,1900,0,0,99,1.1,quad=([Q(395,800),Q(1625,800),Q(1800,968),Q(205,968)],1900+2*w.pad))
    if a is not None: a=a*.9; tex=(bg.mean(2,keepdims=True)/150).clip(.35,1.35); bg=bg*(1-a)+(IV*1.02*tex).clip(0,255)*a
    return bg,f,f0[1],0
def c7(t,u,x):                                      # الشمس تنفجر خلفه مع "البشر"
    p=photo(2); c=cam(2,'c7',(1.0,1.13,150,-150,0,0,-.02,-.12,-30,40),.35*x+.4*kick(t,47.0,1.8)+.25*kick(t,53.5,1.8)); bg=mix(render_bg(p,c,0),render_bg(p,c,1),MUTE); fg=render_fg(p,c,1); sx=lerp(1500,420,x); sy=lerp(250,150,x); h=kick(t,48.2,.8); S_=sm(0,1.2,u)*(.52+.34*h)
    bg=bg*.80+sun(sx,sy,520+160*h,.42*S_)+sun(sx,sy,150+50*h,.55*S_,(190,225,255)); fr=sun(sx,sy,760+260*h,.15*S_); lit=(.86+.35*np.exp(-((_x*W/2+W/2-sx)/520)**2))[:,:,None]
    for (w,k,ta,y,o,hd) in ((word('أغلى',200),'أغلى',0,345,51.2,.5),(word('البش_ر',320),'البشر',1560,740,51.2,1.0),(word('محبتها',190),'محبتها',0,345,57.4,.5),(word('شه_ود',320),'شهود',1560,740,57.4,1.0)): bg=ink(bg,say(w,k,t,ta,1850,y,o,hd),lit=lit,sh=.75,glow=gl(k,t))
    return bg,fg[0],fg[1],fr
def c8(t,u,x):                                      # هو ثابت والجامعة تندفع نحوه من الخلف
    p=photo(4); c=cam(4,'c8',(1,1.08,-150,120,0,0,.12,-.66,26,-26),.45*x+.55*kick(t,65.2,1.7)); bg=defocus(mix(render_bg(p,c,0),render_bg(p,c,1),MUTE),3)*.78; fg=render_fg(p,c,1)
    a=say(word('ملام_ح',225),'ملامح',t,610,1860,560,69.0,.8); b=say(word('فرحت_ي',225,'serifdisplay','Bold',True),'فرحتي',t,630,715,560,69.0,.8,.8); bg=ink(ink(bg,a,sh=.55,glow=gl('ملامح',t)),b,sh=.55,glow=gl('فرحتي',t)); return bg,fg[0],fg[1],0
def c9(t,u,x):                                      # الابتسامة: اقتراب يبدأ مع "دنيتي"
    t_=min(t,TD); z=.46*math.sin(math.pi/2*min(1,max(0,(t_-69.6)/(TD-69.6))))+.54*kick(t,76.4,2.1); c=cam(6,'c9',(1,1.58,-130,110,0,24,-.02,-.24,18,-10),z); bg=defocus(mix(render_bg(p6(),c,0),render_bg(p6(),c,1),MUTE),9*z)*(.95-.14*z); fg=render_fg(p6(),c,1)
    a=say(word('دنيت_ي',330,'serifdisplay','Bold',True),'دنيتي',t,1700,1840,600,78.15,1.0,1.0); b=say(word('كل',270),'كل',t,0,1760,620,80.75,.4); e=say(word('النظ_ر',270),'النظر',t,640,690,620,80.75,.8); bg=ink(ink(ink(bg,a,sh=.5,glow=gl('دنيتي',t)),b,sh=.55,glow=gl('كل',t)),e,sh=.55,glow=gl('النظر',t)); return bg,fg[0],fg[1],dust(t*.45,110)*.5*sm(71,75,t)*(1-sm(81,83,t))
p6=lambda:photo(6)
# الخاتمة: يتحول الى غبار من ضوء، والغبار يكتب الاسم
TD=81.3; ND=150000
@functools.lru_cache(None)
def dustset():
    r=np.random.default_rng(7); _,f,a,_a=c9(TD,0,1.); al=a[:,:,0]; w=.80*(1-(_x*.5+.5))+.20*cv2.GaussianBlur(INK[:H,:W],(0,0),7); w=np.broadcast_to(w,(H,W)); lo,hi=np.percentile(w[al>.5],[.3,99.7]); w=((w-lo)/(hi-lo)).clip(0,1); lum=f.mean(2)
    pr=(al*(.25+lum/160)).ravel(); i=r.choice(H*W,ND,p=pr/pr.sum()); y,x=np.divmod(i,W); wd=word('الفاتن_ة',300); m,wn=wd.draw(wd.grow(1500,1)); ty,tx=np.nonzero(m>.6); k=r.integers(0,len(tx),ND); X=W/2+(wn-2*wd.pad)/2-(wn-wd.pad)+tx[k]; Y=600-wd.asc+ty[k]
    tr=w.ravel()[i]; o=np.argsort(tr+r.normal(0,.05,ND)); q=np.argsort(-X+r.normal(0,60,ND)); tg=np.zeros((ND,2),np.float32); tg[o]=np.stack([X,Y],1)[q]
    return w.astype(np.float32),np.stack([x,y],1).astype(np.float32),tg,tr.astype(np.float32),f.reshape(-1,3)[i],r.random((ND,4),np.float32)
def splat2(pos,col):
    x0=np.floor(pos).astype(int); fr=pos-x0; o=np.zeros((H*W,3),np.float32)
    for dx in (0,1):
        for dy in (0,1):
            X,Y=x0[:,0]+dx,x0[:,1]+dy; ok=(X>=0)&(X<W)&(Y>=0)&(Y<H); wt=(fr[:,0] if dx else 1-fr[:,0])*(fr[:,1] if dy else 1-fr[:,1]); id_=(Y*W+X)[ok]
            for c in range(3): o[:,c]+=np.bincount(id_,(col[:,c]*wt)[ok],H*W)
    return o.reshape(H,W,3)
def finale(t):
    w,p0,tg,tr,col,R=dustset(); bg,f,a,add=c9(t,0,1.); dk=1-sm(TD+.2,TD+2.6,t); im=bg*dk+np.float32([13,12,11])*(1-dk); v=(t-TD)/2.3*1.12-.06
    k=((w-v)/.17+.5).clip(0,1); k=(k*k*(3-2*k))[:,:,None]; im=im*(1-a*k)+f*a*k+np.exp(-((w-v)/.05)**2)[:,:,None]*a*IV*.20+add
    ag=t-(TD+2.3*(tr+.06)/1.12); on=ag>0; D=1.9+1.0*R[:,0]; q=(ag/D).clip(0,1); s=(q*q*q*(q*(6*q-15)+10))[:,None]; arc=np.sin(np.pi*q)
    fl=np.stack([arc*(260*(R[:,1]-.35)+90*np.sin(p0[:,1]*.012+t*1.3)),arc*(-190*R[:,2]-60*np.sin(p0[:,0]*.010+t*1.1))],1); pos=p0*(1-s)+tg*s+fl; c=(col*(1-s)+IV*.75*s)*(.50+.55*arc[:,None])*(1-sm(86.4,87.6,t))
    if on.any(): g=splat2(pos[on],c[on]); im=im+g+cv2.GaussianBlur(g,(0,0),2.2)*.8
    wd=word('الفاتن_ة',300); m,wn=wd.draw(wd.grow(1500,1)); al=lay(wd,wd.grow(1500,1),W/2+(wn-2*wd.pad)/2,600); fx=lerp(1900,-150,((t-84.1)/2.5)); vs=((_x*W/2+W/2-fx)/320+.5).clip(0,1); al=al*(vs*vs*(3-2*vs))[:,:,None] if t<87 else al; im=ink(im,al if t>84 else None,glow=.35)
    if t>87:
        for (s_,z,fw,y,d,op) in (('غناء ماجد المهندس',50,'Regular',770,87.2,.9),('ألحان أحمد الهرمي',38,'Light',838,87.7,.7)): s=word(s_,z,'sans',fw); _,wn=s.draw([]); im=ink(im,lay(s,[],W/2+(wn-2*s.pad)/2,y,1,sm(d,d+1.3,t),op),sh=0)
    return im
# ---------------- التسلسل: (دالة، مركز الانتقال اليها، نوعه، مدته) ----------------
CH=[(c1,0,None,0),(c2,11.05,'light',1.2),(c3,14.9,'column',1.15),(c4,22.75,'lens',1.7),(c5,30.3,'dark',1.4),(c6,38.3,'dawn',0),(c7,46.7,'soul',1.3),(c8,60.0,'pan',2.1),(c9,70.7,'ink',2.0)]
T0=[float(c[1]) for c in CH]; T1=T0[1:]+[END]
def layers(j,t):
    D=CH[j][3]; a=T0[j]-D/2; D2=CH[j+1][3] if j+1<len(CH) else 0; b=T1[j]+D2/2 if j+1<len(CH) else TD; return CH[j][0](t,t-a,min(1.,max(0.,(t-a)/(b-a))))
def comp(L,wr=True):
    bg,f,a,add=L; im=bg*(1-a)+f*a
    if wr and a.any(): im=im+wrap(bg,a)
    return im+add
LENS8=(985,263,19,14)
def whole(LA,LB,m,q):
    """المكان وحده يذوب بالقناع، اما الشخص فيخرج ويدخل كاملا كي لا تتشوه ملامحه"""
    bg=LA[0]*(1-m)+LB[0]*m; a=LA[2]*(1-sm(.02,.50,q)); im=bg*(1-a)+LA[1]*a; b=LB[2]*sm(.40,.92,q); im=im*(1-b)+LB[1]*b+wrap(bg,LB[2])*sm(.40,.92,q)
    return im+(LA[3] if not np.isscalar(LA[3]) else 0)*(1-q)+(LB[3] if not np.isscalar(LB[3]) else 0)*q
def shot(t):
    if t>=TD: return finale(t),1.
    j=max(k for k in range(len(CH)) if t>=T0[k]); tr=None
    for k in range(1,len(CH)):
        D=CH[k][3]
        if D and abs(t-T0[k])<D/2: tr=CH[k][2]; q=(t-T0[k])/D+.5; j=k; break
    ex=1.
    if tr is None:
        im=comp(layers(j,t))
        # شروق ناعم يبلغ ذروته مع الضربة
        if CH[j][2]=='dawn': u=t-T0[j]; ex=(1+.55*math.exp(-u*1.7))*soft(u/.30)**1.4; im=im+(np.float32([225,238,250])-im).clip(0)*.35*math.exp(-u*2.0)
    else:
        LA=layers(j-1,t); cA=dict(MV)['_'];
        if tr=='lens': xx=min(1.,max(0.,(t-(T0[j-1]-CH[j-1][3]/2))/(T1[j-1]+CH[j][3]/2-(T0[j-1]-CH[j-1][3]/2)))); c=cam(8,'c3',C3,.3*xx+.7*kick(t,15.45,1.3))
        A=comp(LA); LB=layers(j,t); Bm=comp(LB); e=soft(q)
        if tr=='light': l=cv2.GaussianBlur(cv2.resize(LB[0].mean(2),(240,135),interpolation=cv2.INTER_AREA),(0,0),3)/255; m=((q*1.9-(1-cv2.resize(l,(W,H)).clip(0,1)))/.9).clip(0,1)[:,:,None]; m=m*m*(3-2*m); im=whole(LA,LB,m,q)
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
        elif tr=='ink': m=((q*1.5-INK[:H,:W].reshape(H,W))/.5).clip(0,1)[:,:,None]; m=m*m*(3-2*m); im=whole(LA,LB,m,q)
    return im,ex
# لحظات السرعة: نجمع 4 عينات داخل فتحة الغالق (180 درجة) لضبابية حركة حقيقية
FAST=[(7.4,8.9),(11.5,12.5),(15.45,16.6),(22.3,23.5),(25.25,26.8),(36.2,37.1),(38.3,40.2),(47.0,48.6),(59.0,61.0),(65.2,66.7),(76.4,78.0)]
def frame(_TL,n):
    t=n/FPS; k=4 if any(a<=t<b for a,b in FAST) else 1; im=0; ex=0
    for i in range(k): a,e=shot(t+i/k*.5/FPS); im=im+a/k; ex+=e/k
    n30=int(t*30); q=cv2.resize(im.astype(np.float32),(W//8,H//8),interpolation=cv2.INTER_AREA); q=np.maximum(q-165,0)*1.2; q=cv2.GaussianBlur(q,(0,0),8)*np.float32([.85,.95,1.06]); im=im+cv2.resize(q,(W,H))*.32
    im=im*(.45+.55*VIG)*ex+GR[n30%6]*2.0*(1 if n30%2 else -1); im=im*min(ease(t/1.2),ease((END-.2-t)/2.6)); b=int(round(BAR*(1-kick(t,38.34,.62)*(1-soft((t-81.6)/3)))))      # الشاشة تنفتح مع اللازمة وتنغلق في الخاتمة
    if b: im[:b]=0; im[H-b:]=0
    return im.clip(0,255).astype(np.uint8)
TL=None

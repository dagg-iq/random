"""python3 render.py <كاش المقاطع> <مجلد الإخراج> [إطارات للمعاينة: 1.2,5,...]"""
import sys,os,subprocess,numpy as np,cv2,functools,multiprocessing as mp
from cues import *; from fx import *; import fx
CL=sys.argv[1] if len(sys.argv)>1 else ''
@functools.lru_cache(None)
def arr(n): return np.load(f'{CL}/{n}.npy',mmap_mode='r')
def C(n,t,rate=1.,start=0.):
    a=arr(n);k=int(np.clip((start+t*rate)*29.97,0,len(a)-1));return a[k].astype(np.float32)/255
AR=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
B=np.array(BEATS)
def since(t): b=B[B<=t+1e-6];return t-b[-1] if len(b) else 9
def count(t): return int((B<=t+1e-6).sum())
def pulse(t,k=9): return float(np.exp(-since(t)*k))
def shadow_mask(a,lo=.10,hi=.34):
    """1 حيث الوجه مضيء: النص يختفي خلفه ويظهر من الظل"""
    l=cv2.GaussianBlur(lum(a),(0,0),5);return ease((l-lo)/(hi-lo))
def pop(t,t0,d=.16,a=1.14): return a+(1-a)*float(out((t-t0)/d))
def tx(a,t,t0,txt,font,size,x,y,col=WHITE,t1=99,i=0,**k):
    if t<t0 or t>=t1: return a
    p=k.pop('pop',1.12);s=k.pop('s',1.)*pop(t,t0,a=p);bl=max(0,(1-(t-t0)/.1))*5
    return text(a,txt,font,size,x,y,col,s=s,blur=bl,i=i,**k)
def flash(a,t,t0,n=2,c=1.4): return neg(a,c) if 0<=(t-t0)*FPS<n else a
def lines(a,rows,t,x,y0,i): return a

def s_open(t,i):                                             # 0–2 صمّام القلب = عين
    if t<1.0:
        a=solid((.012,.01,.012));return tx(a,t,.30,'اسمع','Gulzar',120,.5,.47,WHITE,i=i,al=float(ease((t-.3)/.25)))
    u=t-1;a=cover(C('valve',u,.6,.22),1.22+.16*u,.47,.47)
    a=redd(a,1.5,.9);a=crt(rgbsplit(a,0,.006+.02*pulse(t)),.17,1.0)
    if u*FPS<2: a=neg(a)
    return tx(a,t,1.42,'هذا قلبك','Rakkas',170,.5,.86,WHITE,i=i,shadow=.7)
def s_age(t,i):                                              # 2–4 رضيع، شاب، شيخ
    if t<2.9: a=cover(C('baby',t-2),1.10+.09*(t-2),.62,.42);a=bw(a,1.45,1.1);a=flash(a,t,2.0,2);w,t0=('رضيع',2.05)
    elif t<3.45: a=cover(C('young',t-2.9),1.35+.09*(t-2.9),.66,.30);a=bw(a,1.45,1.05);w,t0=('شاب',2.93)
    else: a=cover(C('old',t-3.45),1.5+.12*(t-3.45),.64,.42);a=bw(a,1.5,1.15);w,t0=('شيخ',3.48)
    x={'رضيع':.24,'شاب':.84,'شيخ':.85}[w];y={'رضيع':.70,'شاب':.50,'شيخ':.50}[w]
    return tx(rgbsplit(a,5*pulse(t)),t,t0,w,'ArefRuqaa-Bold',230,x,y,YEL if w=='رضيع' else RED,i=i,mode='n')
@functools.lru_cache(1)
def _spk():
    q=cv2.imread(f'{HERE}/assets/voice/speaker.png',-1).astype(np.float32)/255;return q[...,2::-1].copy(),q[...,3].copy()
def spk(z,cx,cy,x,y):
    im,m=_spk();M=np.float32([[z,0,x*W-cx*z],[0,z,y*H-cy*z]]);k=dict(flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    return np.clip(cv2.warpAffine(im,M,(W,H),**k),0,1),np.clip(cv2.warpAffine(m,M,(W,H),**k),0,1)
def speaker(t,i):                                            # المتحدث الحقيقي مقصوصاً على ورق
    u=t-4;k=float(out(u/.35));im,m=spk(1.50+.07*u,330,696,.250-.05*(1-k),1.0);g=bw(im,1.35,1.25)
    a=paper()*np.array([.86,.80,.70],np.float32);d=np.sqrt((xx-W*.255)**2+(yy-H*.50)**2);r=H*(.40+.03*u);disc=np.clip(r-d,0,1)[...,None]
    dots=halftone(np.repeat((.35+.4*yy/H)[...,None],3,2).astype(np.float32),10,RED,CREAM,1.2);a=a*(1-disc)+dots*disc
    e=cv2.dilate(m,np.ones((13,13),np.uint8));sh=np.roll(cv2.GaussianBlur(e,(0,0),16),(16,20),(0,1))
    a=a*(1-.5*(sh*(1-e))[...,None]);a=a*(1-e[...,None])+np.array([.96,.94,.88],np.float32)*e[...,None];a=a*(1-m[...,None])+g*m[...,None]
    a=flash(a,t,4.0,2);a=tx(a,t,4.10,'لو رأينا','ArefRuqaa-Bold',230,.74,.44,INK,i=i,pop=1.2)
    return tx(a,t,4.2,'عبد الوهاب الطريري · بسط بودكاست','Amiri',44,.76,.83,INK,i=i,al=.85)
def speaker_eyes(t,i):                                       # «طيّب…» نظرة مباشرة
    u=t-10.75;im,m=spk(3.1+.35*u,415,330,.60,.50);a=bw(im,1.5,1.2)*m[...,None]
    if u*FPS<2: a=neg(a)
    return tx(rgbsplit(a,3,.003),t,10.88,'طيّب…','Rakkas',300,.18,.72,WHITE,i=i,shadow=.6)
def s_money(t,i):                                            # 4–10.75 الكلام الأول
    if t<5.0: return speaker(t,i)
    if t<5.95:
        u=t-4;a=cover(C('street',u,1.25),1.55-.20*float(out(u/1.9)),.46,.50,rot=-2+u);a=warm(a,1.35,1.0);a=flash(a,t,5.0,2)
        a=tx(a,t,5.0,'لو رأينا','ArefRuqaa-Bold',120,.70,.30,WHITE,i=i,shadow=.45)
        a=tx(a,t,5.09,'إنســـان','Rakkas',330,.56,.55,RED,i=i,shadow=.35);return a
    if t<7.72:
        u=t-5.95
        if t<6.98: a=cover(C('smoke',u,1.0),1.22+.05*u,.42,.42);a=bw(a,1.45,1.0);x,y=.78,.44
        else: a=cover(C('cash',t-6.98,1.4,1.55),1.15+.14*(t-6.98),.5,.45);a=warm(a,1.55,.9);a=flash(a,t,6.98,2)
        if t<6.98:
            a=tx(a,t,6.05,'يبدّد','Qahiri',330,.77,.36,RED,i=i);a=tx(a,t,6.61,'فائضَ','ArefRuqaa-Bold',130,.77,.62,WHITE,i=i)
        else: a=tx(a,t,7.05,'المــــال','Qahiri',470,.5,.60,YEL,i=i,shadow=.55,pop=1.3)
        return burn(a,float(np.clip((t-7.55)/.17,0,1))*(1 if i%3 else .35),1,i)
    if t<8.82:
        u=t-7.72;a=cover(C('think',u,.55),1.02+.07*u,.46,.42);a=bw(a,1.5,1.05);a=flash(a,t,7.72,1)
        a=burn(a,.8-(t-7.72)*8,1,1)
        a=tx(a,t,7.77,'قلنا','ArefRuqaa-Bold',150,.20,.26,WHITE,i=i,shadow=.6);a=tx(a,t,8.17,'هذا','ArefRuqaa-Bold',150,.10,.29,WHITE,i=i,shadow=.6);a=tx(a,t,8.45,'سفيــه','Rakkas',360,.30,.64,RED,i=i,pop=1.35,shadow=.35);return a
    if t<10.32:
        u=t-8.82;a=cover(C('legs',u,.95),1.18+.06*u,.48,.55);a=bw(a,1.6,1.05);a=flash(a,t,8.82,2)
        a=tx(a,t,8.85,'ينبغي','ArefRuqaa-Bold',130,.80,.22,WHITE,i=i,shadow=.5)
        a=tx(a,t,9.25,'أن يُحجر','ArefRuqaa-Bold',230,.74,.52,RED,i=i,shadow=.4);return tx(a,t,9.85,'عليه','ArefRuqaa-Bold',210,.50,.72,RED,i=i,shadow=.4)
    return solid((.006,.005,.006))
EYE=(.565,.335)
def s_eye(t,i):                                              # 10.75–12.95 عين داخلها ساعة
    if t<11.20: return speaker_eyes(t,i)
    u=t-10.75;z=1.75+1.35*float(ease((u-.45)/1.6));raw=cover(C('eye',u,.9,.5),z,EYE[0]+.01,EYE[1]+.03*max(0,1-u))
    a=bw(raw,1.6,.95);sh=shadow_mask(raw)
    if (t-11.20)*FPS<2: return neg(a)
    if t>=11.62:                                             # عالم داخل القزحية
        k=float(ease((t-11.62)/.9));r=k*H*.40;d=np.sqrt((xx-W*.5)**2+(yy-H*.5)**2)
        w=warm(cover(C('wheel',u,1.3),1.12,.48,.55),1.45,1.0);ang=np.arctan2(yy-H/2,xx-W/2)
        edge=r*(1+.035*np.sin(ang*23+3*u)+.03*np.sin(ang*41));m=np.clip((edge-d)/26,0,1)[...,None]
        ring=np.exp(-((d-edge)/16)**2)[...,None];a=a*(1-m)+w*m;a=np.clip(a*(1-.6*ring)+ring*np.array([.5,.24,.04],np.float32)*.8,0,1)
        a=rgbsplit(a,0,.004+.01*k);sh=sh*0
    y=.52
    a=tx(a,t,11.22,'عمـــرك','Rakkas',430,.42,y,RED,11.62,i=i,behind=sh*.72,pop=1.0)
    a=tx(a,t,11.62,'عمـــرك','Rakkas',250,.5,.20,RED,i=i,pop=1.35,shadow=.4)
    a=tx(a,t,11.62,'أثمــــن','Rakkas',400,.5,.50,YEL,i=i,shadow=.5,pop=1.25);return tx(a,t,11.98,'من مالك','ArefRuqaa-Bold',170,.5,.80,WHITE,i=i,shadow=.6)
# وابل الدوائر: (مقطع، بداية، مركز، تكبير حتى تتطابق الدوائر في مركز الشاشة)
R_=[('jewel',1,.565,.55,1.0),('wheel2',.3,.42,.55,1.15),('tower',.5,.44,.22,1.35),('hub',.4,.47,.68,1.0),('big',.35,.47,.50,1.0),('eye',2,EYE[0],EYE[1],3.4),
 ('desk',.3,.50,.47,1.1),('earth',.8,.52,.50,1.25),('macro',1,.55,.46,1.35),('valve',.9,.46,.47,1.7),('dial',2,.515,.80,1.2),('loupe',.5,.40,.20,1.9),('wheel',2,.48,.55,1.0),('gears',2,.67,.55,1.3)]
def centered(n,s,cx,cy,z,u,w=W,h=H):
    im=C(n,u,1.,s);ih,iw=im.shape[:2];sc=max(w/iw,h/ih)*z;M=np.float32([[sc,0,w/2-cx*iw*sc],[0,sc,h/2-cy*ih*sc]])
    return np.clip(cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),0,1)
LATER=[(12.98,'بعدين','Rakkas',380),(13.57,'باچر','ArefRuqaa-Bold',400),(14.10,'لما أفضى','ArefRuqaa-Bold',300),(14.56,'السنة الجاية','Gulzar',250),(14.96,'بعـــــدين','Rakkas',470)]
def s_mont(t,i):                                             # 12.95–15.5
    u=t-MONT[0];f=int(round(u*FPS));
    k=0;acc=0;durs=[6,6,5,5,5,4,4,4,4,3,3,3,3,3,2,2,2,2,2,2,2,2,2,2]
    while k<len(durs)-1 and acc+durs[k]<=f: acc+=durs[k];k+=1
    n,s,cx,cy,z=R_[k%len(R_)];paperish=k<9
    if paperish:                                             # مستطيل متنامٍ منقّط على ورق
        g=.30+.70*(k/9)**1.15+.01*(f-acc);w,h=int(W*g*.62)//2*2,int(H*g)//2*2;im=centered(n,s,cx,cy,z*1.0,u,w,h)
        im=halftone(im,8,c=1.7);a=paper().copy();x0,y0=(W-w)//2,(H-h)//2;a[y0:y0+h,x0:x0+w]=im
        col=RED
    else:
        im=centered(n,s,cx,cy,z,u);m=k%4;a=neg(im) if m==1 else redd(im,1.6) if m==3 else bw(im,1.6) if m==0 else warm(im,1.5)
        a=rgbsplit(a,6,.008);col=WHITE if m in(3,0,2) else RED
    w=[q for q in LATER if q[0]<=t][-1] if t>=LATER[0][0] else LATER[0]
    return tx(a,t,w[0],w[1],w[2],w[3],.5,.5,col,i=i,shadow=0 if paperish else .5,pop=1.18)
def s_death(t,i):                                            # 15.5–21.85
    if t<15.6: return solid((0,0,0))
    if t<16.66:
        u=t-15.6;a=cover(C('pale',u,.8),1.05+.10*u,.50,.45);a=teal(a,1.45,1.25)
        a=tx(a,t,15.72,'عندما','ArefRuqaa-Bold',140,.15,.34,INK,i=i);return tx(a,t,16.12,'يحضره','ArefRuqaa-Bold',220,.16,.56,RED,i=i)
    if t<18.0:
        u=t-16.66;raw=cover(C('tower',u,1.0),1.28-.22*float(out(u/1.3)),.52,.42);a=bw(raw,1.65,1.0)
        if u*FPS<3: a=neg(a)
        a=tx(a,t,16.68,'المــــوت','Qahiri',640,.5,.50,RED,i=i,pop=1.4,mode='mul' if False else 'n',al=.93);return a
    if t<18.52:
        a=cover(C('flame',t-18.0,.9),1.5,.42,.40);a=warm(a,1.5,1.);return tx(a,t,18.04,'يريد أن','ArefRuqaa-Bold',150,.72,.50,WHITE,i=i)
    if t<19.42:
        u=t-18.52;a=cover(C('palm',u,1),1.5+.9*float(ease(u/.8)),.54,.56);a=warm(a,1.5,.95);a=flash(a,t,18.52,1)
        return tx(a,t,18.60,'يشتــــري','Rakkas',360,.5,.30,YEL,i=i,shadow=.6)
    if t<20.82:                                              # يوم واحد زيادة: التقويم يقلب
        u=t-19.42;a=cover(C('cal',u,2.0),1.55+.1*u,.72,.52);a=duo(a,INK,CREAM,1.7,.9);a=crt(a,.12,1.0,.06,3)
        if any(0<=(t-q)*FPS<1.5 for q in(19.47,19.95,20.35)): a=neg(a)
        a=tx(a,t,19.47,'يـــومٌ','Rakkas',330,.27,.32,RED,i=i);a=tx(a,t,19.95,'واحد','Rakkas',330,.27,.58,RED,i=i);return tx(a,t,20.35,'زيادة','ArefRuqaa-Bold',160,.27,.80,INK,i=i)
    u=t-20.82;f=int(u*FPS);sel=[('hand12',.2,.50,.45,1.1),('face',0,.36,.45,1.6),('wheel',1,.48,.55,1.2),('face',.3,.36,.42,2.0),('dial',3,.51,.7,1.3),('face',.5,.36,.40,2.6),('jewel',2,.565,.55,1.3),('face',.7,.36,.36,3.4)]
    n,s,cx,cy,z=sel[min(len(sel)-1,f//5 if f<20 else 4+(f-20)//4)];a=centered(n,s,cx,cy,z*(1+.05*u),u)
    a=redd(a,1.6) if n!='face' else bw(a,1.6);a=rgbsplit(a,4+8*u,.004+.012*u)
    if f%9==0: a=neg(a)
    a=tx(a,t,20.87,'بكلّ','ArefRuqaa-Bold',170,.5,.22,WHITE,i=i,shadow=.6);a=tx(a,t,21.17,'ما يملك','Rakkas',330,.5,.74,YEL,i=i,shadow=.6)
    return a
def s_stop(t,i):                                             # 21.85–23.6 الخط المستقيم
    u=t-STOP;a=solid((.008,.006,.008));x=np.arange(W);y=np.zeros(W)
    for c,g in((.12,1),(.27,.8),(.38,.45)):
        d=(x/W-c)*60;y+=g*(-.16*np.exp(-((d+1.1)/.35)**2)-1.0*np.exp(-(d/.13)**2)+.38*np.exp(-((d-.32)/.14)**2)-.22*np.exp(-((d-1.6)/.5)**2))
    head=int(W*min(1,.12+u*.95));pts=np.stack([x[:head],H*.5+y[:head]*230],1).astype(np.int32);g=np.zeros((H,W),np.float32)
    if head>2: cv2.polylines(g,[pts],False,1.,4,cv2.LINE_AA)
    gl=cv2.GaussianBlur(cv2.resize(g,(W//4,H//4)),(0,0),5);gl=cv2.resize(gl,(W,H))
    al=1-float(ease((u-1.2)/.45));return np.clip(a+(g[...,None]*np.array([.95,.10,.16])+gl[...,None]*np.array([1.1,.05,.12]))*al,0,1).astype(np.float32)
def heart_im(t):
    p=min(1.05,since(t));c=1.12*p/.22 if p<.22 else 1.12+(p-.22)/.83*1.85
    a=arr('heartd');return a[min(len(a)-1,int((.05+c)*29.97))].astype(np.float32)/255
@functools.lru_cache(4)
def _hv(): d=((xx-W/2)/(H*.49))**2+((yy-H*.50)/(H*.52))**2;return np.clip((1.05-d)/.25,0,1).astype(np.float32)
def heart_plate(t,z=.86,x=.5,y=.5):
    """قلب بالحبر: قناع كثافة 0..1"""
    im=heart_im(t);z=z*(1+.05*pulse(t,6));ih,iw=im.shape[:2];sc=H/ih*z;M=np.float32([[sc,0,x*W-.51*iw*sc],[0,sc,y*H-.47*ih*sc]])
    l=lum(cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE));hv=np.roll(_hv(),int((x-.5)*W),1)
    return l,hv
def page(t,i):                                               # دقّات قلب المرء قائلة له
    a=paper().copy();x=.29;l,hv=heart_plate(t,.92,x,.52)
    ht=halftone(np.repeat((.16+.95*np.clip(l,0,1))[...,None],3,2),8,INK,CREAM,1.5)
    body=np.clip((l-.42)/.2,0,1)*hv;rd=halftone(np.repeat((1-l*.75)[...,None],3,2),8,RED,CREAM,1.2)
    a=a*(1-hv[...,None])+a*(ht/CREAM)*hv[...,None];a=a*(1-body[...,None])+paper()*(rd/CREAM)*body[...,None]
    a=np.clip(a,0,1)
    if t-V1<.07: a=solid((.97,.96,.93))
    elif 0<=since(t)*FPS<2.2: a=neg(a,1.3)
    q=lambda *z,**k:tx(a,t,*z,i=i,**k)
    a=q(V1+.22,'دقّـــاتُ','Rakkas',330,.71,.30,RED,pop=1.25);a=q(V1+.96,'قلبِ المرءِ','ArefRuqaa-Bold',200,.70,.57,INK);return q(V1+2.2,'قائلةٌ لهُ','Gulzar',190,.70,.80,INK)
def cam(a,k,rot=0.,cx=.5,cy=.5):
    M=cv2.getRotationMatrix2D((cx*W,cy*H),rot,k);return np.clip(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),0,1)
def s_v1(t,i):
    u=t-V1;a=cam(page(t,i),1.02+.10*float(ease(u/4.4))+.012*pulse(t,8),-1.2+2.0*u/4.4,.42,.50)
    s=U*.9+V*.45-(-1.9+u*.95);w=1-.34*np.clip(1-np.abs(((s*2.2)%1.1)-.55)*9,0,1)*(np.abs(s)<.85)      # ظل شبّاك يعبر
    w=cv2.resize(cv2.GaussianBlur(cv2.resize(w.astype(np.float32),(W//4,H//4)),(0,0),5),(W,H));return a*w[...,None]
def s_v2(t,i):                                               # القلب ثابت وتتبدّل عوالمه
    u=t-V2;l,hv=heart_plate(t,.92,.5,.5);W_=[('sky',0,'n'),('walk',.2,'w'),('gears',1,'w'),('sky',.5,'n'),('tower',.3,'t'),('street',2,'w')]
    k=int(u/.69)%6 if u<2.07 else 0
    if u<2.07: n,s,m=W_[k];v=u-k*.69;bg=cover(C(n,v,1,s),1.08+.1*v,.5,.5);bg={'n':neg,'w':lambda q:warm(q,1.35),'t':lambda q:teal(q,1.35)}[m](bg);m0=m
    else: bg=cover(C('sky',u-2.07,.8,.35),1.1+.05*(u-2.07),.5,.5);bg=teal(bg,1.4,1.0);m0='t'
    wall=np.clip((l-.42)/.18,0,1)*hv;cav=np.clip((.30-l)/.12,0,1)*hv
    pr=halftone(np.repeat((.25+.6*(1-l))[...,None],3,2),7,RED*.55,RED,1.3)
    a=bg*(1-.45*(hv*(1-wall))[...,None]);a=a*(1-wall[...,None])+pr*wall[...,None]
    if 0<=(u%.69)*FPS<1 and u<2.07: a=np.clip(a*.35+.6,0,1)
    if u<.13: a=burn(a,1-u*6,-1,2)
    c=WHITE if m0!='n' else INK
    a=tx(a,t,V2+.28,'إنّ الحيــاةَ','ArefRuqaa-Bold',200,.5,.16,c,V2+2.07,i=i,shadow=.4 if m0!='n' else 0)
    a=tx(a,t,V2+1.25,'دقائـــقٌ','Rakkas',360,.5,.40,YEL,i=i,shadow=.6,pop=1.25);return tx(a,t,V2+2.07,'وثـــواني','Rakkas',360,.5,.70,WHITE,i=i,shadow=.6,pop=1.25)
def framed(im,x,y,h,rot,t):
    """صورة قديمة على ورق"""
    w=int(h*1.22);im=cv2.resize(im,(w,h));b=int(h*.055);p=np.ones((h+2*b,w+2*b,3),np.float32)*np.array([.95,.92,.84],np.float32);p[b:b+h,b:b+w]=im
    M=cv2.getRotationMatrix2D((p.shape[1]/2,p.shape[0]/2),rot,1);M[0,2]+=x*W-p.shape[1]/2;M[1,2]+=y*H-p.shape[0]/2
    r=cv2.warpAffine(p,M,(W,H));m=cv2.warpAffine(np.ones(p.shape[:2],np.float32),M,(W,H));return r,m
def s_v3(t,i):                                               # فارفع لنفسك بعد موتك ذكرها
    u=t-V3;a=paper()*np.array([.80,.74,.66],np.float32)
    CAP=dict(young=1.5,smoke=.95,palm=1.2,think=.60,photo=1.5,girl=1.9);SH=[(.0,'young',.2,.20,.34,430,-7),(.35,'smoke',.1,.80,.30,410,6),(.75,'palm',.2,.17,.74,380,5),(1.15,'think',.1,.82,.76,400,-6),(1.55,'photo',.3,.5,.80,360,3),(1.95,'girl',.1,.5,.38,600,-1.5)]
    zoom=1+.05*u
    for t0,n,s,x,y,h,r in SH:
        if u<t0: continue
        d=float(out((u-t0)/.22));im=C(n,min((u-t0)*.8+s,CAP[n]));im=tri(im,(.07,.05,.04),(.52,.38,.25),(.97,.90,.76),1.25)
        q,m=framed(im,.5+(x-.5)*zoom,.5+(y-.5)*zoom+(1-d)*.06,int(h*zoom*(1.25-.25*d)),r+(1-d)*5,t);sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),7),(W,H));sh=np.roll(sh,(14,-10),(0,1))
        a=a*(1-.55*(sh*(1-m))[...,None]);a=a*(1-m[...,None])+q*m[...,None]
    a=flash(a,t,V3,2)
    a=tx(a,t,V3+.28,'فارفعْ لنفسِكَ','ArefRuqaa-Bold',165,.5,.52,INK,V3+1.65,i=i)
    a=tx(a,t,V3+1.65,'بعدَ موتِكَ','ArefRuqaa-Bold',210,.5,.86,WHITE,V3+2.74,i=i,shadow=.85)
    return tx(a,t,V3+2.74,'ذكـــرَها','Rakkas',330,.5,.80,RED,i=i,pop=1.2)
def s_v4(t,i):                                               # فالذكر للإنسان عمر ثاني
    u=t-V4
    if u<2.0:
        a=cover(C('babe',u,.9),1.62-.12*float(ease(u/2.1)),.26,.50);a=warm(a,1.3,.88);a=burn(a,.95-u*3.2,1,3)
        a=tx(a,t,V4+.28,'فالذكرُ','Rakkas',300,.74,.27,WHITE,i=i,shadow=.5);return tx(a,t,V4+.92,'للإنسانِ','ArefRuqaa-Bold',180,.74,.52,WHITE,i=i,shadow=.5)
    v=u-2.0;a=cover(C('ray',v*.0+min(v,.25),.6),1.05,.5,.5) if v<0 else cover(C('sky',v,.55,.35),1.45-.16*float(ease(v/2.1)),.5,.55)
    a=tri(a,(.02,.09,.11),(.18,.47,.52),(1,.93,.78),1.45,.85);a=np.clip(a+.25*np.exp(-v*6),0,1)
    a=tx(a,t,V4+2.0,'عمـــرٌ','Rakkas',420,.5,.36,YEL,i=i,shadow=.45,pop=1.15);a=tx(a,t,V4+2.5,'ثــــاني','Rakkas',420,.5,.70,WHITE,i=i,shadow=.45,pop=1.15)
    return a*(1-float(ease((v-2.0)/.3)))
CNT=(.066,.15)
def dot(a,x,y,r,al):
    d=np.sqrt((xx-x*W)**2+(yy-y*H)**2);m=np.clip(r-d+.5,0,1)*al;g=np.exp(-(d/(r*2.6))**2)*al*.35;return np.clip(a*(1-m[...,None])+RED*m[...,None]+(g*(1-m))[...,None]*RED,0,1)
def counter(a,t,i):
    """العدّاد: من أول دقّة وحتى النهاية"""
    if t<1.0: return a
    n=str(count(t)).translate(AR);p=pulse(t,7);k=float(ease((t-END-.25)/1.1))
    if t<END:
        l=lum(a[int(H*.11):int(H*.19):4,int(W*.04):int(W*.12):4]).mean();c=INK if l>.55 else WHITE
        if STOP<=t<RES: c=RED
        a=dot(a,CNT[0]-.022,CNT[1],9+7*p,.55+.45*p);return text(a,n,'ReemKufi',58,CNT[0]+.018,CNT[1],c,al=.92,i=i)
    x=CNT[0]+(.5-CNT[0])*k;y=CNT[1]+(.40-CNT[1])*k;s=(58+(400-58)*k)/400
    a=dot(a,CNT[0]-.022+(.5-CNT[0]+.022)*k,CNT[1]+(.155-CNT[1])*k,9+7*p+6*k,.55+.45*p)
    f=1-float(ease((t-45.35)/.5));return text(a,n,'ReemKufi',400,x+.018*(1-k),y,WHITE,al=f,s=s*(1+.035*p*k),i=i)
def s_end(t,i):
    a=solid((.008,.006,.008));f=1-float(ease((t-45.35)/.5))
    if t>=42.1: a=text(a,'دقّة من عمرك','ArefRuqaa-Bold',130,.5,.70,YEL,al=float(ease((t-42.1)/.35))*f,i=i)
    if t>=43.62: a=text(a,'مرّت… وانت تتفرّج','Gulzar',92,.5,.86,WHITE,al=.9*float(ease((t-43.62)/.4))*f,i=i)
    return a
def frame(i):
    t=i/FPS+1e-4;g=.05;bars=0
    if t<2: a=s_open(t,i)
    elif t<4: a=s_age(t,i);bars=.09;g=.075
    elif t<10.75: a=s_money(t,i);bars=.09;g=.07
    elif t<MONT[0]: a=s_eye(t,i);g=.07
    elif t<MONT[1]: a=s_mont(t,i)
    elif t<STOP: a=s_death(t,i);g=.075
    elif t<V1: a=s_stop(t,i);g=.03
    elif t<V2: a=s_v1(t,i);g=.04
    elif t<V3: a=s_v2(t,i);g=.055
    elif t<V4: a=s_v3(t,i);g=.05
    elif t<END: a=s_v4(t,i);g=.06
    else: a=s_end(t,i);g=.035
    if (4<=t<10.3 or 10.75<=t<MONT[1] or 15.6<=t<STOP or V2<=t<END): a=dust(a.copy(),i)
    return counter(finish(a,i,g,not(V1<=t<V2),bars),t,i) if bars==0 else counter_bars(a,i,g,bars,t)
def counter_bars(a,i,g,bars,t): return counter(finish(a,i,g,True,bars),t,i)
def u8(a): return (np.clip(a,0,1)*255+.5).astype(np.uint8)
def work(q):
    a,b,p=q;pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-threads','1','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
    for i in range(a,b): pr.stdin.write(u8(frame(i)).tobytes())
    pr.stdin.close();pr.wait();return p
if __name__=='__main__':
    out_=sys.argv[2];os.makedirs(out_,exist_ok=True)
    if len(sys.argv)>3:
        ts=[float(x) for x in sys.argv[3].split(',')]
        with mp.Pool(4) as P: ims=P.map(frame,[int(t*FPS+.5) for t in ts])
        for t,im in zip(ts,ims): cv2.imwrite(f'{out_}/p_{t:06.2f}.jpg',u8(im)[...,::-1])
    else:
        N=int(DUR*FPS);st=[(a,min(N,a+60),f'{out_}/s{a:05d}.mp4') for a in range(0,N,60)]
        with mp.Pool(4) as P: ps=P.map(work,st,chunksize=1)
        open(f'{out_}/l.txt','w').write(''.join(f"file '{p}'\n" for p in ps))

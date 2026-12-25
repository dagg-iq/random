"""المشهد 4 (56–67): الشيخ أمام الفجر، «الآن» بوابة إلى الشارع، ثم آخر نبضة."""
from core import *
import eye,desert
def init(s):
    eye.init(s);global HB;p=f'{s}/hb.npy';HB=np.load(p) if os.path.exists(p) else np.zeros(2100)
@functools.lru_cache(1)
def spk(): q=cv2.imread(f'{HERE}/../assets/voice/speaker.png',-1).astype(f32)/255;return q[...,2::-1].copy(),q[...,3]
def man(t):
    g,m=spk();z=1.56+.075*(t-56);M=f32([[z,0,-26-60*(z-1.5)],[0,z,H-684*z]]);im=cl(cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_CUBIC));k=cl(cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC));l=im.mean(2)
    p=(grade(l*.80,.45)*.55+im*.45*f32([1,.86,.72]))*.88;e=cl(k-cv2.GaussianBlur(np.roll(k,7,0),(0,0),7))*k;return p+(e*1.1)[...,None]*f32([1,.62,.30]),k
def scene(t):
    k=dict(ab=1.4,flash=0,shake=0)
    if t<60.82:
        dim=ss(t,59.45,59.75)*(1-ss(t,60.0,60.06));a,_=desert.back(t);a=a*(.62-.12*ss(t,56,57))
        for s,t0,t1,sz,y in(('يتمناه',57.45,58.42,470,.40),('في',58.46,59.55,290,.22),('قبورهم',58.72,59.55,400,.56)):
            u=out(t,t0-.04,t0+.5);e=ss(t,t1,t1+.22)
            if u>0 and e<1: w=word(s,'a',sz);m=place(w,W*.69,H*y+110*(1-u)-120*e,min(1,W*.58/w.shape[1])*(1.2-.2*u),0,18*(1-u)+16*e);a=over(a,m,(BONE if sz==470 else RED*1.05),u*(1-e))
        p,m=man(t);q=ss(t,55.65,56.1);a=a*(1-(m*q)[...,None])+p*(m*q)[...,None]
        a=eye.tag(a,t,[('هذا',56.05),('الذي',56.82)],H*.42,210,57.35,cx=W*.70) if t<57.7 else a
        a=a*(1-.93*dim)
        if t>=59.98:
            u=out(t,59.98,60.3);e=ss(t,60.34,60.42);w=word('أنت','a',620);a=a*.16
            if e<1: mm=place(w,W/2,H*.47,1.5-.5*u,0,24*(1-u));a=over(a,mm,BONE,u*(1-e))
            if t>=60.36:                                    # النهار داخل كلمة «الآن» ثم ندخل منها
                u=out(t,60.36,60.62);z=np.exp(5*max(0,(t-60.52)/.30)**2.2);w=word('الآن','a',640);b=float((60*2)/1);sc=min(1,W*.93/w.shape[1])*(1.25-.25*u)*z;q=np.log(z)/5;ox,oy=361.,-94.
                m=place(w,W/2+(ox*sc/z)*(1-min(1,q*2.5))-ox*sc+ox*0,H*.48+oy*sc/z*(1-min(1,q*2.5))+H*.02*min(1,q*2.5)-oy*sc,sc);v=eye.street(t-60.3,1.2-.1*u);a=eye.fill(a,m,cl(v*1.25+f32([.16,.09,.04])),1.);ed=cl(m-cv2.erode(m,np.ones((9,9))));a=a+(ed*.6)[...,None]*AMB;qq=ss(t,60.76,60.82);a=a*(1-qq)+v*qq
            d=min(t-x for x in(59.98,60.36) if t>=x);k.update(ab=1.4+16*np.exp(-d*7),flash=.28*np.exp(-d*14),shake=14*np.exp(-d*9))
        return a,k
    if t<62.55:
        v=eye.street(t-60.3,1.1+.05*(t-60.8));a=v*1.02;R=np.exp(-(((GX/W-.62)**2)/.05+((GY/H-.05)**2)/.35));a=a+(R*.35)[...,None]*f32([1,.72,.40]);a=a*(.80+.20*GY[...,None]/H)
        for s,t0,y,sz in(('تستطيع',60.92,.34,420),('فعله',61.62,.70,470)):
            u=out(t,t0-.04,t0+.4);w=word(s,'a',sz);m=place(w,W/2,H*y,1.35-.35*u+.02*(t-t0),0,20*(1-u))
            if u>0: a=a*(1-.62*(cl(glow(m,50)*1.4)*u)[...,None]);a=over(a,m,BONE if y<.5 else AMB,u)
        d=min([t-x for x in(60.92,61.62) if t>=x] or [9]);k.update(ab=1.4+9*np.exp(-d*8),shake=8*np.exp(-d*9),flash=.30*np.exp(-(t-60.82)*10));return a,k
    b=float(HB[min(len(HB)-1,int(t*30))]);a=np.zeros((H,W,3),f32)+f32([.010,.009,.010])   # النبضة الأخيرة
    u=ss(t,63.0,63.7);on=t<66.1;m=place(word('يوم واحد','n',330),W/2,H*.47,1+.018*b+.004*(t-63))
    L=np.exp(-(((GX-W/2)/W)**2/.05+((GY-H*.5)/H)**2/.05));a=a+(L*(.03+.20*b))[...,None]*f32([1,.55,.25]);a=over(a,m,BONE*(.62+.5*b),u);a=a+(glow(m,50)*u*(.10+.55*b))[...,None]*AMB
    return a*on,dict(ab=1+6*b,shake=0,grain=.03 if on else 0)

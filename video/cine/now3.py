"""الخاتمة: الشيخ يخرج من ضباب الفجر بلا حدود قص، «الآن» حروف تشرق الشمس من خلفها وتفتح على الشارع."""
from kit import *
import kit,desert2 as D2,now as N0,now2 as N2,ages3 as A3
def init(s): N0.init(s);N2.init(s)
HAZE=f32([.86,.50,.25])
def bl(x,s,d=8): return cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//d,H//d),interpolation=cv2.INTER_AREA),(0,0),s/d),(W,H),interpolation=cv2.INTER_LINEAR)
def sheikh(a,t):
    q=(t-55.60)/1.15;n=A3.fog(t,.8);n2=A3.fog(t+9,1.5)
    p,m0=N0.man(t);gx,gy=W*(.437+.0175*(t-57)),H*(.468-.021*(t-57));gate=np.exp(-(((GX-gx)/(W*.046))**4+((GY-gy)/(H*.10))**4));m=np.maximum(cl((cv2.GaussianBlur(m0,(0,0),3.2)-.22)/.78),m0*gate);e=np.clip(.18+1.0*q*1.45-.60*n-.35*cl((GY/H-.35)/.65),0,1);e=e*e*(3-2*e) if q<1.6 else f32(1)
    b=16*max(0,1-q)**2
    if b>.5: p=cv2.GaussianBlur(p,(0,0),b);m=cv2.GaussianBlur(m,(0,0),b)
    B=bl(a,60);FAR=bl(a,170,16);rim=cl(1-bl(m,34)*1.02)*m;w=cl(rim*1.7*(1-.85*gate))[...,None]                            # ضوء الخلفية يلتف على حوافه
    l=p.mean(2,keepdims=True);p=(p*.72+l*f32([1.04,.86,.68])*.16)*(1.02-.42*cl((GY/H-.62)/.38))[...,None];p=p*(1-.62*w)+(B*1.10)*w*.80
    halo=(bl(m,170,16)*.09*np.exp(-((GY/H-.60)/.26)**2)*ss(t,55.7,56.8)*(.6+.8*n))[...,None]*HAZE;a=a+halo*(1-m[...,None]*.7);mm=(m*e)[...,None];a=a*(1-mm)+p*mm
    ed=cl(bl(m,46,4)*(1-bl(m,46,4))*4)                                                         # ضباب على امتداد الحدود
    base=cl((GY/H-.66)/.34)**1.35;ap=ss(q,.25,1.1);d=cl(ed*(1-.8*gate)*(.34+.66*n2)*.86*ap+base*((.50+.80*n)*1.02*ap*np.exp(-((GX/W-.22)/.42)**4)+.30*n2)+max(0,1-q)*.34*n*ss(t,55.55,55.8));hz=FAR*(1.02+.42*n*cl((GY/H-.30)/.40))[...,None]+f32([.075,.058,.048])*(cl((GY/H-.45)/.4)*n)[...,None];return a*(1-d[...,None])+hz*d[...,None]
def sweep(a,lay_,box,t,t0,d=.62):                          # الكلمة تنكشف من اليمين لليسار بخيط ضوء
    x1,x0=box;u=out(t,t0,t0+d,2.2);e=x1+90-(x1-x0+260)*u;k=cl((GX-e)/150);k=k*k*(3-2*k);p=lay_*k[...,None];g=np.exp(-((GX-e-40)/60)**2)*lay_[...,3]*(1-ss(t,t0+d*.7,t0+d*1.1));a=lay(a,p,1,.75,.05,AMB);return a+(g*.9)[...,None]*f32([1,.80,.50])+(glow(g,46)*.55)[...,None]*AMB
def wordin(a,n,t,t0,t1,cx,cy,wf,d=.62):
    if t<t0 or t>t1+.26: return a
    e=ss(t,t1,t1+.24);im,b=lit(n,.1+.8*ss(t,t0,t0+1.2));s=wf*W*(1+.022*(t-t0));p=stamp(im,b,cx*W,cy*H+10*(1-out(t,t0,t0+.7))-14*e,s,0,16*e);p=p*(1-e);return sweep(a,p,((cx+wf/2)*W,(cx-wf/2)*W),t,t0,d)
def line(a,t,ws,cx,y,size,t1):
    e=ss(t,t1,t1+.24)
    if e>=1: return a
    B=[word(s,'a',size,30) for s,_ in ws];g=size*.28;tot=sum(b.shape[1]-60 for b in B)+g*(len(B)-1);x=cx*W+tot/2;f=font('a',size)
    for (s,t0),b in zip(ws,B):
        w=b.shape[1]-60
        if t>t0: bb=f.getbbox(s,**KW);m=place(b,x-w/2,y*H+(bb[1]+bb[3])/2-size*.72-12*e,1,0,14*e)*(1-e);a=sweep(a,np.dstack([m[...,None]*BONE*.98,m]).astype(f32),(x,x-w),t,t0,.45)
        x-=w+g
    return a
_u=np.linspace(0,1,1024);SUN=np.stack([np.interp(_u,(0,.22,.48,.75,1),q) for q in((0,.27,.76,.96,1.),(0,.125,.43,.76,.94),(0,.045,.175,.49,.84))],1).astype(f32)   # ذهب هادئ بلا أصفر حاد
def rays(L,cx,cy,k=.55):                                   # أشعة حجمية: تجميع قطري من مركز الشمس
    d=4;o=cv2.resize(L,(W//d,H//d),interpolation=cv2.INTER_AREA)
    for _ in range(7): z=1+k;o=.5*o+.5*cv2.warpAffine(o,f32([[z,0,cx/d*(1-z)],[0,z,cy/d*(1-z)]]),(W//d,H//d),flags=cv2.INTER_LINEAR);k*=.5
    return cv2.resize(cv2.GaussianBlur(o,(0,0),1.2),(W,H),interpolation=cv2.INTER_CUBIC)
def dawnword(n,t,s,cy,pw,cx=W/2,sy=None):                  # حروف معتمة أمام شمس: pw قوة الشمس
    im,b=lit(n,.5);p=stamp(im,b,cx,cy,s);m=p[...,3];sy=sy or cy;r=np.hypot(GX-cx,(GY-sy)*1.05);f=.70+.55*A3.fog(t,1.4)
    L=(np.exp(-(r/(120+70*pw))**2)*1.5+.55*np.exp(-r/(210+130*pw)))*pw*f;oc=L*(1-m);R=rays(oc,cx,sy)*1.05
    c=lambda x:SUN[(cl(1-np.exp(-1.15*np.maximum(x,0)))*1023).astype(np.int32)]
    a=c(oc*.85+R*.75)+f32([.010,.008,.010]);inner=cl(m-cv2.GaussianBlur(m,(0,0),5))*2.2+cl(m-cv2.GaussianBlur(m,(0,0),1.6))*1.6
    face=p[...,:3]*(.05+.05*pw);a=a*(1-m[...,None])+(face+c(inner*(L*.9+.10*pw)))*m[...,None];return a+c(R*.16)*m[...,None],p
def scene(t):
    k=dict(ab=1.2,flash=0,shake=0)
    if t<59.93:
        a,_=D2.back(t);a=a*(.86-.14*ss(t,56,57));a=a*(1-.34*np.exp(-(((GX/W-.70)/.30)**2+((GY/H-.40)/.34)**2))*ss(t,56,56.5))[...,None];a=sheikh(a,t)
        if t<57.5: a=line(a,t,[('هذا',56.00),('الذي',56.76)],.715,.40,150,57.20)
        a=wordin(a,'yatamannah',t,57.42,58.20,.725,.40,.40);a=wordin(a,'fi',t,58.42,59.46,.735,.175,.078,.35);a=wordin(a,'quburihim',t,58.68,59.46,.735,.485,.34,.55)
        return a*(1-ss(t,59.45,59.85)),k
    if t<60.33: u=out(t,59.95,60.33,2);a,_=dawnword('anta',t,W*(.36+.03*u),H*.5,.36+.62*u);k['bloom']=.2;return a*ss(t,59.93,60.03)*(1-.65*ss(t,60.27,60.33)),k
    v=t-60.33
    def alan(): pw=.42+.70*ss(v,0,.30)+1.9*ss(v,.24,.66)**1.6;return dawnword('alan',t,W*(.40+.05*v),H*.47,pw,sy=H*.44)
    if t<62.55:
        o=ss(v,.44,.98)                                      # الوهج ينفتح على الشارع
        a=alan()[0] if o<1 else 0.
        if o>0:
            z=1.14-.09*out(v,.4,1.6,2);g=cl(fit(shotf('street',(t-60.3+.04)*29.97),z,.5,.5));g=.14+.66*cv2.GaussianBlur(g,(0,0),1.5)**.90;st=grade(g,0);n=A3.fog(t,.6);R=np.exp(-(((GX/W-.60)**2)/.07+((GY/H-.10)**2)/.35));st=st*(.70-.20*cl((GY/H-.56)/.35))[...,None]+(R*.34*(.6+.6*n))[...,None]*f32([1,.70,.38])
            st=st*(1-.40*np.exp(-(((GX/W-.5)/.30)**2+((GY/H-.40)/.20)**2)))[...,None];st=st+f32([1.,.84,.62])*.62*(1-ss(v,.55,1.35))**1.5
            im,b=lit('alan',.15+.75*ss(v,.5,2.0));al=1-ss(t,62.28,62.5)*0;p=stamp(im,b,W/2,H*.47-H*.085*io(v,.62,1.25,2.4),W*(.40+.05*min(v,.62)-.09*io(v,.62,1.25,2.4)+.012*max(0,v-.62)));gl=.28+.5*np.exp(-max(0,v-.6)*3);st=lay(st,p*f32([1.12,1.08,1.02,1]),1,.70,gl,AMB)
            a=a*(1-o)+st*o
        a=wordin(a,'tastati',t,60.98,99,.655,.80,.33,.40);a=wordin(a,'filah',t,61.60,99,.325,.80,.235,.45);a=a*(1-ss(t,62.35,62.55))
        k.update(bloom=.30-.18*np.exp(-((v-.55)/.22)**2),ab=1.2+3*np.exp(-((v-.5)/.2)**2));return a,k
    return N2.scene(t)

"""الخاتمة: الشيخ أمام فجر القبر، «أنت»، «الآن» بوابة مجسّمة إلى الشارع، ثم آخر نبضة."""
from kit import *
import kit,desert2 as D2,now as N0
def init(s): global HB;HB=np.load(f'{s}/hb.npy')
def street(u,z=1.05): return grade(cl(fit(shotf('street',(u+.04)*29.97),z,.5,.5)*1.08+.015),0)
def scene(t):
    k=dict(ab=1.4,flash=0,shake=0)
    if t<60.355:
        a,_=D2.back(t);a=a*(.80-.12*ss(t,56,57));a=a*(1-.35*np.exp(-(((GX/W-.70)/.30)**2+((GY/H-.42)/.34)**2))*ss(t,56,56.5))[...,None]
        dim=ss(t,59.45,59.75);p,m=N0.man(t);q=ss(t,55.65,56.1);a=a*(1-(m*q)[...,None])+p*(m*q)[...,None]
        if t<57.7: a=small(a,t,[('هذا',56.05),('الذي',56.82)],.70,.42,150,57.35,center=True,k='a')
        a=big(a,'yatamannah',t,57.45,.725,.42,.41,58.42,gl=.06,col=BONE);a=big(a,'fi',t,58.46,.735,.23,.13,59.50,gl=.10,col=RED);a=big(a,'quburihim',t,58.72,.735,.50,.40,59.50,gl=.16,col=RED)
        a=a*(1-.95*dim)
        if t>=59.93: a=big(a,'anta',t,59.98,.5,.5,.46,60.30,gl=.20,col=AMB,slam=True);d=max(0,t-59.98);k.update(ab=1.4+10*np.exp(-d*7),flash=.18*np.exp(-d*14)*(t>59.98),shake=10*np.exp(-d*9))
        return a,k
    if t<60.86:
        i=min(1825,round(t*30-.003));a=cv2.imread(f'{kit.P}/3d/nw/{i:05d}.png');a=cv2.cvtColor(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB).astype(f32)/255;q=ss(t,60.76,60.85);a=a*(1-q)+street(t-60.3)*q
        d=t-60.36;k.update(ab=1.4+10*np.exp(-d*7),flash=.24*np.exp(-d*14)+.18*ss(t,60.76,60.86),shake=9*np.exp(-d*9));return a,k
    if t<62.55:
        a=street(t-60.3,1.05+.05*(t-60.8));R=np.exp(-(((GX/W-.62)**2)/.05+((GY/H-.05)**2)/.35));a=a+(R*.30)[...,None]*f32([1,.72,.40]);a=a*(1-.55*cl((GY/H-.58)/.35))[...,None]
        a=big(a,'tastati',t,60.92,.665,.80,.38,gl=.10);a=big(a,'filah',t,61.62,.285,.80,.26,gl=.22)
        d=min([t-x for x in(60.92,61.62) if t>=x] or [9]);k.update(ab=1.4+6*np.exp(-d*8),shake=5*np.exp(-d*9),flash=.18*np.exp(-(t-60.86)*10));return a,k
    b=float(HB[min(len(HB)-1,int(t*30))]);a=np.zeros((H,W,3),f32)+f32([.010,.009,.010]);u=ss(t,63.0,63.7);on=t<66.1;im,bx=plate('v/title')
    L=np.exp(-(((GX-W/2)/W)**2/.05+((GY-H*.5)/H)**2/.05));a=a+(L*(.03+.20*b))[...,None]*f32([1,.55,.25]);p=stamp(im,bx,W/2,H*.48,W*.50*(1+.018*b+.004*(t-63)));a=lay(a,p,u,0,.08+.40*b,AMB,dark=.72+.55*b)
    return a*on,dict(ab=1+6*b,shake=0,grain=.03 if on else 0)

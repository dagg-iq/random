"""0–3.3: نبض يهزّ الصورة، والسؤال الذي يجيبه آخر الفيديو."""
from core import *
import eye
def init(s): eye.init(s);global HB;HB=np.load(f'{s}/hb.npy')
def scene(t):
    i=min(len(HB)-1,int(t*30));b=float(HB[i]);R=np.sqrt((GX-W/2)**2+(GY-H/2)**2)
    g=sharp(fit(eye.slow('heart',30.0+t*.8),1.05+.03*t+.012*b,.60,.42));k=np.zeros((H,W),f32)   # موجة تخرج من كل نبضة
    for j in range(max(0,i-24),i+1):
        if HB[j]>.55 and HB[j]==HB[max(0,j-3):j+4].max(): a=(i-j)/30;k+=np.exp(-((R-1500*a)/80)**2)*np.exp(-a*3.2)*HB[j]
    d=k*34;g=cv2.remap(g,(GX-d*(GX-W/2)/(R+1)).astype(f32),(GY-d*(GY-H/2)/(R+1)).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    a=grade(g,0)*(.16+.30*ss(t,.6,2.2)+.34*b)+(k*.16)[...,None]*AMB
    for s,t0,y,sz,c in(('لو بقي لك',.45,.23,120,BONE),('يومٌ واحد',1.05,.56,300,AMB)):
        w=word(s,'a' if sz<200 else 'n',sz);u=out(t,t0,t0+.7);e=ss(t,2.85,3.25)
        if u>0: m=place(w,W/2,H*y,1.12-.12*u+.02*(t-t0)+.6*e,0,18*(1-u)+20*e);a=a*(1-.7*(cl(glow(m,50)*1.4)*u*(1-e))[...,None]);a=a+(glow(m,40)*u*(1-e)*(.12+.3*b))[...,None]*AMB;a=over(a,m,c*(.85+.3*b),u*(1-e))
    return a*ss(t,0,.35),dict(ab=1.4+7*b+18*ss(t,3.0,3.3),flash=.3*ss(t,3.12,3.3),shake=2*b)

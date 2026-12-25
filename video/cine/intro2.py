"""الافتتاح: النبضة تموّج الصورة، والسؤال بالذهب."""
from kit import *
def init(s): global HB;HB=np.load(f'{s}/hb.npy')
def scene(t):
    i=min(len(HB)-1,int(t*30));b=float(HB[i]);R=np.sqrt((GX-W/2)**2+(GY-H/2)**2);g=crisp(fit(shotf('steth',(.1+t*.8)*29.97),1.05+.03*t+.012*b,.60,.42));k=np.zeros((H,W),f32)
    for j in range(max(0,i-24),i+1):
        if HB[j]>.55 and HB[j]==HB[max(0,j-3):j+4].max(): a=(i-j)/30;k+=np.exp(-((R-1500*a)/80)**2)*np.exp(-a*3.2)*HB[j]
    d=k*34;g=cv2.remap(g,(GX-d*(GX-W/2)/(R+1)).astype(f32),(GY-d*(GY-H/2)/(R+1)).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);a=grade(g,0)*(.18+.30*ss(t,.6,2.2)+.34*b)+(k*.16)[...,None]*AMB
    e=ss(t,2.85,3.25);a=small(a,t,[('لو',.45),('بقي',.60),('لك',.75)],.5,.225,100,2.85,center=True,k='a');u=out(t,1.05,1.75);im,bx=plate('v/hook')
    if u>0: a=lay(a,stamp(im,bx,W/2,H*.585,W*.54*(1.10-.10*u+.02*(t-1.05)+.6*e),0,14*(1-u)+18*e),min(1,u*1.5)*(1-e),.85,.10+.30*b,AMB,dark=1.0+.35*b)
    return a*ss(t,0,.35),dict(ab=1.4+6*b+18*ss(t,3.0,3.3),flash=.3*ss(t,3.12,3.3),shake=2*b)

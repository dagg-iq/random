"""«يوم واحد»: صورة هادئة، لقطات طويلة، نص الشعر فقط. python3 film.py <مجلد المواد> <خرج> [أزمنة معاينة]"""
import cv2,numpy as np,sys,os,subprocess,functools,multiprocessing as mp
from PIL import Image,ImageDraw,ImageFont
S,OUT=sys.argv[1:3];W,H,FPS,DUR=1920,1080,30,67.0;BAR=132;VH=H-2*BAR
HERE=os.path.dirname(os.path.abspath(__file__));cv2.setNumThreads(1)
cl=lambda x:np.clip(x,0,1)
def ease(x): x=cl(x);return x*x*(3-2*x)
_c={}
def grab(f,t):                                               # إطار من الفيلم الأصلي
    c=_c.get(f)
    if c is None: v=cv2.VideoCapture(f'{S}/film/{f}.mp4');c=_c[f]=[v,v.get(5),-1,None]
    n=int(round(t*c[1]))
    if n!=c[2]:
        if not c[2]<n<=c[2]+4: c[0].set(cv2.CAP_PROP_POS_FRAMES,n);c[2]=n-1
        while c[2]<n:
            ok,im=c[0].read();c[2]+=1
            if ok: c[3]=im
    return cv2.cvtColor(c[3],cv2.COLOR_BGR2GRAY).astype(np.float32)/255
def slow(f,t):                                               # حركة بطيئة بمزج الإطارات
    r=29.97 if f not in _c else _c[f][1];n=t*r;a=int(n);k=ease(n-a);g0=grab(f,a/r)
    return g0 if k<.02 else g0*(1-k)+grab(f,(a+1)/r)*k
def fit(g,z,cx,cy,w=W,h=VH):
    ih,iw=g.shape;s=max(w/(iw*.97),h/(ih*.97))*z;hx,hy=w/2/s/iw,h/2/s/ih;cx=min(max(cx,hx+.012),1-hx-.012);cy=min(max(cy,hy+.012),1-hy-.012)
    return cl(cv2.warpAffine(g,np.float32([[s,0,w/2-cx*iw*s],[0,s,h/2-cy*ih*s]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))
def tone(g,c=1.18,b=0.):                                     # معالجة واحدة لكل الفيديو
    g=cl((g-.5)*c+.5+b);l=np.array([.035,.036,.042],np.float32);h=np.array([.93,.90,.84],np.float32);return l+(h-l)*g[...,None]
# (بداية، نهاية، فيلم، زمن بالفيلم، سرعة، تكبير من، إلى، مركز س، ص، تباين، إضاءة)
Q=[(1.15,3.30,'heart',30.0,1,1.05,1.12,.60,.42,1.2,0),
 (3.30,4.18,'life',263.95,1,1.10,1.13,.36,.45,1.15,0),
 (5.62,9.48,'heart',24.0,1,1.45,1.62,.66,.34,1.15,0),
 (10.20,13.02,'clock',431.85,.30,1.00,1.05,.50,.60,1.1,0),
 (13.88,16.72,'heart',44.3,1,1.45,1.60,.64,.36,1.15,0),
 (16.72,20.7,'clock',415.4,1.05,1.05,1.10,.50,.45,1.15,.0),
 (21.35,25.6,'life',99.4,1,1.02,1.16,.52,.45,1.25,0),
 (25.6,26.98,'clock',450.05,1.35,1.05,1.12,.60,.45,1.15,-.05),
 (26.98,28.12,'life',779.2,1,1.12,1.20,.52,.42,1.3,0),
 (31.0,38.75,'life',100.4,.55,1.55,1.80,.40,.40,1.2,-.07),
 (38.75,42.75,'life',246.6,1,1.10,1.18,.46,.36,1.25,0),
 (42.75,48.45,'clock',514.3,.22,1.06,1.20,.50,.50,1.2,-.08),
 (48.45,54.9,'life',133.0,0,1,1,.5,.5,1.2,0),
 (59.85,62.55,'life',307.9,1,1.04,1.10,.50,.45,1.15,0)]
def shot(q,t):
    a,b,f,s,v,z0,z1,x,y,c,br=q;u=(t-a)/(b-a);return tone(fit((grab if v>=.9 else slow)(f,s+(t-a)*v),z0+(z1-z0)*u,x,y),c,br)
# صور المراحل: (تجمّد، لقطة، موضع، ميل)
PH=[(4.18,1,.21,-3.0,.30),(9.48,2,.50,1.4,.56),(13.02,3,.79,-1.6,.66)]
@functools.lru_cache(4)
def still(k): t0,q,_,_,c=PH[k];a=shot(Q[q],t0-.03);h=int(VH*.98);x=int(np.clip(W*c-h*.59,0,W-h*1.18));return a[:,x:x+int(h*1.18)]
@functools.lru_cache(1)
def table():
    y,x=np.mgrid[0:VH,0:W].astype(np.float32);r=np.random.default_rng(1);n=cv2.GaussianBlur(r.normal(size=(VH,W)).astype(np.float32),(0,0),1.2)+2*cv2.resize(cv2.GaussianBlur(r.normal(size=(VH//8,W//60)).astype(np.float32),(0,0),1),(W,VH),interpolation=cv2.INTER_CUBIC)
    g=.115*np.exp(-((x/W-.5)**2/.16+(y/VH-.45)**2/.30))*(1+.10*n)+.018;return g[...,None]*np.array([1,.95,.88],np.float32)
def photos(t):
    a=table().copy();n=[k for k in range(3) if t>=PH[k][0]]
    for k in n:
        t0,_,x,r,c=PH[k];p=still(k);u=ease((t-t0)/.55) if k==n[-1] else 1
        h0=430/p.shape[0];s=(1.0*(1-u)+h0*u);b=26;fr=np.full((p.shape[0]+b*4,p.shape[1]+b*4,3),(.86,.83,.76),np.float32);fr[b*2:-b*2,b*2:-b*2]=p
        cx=W*((min(max(c,.30),.70))*(1-u)+x*u);M=cv2.getRotationMatrix2D((fr.shape[1]/2,fr.shape[0]/2),r*u,s);M[0,2]+=cx-fr.shape[1]/2;M[1,2]+=VH*.5-fr.shape[0]/2
        im=cv2.warpAffine(fr,M,(W,VH),flags=cv2.INTER_AREA);m=cv2.warpAffine(np.ones(fr.shape[:2],np.float32),M,(W,VH),flags=cv2.INTER_LINEAR)[...,None]
        sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m[...,0],(W//4,VH//4)),(0,0),6),(W,VH));sh=np.roll(sh,(18,8),(0,1))[...,None]
        a=a*(1-.75*sh*(1-m));a=a*(1-m)+im*m*(1-.45*u if k!=n[-1] else 1-.12*u)
    return a
@functools.lru_cache(16)
def txt(s,size,font='Amiri'):
    f=ImageFont.truetype(f'{HERE}/../assets/fonts/{font}.ttf',size,layout_engine=ImageFont.Layout.RAQM);im=Image.new('L',(W,size*3),0)
    ImageDraw.Draw(im).text((W/2,size*1.5),s,font=f,fill=255,anchor='mm',direction='rtl',language='ar');return np.asarray(im,np.float32)/255
def put(a,s,size,y,al):
    if al<=0: return a
    m=txt(s,size);h=m.shape[0];y0=int(y-h/2);g=cv2.GaussianBlur(m,(0,0),14)[...,None]*al
    r=a[y0:y0+h];r=r*(1-.65*cl(g*1.6));a[y0:y0+h]=r*(1-m[...,None]*al)+np.array([.95,.93,.88],np.float32)*m[...,None]*al;return a
@functools.lru_cache(1)
def spk(): q=cv2.imread(f'{HERE}/../assets/voice/speaker.png',-1).astype(np.float32)/255;return cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2GRAY),q[...,3]
def speaker(t):
    g,m=spk();u=(t-55.9)/4;z=1.42+.10*u;M=np.float32([[z,0,W*.02-30*z],[0,z,VH-680*z+24*z*u]]);kw=dict(flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    im=cl(cv2.warpAffine(g,M,(W,VH),**kw));k=cl(cv2.warpAffine(m,M,(W,VH),**kw))[...,None];x=np.linspace(0,1,W,dtype=np.float32)
    bg=table()*1.1;im=tone(im*.86,1.12,-.04);im*=(.45+.62*np.exp(-((x-.26)/.17)**2))[None,:,None];return bg*(1-k)+im*k
G=np.random.default_rng(9).normal(size=(8,H+64,W+64)).astype(np.float32);G=np.stack([cv2.GaussianBlur(g,(0,0),.9) for g in G])
_y,_x=np.mgrid[0:VH,0:W].astype(np.float32);VG=1-.42*cl(((_x/W-.5)**2*2.2+(_y/VH-.5)**2*1.3)*1.25)
def frame(i):
    t=i/FPS+1e-4;v=np.zeros((VH,W,3),np.float32)+.012
    for q in Q:
        if q[0]<=t<q[1] and q[4]!=0: v=shot(q,t)
    if 4.18<=t<5.62 or 9.48<=t<10.20 or 13.02<=t<13.88: v=photos(t)
    if 48.45<=t<54.9: v=np.zeros((VH,W,3),np.float32)+.012           # آخر شطرين على السواد
    if 55.9<=t<59.85: v=speaker(t)
    k=1.0                                                    # تلاشٍ
    for a,b,s in[(1.15,1.9,1),(19.4,20.6,-1),(21.35,22.0,1),(31.0,33.2,1),(38.0,38.75,-1),(38.75,39.5,1),(42.0,42.75,-1),(42.75,43.6,1),(47.4,48.4,-1),(55.9,56.4,1)]:
        if a<=t<b: k*=ease((t-a)/(b-a)) if s>0 else 1-ease((t-a)/(b-a))
    v=v*k*VG[...,None]
    a=np.zeros((H,W,3),np.float32);a[BAR:BAR+VH]=v
    r=np.random.default_rng(i);y,x=r.integers(0,64,2);l=a[BAR:BAR+VH];l+=(G[i%8,y:y+VH,x:x+W]*.030)[...,None]*(.5+l);l*=1+.012*r.normal()
    A=lambda b,e:float(ease((t-b)/.6)*(1-ease((t-e+.5)/.5)))
    if 29.6<=t<34.2: a=put(a,'مالك بن الريب، وهو يحتضر في الطريق',58,H*.47 if t<0 else H*.70,A(29.7,33.8))
    y1,y2=H*.44,H*.58
    a=put(a,'فيا صاحِبَيْ رَحلي دنا الموتُ فانزِلا',86,H*.70,A(34.0,37.0)) if 34.0<=t<37.0 else a
    a=put(a,'برابيةٍ إنّي مُقيمٌ لَياليا',86,H*.70,A(36.95,42.6)) if 36.95<=t<42.7 else a
    a=put(a,'أَقيما عليَّ اليومَ أو بعضَ ليلةٍ',104,H*.50,A(42.9,48.4)) if 42.9<=t<48.5 else a
    a=put(a,'ولا تُعجِلاني قد تَبيَّنَ شانِيا',104,H*.50,A(48.6,54.9)) if 48.6<=t<55 else a
    if 63.2<=t<66.1: a=put(a,'يوم واحد',120,H*.49,float(ease((t-63.2)/.9)))
    if t>=66.1: a[:]=0
    return cl(a)
u8=lambda a:(a*255+.5).astype(np.uint8)
def work(q):
    a,b,p=q;pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','13','-threads','1','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
    for i in range(a,b): pr.stdin.write(u8(frame(i)).tobytes())
    pr.stdin.close();pr.wait();return p
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    with mp.Pool(4) as P:
        if len(sys.argv)>3:
            ts=[float(x) for x in sys.argv[3].split(',')];R=[]
            for t,im in zip(ts,P.map(frame,[int(t*FPS+.5) for t in ts])):
                s=cv2.resize(u8(im)[...,::-1],(640,360),interpolation=cv2.INTER_AREA);cv2.putText(s,f'{t:.2f}',(6,16),0,.5,(0,255,0),1);R.append(s)
            while len(R)%4: R.append(R[0]*0)
            cv2.imwrite(f'{OUT}/sheet.jpg',np.vstack([np.hstack(R[j:j+4]) for j in range(0,len(R),4)]))
        else:
            n=int(DUR*FPS);ps=P.map(work,[(a,min(n,a+60),f'{OUT}/s{a:05d}.mp4') for a in range(0,n,60)],chunksize=1);open(f'{OUT}/l.txt','w').write(''.join(f"file '{p}'\n" for p in ps))

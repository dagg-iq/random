"""الأعمار: الوجوه نظيفة، الكلمة ذهب مجسّم تحت الوجه، وعند «مات» يبرد المعدن ويضرب الأحمر."""
from kit import *
import kit,ages as G_
A=G_.A
for k,(z,c) in enumerate(((1.0,(.40,.40)),(1.52,(.70,.38)),(1.0,(.50,.60)),(1.42,(.665,.37)))): A[k]['z']=z;A[k]['c']=c
A[2].update(o=17.,v=.135)
#      لوحة، زمن، خروج، مركز س، ص، عرض
WD=[[('tufulatuna',3.42,99,.695,.40,.50)],[('murahaqa',6.52,8.60,.50,.82,.44),('shababuna',8.72,99,.50,.80,.37)],[('kuhula',11.05,12.20,.50,.835,.36),('kuhulatuna',12.32,99,.50,.832,.37)],[('shaykhukha',14.36,99,.50,.825,.48)]]
def tight(m): return cl((cv2.GaussianBlur(m,(0,0),3.2)-.52)/.44)       # القناع داخل الحدّ: لا هالة بيضاء حول الرأس
def shot(k,t,tw=None):
    s=A[k];n=len(up(s['n']))-1;x=min(max(s['o']+(min(t,s['d'])-s['a'])*29.97*s['v'],0),n);i=int(x);m=up(s['n']+'_m');f=x-i;M=(m[i].astype(f32)*(1-f)+m[min(i+1,n)]*f)/255
    g=slowf(s['n'],x);g=cv2.GaussianBlur(g,(0,0),2.0) if k in(1,3) else g;g=fit(g,s['z'],*s['c']);return (cl(g+.25*(g-cv2.GaussianBlur(g,(0,0),14))) if k in(1,3) else crisp(g)),tight(cl(fit(M,s['z'],*s['c'])))
def words(a,k,t,cold):
    for n,t0,t1,x,y,w in WD[k]: a=big(a,n,t,t0,x,y,w,t1,cold,gl=.10*(1-cold),push=.02 if t<A[k]['d'] else 0,l=None if t<A[k]['d'] else .55)
    return a
def bigword(a,k,t,cold,line=None): return words(a,k,A[k]['d']+.0001,1.)
LOW=(1-.62*np.clip((GY/H-.50)/.42,0,1)**1.2)[...,None]
def layers(k,t):
    s=A[k];G,M=shot(k,t);cold=out(t,s['d'],s['d']+.35,2);tt=min(t,s['d'])
    d=cv2.resize(M,(W//8,H//8),interpolation=cv2.INTER_AREA);sh=cv2.resize(cv2.GaussianBlur(d,(0,0),7),(W,H));B=cv2.GaussianBlur(G,(0,0),2.2)                                # الخلفية خارج التركيز
    bg=grade(B*.62,cold)*(1-.30*sh)[...,None];p=grade(G*1.06,cold)
    ray=np.exp(-(((GX/W-.80)+(GY/H)*.55)/.16)**2)*(1-GY/H)**.7;bg=bg+(ray*.17*(1-cold))[...,None]*f32([1,.80,.52])   # شعاع نافذة
    rim=cl(M-cv2.GaussianBlur(np.roll(M,(5,-8),(0,1)),(0,0),4))*M;p=p+(rim*.20)[...,None]*(AMB*(1-cold)+f32([.5,.55,.6])*cold)
    if k==0: bg=words(bg,k,tt,cold);return bg,pre(p,M)
    bg=bg*LOW;p=p*LOW;full=words(bg*(1-M[...,None])+p*M[...,None],k,tt,cold);empty_=words(bg*0,k,tt,cold);wm=np.zeros((H,W),f32)
    for n,t0,t1,x,y,w in WD[k]:
        if t0-.05<tt<t1+.3: u=out(tt,t0-.05,t0+.5);e=ss(tt,t1,t1+.28);wm=np.maximum(wm,(empty_.max(2)>.004)*1.)
    m=cl(np.maximum(M,cv2.GaussianBlur(wm.astype(f32),(0,0),14)*1.4));return bg,pre(full,m)
G_.shot=shot;G_.layers=layers;G_.bigword=bigword
@functools.lru_cache(8)
def frozen(k): return layers(k,A[k]['d']+1)
G_.frozen=frozen
@functools.lru_cache(8)
def empty(k):
    G,M=shot(k,A[k]['d']);w=cv2.resize(1-cl(cv2.dilate(M,np.ones((41,41)))),(240,135),interpolation=cv2.INTER_AREA)**2;g=cv2.resize(G,(240,135),interpolation=cv2.INTER_AREA);n=0;d=1e-6
    for s,q in((4,1),(12,.1),(40,.01)): n=n+q*cv2.GaussianBlur(g*w,(0,0),s);d=d+q*cv2.GaussianBlur(w,(0,0),s)
    return cv2.resize((n/d).astype(f32),(W,H),interpolation=cv2.INTER_CUBIC)*.85*(LOW[...,0] if k else 1)
G_.empty=empty
def hud(a,t):
    for k,s in enumerate(A):
        if s['sm'] and s['sm'][0][1]-.05<=t<s['d']-.55: a=small(a,t,s['sm'],*((.30,.60) if k==2 else (WD[k][0][3]+WD[k][0][5]/2+(.17 if k==3 else 0),.655 if k==1 else .60)),74,WD[k][0][2]-.05)
        if s['hit'] and s['d']-.05<=t<s['d']+(.95 if k==0 else .62):
            q=t-s['d'];g=ss(q,0,.06)*(1-ss(q,.35,.6));a=a*(1-.42*g);a=big(a,'matat' if k==0 else 'mat',t,s['d'],.635 if k==0 else .5,.735 if k==0 else .755,.50 if k==0 else .43,s['d']+(.55 if k==0 else .30),gl=.15,col=RED,slam=True,l=.2+q*1.1,push=.08)
    if t>=16.78:
        a=a*(1-.35*ss(t,16.8,16.9)*(1-ss(t,17.25,17.5)));a=big(a,'sanamut',t,16.83,.5,.5,.78,17.28,gl=.25,col=RED,slam=True,push=.10,l=.1+(t-16.8)*1.4)
        if t>17.38: a=a*(1-.38*np.exp(-(((GX/W-.5)/.30)**2+((GY/H-.52)/.20)**2))*ss(t,17.4,17.8)*(1-ss(t,19.5,20.2)))[...,None];a=small(a,t,[('عندما',17.44),('نغادر',17.80)],.5,.335,110,19.5,center=True,k='a');a=big(a,'hayat',t,18.20,.5,.555,.38,19.5,gl=.16)
    return a
G_.hud=hud
def scene(t): a,k=G_.scene(t);return a,k

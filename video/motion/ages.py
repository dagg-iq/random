"""المشهد 1 (3.3–21.4): أربعة أعمار بفضاء واحد؛ الكلمة خلف الشخص، وعند «مات» ينسحب اللون وتتحول اللقطة صورة."""
from core import *
P0=None
def init(s): global P0;P0=s
@functools.lru_cache(8)
def src(n): return np.load(f'{P0}/cache/{n}_g.npy',mmap_mode='r'),np.load(f'{P0}/cache/{n}_m.npy',mmap_mode='r')
# اسم، دخول، موت، سرعة، إزاحة إطار، تكبير، مركز، كلمة خلفية (نص، زمن، خروج، حجم، س، ص)، سطر صغير، كلمة الموت
A=[dict(n='girl',a=3.30,d=4.18,v=1.,o=0,z=1.0,c=(.40,.40),big=[('طفولتنا',3.42,9,470,.52,.42)],sm=[],hit='ماتت',hx=.55),
   dict(n='young',a=4.75,d=9.47,v=.62,o=8,z=1.22,c=(.62,.40),big=[('المراهقة',6.50,8.62,400,.50,.40),('شبابنا',8.72,99,520,.50,.42)],sm=[('عندما',5.68),('بلغنا',6.10)],hit='مات',hx=.36),
   dict(n='man',a=9.85,d=13.02,v=.24,o=6,z=1.0,c=(.52,.45),big=[('الكهولة',11.05,12.22,470,.50,.38),('كهولتنا',12.32,99,470,.50,.40)],sm=[('عندما',9.95),('أدركنا',10.40)],hit='مات',hx=.30),
   dict(n='old',a=13.42,d=16.85,v=.62,o=22,z=1.22,c=(.62,.40),big=[('الشيخوخة',14.36,99,390,.50,.36)],sm=[('عندما',13.50),('دخلنا',13.86),('في',14.16)],hit=None,hx=.5)]
POS=[(1130,-640,0,-.10,.03),(-1130,-560,260,.16,-.035),(1130,640,-160,-.12,-.03),(-1130,700,120,.13,.04)]    # س ص ع دوران ميل: يمين-فوق ثم يسار، قراءة عربية
def shot(k,t,tw=None):                                    # خلفية+كلمة، والشخص طبقة وحده
    s=A[k];g,m=src(s['n']);t=min(t,s['d']);n=len(g)-1;x=min(max(s['o']+(t-s['a'])*29.97*s['v'],0),n);i=int(x);f=x-i;j=min(i+1,n)
    G=g[i].astype(f32)*(1-f)+g[j]*f;M=m[i].astype(f32)*(1-f)+m[j]*f
    G=sharp(fit(G/255,s['z'],*s['c']));M=cl(fit(M/255,s['z'],*s['c']));return G,M
@functools.lru_cache(8)
def empty(k):                                              # الخلفية بعد ما يختفي الشخص
    G,M=shot(k,A[k]['d']);w=cv2.resize(1-cl(cv2.dilate(M,np.ones((25,25)))),(240,135),interpolation=cv2.INTER_AREA)**2;g=cv2.resize(G,(240,135),interpolation=cv2.INTER_AREA);n=0;d=1e-6
    for s,q in((4,1),(12,.1),(40,.01)): n=n+q*cv2.GaussianBlur(g*w,(0,0),s);d=d+q*cv2.GaussianBlur(w,(0,0),s)
    return cv2.resize((n/d).astype(f32),(W,H),interpolation=cv2.INTER_CUBIC)*.8
def bigword(a,k,t,cold,line=None):
    s=A[k]
    for txt,t0,t1,size,x,y in s['big']:
        if t<t0-.05 or t>t1+.25: continue
        u=out(t,t0-.05,t0+.5);e=ss(t,t1,t1+.22);w=word(txt,'a',size);sc=min(1.0,W*.84/w.shape[1])*(1+.35*(1-u)+.03*(t-t0)*(t<s['d']))
        m=place(w,W*x,H*y+90*(1-u)-140*e,sc,0,16*(1-u)**2+14*e);al=min(1,u*1.5)*(1-e)
        if line is not None:                                  # حدّ الكلمة يكمل فوق الشخص حتى تنقرأ
            o=cl(cv2.dilate(m,np.ones((5,5)))-m)+.20*m;a=over(a,o,AMB*(1-cold)+f32([.8,.84,.9])*cold,al*.9);continue
        c=AMB*(1-cold)+f32([.55,.58,.62])*cold;a=a+(glow(m,60)*al*.30*(1-cold))[...,None]*AMB;a=over(a,m,c*(.86+.28*(1-GY/H))[...,None],al*.96)
    return a
def layers(k,t):
    s=A[k];G,M=shot(k,t);cold=out(t,s['d'],s['d']+.35,2);B=G*(1-.30*M)
    bg=grade(B*(.72-.12*cold),cold);bg=bigword(bg,k,min(t,s['d']+3),cold);sh=cv2.GaussianBlur(cv2.resize(M,(W//8,H//8)),(0,0),6);bg=bg*(1-.45*cv2.resize(sh,(W,H)))[...,None]
    rim=cl(M-cv2.GaussianBlur(np.roll(M,(6,-9),(0,1)),(0,0),5))*M;p=grade(G*1.04,cold)+(rim*.30)[...,None]*(AMB*(1-cold)+f32([.5,.55,.6])*cold);p=bigword(p,k,min(t,s['d']+3),cold,1);return bg,pre(p,M)
@functools.lru_cache(8)
def frozen(k):
    bg,p=layers(k,A[k]['d']+1);return bg,p
B=34
def frame(bg):                                            # إطار الصورة المطبوعة
    o=np.empty((H+2*B,W+2*B,4),f32);o[:]=(.83,.80,.73,1);o[B:-B,B:-B,:3]=bg;return o
def face(k,d):
    x,y,z,yw,rl=POS[k];return np.array([x+np.sin(yw)*d,y,z-np.cos(yw)*d,yw,-rl])
def camera(t):
    c=None;L=[]
    for k,s in enumerate(A):
        d0=1.0-.085*min(1,max(0,(t-s['a'])/(s['d']-s['a'])));d=F*d0+F*.17*out(t,s['d'],s['d']+.45);L.append(face(k,d))
    p=L[0]
    for k,(a,b) in enumerate(((4.62,5.62),(9.72,10.55),(13.28,14.02))):
        u=io(t,a,b,3.2);q=L[k+1]
        if u>0: p=p*(1-u)+q*u;p[2]-=1500*np.sin(np.pi*u)**1.5;p[4]+=.10*np.sin(np.pi*u)*(-1)**k
    u=io(t,16.72,17.75,3);far=np.array([0,30,-4900+330*ss(t,17,19.2)-2600*ss(t,19.0,21.0)**1.5,.0,.012*np.sin(t)]);return p*(1-u)+far*u
GONE=[17.52,17.86,18.10,18.42]                            # «عندما نغادر الحياة»: كل صورة تفرغ من صاحبها
def world(t,cur):
    cam=camera(t);a=np.zeros((H,W,3),f32)+f32([.012,.012,.016]);a+=(.05*np.exp(-((GX/W-.5)**2/.12+(GY/H-.45)**2/.18)))[...,None]*f32([1,.8,.6])
    a=dust(a,cam,t,k=.55)
    ks=[k for k in range(4) if t>=(A[k]['a'] if k else 0)-.30];ks.sort(key=lambda k:-POS[k][2])
    for k in ks:
        live=k in cur;bg,p=cur[k] if live else frozen(k);x,y,z,yw,rl=POS[k];q=quad((x,y,z),yw,cam,W+2*B,H+2*B,rl)
        if q is None or q[:,0].max()<0 or q[:,0].min()>W or q[:,1].max()<0 or q[:,1].min()>H: continue
        g=0 if t<GONE[k] else (t-GONE[k])/1.15
        if g>0: r=empty(k);bg=bigword(grade(r*.72,1),k,A[k]['d']+3,1)*(1-0*g)*ss(g,0,.25)+bg*(1-ss(g,0,.25))
        a=blendp(a,warp(frame(bg),q));n=np.array([np.sin(yw)*0,0,-46]);q2=quad((x,y,z-46),yw,cam,W,H,rl)
        if q2 is not None and g<1.05:
            pp=p;ed=None
            if g>0: pp,ed=sand(p,min(g,1),dx=620 if k%2==0 else -620,dy=-260,seed=k+2)
            a=blendp(a,warp(pp,q2))
            if ed is not None: a=a+warp(ed*p[...,3],q2)[...,None]*AMB*.5
    return a,cam
def spd(t): d=camera(t+.012)-camera(t-.012);return np.abs(d[:3]).max()
SMK=lambda t,ws:[w for w in ws if t>=w[1]-.04]
def hud(a,t):                                             # النص الأمامي
    for k,s in enumerate(A):
        if s['sm'] and s['sm'][0][1]-.05<=t<s['d']-.75:
            e=ss(t,s['d']-1.0,s['d']-.75);x=W*.955;y=H*.865
            for txt,t0 in s['sm']:
                w=word(txt,'a',96,20);u=out(t,t0-.04,t0+.4);x-=w.shape[1]/2
                if u>0: m=place(w,x+50*(1-u),y,1,0,9*(1-u));a=a*(1-.85*(cl(glow(m,30)*1.6)*u*(1-e))[...,None]);a=over(a,m,BONE,u*(1-e))
                x-=w.shape[1]/2-6
        if s['hit'] and s['d']-.034<=t<s['d']+(1.0 if k==0 else .62):
            q=t-s['d'];e=ss(t,s['d']+(.45 if k==0 else .28),s['d']+(.85 if k==0 else .55));w=word(s['hit'],'a',560);sc=1+1.5*max(0,1-(q+.034)/.10)**2+.05*q+.5*e
            m=place(w,W*s['hx'],H*.62,sc,-.03,30*max(0,1-(q+.034)/.09)+26*e);tx=.80+.35*noise(4)
            a=a*(1-.45*(glow(m,50)*(1-e))[...,None]);a=over(a,m*(.35+.65*(noise(9)>.10)),RED*tx[...,None],(1-e))
    if t>=16.80:
        w=word('سنموت','a',480);u=out(t,16.83,17.25);e=ss(t,17.30,17.62)
        if e<1: m=place(w,W*.5,H*.5,1.5-.5*u+.6*e,0,24*(1-u)+22*e);a=a*(1-.5*(glow(m,60)*(1-e)*u)[...,None]);a=over(a,m,RED,u*(1-e))
        x=W*.5+(sum(word(q,'a',180,20).shape[1] for q in('عندما','نغادر','الحياة'))+40)/2;e=ss(t,19.5,20.2)
        for txt,t0 in(('عندما',17.44),('نغادر',17.80),('الحياة',18.22)):
            w=word(txt,'a',180,20);u=out(t,t0-.04,t0+.45);x-=w.shape[1]/2
            if u>0 and e<1: m=place(w,x,H*.5+60*(1-u),1,0,12*(1-u)+14*e);a=a*(1-.8*(cl(glow(m,44)*1.6)*u*(1-e))[...,None]);a=over(a,m,BONE if txt!='الحياة' else AMB,u*(1-e))
            x-=w.shape[1]/2+20
    return a
def scene(t):
    v=spd(t);n=1 if v<10 else (4 if v<60 else 7);cur={k:layers(k,t) for k,s in enumerate(A) if (s['a']-.3<=t<s['d']+.4)};a=0
    for j in range(n): a=a+world(t+(j/n-.5)*.030*(n>1),cur)[0]
    a=hud(a/n,t);a=a*(1-ss(t,20.2,21.0));ab=fl=sh=0
    for d in(4.18,9.47,13.02,16.85):
        if t>=d-.02: q=t-d;ab=max(ab,16*np.exp(-q*5));fl=max(fl,.30*np.exp(-q*13));sh=max(sh,17*np.exp(-q*8))
    return a,dict(ab=ab+1.4,flash=fl,shake=sh)

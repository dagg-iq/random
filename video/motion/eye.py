"""المشهد 2 (21.4–29.6): الساعة داخل العين ← نفق الزمن ← «يوم واحد» ونهار داخل الحروف ← شعلة تنطفئ."""
from core import *
from core import _px
P0=None;_v={}
def init(s): global P0;P0=s
def grab(f,t):
    c=_v.get(f)
    if c is None: v=cv2.VideoCapture(f'{P0}/film/{f}.mp4');c=_v[f]=[v,-1,None]
    n=int(round(t*29.97))
    if n!=c[1]:
        if not c[1]<n<=c[1]+4: c[0].set(1,n);c[1]=n-1
        while c[1]<n:
            ok,im=c[0].read();c[1]+=1
            if ok:c[2]=im
    return cv2.cvtColor(c[2],cv2.COLOR_BGR2GRAY).astype(f32)/255
def slow(f,t): n=t*29.97;a=int(n);k=n-a;return grab(f,a/29.97)*(1-k)+grab(f,(a+1)/29.97)*k if k>.02 else grab(f,a/29.97)
D=1400
@functools.lru_cache(1)
def dial():                                              # ميناء بأرقام عربية
    im=Image.new('L',(D,D),0);d=ImageDraw.Draw(im);c=D/2;f=font('a',118)
    for i in range(60):
        a=np.radians(i*6);r0=c-30;r1=r0-(62 if i%5==0 else 28);d.line([c+r1*np.sin(a),c-r1*np.cos(a),c+r0*np.sin(a),c-r0*np.cos(a)],fill=255,width=16 if i%5==0 else 5)
    for i in range(1,13): a=np.radians(i*30);r=c-175;d.text((c+r*np.sin(a),c-r*np.cos(a)),str(i).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')),font=f,fill=255,anchor='mm')
    d.ellipse([8,8,D-8,D-8],outline=255,width=9);return np.asarray(im,f32)/255
def hands(t,h,m):
    im=np.zeros((D,D),np.uint8);c=D//2
    for a,l,w in((h,300,26),(m,470,15)): cv2.line(im,(int(c-70*np.sin(a)),int(c+70*np.cos(a))),(int(c+l*np.sin(a)),int(c-l*np.cos(a))),255,w,cv2.LINE_AA)
    cv2.circle(im,(c,c),30,255,-1,cv2.LINE_AA);return im.astype(f32)/255
def eye(t):
    z=1.02+.10*(t-21.4)/3.4;z*=np.exp(4.2*max(0,(t-24.72)/.62)**2.2);u=ss(t,24.5,25.0);px,py=.552,.366
    g=slow('life',99.4+(t-21.4)*.9);cx=.5*(1-u)+px*u;cy=.45*(1-u)+py*u;h,w=g.shape;s=max(W/(w*.96),H/(h*.95))*z
    hx,hy=W/2/s/w,H/2/s/h;cx=min(max(cx,hx+.02),.98-hx);cy=min(max(cy,hy+.012),.962-hy);G=fit(g,z,cx,cy);G=sharp(G) if z<2 else G
    a=grade(G*1.12,.86);X=W/2+(px-cx)*w*s;Y=H/2+(py-cy)*h*s;r=20*s
    al=ss(t,21.7,22.4)*(.55+.25*u);ck=max(dial().max()*0,0);dl=np.maximum(dial(),hands(t,-(t-21)*.35,-(t-21)*3.2))
    m=place(dl,X,Y,2*r*.80/D,(t-21.4)*-.12,0,2*r/D);cv2.GaussianBlur(m,(0,0),max(.6,.5*z),m)
    a=a+(m*al)[...,None]*AMB*1.05+(glow(m,30)*al*.7)[...,None]*AMB;return a*ss(t,21.35,21.9)
def tunnel(t):                                           # أقراص الساعة تعبر الكاميرا
    a=np.zeros((H,W,3),f32)+f32([.016,.012,.010]);p=(t-24.9)*1.75+.55*max(0,t-25.2)**2
    for k in range(12):
        z=(k-p)%12
        if not .10<z<9: continue
        s=.95/z;al=min(1,(z-.10)/.35)*np.exp(-z*.36);m=place(np.maximum(dial(),hands(0,k+t*2,k*2+t*9)*.8),W/2+40*np.sin(k+t),H/2+30*np.cos(k*2+t),s,(k*.6+t*(.5 if k%2 else -.45)),max(0,7*(.5-z)))
        a=a+(m*al)[...,None]*(AMB*.8 if k%3 else BONE*.8)
    r=np.sqrt((GX-W/2)**2+(GY-H/2)**2)/W;return a+(.5*np.exp(-(r/.10)**2))[...,None]*f32([1,.8,.5])
def street(t,z=1.05): return grade(sharp(fit(slow('life',307.92+t),z,.5,.5))*1.05+.02,0)
def fill(a,m,v,al=1.): return a*(1-(m*al)[...,None])+v*(m*al)[...,None]
def tag(a,t,ws,y,size,t1,k='a',gap=26,col=None,cx=W/2):         # كلمات متتابعة على النطق
    W_=[word(q[0],k,size,20) for q in ws];x=cx+(sum(w.shape[1]-40 for w in W_)+gap*(len(ws)-1))/2+20;e=ss(t,t1,t1+.25)
    for i,((s,t0),w) in enumerate(zip(ws,W_)):
        u=out(t,t0-.04,t0+.42)
        if u>0 and e<1: m=place(w,x-w.shape[1]/2,y+55*(1-u),1+.15*e,0,14*(1-u)+16*e);a=a*(1-.6*(cl(glow(m,36)*1.4)*u*(1-e))[...,None]);a=over(a,m,BONE if not col or col[i] is None else col[i],u*(1-e))
        x-=w.shape[1]-40+gap
    return a
def scene(t):
    k=dict(ab=1.4,flash=0,shake=0)
    if t<25.34:
        a=eye(t);w=word('الموت','a',430);u=out(t,22.42,23.1)
        if u>0:
            e=ss(t,23.2,23.75);m=place(w,W*.40,H*.72,1.25-.25*u+.04*(t-22.4),0,20*(1-u)+18*e);l=cl(cv2.resize(cv2.GaussianBlur(a.mean(2),(0,0),2),(W,H))*1.6-.10);a=over(a,m*(1-.55*l),RED,u*(1-e))
        a=tag(a,t,[('عندما',21.64),('يحضره',22.02)],H*.17,150,23.0) if t<23.3 else a
        a=tag(a,t,[('يريد',23.38),('أن',24.05),('يشتري',24.90)],H*.80,170,25.10,col=[None,None,AMB]) if t>23.3 else a
        if 22.42<t<22.7: k['ab']=10*np.exp(-(t-22.42)*8);k['shake']=9*np.exp(-(t-22.42)*9)
        if t>25.0: k['ab']=1.4+22*(t-25)/.34;k['flash']=.35*((t-25)/.34)**3
        return a,k
    if t<26.98:
        a=tunnel(t);v=street(t-25.3,1.15-.03*(t-25.3));z=np.exp(3.6*max(0,(t-26.62)/.36)**2.4)
        w1,w2=word('يوم','a',470),word('واحد','a',470);tot=w1.shape[1]+w2.shape[1]-30;s0=min(1,W*.90/tot);x1=(tot-w1.shape[1])/2;x2=-(tot-w2.shape[1])/2
        px=-(x2)*s0*0
        for w,x,t0 in((w1,x1,25.52),(w2,x2,25.95)):
            u=out(t,t0-.04,t0+.34)
            if u<=0: continue
            sc=s0*(1.7-.7*u+.05*(t-t0))*z;m=place(w,W/2+x*s0*z,H*.47+(z-1)*60,sc,0,22*(1-u));a=a*(1-.75*(cl(glow(m,50)*1.4)*u)[...,None]);e=cl(m-cv2.erode(m,np.ones((7,7))));a=fill(a,m,cl(v*1.25+f32([.16,.09,.04])),u);a=a+(e*u*.6)[...,None]*AMB
        if z>1: q=ss(t,26.80,26.98);a=a*(1-q)+v*q
        elif t>26.45: a=tag(a,t,[('زيادة',26.52)],H*.85,170,26.9,col=[AMB])
        d=min(abs(t-x) if t>=x else 9 for x in(25.34,25.52,25.95));k.update(ab=1.4+12*np.exp(-d*8),shake=8*np.exp(-d*9),flash=.35*np.exp(-(t-25.34)*12));return a,k
    g=slow('life',778.72+(t-26.98)*.98);b=max(0,(t-27.78)/.34)                       # الشعلة
    if b>0: s=np.linspace(0,1,g.shape[0],dtype=f32)[:,None];yy,xx=np.mgrid[0:g.shape[0],0:g.shape[1]].astype(f32);g=cv2.remap(g,xx-b*170*(1-s)**1.5,yy-(b**2)*60*(1-s),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p=max(0,1-b)**1.4*(1+.10*np.sin(t*47)+.06*np.sin(t*83));G=fit(g,1.15,.42,.62);G=G*(1-ss(GX/W,.72,.80) if 0 else 1)
    dk=1-cl((GX/W-.70)/.08)*.94;a=grade(cl(G*1.25-.10)*dk,0)*p
    fx,fy=W*.40,H*.50;L=np.exp(-(((GX-fx)/W)**2/.16+((GY-fy)/H)**2/.5))
    for s,t0,x,y,sz in(('بكل ما',27.05,W*.70,H*.30,230),('يملك',27.50,W*.70,H*.64,340)):
        w=word(s,'a',sz);u=out(t,t0-.04,t0+.35);m=place(w,x,y,1.2-.2*u,0,16*(1-u))
        if u>0: a=over(a,m,AMB*1.25*(L*p*1.25)[...,None],u)
    a=a+(L*.05*p)[...,None]*AMB
    return a*(t<28.13),dict(ab=1.4,flash=.3*np.exp(-(t-26.98)*11),shake=0)

"""ادوات النسخة القصيرة: ذهب معدني ثلاثي الابعاد، نص يدور حول الشخص، مسح بالعمق، غبار يتحول الى صورة، دخول من عدسة النظارة."""
from scenes import *
from engine import _x,_y,_u,_v
LENS={8:(985,263,19,14),2:(1018,319,20,15),9:(976,292,19,15),4:(1003,389,16,13)}   # عدسة النظارة بإحداثيات الصورة الاصلية
MV.update({'orbL+':(1.04,1.13,-165,165,0,0,-.10,-.16,0,0),'orbR+':(1.13,1.04,165,-165,0,0,-.16,-.10,0,0),'dive':(1,1.42,-40,40,-20,20,0,-.3,0,0),
           'rise+':(1.16,1.03,40,-40,-110,70,-.14,-.06,0,0),'vert+':(1,1.16,0,0,0,0,.03,-.42,0,0)})
LAST={}
ramp=lambda x: .5+.5*(math.copysign(1,2*x-1)*abs(2*x-1)**2.2)*.62+.38*(x-.5)          # سرعة عالية - بطء - سرعة عالية

# ---------- ذهب معدني ثلاثي الابعاد ----------
@functools.lru_cache(None)
def metal(s,size,font):
    a,_,_=text(s,size,font); a=np.pad(a,20); B=max(5,size*.042); big=cv2.GaussianBlur(cv2.resize(a.astype(np.float32),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC),(0,0),2.4)
    d=cv2.distanceTransform((big>.5).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)/(3*B); d=cv2.resize(cv2.GaussianBlur(d,(0,0),3),a.shape[::-1],interpolation=cv2.INTER_AREA)
    h=np.sqrt(np.clip(1-(1-np.clip(d,0,1))**2,0,1))*B; h=cv2.GaussianBlur(h.astype(np.float32),(0,0),2.6)
    nx,ny=-cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8,-cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8; L=np.sqrt(nx*nx+ny*ny+1)
    return a.astype(np.float32),nx/L,ny/L,1/L
def shade(s,size,font,phi,pal='gold'):
    a,nx,ny,nz=metal(s,size,font); h,w=a.shape; lx,ly,lz=.62*math.cos(phi),-.58,.52; df=np.clip(nx*lx+ny*ly+nz*lz,0,1); sp=np.clip(df*1.12,0,1)**22
    X=np.linspace(0,1,w,dtype=np.float32)[None]; Y=np.linspace(0,1,h,dtype=np.float32)[:,None]; env=.5+.5*np.sin((ny*2.2+nx*.9+Y*1.6+X*.8+phi*.35)*4.2); st=np.exp(-((X+Y*.25-((phi*.28)%1.7-.2))/.045)**2)
    d,m,l={'gold':((16,62,120),(88,186,240),(205,240,255)),'rose':((40,20,110),(110,90,235),(225,215,255)),'chrome':((42,36,32),(170,166,160),(255,255,255))}[pal]
    v=(df*.72+env*.33)[:,:,None]; c=np.float32(d)+(np.float32(m)-np.float32(d))*np.clip(v*1.35,0,1)+(np.float32(l)-np.float32(m))*np.clip(v*1.5-.85,0,1); c=c+(sp*.75+st*.55)[:,:,None]*np.float32([200,232,255])
    return a,c.clip(0,255)
def quad(w,h,x,y,sc,yaw,pitch,z,F=1700):
    o=[]
    for px,py in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)):
        X=px*sc; Y=py*sc; Xr=X*math.cos(yaw); Zr=X*math.sin(yaw); Yr=Y*math.cos(pitch); Zr+=Y*math.sin(pitch); Xr+=-z*math.sin(yaw); Zr+=z*math.cos(yaw); k=F/max(200,F+Zr); o.append((x+Xr*k,y+Yr*k))
    return np.float32(o)
def t3d(im,s,x,y,width,u,mode='slam',font='ruqaa',yaw=.0,ext=46,pal='gold',op=1,glow=1.,b=0,size=330,seed=0):
    """نص كامل مجسم. width: العرض على الشاشة. u: ثوان منذ دخوله"""
    if u<=0 or op<=0: return im
    a,c=shade(s,size,font,u*1.5+seed+.6,pal); h,w=a.shape; ink=w-160; sc=width/ink; pitch=0; ry=yaw+.13*math.sin(u*1.1+seed); q=1-eout(u/.42); fl=0
    if mode=='slam': sc*=1+2.4*(1-min(1,u/.16))**2+.05*math.exp(-u*9)*math.cos(u*42); o=min(1,u/.07); fl=math.exp(-u*7)
    elif mode=='spin': e=1-eout(u/.75); ry+=-1.5*e; o=min(1,u/.12); fl=.6*math.exp(-abs(u-.35)*8)
    elif mode=='rise': y+=260*q; pitch=-1.1*q; o=min(1,u/.2)
    elif mode=='zoom': sc*=.35+.65*eout(u/.6); o=min(1,u/.25)
    else: o=1
    o*=op; sc*=1+.022*b
    # عمق الحروف: طبقات من الخلف الى الامام بنصف الدقة
    N=int(min(26,max(8,ext*(abs(math.sin(ry))+abs(math.sin(pitch))+.12)*.62))); S=np.zeros((H//2,W//2),np.float32); C=np.zeros((H//2,W//2),np.float32); src=np.float32([[0,0],[w,0],[w,h],[0,h]])
    for k in range(N,0,-1):
        M=cv2.getPerspectiveTransform(src,quad(w,h,x,y,sc,ry,pitch,ext*k/N)/2); l=cv2.warpPerspective(a,M,(W//2,H//2),flags=cv2.INTER_LINEAR); C=C*(1-l)+l*(1-.75*k/N); S=np.maximum(S,l)
    S,C=cv2.GaussianBlur(S,(0,0),.6),cv2.GaussianBlur(C,(0,0),.9)
    sh=cv2.GaussianBlur(cv2.resize(S,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),5); sh=cv2.resize(sh,(W,H))[:,:,None]
    im=im*(1-np.roll(sh,(26,14),(0,1))*.62*o)+sh*GOLD*(.13+.55*fl+.10*b)*glow*o
    S,C=[cv2.resize(v,(W,H))[:,:,None] for v in(S,C)]; im=im*(1-S*o)+(np.float32([16,52,96]) if pal=='gold' else np.float32([48,30,70]))*(.35+1.1*C)*S*o
    M=cv2.getPerspectiveTransform(src,quad(w,h,x,y,sc,ry,pitch,0)); A=cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR)[:,:,None]; T=cv2.warpPerspective(c,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return im*(1-A*o)+(T+fl*90)*A*o

# ---------- نص يدور حول الشخص ----------
@functools.lru_cache(None)
def band_tex(s,font='ruqaa',size=230,rep=3):
    a,c=shade(s,size,font,1.2); h,w=a.shape; gap=150; T=np.zeros((h,(w+gap)*rep),np.float32); K=np.zeros((h,(w+gap)*rep,3),np.float32)+np.float32([70,165,235])
    for r in range(rep):
        x=r*(w+gap); T[:,x:x+w]=a; K[:,x:x+w]=c; cx=x+w+gap//2; cv2.fillPoly(T,[np.int32([[cx,h//2-24],[cx+17,h//2],[cx,h//2+24],[cx-17,h//2]])],1.,cv2.LINE_AA)
    return np.concatenate([T,T[:,:8]],1),np.concatenate([K,K[:,:8]],1)
def ring(im,s,u,front,cx=960,cy=560,R=720,tilt=.17,spin=.95,hh=330,rot=-.09,rep=3,op=1):
    T,K=band_tex(s,rep=rep); Wt=T.shape[1]-8; e=eout(u/.8); R=R*(.5+.5*e); X=_x*W/2+W/2-cx; Y=_y*H/2+H/2-cy; c,n=math.cos(rot),math.sin(rot); X,Y=X*c+Y*n,-X*n+Y*c
    si=X/R; ok=np.abs(si)<.9995; th=np.arcsin(np.clip(si,-1,1)); co=np.cos(th)*(1 if front else -1); th=th if front else np.pi-th
    p=1+.22*co; v=(Y-tilt*R*co)/(hh*p)+.5; U=((th/(2*np.pi))*Wt-u*spin*Wt/(2*np.pi)*1.0-(1-e)*Wt*.35)%Wt
    m=(ok&(v>0)&(v<1)); ys=np.where(m.any(1))[0]
    if not len(ys): return im
    y0,y1=ys[0],ys[-1]+1; mu,mv=U[y0:y1].astype(np.float32),(v[y0:y1]*T.shape[0]).astype(np.float32)
    A=cv2.remap(T,mu,mv,cv2.INTER_LINEAR)*m[y0:y1]*op*min(1,u/.3); C=cv2.remap(K,mu,mv,cv2.INTER_LINEAR); lit=(.45+.70*np.clip(np.abs(co[y0:y1]),0,1)) if front else .55*np.ones_like(A)
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//4,max(1,(y1-y0)//4)),interpolation=cv2.INTER_AREA),(0,0),6),(W,y1-y0))[:,:,None]
    r=im[y0:y1]*(1-.35*g); im=im.copy(); im[y0:y1]=(r+g*GOLD*.30)*(1-A[:,:,None])+C*lit[:,:,None]*A[:,:,None]; return im

# ---------- عمق ----------
def depthmap(p,cam,a=None):
    X=_u/cam.S; Y=_v/cam.S; d=cv2.resize(cv2.remap(p.d,(X+cam.cx+cam.T[0]*-.3)/4,(Y+cam.cy)/4,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(W,H))
    return d if a is None else d*(1-a[:,:,0])+(p.P+.03)*a[:,:,0]
def wrap(im,bg,a):
    """التفاف ضوء الخلفية على حواف الشخص: يلصقه بالمشهد"""
    q=lambda v:cv2.resize(v,(W//4,H//4),interpolation=cv2.INTER_AREA); B=cv2.GaussianBlur(q(bg),(0,0),9); e=1-cv2.GaussianBlur(q(a),(0,0),4)
    return im+cv2.resize(B,(W,H))*(cv2.resize(e,(W,H))[:,:,None]*a*.62)

def hero(o,t,x,u):
    i=o['p']; p=photo(i); b,bi=pulse(t); E=o.get('en',0); k=o.get('k',0); x=ramp(x) if o.get('rp_',1) else x
    cam=Cam(i,o['fr'],o['mv'],x,punch=.05*E*b,rot=o.get('rot',0)*(x-.5)+.004*E*b*(1 if bi%2 else -1)); LAST['cam']=cam; LAST['fg']=None
    kb,kf=(0,1) if k=='sel' else (k,k)
    if k=='flood': kb=kf=0
    bg=render_bg(p,cam,kb,o.get('blur',0)); fg=render_fg(p,cam,kf); A=fg[1]
    if k=='flood':                                                    # اللون يجري في عمق المكان من القريب للبعيد
        s=1.08-1.25*ease((u-o.get('kd',.05))/o.get('ks',1.7)); d=depthmap(p,cam)+.05*(INK-.5); m=((d-s)/.05).clip(0,1)[:,:,None]; bg=bg*(1-m)+render_bg(p,cam,1)*m+np.exp(-((d-s)/.016)**2)[:,:,None]*GOLD*1.2*(s>-.12)
        q=ease((u-o.get('kd',.05))/.35); f1=render_fg(p,cam,1); fg=(fg[0]*(1-q)+f1[0]*q,A)
    if o.get('scan'):                                                 # خطوط ضوء تمسح عمق المشهد
        d=depthmap(p,cam); 
        for z in range(3): s=((u*o['scan']+z*.33)%1); s=1-s; bg=bg+np.exp(-((d-s)/.010)**2)[:,:,None]*GOLD*.75*(1-abs(2*s-1)**4)
    c=cam.pt(FACE[i][0],FACE[i][1]+150)
    if o.get('dark'): d=((_x*W/2+W/2-c[0])**2+(_y*H/2+H/2-c[1])**2)/(640*(1+.12*b))**2; bg=bg*(.10+.72*np.exp(-d)[:,:,None]*(1-o['dark']*.72))
    bg=bg*o.get('dim',1)
    if o.get('rays'): bg=bg+rays(t,*o.get('rp',(.78,-.12)))*np.float32([150,205,255])*o['rays']*(.75+.6*b*E)
    im=bg; sh=-cam.T[0]*.28; sp=float(BEATS[1]-BEATS[0])
    if o.get('rows'):                                                 # جدار خطي متحرك
        c1=np.float32(PAL[o['rows'][1]][0]); im=np.broadcast_to(c1,(H,W,3)).copy()*(1-.18*(R2*.5).clip(0,1)[:,:,None]); T=rowtex(o['rows'][0]); hT,wT=T[0].shape
        for r in range(5):
            y=r*225-40; q=T[(r+bi)%2]; off=int((u*(240 if r%2 else -300)+r*430))%wT; line=np.take(q,(np.arange(W)+off)%wT,axis=1); y0,y1=max(0,y),min(H,y+hT)
            z=line[y0-y:y1-y][:,:,None]*(.95 if (r+bi)%2 else .55); im[y0:y1]=im[y0:y1]*(1-z)+np.float32([238,244,248])*z
    if o.get('ring'): im=ring(im,o['ring'],u,False,cy=o.get('ry',610),R=o.get('R',800),op=.95)
    def words(im,L):
        for j,wd in enumerate(L):
            s,wx,wy,ww,dl,mode=wd[:6]; kw=wd[6] if len(wd)>6 else {}; im=t3d(im,s,wx+sh,wy,ww,u-dl*sp,mode,b=b*E,seed=j*.9,**kw)
        return im
    im=words(im,o.get('w',()))
    if o.get('fog'): f=fogmap(t)*o['fog']; im=im*(1-f)+np.float32([205,212,218])*f*(.5 if o.get('dark') else .85)
    if o.get('echo'):
        for q in(3,2,1):
            for sd in(-1,1):
                f=render_fg(p,cam,0,ox=sd*q*(120+70*eout(u/.7)+34*b)*cam.z/1.5,sc=1-.035*q); im=over(im,(f[0]*np.float32([.5,.85,1.25]),f[1]),.62-.14*q)
    if o.get('out'): im=outline(im,p,cam,u/(o['out']) if o['out']<5 else 1,op=.75+.6*b*E,th=4)
    if o.get('rows'): d=cv2.dilate(A[:,:,0],np.ones((15,15),np.uint8)); d=cv2.GaussianBlur(d,(0,0),1)[:,:,None]; s=cv2.resize(cv2.GaussianBlur(cv2.resize(np.roll(d,(24,-26),(0,1)),(W//4,H//4)),(0,0),6),(W,H))[:,:,None]; im=im*(1-.5*s); im=im*(1-d)+245*d
    src=im; im=over(im,(fg[0]*(1-.22*o.get('dark',0)),A))
    if not o.get('rows'): im=wrap(im,src,A)
    if o.get('ring'): im=ring(im,o['ring'],u,True,cy=o.get('ry',610),R=o.get('R',800))
    im=words(im,o.get('wf',()))
    if o.get('leak'): im=screen(im,leak(t,o['leak']))
    if o.get('dust'): im=im+dust(t,int(130*o['dust']),E*.6)*.8
    if o.get('gone'): im=disperse(im,src,A,o,t,u)
    return im
@functools.lru_cache(None)
def rowtex(s):
    a,_,_=text(s,235,'lale'); y=(a.shape[0]-250)//2; a=a[max(0,y):max(0,y)+250]; up=(a>.5).astype(np.uint8); e=(cv2.dilate(up,np.ones((3,3)))-cv2.erode(up,np.ones((4,4)))).astype(np.float32); e=cv2.GaussianBlur(e,(0,0),.7)
    f=lambda v:np.tile(np.pad(v[:,40:-40],((0,0),(22,22))),(1,5)); return f(a),f(e)

# ---------- غبار <-> صورة ----------
def splat(xy,col,s=2):
    h,w=H//s,W//s; X=(xy[:,0]/s).astype(np.int32); Y=(xy[:,1]/s).astype(np.int32); m=(X>=0)&(X<w)&(Y>=0)&(Y<h); ix=Y[m]*w+X[m]; c=col[m]
    return np.dstack([np.bincount(ix,c[:,k],h*w).reshape(h,w) for k in range(3)]).astype(np.float32)
PR=np.random.default_rng(11); NP=90000; PU=PR.random((NP,6)).astype(np.float32)
@functools.lru_cache(4)
def grains(i):
    p=photo(i); ys,xs=np.where(p.a>140); k=(PU[:,0]*len(ys)).astype(int); return np.stack([xs[k],ys[k]],1).astype(np.float32),p.fg[0][ys[k],xs[k]].astype(np.float32),p.fg[1][ys[k],xs[k]].astype(np.float32)
def glowadd(im,g,k=1.): 
    q=cv2.GaussianBlur(g,(0,0),1.0)*1.6+cv2.GaussianBlur(cv2.resize(g,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4).repeat(2,0).repeat(2,1)*1.6
    return im+cv2.resize(q,(W,H))*k
def assemble(o,t,x,u):
    """وجهه يتشكل من غبار ذهبي"""
    i=o['p']; p=photo(i); cam=Cam(i,o['fr'],'push',x); LAST['cam']=cam; xy,c0,_=grains(i); M=cam.fgM(); tg=xy@M[:,:2].T+M[:,2]; D=o['dur']
    q=((u+.25-PU[:,1]*D*.36-(tg[:,1]/H)*D*.08)/(D*.34)).clip(0,1); e=1-(1-q)**3; r=(1-e); a=PU[:,2]*6.283+r*3.2+u*.6; R=r*(260+900*PU[:,3])
    pos=tg+np.stack([np.cos(a)*R*1.25,np.sin(a)*R*.7-r*120],1); lum=(c0.mean(1,keepdims=True)/255*.9+.12); col=(GOLD*.9*(1-e[:,None]*.35))*lum*(.35+.5*PU[:,4:5])*(1.5+1.3*e[:,None])
    im=np.zeros((H,W,3),np.float32)+rays(t,.5,-.25)*np.float32([110,160,205])*ease(u/2)*.55; s=ease((u-D*.52)/(D*.26)); fg=render_fg(p,cam,0); lx=lerp(-1.4,1.2,ease((u-D*.5)/(D*.5)))
    li=(.62+.55*np.exp(-((_x-lx)/.35)**2))[:,:,None]; im=im*(1-fg[1]*s)+fg[0]*li*s; im=glowadd(im,splat(pos,col),1-s*.88); im=outline(im,p,cam,ease((u-D*.35)/(D*.5)),op=.8*s)
    return im+dust(t,150)*.8*ease(u/1)
def disperse(im,bg,A,o,t,u):
    """يتلاشى الى غبار ذهبي تحمله الريح"""
    i=o['p']; cam=LAST['cam']; q=(u-o['gone'])/(o['dur']-o['gone'])
    if q<=0: return im
    X=_x*.5+.5; w=(1-X)*.75+INK*.45; v=q*1.5-.12; keep=((w-v)/.05+.5).clip(0,1)
    m=((1-keep)*A[:,:,0])[:,:,None]; im=im*(1-m)+bg*m+(np.exp(-((w-v)/.02)**2)[:,:,None]*A)*GOLD*1.3
    xy,_,c1=grains(i); M=cam.fgM(); tg=xy@M[:,:2].T+M[:,2]; ix=np.clip(tg[:,0].astype(int),0,W-1); iy=np.clip(tg[:,1].astype(int),0,H-1); ag=np.clip(v-w[iy,ix],0,2)*(o['dur']-o['gone'])/1.5; k=ag>0
    a=ag[k]; P=PU[k]; pos=tg[k]+np.stack([a*(300+900*P[:,3])+50*np.sin(a*5+P[:,2]*9),-a*(60+420*P[:,4])+60*np.sin(a*4+P[:,1]*9)],1); life=np.clip(1-a/(.7+1.3*P[:,5]),0,1)[:,None]
    return glowadd(im,splat(pos,(c1[k]*.35+GOLD*.45)*life*.8),1.)

# ---------- بطاقات ----------
def tri2(o,t,x,u):
    im=np.full((H,W,3),6.,np.float32); b,bi=pulse(t); ph=o['ps']; n=len(ph); g=8; w=(W-g*(n-1))//n; sp=float(BEATS[1]-BEATS[0])
    for j,i in enumerate(ph):
        s=eout((u+.12-j*sp*.25)/.34); k=1 if (bi+j)%2 else 0; k=1 if o.get('k')==1 and u>sp*2.5 else k; c=Cam(i,'med','push',ramp(x),(w,H),punch=.05*b); p=photo(i); c.cx=min(p.w-w/2/c.S,max(w/2/c.S,FACE[i][0]+(20 if i in(3,1) else 0)))
        if s<=0: continue
        q=over(render_bg(p,c,k),render_fg(p,c,k)); y=int((1-s)*H); xx=j*(w+g); l=H-y
        if j%2: im[y:,xx:xx+w]=q[:l]
        else: im[:l,xx:xx+w]=q[y:]
    if o.get('wf'):
        im=im*(.62+.38*max(0,1-u/.5))
        for j,(s,wx,wy,ww,dl,md) in enumerate(o['wf']): im=t3d(im,s,wx,wy,ww,u-dl*sp,md,b=b,seed=j)
    return im+dust(t,80)*.7
def line2(o,t,x,u):
    im=lineup(dict(o,txt=None),t,x,u) if not o.get('w') else None
    if im is None:                                                     # النص بين الصفوف: نعيد الرسم بترتيب العمق
        b,_=pulse(t); sp=float(BEATS[1]-BEATS[0]); im=np.zeros((H,W,3),np.float32)+np.float32([20,15,12]); im=im+rays(t,.5,-.25)*np.float32([140,195,250])*(1.2+.7*b)+rays(t+40,.15,-.2)*np.float32([170,140,90])*.7
        for j,(s,wx,wy,ww,dl,md) in enumerate(o['w']): im=t3d(im,s,wx,wy,ww,u-dl*sp,md,b=b,seed=j)
        pan=lerp(210,-210,ramp(x)); f=fogmap(t)
        for row,(ids,s,y,sh,pm) in enumerate([((1,5,6,4),.56,540,.42,.5),((2,3,7,9),.72,590,.68,.9),((8,),.98,560,1.0,1.35)]):
            xs=[-760,-330,330,760] if row==0 else [-880,-470,470,880] if row==1 else [0]
            for j,i in enumerate(ids): e=eout((u-.08*(2-row)-.05*j)/.5); im=stick(im,i,o.get('k',0),W/2+xs[j]+pan*pm,y+(1-e)*600,s*(1+.03*b*(row==2))*(1+.06*x*pm),op=min(1,e*1.4),shade=sh)
            im=im*(1-f*.2)+np.float32([190,200,215])*f*.2*(.4+.3*row)
        im=im+dust(t,190,.5)
    return im
def end2(o,t,x,u):
    p=photo(1); cam=Cam(1,'full','truckL',x); LAST['cam']=cam; im=over(render_bg(p,cam,0,6*ease(u/2.5)),render_fg(p,cam,0)); im=im*(1-.74*ease((u-.4)/1.6))+rays(t,.8,-.1)*np.float32([120,170,220])*.7
    im=t3d(im,'الفاتنة',960,440,860,u-1.0,'spin',size=420,ext=60); im=put(im,'غناء  ماجد المهندس',960,740,72,'amiri',eout((u-2.0)/1),white=1,glow=.2); im=put(im,'ألحان  أحمد الهرمي',960,835,52,'amiri',eout((u-2.5)/1),.8,white=1,glow=.2)
    return im+dust(t,200)*.9
KIND.update(hero=hero,assemble=assemble,tri2=tri2,line2=line2,end2=end2)

# ---------- انتقالات جديدة ----------
LT=.72
def hook(TL,j,im,t):
    s=TL[j]; u=t-s['t0']; tr=s.get('tr')
    if j+1<len(TL) and TL[j+1].get('tr')=='lens':
        q=1-(TL[j+1]['t0']-t)/LT
        if q>0:
            cam=LAST['cam']; lx,ly,hw,hh=LENS[s['p']]; cx,cy=cam.pt((lx-40)*1.288,(ly-40)*1.288); hw,hh=hw*1.288*cam.S,hh*1.288*cam.S; z=math.exp(q**1.5*math.log(1500/hw)); e=ease(q*1.25); ox,oy=lerp(cx,W/2,e),lerp(cy,H/2,e)
            B=drawraw(TL[j+1],t); A=cv2.warpAffine(im,np.float32([[z,0,ox-z*cx],[0,z,oy-z*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); a,h=hw*z,hh*z
            r=(np.abs((_x*W/2+W/2-ox)/a)**3+np.abs((_y*H/2+H/2-oy)/h)**3); m=((1-r)*min(20,a/12)).clip(0,1)[:,:,None]*min(1,q*3.5); sc=min(1,max(a/(W/2),h/(H/2))*1.06); sc=lerp(sc,1,ease((q-.7)/.3))
            B=cv2.warpAffine(B,np.float32([[sc,0,ox-sc*W/2],[0,sc,oy-sc*H/2]]),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101)
            im=A*(1-m)+B*m+np.exp(-((r-1)/.10)**2)[:,:,None]*GOLD*.8*min(1,q*3)*(1-q)
    if j and tr=='letter' and u<1.15:                                  # المشهد الجديد داخل حروف عملاقة ثم ندخل من الحرف
        A=drawraw(TL[j-1],t); q=u/1.15; a,_,_,_=metal(s.get('lt','الفاتنة'),420,'lale'); h,w=a.shape; d=cv2.distanceTransform((a>.5).astype(np.uint8),cv2.DIST_L2,5); y0,x0=np.unravel_index(d.argmax(),d.shape); g=ease((q-.42)/.58); z=1.25*math.exp(g**2*math.log(46)); e=ease(g*2)
        M=np.float32([[z,0,lerp(W/2-z*w/2,W/2-z*x0,e)],[0,z,lerp(H/2-z*h/2,H/2-z*y0,e)]]); m=((cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC)-.5)*max(1.5,z*.8)+.5).clip(0,1)[:,:,None]; m*=min(1,u/.10); ed=cv2.morphologyEx(m[:,:,0],cv2.MORPH_GRADIENT,np.ones((5,5)))[:,:,None]
        im=A*(1-m)*(1-.86*min(1,u/.12))+im*1.5**(1-g)*m+ed*GOLD*(1-g)
    if j and tr=='depth' and u<.8:                                     # المشهد القديم يتلاشى طبقة طبقة حسب العمق
        pv=TL[j-1]; A=drawraw(pv,t); p=photo(pv['p']); cam=LAST['cam']; f=render_fg(p,cam,0)[1]; d=depthmap(p,cam,f)+(.08+.55*f[:,:,0])*(INK-.5); v=-.12+1.55*ease(u/.8); m=((v-d)/.05).clip(0,1)[:,:,None]
        nu=t-s['t0']; im=A*(1-m)+im*m+np.exp(-((d-v)/.018)**2)[:,:,None]*GOLD*1.2
    return im
HOOK.append(hook)

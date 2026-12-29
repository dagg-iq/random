from eng import *
DUR=31.0
D_=lambda k: I(k+'_d')
def col(a,b,k): return hx(a)*(1-k)+hx(b)*k
def smoke(t,name='50947',t0=2,dur=8,sp=.6): return vframe(clip(name,size=(540,960),t0=t0,dur=dur),(t*sp%dur)*FPS)
MORPH=['Rakkas','mi','Changa','ArefRuqaa','la','NotoNaskh','ka','ReemKufi','am','Marhey','lt','ElMessiri']
SOLO='mi'
# ---------------------------------------------------------------- 1. the window
TEAL=[(0,'010304'),(.22,'06161a'),(.5,'1c4a50'),(.8,'5fa3a2'),(1,'d9f3ea')]
@functools.lru_cache(1)
def A_pl():
    wall=I('A_wall')[...,:3].copy(); src=I('8716cd35')[...,:3]; s=1664/390.
    # daylight -> moonlight: crush, then keep only tone
    lf=src[int(159*s):int(430*s),int(34*s):int(92*s)].copy(); rt=src[int(161*s):int(430*s),int(198*s):int(250*s)].copy()
    wall[int(170*s):int(425*s),int(104*s):int(196*s)]*=.35
    return wall,lf,rt
def leaf(L,hx_,y0,y1,w,th,side,c,d):
    """shutter leaf hinged at plate x=hx_. th=0 closed (covers the opening) .. pi open flat on the wall"""
    h0,w0=L.shape[:2]; f=.55; dx=np.cos(th)*w*side; z=np.sin(th)*w/2200*f; yc=(y0+y1)/2; k=1/(1-z*1.0)
    far=[(hx_+dx,yc+(y0-yc)*k),(hx_+dx,yc+(y1-yc)*k)]; near=[(hx_,y0),(hx_,y1)]
    q=np.array([c.fwd(a,b,d) for a,b in (near[0],far[0],far[1],near[1])],F4)
    s=np.array([[0,0],[w0,0],[w0,h0],[0,h0]],F4) if side>0 else np.array([[w0,0],[0,0],[0,h0],[w0,h0]],F4)
    if abs(q[0,0]-q[1,0])<1.2: return None
    M=cv2.getPerspectiveTransform(s,q); a=cv2.warpPerspective(np.dstack([L,np.ones((h0,w0),F4)]),M,(W,H),flags=cv2.INTER_AREA); sh=.55+.45*abs(np.cos(th)); a[...,:3]*=sh; return a
def S_A(t):
    wall,lf,rt=A_pl(); s=1664/390.; wd=D_('8716cd35')
    op=eo(3.02,3.40,t,2.2); shake=np.exp(-max(0,t-3.04)*7)*(t>3.04)
    go=ei(3.08,4.0,t,2.5); zoom=1.0+.075*ss(0,3.1,t)+go*7.5
    wx,wy=146*s,296*s; cx=lerp(842,wx,ss(2.95,3.65,t)); cy=lerp(1262,wy,ss(2.95,3.7,t)); cx=lerp(cx,wx,min(1,go*3)); cy=lerp(cy,wy,min(1,go*3))
    c=Cam(cx,cy,1385,zoom,np.radians(-2.2+3.0*ss(0,3.4,t)+.5*wob(t,1,.4)+shake*1.0*np.sin(t*70)),12*wob(t,2)+shake*14*np.sin(t*90),14*wob(t,3)+shake*10*np.cos(t*83),kz=.55 if t<3.1 else .55+.35*ss(3.1,3.7,t),d0=.16,px=-26*(t-1.8))
    # words live on the plaster under the sill
    pl=wall.copy(); L_=[("من عدها",1.32),("وعرفت",1.77),("بنشـغة",2.19),("المكتـــول",2.65)]; TX=None
    for i,(w,t0) in enumerate(L_):
        t1=L_[i+1][1] if i+1<len(L_) else 9
        if t0-.04<=t<t1-.02:
            f=int((t-t0+.04)*FPS); j=f//3; n=len(MORPH); last=i==3
            fn=MORPH[(i*3+j)%n] if (j<4 if last else True) else SOLO
            m=tx(w.replace('ـ','') if fn in('ArefRuqaa','Rakkas') else w,fn,int([330,290,300,395][i]*(.78 if fn in('ArefRuqaa','Rakkas') and i>1 else 1))); TX=(m,ss(-.04,.05,t-t0),last)
    lit=lampi(t); LT=np.zeros((int(269*s),int(108*s)),F4)
    if TX:
        m,a,last=TX; hh,ww=m.shape; x0,y0=(LT.shape[1]-ww)//2,int(.50*LT.shape[0]-hh/2); sx=max(0,-x0); m_=m[:,sx:sx+LT.shape[1]]; x0=max(0,x0); LT[y0:y0+hh,x0:x0+m_.shape[1]]=m_*a
    img,d=shoot(pl,c,wd.clip(0,.30))
    # moon grade
    g=duo(img,TEAL,.93,1.45,.02,.92)*.80
    # interior goes to pure dark so the next night can grow in it
    u,v=c.inv(X,Y,.13); ins=ss(98*s,106*s,u)*(1-ss(190*s,198*s,u))*ss(166*s,174*s,v)*(1-ss(424*s,430*s,v)); g*=(1-.92*ins)[...,None]
    mt=np.zeros((H,W),F4)
    th=lerp(.05,np.pi*.985,op)+.06*np.sin(t*2.3)*(1-op)+shake*.05*np.sin(t*60)
    for L,hx_,sd,ww_ in ((lf,91*s,1,54*s),(rt,199*s,-1,54*s)):
        hw_=LT.shape[1]//2; wd_=LT[:,:hw_] if sd>0 else LT[:,hw_:]
        # inside face = mirrored when the leaf swings past 90 deg, so the paint keeps its place on the wood
        tl=np.zeros(L.shape[:2],F4); wq=cv2.resize(wd_,(L.shape[1],L.shape[0]),interpolation=cv2.INTER_AREA); L3=np.dstack([L,wq[:,::-1] if False else wq])
        q=leaf(L3,hx_,161*s,430*s,ww_,th if sd>0 else th*.985,sd,c,.17)
        if q is not None:
            al=blur(q[...,4],1.); wm=q[...,3]; rgb=duo(q[...,:3]/np.maximum(q[...,4:],1e-3),TEAL,.95,1.15,.0,.75)*.62; wl_=.72+.55*np.clip(lum(rgb)*3,0,1); mt=np.maximum(mt,wm*wl_*(th<1.45))
            sd_=blur(np.roll(al,int(10*zoom),1),9*min(zoom,3))*(1-al); g*=(1-.55*sd_)[...,None]; g=g*(1-al[...,None])+rgb*al[...,None]
    # lamp: only warm thing in a cold street
    lx,ly=c.fwd(313*s,264*s,.20); z=zoom
    warm=rad(lx,ly,520*z,1.35)*lit; wl=lum(img)[...,None]*hx('ff9a4a')*1.65; g=screen(g,np.clip(wl*warm[...,None],0,1)*.75)
    if TX and op>0:                                   # leaves gone, the word stays hanging in the dark room
        M1=np.zeros(ins.shape,F4); px_,py_=c.fwd(145*s,296*s,-.25); mm=tx('المكتـــول',SOLO,395*1080/1385); zz=zoom*(1+c.kz*(-.25-c.d0))/(1+c.kz*(-c.d0*.0)); M1=place(mm,px_,py_,min(zz*1.05,6))*ins*(1-ss(3.55,3.8,t)); mt=np.maximum(mt,M1*(th>.35))
    top=1-ss(92*s,152*s,v); g*=(1-.93*top)[...,None]                       # the eaves swallow the ornament
    if TX:
        red=ss(2.65,2.8,t) if TX[2] else 0.; g=screen(g,blur(mt,15)[...,None]*lerp(hx('bff4ee')*.45,hx('ff3214')*1.3,red)); k=np.clip(mt,0,1)[...,None]; g=g*(1-k)+lerp(hx('f3fffb'),hx('ffd9c8'),red)*k
    lc=Cam(**{**{k:v_ for k,v_ in c.__dict__.items() if k not in('s','self')}}); 
    lp,_=shoot(pm(I('A_lamp')),lc,.55); a=lp[...,3:]; rgb=duo(lp[...,:3]/np.maximum(a,1e-3),TEAL,.95,1.2,0,.9)*.55
    gx,gy=c.fwd(313*s,264*s,.55); gl=rad(gx,gy,46*z,2.4,.8)*lit; rgb=rgb+gl[...,None]*hx('ffc27a')*1.5; bl=3+16*go; lpb=np.dstack([rgb*a,a[...,0]]); lpb=blur(lpb,bl) if go>.02 else lpb; g=over(g,lpb)
    g=screen(g,(rad(gx,gy,60*z,1.6)*.85)[...,None]*hx('ffb061')*lit); g=screen(g,(rad(gx,gy,330*z,1.1)*.34)[...,None]*hx('ff8a3c')*lit)
    fog=blur(smoke(t,t0=3),12); g=screen(g,(fog*.10*(.4+Y/H))[...,None]*hx('8fc9c9')) 
    return g*ss(-.07,.06,t)
def lampi(t):
    if t<.20: return 0.
    q=t-.20; fl=[(0,.9),(.05,.1),(.13,.8),(.17,.0),(.38,.0),(.40,.65),(.45,.3),(.52,1)]
    v=np.interp(q,[a for a,_ in fl],[b for _,b in fl]); return float(v*(1+.05*np.sin(t*31)*np.sin(t*11.3)))
# ---------------------------------------------------------------- 2. the man above the city
NIGHT=[(0,'010305'),(.18,'071a22'),(.45,'22525c'),(.75,'86bdbd'),(1,'f2fff8')]
def S_B(t):
    bg=I('B_bg')[...,:3]; mn=I('B_man'); d=I('B_bg_d'); q=t-3.75
    c=Cam(768,1330,1420,1.03+.10*eo(0,3.3,q,2)+1.5*ei(6.62,7.02,t,3),np.radians(1.6-2.6*ss(0,3.2,q)+.5*wob(t,5,.4)),16*wob(t,6),14*wob(t,7),kz=.55,d0=.22,px=130*(q-1.6))
    hit=np.exp(-max(0,t-4.49)*9)*(t>=4.49); c.tx+=hit*16*np.sin(t*95); c.ty+=hit*22*np.cos(t*77)
    b,dd=shoot(bg,c,d); mn=mn.copy(); mn[...,3]=np.clip((mn[...,3]-.35)/.45,0,1); m,_=shoot(pm(mn),c,.24)
    sky=1-ss(.02,.10,dd)
    # artillery light on the horizon
    fl=0
    for a,p,dur in ((4.10,.35,14),(4.49,1.,8),(4.60,.7,10),(4.78,.45,12),(5.9,.3,12),(6.25,.4,11)): fl+=p*np.exp(-max(0,t-a)*dur)*(t>=a)
    hw=ss(5.05,5.45,t)*(1-.35*ss(5.6,6.6,t)); hx0,hy0=c.fwd(1050,1185,0.); ho=rad(hx0,hy0,620,1.5,1.7)
    g=duo(b,NIGHT,.93,1.05,.0,.95)*.82
    g=screen(g,(ho*fl*.75)[...,None]*hx('ffd2a0')*sky[...,None]); g=screen(g,(ho*hw*.62)[...,None]*hx('ff3a10')); g=g*(1+.5*fl*ho[...,None])
    warm=lum(b)[...,None]*hx('ff7a3a')*1.3*hw*rad(hx0,hy0,900,1.4)[...,None]; g=screen(g,np.clip(warm,0,1)*.6)
    fog=blur(smoke(t,t0=5),9)*np.exp(-((Y-hy0-60)/250)**2)*.30; g=screen(g,fog[...,None]*lerp(hx('6fb0b4'),hx('ff7a48'),.55*hw))
    a=m[...,3:]; rgb=duo(m[...,:3]/np.maximum(a,1e-3),NIGHT,.95,1.,0,1)*.45; rim=np.clip(blur(1-a[...,0],4)*a[...,0],0,1)[...,None]*.5; rgb=rgb+rim*(hx('9fd0d0')*.25+hx('ffb27a')*(.9*fl+.55*hw)); g=over(g,np.dstack([rgb*a,a[...,0]]))
    px,py=c.fwd(768,1040,.24)
    g=words(g,t,[("وشتعـوف",4.05),("الرصـــاصة",4.49),("حـــروة",5.11),("بالتفـــگة",5.49)],px,py,SOLO,-88,glow='ff3a1e' if t>4.4 else '9fe0e0',g=1.1 if 5.05<t<5.5 else .85,end=6.75)
    return g*ss(3.72,4.0,t)
# ---------------------------------------------------------------- 3/4. planks, then inside
ICE=[(0,'020506'),(.25,'0d2023'),(.55,'3d6567'),(.82,'a3c9c4'),(1,'f4fffa')]
@functools.lru_cache(8)
def chalk(n):
    """verse written by hand-stencil on the boards; n = how many lines are there"""
    pl=I('C_door')[...,:3]; h,w=pl.shape[:2]; M=np.zeros((h,w),F4); 
    for i,(s_,wd) in enumerate((("من امـوت",330),("برودتـك",380),("خليـــه",270),("عالتابـــوت",470))[:n]):
        m=tx(s_,'mi',wd); hh,ww=m.shape; cy=930+i*188; x0,y0=int(500-ww/2),int(cy-hh/2); M[y0:y0+hh,x0:x0+ww]=np.maximum(M[y0:y0+hh,x0:x0+ww],m)
    g=lum(pl); hp=g-blur(g,18); wear=np.clip(.80+hp*4.5,0.15,1); rg=np.random.default_rng(4); nz=cv2.resize(rg.random((h//10,w//10)).astype(F4),(w,h),interpolation=cv2.INTER_CUBIC); wear*=.75+.35*nz
    return M,M*wear
def Cc(t): return Cam(690+30*ss(6.9,10,t),1240,1210,1.10-.03*eo(6.95,7.6,t)+.09*ss(7,10,t),np.radians(-3.2+2.6*ss(6.9,9.9,t)+.35*wob(t,9,.4)),10*wob(t,10),10*wob(t,11),kz=.25,d0=.75,px=90*(t-8.4))
def S_C(t):
    pl=I('C_door')[...,:3]; d=D_('f34a6a19'); T0=[7.05,7.45,7.99,8.43]; n=sum(t>=x-.03 for x in T0)
    c=Cc(t)
    img=pl
    A,w=np.zeros(pl.shape[:2],F4),0
    if n: 
        A0=chalk(n-1)[1] if n>1 else A; A=A0+(chalk(n)[1]-A0)*float(ss(T0[n-1]-.03,T0[n-1]+.14,t))
        img=pl*(1-A[...,None]*.9)+A[...,None]*1.12
    img,dd=shoot(img,c,d); am,_=shoot(A,c,d)
    g=duo(img,ICE,.90,1.55,.05,1.02)
    # a slit of raking light crosses the wood
    sw=lerp(-500,1250,ss(6.9,9.9,t)); band=np.exp(-((X*.94+Y*.34-sw-430)/330)**2); band2=np.exp(-((X*.94+Y*.34-sw-1050)/120)**2)*.5; li=.22+.88*band+band2
    g=g*li[...,None]*1.08; g+= (am*(.42+.42*band))[...,None]*hx('dff6f0')*.5
    cr,_=c.fwd(877,1240,.6); crack=np.exp(-np.abs(X-cr-(Y-H/2)*np.tan(-c.rot))/3.2)*ss(8.6,10.0,t)*(.35+.65*(.5+.5*np.sin(Y*.021+t*1.3)*np.sin(Y*.0073))); g=screen(g,crack[...,None]*hx('ff9a55')*.55); g=screen(g,(np.exp(-((X-cr)/150)**2)*.12*ss(8.6,10,t))[...,None]*hx('ff8a45'))
    dust=vframe(clip('1967',size=(540,960),t0=6,dur=5),(t-7)*18); g=screen(g,(dust*band*.35)[...,None]*hx('bfe3dd')) 
    # breath of frost on "coldness"
    fr=ss(7.45,7.7,t)*(1-ss(8.6,9.6,t)); fx,fy=c.fwd(500,1118,.75); g=screen(g,(blur(smoke(t,t0=3,sp=.4),6)*rad(fx,fy,360,2.)*.42*fr)[...,None]*hx('d8fbff'))
    return g
SAND=[(0,'020405'),(.25,'10201f'),(.55,'4c6b66'),(.8,'b4d0c4'),(1,'fffdf0')]
def doors(t):
    """0 shut .. 1 fully away"""
    if t<11.2: return eio(9.96,10.62,t,2.6)
    return 1-eio(12.02,12.88,t,2.4)
def S_D(t):
    im=I('63aeb3e1')[...,:3]; d=D_('63aeb3e1'); s=1664/390.; fx,fy=175*s,270*s
    c=Cam(740,1230,1330,1.0+.42*eo(9.9,12.9,t,1.5),np.radians(-1.4+1.8*ss(10,12.8,t)+.4*wob(t,13,.4)),12*wob(t,14),12*wob(t,15),kz=.85,d0=.12,px=60*(t-11.3))
    g,dd=shoot(im,c,d); L=lum(g); hot=ss(.80,1.,L)
    lx,ly=c.fwd(fx,fy,.02); g=duo(g,SAND,.88,1.5,.03,1.)
    dark=1-.72*ss(11.6,12.8,t); g=np.clip(g*1.25-.02,0,1)*(.34+1.05*rad(lx,ly+260,900,1.6))[...,None]*dark; g=screen(g,(rad(lx,ly,120,1.6)*.5+rad(lx,ly+60,430,1.2)*.30)[...,None]*hx('ffe9cf'))
    # light shafts through dust
    sm_=blur(smoke(t,t0=8,sp=.5),5); wdg=np.exp(-((X-lx-(Y-ly)*.12)/(90+np.clip(Y-ly,0,None)*.42))**2)*(Y>ly-120); g=screen(g,(sm_*wdg*.30)[...,None]*hx('ffe3c0'))
    g=dof(g,dd,.12,1.9)
    g=words(g,t,[("وبيـدك",10.02),("كـــون",10.39)],lx+8,ly+470,SOLO,-92,glow='ff4a1c',g=1.1,shade=.6,end=11.30); g=words(g,t,[("نعـــش",11.45),("جنازتـي",11.78),("تطبـــگه",12.17)],lx+8,ly+470,SOLO,-92,glow='ff3a1e',g=1.1,shade=.6,end=12.86)
    # the two leaves
    k=doors(t)
    if k<.999:
        first=t<11.2
        if first:                                             # the very boards we were reading part and fly past the lens
            sc=S_C(t); c2=Cc(t); cr,cy_=c2.fwd(877,1240,.6); side=X-cr+(Y-cy_)*np.tan(c2.rot); z=1+1.7*k**1.3; LV=np.zeros((H,W,4),F4)
            for sd in (-1,1):
                m=(side<0) if sd<0 else (side>=0); src=np.dstack([sc*m[...,None],m.astype(F4)]); M=np.array([[z,0,cr-z*cr+sd*k*W*.62],[0,z,cy_-z*cy_]],F4); LV+=cv2.warpAffine(src,M,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)
            LV[...,:3]*=1-.55*k; return over(g,blur(LV,26*np.sin(np.pi*np.clip(k,0,1))))*1.
        pl=I('C_door')[...,:3]; z=1.0+(1.5*k if first else .35*k); c2=Cam(877,1215,1150 if not first else 1210,(1.19 if first else 1.06)*z,c.rot*.5 if not first else np.radians(-.6),0,0); half=.62*W
        off=k*W*(.95 if first else .80); u,v=c2.inv(X,Y,0.); cr,_=c2.fwd(877,1215,0.)
        LV=np.zeros((H,W,4),F4)
        for sd in (-1,1):
            # hinge: far edge recedes -> squeeze horizontally about outer edge
            xo=X-sd*off; uu,vv=c2.inv(xo,Y,0.); m=((uu<877) if sd<0 else (uu>=877)).astype(F4); o=cv2.remap(pl,uu.astype(F4),vv.astype(F4),1,borderMode=cv2.BORDER_REFLECT_101)
            e=np.clip(np.abs(uu-877)/420,0,1); sh=.10+.16*(1-e) ; o=duo(o,ICE,.9,1.5,.05,1.)*sh[...,None]
            rim=np.exp(-np.abs(uu-877)/9)*(.9 if k<.9 else 0)*m; o=o+rim[...,None]*hx('ffd0a0')*.7*(1-ss(12.80,12.90,t))
            LV[...,:3]+=o*m[...,None]; LV[...,3]+=m
        bl=2+26*np.sin(np.pi*np.clip(k,0,1))*(1. if first else .35); 
        if first: LV[...,:3]*=1+1.8*(1-ss(9.95,10.15,t))
        g=over(g,blur(LV,bl))
        if first and t<10.2: g=g*1.
    return g*(1-ss(12.86,12.95,t))
# ---------------------------------------------------------------- 5. she
OL=[(0,'020504'),(.22,'0b1f1e'),(.5,'2f5f5a'),(.78,'93c4b4'),(1,'f3fff0')]
def S_E(t):
    bg=I('E_bg')[...,:3]; w=I('E_w'); d=I('E_bg_d'); q=t-13.55
    c=Cam(1012,1290,1330,1.06+.08*ss(0,3.0,q),np.radians(1.3-1.8*ss(0,3,q)+.3*wob(t,17,.35)),12*wob(t,18),12*wob(t,19),kz=.5,d0=.35,px=62*(q-1.6))
    db=np.minimum(d,.55); b,dd=shoot(bg,c,db); f,_=shoot(pm(w),c,.72); fo=ss(0.0,.75,q)
    b=blur(b,3+10*(1-fo)); g=duo(b,OL,.86,1.75,.06,1.05); g=screen(g*.80,(rad(700,330,760,1.4)*.32)[...,None]*hx('d9f2c4'))
    fog=blur(smoke(t,t0=1,sp=.5),10); g=screen(g,(fog*.34*ss(.35,.8,Y/H))[...,None]*hx('9fcabc'))
    a=f[...,3:]; rgb=duo(f[...,:3]/np.maximum(a,1e-3),OL,.82,1.35,.02,1.); sk=blur(1-a[...,0],10)[...,None]*a; rgb=rgb*.92+sk*hx('cfe9c8')*.35; F_=np.dstack([rgb*a,a[...,0]]); F_=blur(F_,14*(1-fo)+.2); g=over(g,F_)
    # the headstone catches the mark
    hx_,hy_=c.fwd(1418,1150,.42); mk=ss(15.24,15.5,t); g=screen(g,(rad(hx_,hy_,300,1.6)*.20*mk)[...,None]*hx('ff8a4a'))
    g=words(g,t,[("خليلـي",14.10-.30),("دمعتـــك",14.16),("عالگبـــر",14.74),("نيشـــان",15.24)],hx_-14,hy_-60,SOLO,-78,glow='ff4a1e',g=1.0,end=16.40)
    lk=.5+.5*np.sin(t*1.1); g=screen(g,(rad(1130,150,620,1.3)*(.20+.10*lk))[...,None]*hx('f2c98a'))
    return g*ss(13.55,13.95,t)
# ---------------------------------------------------------------- 6. the eyelid
def S_F(t):
    im=I('6436eeda')[...,:3]; d=D_('6436eeda'); s=1664/390.; q=t-16.4
    c=Cam(lerp(960,815,ss(0,2.4,q)),lerp(960,1300,ss(.1,2.2,q)),lerp(900,960,ss(0,2.8,q)),1.,np.radians(-6+4*ss(0,2.9,q)+.25*wob(t,21,.35)),8*wob(t,22),8*wob(t,23),kz=.35,d0=.55,px=-120*(q-1.3))
    g,dd=shoot(im,c,d); l=lum(g)[...,None]; l=np.clip((l-.10)/.84,0,1)**2.15*.88; g=l*np.array([.98,1.0,.97],F4); g=dof(g,dd,.62,1.3)
    # real rain on glass between us and her
    r=vframe(clip('2846',size=(540,960),t0=3,dur=4,crop='606:1080:1180:0'),q*FPS); rr=r-blur(r,14); g=np.clip(g+ (rr*.75)[...,None],0,1)
    L_=[("خـــاف",16.51),("بجفـــن",16.85),("گبـــري",17.19),("دمـــوع",17.53),("ما تلگـــه",17.95)]
    ex_,ey_=c.fwd(640,840,.55); tx_,ty_=c.fwd(530*s*.985,1.0,.5)
    for i,(w,t0) in enumerate(L_):
        t1=L_[i+1][1] if i+1<5 else 19.12
        if t0-.03<=t<t1:
            u,v,rt=[(1010,640,.30),(1000,775,.42),(1000,775,.42),(790,1700,0),(790,1700,0)][i]; x,y=c.fwd(u,v,.55); p=t-t0; a=wordamp(t,t0,t1,.08,.06); m=tx(w,SOLO,-(104 if i<4 else 112)); M=place(m,x,y,.96+.05*eo(0,1.2,p,2),rt+c.rot,9*(1-ss(-.03,.12,p)))[...,None]*a
            inv=np.where(l>.5,0.06,1.); inv=blur(inv[...,0],10)[...,None]; g=g*(1-M)+M*np.array([.97,.99,1.],F4); g=screen(g,blur(M[...,0],22)[...,None]*hx('ff4020')*.75)*(1)
    return g
# ---------------------------------------------------------------- 7. gate, fog, the one who comes from far
MOSS=[(0,'020504'),(.25,'0c2224'),(.55,'3f7478'),(.8,'a4d2cd'),(1,'f2fffb')]
def S_G(t):
    q=t-19.05; bg=I('G_bg')[...,:3]; g_=I('G_gate'); d=I('G_bg_d')*.35
    c=Cam(960,1330,1250,1.0+.10*ss(0,1.,q)+1.1*ei(19.45,20.35,t,2.4),np.radians(1.5-1.5*ss(0,1.2,q)+.3*wob(t,25,.4)),10*wob(t,26),10*wob(t,27),kz=.6,d0=.1)
    b,dd=shoot(bg,c,d); g=duo(blur(b,2.5),MOSS,.9,1.0,.02,.72)*.95
    fog=blur(smoke(t,t0=2,sp=.8),12); fk=ss(19.5,20.25,t); g=screen(g,(fog*(.35+.3*fk)*ss(.25,.7,Y/H))[...,None]*hx('bfe0dc')); g=lerp(g,np.ones_like(g)*hx('cfe6e2')*.92,fk*.95)
    op=eio(19.15,20.3,t,2.2); gz=c.zoom*(1+.25*op+1.6*ei(19.5,20.4,t,2)); 
    for sd,(u0,u1) in ((-1,(0,850)),(1,(850,1664))):
        cg=Cam(960,1330,1250,gz,c.rot,c.tx+sd*(op*800-215),c.ty); o,_=shoot(pm(g_),cg,0.,border=cv2.BORDER_REPLICATE); u,_v=cg.inv(X,Y,0.); o=o*((u>=u0)&(u<u1))[...,None]; a=o[...,3:]; rgb=duo(o[...,:3]/np.maximum(a,1e-3),MOSS,.80,1.35,.02,.95)*.62; g=over(g,blur(np.dstack([rgb*a,a[...,0]]),1.2+20*op))
    x,y=c.fwd(950,1130,.1)
    return words(g,t,[("خـــاف",19.25)],x,y,SOLO,-88,glow='ff5a2a',end=19.70)
def S_P(t):
    bg=I('P_bg')[...,:3]; d=I('P_bg_d'); s=1536/326.; q=t-19.9
    fx,fy=(567-392)*s,312*s
    c=Cam(800,1420,1440,1.02+.13*ss(0,2.7,q),np.radians(-.8+1.2*ss(0,2.6,q)+.25*wob(t,29,.35)),10*wob(t,30),10*wob(t,31),kz=.5,d0=.05,px=90*(q-1.2))
    b,dd=shoot(bg,c,d); 
    red=np.clip((b[...,2]-np.maximum(b[...,1],b[...,0]))*3.2-.25,0,1); ffx,ffy=c.fwd(fx,fy,.05); red*=rad(ffx,ffy,70,4)
    # a whole day passes while the figure is still far
    day=1-ss(19.9,21.6,t)*.80; g=duo(b,MOSS,.92,1.35,.02,1.02); sk=(Y<ffy-20)
    fog=blur(smoke(t,t0=4,sp=1.0),14); g=screen(g,(fog*np.exp(-((Y-ffy)/280)**2)*.42)[...,None]*hx('cfe9e6'))
    cl=blur(vframe(clip('1766',size=(540,960),t0=0,dur=13,crop='607:1080:650:0'),(t-19.9)*130),3); cm=(cl-.5)*.55*(1-ss(ffy-330,ffy-60,Y)); g=np.clip(g*(1+cm[...,None]*.9),0,1.2)
    g=g*lerp(hx('2f6a78')*.62+.02,np.ones(3,F4),day); g=g*(1-red[...,None]*.9)+red[...,None]*hx('ff2a12')*.95
    # lantern far away once night falls
    nt=ss(20.7,21.5,t); g=screen(g,(rad(ffx+13,ffy+9,11,1.8)*1.1+rad(ffx+13,ffy+9,150,1.1)*.34)[...,None]*hx('ff9a4a')*nt)
    for n,dep,bl in (('P_po',.45,2.),('P_br',.8,5.)):
        o,_=shoot(pm(I(n)),c,dep,border=cv2.BORDER_CONSTANT); a=o[...,3:]; rgb=duo(o[...,:3]/np.maximum(a,1e-3),MOSS,.95,1.3)*.5*lerp(.35,1,day); g=over(g,blur(np.dstack([rgb*a,a[...,0]]),bl))
    g=words(g,t,[("وتزورنــي",20.25)],540,ffy-150,SOLO,-88,glow='ff5a2a',end=20.86)
    if t>=20.86: p=t-20.89; m=tx("من ابعيـــد",SOLO,-lerp(74,60,ss(0,1.2,p))) if False else tx("من ابعيـــد",SOLO,-80); a=wordamp(t,20.89,22.2,.12,.12); g=glowword(g,place(m,ffx,ffy-118,lerp(1.0,.80,eo(0,1.2,p,2)),0,8*(1-ss(-.03,.14,p))),glow='ff5a2a',a=a)
    return lerp(np.ones_like(g)*hx('cfe6e2')*.92,g,ss(19.95,20.32,t))
# ---------------------------------------------------------------- 8. the place, and the heat
def heat(t): return ss(23.25,23.62,t)
def S_K(t):
    im=I('K_bg')[...,:3].copy(); d=I('K_bg_d').copy(); s=1664/390.; q=t-22.05
    c=Cam(815,1225,1330,1.03+.14*ss(0,1.8,q),np.radians(-1.6+1.8*ss(0,1.8,q)+.25*wob(t,33,.35)),9*wob(t,34),9*wob(t,35),kz=.6,d0=.3,px=130*(q-.9))
    d=np.minimum(d,.62); b,dd=shoot(im,c,d); g=duo(b,MOSS,.92,1.25,.02,1.0)*lerp(.62,.42,heat(t))
    fx,fy=c.fwd(760,1810,.5); h=heat(t); fl=1+.08*np.sin(t*23)*np.sin(t*7.1); wl=lum(b)[...,None]*hx('ff8436')*2.0; g=screen(g,np.clip(wl*(rad(fx,fy,620,1.35)*h*fl)[...,None],0,1)); g=screen(g,(rad(fx,fy,420,1.1)*.45*h*fl)[...,None]*hx('ff6a20'))
    fog=blur(smoke(t,t0=6,sp=.5),12); g=screen(g,(fog*.26*ss(.4,.85,Y/H))[...,None]*lerp(hx('8fc4c4'),hx('ff9a60'),.6*h)); g=dof(g,dd,.32,2.2)
    fp,_=shoot(pm(I('K_fp')),c,.95); a=fp[...,3:]; rgb=duo(fp[...,:3]/np.maximum(a,1e-3),MOSS,.95,1.2)*.35; g=over(g,blur(np.dstack([rgb*a,a[...,0]]),16))
    x,y=c.fwd(740,960,.33)
    return words(g,t,[("تدليـــك",22.26),("بمكانـي",22.80),("حـــرورة",23.30)],x,y,SOLO,-92,glow='ff5a2a' if t<23.25 else 'ff3a0a',g=.9 if t<23.25 else 1.5,end=23.76)
def S_H(t):
    """the last word, alone with one flame. then the breath takes it."""
    q=t-23.76; g=np.zeros((H,W,3),F4); out=25.72; lv=(1-ss(out,out+.10,t))
    if lv>0:
        cl=clip('3458',size=(540,960),t0=0,dur=6,gray=False); f=vframe(cl,q*FPS*.9); z=1.25; M=np.array([[z,0,W/2-z*540],[0,z,1440-z*1050]],F4); f=cv2.warpAffine(f,M,(W,H),flags=1); g=np.clip(f*1.1-.02,0,1)*lv*(1+.05*np.sin(t*21)); g=screen(g,(rad(540,1360,520,1.1)*.20*lv)[...,None]*hx('ff6a24'))
    if t>out: 
        sm_=vframe(clip('1967',size=(540,960),t0=2,dur=6,crop='607:1080:300:0'),(t-out)*26); sm_=np.clip(sm_*1.5-.05,0,1); en=ss(out,out+.5,t)*(1-ss(28.2,29.4,t)*.75); g=screen(g,(sm_*en*.55)[...,None]*hx('b9d6d4'))
    if t<out+.35:
        a=ss(23.76,23.86,t)*(1-ss(out,out+.3,t)); m=tx("الشهـــگة",SOLO,-118); k=1+.6*np.exp(-q*5)
        g=glowword(g,place(m,540,880-10*q,.97+.07*eo(0,2,q,2),0,8*(1-ss(0,.12,q))+10*ss(out,out+.3,t)),glow='ff3a10',g=1.15*k,a=a,r=(6,26,90))
    return g
# ---------------------------------------------------------------- 9. him
@functools.lru_cache(1)
def poet():
    a=cv2.imread(P+'pl/poet.png',-1).astype(F4)/255; return a
def S_Z(t):
    g=S_H(t); q=t-26.7
    if q>-.2:
        p=poet(); h,w=p.shape[:2]; z=(600/w)*(1.0+.05*ss(0,4,q)); M=np.array([[z,0,540-z*w/2+6*wob(t,37,.3)],[0,z,955-z*h/2+6*wob(t,38,.3)]],F4); o=cv2.warpAffine(pm(p),M,(W,H),flags=cv2.INTER_CUBIC); k=ss(26.6,27.7,t); a=np.clip(o[...,3:],0,1); l=lum(o[...,:3])[...,None]; l=l+.55*l*(1-l)*ss(1130,1230,Y)[...,None]; rgb=np.clip(l*1.0,0,1)*hx('d9ece8'); fade=((1-ss(1215,1325,Y+.0002*(X-540)**2))*(1-ss(205,292,np.abs(X-540))))[...,None]
        g=g*(1-a*k*fade)+rgb*k*fade; g=screen(g,(rad(540,1010,640,1.4)*.07*k)[...,None]*hx('5f9a9c'))
        if t>27.35:
            j=int((t-27.35)*FPS)//3; fn=MORPH[(j*5+1)%len(MORPH)] if j<7 else SOLO; m=tx("علي رشم",fn,300); g=glowword(g,place(m,540,1410),glow='ff4a1c',g=.8,a=ss(27.35,27.45,t))
        if t>28.0: g=glowword(g,place(tx("١٩٨٨ — ٢٠١٤",'NotoNaskh',170),540,1520),col='a9c6c4',glow='2f5a5a',g=.3,a=ss(28.0,28.6,t)*.8)
    return g*(1-ss(30.2,30.85,t))
# ---------------------------------------------------------------- edit
def glitch(img,k,t):
    """channel tear + slipped blocks, a few frames only"""
    if k<=.02: return img
    r=np.random.default_rng(int(t*FPS)); o=img.copy(); s=int(46*k); o[...,2]=np.roll(img[...,2],s,1); o[...,0]=np.roll(img[...,0],-s,1)
    for _ in range(int(9*k)): y=r.integers(0,H-80); h=r.integers(10,90); o[y:y+h]=np.roll(o[y:y+h],int(r.normal(0,110*k)),1)
    return o
def fast(t):
    for a,b in ((3.02,3.78),(6.70,6.97),(9.99,10.6),(12.2,12.8),(19.4,20.1)):
        if a<=t<b: return 3
    return 1
def frame(t):
    n=fast(t); g=0
    for i in range(n): x,jit=core(t+i*.6/n/FPS); g=g+x/n
    if t<3.98 and n>1: pass
    dk=t>23.76; g=finish(g,t,vig=.5,jit=jit,grain=.020 if dk else .027,edge=0 if dk else 1.); return g
def core(t):
    jit=0
    if t<3.72: g=S_A(t)
    elif t<4.0: 
        a=S_A(t); b=S_B(t); k=ss(3.72,3.98,t); s=1664/390.; g=screen(a*(1-k),b)
    elif t<6.96: g=S_B(t)
    elif t<9.97: g=S_C(t)
    elif t<13.55: g=S_D(t)
    elif t<16.42: g=S_E(t)
    elif t<19.12: g=S_F(t)
    elif t<20.32:
        g=S_G(t) 
        if t>19.95: k=ss(19.98,20.3,t); g=lerp(g,S_P(t),k)
        elif t>=19.68: p=S_P(t); 
        if 19.66<=t<20.26: g=words(g,t,[("يمـر وكـت",19.70)],540,960-150,SOLO,-88,glow='ff5a2a',end=20.25)
    elif t<22.12: g=S_P(t)
    elif t<23.76: g=S_K(t)
    elif t<26.4: g=S_H(t)
    else: g=S_Z(t)
    for a,p,dc in ((4.49,1.0,16),(6.96,.9,14),(16.42,.55,18),(19.12,.45,18),(23.30,.35,20)):
        if a<=t<a+.3: g=glitch(g,p*np.exp(-(t-a)*dc),t); jit+=5*p*np.exp(-(t-a)*8)
    # warm leak rolls over the hard cuts
    for a,p in ((6.96,.28),(16.42,.0),(22.12,.45)):
        q=abs(t-a-.03)
        if q<.22: k=p*(1-q/.22)**1.5; g=screen(g,(rad(lerp(-200,900,(t-a)/.4+.5),500,700,1.3)*k)[...,None]*hx('ffb070'))
    return g,jit
if __name__=='__main__':
    import sys
    m=sys.argv[1]
    if m=='s':     # sheet of times
        o=sys.argv[2]; T=[float(x) for x in sys.argv[3].split(',')]; wd=int(sys.argv[4]) if len(sys.argv)>4 else 270; from multiprocessing import Pool
        with Pool(4) as p: R=p.map(__import__('film').small,[(x,wd) for x in T],1)
        n=min(len(R),int(1960//(wd+4))); R+= [R[0]*0]*((-len(R))%n); cv2.imwrite(o,np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]))
    if m=='r':
        out,k,n=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); a,b=(int(x) for x in sys.argv[5].split('-')) if len(sys.argv)>5 else (0,int(DUR*FPS))
        for f in range(a,b):
            if (f//6)%n==k: cv2.imwrite(f'{out}/{f:05d}.png',u8(frame(f/FPS)),[cv2.IMWRITE_PNG_COMPRESSION,1])
def small(a):
    t,w=a; i=u8(frame(t)); i=cv2.resize(i,(w,int(w*H/W)),interpolation=cv2.INTER_AREA); cv2.putText(i,f'{t:.2f}',(5,16),0,.45,(0,230,255),1,cv2.LINE_AA); return np.pad(i,((2,2),(2,2),(0,0)))

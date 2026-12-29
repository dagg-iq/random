from eng import *
from fx import *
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
def sm5(x): x=float(np.clip(x,0,1)); return x**3*(x*(6*x-15)+10)
def push(t):
    """distance travelled toward the house. one curve from the first frame to the rooftop: creep, a breath back, then through"""
    return .068*ss(0,3.0,t)+.0*t-.020*np.exp(-((t-2.78)/.16)**2)+1.50*sm5((t-2.62)/1.74)
def pz(D,p): return D/max(D-p,.02)
DN=12.; PE=.068+1.50
def zN(t): return pz(DN,push(t))/pz(DN,PE)
def hinge(t):
    """latch gives, leaves are thrown open, strike the wall and come back a little"""
    if t<2.90: return .05
    if t<3.22: x=(t-2.90)/.32; return .05+(np.pi*.97-.05)*(x*x*(1.9-.9*x))
    q=t-3.22; return np.pi*.97-.30*abs(np.sin(q*15))*np.exp(-q*7)
def S_A(t):
    wall,lf,rt=A_pl(); s=1664/390.; wd=I('A_dep'); p=push(t); zw=pz(1.,p) if p<.97 else 99; go=ss(2.9,3.6,t)
    bank=np.radians(-2.2+2.6*ss(0,3.4,t)+1.5*np.sin(np.pi*np.clip((t-2.9)/1.3,0,1))+.5*wob(t,1,.4)); hit=np.exp(-max(0,t-3.22)*13)*(t>=3.22); sx,sy=12*wob(t,2)*(1+go),14*wob(t,3)*(1+go)+hit*4*np.sin((t-3.22)*55)
    wx,wy=145.5*s,296*s; k=ss(2.2,3.42,t); cx=lerp(842,wx,k); cy=lerp(1262,wy,k); g=np.zeros((H,W,3),F4)
    # ---- what is beyond: the dark room, dust in it, and the night growing at the far end
    zn=zN(t); far=ss(3.05,3.75,t)
    if far>0:
        n_=S_B(t,zn,False); hole=np.exp(-((np.hypot((X-W/2)/(W*.62),(Y-H*.5)/(H*.56)))/max(.05,lerp(.42,2.3,ss(3.2,4.0,t))))**3.2); g=n_*(hole*far)[...,None]
    lit=lampi(t); air=blur(smoke(t,t0=5),16); g=screen(g,(air*.12*go*(1-ss(3.7,4.0,t)))[...,None]*hx('7fb4b8'))
    if t>2.9: g=dust3d(g,p,t,ss(2.95,3.25,t)*(1-ss(3.85,4.2,t)),'ffd2a0')
    if zw<4.6:
        c=Cam(cx,cy,1385,zw,bank,sx,sy,kz=.50+.75*ss(.25,.7,p),d0=.13,px=-26*(t-1.8))
        room=g; u,v,d=grid(c,wd,2); img=np.maximum(cv2.remap(wall,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),0); w_=duo(img,TEAL,.93,1.45,.02,.92)*.80
        z=c.zoom; e=.8/z; ins=ss(101.5*s-3,101.5*s+3,u)*(1-ss(194*s-3,194*s+3,u))*ss(170*s-3,170*s+3,v)*(1-ss(426*s-3,426*s+3,v)); op=ss(2.96,3.1,t)
        dpt=np.clip(np.minimum(np.minimum(u-101*s,194*s-u),v-170*s)/40,0,1)                                   # reveal of the wall: darkest right behind the frame
        w_=w_*(1-ins[...,None])+(room*(.35+.65*dpt[...,None])+hx('04090a')*.6)*ins[...,None]
        top=1-ss(92*s,152*s,v); w_*=(1-.93*top)[...,None]
        lx,ly=c.fwd(313*s,264*s,.20); warm=rad(lx,ly,520*z,1.35)*lit; w_=screen(w_,np.clip(lum(img)[...,None]*hx('ff9a4a')*1.65*warm[...,None],0,1)*.75*(1-ins[...,None]))
        g=w_; th=hinge(t); mt=np.zeros((H,W),F4); LT=np.zeros((int(269*s),int(108*s)),F4); L_=[("من عدها",1.32),("وعرفت",1.77),("بنشـغة",2.19),("المكتـــول",2.65)]; red=0.
        for i,(w,t0) in enumerate(L_):
            t1=L_[i+1][1] if i+1<len(L_) else 2.94
            if t0-.04<=t<t1-.02:
                f=int((t-t0+.04)*FPS); j_=f//3; nM=len(MORPH); last=i==3; fn=MORPH[(i*3+j_)%nM] if (j_<2 if last else True) else SOLO
                m=tx(w.replace('ـ','') if fn in('ArefRuqaa','Rakkas') else w,fn,int([330,290,300,395][i]*(.78 if fn in('ArefRuqaa','Rakkas') and i>1 else 1))); hh,ww=m.shape; x0,y0=(LT.shape[1]-ww)//2,int(.50*LT.shape[0]-hh/2); q0=max(0,-x0); m_=m[:,q0:q0+LT.shape[1]]; x0=max(0,x0); LT[y0:y0+hh,x0:x0+m_.shape[1]]=m_*ss(-.04,.05,t-t0)*(1-ss(2.86,2.93,t)); red=ss(2.65,2.8,t) if last else 0.
        for L,hx_,sd,ww_ in ((lf,91*s,1,54*s),(rt,199*s,-1,54*s)):
            hw_=LT.shape[1]//2; wq=cv2.resize(LT[:,:hw_] if sd>0 else LT[:,hw_:],(L.shape[1],L.shape[0]),interpolation=cv2.INTER_AREA)
            q=leaf(np.dstack([L,wq]),hx_,161*s,430*s,ww_,th if sd>0 else min(np.pi*.985,th*1.03),sd,c,.17)
            if q is not None:
                al=blur(q[...,4],1.); wm=q[...,3]; rgb=duo(q[...,:3]/np.maximum(q[...,4:],1e-3),TEAL,.95,1.15,.0,.75)*.62; wl_=.72+.55*np.clip(lum(rgb)*3,0,1); mt=np.maximum(mt,wm*wl_)
                rgb=screen(rgb,np.clip(lum(rgb)[...,None]*hx('ff9a4a')*2.*warm[...,None],0,1)*.35)
                sd_=blur(np.roll(al,int(10*z),1),9*min(z,3))*(1-al); g=g*(1-.55*sd_)[...,None]; g=g*(1-al[...,None])+rgb*al[...,None]
        k_=np.clip(mt,0,1)[...,None]; g=screen(g,blur(mt,15)[...,None]*lerp(hx('bff4ee')*.45,hx('ff3214')*1.3,red)); g=g*(1-k_)+lerp(hx('f3fffb'),hx('ffd9c8'),red)*k_
    # ---- the word stays where it was said, hanging in the room; we travel up to it and through
    if t>2.80:                                                            # it hangs on nothing, so nothing shakes it: one steady line to the lens
        Dw=1.62; T0=2.84; a=float(ss(2.82,2.89,t)*(1-ss(3.84,4.02,t))); zk=pz(Dw,p)/pz(Dw,push(T0))*pz(1.,push(T0))
        if a>0 and zk<14:
            mm=tx('المكتـــول',SOLO,395*1080/1385*2); wc=Cam(cx,cy,1385,zw if zw<90 else 1.,bank,12*wob(t,2)*(1+go),14*wob(t,3)*(1+go),kz=.50,d0=.13,px=-26*(t-1.8)); e=1-sm5((t-T0)/.62)
            if e>0: ax,ay=wc.fwd(145*s,295.5*s,.17)
            else: ax,ay=W/2,H/2
            px_=lerp(W/2,ax,e); py_=lerp(H/2,ay,e)
            M=place(mm,px_,py_,zk/2,-.0044*(1-sm5((t-T0)/.55)),0); far_=ss(3.0,3.4,t); M=blur(M,14*ss(3.62,3.95,t)); g=screen(g,(blur(M,16)*1.0+blur(M,60)*.8*far_)[...,None]*hx('ff3214')*1.1*a); K_=np.clip(M*a,0,1)[...,None]; g=g*(1-K_)+hx('ffd9c8')*K_
    # ---- lamp: nearest thing in the street, first to slide past the lens
    zl=pz(.70,p) if p<.66 else 99; lo=float(1-ss(1.5,3.4,zl))
    if zl<9:
        lc=Cam(cx,cy,1385,zl*.985,bank,sx,sy,kz=.55,d0=.55,px=-26*(t-1.8)); z=zl
        lp,_=shoot(pm(I('A_lamp')),lc,.55,border=cv2.BORDER_CONSTANT); a=lp[...,3:]; rgb=duo(lp[...,:3]/np.maximum(a,1e-3),TEAL,.95,1.2,0,.9)*.55; gx,gy=lc.fwd(313*s,264*s,.55); gl=rad(gx,gy,46*z,2.4,.8)*lit; rgb=rgb+gl[...,None]*hx('ffc27a')*1.5; g=over(g,blur(np.dstack([rgb*a,a[...,0]]),3+7*(z-1)))
        if gx<W+600*z: g=screen(g,(rad(gx,gy,60*z,1.6)*.85)[...,None]*hx('ffb061')*lit*lo); g=screen(g,(rad(gx,gy,330*min(z,1.8),1.1)*.34)[...,None]*hx('ff8a3c')*lit*lo)
    fog=blur(smoke(t,t0=3),12); g=screen(g,(fog*.10*(.4+Y/H)*(1-ss(3.7,4.0,t)))[...,None]*hx('8fc9c9')) 
    return g*ss(-.07,.06,t)
def lampi(t):
    if t<.20: return 0.
    q=t-.20; fl=[(0,.9),(.05,.1),(.13,.8),(.17,.0),(.38,.0),(.40,.65),(.45,.3),(.52,1)]
    v=np.interp(q,[a for a,_ in fl],[b for _,b in fl]); return float(v*(1+.05*np.sin(t*31)*np.sin(t*11.3)))
# ---------------------------------------------------------------- 2. the man above the city
NIGHT=[(0,'010305'),(.18,'071a22'),(.45,'22525c'),(.75,'86bdbd'),(1,'f2fff8')]
@functools.lru_cache(1)
def man():
    """premultiplied: cloth detail, alpha, inflated normals"""
    a=I('B2_man')[...,3]; L=lum(I('B2_man')[...,:3])*1.; d=cv2.distanceTransform((a>.5).astype('u1'),cv2.DIST_L2,5); R=70.; q=np.clip(d/R,0,1); h=blur(np.sqrt(1-(1-q)**2).astype(F4),5)*R*.55
    f=blur(L,1.); f=(f-blur(f,26))*7; f=blur(f,1.2); nx=-cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8-cv2.Sobel(f,cv2.CV_32F,1,0,ksize=5)/20; ny=-cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
    det=np.clip(blur(L,.9)*2.2/.16,0,2.2); return np.dstack([det*a,nx*a,ny*a,a]).astype(F4)
def zB(t): return 1.
def S_B(t,zs=1.,txt=True):
    bg=I('B3_bg')[...,:3]; d=I('B3_bg_d'); q=t-3.75
    c=Cam(768,1330,1420,(1.05+.09*eo(0,3.3,q,2)+1.5*ei(6.62,7.02,t,3))*zs,np.radians(1.6-2.6*ss(-.4,3.2,q)+.5*wob(t,5,.4)),16*wob(t,6),14*wob(t,7),kz=.55,d0=.22,px=105*(q-1.6))
    rec=np.exp(-max(0,t-4.49)*7)*(t>=4.49); c.ty+=rec*26*np.cos((t-4.49)*34); c.rot+=np.radians(rec*.9*np.sin((t-4.49)*30))
    cb=Cam(c.cx+170,c.cy,c.w,c.zoom,c.rot,c.tx,c.ty,c.kz,c.d0,c.px); b,dd=shoot(bg,cb,d); fz=.205
    # he is alive: weight shifts, chest fills, cloth stirs. the feet never move
    u,v=c.inv(X,Y,fz); up=np.clip((1545-v)/700,0,1); br=np.sin(t*1.9); u2=u-(7*np.sin(t*.9+.6)+2.5*np.sin(t*2.1))*up**1.6-(u-768)*.010*br*np.exp(-((v-1090)/110)**2); v2=v+2.2*br*up
    hem=np.exp(-((v-1190)/120)**2)*np.clip(np.abs(u-768)/80,0,1); u2=u2+hem*2.6*np.sin(v*.045-t*7.5)*np.sin(t*2.3+v*.01)
    m=cv2.remap(man(),u2.astype(F4),v2.astype(F4),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); a=ss(.22,.96,np.clip(m[...,3],0,1)).astype(F4); A=a[...,None]; det,nx,ny=(m[...,i]/np.maximum(m[...,3],.02) for i in range(3))
    sky=1-ss(.02,.10,dd); fl=0
    for a_,p,dur in ((4.10,.35,14),(4.49,1.,8),(4.60,.7,10),(4.78,.45,12),(5.9,.3,12),(6.25,.4,11)): fl+=p*np.exp(-max(0,t-a_)*dur)*(t>=a_)
    hw=ss(5.05,5.45,t)*(1-.35*ss(5.6,6.6,t)); hx0,hy0=c.fwd(1050,1185,0.); ho=rad(hx0,hy0,620,1.5,1.7)
    g=duo(b,NIGHT,.93,1.05,.0,.95)*.82
    # his shadow falls toward us down the roof, because the light is behind him
    fx_,fy_=c.fwd(768,1540,fz); k=c.zoom*W/c.w; sy=np.clip((Y-fy_)/(560*k),0,1.4); sh=np.exp(-((X-fx_+ (Y-fy_)*.10*(1+hw))/((95+150*sy)*k))**2)*ss(fy_-40*k,fy_+30*k,Y)*np.exp(-sy*1.7); g=g*(1-(.50+.22*min(1,fl))*blur(sh.astype(F4),7))[...,None]
    g=screen(g,(ho*fl*.75)[...,None]*hx('ffd2a0')*sky[...,None]); g=screen(g,(ho*hw*.62)[...,None]*hx('ff3a10')); g=g*(1+.5*fl*ho[...,None])
    warm=lum(b)[...,None]*hx('ff7a3a')*1.3*hw*rad(hx0,hy0,900,1.4)[...,None]; g=screen(g,np.clip(warm,0,1)*.6)
    fogm=blur(smoke(t,t0=5),9); fog=fogm*np.exp(-((Y-hy0-60)/250)**2)*.30; g=screen(g,fog[...,None]*lerp(hx('6fb0b4'),hx('ff7a48'),.55*hw))
    # light on cloth: sky from above, the burning horizon wraps both flanks, the word lights his back
    px,py=c.fwd(768,1040,.24); nl=np.sqrt(nx*nx+ny*ny+1); nx,ny,nn=nx/nl,ny/nl,1/nl; edge=np.clip(1-nn,0,1)*(.30+.70*ss(.12,.55,up)); on=wordlight(t)
    rim=edge**1.9*np.clip(.35+nx*1.0+.15,0,1.5)*(.25+.75*det)*.8; riml=edge**1.9*np.clip(.35-nx,0,1.5)*(.25+.75*det)*.8
    lit=det[...,None]*(hx('1c4048')*(.17+.22*np.clip(-ny,0,1))[...,None]); lit=lit+rim[...,None]*(hx('b8e0dc')*.34+hx('ffc890')*1.3*fl+hx('ff5a24')*1.0*hw)+riml[...,None]*(hx('a4d4d4')*.26+hx('ffc890')*.7*fl+hx('ff6a34')*.45*hw)
    lx_,ly_=(px-X)/(250*k),(py+10-Y)/(250*k); r2=lx_*lx_+ly_*ly_; wl=(np.clip(nn*.75+nx*lx_*.5+ny*ly_*.5,0,1)/(1+3.2*r2)**1.5)*det; lit=lit+wl[...,None]*on[0]*on[1]*.50
    wrap=np.clip(blur(1-a,3.2*k)*a*1.35-.08,0,1)[...,None]; lit=lit*(1-wrap*.2)+blur(g,7)*wrap*.22                                             # the bright sky eats into his outline
    g=g*(1-A)+np.clip(lit,0,1.2)*A
    low=fogm*np.exp(-((Y-fy_+10*k)/(110*k))**2)*.24; g=screen(g,low[...,None]*lerp(hx('6fb0b4'),hx('ff7a48'),.5*hw))                      # haze passes in front of his feet as well
    ro=np.clip(lum(b)*2.6,0,1)*ss(fy_-150*k,fy_+60*k,Y)*rad(px,fy_+150*k,430*k,1.3); g=screen(g,ro[...,None]*on[0]*on[1]*.30)
    if txt: g=typeB(g,t,px,py,hx0,hy0)
    return g
def wordlight(t):
    if t<4.02: return hx('9fe0e0'),0.
    if t<4.47: return hx('9fe0e0'),.34*float(ss(4.02,4.12,t))
    if t<5.08: return hx('ff5a2a'),1.0+1.6*np.exp(-(t-4.49)*8)*(t>=4.49)
    return hx('ff5316'),(1.35+.18*np.sin(t*27)*np.sin(t*9.7))*float(1-ss(6.55,6.8,t))*float(1-.45*ss(5.6,6.5,t))
def spring(q,f=26,d=9): return 1-np.exp(-q*d)*np.cos(q*f) if q>0 else 0.
def typeB(g,t,px,py,hx0,hy0):
    if 4.03<=t<4.50:                                                     # cold, then blown apart by what is coming
        q=t-4.05; m=tx("وشتعـوف",SOLO,-92); k=ss(4.40,4.49,t); M=place(m,px,py,.965+.05*eo(0,1.2,q,2),0,9*(1-ss(-.03,.13,q)))
        if k>0: n=nz(X*2.6,Y*2.6,50); M=cv2.remap(M,(X+(n-.5)*150*k+90*k*k).astype(F4),(Y+(nz(X*2.6,Y*2.6,51)-.5)*90*k).astype(F4),1)*ss(k*.9,k*.9+.25,n+.12)
        g=glowword(g,M,glow='9fe0e0',a=float(ss(4.03,4.12,t)*(1-k*.6)))
    if 4.36<=t<4.49:                                                     # the round itself: out of the horizon, straight at us
        k=ei(4.36,4.49,t,2.2); f=lambda e:(lerp(hx0,px,e),lerp(hy0-30,py,e)); L=np.zeros((H,W),F4); p1,p0=f(k),f(max(0,k-.30)); cv2.line(L,tuple(int(z*8) for z in p0),tuple(int(z*8) for z in p1),1.,int(2+5*k),cv2.LINE_AA,3); g=screen(g,(blur(L,1.2)*1.3)[...,None]*hx('fff2d8')+(blur(L,14)*5)[...,None]*hx('ff9a40'))
    if 4.47<=t<5.13:
        q=t-4.47; m=tx("الرصـــاصة",SOLO,-104); s=.30+.72*spring(q,24,13); M=np.zeros((H,W),F4); e=float(np.exp(-q*22))
        for i in range(6): M+=place(m,lerp(hx0,px,min(1,s)) if q<.04 else px,py,s*(1-e*.55*i/5))*((1-i/7) if e>.03 else (i==0))/(1 if e<=.03 else 2.6)
        M=np.clip(M,0,1); a=float(ss(4.47,4.50,t)*(1-ss(5.05,5.13,t))); g=glowword(g,M,glow='ff3a1e',g=.95+1.6*np.exp(-q*7),a=a)
        r_=60+1500*q; ring=np.exp(-((np.sqrt((X-px)**2+(Y-py)**2)-r_)/(16+60*q))**2)*np.exp(-q*11); dx=(X-px)/np.maximum(np.hypot(X-px,Y-py),1); dy=(Y-py)/np.maximum(np.hypot(X-px,Y-py),1); 
        if q<.35: g=cv2.remap(g,(X-dx*ring*46).astype(F4),(Y-dy*ring*46).astype(F4),1,borderMode=cv2.BORDER_REPLICATE)
        g=sparks(g,t,4.485,px,py,90,3)
    if 5.05<=t<6.85:                                                     # and what stays is the heat
        second=t>=5.49; w,t0,end=("بالتفـــگة",5.49,6.80) if second else ("حـــروة",5.11,5.51); q=t-t0; m=tx(w,SOLO,-108); k=lerp(1.,.30,ss(5.75,6.6,t)) if second else ss(5.05,5.22,t); a=float(ss(t0-.05,t0+.06,t)*(1-ss(end-.10,end,t)))
        M=place(m,px,py,.97+.05*eo(0,1.4,q,2),0,5*(1-ss(-.04,.08,q))); g=burn(g,M,t,float(k),a)
        g=embers(g,t,5.12,(px-190,py-40,px+190,py+20),60,8,rate=1.3,up=260,life=1.0)
        if second:                                                       # barrel smoke
            sm_=vframe(clip('1967',size=(540,960),t0=3,dur=5,crop='607:1080:300:0'),(t-5.4)*26); g=screen(g,(np.clip(sm_*1.3-.05,0,1)*np.exp(-((X-px)/230)**2)*np.exp(-((Y-py+230)/230)**2)*.30*ss(5.6,6.1,t)*(1-ss(6.6,6.85,t)))[...,None]*hx('ffb48a'))
    return g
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
    im=I('F2')[...,:3]; d=D_('6436eeda'); s=1664/390.; q=t-16.4
    c=Cam(lerp(960,815,ss(0,2.4,q)),lerp(960,1300,ss(.1,2.2,q)),lerp(900,960,ss(0,2.8,q)),1.,np.radians(-6+4*ss(0,2.9,q)+.25*wob(t,21,.35)),8*wob(t,22),8*wob(t,23),kz=.35,d0=.55,px=-120*(q-1.3))
    g,dd=shoot(im,c,d); l=lum(g)[...,None]; l=np.clip((l-.10)/.84,0,1)**2.15*.88; g=l*np.array([.98,1.0,.97],F4); g=dof(g,dd,.62,1.3)
    # real rain on glass between us and her
    r=vframe(clip('2846',size=(540,960),t0=3,dur=4,crop='606:1080:1180:0'),q*FPS); rr=r-blur(r,14)
    ws,(S_,x0,y0)=water_pl(); u,v,_=grid(c,d,2); Ht=np.zeros((H,W),F4); mu,mv=((u-x0)*S_).astype(F4),((v-y0)*S_).astype(F4)
    for i,(w,t0,_,_,_) in enumerate(WATER):
        if t<t0-.10: continue
        dr=float(ss(18.32+.05*i,18.98+.03*i,t)); p=float(ss(t0-.12,t0+.20,t))*(1-.98*dr); hh=pour(ws[i],p,i)*(1-dr**4)          # and then they are not there to be found: beads again, smaller, gone
        if dr>0: hh=cv2.warpAffine(hh.astype(F4),np.array([[1,0,0],[0,1,26*dr*dr]],F4),(hh.shape[1],hh.shape[0]))
        Ht=np.maximum(Ht,cv2.remap(hh,mu,mv,1,borderValue=0))
    g=np.clip(g+(rr*.75*(1-.92*np.clip(blur(Ht,26)*3,0,1)))[...,None],0,1)            # rain on the glass keeps clear of the verse
    if Ht.max()>.02: g=g*(1-.30*np.clip(blur(Ht,30)*2.4,0,1))[...,None]; g=wet(g,Ht,1.,.10)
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
@functools.lru_cache(1)
def K_dep():
    """the stone's depth is carried past its own outline, so its edge never steps when the camera slides"""
    d=np.minimum(I('K_bg_d'),.62); k=cv2.getStructuringElement(2,(41,41)); st=(d>.30).astype(F4); st[:, :500]=0; st[:,1150:]=0; m=cv2.dilate(np.where(st>0,d,0),k); w=blur(cv2.dilate(st,k),7); return (d*(1-w)+np.maximum(m,d)*w).astype(F4)
def S_K(t):
    im=I('K_bg')[...,:3]; d=K_dep(); q=t-22.05; mv=eio(-.35,1.75,q,1.7)
    c=Cam(lerp(800,742,mv),lerp(1085,985,mv),lerp(1190,745,mv),1.,np.radians(-1.7+2.1*ss(0,1.8,q)+.25*wob(t,33,.35)),9*wob(t,34),9*wob(t,35),kz=.5,d0=.41,px=150*(q-1.0))
    x_,y_=X,Y; u,v,dd=grid(c,d,2); b=np.maximum(cv2.remap(im,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),0); h=heat(t); fl=1+.08*np.sin(t*23)*np.sin(t*7.1)
    g=duo(b,MOSS,.90,1.35,.02,1.03)*lerp(.60,.34,h); fog=blur(smoke(t,t0=6,sp=.5),12); g=dof(g,dd,.41,2.4)
    sw=np.exp(-((u-lerp(480,900,ss(22.1,23.5,t)))/150)**2); g=g*(1+.30*sw*(1-h))[...,None]                     # moonlight slides over the face and finds the cuts
    g=carve(g,u,v,t,h*fl,sweep=ss(22.2,23.5,t))
    fx,fy=c.fwd(720,1560,.42); wl=lum(b)[...,None]*hx('ff8436')*1.7; g=screen(g,np.clip(wl*(rad(fx,fy,560,1.35)*h*fl*.75)[...,None],0,1))
    g=screen(g,(fog*.22*ss(.5,.95,Y/H))[...,None]*lerp(hx('8fc4c4'),hx('ff9a60'),.6*h))
    fp,_=shoot(pm(I('K_fp')),c,.95); a=fp[...,3:]; rgb=duo(fp[...,:3]/np.maximum(a,1e-3),MOSS,.95,1.2)*.35; g=over(g,blur(np.dstack([rgb*a,a[...,0]]),16))
    for i,(_,t0,vv) in enumerate(CARVE): g=chips(g,t,c,t0,vv,40+i)
    if h>0: x0,y0=c.fwd(590,1130,.42); x1,y1=c.fwd(820,1210,.42); g=embers(g,t,23.32,(x0,y0-260,x1,y1),34,5,rate=.4,up=240,life=.9)
    return g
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
    for a,b,n in ((2.96,3.16,6),(3.16,3.70,12),(3.70,3.95,5),(6.70,6.97,8),(9.99,10.6,8),(12.2,12.8,6),(19.4,20.1,5)):
        if a<=t<b: return n
    return 1
def frame(t):
    n=fast(t); g=0
    for i in range(n): x,jit=core(t+i*.6/n/FPS); g=g+x/n
    if t<3.98 and n>1: pass
    dk=t>23.76; g=finish(g,t,vig=.5,jit=jit,grain=.020 if dk else .027,edge=0 if dk else 1.); return g
def core(t):
    jit=0
    if t<4.04: g=S_A(t)
    elif t<6.96: g=S_B(t,zN(t) if t<4.4 else 1.)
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

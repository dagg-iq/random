"""الصحراء: لوحات Cycles (قمر/شمس/سماء) تُخلط بالضوء، والعمق يحرّك الكاميرا داخلها. القبر طبقة منفصلة."""
from kit import *
import kit
sys.path.insert(0,os.path.join(HERE,'..','motion'))
import desert as D
@functools.lru_cache(1)
def _stars(): r=np.random.default_rng(4);n=2300;return 2300*np.sqrt(r.random(n)),r.random(n)*2*np.pi,r.random(n)**5*.90+.20,r.random(n)
D.stars=_stars
FL=.75*W;PT=np.radians(4.6)                               # بُعد بؤري بالبكسل وميل الكاميرا
@functools.lru_cache(1)
def pl():
    r=lambda n:cv2.resize(np.load(f'{kit.P}/3d/dh/{n}.npy')[...,:4].astype(f32),(W,H),interpolation=cv2.INTER_AREA)
    R={n:r(n) for n in('moon','sun1','sun2','amb')};al=cl(R['amb'][...,3]);z=r('z')[...,0];z0=r('z0')[...,0]
    g=al>.5;hor=z0>1;z0f=np.where(hor,z0,900.);ob=((z>.5)&((z0f-z)>.10)&(z<12)).astype(f32);ob=cv2.GaussianBlur(ob,(0,0),.8);ob=np.where(hor,ob,al)     # القبر والرمح
    box=np.zeros((H,W),bool);box[int(H*.28):int(H*.90),int(W*.60):int(W*.92)]=1;ob=ob*box
    hole=(cv2.dilate((ob>.02).astype(np.uint8),np.ones((5,5)))>0);bgp={}
    for n in R:                                            # الرمل خلف القبر يُكمَّل حتى تنفصل الطبقة
        c=R[n][...,:3];k=(~hole&hor).astype(f32);num=0;den=1e-6
        for s,q in((3,1),(10,.05),(40,.002)): num=num+q*cv2.GaussianBlur(c*k[...,None],(0,0),sigmaX=s*2,sigmaY=s*.4);den=den+q*cv2.GaussianBlur(k,(0,0),sigmaX=s*2,sigmaY=s*.4)
        bgp[n]=np.where((hole&hor)[...,None],num/np.maximum(den,1e-6)[...,None],c).astype(f32)
    ga=np.where(hole,hor.astype(f32),al);return R,bgp,z0f.astype(f32),ga.astype(f32),ob.astype(f32)
def cams(t): u=(t-29.6)/31;return .55-1.0*u,1.5*u         # انزلاق جانبي + تقدّم (متر)
def proj(x,y,z,t):                                        # إزاحة نقطة بعمق z بعد حركة الكاميرا
    tx,tf=cams(t);X=(x-W/2)/FL*z;Y=(y-H/2)/FL*z;zz=np.maximum(z-tf*np.cos(PT),.5);return W/2+FL*(X-tx)/zz,H/2+FL*(Y+tf*np.sin(PT))/zz
def tone(x): x=np.maximum(x,0);return cl((x/(1+x*.55))**(1/2.2))
def clouds(t):                                             # ظلال غيوم القمر على الرمل + بقعة ضوء
    n=cv2.GaussianBlur(noise(31),(0,0),40);n=np.hstack([n,n[:,::-1]]);o=int(t*22)%W;n=cv2.resize(n[:,o:o+W//3],(W,H),interpolation=cv2.INTER_CUBIC);y=cl((GY/H-.60)/.40)
    n=cv2.remap(n,GX,(H*.2+H*.7*y**.45).astype(f32),cv2.INTER_LINEAR);return .55+.50*ss_(n,.30,.70)+.45*np.exp(-(((GX/W-.72)/.30)**2+((GY/H-.80)/.17)**2))
ss_=lambda x,a,b:(lambda u:u*u*(3-2*u))(cl((x-a)/(b-a)))
def mixl(R,d1,d2,c=1.):                                        # ضوء: ليل ثم أول شعاع ثم شمس
    m=np.maximum(R['moon'][...,:3],0)*.62+np.maximum(R['sun2'][...,:3],0)*.95;n=m**1.2*f32([.25,.42,.86])*.62*c+R['amb'][...,:3]*f32([.010,.020,.060])
    s1=R['sun1'][...,:3]*f32([1.,.42,.15])*1.5+R['amb'][...,:3]*f32([.17,.13,.17])*.6;s2=R['sun2'][...,:3]*f32([1.,.58,.28])*.95+R['amb'][...,:3]*f32([.25,.20,.22])*.6
    return n*(1-d1)+(s1*(1-d2)+s2*d2)*d1
def back(t):
    R,B,z0,ga,ob=pl();d1=ss(t,51.5,56.2);d2=ss(t,55.,60.);dawn=ss(t,51.5,57.0)
    qx,qy=GX.copy(),GY.copy()
    for _ in range(4): zq=cv2.remap(z0,qx,qy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);px,py=proj(qx,qy,zq,t);qx=(qx-(px-GX)).astype(f32);qy=(qy-(py-GY)).astype(f32)
    rm=lambda m:cv2.remap(m,qx,qy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);g=rm(mixl(B,d1,d2,clouds(t)[...,None]));a_=cl(rm(ga));zz=cv2.remap(z0,qx,qy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    hz=f32([.030,.042,.085])*(1-dawn)+f32([.80,.36,.14])*dawn;f=((1-np.exp(-(zz/330)**1.2))*.85)[...,None];g=tone(g*(1-f)+hz*f*.8);g=g**(1-.16*(1-dawn))*(1+.16*(1-dawn))
    s=D.sky(t,dawn);s=s*(1+.35*(1-dawn));s=s*(1-cl((46-np.sqrt((GX-W*(.075+.001*(t-30)))**2+(GY-H*(.20+.004*(t-30)))**2))/2)*.97*max(0,1-1.6*dawn)**2)[...,None];s=D.moon(s,t,dawn);x,y=W*.5+FL*np.tan(np.radians(-3)),H/2+FL*np.tan(np.radians(4.6-(-3.6+9.8*ss(t,51.6,61.5))));q=np.sqrt((GX-x)**2+(GY-y)**2)
    s=s+(cl((46-q)/3)*1.1+(.60*np.exp(-q/120)+.26*np.exp(-q/520))*dawn)[...,None]*f32([1.,.74,.42]);a=s*(1-a_[...,None])+g*a_[...,None]
    a=a+(np.exp(-q/360)*.13*dawn)[...,None]*f32([1.,.62,.30])
    o=t*330;n=noise(31);n=np.hstack([n,n[:,::-1]]);dr=np.stack([np.roll(n,(int(o*v),int(j*200)),(1,0))[:,:W] for j,v in((0,1.),(1,1.6))]).prod(0);w=np.exp(-((GY-H*.71)/95)**2)*cl(dr*2.2-.75);hc=f32([.10,.13,.22])*(1-dawn)+f32([.95,.60,.34])*dawn;a=a*(1-.22*w[...,None])+(w*.22)[...,None]*hc*1.4
    tx,tf=cams(t);zo=8.2;k=zo/(zo-tf*np.cos(PT));M=f32([[k,0,W/2*(1-k)-FL*tx/(zo-tf)],[0,k,H/2*(1-k)+FL*tf*np.sin(PT)/(zo-tf)]])
    L=cv2.warpAffine(np.dstack([tone(mixl(R,d1,d2,1.25)/np.maximum(R['amb'][...,3:],.05))*ob[...,None],ob]),M,(W,H),flags=cv2.INTER_CUBIC);return blendp(a,cl(L)),dawn
VX=.46;PL=['v1','v2','v3','v4','v5','v6','v7']
def verse(a,t):
    for (s,size,y,t1,ws),pn in zip(D.L_,PL):
        if not ws[0][1]-.1<=t<t1+(.6 if t1<37 else 1.15): continue
        f=font('n',size);tot=f.getlength(s,**KW)*.98;cx=W*max(VX,(tot/2+260)/W);x0=cx+tot/2;p=x0+60;done='';fl=f.getlength(s,**KW)
        for w,b,e in ws:
            l0=f.getlength(done,**KW) if done else 0;done=(done+' '+w).strip();l1=f.getlength(done,**KW);l0*=.98;l1*=.98;u=min(1,max(0,(t-b+.05)/(e-b)));u=1-(1-u)**1.7
            if t>=b-.05: p=x0-l0-(l1-l0)*u-(70 if u>=1 and w==ws[-1][0] else 10)
        y+={'v3':.085,'v7':.03}.get(pn,0);im,bx=plate('v/'+pn);h=(bx[3]-bx[1])*tot/(bx[2]-bx[0]);cy=max(H*y,h/2+40);L=stamp(im,bx,cx,cy,tot*(1+.0025*(t-ws[0][1])))
        r=cl((GX-p)/85);r=r*r*(3-2*r);L=L*r[...,None];m=L[...,3];ink=np.exp(-((GX-p-40)/60)**2)*m*(t<ws[-1][2]);sh=cv2.GaussianBlur(m,(0,0),9);q=max(0,(t-t1)/(.5 if t1<37 else 1.05))
        L=sheen(L,t-ws[0][1]);L[...,:3]+=(ink*.9)[...,None]*AMB;ed=None
        if q>0: L,ed=sand(L,min(1,q),dx=760,dy=-170,seed=21);sh=sh*max(0,1-1.6*q)
        a=a*(1-.55*sh)[...,None];a=blendp(a,L);a=a+(glow(L[...,3],34)*.13+ink*.5)[...,None]*AMB
        if ed is not None: a=a+(ed*m)[...,None]*AMB*.6
    return a
def scene(t):
    a,d=back(t);a=a*ss(t,29.6,31.4)
    if t<33.95:
        e=ss(t,33.3,33.9);u=ss(t,29.75,30.5);im,b=plate('v/malik');a=lay(a,stamp(im,b,W*.40,H*.775+18*(1-u),W*.30,0,9*(1-u)),u*(1-e),.7);a=small(a,t,[('وهو',30.2),('يحتضر',30.35)],.40,.925,64,33.3,center=True,col=f32([.86,.83,.77]))
    return verse(a,t),dict(ab=1.,bloom=.35)

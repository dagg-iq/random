from els import *
D_=np.load('../v3/occ.npz'); SK=np.load('tmp2500/g/silk.npz')
FPS=30; DUR=38.5
def lerpk(t,K):
    from scipy.interpolate import PchipInterpolator as P
    a=np.array(K,float); return float(P(a[:,0],a[:,1])(np.clip(t,a[0,0],a[-1,0])))
# ---------------------------------------------------------------- one unbroken camera move : distance = forgetting
def cam(t):
    d=4.2+3.4*float(eo(t,0,4.3,2))+1.7*float(s3(t,4.0,7.3))+6.8*float(s5(t,6.70,8.50))+1.0*float(ss(t,8.2,13.2))+7.6*float(s5(t,12.72,14.15))+.25*float(ss(t,14,16.2))-17.0*float(s5(t,15.85,19.55))-1.0*float(s3(t,19.3,27.8))
    if t>27.9: d=6.4+1.0*float(s3(t,28.6,32.0))+3.0*float(eo(t,32.05,33.5,4))-4.6*float(s3(t,33.3,39.3))
    ez=lerpk(t,[(0,-11.92),(4.3,-12.15),(7.2,-12.6),(9,-13.35),(12.7,-13.4),(14.15,-14.38),(15.9,-14.34),(17.6,-13.5),(19.6,-12.3),(27.8,-12.5),(32,-12.7),(33.5,-13.0),(38.5,-12.2)])
    lz=lerpk(t,[(0,-12.06),(2.0,-12.28),(4.3,-11.86),(6.8,-11.40),(8.45,-10.9),(12.7,-10.9),(14.1,-12.9),(15.9,-12.6),(17.9,-11.9),(19.6,-12.1),(27.8,-12.2),(31.8,-11.8),(33.3,-11.7),(38.5,-11.9)])
    fy=lerpk(t,[(0,36),(4.3,37),(6.7,38),(8.45,48),(12.7,48),(14.1,42),(15.9,42),(18,72),(19.6,38),(27.8,36),(32,37),(33.4,41),(38.5,36)])
    ey=.10*math.sin(t*.33+.4)*(1+d*.05)+.04*math.sin(t*.9); 
    sh=0
    for t0,a in((4.86,.010),(32.08,.045)): 
        if t>t0: sh+=a*math.exp(-(t-t0)*4.2)*math.sin((t-t0)*46)
    f=d-.25
    f=f-3.2*float(s3(t,7.8,8.6)*(1-s3(t,12.3,13.0))); r=float(s5(t,13.15,13.75)*(1-s5(t,15.75,16.5))); f=f*(1-r)+1.52*r
    ap=lerpk(t,[(0,.034),(4,.034),(7.2,.034),(9,.034),(12.7,.034),(14.1,.020),(15.9,.020),(18,.05),(19.6,.036),(38.5,.036)])
    yo=-.42*float(s3(t,27.9,28.2))+.30*float(eo(t,32.05,33.3,3))-.24*float(s3(t,33.6,38.5)); e=np.array((HX-d,ey+yo+sh*.6,ez+sh)); q=np.array((HX,ey*.35+yo,lz+sh*1.3)); return e,q,math.radians(fy),f,ap
def light(t):
    dk=float(s3(t,23.2,27.6)); up=float(s3(t,28.2,31.6)); g=float(ss(t,32.04,32.12)); fl=math.exp(-max(t-32.1,0)*2.6)*g; go=float(s3(t,32.04,32.6)); end=1-float(s3(t,37.2,38.45)); a0=float(s3(t,-.8,1.0))
    key=(.18+1.0*a0)*(1-dk) if t<28.3 else .42*up*(1-g)+g*(1.25+.8*fl)
    w=float(s3(t,5.8,8.6)); sun=(.10+.80*w)*(1-.75*float(s3(t,19.5,20.9)))*(1 if t<28 else 0) if t<28 else g*(.75+1.2*fl)
    back=(.10+.30*float(s3(t,.6,3.6))+.35*w)*(1-dk) if t<28.3 else .05*up*(1-g)+g*(1.0+3.2*fl)
    amb=(.035+.035*a0+.035*w)*(1-.86*dk) if t<28.3 else .010+.020*up*(1-g)+g*.10
    x=float(s3(t,19.5,20.9)); key*=1-.45*x if t<28 else 1; low=(.13-.06*x)*1 if t<28.3 else .35*(1-g)+g*1.; wo=[1-float(s3(t,a,a+.8)) for a in (25.9,25.0,24.2,23.4)] if t<28.3 else [1]*4
    cs=np.array((1.,.88,.70))*(1-go)+np.array((1.,.70,.36))*go; ck=np.array((.93,.965,1.))*(1-go)+np.array((1.,.88,.70))*go; cb=np.array((.74,.88,1.))*(1-go)+np.array((1.,.70,.36))*go; ca=np.array((.46,.66,.92))*(1-go*.6)+np.array((.85,.66,.50))*go*.6; cf=np.array((.012,.021,.032))*(amb/.10+.12)*(1-go)+np.array((.022,.0125,.0055))*go*(1+2.5*fl)
    return dict(tm=t,SUN=SUN,uSun=sun*end,cSun=cs,uAmb=amb*end,cAmb=ca,uKey=key*end,cKey=ck,uFog=.024,cFog=cf*end,uBack=back*end,cBack=cb,winOn=tuple(wo)),dict(go=go,fl=fl,end=end,low=low,dim=(1-.72*x if t<28.3 else .45*(1-g)+.85*g))
# ---------------------------------------------------------------- the lines, laid out against the camera at the moment they are read
def lay(W_,txt,times,tref,D,sx,sy,wf,out,od=1.0,**k):
    e,q,fy,f,ap=cam(tref); F=q-e; F/=np.linalg.norm(F); r=np.cross(F,(0,0,1)); r/=np.linalg.norm(r); up=np.cross(r,F); hh=math.tan(fy/2)*D; hw=hh*9/16; C=e+F*D+r*sx*hw+up*sy*hh
    ws=txt.split(' '); T=[W_.tex(w) for w in ws]; gap=k.pop('gap',.16); em=sum(x[3] for x in T)+gap*(len(ws)-1); size=wf*2*hw/em; return dict(Q=W_.line(txt,times,C,size,gap),out=out,od=od,D=D,x=C[0],**k)
class Film:
    def __init__(s,W=1080,H=1920):
        s.W,s.H=W,H; s.C=Church(); s.Ln=Lens(W,H); s.h1=Photo(2,5.0,3,(.335,.46),(.23,0),.85); s.h2=Photo(1,5.9,8,(.36,.505),(-.18,-.1),.65); s.T=Words(); s.at=atlas(); s.snow=Sprites(9000,False); s.let=Sprites(27000,True,s.at); s.lines(); s.sprites0(); s.meshes()
    def lines(s):
        L=lambda *a,**k: lay(s.T,*a,**k)
        G=.26
        s.TX=[L('تُنسى',[.49],1.1,4.4,.0,-.82,.42,3.35,1.0,I=1.15),L('كأنّك لم تكن',[1.27,1.68,1.93],2.3,5.6,.0,-.84,.74,3.5,1.0,gap=G,I=1.15),
         L('تُنسى',[4.25],4.7,7.5,.38,.60,.36,6.55,.8),L('كمصرعِ طائرٍ',[4.55,5.35],4.7,7.5,.02,.37,.72,6.6,.8,gap=G),
         L('ككنيسةٍ',[7.26],9.2,14.5,.20,.52,.44,8.95,.6),L('مهجورةٍ',[7.95],9.2,14.5,-.10,.16,.54,9.0,.6),L('تُنسى',[9.15],9.9,14.5,.0,.34,.46,10.2,.8),
         L('كحبٍّ',[10.89],11.6,9.0,.30,.54,.34,12.15,.8),L('عابرٍ',[11.38],11.6,9.0,-.16,.30,.42,12.25,.8),
         L('وكوردةٍ',[13.04],14.6,1.55,.10,.655,.46,15.35,.8),L('في الثلج',[13.95,14.17],14.6,1.55,-.06,.32,.48,15.45,.8,gap=G),
         L('تُنسى',[15.99],17.2,8.2,.0,.58,.40,30,1),L('كأنّك لم تكن',[17.11,17.51,17.66],17.6,9.0,.0,.40,.80,30,1,gap=G),
         L('شخصاً ولا نصّاً',[19.36,20.55,20.91],21.1,6.3,.0,.74,.78,22.6,.8,gap=G),
         L('خبراً ولا أثراً',[23.06,24.26,24.65],24.6,5.2,.0,.50,.80,26.0,.9,gap=G),L('وتُنسى',[26.12],26.8,5.0,.0,.06,.56,27.4,1.1),
         L('فأشهدُ أنّني',[29.4,30.86],30.2,7.2,.0,.70,.70,31.9,.3,gap=G),
         L('حُرٌّ',[32.1],34.6,9.0,.27,.56,.20,35.35,.75,I=1.5),L('وحيٌّ',[32.75],34.6,9.0,-.27,.56,.265,35.45,.75,I=1.5),L('حين أُنسى',[33.92,34.36],35.6,8.0,.0,-.70,.66,36.7,.9,I=1.5,gap=G)]
    def sprites0(s):
        r=np.random.default_rng(11); n=9000; s.sb=r.random((n,3)); s.sv=np.stack([r.normal(0,.10,n),r.normal(-.05,.12,n),-r.uniform(.22,.60,n)],1); s.sr=.0036*np.exp(r.normal(0,.42,n)); s.sph=r.random((n,2))*6.28
        def pick(P,n,seed):
            q=np.random.default_rng(seed); h,w=P.L.shape; st=4; A=P.A[::st,::st]; L=P.L[::st,::st]; w_=(A>.5)*(.06+L**1.5); w_=w_/w_.sum(); k=q.choice(w_.size,n,p=w_.ravel()); i,j=np.unravel_index(k,w_.shape); v=(i+q.random(n))/w_.shape[0]; u=(j+q.random(n))/w_.shape[1]; ii=(v*(h-1)).astype(int); jj=(u*(w-1)).astype(int); return P.world(u,v),P.L[ii,jj]**2.3*(np.clip(.08+1.25*np.clip((.5-u+.46)/.8,0,1),0,1.3) if P is s.h1 else .45+.65*np.clip((u-.22)/.33,0,1))*np.clip((1-v-.04)/.42,.1,1),P.T[ii,jj],q
        n=26000; s.a=pick(s.h1,n,5); s.b=pick(s.h2,n,6)
        q=np.random.default_rng(9); s.lg=q.integers(0,64,n); s.lgs=q.integers(0,24,n); s.lr=.0165*np.exp(q.normal(0,.40,n)); s.lang=q.normal(0,.22,n); s.r3=q.normal(0,1,(n,3)); s.r1=q.random((n,4)); s.kv=q.normal(0,1,(3,6,3)); s.kp=q.random((3,6))*6.28
    def curl(s,P,t,f=.8):
        o=np.zeros_like(P); 
        for a in range(3):
            for k in range(6): w=s.kv[a,k]*f*(1+k*.35); d=np.cross(w,np.eye(3)[a]); ph=P@w+s.kp[a,k]+t*(.5+.2*k); o+=np.cos(ph)[:,None]*d/(1+k*.35)
        return o*.30
    def letters(s,t):
        """person -> text -> nothing ... and back"""
        n=len(s.lg)
        if 19.3<t<27.5:
            P,L,T,_=s.a; tp=19.62+1.75*T; al=ss(t,tp-.30,tp+.02); tf=21.45+1.45*(.72*T+.28*s.r1[:,0]); a=np.maximum(t-tf,0); w=np.stack([-1.9-1.5*s.r1[:,1],.9+1.1*s.r3[:,1]*.5,.55+.55*s.r3[:,2]],1); G=1.25*a[:,None]**1.7*w; Q=P+np.array((-.03,0,0))+G; Q=Q+s.curl(P*.9,t,1.)*np.minimum(a,2.2)[:,None]*.62; Q[:,0]-=.02*np.sin(P[:,2]*30+t*6)*al; fade=al*(1-ss(a,1.7,3.6)); sz=s.lr*(.72+.62*L)*(1+.9*ss(a,0,1.4)); ang=s.lang+a*s.r3[:,0]*1.5; lum=(.05+1.5*L)*(1+.6*np.exp(-((t-tp)/.18)**2)); return Q,np.stack([sz*fade,np.where(s.r1[:,3]<.55,s.lgs,s.lg),ang,lum],1),fade>.02
        if 28.3<t<34.8:
            P,L,T,_=s.b; ta=31.35+.70*(1-T)*.9+.05*s.r1[:,1]; t0=28.35+1.95*s.r1[:,0]; u=s5(t,t0,ta); th=s.r1[:,2]*6.283+(t-29)*(.55+.4*s.r1[:,1])+2.2*u; R=(.5+3.1*np.sqrt(s.r1[:,3]))*np.maximum(1-u,0)**.8; z0=FL+.35+(1-(1-ss(t,t0,ta))**1.5)*(P[:,2]-FL-.2+1.1*s.r3[:,0]*(1-u)); S=np.stack([HX+.2+R*np.cos(th)*.8,s.h2.O[1]+R*np.sin(th),z0],1); Q=S*(1-u)[:,None]+(P-np.array((.04,0,0)))*u[:,None]; Q=Q+s.curl(S*.5,t,.9)*((1-u)*.35)[:,None]
            vis=ss(t,t0,t0+.5); fly=s.r1[:,0]<.42; a=np.full(n,max(t-32.09,0.)); w=np.stack([-3.5-5.5*s.r1[:,1],(P[:,1]-s.h2.O[1])*2.6+1.6*s.r3[:,1],(P[:,2]+13.2)*2.0+1.2+1.4*s.r3[:,2]],1); k=(1-np.exp(-a*2.3))/2.3; Q=Q+w*k[:,None]*fly[:,None]*1.35; gone=np.where(fly,1-ss(a,.9,2.6),1-ss(t,32.05,32.4)); sz=s.lr*(.75+.6*L)*(.8+.5*(1-u)); lum=(.10+1.5*L)*(1+.9*u*(1-ss(a,0,.6))); fade=vis*gone; return Q,np.stack([sz*fade,np.where(s.r1[:,3]<.55,s.lgs,s.lg),s.lang+(1-u)*s.r3[:,0]*2+a*s.r3[:,0]*3,lum*fade],1),fade>.02
        return None
    def flakes(s,t,e):
        B=np.array((15.,9.,8.5)); c=np.array((e[0]-1.2,e[1]-4.5,max(e[2]-3.2,FL-.2))); P=s.sb*B+s.sv*t+.10*np.sin(s.sph[:,[0,1,0]]+t*np.array((.9,1.1,.7)))*np.array((1,1,.25)); 
        return c+np.mod(P-c,B)
    def meshes(s):
        Z=np.load('g/rose.npz'); v=Z['v0']; I=json.load(open('g/rose.json')); p=v[:,:3].copy(); k=.62/2.5; R=cv2.Rodrigues(np.array((-.16,.30,.5)))[0]; p=p*k@R.T; n=v[:,3:6]@R.T; s.rp=np.array((-19.72,-.30,-15.02)); s.rose=Mesh(len(p),None,tex(np.load(I[0]['tex']))); s.rose.put(p+s.rp+(0,0,.02),n,v[:,6:8]); s.rtop=(p+s.rp)[:,2].max()
        s.sk=Mesh(SK['v'].shape[1],SK['t']); 
        a=SK['v'].astype('f4'); g=a.reshape(len(a),*SK['shape'],3); g=np.stack([np.stack([cv2.GaussianBlur(f[...,c],(0,0),1.1) for c in range(3)],-1) for f in g]); s.skv=g.reshape(a.shape)
        s.fv=D_['fly_v'].astype('f4'); s.ft=D_['fly_t']; c=s.fv.reshape(-1,3).mean(0); s.fv=(s.fv-c)/62*.62; s.fn=[vnorm(f,s.ft) for f in s.fv]; s.dove=Mesh(s.fv.shape[1],s.ft)
        r=np.random.default_rng(21); s.nd=72; s.dp=dict(p0=np.stack([HX+r.uniform(.3,3.2,72),r.uniform(-1.7,1.9,72),r.uniform(-14.2,-12.2,72)],1),v=np.stack([-r.uniform(1.6,5.2,72),r.normal(0,1.5,72),r.uniform(1.6,4.2,72)],1),t0=32.02+r.uniform(0,.75,72)**1.3,ph=r.random(72),f=r.uniform(4.2,5.6,72),w=r.normal(0,1,(72,3)))
        d=s.dp; lf=d['p0'][:,1]>.15; q=r.random(72); d['v'][:,1]=np.where(lf,.5+1.5*q,-.9*q+.35); d['v'][:,0]=np.where(lf,-(.8+4.2*q),-(.15+.45*q)); d['v'][:,2]=np.where(lf,d['v'][:,2],3.0+1.8*q); d['p0'][:,0]=np.where(lf,d['p0'][:,0],HX+1.2+1.8*q)      # they rise from behind him, never across his face
        n=26; u=np.linspace(0,1,n); wd=np.sin(np.pi*u**.7)**.8*.5; fp=[];ft=[]
        for i in range(n):
            for j,x in enumerate((-1,0,1)): fp.append((u[i]-.5,x*wd[i]*.30,.10*(u[i]-.5)**2*4-.06*abs(x)*wd[i]))
        for i in range(n-1):
            for j in (0,1): a=i*3+j; ft+=[(a,a+3,a+4),(a,a+4,a+1)]
        s.fep=np.array(fp,'f4'); s.fet=np.array(ft,'i4'); s.fen=vnorm(s.fep,s.fet); s.fe=Mesh(len(fp),s.fet); s.fr=r.random((16,8))
    def bird(s,t,ph,pos,R,k=1.):
        N=len(s.fv); q=(ph%1)*N; i=int(q); f=q-i; v=s.fv[i%N]*(1-f)+s.fv[(i+1)%N]*f; n=s.fn[i%N]*(1-f)+s.fn[(i+1)%N]*f; s.dove.put(v*k@R.T+pos,n@R.T)
    def draw_objs(s,VP,U,t):
        if 12.5<t<18.6: s.rose.draw(VP,U,trans=.7,spec=.05,gain=.85)
        if 10.7<t<12.75:
            k=np.clip(26+(t-10.75)*42,0,168); i=int(k); f=k-i; v=s.skv[i]*(1-f)+s.skv[i+1]*f; v=v-v.mean(0); u=max(t-10.75,0.)/1.8; e,_,_,_,_=cam(11.6); c=np.array((e[0]+3.0-.4*u,4.0-8.2*u**1.05,-12.55+.35*math.sin(u*3.4)-.2*u)); v=v*1.0+c; s.sk.put(v,vnorm(v,SK['t'])); s.sk.draw(VP,U,alb=(.50,.006,.012),trans=.55,spec=.35,gain=1.5)
        if 4.3<t<7.4:
            q=t-4.62; z=-10.35-1.05*max(q,0)-.62*max(q,0)**2+(0 if q>0 else -q*.5); a=-.35-1.5*q; R=cv2.Rodrigues(np.array((.35+1.15*max(q,0),.5*q,0.)))[0]@cv2.Rodrigues(np.array((0,0,a+1.9)))[0]; s.bird(t,.10+(.55*q if q<0 else .16*q+.05*math.sin(q*5)),np.array((HX-1.35,-1.02+.06*q,z+.35)),R,1.35); s.dove.draw(VP,U,alb=(.95,.95,.96),trans=.6,gain=2.6)
        if 4.75<t<12:
            for i,r in enumerate(s.fr): 
                t0=4.8+r[0]*.9; a=t-t0
                if a<0: continue
                z=-11.0-r[1]*1.0-.42*a+.05*math.sin(a*2.4+r[2]*6); 
                if z<FL+.5: continue
                p=np.array((HX-1.6+(r[3]-.5)*1.4-.10*a,-1.42+(r[4]-.5)*.7+.22*math.sin(a*1.6+r[5]*6),z)); R=cv2.Rodrigues(np.array((1.0*math.sin(a*1.6+r[5]*6),.9*math.cos(a*1.3+r[6]*6),r[7]*6+a*.7)))[0]; k=.09+.10*r[6]; s.fe.put(s.fep*k@R.T+p,s.fen@R.T); s.fe.draw(VP,U,alb=(.9,.9,.92),trans=.8,gain=1.4)
        if 32.02<t<37.8:
            d=s.dp
            for i in range(s.nd):
                a=t-d['t0'][i]
                if a<0: continue
                w=d['w'][i]; p=d['p0'][i]+d['v'][i]*(a*.75+.25*a*a*.5)+np.array((0,.22*math.sin(a*1.5+w[0]*3),.16*math.sin(a*2.1+w[1]*3))); vv=d['v'][i]+np.array((0,.3*math.cos(a*1.5+w[0]*3),0)); 
                if p[2]>4.5: continue
                h=vv/np.linalg.norm(vv); rt=np.cross(h,(0,0,1)); rt/=np.linalg.norm(rt); up=np.cross(rt,h); R=np.stack([rt,h*s.fdir,up*1.],1); s.bird(t,d['ph'][i]+a*d['f'][i],p,R,.62*(.35+.65*float(ss(a,0,.25)))); s.dove.draw(VP,U,alb=(.95,.93,.90),trans=.75,gain=1.35)
    fdir=1.
    def hero(s,VP,U,t,X):
        if t<21.6: s.h1.draw(VP,U,er=float(np.clip((t-19.62)/1.75,0,1)) if t>19.62 else 0.,gain=1.12,rim=.16,bot=.02,lift=.0)
        if t>31.3: s.h2.draw(VP,U,er=1-float(s3(t,31.45,32.28)),gain=.95,rim=.14,warm=.8,bot=.02,lift=.0,edg=0.)
    def scene(s,VP,U,t,X):
        s.C.draw(VP,U,dict(gold=X['go'],low=X['low'],veil=.9*float(s3(t,19.55,20.9))*(1-float(s3(t,22.5,23.7))),dim=X['dim'],hole=(HX-.05,0,.9,.35) if t<21 else (0,0,1,0))); s.draw_objs(VP,U,t); e=U['E']; hz=HX
        T=[q for q in s.TX if q['Q'][0]['t']-.1<t<q['out']+q['od']]; T.sort(key=lambda q:-q['x']); done=False; pass
        for q in T:
            if q['x']<=hz and not done: s.hero(VP,U,t,X); done=True
            I=q.get('I',.95)*X['end']
            Lx=q['x']-e[0]; near=float(ss(Lx,.5,1.6)); 
            if near>0: s.T.draw(VP,U,q['Q'],t,q['out'],q['od'],I=I*near,col=(1.,.965,.91) if X['go']<.01 else (1.,.93,.80),fog=.45)
        if not done: s.hero(VP,U,t,X)
    def hdr(s,t,N=32,seed=0,sh=.5):
        L=s.Ln; W,H=s.W,s.H; L.begin(); e,q,fy,f,ap=cam(t); U,X=light(t)
        for k in range(N):
            a=k*2.399963+seed; r=ap*math.sqrt((k+.5)/N); j=((k*.754877+.5)%1-.5,(k*.569840+.5)%1-.5); tt=t+sh/FPS*(((k*.618034+.5)%1)-.5); ee,qq,ff,fo,_=cam(tt); VP,e2,m=rig(ee,qq,ff,W/H,r*math.cos(a),r*math.sin(a),fo); m=m.copy(); m[0]+=m[3]*j[0]*2.2/W; m[1]+=m[3]*j[1]*2.2/H; U['E']=e2; U['tm']=tt; L.f.use(); DST[0]=L.f; L.f.clear(0,0,0,40.,depth=1.); ctx.enable(M.DEPTH_TEST); ctx.disable(M.BLEND); s.scene(m.T.astype('f4').tobytes(),U,tt,X); L.add(1/N)
        # fill the gaps between lens samples: a small blur, only as wide as each pixel's own defocus needs
        a0=np.frombuffer(L.a.read(),'f4').reshape(H,W,4).copy(); z=np.maximum(a0[...,3],.3); coc=ap*np.abs(z-f)/(z*f)*H/2/math.tan(fy/2)/math.sqrt(N)*1.25
        lv=[0,1.2,2.4,4.8,9.6]; coc=coc.astype('f4'); im=[a0[...,:3]]
        for i in range(1,5):
            if coc.max()<lv[i-1]: im.append(im[-1]); continue
            m=np.clip((coc-lv[i-1]*.5)/(lv[i]*.5)+.02,1e-3,1); im.append(cv2.GaussianBlur(a0[...,:3]*m[...,None],(0,0),lv[i])/cv2.GaussianBlur(m,(0,0),lv[i])[...,None])
        out=im[0].copy()
        for i in range(1,5): w=np.clip((coc-lv[i-1])/(lv[i]-lv[i-1]),0,1)[...,None].astype('f4'); out=out*(1-w)+im[i]*w
        a0[...,:3]=out; L.a.write(a0.astype('f4').tobytes())
        U['E']=e; U['tm']=t; dt=sh/FPS; _,_,m1=rig(*cam(t)[:3],W/H); e0,q0,f0,_,_=cam(t-dt); _,_,m0=rig(e0,q0,f0,W/H); V1,V0=m1.T.astype('f4').tobytes(),m0.T.astype('f4').tobytes()
        P=s.flakes(t,e); P0=P-s.sv*dt; face=(s.h1,.49,.40,.26,.30) if t<22 else (s.h2,.70,.33,.20,.26) if t>31.8 else None
        am=np.full(len(P),.95)
        if face:            # no flake is allowed to sit on his face
            h,u0,v0,ru,rv=face; k=(HX-.2-e[0])/np.maximum(P[:,0]-e[0],.05); yy=e[1]+(P[:,1]-e[1])*k; zz=e[2]+(P[:,2]-e[2])*k; rr=np.hypot((yy-(h.O[1]-(u0-.5)*h.Wd))/(ru*h.Wd),(zz-(h.O[2]+(1-v0)*h.H))/(rv*h.H)); am=am*np.where(P[:,0]<HX,.04+.96*ss(rr,.95,1.35),1.)
        mm=np.stack([s.sr,0*s.sr,0*s.sr,am*(1-ss(P[:,0]-e[0],8,13.5))*ss(P[:,0]-e[0],.25,.8)],1); s.snow.draw(L,V1,V0,U,P,P0,mm,f,ap,fy,I=1.5*(1+X['fl']))
        l=s.letters(t)
        if l is not None:
            Q,mm,k=l; l0=s.letters(t-dt); Q0=l0[0] if l0 is not None else Q; s.let.draw(L,V1,V0,U,Q[k],Q0[k],mm[k],f,ap,fy,I=.55*(1+.8*X['go']),sp=.5)
        b=L.beams(U,e,q,fy); a=np.frombuffer(L.a.read(),'f4').reshape(H,W,4)[...,:3]+b; return a[::-1],X
    def post(s,a,X,t,fr=0):
        W,H=s.W,s.H; k=W/1080; a=np.maximum(a,0).astype('f4'); sm=cv2.resize(np.minimum(a,10),(W//4,H//4),interpolation=cv2.INTER_AREA); th=np.maximum(sm-.25,0); bl=sum(cv2.GaussianBlur(th,(0,0),q*k)*w for q,w in((2.5,.10),(8,.07),(24,.06),(60,.05))); st=cv2.GaussianBlur(np.maximum(sm-1.3,0),(0,0),sigmaX=70*k,sigmaY=.8)*.10*np.array((.7,.9,1.25),'f4'); a=a+cv2.resize(bl+st,(W,H),interpolation=cv2.INTER_CUBIC)
        a=a*.80; 
        # tone curve, then a quiet teal/amber grade
        a=(a*(2.51*a+.03))/(a*(2.43*a+.59)+.14); a=np.clip(a,0,1)**(1/2.2); a=a*.55+.45*a*a*(3-2*a); l=a@np.array((.3,.59,.11),'f4'); sh=(1-l)[...,None]**2; a=a+sh*np.array((-.012,.002,.012),'f4')*(1-X['go']*.7); a=np.clip((a-.012)/.985,0,1)
        yy,xx=np.mgrid[0:H,0:W].astype('f4'); v=((xx/W-.5)/.62)**2+((yy/H-.5)/.66)**2; a*=(1-.34*np.clip(v-.25,0,2))[...,None]
        r=np.random.default_rng(1000+fr); g=r.normal(0,1,(H,W)).astype('f4'); g=cv2.GaussianBlur(g,(0,0),.75*max(k,.5))*1.7; a=a+(g*.017*(.35+1.1*np.sqrt(np.clip(l,0,1))*(1.2-l)))[...,None]
        return a
    wm=None
    def frame(s,t,N=32,fr=0):
        a,X=s.hdr(t,N); a=s.post(a,X,t,fr)
        if s.wm is None:
            f=ImageFont.truetype('../v3/wm.ttf',int(24*s.W/1080)) if __import__('os').path.exists('../v3/wm.ttf') else ImageFont.load_default(int(24*s.W/1080)); im=Image.new('L',(s.W,s.H),0); d=ImageDraw.Draw(im); x=0; tw=sum(d.textlength(c,font=f) for c in 'dagg_iq'); sp=9*s.W/1080; x=(s.W-tw-sp*6)/2
            for c in 'dagg_iq': d.text((x,s.H*.845),c,font=f,fill=255); x+=d.textlength(c,font=f)+sp
            s.wm=np.array(im).astype('f4')[...,None]/255
        a=a+s.wm*.26*(1-a); return (np.clip(a,0,1)[...,::-1]*255+.5).astype('u1')
if __name__=='__main__':
    import sys,time; F=Film(540,960); t0=time.time(); o=[]
    for t in map(float,sys.argv[2:]): o.append(F.frame(t,16)); 
    print((time.time()-t0)/len(o)); c=6; o+=[o[0]*0]*((-len(o))%c if len(o)>c else 0); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]))

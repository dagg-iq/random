import sys; from shots import *
G_=.26
class Film:
    def __init__(s,W=1080,H=1920):
        s.W,s.H=W,H; s.L=Lens(W,H); s.sk1=Sky('rogland_clear_night'); s.sk2=Sky('the_sky_is_on_fire'); s.moon=Moon(); s.cl=Clouds(W,H); s.b3=Bust(3,(.36,.65),nk=.55); s.b1=Bust(1,(.36,.505),nk=.6,rel=.8); s.ch=Church(); s.fd=Field(); s.sun=Sun(); s.gl=Glass(); s.T=Words(); s.at=atlas(); s.snow=Sprites(9000,False); s.let=Sprites(27000,True,s.at); s.b1.place((0,-.24,-2.12),6.3); s.words(); s.things()
    # -------------------------------------------------------------- lines
    def words(s):
        s.TX=[]
        def L(txt,times,tref,D,sx,sy,wf,out,od=.8,att=0,gap=G_,dr=.0,I=1.35,sh=.6,ind=.36):
            ws=txt.split(' '); T=[s.T.tex(w) for w in ws]; em=sum(x[3] for x in T)+gap*(len(ws)-1); s.TX.append(dict(txt=txt,times=times,tref=tref,D=D,sx=sx,sy=sy,wf=wf,em=em,out=out,od=od,att=att,gap=gap,dr=dr,I=I,sh=sh,ind=ind,w=shot(times[0]),T=T,ws=ws,asc=[-ImageFont.truetype(RK,200,layout_engine=ImageFont.Layout.RAQM).getbbox(w,anchor='ls',direction='rtl',language='ar')[1]/200 for w in ws]))
        L('تُنسى',[.33],1.4,4.2,.0,.60,.56,2.15,.6,att=1,dr=-.12); L('كأنّك لم تكن',[1.11,1.52,1.77],1.9,2.8,.0,-.52,.84,2.30,.5,att=1,dr=-.10)
        L('تُنسى',[3.03],3.6,2.25,.16,.62,.46,4.62,.5,att=1,dr=-.12); L('كمصرعِ طائرٍ',[3.33,4.13],3.8,2.25,-.02,.17,.80,4.74,.45,att=1,dr=-.12)
        L('ككنيسةٍ',[5.43],6.6,4.,.14,.39,.52,7.05,.5,att=1,dr=-.2); L('مهجورةٍ',[6.12],6.6,4.,-.06,.005,.60,7.12,.5,att=1,dr=-.2); L('تُنسى',[7.32],7.6,5.,.0,.40,.60,8.40,.5,att=1,dr=-.3)
        L('كحبٍّ',[8.83],9.4,1.12,.18,.42,.50,10.15,.35,att=1,dr=-.12); L('عابرٍ',[9.32],9.4,1.12,-.10,-.10,.60,10.22,.33,att=1,dr=-.12)
        L('وكوردةٍ',[10.71],11.6,1.6,.06,.62,.54,12.62,.4,att=1,dr=-.03); L('في الثلج',[11.62,11.84],12.0,1.6,-.04,.07,.54,12.70,.4,att=1,dr=-.03)
        L('تُنسى',[13.38],13.8,4.,.0,.46,.62,14.45,.5,att=1,dr=-.4); L('كأنّك لم تكن',[14.50,14.90,15.05],15.,3.1,.0,-.50,.86,15.72,.5,att=1,dr=-.2)
        L('شخصاً ولا نصّاً',[16.75,17.94,18.30],18.,3.2,.0,.72,.84,19.05,.6,att=1,dr=-.05)
        L('وتُنسى',[23.26],23.7,6.,.0,.16,.70,24.72,.75,att=1,dr=-.25)
        L('فأشهدُ أنّني',[26.16,27.62],27.,6.2,.0,.73,.78,28.62,.25,att=1,dr=-.1)
        L('حُرٌّ',[28.86],31.6,6.4,.42,.62,.25,30.42,.35,att=1,dr=-.15,I=1.6); L('وحيٌّ',[29.51],31.6,6.4,-.31,.62,.33,30.46,.35,att=1,dr=-.15,I=1.6); L('حين أُنسى',[30.68,31.12],31.6,6.,.0,.62,.74,34.0,.9,att=1,dr=-.12,I=1.6)
    def draw_words(s,VP,U,t,X,ct):
        e,q,fy,f,ap,ro=ct; r,u,fw=basis(e,q,ro); w=shot(t); hh=math.tan(fy/2); fogs=.15
        Q=[x for x in s.TX if x['times'][0]-.1<t<x['out']+x['od'] and x['w']==w]
        for x in Q:
            a=t-x['times'][0]; D=max(x['D']+x['dr']*a,.4); hw=hh*D*9/16; size=x['wf']*2*hw/x['em']; asc=max(x['asc'])*size/(hh*D); sy=min(x['sy'],.80-asc); C=e+fw*D+r*x['sx']*hw+u*sy*hh*D; tot=x['em']; xr=tot/2; L=[]
            for wd,T,tm in zip(x['ws'],x['T'],x['times']):
                cx=xr-T[3]/2; xr-=T[3]+x['gap']; pop=1+.10*math.exp(-max(t-tm,0)*5.); L.append(dict(w=wd,t=tm,C=C+r*cx*size+u*(1.50-1.05)*size*pop,S=(T[1]*size*pop,T[2]*size*pop),size=size))
            s.T.draw(VP,{**U,'uFog':0.},L,t,x['out'],x['od'],I=x['I']*X.get('end',1.),ind=x['ind'],col=(1.,.965,.91) if X.get('go',0)<.01 else (1.,.94,.82),fog=0.,shd=.95 if w in 'ABCFGJ' else x['sh'],B=(r,u,fw))
    # -------------------------------------------------------------- things
    def things(s):
        Z=np.load('g/rose.npz'); v=Z['v0']; I=json.load(open('g/rose.json')); R=cv2.Rodrigues(np.array((-.10,.34,.5)))[0]; p=v[:,:3]*(.62/2.5)@R.T; n=v[:,3:6]@R.T; top=p[p[:,2]>p[:,2].max()-.10].mean(0); p=p-(top[0],top[1],p[:,2].min()+.03); s.rtop=p[:,2].max(); s.rose=MeshG(len(p),None,tex(np.load(I[0]['tex'])),2); s.rose.put(p,n,np.concatenate([v[:,6:8],0*v[:,:1]],1))
        a=SK['v'].astype('f4'); g=a.reshape(len(a),*SK['shape'],3); g=np.stack([np.stack([cv2.GaussianBlur(f[...,c],(0,0),1.0) for c in range(3)],-1) for f in g]).reshape(a.shape); s.skv=g-g.mean(1,keepdims=True); s.skn=np.stack([vnorm(f,SK['t']) for f in s.skv]); s.silk=MeshG(a.shape[1],SK['t'])
        fv=OC['fly_v'].astype('f4'); ft=OC['fly_t']; fv=(fv-fv.reshape(-1,3).mean(0))/62*.62; s.fv=fv; s.fn=np.stack([vnorm(f,ft) for f in fv]); s.ft=ft; s.nd=150; nv=fv.shape[1]; s.flock=MeshG(nv*s.nd,(ft[None]+np.arange(s.nd)[:,None,None]*nv).reshape(-1,3)); s.one=MeshG(nv,ft)
        # feathers : real scanned ones
        T=np.load('g/fb_0.npy'); k,lb,st,_=cv2.connectedComponentsWithStats((T[...,3]>90).astype('u1')); bx=sorted([tuple(q[:4]) for q in st[1:] if q[4]>4000]); th,tw=T.shape[:2]; nu=9; u=np.linspace(0,1,nu); B=[];Uv=[]
        for b in bx:
            q=np.array([[(a-.5),(c-.5)*b[2]/b[3],.16*(a-.5)**2-.10*abs(c-.5)*2*.3] for a in u for c in (0,.5,1)]); B.append(q); Uv.append(np.array([[(b[0]+c*b[2])/tw,(b[1]+a*b[3])/th,0] for a in u for c in (0,.5,1)]))
        id=[]
        for i in range(nu-1):
            for j in (0,1): a=i*3+j; id+=[(a,a+3,a+4),(a,a+4,a+1)]
        s.fi=np.array(id); r=np.random.default_rng(21); s.nf=230; s.fb=np.array([B[i%len(B)] for i in range(s.nf)]); s.fu=np.array([Uv[i%len(B)] for i in range(s.nf)]); s.fnn=np.array([vnorm(b,s.fi) for b in s.fb]); s.fe=MeshG(s.nf*nu*3,(s.fi[None]+np.arange(s.nf)[:,None,None]*nu*3).reshape(-1,3),tex(T,rep=False),1)
        s.fr=dict(d=r.normal(0,1,(s.nf,3)),v=r.uniform(.7,5.6,s.nf)**1.25,ax=r.normal(0,1,(s.nf,3)),w=r.normal(0,2.6,s.nf),a0=r.uniform(0,6.28,s.nf),k=.16+.30*r.random(s.nf)**2,ph=r.random((s.nf,3))*6.28,t0=np.where(r.random(s.nf)<.7,0,r.random(s.nf)*1.5)); s.fr['d']/=np.linalg.norm(s.fr['d'],axis=1,keepdims=True)
        s.dp=dict(ph=r.random(s.nd),f=r.uniform(3.6,5.0,s.nd),th=r.uniform(0,6.28,s.nd),R=r.uniform(1.6,7.5,s.nd),z=r.uniform(-1.6,1.2,s.nd),vz=r.uniform(.5,2.3,s.nd),om=r.uniform(.35,.95,s.nd),t0=r.uniform(0,1.1,s.nd)**1.4,sc=r.uniform(.8,1.35,s.nd),w=r.normal(0,1,(s.nd,3)))
        # petals
        m=7; gx,gy=np.meshgrid(np.linspace(-1,1,m),np.linspace(-1,1,m),indexing='ij'); rr=np.hypot(gx,gy); q=np.stack([gx*np.sqrt(1-gy**2/2),gy*np.sqrt(1-gx**2/2)*.86,.45*(gx**2+.6*gy**2)-.12*np.sin(gx*3)],-1).reshape(-1,3); id=[]
        for i in range(m-1):
            for j in range(m-1): a=i*m+j; id+=[(a,a+m,a+m+1),(a,a+m+1,a+1)]
        s.pn=90; s.pb=q; s.pi=np.array(id); s.pnn=vnorm(q,s.pi); s.pet=MeshG(s.pn*m*m,(s.pi[None]+np.arange(s.pn)[:,None,None]*m*m).reshape(-1,3)); s.pr=dict(ax=r.normal(0,1,(s.pn,3)),w=r.normal(0,3,s.pn),a0=r.uniform(0,6,s.pn),k=.026+.022*r.random(s.pn),t0=10.9+1.9*r.random(s.pn),d=r.normal(0,1,(s.pn,3)),ph=r.random((s.pn,3))*6.28)
        # flakes and letters
        r=np.random.default_rng(11); n=9000; s.sb=r.random((n,3)); s.sr=np.exp(r.normal(0,.42,n)); s.sph=r.random((n,2))*6.28; s.sn=r.normal(0,1,(n,3))
        def pick(P,n,seed,lit):
            q=np.random.default_rng(seed); h,w=P.L.shape; st=4; A=P.A[::st,::st]; L=P.L[::st,::st]; w_=(A>.5)*(.07+L**1.4); w_=w_*np.clip((.93-np.mgrid[0:w_.shape[0],0:w_.shape[1]][0]/w_.shape[0])/.25,0,1); w_/=w_.sum(); k=q.choice(w_.size,n,p=w_.ravel()); i,j=np.unravel_index(k,w_.shape); v=(i+q.random(n))/w_.shape[0]; u=(j+q.random(n))/w_.shape[1]; ii=(v*(h-1)).astype(int); jj=(u*(w-1)).astype(int); nn=P.N[ii,jj]; W=nn[:,:1]*P.R+nn[:,1:2]*P.Up+nn[:,2:]*P.F; sh=np.clip((W@nrm(lit)+.45)/1.45,0,1); return P.world(u,v),P.L[ii,jj]**2.0*(.15+1.25*sh**1.6),P.T[ii,jj],np.stack([u,v],1)
        n=26000; s.b3.place((0,0,-1.45),4.6); s.pa=pick(s.b3,n,5,(-.72,.52,.46)); s.pb_=pick(s.b1,n,6,(-.66,.45,.60)); q=np.random.default_rng(9); s.lg=q.integers(0,64,n); s.lgs=q.integers(0,24,n); s.lr=.0150*np.exp(q.normal(0,.40,n)); s.lang=q.normal(0,.22,n); s.r3=q.normal(0,1,(n,3)); s.r1=q.random((n,4)); s.kv=q.normal(0,1,(3,6,3)); s.kp=q.random((3,6))*6.28
        # the wall of his lines
        fs=92; f=ImageFont.truetype(RK,fs,layout_engine=ImageFont.Layout.RAQM); im=Image.new('L',(4096,2048),0); d=ImageDraw.Draw(im); ln=['تُنسى كأنّك لم تكن','تُنسى كمصرعِ طائرٍ','ككنيسةٍ مهجورةٍ تُنسى','كحبٍّ عابرٍ','وكوردةٍ في الثلج تُنسى']; y=70; i=0
        while y<2048:
            x=4096+(i*337)%700; j=i
            while x>-200: tx=ln[j%5]; d.text((x,y),tx,font=f,fill=255,anchor='rs',direction='rtl',language='ar'); x-=d.textlength(tx,font=f,direction='rtl',language='ar')+90; j+=1
            y+=118; i+=1
        s.wt=ctx.texture((4096,2048),1,np.array(im).tobytes(),alignment=1); s.wt.build_mipmaps(); s.wt.anisotropy=8; s.wt.repeat_y=False
        s.wp=prw('uniform mat4 VP; uniform float R0,rot,z0,hh; in vec2 q; out vec2 U; out vec3 W; void main(){U=q; float a=(q.x-.5)*6.2832*.62+rot; W=vec3(cos(a)*R0,sin(a)*R0,z0+(q.y-.5)*hh); gl_Position=VP*vec4(W,1);}','''uniform sampler2D T; uniform float I,scr,gone,rows; uniform vec3 col; in vec2 U; in vec3 W; out vec4 o; void main(){ vec2 u=vec2(1.-U.x+scr*(mod(floor((1.-U.y)*rows),2.)*2.-1.),1.-U.y); float a=texture(T,vec2(u.x*1.0,u.y)).r; float nz=fb(U*vec2(26.,14.)); float g=smoothstep(gone*1.25-.18,gone*1.25,nz); float l=.35+.65*pow(max(cos((U.x-.5)*3.6),0.),2.); a*=g*l*smoothstep(.0,.25,U.y)*smoothstep(1.,.8,U.y); o=vec4(col*I*a,a*.0);}''')
        qx=np.linspace(0,1,160); q=np.stack([np.repeat(qx,2),np.tile([0,1],160)],1); s.wv=ctx.vertex_array(s.wp,[(buf(q.astype('f4')),'2f','q')])
    def curl(s,P,t,f=.8):
        o=np.zeros_like(P)
        for a in range(3):
            for k in range(6): w=s.kv[a,k]*f*(1+k*.35); d=np.cross(w,np.eye(3)[a]); ph=P@w+s.kp[a,k]+t*(.5+.2*k); o+=np.cos(ph)[:,None]*d/(1+k*.35)
        return o*.30
    def letters(s,t):
        n=len(s.lg); gi=np.where(s.r1[:,3]<.55,s.lgs,s.lg)
        if 16.9<t<20.6:
            P,L,T,_=s.pa; tp=17.0+1.35*T; al=ss(t,tp-.25,tp+.02); tf=18.42+.95*(.72*T+.28*s.r1[:,0]); a=np.maximum(t-tf,0); w=np.stack([-2.6-2.6*s.r1[:,1],1.3+1.5*s.r3[:,1]*.5,.7+.7*s.r3[:,2]],1); Q=P+V3(-.03,0,0)+1.5*a[:,None]**1.7*w; Q=Q+s.curl(P*.9,t,1.)*np.minimum(a,2.2)[:,None]*.8; fade=al*(1-ss(a,1.2,2.4)); sz=s.lr*(.72+.62*L)*(1+.9*ss(a,0,1.4)); lum=(.06+1.6*L)*(1+.8*np.exp(-((t-tp)/.16)**2)); return Q,np.stack([sz*fade,gi,s.lang+a*s.r3[:,0]*1.8,lum],1),fade>.02
        if 25.95<t<31.6:
            P,L,T,_=s.pb_; ta=28.05+.62*(1-T)*.9+.05*s.r1[:,1]; t0=25.95+1.3*s.r1[:,0]; u=s5(t,t0,ta); th=s.r1[:,2]*6.283+(t-26)*(.7+.6*s.r1[:,1])+2.6*u; R=(1.2+3.6*np.sqrt(s.r1[:,3]))*np.maximum(1-u,0)**.75; z0=-1.4+(1-(1-ss(t,t0,ta))**1.5)*(P[:,2]+1.4+1.5*s.r3[:,0]*(1-u)); S=np.stack([.3+R*np.cos(th)*.9,R*np.sin(th),z0],1); Q=S*(1-u)[:,None]+(P-V3(.04,0,0))*u[:,None]; Q=Q+s.curl(S*.5,t,.9)*((1-u)*.40)[:,None]
            vis=ss(t,t0,t0+.45); fly=s.r1[:,0]<.5; a=np.full(n,max(t-28.87,0.)); w=np.stack([-4.5-6.5*s.r1[:,1],P[:,1]*2.8+2.2*s.r3[:,1],(P[:,2]-1.6)*2.2+1.2+1.8*s.r3[:,2]],1); k=(1-np.exp(-a*2.2))/2.2; Q=Q+w*k[:,None]*fly[:,None]*1.4; gone=np.where(fly,1-ss(a,.9,2.6),1-ss(t,28.83,29.15)); sz=s.lr*1.25*(.75+.6*L)*(.8+.5*(1-u)); lum=(.10+1.6*L)*(1+.9*u*(1-ss(a,0,.6))); fade=vis*gone; return Q,np.stack([sz*fade,gi,s.lang+(1-u)*s.r3[:,0]*2+a*s.r3[:,0]*3,lum*fade],1),fade>.02
        return None
    def flakes(s,t,e,fw,w):
        """box of flakes that travels with the camera ; speed, size, light per world"""
        v,B,sz,am={'A':(V3(-.5,.1,.05),V3(9,7,9),.0045,.8),'B':(V3(-.6,.2,1.6),V3(8,7,9),.0040,.7),'C':(V3(-.15,.05,-.30),V3(15,9,9),.0042,.95),'D':(V3(-2.2,-1.2,-.3),V3(10,8,8),.0042,.9),'E':(V3(-.25,.30,-.42),V3(7,6,5),.0032,1.),'G':(V3(-.15,.1,.05),V3(8,6,7),.0030,.5),'H':(V3(-1.2,2.6,-.10),V3(6,6,3.0),.0021,.9),'J':(V3(-.3,.1,.25),V3(12,9,10),.0040,.8)}[w]
        c=e+fw*B[0]*.42-B/2; P=s.sb*B+(v+.35*np.abs(v)*s.sn*.4)*t+.10*np.sin(s.sph[:,[0,1,0]]+t*np.array((.9,1.1,.7))); return c+np.mod(P-c,B),v,sz*s.sr,am
    def feathers(s,VP,U,t,**k):
        r=s.fr; h=3.36; b0=bird(h)[0]; a=np.maximum(t-h-r['t0'],0); src=np.array([bird(h+x)[0] for x in r['t0']]) if not hasattr(s,'fsrc') else s.fsrc; s.fsrc=src; g=(1-np.exp(-a*2.6))/2.6; p=src+r['d']*(r['v']*g)[:,None]*V3(1,1,1)+np.stack([0*a,.22*np.sin(a*2+r['ph'][:,0]),-2.4*(a-(1-np.exp(-a*.9))/.9)*1.35-.5*a],1); on=(t>h+r['t0'])[:,None,None]; return p,rots(r['ax'],r['a0']+r['w']*a),on
    def put_feathers(s,p,R,on,k=1.):
        q=np.einsum('nij,nkj->nki',R,s.fb*(s.fr['k']*k)[:,None,None]*on)+p[:,None]; n=np.einsum('nij,nkj->nki',R,s.fnn); s.fe.put(q.reshape(-1,3),n.reshape(-1,3),s.fu.reshape(-1,3))
    def crossing(s,t):
        n=11
        if getattr(s,'cross',None) is None:
            r=np.random.default_rng(4); s.cross=MeshG(s.fv.shape[1]*n,(s.ft[None]+np.arange(n)[:,None,None]*s.fv.shape[1]).reshape(-1,3)); s.cp=dict(o=np.stack([r.uniform(4,9,n),np.arange(n)*.62+r.normal(0,.25,n),r.normal(0,.55,n)+np.abs(np.arange(n)-4)*.16],1),ph=r.random(n),f=r.uniform(3.6,4.6,n),sc=r.uniform(1.6,2.4,n))
        c=s.cp; q=((c['ph']+t*c['f'])%1)*len(s.fv); i=q.astype(int); f=(q-i)[:,None,None]; V=s.fv[i%len(s.fv)]*(1-f)+s.fv[(i+1)%len(s.fv)]*f; h=nrm((-.25,-1.,.16)); r_=nrm(np.cross(h,(0,0,1.))); M_=np.stack([r_,h,np.cross(r_,h)],1); p=c['o']+V3(0,5.2,3.1)+V3(-.3,-5.4,.55)*(t-.55)+np.stack([0*c['ph'],0*c['ph'],.10*np.sin(t*7+c['ph']*6)],1); s.cross.put(((V*c['sc'][:,None,None])@M_.T+p[:,None]).reshape(-1,3),(s.fn[i%len(s.fv)]@M_.T).reshape(-1,3))
    def flock3(s,t):
        q=round(t*FPS*3)
        if getattr(s,'fq',None) is None: s.fq={}; s.fb3=[MeshG(s.flock.n,(s.ft[None]+np.arange(s.nd)[:,None,None]*len(s.fv[0])).reshape(-1,3)) for _ in range(4)]
        if q not in s.fq:
            i=q%4; s.fq={k:v for k,v in s.fq.items() if v!=i}; s.flock=s.fb3[i]; s.flock_put(q/FPS/3); s.fq[q]=i
        s.flock=s.fb3[s.fq[q]]
    def flock_put(s,t):
        d=s.dp; a=np.maximum(t-28.95-d['t0'],0); k=1-np.exp(-a*1.5); th=d['th']+d['om']*a; R=.5+d['R']*(k*.9+.10*a); pos=np.stack([1.6-R*np.cos(th)*.9,R*np.sin(th),-1.3+d['z']*k+d['vz']*(a*.75+.10*a*a)+.12*np.sin(a*5+d['ph']*6)],1); e=1e-2; th2=th+d['om']*e; R2=R+(d['R']*(1.35*np.exp(-a*1.5)+.10))*e; v=np.stack([-(R2*np.cos(th2)-R*np.cos(th))*.9,R2*np.sin(th2)-R*np.sin(th),d['vz']*(.75+.2*a)*e],1); h=v/np.linalg.norm(v,axis=1,keepdims=True); r=np.cross(h,(0,0,1.)); r/=np.linalg.norm(r,axis=1,keepdims=True); u=np.cross(r,h); M_=np.stack([r,h,u],2); N=len(s.fv); q=((d['ph']+a*d['f'])%1)*N; i=q.astype(int); f=(q-i)[:,None,None]; V=s.fv[i%N]*(1-f)+s.fv[(i+1)%N]*f; NN=s.fn[i%N]; sc=(d['sc']*(a>0)*np.clip(a*3,0,1))[:,None,None]; e_=getattr(s,'eye',V3(-9,0,1)); 
        near=np.clip((np.linalg.norm(pos-e_,axis=1)-1.8)/1.2,0,1)[:,None,None]; face=np.hypot((pos[:,1]-.4)/1.1,(pos[:,2]-2.6)/1.2); bad=(pos[:,0]<.45)&(pos[:,1]<1.2); sc=sc*near*(~bad)[:,None,None]
        s.flock.put((np.einsum('nij,nkj->nki',M_,V*sc)+pos[:,None]).reshape(-1,3),np.einsum('nij,nkj->nki',M_,NN).reshape(-1,3))
    SILK=[(8.62,1.05,2.6,3.2,2.6,-3.4,.55,1.5,.3,20),(8.80,1.15,1.9,1.7,-2.4,2.2,-.45,1.7,2.6,50),(9.15,1.05,1.7,1.5,2.4,-2.2,-.10,1.9,-.3,35),(9.45,.95,1.4,1.1,-2.0,1.5,.35,2.2,2.9,70),(9.70,.80,1.6,.60,1.7,-.2,.0,3.1,.2,15),(9.85,.65,1.5,.42,-1.2,.05,.1,3.6,2.8,60),(9.95,.56,1.4,.34,.5,.0,-.1,4.6,.6,90)]
    def silks(s,VP,U,t,ct):
        e,q,fy,f,ap,ro=ct; r,u,fw=basis(e,q,ro)
        for (t0,du,d0,d1,y0,y1,z,sc,rl,ph) in s.SILK:
            a=(t-t0)/du
            if not 0<a<1.35: continue
            a_=min(a,1.0) if t0>9.6 else a; k=np.clip(ph+(t-t0)*46,0,168); i=int(k); g=k-i; v=(s.skv[i]*(1-g)+s.skv[min(i+1,169)]*g)*sc; n=s.skn[i]; c,s_=math.cos(rl),math.sin(rl); D=d0+(d1-d0)*a_; hw=math.tan(fy/2)*D; Y=(y0+(y1-y0)*(a_ if t0<9.6 else 1-(1-a_)**2)); en=max(0.,1-(t-t0)/.30)**2; Y+=en*{8.62:2.6}.get(t0,0.); z=z+en*{9.15:2.6,9.45:-2.6}.get(t0,0.); B=np.stack([fw,r*c+u*s_,u*c-r*s_],1); s.silk.put(v@B.T+e+fw*D+r*Y*hw*.62+u*z*hw,n@B.T); s.silk.draw(VP,U,alb=(.50,.012,.018),trans=.45,spec=.22,gainm=.62,fogm=0.)
    # -------------------------------------------------------------- one lens sample of the world at time t (T = what the clock says)
    def scene(s,VP,U,T,X,ct,cb,j):
        w=world(T); t=rt(T); e,q,fy,f,ap,ro=ct; r,u,fw=cb; ty=math.tan(fy/2); asp=s.W/s.H; U2=dict(U); U2['fgk']=0.
        if w=='A':
            s.sk1.draw(r,u,fw,ty,asp,j,yaw=1.55,pit=-.30,gain=.32,con=1.5,sat=1.2,tint=(.55,.8,1.35)); md=nrm((1.,-.015,.17)); U2['Ld']=nrm((-.72,.62,.32)); s.moon.draw(VP,U2,U['E']+md*300,92.,s.mrot(.42),I=1.35); s.b3.place((0,0,-1.60),4.6,.06*math.sin(t*.7)); s.b3.draw(VP,U,bot=.30,botw=.12,wrap=.45,rw=150.,rim=.55)
            if t>.55: s.crossing(t); s.cross.draw(VP,U,alb=(.012,.013,.018),trans=.1,gainm=.5)
        if w=='B':
            s.sk2.draw(r,u,fw,ty,asp,j,yaw=-1.10,pit=-.02,gain=.105,con=1.25,sat=1.08,hz=.488); b,a,h=bird(t); lim=float(ss(h,0,.5)); ph=.12+(1-lim)*a*2.6+lim*(.35+.05*math.sin(h*7)); R=cv2.Rodrigues(V3(-.2+1.5*h,1.1*h,0))[0]@cv2.Rodrigues(V3(0,0,-1.45-1.2*h))[0]; N=len(s.fv); k=(ph%1)*N; i=int(k); g=k-i; v=(s.fv[i%N]*(1-g)+s.fv[(i+1)%N]*g)*2.1; s.one.put(v@R.T+b,s.fn[i%N]@R.T); s.one.draw(VP,U,alb=(.95,.93,.92),trans=.7,gainm=1.0)
            if t>3.36: s.put_feathers(*s.feathers(VP,U,t),k=.85); s.fe.draw(VP,U,alb=(1.,.97,.95),trans=1.2,amb=3.2,gainm=1.)
        if w in 'CD':
            q=X['q']; hit=q>0
            if hit: s.sk2.draw(r,u,fw,ty,asp,j,yaw=-1.10,pit=.42,gain=.22*(1-.4*X['cl']),con=1.05,sat=1.05,hz=.49)
            s.ch.draw(VP,{**U,'uSun':U['uSun']*.10},dict(gold=0.,low=1.,skip=(16,23,24,25,26,30,32) if hit else (16,17,18,19,20,21,23,24,25,26,30,32)))
            if q<9: s.gl.draw(VP,U,gl(q),trans=1.0*(1-.0*X['cl']),spec=1.,gainm=.50 if T>=13 else .30,edge=.03 if hit else .008)
            if t>5.25 and T<15.6:
                h=float(ss(T,14.35,15.05)) if T>13 else 0.; s.b3.place((HX,0,FL-2.0),7.2,.0)
                if h<1: s.b3.draw(VP,U,bot=.28,botw=.16,wrap=.35,rw=260.,rim=.40,er=h,em_=.6)
            if 5.2<t<9.5:
                r_=s.fr; a=np.maximum(gl(q)*1.6-.03,0); p=V3(8.3,.15,-1.9)+r_['d']*(r_['v']*(1-math.exp(-a*1.6))/1.6)[:,None]*V3(.6,.9,.9)+V3(-1,0,0)*(1.6*(1-math.exp(-a*1.3))*(1+r_['v']*.5))[:,None]+np.stack([0*r_['v'],.2*np.sin(q*1.4+r_['ph'][:,0]),-.55*a*(1+.4*np.sin(r_['ph'][:,1]))],1); on=(np.arange(s.nf)<120)[:,None,None]*hit; s.put_feathers(p,rots(r_['ax'],r_['a0']+r_['w']*a),on,k=.8); s.fe.draw(VP,U,alb=(.9,.88,.86),trans=.8,amb=2.,gainm=.8)
            if w=='D': s.silks(VP,U,t,ct)
        if w=='E':
            s.sk1.draw(r,u,fw,ty,asp,j,yaw=1.75,pit=-.25,gain=.30,con=1.4,sat=1.2,tint=(.5,.8,1.45)); md=nrm((1.,-.03,.15)); U2['Ld']=nrm((-.72,.62,.32)); s.moon.draw(VP,U2,U['E']+md*300,66.,s.mrot(.42),I=1.25); s.fd.draw(VP,U,front=99.,spk=1.,gainf=.42); s.rose.draw(VP,U,trans=.9,spec=.05,gainm=1.25)
            p=s.pr; a=np.maximum(t-p['t0'],0); g=np.stack([-.55*a-.10*a*a+.08*p['d'][:,0],.35*a+.18*a*a+.06*p['d'][:,1]+.05*np.sin(a*4+p['ph'][:,0]),s.rtop-.06-.10*a-.10*a*a+.09*np.sin(a*3+p['ph'][:,1])*np.minimum(a,1)],1); R=rots(p['ax'],p['a0']+p['w']*a); sc=(p['k']*(a>0))[:,None,None]; s.pet.put((np.einsum('nij,kj->nki',R,s.pb)*sc+g[:,None]).reshape(-1,3),np.einsum('nij,kj->nki',R,s.pnn).reshape(-1,3)); s.pet.draw(VP,U,alb=(.60,.012,.022),trans=.9,spec=.05,gainm=1.4)
        if w=='G':
            q=t-CUT['G']; s.L.f.depth_mask=False; ctx.enable(M.BLEND); ctx.blend_func=M.ONE,M.ONE,M.ZERO,M.ONE; s.wp['VP'].write(VP); setu(s.wp,**U); s.wt.use(0); 
            for R0,I,rot,sc in ((7.5,.36,.05,1.),(4.6,.20,-.25,-1.)): setu(s.wp,T=0,R0=R0,rot=rot,z0=1.7,hh=9.*R0/7.5,I=I*float(s3(q,0,.8)),scr=.045*q*sc,gone=float(s3(q,1.6,3.1)),rows=17.36,col=(.42,.62,1.10)); s.wv.render(M.TRIANGLE_STRIP)
            s.L.f.depth_mask=True; ctx.disable(M.BLEND); s.b3.place((0,0,-1.45),4.6)
            if t<18.6: s.b3.draw(VP,U,bot=.26,botw=.30,wrap=.30,rw=130.,rim=.8,er=float(np.clip((t-17.0)/1.35,0,1)) if t>17.0 else 0.,em_=.5)
        if w=='H':
            s.sk1.draw(r,u,fw,ty,asp,j,yaw=1.55,pit=-.30,gain=.30*(1-.55*X['ec']+.25*X['bk']),con=1.45,sat=1.2,tint=(.55,.8,1.35)); md=nrm((1.,.0,.27)); U2['Ld']=nrm((-.72,.62,.32)); ec=X['ec']; s.moon.draw(VP,U2,U['E']+md*300,88.,s.mrot(.42),I=1.35,ecl=1.45,red=2.6*float(ss(ec,.2,.7))*(1-X['bk']),sc=V3(0,1,0)*(2.3-2.3*ec)+V3(0,0,-.5)*(1-ec) if ec>0 else V3(0,9,0))
            if X['bk']>0: s.sun.draw(U2,r,u,fw,ty,asp,D=md,rad=.300,cor=.42*X['bk'],dk=0.)
            q=t; aw=tuple(float(ss(t,a-.10,a+.22)*(1-ss(t,b,b+.7))) for a,b in((20.2,22.0),(21.4,22.2),(21.79,22.4))); s.fd.draw(VP,U,aw=aw,front=K(t,(19.7,-3.0),(20.9,-1.2),(22.2,1.2),(23.2,5.4)),frw=.5,gainf=.36*(1-.30*X['ec']))
        if w=='J':
            o=X['o']; D=nrm((1.,.0,.135)); go=X['go']
            s.sk1.draw(r,u,fw,ty,asp,j,yaw=1.55,pit=-.30,gain=.16*X['up']*(1-go),con=1.4,sat=1.1,tint=(.6,.8,1.3))
            if o>0: s.addsky(s.sk2,r,u,fw,ty,asp,j,go*X['end'])
            s.sun.draw(U2,r,u,fw,ty,asp,D=D,rad=.235,cor=(.42+.20*X['up'])*(1-o),dia=(1.0*float(s3(t,28.55,28.86))*(1-o)+.5*X['fl']**1.7),full=.105*o*X['end'],dk=1.-o,tint=(1.,.70,.36))
            if o>0: s.eye=ct[0]; s.flock3(t); s.flock.draw(VP,U,alb=(.95,.88,.80),trans=.45,gainm=.62)
            if t>28.15: s.b1.draw(VP,U,er=1-float(s3(t,28.2,28.98)),bot=.20,botw=.22,wrap=.35,rw=120.,rim=.9,warm=0,emc=(1.,.9,.75),em_=.5,gain=1.05)
        s.draw_words(VP,U,T,X,ct)
    def addsky(s,k,r,u,fw,ty,asp,j,g):
        ctx.enable(M.BLEND); ctx.blend_func=M.ONE,M.ONE,M.ONE,M.ZERO; k.draw(r,u,fw,ty,asp,j,yaw=-1.10,pit=-.02,gain=.075*g,con=1.2,sat=1.1,hz=.488); ctx.disable(M.BLEND)
    def mrot(s,a): return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])@np.array([[-1.,0,0],[0,-1,0],[0,0,1]])
    CL={'A':dict(z0=-1.55,th=1.9,cov=.74,dens=4.6,sc=.17,cL=(.34,.47,.74),cA=(.004,.008,.022)),
        'B':dict(z0=-9.5,th=5.5,cov=.80,dens=1.6,sc=.075,cL=(1.25,.43,.17),cA=(.045,.026,.055),far=110.),
        'E':dict(z0=-.55,th=1.5,cov=.70,dens=2.2,sc=.20,cL=(.50,.68,1.05),cA=(.008,.016,.036)),
        'J':dict(z0=-1.75,th=2.0,cov=.76,dens=4.2,sc=.16)}
    def hdr(s,T,N=16,seed=0,sh=.5):
        L=s.L; W,H=s.W,s.H; w=world(T); t=rt(T); L.begin(); ct=cam(T); e,q,fy,f,ap,ro=ct; U,X=light(T); cb=basis(e,q,ro); asp=W/H; ty=math.tan(fy/2)
        for k in range(N):
            a=k*2.399963+seed; r=ap*math.sqrt((k+.5)/N); j=((k*.754877+.5)%1-.5,(k*.569840+.5)%1-.5); tt=T+sh/FPS*(((k*.618034+.5)%1)-.5); tt=tt if shot(tt)==shot(T) else T; c2=cam(tt); e2,m=rigr(*c2[:3],asp,r*math.cos(a),r*math.sin(a),c2[3],c2[5]); m=m.copy(); m[0]+=m[3]*j[0]*2/W; m[1]+=m[3]*j[1]*2/H; U['E']=e2; U['tm']=rt(tt); L.f.use(); L.f.clear(0,0,0,800.,depth=1.); ctx.enable(M.DEPTH_TEST); ctx.disable(M.BLEND); ctx.depth_mask=True; s.scene(m.T.astype('f4').tobytes(),U,tt,X,c2,basis(c2[0],c2[1],c2[5]),(j[0]*2/W,j[1]*2/H)); L.add(1/N)
        a0=np.frombuffer(L.a.read(),'f4').reshape(H,W,4)[::1].copy(); z=np.maximum(a0[...,3],.3); a0=np.nan_to_num(a0,nan=0.,posinf=50.,neginf=0.); a0[...,:3]=np.clip(a0[...,:3],0,60.); coc=(ap*np.abs(z-f)/(z*f)*H/2/ty/math.sqrt(N)*1.25).astype('f4'); lv=[0,1.2,2.4,4.8,9.6]; im=[a0[...,:3]]
        for i in range(1,5):
            if coc.max()<lv[i-1]: im.append(im[-1]); continue
            m=np.clip((coc-lv[i-1]*.5)/(lv[i]*.5)+.02,1e-3,1); im.append(cv2.GaussianBlur(a0[...,:3]*m[...,None],(0,0),lv[i])/cv2.GaussianBlur(m,(0,0),lv[i])[...,None])
        out=im[0].copy()
        for i in range(1,5): v=np.clip((coc-lv[i-1])/(lv[i]-lv[i-1]),0,1)[...,None].astype('f4'); out=out*(1-v)+im[i]*v
        U['E']=e; U['tm']=t
        if w in s.CL:
            k=dict(s.CL[w]); U3=dict(U)
            if w=='A': U3['Ld']=nrm((.86,-.05,.45)); k['wind']=(t*.02,0,0)
            if w=='B': U3['Ld']=nrm((.93,-.12,.20)); k['wind']=(.3,.2,.1)
            if w=='E': U3['Ld']=nrm((.86,-.2,.4)); k['hole']=(1.,0.,7.5,1.); k['wind']=(.5+t*.01,.3,0)
            if w=='J': o=X['o']; g=(.62+1.6*X['fl'])*o*X['end']; c=(V3(.34,.50,.85)*.16*X['up']*(1-o)+V3(1.,.50,.18)*g); k.update(cL=tuple(c),cA=tuple((V3(.0015,.003,.007)*X['up']*(1-o)+V3(.050,.024,.032)*o*X['end'])),wind=(.2+t*.02,.4,0)); U3['Ld']=nrm((.90,.0,.30))
            c,Tm=s.cl.render(L.a,U3,*cb,ty,seed=float(int(T*FPS)%64),**k); out=out*Tm+c
        a0[...,:3]=out; L.a.write(a0.astype('f4').tobytes())
        dt=sh/FPS; T0=T-dt if shot(T-dt)==shot(T) else T; c0=cam(T0); _,m1=rigr(e,q,fy,asp,roll=ro); _,m0=rigr(*c0[:3],asp,roll=c0[5]); V1,V0=m1.T.astype('f4').tobytes(),m0.T.astype('f4').tobytes(); fw=cb[2]
        P,v,sz,am=s.flakes(t,e,fw,w); P0=P-v*(t-rt(T0)); dd=(P-e)@fw; am=am*ss(dd,.25,.8)*(1-ss(dd,8,13)); fa={'A':(s.b3,.60,.33,.26,.30),'C':(s.b3,.60,.33,.26,.30),'D':(s.b3,.60,.33,.26,.30),'G':(s.b3,.60,.33,.28,.32),'J':(s.b1,.70,.33,.22,.28)}.get(w)
        if fa:
            h,u0,v0,ru,rv=fa; c=h.O+h.R*(u0-.5)*h.W+h.Up*(1-v0)*h.H; dc=(c-e)@fw; 
            if dc>.3: g=e+(P-e)*(dc/np.maximum(dd,.05))[:,None]-c; rr=np.hypot((g@cb[0])/(ru*h.W),(g@cb[1])/(rv*h.H)); am=np.where(dd<dc,am*(.03+.97*ss(rr,.95,1.35)),am)
        if w in 'AB': U['fgk']=0.
        kk=(dd>.2)&(am>.01); mm=np.stack([sz,0*sz,0*sz,am],1); s.snow.draw(L,V1,V0,U,P[kk],P0[kk],mm[kk],f,ap,fy,I={'A':1.0,'B':1.0,'J':1.2,'G':.6}.get(w,1.5))
        l=s.letters(t) if w in 'GHJ' else None
        if l is not None and w!='H':
            Q,mm,k=l; l0=s.letters(t-dt); Q0=l0[0] if l0 is not None else Q; s.let.draw(L,V1,V0,U,Q[k],Q0[k],mm[k],f,ap,fy,I=.62*(1+.8*X.get('go',0)),sp=.5)
        a=np.frombuffer(L.a.read(),'f4').reshape(H,W,4)[...,:3].copy()
        if w in 'CD': a=a+L.beams(U,e,q,fy)*2.2 if abs(ro)<.02 else a+s.roll(L.beams(U,e,q,fy),ro)*2.2
        return a[::-1],X
    def roll(s,b,ro): return cv2.warpAffine(b,cv2.getRotationMatrix2D((s.W/2,s.H/2),-math.degrees(ro),1.),(s.W,s.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # -------------------------------------------------------------- finish
    def post(s,a,X,t,fr=0):
        W,H=s.W,s.H; k=W/1080; a=np.maximum(a,0).astype('f4'); go=X.get('go',0)
        for t0,am in ((IMP,.35),(28.86,.35)):
            if 0<=t-t0<.4: a=a*(1+am*math.exp(-(t-t0)*14))+am*.5*math.exp(-(t-t0)*18)
        sm=cv2.resize(np.minimum(a,12),(W//4,H//4),interpolation=cv2.INTER_AREA); th=np.maximum(sm-.35,0); bl=sum(cv2.GaussianBlur(th,(0,0),q*k)*w for q,w in((2.5,.11),(8,.08),(24,.07),(70,.06))); st=cv2.GaussianBlur(np.maximum(sm-1.6,0),(0,0),sigmaX=75*k,sigmaY=.8)*.07*np.array((.8,.9,1.2),'f4'); a=a+cv2.resize(bl+st,(W,H),interpolation=cv2.INTER_CUBIC)
        mx=a.max(-1,keepdims=True); lu=(a@np.array((.3,.59,.11),'f4'))[...,None]; ds=np.clip((mx-.9)/5.,0,1)**.7*.75; a=a+(np.maximum(lu,mx*.8)-a)*ds; a=a*.86; a=(a*(2.51*a+.03))/(a*(2.43*a+.59)+.14); a=np.clip(a,0,1)**(1/2.2); a=a*.5+.5*a*a*(3-2*a); l=(a@np.array((.3,.59,.11),'f4'))[...,None]; a=l+(a-l)*1.10; a=a+(1-l)**2*np.array((-.010,.002,.014),'f4')*(1-go*.7); a=np.clip((a-.012)/.985,0,1)
        ab=.0011
        for t0 in (IMP,28.86): 
            if 0<=t-t0<.6: ab+=.010*math.exp(-(t-t0)*7)
        for i,sg in ((0,1+ab),(2,1-ab)): a[...,i]=cv2.warpAffine(a[...,i],np.array([[sg,0,W/2*(1-sg)],[0,sg,H/2*(1-sg)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        yy,xx=np.mgrid[0:H,0:W].astype('f4'); v=((xx/W-.5)/.62)**2+((yy/H-.5)/.66)**2; a=a*(1-.30*np.clip(v-.25,0,2))[...,None]; r=np.random.default_rng(1000+fr); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),.75*max(k,.5))*1.7; l=l[...,0]; return a+(g*.016*(.35+1.1*np.sqrt(np.clip(l,0,1))*(1.2-l)))[...,None]
    MIX=[(2.70,2.88),(16.17,16.33),(19.66,19.92),(25.80,26.10)]; wm=None
    def frame(s,t,N=16,fr=0):
        a,X=s.hdr(t,N)
        for x0,x1 in s.MIX:
            if x0<t<x1:
                c=[v for v in CUT.values() if x0<v<x1][0]; k=(t-x0)/(x1-x0); o=c+1e-3 if t<c else c-1e-3; b,_=s.hdr(o,N); a=a*(1-k)+b*k if t<c else a*k+b*(1-k)
        a=s.post(a,X,t,fr)
        if s.wm is None:
            p='../v3/wm.ttf'; import os; fz=int(24*s.W/1080); f=ImageFont.truetype(p,fz) if os.path.exists(p) else ImageFont.load_default(fz); im=Image.new('L',(s.W,s.H),0); d=ImageDraw.Draw(im); tw=sum(d.textlength(c,font=f) for c in 'dagg_iq'); sp=9*s.W/1080; x=(s.W-tw-sp*6)/2
            for c in 'dagg_iq': d.text((x,s.H*.845),c,font=f,fill=255); x+=d.textlength(c,font=f)+sp
            s.wm=np.array(im).astype('f4')[...,None]/255
        a=a+s.wm*.26*(1-a); return (np.clip(a,0,1)[...,::-1]*255+.5).astype('u1')
if __name__=='__main__':
    import time; W=int(sys.argv[2]); F=Film(W,W*16//9); o=[]
    for t in map(float,sys.argv[3].split(',')): a=time.time(); x=F.frame(t,int(sys.argv[4]) if len(sys.argv)>4 else 6); cv2.putText(x,f'{t:.2f}',(6,20),0,.5,(0,255,255),1); o.append(x); print(t,world(t),round(time.time()-a,2),flush=True)
    c=min(len(o),8); o+=[o[0]*0]*((-len(o))%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]))

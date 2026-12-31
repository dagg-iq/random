from eng import *; from PIL import Image,ImageDraw,ImageFont
DST=[None]; RK='../fonts/ArefRuqaa-700.ttf'
ss=lambda x,a,b: np.clip((np.asarray(x,float)-a)/(b-a+1e-9),0,1)
def s3(x,a,b): u=ss(x,a,b); return u*u*(3-2*u)
def s5(x,a,b): u=ss(x,a,b); return u*u*u*(u*(6*u-15)+10)
def eo(x,a,b,p=3): return 1-(1-ss(x,a,b))**p
# ------------------------------------------------------------------ a photograph with real relief
VS_H='''uniform mat4 VP; uniform vec3 O; uniform vec2 S; uniform float rel; in vec2 q; in float d; in vec3 nn; out vec2 U; out vec3 W; out vec3 N; void main(){U=q; W=O+vec3(-(d-.5)*rel,-(q.x-.5)*S.x,(1.-q.y)*S.y); N=nn; gl_Position=VP*vec4(W,1);}'''
FS_H='''uniform sampler2D T; uniform sampler2D NZ; uniform float O2,S2,edg,dw; uniform float er,gain,rim,warm,bot,lift; uniform float face,side; in vec2 U; in vec3 W; in vec3 N; out vec4 o;
void main(){ vec4 c=texture(T,U); float a=c.a; float th=texture(NZ,U).r; float e=er*1.12-.06; float k=smoothstep(e-.012,e+.012,th); a*=k; a*=smoothstep(bot,bot+.10,1.-U.y); if(a<.004)discard;
 float L=pow(c.r,2.2); L=mix(L*L*1.25,L,.42+.58*L); vec3 n=normalize(N); float key=keylit(W+vec3(-.25,0,0)); float kd=max(dot(n,normalize(vec3(-.55,.38,.75))),0.); float sd=sunlit(W,.10);
 float bk=c.g; // distance to silhouette
 vec3 lit=cAmb*uAmb*1.7+cKey*uKey*(.12+1.25*kd*key)*1.05*face+cSun*uSun*sd*(.2+max(dot(n,vec3(-.3,.75,.55)),0.))*1.2;
 float sh=mix(1.,mix(.05,1.30,smoothstep(-.46,.34,(W.y-O2)/S2)),side)*mix(.05,1.,smoothstep(.04,.46,1.-U.y))*mix(1.,smoothstep(.02,.40,U.x),smoothstep(.50,.72,U.y)*edg); if(edg<.5) sh=mix(.42,1.12,smoothstep(.22,.55,U.x))*mix(.08,1.,smoothstep(.02,.40,1.-U.y)); lit*=sh; if(dw>.5){ if(a<.5)discard; o=vec4(0.,0.,0.,length(W-E)); return; } vec3 r=L*lit*gain+cBack*uBack*rim*exp(-bk*85.)*.9*smoothstep(.05,.4,1.-U.y)+vec3(L*lift);
 float em=exp(-max(th-e,0.)*42.)*step(.001,er)*step(er,.999); r+=em*mix(vec3(.75,.85,1.),vec3(1.,.62,.25),warm)*(.25+L)*.40;
 o=vec4(fogc(r,W),a); } '''
class Photo:
    def __init__(s,n,H,seed,eye,shift=(0,0),rel=.55,mat=None):
        """n: prepared file g/ph{n}.npz (lum, alpha, depth, edge)"""
        Z=np.load(f'g/ph{n}.npz'); L,A,D,E=[Z[k].astype('f4') for k in('L','A','D','E')]; h,w=L.shape; s.L,s.A,s.D=L,A,D; s.H=H; s.Wd=H*w/h; s.O=np.array((HX,shift[0],FL+.02+shift[1])); s.rel=rel
        t=np.stack([L,np.clip(E,0,1),L*0,A],-1); t=(t*255).astype('u1'); s.t=ctx.texture((w,h),4,t.tobytes()); s.t.build_mipmaps(); s.t.anisotropy=8; s.t.repeat_x=s.t.repeat_y=False
        # order in which he is forgotten: from the outside in, the eyes last
        yy,xx=np.mgrid[0:h,0:w]/np.array([h,h],float)[:,None,None]; ey,ex=eye; r=np.hypot((xx-ex)*1.05,yy-ey); r=np.clip(r/.62,0,1); nz=fbm(xx*9+seed,yy*9,seed)*.6+fbm(xx*34,yy*34+seed,seed+1)*.4; nz=(nz-nz.min())/(nz.max()-nz.min()); T=.62*(1-r)+.38*nz; ok=A>.3; o=np.sort(T[ok]); T=np.interp(T,o,np.linspace(0,1,len(o))); s.T=T.astype('f4'); s.nz=ctx.texture((w,h),1,T.astype('f4').tobytes(),dtype='f4'); s.nz.repeat_x=s.nz.repeat_y=False
        gx,gy=np.meshgrid(np.linspace(0,1,180),np.linspace(0,1,220)); ds=cv2.GaussianBlur(D,(0,0),h/250); d=cv2.remap(ds,(gx*(w-1)).astype('f4'),(gy*(h-1)).astype('f4'),1); dz=cv2.GaussianBlur(D,(0,0),h/160)*rel; ny=np.gradient(dz,axis=1)/(s.Wd/w); nz_=-np.gradient(dz,axis=0)/(H/h)
        N=np.stack([-np.ones_like(ny),ny*.9,-nz_*.9],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); nn=cv2.remap(N.astype('f4'),(gx*(w-1)).astype('f4'),(gy*(h-1)).astype('f4'),1)
        # image right = -y : slope along image x gives +y component sign
        v=np.concatenate([np.stack([gx,gy,d],-1),nn],-1).reshape(-1,6).astype('f4'); nx,ny_=180,220; i=(np.arange(ny_-1)[:,None]*nx+np.arange(nx-1)).ravel(); id=np.stack([i,i+nx,i+nx+1,i,i+nx+1,i+1],-1).astype('i4')
        s.p=prog(VS_H,FS_H); s.v=ctx.vertex_array(s.p,[(buf(v),'2f 1f 3f','q','d','nn')],buf(id))
    def world(s,u,v):
        h,w=s.L.shape; i=(v*(h-1)).astype(int); j=(u*(w-1)).astype(int); return np.stack([s.O[0]-(s.D[i,j]-.5)*s.rel,s.O[1]-(u-.5)*s.Wd,s.O[2]+(1-v)*s.H],-1)
    def draw(s,VP,U,**k):
        s.p['VP'].write(VP); setu(s.p,**U); setu(s.p,O=s.O,S=(s.Wd,s.H),rel=s.rel,O2=s.O[1],S2=s.Wd,**{**dict(er=0.,gain=1.,rim=1.,warm=0.,bot=0.,lift=0.,face=1.,side=1.,edg=1.),**k}); s.t.use(0); s.nz.use(1); s.p['T']=0; s.p['NZ']=1; ctx.enable(M.BLEND); ctx.blend_func=M.SRC_ALPHA,M.ONE_MINUS_SRC_ALPHA,M.ZERO,M.ONE; s.p['dw']=0.; s.v.render(); ctx.enable(M.BLEND); ctx.blend_func=M.ZERO,M.ONE,M.ONE,M.ZERO; ctx.depth_func='<='; s.p['dw']=1.; s.v.render(); ctx.depth_func='<'; ctx.disable(M.BLEND)
# ------------------------------------------------------------------ words standing in the space
VS_T='uniform mat4 VP; uniform vec3 C; uniform vec2 S; uniform float dx; uniform vec3 Rw,Uw,Fw; in vec2 q; out vec2 U; out vec3 W; void main(){U=q; W=C+Fw*dx+Rw*(q.x-.5)*S.x+Uw*(.5-q.y)*S.y; gl_Position=VP*vec4(W,1);}'
FS_T='''uniform sampler2D T; uniform float inn,ou,I,shade,fog,asp,dw,shd; uniform vec3 col; in vec2 U; in vec3 W; out vec4 o;
void main(){ float a=texture(T,U).r; float bl=textureLod(T,U,5.5).r; vec2 q=vec2(U.x*asp,U.y); float nz=fb(q*7.)*.7+n2(q*40.)*.3;
 float w=(1.-U.x)*.55+nz*.45; float k=smoothstep(w-.10,w+.02,inn*1.14-.02); if(shd>0.){ float b=textureLod(T,U,4.6).r*.55+textureLod(T,U,6.).r*.7; o=vec4(0.,0.,0.,clamp(b*1.2,0.,1.)*shd*smoothstep(0.,.7,inn)*(1.-smoothstep(0.,.7,ou))); return; } float front=exp(-abs(inn*1.14-.06-w)*14.)*step(inn,.999);
 float z=smoothstep(ou*1.2-.2,ou*1.2+.0,nz); a=mix(bl,a,smoothstep(.0,.65,inn)); a*=k*z; if(a<.004)discard; if(dw>.5){ if(a<.5)discard; o=vec4(0.,0.,0.,length(W-E)); return; }
 vec3 r=col*I*shade*(1.+front*2.6+(1.-U.y)*.12)+col*(1.-shade)*.0; vec3 f=fogc(r,W); o=vec4(mix(r,f,fog),a);} '''
def waw(a,fs,p,mx=.5):
    """the font leaves a wide hole after a leading waw: slide the waw in until it sits with its own word"""
    n,l,st,_=cv2.connectedComponentsWithStats((a>40).astype('u1')); big=[i for i in range(1,n) if st[i,4]>fs*fs*.012]; i=max(big,key=lambda j:st[j,0]+st[j,2]); m=cv2.dilate((l==i).astype('u1'),np.ones((5,5)))>0; w=np.where(m,a,0); r=np.where(m,0,a); d=cv2.distanceTransform((r<=40).astype('u1'),cv2.DIST_L2,5); ys,xs=np.nonzero(w>40); k=0
    while xs.min()-k-1>0 and d[ys,xs-k-1].min()>fs*.075 and k<fs*mx: k+=1
    o=np.maximum(r,np.roll(w,-k,1)); c=np.nonzero(o.max(0)>8)[0]; return np.ascontiguousarray(o[:,:min(o.shape[1],c.max()+p)])
class Words:
    def __init__(s): s.p=prog(VS_T,FS_T); s.v=ctx.vertex_array(s.p,[(buf(np.array([0,0,1,0,0,1,1,1],'f4')),'2f','q')]); s.c={}
    def tex(s,w,fs=420,fn=RK):
        if (w,fn) not in s.c:
            f=ImageFont.truetype(fn,fs,layout_engine=ImageFont.Layout.RAQM); kw=dict(direction='rtl',language='ar'); b=f.getbbox(w,anchor='ls',**kw); p=60; W,H=b[2]-b[0]+2*p,int(fs*2.10); im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((p-b[0],int(fs*1.50)),w,font=f,fill=255,anchor='ls',**kw); a=waw(np.array(im),fs,p,.27 if w=='وتُنسى' else .5) if w[0]=='و' and w!='ولا' else np.array(im); W=a.shape[1]; t=ctx.texture((W,H),1,a.tobytes(),alignment=1); t.build_mipmaps(); t.anisotropy=8; t.repeat_x=t.repeat_y=False; s.c[(w,fn)]=(t,W/fs,H/fs,(W-2*p)/fs,p/fs)
        return s.c[(w,fn)]
    def line(s,txt,times,c,size,gap=.20):
        """c = centre of the line (x,y,z of baseline middle); size = font size in world units -> word quads"""
        ws=txt.split(' '); T=[s.tex(w) for w in ws]; tot=sum(t[3] for t in T)+gap*(len(ws)-1); r=tot/2; Q=[]
        for w,t,tm in zip(ws,T,times):
            cx=r-t[3]/2; r-=t[3]+gap; Q.append(dict(w=w,t=tm,C=(c[0],c[1]-cx*size,c[2]+(1.50-2.10/2)*size),S=(t[1]*size,t[2]*size),size=size))
        return Q
    def draw(s,VP,U,Q,t,out,od,I=1.5,col=(1.,.965,.91),fog=.6,ind=.55,thick=.05,drift=.0,shd=.0,B=None):
        s.p['VP'].write(VP); setu(s.p,**U); ctx.enable(M.BLEND); ctx.blend_func=M.SRC_ALPHA,M.ONE_MINUS_SRC_ALPHA,M.ZERO,M.ONE; fb=ctx.fbo
        for q in Q:
            i=float(ss(t,q['t']-.06,q['t']-.06+ind)); u=float(ss(t,out,out+od))
            if i<=0 or u>=1: continue
            i=1-(1-i)**1.8; s.c[(q['w'],RK)][0].use(0); setu(s.p,C=q['C'],S=q['S'],inn=i,ou=u,I=I*(1+.0*i),fog=fog,col=col,asp=q['S'][0]/q['S'][1]); z=(1-i)*.35*q['size']-u*drift
            s.p['dw']=0.; setu(s.p,Rw=(0,-1,0) if B is None else B[0],Uw=(0,0,1) if B is None else B[1],Fw=(1,0,0) if B is None else B[2])
            if shd>0: fb.depth_mask=False; setu(s.p,shd=shd,dx=.02); s.v.render(M.TRIANGLE_STRIP); fb.depth_mask=True
            setu(s.p,shd=0.)
            for k in range(4,-1,-1): setu(s.p,dx=z+k*thick*q['size']/4,shade=1. if k==0 else .34-.05*k); s.v.render(M.TRIANGLE_STRIP)
            ctx.enable(M.BLEND); ctx.blend_func=M.ZERO,M.ONE,M.ONE,M.ZERO; ctx.depth_func='<='; s.p['dw']=1.; s.v.render(M.TRIANGLE_STRIP); ctx.depth_func='<'; ctx.blend_func=M.SRC_ALPHA,M.ONE_MINUS_SRC_ALPHA,M.ZERO,M.ONE
        ctx.disable(M.BLEND)
# ------------------------------------------------------------------ sprites with an analytic lens blur (snow, letters)
VS_S='''uniform mat4 VP,VP0; uniform vec2 px; uniform float foc,ap,K; in vec2 q; in vec3 a; in vec3 a0; in vec4 m; out vec2 U; out vec3 W; out float dd,co,al; flat out vec4 G; uniform vec3 Eye;
void main(){ vec4 c=VP*vec4(a,1),c0=VP0*vec4(a0,1); W=a; G=m; dd=c.w; if(c.w<.12||c0.w<.12){gl_Position=vec4(9.);return;} vec2 s=c.xy/c.w*px*.5,s0=c0.xy/c0.w*px*.5; vec2 v=s-s0; float vl=length(v); vec2 e=vl>.01?v/vl:vec2(1,0),n=vec2(-e.y,e.x);
 float r=m.x*K/c.w; float cc=ap*abs(c.w-foc)/(c.w*foc)*K; co=cc/max(r,.001); float R=max(sqrt(r*r+cc*cc),.85); al=min(r*r/(R*R),1.); 
#ifdef LET
 float cs=cos(m.z),sn=sin(m.z); vec2 qq=mat2(cs,sn,-sn,cs)*q; float ex=1.+min(cc/max(r,.001),6.); U=q*ex; float rr=max(r,1.1)*ex; al=1./(1.+pow(cc/max(r,.5),2.)*1.1)*min(1.,r/1.1)*min(1.,r/1.1); vec2 p=s+(e*dot(qq,e)*(rr+vl*.35)+n*dot(qq,n)*rr);
#else
 U=q; al*=R/(R+vl*.5); vec2 p=mix(s0,s,.5)+e*q.x*(R+vl*.5)+n*q.y*R;
#endif
 gl_Position=vec4(p/(px*.5),0,1);} '''
FS_S='''uniform sampler2D D,A; uniform float I,sp; in vec2 U; in vec3 W; in float dd,co,al; flat in vec4 G; out vec4 o;
void main(){ float z=texelFetch(D,ivec2(gl_FragCoord.xy),0).a; float vis=clamp((z-dd)/sp+1.,0.,1.); float a;
#ifdef LET
 if(max(abs(U.x),abs(U.y))>1.6+0.*co)discard; vec2 g=(U*.5+.5); float so=.10+min(co,6.)*.16; vec2 cell=vec2(mod(G.y,8.),floor(G.y/8.)); vec2 gc=clamp(g,.02,.98); float sd=textureLod(A,(cell+gc)/8.,0.).r; float od=length(max(abs(U)-1.,0.)); a=smoothstep(.5-so,.5+so,sd-od*.8)*al*smoothstep(.0,.16,G.w); 
 vec3 l=(cAmb*uAmb*2.+cKey*uKey*(.25+1.6*keylit(W))+cSun*uSun*sunlit(W,.2)*2.6+cBack*uBack*.25)*G.w+cBack*0.; vec3 r=l*I;
#else
 float d=length(U); a=co>1.?smoothstep(1.,.86,d)*(.8+.25*smoothstep(.5,.95,d)):exp(-d*d*2.6); a*=al*G.w; vec3 r=(cAmb*uAmb*1.6+cKey*uKey*(.06+3.2*keylit(W))+cSun*uSun*sunlit(W,.25)*4.2+cBack*uBack*.35)*I;
#endif
 a*=vis; if(a<.002)discard; r=fogc(r,W); o=vec4(r*a,a*G_ADD);} '''
def sprog(let):
    h='#version 330\n'+('#define LET\n' if let else ''); return ctx.program(vertex_shader=h+VS_S,fragment_shader=h+'#define G_ADD '+('1.' if let else '.35')+'\n'+COMMON+FS_S)
class Sprites:
    def __init__(s,n,let,atlas=None):
        s.n=n; s.p=sprog(let); s.b=ctx.buffer(reserve=n*40,dynamic=True); s.q=buf(np.array([-1,-1,1,-1,-1,1,1,1],'f4')); s.v=ctx.vertex_array(s.p,[(s.q,'2f','q'),(s.b,'3f 3f 4f/i','a','a0','m')]); s.at=atlas
    def draw(s,L,VP,VP0,U,P,P0,m,foc,ap,fy,I=1.,sp=.15):
        n=len(P); 
        if not n: return
        s.b.write(np.concatenate([P,P0,m],1).astype('f4').tobytes()); L.af.use(); 
        
        if getattr(s,'dt',None) is None: s.dt=ctx.texture((L.W,L.H),4,dtype='f4'); s.dt.filter=(M.NEAREST,M.NEAREST); s.dfb=ctx.framebuffer([s.dt])
        ctx.copy_framebuffer(s.dfb,L.af); L.af.use(); s.p['VP'].write(VP); s.p['VP0'].write(VP0); setu(s.p,**U); setu(s.p,px=(L.W,L.H),foc=foc,ap=ap,K=L.H/2/math.tan(fy/2),I=I,sp=sp,D=0,A=1); s.dt.use(0)
        if s.at: s.at.use(1)
        ctx.disable(M.DEPTH_TEST); ctx.enable(M.BLEND); ctx.blend_func=M.ONE,M.ONE_MINUS_SRC_ALPHA,M.ZERO,M.ONE; s.v.render(M.TRIANGLE_STRIP,instances=n); ctx.disable(M.BLEND)
def atlas():
    """64 pieces of the poem's own words, as distance fields"""
    W=['تُنسى','كأنّك','لم','تكن','كمصرع','طائرٍ','ككنيسةٍ','مهجورةٍ','كحبٍّ','عابرٍ','وكوردةٍ','في','الثلج','شخصاً','نصّاً','خبراً','أثراً','ولا','فأشهدُ','أنّني','حُرٌّ','وحيٌّ','حين','أُنسى']+list('تنسىكأملحبرديعوشخصثهقف'); W=(W*3)[:64]; S=128; A=np.zeros((S*8,S*8),'f4')
    for i,w in enumerate(W):
        fs=300; f=ImageFont.truetype(RK,fs,layout_engine=ImageFont.Layout.RAQM); b=f.getbbox(w,anchor='ls',direction='rtl',language='ar'); bw,bh=b[2]-b[0],b[3]-b[1]; k=880/max(bw,bh); f=ImageFont.truetype(RK,int(fs*k),layout_engine=ImageFont.Layout.RAQM); b=f.getbbox(w,anchor='ls',direction='rtl',language='ar'); im=Image.new('L',(1024,1024),0); ImageDraw.Draw(im).text((512-(b[0]+b[2])/2,512-(b[1]+b[3])/2),w,font=f,fill=255,anchor='ls',direction='rtl',language='ar'); g=(np.array(im)>127).astype('u1'); d=cv2.distanceTransform(g,2,5)-cv2.distanceTransform(1-g,2,5); d=np.clip(.5+d/110,0,1); A[(i//8)*S:(i//8+1)*S,(i%8)*S:(i%8+1)*S]=cv2.resize(d.astype('f4'),(S,S),interpolation=cv2.INTER_AREA)[::-1]
    t=ctx.texture((S*8,S*8),1,A.astype('f4').tobytes(),dtype='f4'); t.repeat_x=t.repeat_y=False; return t
# ------------------------------------------------------------------ plain lit meshes: rose, silk, doves, feathers
VS_M='uniform mat4 VP; in vec3 p; in vec3 n; in vec2 u; out vec3 N; out vec2 U; out vec3 W; void main(){N=n;U=u;W=p;gl_Position=VP*vec4(p,1);}'
FS_M='''uniform sampler2D T; uniform int H; uniform vec3 alb; uniform float trans,spec,gainm,lk; in vec3 N; in vec2 U; in vec3 W; out vec4 o;
void main(){ vec4 c=H==1?texture(T,U):vec4(alb,1.); if(c.a<.35)discard; if(H==1){ float gr=smoothstep(-.02,.10,c.g-c.r); c.rgb=mix(c.rgb*vec3(.92,.55,.6),dot(c.rgb,vec3(.33))*vec3(.62,.86,.74)*.62,gr); } vec3 V=normalize(E-W); vec3 n=normalize(N); float s=dot(n,V)<0.?-1.:1.; n*=s; vec3 Lk=normalize(vec3(-.17,.07,1.)),Lb=normalize(vec3(11.,0.,-10.)-W);
 float ks=keylit(W)*lk,sl=sunlit(W,.15); vec3 hS=normalize(V-SUN),hB=normalize(V+Lb);
 vec3 r=c.rgb*(cAmb*uAmb*(.8+.4*n.z)*1.6+cSun*uSun*sl*(max(dot(n,-SUN),0.)*3.6+trans*max(dot(-n,-SUN),0.)*2.8)+cKey*uKey*ks*(max(dot(n,Lk),0.)+trans*max(dot(-n,Lk),0.))*3.+cBack*uBack*(max(dot(n,Lb),0.)*1.0+trans*max(dot(-n,Lb),0.)*1.5+.06));
 r+=spec*(cSun*uSun*sl*pow(max(dot(n,hS),0.),26.)*2.2+cBack*uBack*pow(max(dot(n,hB),0.),18.)*1.1); r*=gainm; o=vec4(fogc(r,W),length(W-E)); }'''
class Mesh:
    P=None
    def __init__(s,nv,idx,tex_=None):
        if Mesh.P is None: Mesh.P=prog(VS_M,FS_M)
        s.b=ctx.buffer(reserve=nv*32,dynamic=True); s.v=ctx.vertex_array(Mesh.P,[(s.b,'3f 3f 2f','p','n','u')],buf(idx.astype('i4')) if idx is not None else None); s.t=tex_; s.n=nv
    def put(s,p,n,u=None): s.b.write(np.concatenate([p,n,np.zeros((len(p),2)) if u is None else u],1).astype('f4').tobytes())
    def draw(s,VP,U,alb=(1,1,1),trans=.3,spec=.0,gain=1.,lk=1.):
        q=Mesh.P; q['VP'].write(VP); setu(q,**U); setu(q,H=1 if s.t else 0,alb=alb,trans=trans,spec=spec,gainm=gain,lk=lk)
        if s.t: s.t.use(0)
        s.v.render()
def vnorm(v,t):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
    for k in range(3): 
        for a in range(3): n[:,a]+=np.bincount(t[:,k],f[:,a],len(v))
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)

# «الخسوف» : open-sky worlds. true lens accumulation, photographic skies, NASA moon, ray-marched cloud sea.
from els import *
CW='''
#define PI 3.14159265
uniform vec3 E; uniform float tm; uniform vec3 Ld,Lc,Rd,Rc,Ac,Fg; uniform float fgk;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n2(p);p=p*2.03+17.;a*=.5;}return s/.94;}
vec3 fogc(vec3 c,vec3 P){ return mix(c,Fg,1.-exp(-length(P-E)*fgk)); }
'''
def prw(vs,fs): return ctx.program(vertex_shader='#version 330\n'+CW+vs,fragment_shader='#version 330\n'+CW+fs)
QUAD=lambda: buf(np.array([-1,-1,3,-1,-1,3],'f4'))
def basis(e,q,roll=0.):
    f=q-e; f=f/np.linalg.norm(f); up0=np.array((0,0,1.)); r=np.cross(f,up0); r/=np.linalg.norm(r); u=np.cross(r,f); c,s_=math.cos(roll),math.sin(roll); return r*c+u*s_,u*c-r*s_,f
def rigr(e,t,fy,asp,rx=0,ry=0,foc=5.,roll=0.):
    r,u,f=basis(e,t,roll); e2=e+r*rx+u*ry; P=persp(fy,asp,.03,900.).astype('f8'); tn=math.tan(fy/2); P[0,2]=-rx/(foc*tn*asp); P[1,2]=-ry/(foc*tn)
    V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=r,u,-f; V[:3,3]=-V[:3,:3]@e2; return e2,P@V
class Sky:
    def __init__(s,n):
        a=np.load(f'sky/{n}.npy'); h,w=a.shape[:2]; s.t=ctx.texture((w,h),3,np.ascontiguousarray(np.minimum(a,60.)).tobytes(),dtype='f2',alignment=1); s.t.build_mipmaps(); s.t.repeat_y=False
        s.p=prw('in vec2 p; out vec2 u; void main(){u=p;gl_Position=vec4(p,.99999,1);}','''uniform sampler2D T; uniform vec3 R,Up,F; uniform vec2 tn,j; uniform float yaw,pit,gain,sat,con,hz; uniform vec3 tint; in vec2 u; out vec4 o;
        void main(){ vec2 q=u+j; vec3 d=normalize(F+R*q.x*tn.x+Up*q.y*tn.y); float c=cos(pit),s=sin(pit); d=vec3(d.x*c+d.z*s,d.y,-d.x*s+d.z*c); float lo=atan(d.y,d.x)+yaw,la=asin(clamp(d.z,-1.,1.)); float vv=.5-la/PI,bl=max(vv-hz,0.); vec2 U=vec2(.5-lo/(2.*PI),min(vv,hz-bl*.5)); vec3 k=mix(textureLod(T,U,clamp(bl*260.,0.,6.)).rgb,textureLod(T,U,7.).rgb,smoothstep(.0,.03,bl))*mix(1.,.30,smoothstep(0.,.05,bl)); float mk=max(k.r,max(k.g,k.b)); k=mix(k,mk*vec3(1.,.74,.46),smoothstep(1.5,5.,mk)); k*=min(1.,6./max(mk,.01)); float l=dot(k,vec3(.3,.55,.15)); k=mix(vec3(l),k,sat); k=pow(max(k,0.),vec3(con))*gain*tint; o=vec4(k,800.);}''')
        s.v=ctx.vertex_array(s.p,[(QUAD(),'2f','p')])
    def draw(s,R,Up,F,ty,asp,j=(0,0),**k):
        setu(s.p,R=R,Up=Up,F=F,tn=(ty*asp,ty),j=j,**{**dict(hz=.46,yaw=0.,pit=0.,gain=1.,sat=1.,con=1.,tint=(1.,1.,1.)),**k}); s.t.use(0); ctx.depth_mask=False; ctx.disable(M.DEPTH_TEST); s.v.render(); ctx.enable(M.DEPTH_TEST)
class Moon:
    def __init__(s):
        v=np.load('g/moon.npz')['v0']; a=np.load('g/moon_0.npy')[...,:3]; a=cv2.resize(a,(4096,2048),interpolation=cv2.INTER_CUBIC); r=np.random.default_rng(1); a=a.astype('f4'); a+=1.0*(a-cv2.GaussianBlur(a,(0,0),9)); a=np.clip(a,0,255).astype('u1')
        s.t=tex(a); s.p=prw('uniform mat4 VP; uniform vec3 C; uniform float S; uniform mat3 Q; in vec3 p; in vec3 n; in vec2 u; out vec3 N,W,Y; out vec2 U; void main(){N=Q*n;U=u;Y=Q*p/1.5;W=C+Q*p*S/1.5;gl_Position=VP*vec4(W,1);}',
        '''uniform sampler2D T; uniform vec3 C; uniform float S,I,ecl,red,cor; uniform vec3 sc; in vec3 N,W,Y; in vec2 U; out vec4 o;
        void main(){ float l=texture(T,U).g; l=pow(l*1.5,1.55); vec3 n=normalize(N),V=normalize(E-W); float nl=max(dot(n,Ld),0.); float nv=max(dot(normalize(Y),V),0.); float ls=nl/(nl+max(nv,.12))*1.55; vec3 c=vec3(1.,.985,.95)*l*ls*I;
         // the shadow of the earth
         vec3 q=Y-sc; q-=V*dot(q,V); float d=length(q); float sh=smoothstep(ecl-.035,ecl+.42,d); float um=smoothstep(ecl+.05,ecl-.30,d); vec3 cop=vec3(1.0,.20,.055)*l*.16*red*(.35+.9*smoothstep(ecl-1.5,ecl,d)); c=c*sh+cop*um; o=vec4(c,790.);}''')
        s.v=ctx.vertex_array(s.p,[(buf(v),'3f 3f 2f','p','n','u')])
    def draw(s,VP,U,C,S,Q,**k): s.p['VP'].write(VP); setu(s.p,**U); s.p['Q'].write(np.asarray(Q,'f4').T.tobytes()); setu(s.p,C=C,S=S,**{**dict(I=1.,ecl=-9.,red=0.,sc=(0.,0.,0.)),**k}); s.t.use(0); s.v.render()
VP_='''uniform mat4 VP; uniform vec3 O,Rx,Ux,Fx; uniform vec2 S; uniform float rel; in vec2 q; in float d; in vec3 nn; out vec2 U; out vec3 W; out vec3 N; void main(){U=q; W=O+Rx*(q.x-.5)*S.x+Ux*(1.-q.y)*S.y+Fx*(d-.5)*rel; N=nn.x*Rx+nn.y*Ux+nn.z*Fx; gl_Position=VP*vec4(W,1);}'''
FP_='''uniform sampler2D T,NZ,NM; uniform vec3 Rx,Ux,Fx; uniform float dw,er,gain,rim,rw,bot,botw,wrap,em_,ink; uniform vec3 emc; in vec2 U; in vec3 W; in vec3 N; out vec4 o;
void main(){ vec4 c=texture(T,U); float a=c.a; float th=texture(NZ,U).r; float e=er*1.12-.06; a*=smoothstep(e-.012,e+.012,th); a*=smoothstep(bot,bot+botw,1.-U.y+.05*(fb(U*7.+tm*.05)-.5)); if(a<.004)discard; if(dw>.5){ if(a<.5)discard; o=vec4(0.,0.,0.,length(W-E)); return; }
 float L=pow(c.r,2.2); vec4 m=texture(NM,U); vec3 n=normalize(Rx*(m.x*2.-1.)+Ux*(m.y*2.-1.)+Fx*max(m.z*2.-1.,.05)); vec2 so=(texture(NM,U,3.).ba*2.-1.);
 float k=max((dot(n,Ld)+wrap)/(1.+wrap),0.); vec3 lit=Ac*(.6+.4*dot(n,Ux))+Lc*k*k*(3.-2.*k)*1.15;
 float ed=c.g; vec3 r=L*lit*gain; vec2 R2=vec2(dot(Rd,Rx),dot(Rd,Ux)); vec2 sn=normalize(vec2(m.x*2.-1.,m.y*2.-1.)+1e-4); float fr=1.-clamp(dot(n,Fx),0.,1.); float dirr=clamp(dot(sn,normalize(R2+1e-4))*.6+.5,0.,1.);
 r+=Rc*rim*dirr*(exp(-ed*rw)*.85+pow(fr,3.)*.25)*(.25+1.5*L+.35*exp(-ed*rw*2.5));
 float b=exp(-max(th-e,0.)*42.)*step(.001,er)*step(er,.999); r+=b*emc*(.25+L)*em_; o=vec4(fogc(r,W),a);} '''
class Bust:
    def __init__(s,n,eye,seed=3,rel=.9,nk=1.,dk=1.):
        Z=np.load(f'g/ph{n}.npz'); L,A,D,E=[Z[k].astype('f4') for k in 'LADE']; h,w=L.shape; s.L,s.A,s.D=L,A,D; s.asp=w/h; s.rel=rel; t=(np.stack([L,np.clip(E,0,1),L*0,A],-1)*255).astype('u1'); s.t=ctx.texture((w,h),4,t.tobytes()); s.t.build_mipmaps(); s.t.anisotropy=8; s.t.repeat_x=s.t.repeat_y=False
        yy,xx=np.mgrid[0:h,0:w]/np.array([h,h],float)[:,None,None]; ey,ex=eye; r=np.clip(np.hypot((xx-ex)*1.05,yy-ey)/.62,0,1); nz=fbm(xx*9+seed,yy*9,seed)*.6+fbm(xx*34,yy*34+seed,seed+1)*.4; nz=(nz-nz.min())/(nz.max()-nz.min()); T=.62*(1-r)+.38*nz; o=np.sort(T[A>.3][::7]); T=np.interp(T,o,np.linspace(0,1,len(o))); s.T=T.astype('f4'); s.nz=ctx.texture((w,h),1,s.T.tobytes(),dtype='f4'); s.nz.repeat_x=s.nz.repeat_y=False
        nm=Z['N'].astype('f4') if 'N' in Z else None
        if nm is None:
            dz=cv2.GaussianBlur(D,(0,0),h/170)*rel*h*nk; lz=cv2.GaussianBlur(L,(0,0),h/500)*h*.010*dk; q=dz+lz; nx=-cv2.Sobel(q,5,1,0,ksize=3)/8; ny=cv2.Sobel(q,5,0,1,ksize=3)/8; nm=np.stack([nx,ny,np.ones_like(nx)],-1); nm/=np.linalg.norm(nm,axis=-1,keepdims=True)
        s.N=nm; s.nm=ctx.texture((w,h),4,(np.dstack([nm*.5+.5,L*0+1])*255).astype('u1').tobytes()); s.nm.build_mipmaps(); s.nm.repeat_x=s.nm.repeat_y=False
        nx_,ny_=200,240; gx,gy=np.meshgrid(np.linspace(0,1,nx_),np.linspace(0,1,ny_)); d=cv2.remap(cv2.GaussianBlur(D,(0,0),h/250),(gx*(w-1)).astype('f4'),(gy*(h-1)).astype('f4'),1); v=np.concatenate([np.stack([gx,gy,d],-1),np.zeros((ny_,nx_,3))],-1).reshape(-1,6).astype('f4'); i=(np.arange(ny_-1)[:,None]*nx_+np.arange(nx_-1)).ravel(); id=np.stack([i,i+nx_,i+nx_+1,i,i+nx_+1,i+1],-1).astype('i4')
        s.p=prw(VP_,FP_); s.v=ctx.vertex_array(s.p,[(buf(v),'2f 1f 3x4','q','d')],buf(id))
    def place(s,O,H,yaw=0.):
        """O : centre of the base; faces -x turned by yaw"""
        s.O=np.array(O,float); s.H=H; s.W=H*s.asp; c,k=math.cos(yaw),math.sin(yaw); s.F=np.array((-c,-k,0.)); s.R=np.array((k,-c,0.)); s.Up=np.array((0,0,1.))
    def world(s,u,v):
        h,w=s.L.shape; d=s.D[(v*(h-1)).astype(int),(u*(w-1)).astype(int)]; return s.O+s.R*((u-.5)*s.W)[...,None]+s.Up*((1-v)*s.H)[...,None]+s.F*((d-.5)*s.rel*s.H/4.6)[...,None]
    def draw(s,VP,U,**k):
        s.p['VP'].write(VP); setu(s.p,**U); setu(s.p,O=s.O,Rx=s.R,Ux=s.Up,Fx=s.F,S=(s.W,s.H),rel=s.rel*s.H/4.6,**{**dict(er=0.,gain=1.,rim=1.,rw=60.,bot=0.,botw=.12,wrap=.15,em_=.4,emc=(.75,.85,1.)),**k}); s.t.use(0); s.nz.use(1); s.nm.use(2); setu(s.p,T=0,NZ=1,NM=2); ctx.enable(M.BLEND); ctx.blend_func=M.SRC_ALPHA,M.ONE_MINUS_SRC_ALPHA,M.ZERO,M.ONE; s.p['dw']=0.; s.v.render(); ctx.blend_func=M.ZERO,M.ONE,M.ONE,M.ZERO; ctx.depth_func='<='; s.p['dw']=1.; s.v.render(); ctx.depth_func='<'; ctx.disable(M.BLEND)
FC_='''uniform sampler2D D; uniform sampler3D N3; uniform vec3 R,Up,F; uniform vec2 tn; uniform float z0,th,cov,dens,far,sc,seed; uniform vec3 cL,cA,cB; uniform vec4 hole; uniform vec3 wind; in vec2 u; out vec4 o;
float den(vec3 p,bool hi){ float h=(p.z-z0)/th; vec3 q=p*sc+wind; float hump=textureLod(N3,vec3(q.xy*.21,.37),0.).r; float top=.32+.68*hump; float hh=h/top; if(hh>1.||h<-.6)return 0.; float b=textureLod(N3,q*vec3(1.,1.,1.15),0.).r; float pr=smoothstep(1.,.35,hh); float c=cov*pr; float d=clamp((b-(1.-c))/max(c,.05),0.,1.)*pr; if(hi&&d>0.){ float w=textureLod(N3,q*4.3+vec3(0,0,tm*.02),0.).g; float w2=textureLod(N3,q*11.+vec3(tm*.03,0,0),0.).g; d=clamp(d-(1.-w)*.46*(1.-d)-(1.-w2)*.17*(1.-d),0.,1.);} float ho=hole.w*exp(-dot(p.xy-hole.xy,p.xy-hole.xy)/(hole.z*hole.z)); return d*(1.-ho); }
float hg(float c,float g){return (1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.25;}
void main(){ vec3 rd=normalize(F+R*u.x*tn.x+Up*u.y*tn.y); float L=min(texture(D,u*.5+.5).a,far); float zt=z0+th,zb=z0-.55*th; float t0=0.,t1=L; if(abs(rd.z)>1e-4){ float a=(zt-E.z)/rd.z,b=(zb-E.z)/rd.z; float n=min(a,b),x=max(a,b); t0=max(t0,n); t1=min(t1,x);} else if(E.z>zt){o=vec4(0,0,0,1);return;} if(t1<=t0){o=vec4(0,0,0,1);return;}
 float ph=mix(hg(dot(rd,Ld),.72),hg(dot(rd,Ld),-.15),.45)*4.; float j=fract(52.9829189*fract(dot(gl_FragCoord.xy+seed*5.588,vec2(.06711056,.00583715)))); const int K=60; vec3 s=vec3(0.); float T=1.; float t=t0+.02; float len=t1-t0; float st=len/float(K); st=max(st,.05); t+=st*j; 
 for(int i=0;i<K;i++){ if(t>t1||T<.02)break; vec3 p=E+rd*t; float d=den(p,true); if(d>.002){ float od=0.; float ls=.16*th; for(int k=1;k<=5;k++){ od+=den(p+Ld*ls*float(k*k)*.42,false)*ls*float(2*k-1)*.42; } od*=dens; float be=max(exp(-od),.28*exp(-od*.25)); float pw=1.-.75*exp(-d*dens*.9); float h=clamp((p.z-z0)/th,0.,1.); vec3 li=cL*be*pw*ph+cA*(.25+.75*h)+cB*exp(-max(h,0.)*3.); float a=1.-exp(-d*dens*st); vec3 cc=li; float fg=1.-exp(-t*fgk); cc=mix(cc,Fg,fg); s+=T*a*cc; T*=1.-a; } t+=st*(1.+.0*t); }
 o=vec4(s,T);} '''
class Clouds:
    def __init__(s,W,H,sc=2):
        n=np.load('g/noise.npy'); s.t3=ctx.texture3d(n.shape[:3],2,n.tobytes(),alignment=1); s.t3.repeat_x=s.t3.repeat_y=s.t3.repeat_z=True; s.t3.filter=M.LINEAR,M.LINEAR; s.W,s.H=W,H; s.w,s.h=W//sc,H//sc; s.c=ctx.texture((s.w,s.h),4,dtype='f2'); s.f=ctx.framebuffer([s.c]); s.p=prw('in vec2 p; out vec2 u; void main(){u=p;gl_Position=vec4(p,0,1);}',FC_); s.v=ctx.vertex_array(s.p,[(QUAD(),'2f','p')])
    def render(s,D,U,R,Up,F,ty,**k):
        s.f.use(); ctx.disable(M.DEPTH_TEST); ctx.disable(M.BLEND); D.use(0); s.t3.use(1); setu(s.p,**U); setu(s.p,D=0,N3=1,R=R,Up=Up,F=F,tn=(ty*s.W/s.H,ty),**{**dict(z0=0.,th=2.,cov=.75,dens=2.2,far=70.,sc=.11,seed=0.,cL=(1.,1.,1.),cA=(.1,.1,.1),cB=(0.,0.,0.),hole=(0.,0.,1.,0.),wind=(0.,0.,0.)),**k}); s.v.render()
        b=np.frombuffer(s.c.read(),'f2').reshape(s.h,s.w,4).astype('f4'); b=cv2.GaussianBlur(b,(0,0),1.1); b=cv2.resize(b,(s.W,s.H),interpolation=cv2.INTER_CUBIC); return np.maximum(b[...,:3],0),np.clip(b[...,3:],0,1)

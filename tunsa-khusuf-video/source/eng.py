# «المسافة» : real 3D space, true lens (sub-frame accumulation = depth of field + motion blur + AA)
import moderngl,numpy as np,math,cv2,json
from gl import ctx,persp,look,tex
M=moderngl
HX=3.4                                   # where he stands
FL=-15.12                                # floor
SUN=np.array((.16,-.50,-.95)); SUN=SUN/np.linalg.norm(SUN)
WINS=[(-1.3,1.2),(-8.2,-5.8),(-15.2,-12.5),(-22.3,-19.6)]
COMMON='''
#define PI 3.14159265
uniform float tm; uniform vec3 E; uniform vec3 SUN; uniform float uSun; uniform vec3 cSun; uniform float uAmb; uniform vec3 cAmb; uniform float uKey; uniform vec3 cKey; uniform float uFog; uniform vec3 cFog; uniform float uBack; uniform vec3 cBack; uniform vec4 winOn; uniform float colr;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n2(p);p=p*2.03+17.;a*=.5;}return s/.94;}
float box(float x,float a,float b,float s){return smoothstep(a-s,a+s,x)*(1.-smoothstep(b-s,b+s,x));}
// light falling through the four high windows (with their stone bars) for a point in space
float sunlit(vec3 P,float soft){ float k=(5.9-P.y)/(-SUN.y); if(k<0.)return 0.; vec3 q=P-SUN*k; float r=0.;
 vec4 a=vec4(-1.3,-8.2,-15.2,-22.3),b=vec4(1.2,-5.8,-12.5,-19.6); for(int i=0;i<4;i++){ float w=box(q.x,a[i]+.12,b[i]-.12,soft); float u=(q.x-a[i])/(b[i]-a[i]); float bars=1.-.75*(1.-smoothstep(.0,soft*.55+.03,abs(fract(u*3.+.0)-.0)*min(1.,1.)))*0.; float m=min(abs(u-.333),abs(u-.667))*2.5; bars=mix(.25,1.,smoothstep(.0,.05+soft*.6,m)); float top=1.2-1.3*pow(abs(u-.5)*2.,2.); r+=w*bars*winOn[i]*box(q.z,-6.,top,soft);} return r;}
// what the light picks up from the coloured glass
vec3 stn(vec3 P){ float k=(5.9-P.y)/(-SUN.y); vec3 q=P-SUN*k; vec2 g=vec2(q.x*1.55,q.z*.80); vec3 s=vec3(0.); float w=0.; for(int a=0;a<2;a++)for(int b=0;b<2;b++){ vec2 i=floor(g-.5)+vec2(a,b); vec2 f=1.-abs(g-.5-i); float u=smoothstep(0.,1.,f.x)*smoothstep(0.,1.,f.y); float h=h1(i+11.); vec3 c=h<.24?vec3(1.5,.16,.10):h<.50?vec3(.12,.38,1.7):h<.74?vec3(1.45,.80,.16):h<.88?vec3(.18,1.0,.55):vec3(.75,.20,1.3); s+=c*u; w+=u; } return mix(vec3(1.),s/w,colr); }
// one shaft from the broken roof, on him
float keylit(vec3 P){ vec3 A=vec3(1.2,1.1,3.0),D=normalize(vec3(3.45,0.,-13.6)-A); vec3 v=P-A; float s=dot(v,D); float r=length(v-D*s)/(.55+s*.062); return exp(-r*r*r*1.4)*smoothstep(0.,2.,s);}
vec3 fogc(vec3 c,vec3 P){ float d=length(P-E); float h=exp(-max(P.z+15.1,0.)*.22); float f=1.-exp(-d*uFog*(.55+1.1*h)); vec3 g=cFog*(1.+1.6*smoothstep(-6.,12.,P.x)*uBack); return mix(c,g,f);}
'''
def prog(vs,fs,**k): return ctx.program(vertex_shader='#version 330\n'+vs,fragment_shader='#version 330\n'+COMMON+fs,**k)
def setu(p,**k):
    for a,b in k.items():
        if a in p: p[a].value=b if not isinstance(b,np.ndarray) else tuple(float(x) for x in b)
def buf(a): return ctx.buffer(np.ascontiguousarray(a).tobytes())
# ------------------------------------------------------------------ church
VS_CH='uniform mat4 VP; in vec3 p; in vec3 n; in vec2 u; out vec3 N; out vec2 U; out vec3 W; void main(){N=n;U=u;W=p;gl_Position=VP*vec4(p,1);}'
FS_CH='''uniform sampler2D T; uniform int win; uniform float gold,low,veil; uniform vec4 winOn2; in vec3 N; in vec2 U; in vec3 W; out vec4 o;
void main(){ vec4 c=texture(T,U); if(c.a<.4)discard; float l=dot(c.rgb,vec3(.3,.55,.15)); vec3 V=normalize(E-W); vec3 n=normalize(N); if(dot(n,V)<0.)n=-n; vec3 r;
 if(win==1){ float g=smoothstep(.006,.035,l); vec3 sm=textureLod(T,U,5.).rgb; float sl=dot(sm,vec3(.3,.55,.15)); vec3 k=mix(vec3(.55+.9*sl+.35*l),sm*3.4+.1,.06+.5*gold); bool back=W.x>4.; float e=back?uBack:uSun*.55*winOn2.x+.05; if(!back&&W.y<0.)e*=.28; if(back) e*=W.z>-7.?.30:low; vec3 cg=pow(max(c.rgb,0.),vec3(.82))*vec3(1.05,1.,1.15)*g; r=mix(g*k*cBack*e*2.6,(cg*5.2+pow(l,2.)*3.)*e*2.*mix(vec3(1.),cBack,.35),colr); }
 else { vec3 a=mix(vec3(l),c.rgb,mix(.42,.75,colr)); a=pow(a*3.1,vec3(1.12));
  vec3 b=vec3(11.,0.,-10.5)-W; float bd=length(b); float bk=max(dot(n,b/bd)*.6+.25,0.)/(1.+bd*bd*.035);
  r=a*(cAmb*uAmb*(.55+.45*n.z*.5+.25)+cSun*uSun*stn(W)*sunlit(W,.10)*max(dot(n,-SUN),0.)*5.+cKey*uKey*keylit(W)*max(dot(n,normalize(vec3(-.17,.07,1.))),0.)*3.+cBack*uBack*bk*1.5
   + cKey*uKey*.10/(1.+pow(length(W-vec3(HX_,0,-14.6)),2.)*.35)); }
 r*=1.-veil*smoothstep(HX_+.2,HX_+.9,W.x); o=vec4(fogc(r,W),length(W-E)); }'''.replace('HX_',str(HX))
# ------------------------------------------------------------------ snow
VS_SN='uniform mat4 VP; in vec3 p; in vec3 n; out vec3 N; out vec3 W; void main(){N=n;W=p;gl_Position=VP*vec4(p,1);}'
FS_SN='''uniform vec4 hole; uniform float dim; uniform float steps; in vec3 N; in vec3 W; out vec4 o;
void main(){ vec3 V=normalize(E-W); float d=length(E-W); vec2 q=W.xy; float e=.012; float g=exp(-d*.35); float b0=fb(q*9.)*.05*g+fb(q*2.2)*.05,bx=fb((q+vec2(e,0))*9.)*.05*g+fb((q+vec2(e,0))*2.2)*.05,by=fb((q+vec2(0,e))*9.)*.05*g+fb((q+vec2(0,e))*2.2)*.05;
 vec3 n=normalize(normalize(N)-vec3((bx-b0)/e,(by-b0)/e,0.)*.35);
 vec3 b=vec3(11.,0.,-10.5)-W; float bd=length(b); float bk=max(dot(n,b/bd)*.7+.12,0.)/(1.+bd*bd*.03);
 vec3 L=normalize(vec3(-.17,.07,1.));
 vec3 r=vec3(.80,.84,.90)*(cAmb*uAmb*(.5+.5*n.z)*.9+cSun*uSun*stn(W)*sunlit(W,.10)*max(dot(n,-SUN),0.)*2.1+cKey*uKey*keylit(W)*max(dot(n,L),0.)*1.3+cBack*uBack*bk*1.7+cKey*uKey*.12/(1.+pow(length(W-vec3(HX_,0,-14.6)),2.)*.35));
 vec2 c=floor(q*260.); float sp=step(.996,h1(c))*pow(max(0.,sin(h1(c+7.)*40.+dot(V.xy,vec2(30.,24.))*(1.+h1(c+3.)*3.))),14.)*exp(-d*.5); r+=sp*(cSun*uSun*stn(W)*sunlit(W,.10)*9.+cKey*uKey*keylit(W)*7.+cBack*uBack*.35);
 float shadow=1.-hole.w*exp(-dot(W.xy-hole.xy,W.xy-hole.xy)/(hole.z*hole.z)); r*=shadow*dim;
 o=vec4(fogc(r,W),d);} '''.replace('HX_',str(HX))
def fbm(x,y,seed=0):
    r=np.random.default_rng(seed); s=0;a=.5
    for o in range(5):
        G=r.random((64,64)); u,v=x*2**o%64,y*2**o%64; i,j=u.astype(int),v.astype(int); f,g=u-i,v-j; f=f*f*(3-2*f); g=g*g*(3-2*g); i1,j1=(i+1)%64,(j+1)%64
        s=s+a*((G[i,j]*(1-f)+G[i1,j]*f)*(1-g)+(G[i,j1]*(1-f)+G[i1,j1]*f)*g); a*=.5
    return s/.97
class Church:
    def __init__(s):
        s.p=prog(VS_CH,FS_CH); Z=np.load('g/oldch.npz'); I=json.load(open('g/oldch.json')); s.L=[]
        for i,m in enumerate(I):
            if i in (0,2,9,23,24,25,26,29,30,32): continue
            s.ix=getattr(s,'ix',[])+[i]
            v=Z[f'v{i}'].reshape(-1,3,8)
            if i==31: v=v[~((v[:,:,0].min(1)>6)&(v[:,:,2].max(1)<-6))]
            mx=v[:,:,0].max(1); o_=np.argsort(mx,kind='stable'); v=v[o_]; s.mx=getattr(s,'mx',[])+[mx[o_]]      # near to far along the nave
            s.L.append((ctx.vertex_array(s.p,[(buf(v.astype('f4')),'3f 3f 2f','p','n','u')]),tex(np.load(m['tex']),aniso=8),14<=i<=22))
        # snow bed : drifts, higher along the walls and at his feet
        nx,ny=900,300; X,Y=np.meshgrid(np.linspace(-24.4,9,nx),np.linspace(-6.2,6.2,ny),indexing='ij'); H=.34*fbm(X*.35+3,Y*.35+9,1)+.10*fbm(X*1.7,Y*1.7,2)-.12+.35*np.clip((abs(Y)-3.4)/2.6,0,1)**1.6; H+=.30*np.exp(-((X-HX)**2/3+Y**2/3)); H=np.maximum(H,.02); H=np.where(X>1.0,np.maximum(H,.40*np.clip((X-1.0)/.7,0,1)+H*.45),H); s.H=H; s.hx=(-24.4,9); s.hy=(-6.2,6.2)
        Zs=FL+H; dx,dy=(9+24.4)/(nx-1),12.4/(ny-1); gx,gy=np.gradient(Zs,dx,dy); N=np.stack([-gx,-gy,np.ones_like(gx)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); v=np.concatenate([np.stack([X,Y,Zs],-1),N],-1).reshape(-1,6).astype('f4')
        i=(np.arange(nx-1)[:,None]*ny+np.arange(ny-1)).ravel(); id=np.stack([i,i+ny,i+ny+1,i,i+ny+1,i+1],-1).astype('i4'); s.sp=prog(VS_SN,FS_SN); s.sn=ctx.vertex_array(s.sp,[(buf(v),'3f 3f','p','n')],buf(id))
    def ground(s,x,y):
        a=(x-s.hx[0])/(s.hx[1]-s.hx[0])*(s.H.shape[0]-1); b=(y-s.hy[0])/(s.hy[1]-s.hy[0])*(s.H.shape[1]-1); return FL+s.H[int(np.clip(a,0,s.H.shape[0]-1)),int(np.clip(b,0,s.H.shape[1]-1))]
    def draw(s,VP,U,ex):
        s.p['VP'].write(VP); setu(s.p,**U); setu(s.p,gold=ex.get('gold',0.),low=ex.get('low',1.),veil=ex.get('veil',0.),winOn2=(1.,)*4)
        cx=U['E'][0]-.05
        for (v,t,w),mx,ii in zip(s.L,s.mx,s.ix):
            if ii in ex.get('skip',()): continue
            k=int(np.searchsorted(mx,cx))
            if k<len(mx): s.p['win']=int(w); t.use(0); v.render(first=3*k,vertices=3*(len(mx)-k))
        s.sp['VP'].write(VP); setu(s.sp,**U); setu(s.sp,hole=ex.get('hole',(0,0,1,0)),dim=ex.get('dim',1.)); k=int(np.clip((cx-.3-s.hx[0])/(s.hx[1]-s.hx[0])*899,0,890)); s.sn.render(first=k*299*6,vertices=(899-k)*299*6)
# ------------------------------------------------------------------ frame buffers + lens
class Lens:
    def __init__(s,W,H):
        s.W,s.H=W,H; s.c=ctx.texture((W,H),4,dtype='f2'); s.d=ctx.depth_texture((W,H)); s.f=ctx.framebuffer([s.c],s.d); s.a=ctx.texture((W,H),4,dtype='f4'); s.af=ctx.framebuffer([s.a])
        s.q=ctx.program(vertex_shader='#version 330\nin vec2 p; void main(){gl_Position=vec4(p,0,1);}',fragment_shader='#version 330\nuniform sampler2D T; uniform float k; out vec4 o; void main(){vec4 c=texelFetch(T,ivec2(gl_FragCoord.xy),0); o=vec4(min(c.rgb,vec3(14.)),c.a)*k;}')
        s.fs=ctx.vertex_array(s.q,[(buf(np.array([-1,-1,3,-1,-1,3],'f4')),'2f','p')])
        # beams
        s.bw,s.bh=W//2,H//2; s.bc=ctx.texture((s.bw,s.bh),4,dtype='f2'); s.bf=ctx.framebuffer([s.bc])
        s.bp=prog('in vec2 p; out vec2 u; void main(){u=p;gl_Position=vec4(p,0,1);}','''uniform sampler2D D; uniform vec3 R,Up,Fw; uniform vec2 tn; in vec2 u; out vec4 o;
        float n3(vec3 p){ float z=floor(p.z),f=fract(p.z); f=f*f*(3.-2.*f); return mix(n2(p.xy+z*37.17),n2(p.xy+(z+1.)*37.17),f);}
        void main(){ vec3 rd=normalize(Fw+R*u.x*tn.x+Up*u.y*tn.y); float L=min(texture(D,u*.5+.5).a,34.); float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); const int K=44; vec3 s=vec3(0.); float dt=L/float(K);
          for(int i=0;i<K;i++){ float a=(float(i)+j)*dt; vec3 P=E+rd*a; float dn=.45+1.1*n3(P*vec3(.55,.7,.55)+vec3(tm*.10,tm*.05,-tm*.06))*(.6+.8*n3(P*2.1+vec3(-tm*.16,0,tm*.1))); float at=exp(-a*uFog*.8); s+=dn*at*(cSun*uSun*stn(P)*sunlit(P,.16)*.0105+cKey*uKey*keylit(P)*.011+cBack*uBack*.0009*smoothstep(-16.,9.,P.x)*exp(-abs(P.y)*.18)); }
          o=vec4(s*dt,1.); }''')
        s.bq=ctx.vertex_array(s.bp,[(buf(np.array([-1,-1,3,-1,-1,3],'f4')),'2f','p')])
    def begin(s): s.af.use(); s.af.clear(0,0,0,0)
    def add(s,k):
        s.af.use(); ctx.disable(M.DEPTH_TEST); ctx.enable(M.BLEND); ctx.blend_func=M.ONE,M.ONE; s.c.use(0); s.q['k']=k; s.fs.render(); ctx.disable(M.BLEND)
    def beams(s,U,e,t,fy):
        f=t-e; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); up=np.cross(r,f); ty=math.tan(fy/2); s.bf.use(); ctx.disable(M.DEPTH_TEST); s.a.use(0); setu(s.bp,**U); setu(s.bp,R=r,Up=up,Fw=f,tn=(ty*s.W/s.H,ty),E=e); s.bq.render()
        b=np.frombuffer(s.bc.read(),'f2').reshape(s.bh,s.bw,4)[...,:3].astype('f4'); b=np.nan_to_num(b,nan=0.,posinf=0.,neginf=0.); return cv2.resize(cv2.GaussianBlur(b,(0,0),2.2),(s.W,s.H),interpolation=cv2.INTER_LINEAR)
def rig(e,t,fy,asp,rx=0,ry=0,foc=5.):
    """camera moved on the lens disc by (rx,ry); the plane at distance foc stays put"""
    f=t-e; f=f/np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); e2=e+r*rx+u*ry
    P=persp(fy,asp).astype('f8'); tn=math.tan(fy/2); P[0,2]=-rx/(foc*tn*asp)*-1*-1; P[1,2]=-ry/(foc*tn)
    V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=r,u,-f; V[:3,3]=-V[:3,:3]@e2; return (P@V).T.astype('f4').tobytes(),e2,(P@V)

# «تُنسى كأنك لم تكن» : الخسوف
from world import *
from scipy.interpolate import PchipInterpolator
FPS=30; DUR=35.5; SK=np.load('../v4/tmp2500/g/silk.npz'); OC=np.load('../v3/occ.npz')
def K(t,*k):
    a=np.array(k,float); return float(PchipInterpolator(a[:,0],a[:,1])(np.clip(t,a[0,0],a[-1,0])))
V3=lambda *a: np.array(a,float)
nrm=lambda v: np.asarray(v,float)/np.linalg.norm(v)
CUT=dict(A=0.,B=2.80,C=5.25,D=8.62,E=10.45,F=13.0,G=16.25,H=19.78,J=25.95)
IMP=5.25                                                    # the bird meets the glass
VS_G='uniform mat4 VP; in vec3 p; in vec3 n; in vec3 u; out vec3 N; out vec3 U; out vec3 W; void main(){N=n;U=u;W=p;gl_Position=VP*vec4(p,1);}'
FS_G='''uniform sampler2D T; uniform int H; uniform vec3 alb; uniform float trans,spec,gainm,fogm,amb,edge; in vec3 N; in vec3 U; in vec3 W; out vec4 o;
void main(){ vec4 c=H>=1?texture(T,U.xy):vec4(alb,1.); if(c.a<.4)discard; if(H==1)c.rgb=pow(mix(vec3(dot(c.rgb,vec3(.33))),c.rgb,.18),vec3(.55))*alb; if(H==2){ float gr=smoothstep(-.02,.10,c.g-c.r); c.rgb=mix(c.rgb*vec3(1.05,.35,.42),dot(c.rgb,vec3(.33))*vec3(.50,.80,.70)*.55,gr); }
 vec3 V=normalize(E-W),n=normalize(N); if(dot(n,V)<0.)n=-n; vec3 hh=normalize(V+Ld),h2=normalize(V+Rd);
 vec3 r; if(H==3){ float g=dot(c.rgb,vec3(.33)); float b=max(dot(-n,Rd),0.); r=pow(c.rgb,vec3(.85))*(Rc*(.55+1.1*b)*trans+Ac*2.)*2.2+(Lc*pow(max(dot(n,hh),0.),40.)*1.5+Rc*pow(max(dot(n,h2),0.),60.)*3.5)*spec; float ed=smoothstep(edge,0.,U.z); r+=ed*(Rc*.8+Lc*.25)*(.4+.6*h1(floor(W.xy*9.))); }
 else r=c.rgb*(Ac*(.9+.4*n.z)*amb+Lc*(max(dot(n,Ld),0.)+trans*max(dot(-n,Ld),0.)*.8)+Rc*(max(dot(n,Rd),0.)+trans*max(dot(-n,Rd),0.)*1.3))+spec*(Lc*pow(max(dot(n,hh),0.),24.)+Rc*pow(max(dot(n,h2),0.),18.));
 r*=gainm; o=vec4(fogm>.5?fogc(r,W):r,length(W-E)); }'''
class MeshG:
    P=None
    def __init__(s,nv,idx=None,tex_=None,mode=1):
        if MeshG.P is None: MeshG.P=prw(VS_G,FS_G)
        s.b=ctx.buffer(reserve=nv*36,dynamic=True); s.v=ctx.vertex_array(MeshG.P,[(s.b,'3f 3f 3f','p','n','u')],buf(idx.astype('i4')) if idx is not None else None); s.t=tex_; s.mode=mode; s.n=nv
    def put(s,p,n,u=None): s.b.write(np.concatenate([p,n,np.zeros((len(p),3)) if u is None else u],1).astype('f4').tobytes())
    def draw(s,VP,U,**k):
        q=MeshG.P; q['VP'].write(VP); setu(q,**U); setu(q,H=s.mode if s.t else 0,**{**dict(alb=(1.,1.,1.),trans=.3,spec=0.,gainm=1.,fogm=1.,amb=1.,edge=.02),**k})
        if s.t: s.t.use(0)
        s.v.render()
def rots(ax,an):
    """axis (n,3), angle (n) -> (n,3,3)"""
    ax=ax/np.linalg.norm(ax,axis=1,keepdims=True); c,s_=np.cos(an),np.sin(an); x,y,z=ax.T; C=1-c; return np.stack([np.stack([c+x*x*C,x*y*C-z*s_,x*z*C+y*s_],-1),np.stack([y*x*C+z*s_,c+y*y*C,y*z*C-x*s_],-1),np.stack([z*x*C-y*s_,z*y*C+x*s_,c+z*z*C],-1)],1)
# ---------------------------------------------------------------- the snow field that keeps, then loses, every trace
VS_F='uniform mat4 VP; in vec3 p; out vec3 W; void main(){W=p;gl_Position=VP*vec4(p,1);}'
FS_F='''uniform sampler2D HT; uniform vec4 ext; uniform vec3 aw; uniform float front,frw,red,gainf,spk; uniform vec2 drift; in vec3 W; out vec4 o;
float ht(vec2 p){ vec2 u=vec2((p.y-ext.y)/(ext.w-ext.y),(p.x-ext.x)/(ext.z-ext.x)); float r=0.; float nz=fb(p*2.6+3.); if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){ vec4 c=texture(HT,vec2(1.-u.x,u.y)); float er=smoothstep(front-frw,front+frw,p.x+(nz-.5)*.9); r-=c.a*.085*er; r-=dot(c.rgb,vec3(1.)*clamp(aw-(1.-aw)*(nz-.3)*1.5,0.,1.))*.075; } return r; }
float bs(vec2 p){ return fb(p*1.1)*.10+fb(p*4.3+vec2(9.))*.022+(fb(vec2(p.x*1.6,p.y*7.)+4.)-.5)*.020+n2(p*38.)*.0022+n2(p*90.)*.0012; }
void main(){ vec2 p=W.xy; float d=length(E-W); float e=.0035+.0011*d; float h0=ht(p); vec3 n=vec3(-(ht(p+vec2(e,0))-h0+bs(p+vec2(e,0))-bs(p))/e,-(ht(p+vec2(0,e))-h0+bs(p+vec2(0,e))-bs(p))/e,1.); n=normalize(n); vec3 V=normalize(E-W); float nl=max(dot(n,Ld),0.); float ao=clamp(1.+h0*9.,.25,1.);
 vec3 a=vec3(.86,.91,1.); vec3 r=a*(Ac*(.55+.45*n.z)*ao*1.2+Lc*(nl*mix(1.,ao,.6)*1.05+.05)); vec3 hh=normalize(V+Ld); r+=Lc*pow(max(dot(n,hh),0.),18.)*.22; vec2 c=floor(p*230.); float sp=step(.9965,h1(c))*pow(max(0.,sin(h1(c+7.)*40.+dot(V.xy,vec2(60.,50.))*(1.+h1(c+3.)*3.))),10.)*exp(-d*.35); r+=sp*Lc*9.*spk; o=vec4(fogc(r*gainf,W),d);} '''
class Field:
    X0,X1,Y0,Y1=-1.6,4.4,-1.8,1.8
    def __init__(s):
        gx=np.concatenate([np.linspace(-4,6,500),6+np.geomspace(.05,120,160)]); gy=np.concatenate([-3-np.geomspace(.05,60,100)[::-1],np.linspace(-3,3,300),3+np.geomspace(.05,60,100)]); X,Y=np.meshgrid(gx,gy,indexing='ij'); s.H=lambda x,y:(fbm(x*.55+30,y*.55+30,4)-.5)*.34*np.clip((np.hypot(x-1,y)-1.6)/3,0.05,1)
        Z=s.H(X,Y); v=np.stack([X,Y,Z],-1).reshape(-1,3).astype('f4'); nx,ny=len(gx),len(gy); i=(np.arange(nx-1)[:,None]*ny+np.arange(ny-1)).ravel(); id=np.stack([i,i+ny,i+ny+1,i,i+ny+1,i+1],-1).astype('i4'); s.p=prw(VS_F,FS_F); s.v=ctx.vertex_array(s.p,[(buf(v),'3f','p')],buf(id))
        w,h=2048,3413; A=np.zeros((h,w,4),'f4'); px=w/(s.Y1-s.Y0)          # image: up = +x, right = -y
        def word(txt,cx,cy,size,ch):
            fs=int(size*px); f=ImageFont.truetype(RK,fs,layout_engine=ImageFont.Layout.RAQM); im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text(((s.Y1-cy)*px,(s.X1-cx)*px),txt,font=f,fill=255,anchor='mm',direction='rtl',language='ar'); g=(np.array(im)>127).astype('u1'); d=cv2.distanceTransform(g,2,5)/(size*px*.045); A[...,ch]=np.maximum(A[...,ch],cv2.GaussianBlur(np.clip(d,0,1),(0,0),2.2))
        word('خبراً',1.12,.0,.40,0); word('ولا',1.72,.0,.40,1); word('أثراً',2.32,.0,.46,2)
        yy,xx=np.mgrid[0:h,0:w].astype('f4'); fx=s.X1-yy/px; fy=s.Y1-xx/px; r=np.random.default_rng(3); q=A[...,3]
        for k in range(6):
            x=-1.5+k*.40; y=(.115 if k%2 else -.115)+.03*r.normal(); a=(.10 if k%2 else -.10)+.05*r.normal(); u=(fx-x)*math.cos(a)+(fy-y)*math.sin(a); v=-(fx-x)*math.sin(a)+(fy-y)*math.cos(a); so=np.hypot((u-.045)/.088,v/(.047+.010*np.clip(u/.09,-1,1))); he=np.hypot((u+.085)/.045,v/.036); wa=np.hypot((u+.03)/.06,v/.030); d=np.minimum(np.minimum(so,he),wa*1.05); m=np.clip((1.10-d)/.22,0,1); m=m*m*(3-2*m)*(1+.18*np.sin(u*190)*np.clip((1-d)*3,0,1)); q[:]=np.maximum(q,m)-.16*np.exp(-((d-1.28)/.16)**2)*(q<.1)
        s.t=ctx.texture((w,h),4,A[::-1].astype('f2').tobytes(),dtype='f2'); s.t.build_mipmaps(); s.t.anisotropy=8; s.t.repeat_x=s.t.repeat_y=False
    def draw(s,VP,U,**k): s.p['VP'].write(VP); setu(s.p,**U); s.t.use(0); setu(s.p,HT=0,ext=(s.X0-.0,s.Y0,s.X1,s.Y1),**{**dict(aw=(0.,0.,0.),front=99.,frw=.35,gainf=1.,spk=1.),**k}); s.v.render()
# ---------------------------------------------------------------- the black sun
class Sun:
    def __init__(s):
        s.p=prw('in vec2 p; out vec2 u; void main(){u=p;gl_Position=vec4(p,.99998,1);}','''uniform vec3 R,Up,F,D; uniform vec2 tn; uniform float rad,cor,dia,full,dk; uniform vec3 tint; in vec2 u; out vec4 o;
        void main(){ vec3 d=normalize(F+R*u.x*tn.x+Up*u.y*tn.y); vec3 a=normalize(cross(vec3(0,0,1),D)),b=cross(D,a); vec2 q=vec2(-dot(d,a),dot(d,b))/max(dot(d,D),.01)/rad; float r=length(q),th=atan(q.y,q.x); if(dot(d,D)<.05)discard;
         float st=fb(vec2(th*2.2+3.,log(max(r,.2))*1.3-tm*.05))*.6+fb(vec2(th*7.+9.,log(max(r,.2))*2.1))*.4; float ex=max(r-1.,0.); float c=exp(-ex*9.)*1.2+exp(-ex*2.4)*(.10+1.0*pow(st,2.2))*.9+exp(-ex*.9)*pow(st,3.)*.35; c*=smoothstep(.985,1.01,r);
         float chr=exp(-abs(r-1.008)*150.)*(.5+.9*n2(vec2(th*9.,2.))); vec3 k=(vec3(.80,.90,1.10)*c+vec3(1.4,.30,.22)*chr*.55)*cor;
         vec2 dq=q-vec2(cos(.95),sin(.95)); float dr=length(dq); k+=vec3(1.3,1.12,.9)*dia*(exp(-dr*dr*90.)*30.+.35/(dr*dr*8.+.08)+.5*exp(-abs(dq.y*.55-dq.x*-.83)*26.)*exp(-dr*1.2)+.35*exp(-abs(dq.x*.55+dq.y*.83)*30.)*exp(-dr*1.6));
         float disc=smoothstep(1.02,.97,r); k+=tint*full*(disc*7.+exp(-ex*3.2)*1.5+exp(-ex*.85)*.40); float al=dk*smoothstep(1.012,.985,r); o=vec4(k,max(al,0.)); }''')
        s.v=ctx.vertex_array(s.p,[(QUAD(),'2f','p')])
    def draw(s,VPu,R,Up,F,ty,asp,**k): setu(s.p,**VPu); setu(s.p,R=R,Up=Up,F=F,tn=(ty*asp,ty),**{**dict(cor=0.,dia=0.,full=0.,dk=1.,tint=(1.,.80,.50)),**k}); ctx.depth_mask=False; ctx.disable(M.DEPTH_TEST); ctx.enable(M.BLEND); ctx.blend_func=M.ONE,M.ONE_MINUS_SRC_ALPHA,M.ZERO,M.ONE; s.v.render(); ctx.disable(M.BLEND); ctx.enable(M.DEPTH_TEST)
# ---------------------------------------------------------------- the great window, broken where the bird met it
class Glass:
    Y=2.059; Z0,Z1,X=-6.208,1.855,8.55
    def __init__(s,n=520):
        from scipy.spatial import Voronoi
        r=np.random.default_rng(8); im=V3(.15,-1.9); w,h=2*s.Y,s.Z1-s.Z0; k=[]
        while len(k)<n:
            p=np.array((r.uniform(-s.Y,s.Y),r.uniform(s.Z0,s.Z1))); d=np.hypot(*(p-im)); 
            if r.random()<.10+.9*np.exp(-(d/1.7)**1.3): k.append(p)
        k=np.array(k); al=[k]
        for a in ((0,-s.Y),(0,s.Y),(1,s.Z0),(1,s.Z1)): m=k.copy(); m[:,a[0]]=2*a[1]-m[:,a[0]]; al.append(m)
        vo=Voronoi(np.concatenate(al)); T=np.load('g/win_orn.npy'); lum=T[...,:3].max(-1); th,tw=lum.shape; P=[];U=[];I=[];C=[]
        for i in range(n):
            g=vo.vertices[vo.regions[vo.point_region[i]]]; c=g.mean(0); u=lambda q: np.stack([(q[...,0]+s.Y)/w,(s.Z1-q[...,1])/h],-1); uc=u(c); v=lum[int(np.clip(uc[1],0,.999)*th),int(np.clip(uc[0],0,.999)*tw)]; ug=(np.clip(u(g*.8+c*.2),0,.999)*(tw,th)).astype(int); 
            if max(v,lum[ug[:,1],ug[:,0]].max())<26: continue
            j=len(C); C.append(c); m=len(g); q=np.empty((m*3,2)); q[0::3]=c; q[1::3]=g; q[2::3]=np.roll(g,-1,0); e=np.zeros(m*3); rad=np.linalg.norm(g-c,axis=1).mean(); e[0::3]=rad; P.append(q-c); U.append(np.concatenate([u(q),e[:,None]],1)); I.append(np.full(m*3,j))
        s.P=np.concatenate(P); s.U=np.concatenate(U); s.I=np.concatenate(I); s.C=np.array(C); n=len(C); d=s.C-im; s.D=np.hypot(*d.T); dn=d/(s.D[:,None]+.3); s.v=np.stack([-(2.2+5.5*r.random(n)**1.5)*np.exp(-s.D*.10)*1.25,dn[:,0]*(1.0+2.2*r.random(n))+r.normal(0,.35,n),dn[:,1]*(1.0+2.0*r.random(n))+r.normal(0,.35,n)+.5],1); s.ax=r.normal(0,1,(n,3)); s.w=r.normal(0,3.4,n); s.dl=s.D*.050+.03*r.random(n)
        s.m=MeshG(len(s.P),None,tex(T,rep=False),3); s.sz=np.array([np.abs(p).max() for p in P])
    def pose(s,q):
        """q : seconds since the blow, already slowed"""
        a=np.maximum(q-s.dl,0); k=(1-np.exp(-a*1.15))/1.15; pos=np.stack([np.full(len(s.C),s.X),s.C[:,0],s.C[:,1]],1)+s.v*k[:,None]*1.35+np.stack([0*a,0*a,-.55*a*a],1); return pos,rots(s.ax,s.w*k)
    def draw(s,VP,U,q,**k):
        pos,R=s.pose(q); L=np.stack([0*s.P[:,0],s.P[:,0],s.P[:,1]],1); p=np.einsum('nij,nj->ni',R[s.I],L)+pos[s.I]; nr=R[s.I][:,:,0]*-1; s.m.put(p,nr,s.U); s.m.draw(VP,U,**k)

from common import *
from PIL import Image
from scipy.ndimage import map_coordinates
a=args(); s=reset(a); s.cycles.transmission_bounces=8; s.cycles.max_bounces=8
T0=15.24 # impact, on "نيشان"
def tex(n):
    return np.asarray(Image.open(os.path.join(TEX,n))).astype('f')
def smp(im,x,y,sc,rot=0.,ox=0.,oy=0.):
    if im.ndim==3: im=im[...,0]
    h,w=im.shape; c_,s_=math.cos(rot),math.sin(rot); X=(x*c_-y*s_)*sc+ox; Y=(x*s_+y*c_)*sc+oy; return map_coordinates(im,[(Y%1)*h,(X%1)*w],order=1,mode='grid-wrap')
D1=tex('brown_mud_dry_disp_1k.png'); D1=(D1-D1.mean())/D1.std(); D2=tex('dry_ground_01_disp_1k.png'); D2=(D2-D2.mean())/D2.std(); D3=tex('mud_cracked_dry_03_disp_1k.png'); D3=(D3-D3.mean())/D3.std()
N=1150; q=np.linspace(-1,1,N); w1=np.sign(q)*(1.0*np.abs(q)+6.0*np.abs(q)**5); X,Y=np.meshgrid(w1,w1,indexing='ij'); X=X.astype('f');Y=Y.astype('f'); RR=np.hypot(X,Y)
rng=np.random.default_rng(4)
def fbm(x,y,f,oct=5,seed=0):
    r=np.random.default_rng(seed); o=0;am=1
    for k in range(oct):
        t=r.random((64,64)).astype('f'); o=o+am*(map_coordinates(t,[(x*f+9.7*k)%64,(y*f+3.1*k)%64],order=3,mode='grid-wrap')-.5); f*=2.03; am*=.5
    return o
wx=X+.02*fbm(X,Y,7,4,1); wy=Y+.02*fbm(X,Y,7,4,2)
def mound(x,y,cx,cy,L=1.02,W=.44,H=.17):
    e=((x-cx)/L)**2+((y-cy)/W)**2; return H*np.clip(1-e,0,1)**.75
M0=mound(wx,wy,0,-.02); 
for cx,cy in [(0,1.55),(0,-1.6),(2.5,.1),(-2.5,-.1),(2.5,1.62),(-2.5,1.5),(2.5,-1.5),(-2.5,-1.7),(0,3.1),(0,-3.15)]: M0=np.maximum(M0,mound(wx,wy,cx+rng.normal(0,.05),cy+rng.normal(0,.05),H=.16))
base=M0+.055*fbm(X,Y,1.3,5,3)+(.0052*smp(D1,X,Y,1.15,.3)+.0030*smp(D1,X,Y,3.1,1.1)+.0012*smp(D1,X,Y,7.7,2.))*(.35+.65*np.clip((RR-.05)/.25,0,1))
# ---- eyelid line + lashes (distance fields)
A=.80; yl=lambda x:-.155+.135*(x/A)**2
jit=.013*fbm(X,Y,11,6,5); ux=np.clip(1-(X/A)**2,0,1); dl=np.abs(Y+jit-yl(X)); inn=(np.abs(X)<A)
lash=np.full_like(X,9.); lw=np.zeros_like(X)
for i,x0 in enumerate(np.linspace(-.70,.70,15)):
    x0+=rng.normal(0,.012); L=(.20+.13*(1-(x0/A)**2))*rng.uniform(.55,1.25); p=np.array([x0,yl(x0)]); an=-math.pi/2+x0*1.05+rng.normal(0,.08); P=[p]; 
    for k in range(9): an+=rng.normal(0,.22)+(-.055 if x0<0 else .055)*(1 if abs(x0)>.05 else 0)+rng.normal(0,.10); p=p+L/9*np.array([math.cos(an),math.sin(an)]); P.append(p)
    for k in range(9):
        a_,b_=P[k],P[k+1]; d=b_-a_; h=np.clip(((X-a_[0])*d[0]+(Y-a_[1])*d[1])/(d@d),0,1); ds=np.hypot(X+jit*1.1-a_[0]-h*d[0],Y+jit*1.1-a_[1]-h*d[1]); t_=(k+h)/9; lash=np.minimum(lash,ds/np.maximum(.0052*(1-t_)**.75*(.55+.9*np.abs(np.sin(X*70+Y*45+i))),.0004)+t_*0); lw=np.maximum(lw,(ds<.01)*(1-t_)); 
        # growth along the lash
        if k==0 and i==0: lgt=np.full_like(X,9.)
        lgt=np.where(ds/np.maximum(.0052*(1-t_)**.75*(.55+.9*np.abs(np.sin(X*70+Y*45+i))),.0004)<=lash+1e-4,t_,lgt)
cr2=smp(D2,X,Y,1.55,.4); cr2=np.clip((-.55-cr2)/1.4,0,1); cr3=np.clip((-.2-smp(D3,X,Y,1.9,.9))/1.5,0,1)*0
nzw=np.clip(2.2*fbm(X,Y,17,5,11),-.8,1.2)
def crack(t):
    op=ss(16.80,17.35,t)*(1-.55*ss(17.95,18.6,t)); ln=ss(16.35,16.95,t)
    w=(.0042*ln+.021*op*ux**.9)*(1+.55*nzw); reach=np.clip((ln*1.15-np.abs(X)/A)/.12,0,1); c0=np.clip(1-dl/np.maximum(w*reach*ux**.35,1e-5),0,1)*inn; c0=np.clip(c0*2.6,0,1)
    g=np.clip((ss(16.6,17.5,t)*1.2-lgt)/.15,0,1); c1=np.clip((1-lash)*1.8,0,1)*g
    dry=ss(16.5,17.9,t)*1.0; c2=cr2*np.clip((dry*1.15-RR*.9+.25*fbm(X,Y,3,3,8))/.25,0,1)*np.clip((M0-.01)/.05,0,1)
    return c0,c1,c2,op
def ringz(t):
    if t<T0: return 0*X
    u=t-T0; e=1-math.exp(-u*9); rf=.115*(1-math.exp(-u*5.5)); ri=RR+.004*fbm(X,Y,16,4,6)
    k=np.cos(ri*2*np.pi/.031)*np.exp(-ri/.055)*np.clip((rf-ri)/.012,0,1); return e*(.0062*k-.013*np.exp(-(ri/.015)**2))*(1-.75*ss(16.7,18.,t))
m=M('soil'); co=m.add('TexCoord').outputs['Object']
def tx(n,sc,nc=False,r=0.): return m.img(n,m.add('Mapping',i_0=co,i_2=(0,0,r),i_3=(sc,sc,sc)).outputs[0],nc)
d1=tx('brown_mud_dry_diff_1k.jpg',1.15,r=.3); d2=tx('brown_mud_dry_diff_1k.jpg',5.2,r=1.7); d=m.mix(.45,d1,d2); d=m.mix(.30,d,tx('dry_ground_01_diff_1k.jpg',1.55,r=.4))
hb=m.math('ADD',tx('brown_mud_dry_disp_1k.png',5.2,True,1.7),m.math('MULTIPLY',tx('brown_mud_dry_disp_1k.png',14.,True,.6),.5))
sep=m.add('SeparateXYZ',i_0=co); cxy=m.add('CombineXYZ',i_0=sep.outputs[0],i_1=sep.outputs[1],i_2=0.); n=m.add('TexNoise',i_Vector=cxy,i_Scale=38.,i_Detail=8.,i_Roughness=.62)
rr=m.add('VectorMath',operation='LENGTH',i_0=cxy).outputs[1]; rr=m.math('MULTIPLY_ADD',m.math('SUBTRACT',n.outputs[0],.5),.026,rr)
def band(r0,r1,name,soft=.0022): 
    return m.math('MULTIPLY',m.math('MULTIPLY',m.math('DIVIDE',m.math('SUBTRACT',rr,r0),soft,clamp=True),m.math('DIVIDE',m.math('SUBTRACT',r1,rr),soft,clamp=True)),m.val(0.,name))
wet=m.math('MAXIMUM',m.math('MAXIMUM',band(-1.,.0195,'w0'),band(.0365,.0505,'w1')),band(.0675,.0775,'w2'))
sv=m.add('TexVoronoi',i_Vector=cxy,i_Scale=95.); spk=m.math('MULTIPLY',m.math('LESS_THAN',sv.outputs[0],.17),m.math('DIVIDE',m.math('SUBTRACT',.135,rr),.05,clamp=True)); wet=m.math('MAXIMUM',wet,m.math('MULTIPLY',spk,m.val(0.,'w3')))
wet=m.math('MULTIPLY',wet,m.math('DIVIDE',m.math('SUBTRACT',m.math('ADD',n.outputs[0],.75),m.val(0.,'dry')),.12,clamp=True))
d=m.mix(.5,d,(.34,.315,.29,1)); dw=m.mix(1.,d,(.13,.125,.125,1),'MULTIPLY'); d=m.mix(wet,d,dw)
ck=m.add('Attribute',attribute_name='crk').outputs[2]; d=m.mix(m.math('MULTIPLY',ck,.85,clamp=True),d,(.012,.009,.008,1))
ht=m.add('Attribute',attribute_name='hot').outputs[2]; fl=m.add('TexNoise',noise_dimensions='4D',i_Vector=co,i_W=m.val(0.,'w'),i_Scale=16.,i_Detail=5.)
b=m.pbr(Base_Color=d,Roughness=m.mix(wet,(.93,)*3+(1,),(.16,.16,.16,1)),Normal=m.add('Bump',i_Strength=.6,i_Distance=.0022,i_Height=hb).outputs[0],Emission_Color=(1,.20,.03,1),Emission_Strength=m.math('MULTIPLY',m.math('MULTIPLY',ht,m.math('MULTIPLY_ADD',fl.outputs[0],5.,-2.1,clamp=True)),m.val(0.,'emb'))); m.m.cycles.emission_sampling='NONE'
soil=m.surf(b); gd=mesh(s,'ground',np.stack([X,Y,base],-1).reshape(-1,3),grid(N,N),soil)
a1=gd.data.attributes.new('crk','FLOAT','POINT'); a2=gd.data.attributes.new('hot','FLOAT','POINT'); z0=float(base[np.unravel_index(RR.argmin(),RR.shape)])
# ---- tear
gl=M('tear'); tear=gl.surf(gl.pbr(Base_Color=(1,1,1,1),Roughness=0.,IOR=1.36,Transmission_Weight=1.))
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=1); dr=bpy.context.object; dr.data.materials.append(tear); bpy.ops.object.shade_smooth(); RT=.0125
def dz(t): 
    if t<=T0: u=max((t-13.30)/(T0-13.30),0.); return z0+RT*.8+ .52*(1-(.62*u+.38*u**2.2))
    return -1
drops=[]
for i in range(46):
    an=rng.uniform(0,2*np.pi); v=rng.uniform(.10,.34); vz=rng.uniform(.16,.52); r=RT*rng.uniform(.05,.20); o=bpy.data.objects.new('dp',dr.data); s.collection.objects.link(o); drops.append((o,an,v,vz,r))
for f in range(318,460):
    t=f/FPS; wb=.10*math.sin(t*15)*math.exp(-(t-13.3)*.5); dr.location=(.0,.0,dz(t)); sq=ss(T0-.02,T0+.0,t); dr.scale=(RT*(1-wb*.5),RT*(1-wb*.5),RT*(1+wb)); dr.keyframe_insert('location',frame=f); dr.keyframe_insert('scale',frame=f)
    for o,an,v,vz,r in drops:
        u=max(t-T0,0)*.95; z=z0+.004+vz*u-1.35*u*u; rad=.012+v*u; o.location=(math.cos(an)*rad,math.sin(an)*rad,z if t>=T0 else -1); o.scale=(r,r,r*(1+.4*math.sin(t*60+an))); o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f)
for o in [dr]+[q[0] for q in drops]: linear(o)
key=area(s,(-2.3,1.7,1.75),(0,0,0),.6,135,(.52,.71,1.)); fil=area(s,(2.2,-2.,2.6),(0,0,0),2.5,44,(.40,.58,1.)); warm=area(s,(.35,-.25,.45),(0,0,.3),.12,.0,(1,.36,.10)); sheen=area(s,(.0,.55,.55),(0,0,.2),.3,3.0,(.6,.78,1.))
c=cam(s,40)
def camf(t):
    u=ss(13.3,15.3,t); z=lerp(.615,.36,u) if t<T0+.05 else None
    zA=z0+.615-.60*0
    h=lerp(.60,.40,ss(13.3,15.25,t)); up=np.clip((t-15.55)/(18.75-15.55),0,1); up=up**2*(3-2*up)*.8+.2*up; h=h*math.exp(math.log(3.55/.40)*up); h*=math.exp(1.5*max(t-18.35,0)**1.8)
    k=0
    if t>T0: k=.0025*math.exp(-(t-T0)*9)*math.sin((t-T0)*80)
    x=.012*math.sin(t*.7); y=.0+.010*math.cos(t*.9)
    roll=lerp(-1.95,.0,ss(13.6,18.5,t)); ly=lerp(0,-.06,up); loc=(x+k,y+ly,z0+h)
    dd=loc[2]-dz(t) if t<T0 else h; foc=dd if t<T0 else h; return loc,(x*.2,ly+.0005,z0),roll,lerp(38,40,u),max(foc,.03),lerp(1.4,5.,up) if t>T0 else 1.1
bakecam(c,camf,318,458,up=(0,1,0))
def pf(t,f):
    c0,c1,c2,op=crack(t); z=base+ringz(t)-.10*c0*np.clip(.35+op,0,1)-.030*c1-.011*c2
    gd.data.vertices.foreach_set('co',np.stack([X,Y,z],-1).astype('f').ravel()); a1.data.foreach_set('value',np.clip(c0*.9+c1*.9+c2*.6,0,1).astype('f').ravel()); a2.data.foreach_set('value',(np.clip(c0*1.6-.55,0,1)**1.5*ux**.8+.0*c1).astype('f').ravel()); gd.data.update()
    e=ss(16.9,17.4,t)*(1-.80*ss(17.95,18.6,t)); setv(soil,'emb',1.5*e); setv(soil,'w',t*.7)
    for i,(nme,d0) in enumerate((('w0',0),('w1',.10),('w2',.22),('w3',.05))): setv(soil,nme,ss(T0+d0,T0+d0+.12,t))
    setv(soil,'dry',lerp(.95,1.75,ss(16.3,17.8,t)))
    L=ss(13.35,13.75,t); key.data.energy=82*L; fil.data.energy=17*L; sheen.data.energy=3.*L*(1-ss(15.2,15.8,t)); warm.data.energy=.45*L*(1-ss(15.0,15.3,t))
render(s,a,pf)

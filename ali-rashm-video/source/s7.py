from common import *
import sdf
from PIL import Image
from scipy.ndimage import map_coordinates
a=args(); s=reset(a); rng=np.random.default_rng(12)
def tex(n): q=np.asarray(Image.open(os.path.join(TEX,n))).astype('f'); return (q-q.mean())/q.std()
D1=tex('brown_mud_dry_disp_1k.png')
def smp(x,y,sc,ox=0): h,w=D1.shape; return map_coordinates(D1,[((y*sc+ox)%1)*h,((x*sc+ox)%1)*w],order=1,mode='grid-wrap')
def fbm(x,y,f,oct=5,seed=0):
    r=np.random.default_rng(seed); o=0;am=1
    for k in range(oct): t=r.random((64,64)).astype('f'); o=o+am*(map_coordinates(t,[(x*f+9.7*k)%64,(y*f+3.1*k)%64],order=3,mode='grid-wrap')-.5); f*=2.03; am*=.5
    return o
def ter(x,y): return .9*fbm(x,y,.045,3,21)*np.clip((np.hypot(x,y)-3)/14,0,1)+.05*fbm(x,y,.8,4,22)
def soilmat(name,sc,mul):
    m=M(name); co=m.add('TexCoord').outputs['Object']; oi=m.add('ObjectInfo').outputs['Random']; mp=m.add('Mapping',i_0=co,i_1=m.add('CombineXYZ',i_0=m.math('MULTIPLY',oi,9.),i_1=oi,i_2=0.).outputs[0],i_3=(sc,sc,sc)).outputs[0]
    d=m.img('brown_mud_dry_diff_1k.jpg',mp); d=m.mix(.5,d,(.34,.315,.29,1)); d=m.mix(1.,d,(mul,mul,mul,1),'MULTIPLY')
    crk=m.add('Attribute',attribute_name='crk').outputs[2]; hot=m.add('Attribute',attribute_name='hot').outputs[2]; d=m.mix(crk,d,(.01,.008,.007,1)); n=m.add('TexNoise',noise_dimensions='4D',i_Vector=co,i_W=m.val(0.,'w'),i_Scale=14.,i_Detail=5.)
    b=m.pbr(Base_Color=d,Roughness=.95,Normal=m.add('Bump',i_Strength=.8,i_Distance=.012,i_Height=m.img('brown_mud_dry_disp_1k.png',mp,True)).outputs[0],Emission_Color=(1,.22,.035,1),Emission_Strength=m.math('MULTIPLY',m.math('MULTIPLY',hot,m.math('MULTIPLY_ADD',n.outputs[0],4.,-1.4,clamp=True)),m.val(0.,'emb'))); m.m.cycles.emission_sampling='NONE'; return m.surf(b)
soil=soilmat('soil',.8,1.); msoil=soilmat('msoil',1.0,.85); hero=soilmat('hero',1.0,.85)
q=np.linspace(-1,1,900); w1=np.sign(q)*(22*np.abs(q)+120*np.abs(q)**4); X,Y=np.meshgrid(w1,w1,indexing='ij'); Y=Y-6
mesh(s,'g',np.stack([X,Y,ter(X,Y)+(.010*smp(X,Y,.8)+.003*smp(X,Y,2.7))*np.exp(-(np.hypot(X,Y+3)/9.)**2)],-1).reshape(-1,3),grid(900,900),soil)
# mounds
def mnd(name,mat,seed,n=160,crack=False):
    u=np.linspace(-1.15,1.15,n); v=np.linspace(-1.2,1.2,n); x,y=np.meshgrid(u*1.0,v*.45,indexing='ij'); wx=x+.03*fbm(x,y,6,4,seed); wy=y+.03*fbm(x,y,6,4,seed+1); e=(wx/1.0)**2+(wy/.44)**2
    z=.24*np.clip(1-e,0,1)**.7+.009*smp(x,y,.9,seed*.37)+.0035*smp(x,y,2.6,seed*.11)-.05*np.clip(e-1,0,1); c=np.zeros_like(x);h=c
    if crack:
        A=.8; yl=-.10+.09*(x/A)**2; ux=np.clip(1-(x/A)**2,0,1); nz=np.clip(2.2*fbm(x,y,17,5,11),-.8,1.2); d=np.abs(y+.013*fbm(x,y,11,6,5)-yl); w=.026*ux**.7*(1+.5*nz)+1e-4; c=np.clip(np.clip(1-d/w,0,1)*2.4,0,1)*(np.abs(x)<A); z-=.09*c; h=np.clip(c*1.6-.4,0,1)*ux**.4
    # grave long axis along Y
    o=mesh(s,name,np.stack([y,x,z],-1).reshape(-1,3),grid(n,n)[:,::-1],mat)
    for nm,val in (('crk',c),('hot',h)): at=o.data.attributes.new(nm,'FLOAT','POINT'); at.data.foreach_set('value',val.astype('f').ravel())
    return o
mv=[mnd(f'm{i}',msoil,30+i*3,70) for i in range(4)]; H=mnd('hero',hero,99,420,True)
# headstones
def stone(name,W,Ht,T_,arch,seed):
    m_=M(name); co=m_.add('TexCoord').outputs['Object']; oi=m_.add('ObjectInfo').outputs['Random']; mp=m_.add('Mapping',i_0=co,i_1=m_.add('CombineXYZ',i_0=oi,i_1=m_.math('MULTIPLY',oi,5.),i_2=oi).outputs[0],i_3=(1.2,1.2,1.2)).outputs[0]
    d=m_.img('brushed_concrete_diff_1k.jpg',mp,proj='BOX'); z=m_.add('SeparateXYZ',i_0=co).outputs[2]; n=m_.add('TexNoise',i_Vector=mp,i_Scale=5.,i_Detail=8.,i_Roughness=.7)
    st=m_.math('MULTIPLY_ADD',m_.math('SUBTRACT',m_.math('MULTIPLY',n.outputs[0],1.5),z),.9,.05,clamp=True); vary=m_.math('MULTIPLY_ADD',oi,.55,.55); d=m_.mix(1.,d,m_.add('CombineColor',i_0=vary,i_1=vary,i_2=vary).outputs[0],'MULTIPLY'); d=m_.mix(m_.math('MULTIPLY',st,.8),d,(.07,.062,.055,1))
    mat=m_.surf(m_.pbr(Base_Color=d,Roughness=.85,Normal=m_.add('Bump',i_Strength=.7,i_Distance=.01,i_Height=m_.math('ADD',n.outputs[0],m_.img('brushed_concrete_disp_1k.png',mp,True,proj='BOX'))).outputs[0]))
    r=np.random.default_rng(seed); th=np.linspace(np.pi,0,26); 
    if arch=='round': P=[(-W/2,-.3)]+[(W/2*np.cos(t),Ht-W/2+W/2*np.sin(t)) for t in th]+[(W/2,-.3)]
    elif arch=='point': P=[(-W/2,-.3)]+[(W/2*np.cos(t),Ht-.62*W+.62*W*(np.sin(t)**.72)) for t in th]+[(W/2,-.3)]
    else: P=[(-W/2,-.3),(-W/2,Ht-.03),(-W/2+.03,Ht),(W/2-.03,Ht),(W/2,Ht-.03),(W/2,-.3)]
    bm_=bpy.data.meshes.new(name); n_=len(P); V=[(x,-T_/2,z_) for x,z_ in P]+[(x,T_/2,z_) for x,z_ in P]; F=[list(range(n_))[::-1],list(range(n_,2*n_))]+[[i,(i+1)%n_,(i+1)%n_+n_,i+n_] for i in range(n_)]
    bm_.from_pydata(V,[],[f[::-1] for f in F]); bm_.materials.append(mat); o=bpy.data.objects.new(name,bm_); s.collection.objects.link(o); b=o.modifiers.new('b','BEVEL'); b.width=.018; b.segments=3; b.limit_method='ANGLE'; return o
dg=bpy.context.evaluated_depsgraph_get
sts=[stone('s0',.50,.86,.10,'round',1),stone('s1',.46,1.02,.09,'point',2),stone('s2',.52,.74,.12,'rect',3),stone('s3',.40,1.18,.10,'point',4),stone('s4',.62,.66,.14,'round',5)]; hs=stone('hero_s',.50,.98,.10,'point',7)
bpy.context.view_layer.update(); D=dg()
for o in sts+[hs]:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(D)); o.modifiers.clear(); o.data=me
hidden=[]
HP=(0.,0.)  # hero grave
def put(src,x,y,z,rz,rx,ry,sc):
    o=bpy.data.objects.new('i',src.data); s.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=(rx,ry,rz); o.scale=sc
cnt=0
for iy in range(-14,46):
    for ix in range(-26,27):
        x=ix*1.62+rng.normal(0,.30)+(.5 if iy%2 else 0)*.6; y=iy*2.75+rng.normal(0,.55)
        if ix==0 and iy==0: continue
        if (abs(x-max(0,(-y-6)*.03))<1.0 and y<-1.0) or (abs(x)<1.25 and abs(y)<2.4): continue   # the lane the camera glides down
        if abs(x)>9+.42*(y+34): continue
        if rng.random()<.09: continue
        z=float(ter(np.array([[x]]),np.array([[y]]))[0,0]); rz=rng.normal(0,.13)
        put(mv[rng.integers(4)],x,y,z,rz,0,0,(rng.uniform(.85,1.15),rng.uniform(.85,1.05),rng.uniform(.7,1.3)))
        if rng.random()<.93: put(sts[rng.integers(5)],x,y+1.12,z,rz+rng.normal(0,.05),rng.normal(0,.055),rng.normal(0,.045),(1,1,rng.uniform(.82,1.2)))
        cnt+=1
print('graves',cnt)
for o in mv+sts: o.hide_render=True; o.location=(0,-300,0)
hz=float(ter(np.zeros((1,1)),np.zeros((1,1)))[0,0]); H.location=(0,0,hz); hs.location=(0,1.13,hz); hs.rotation_euler=(-.03,.025,.02)
# mourner, far
cl=M('cloth'); cloth=cl.surf(cl.pbr(Base_Color=(.006,.006,.008,1),Roughness=.85))
v,f=sdf.build(sdf.abaya,(-.48,-.42,-.02),(.48,.42,1.72),130); v[:,1]*=-1; f=f[:,::-1]; mo=mesh(s,'mourner',v,f,cloth)
# lights
sd=bpy.data.lights.new('sun','SUN'); sd.angle=.02; sun=bpy.data.objects.new('sun',sd); s.collection.objects.link(sun)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.20,.33,.52,1); bg=s.world.node_tree.nodes['Background'].inputs[1]
em1=point(s,(0,-.12,hz+.20),0,(1,.27,.055),.10); em2=point(s,(0,-.05,hz+.75),0,(1,.30,.07),.25)
sys.path.insert(0,'.'); from sky7 import *
c=cam(s,30)
def camf(t):
    u=np.clip((t-18.8)/(25.0-18.8),0,1); e=lerp(u,ss(0,1,u),.6); p=lerp(-34.,-3.05,e**.92); h=lerp(7.2,.98,1-(1-e)**1.75); x=lerp(1.9,.10,ss(0,1,u))
    g=ss(23.75,24.0,t); k=.010*math.exp(-max(t-24.54,0)*5)*(t>24.54)
    look=(0,lerp(9.,.55,ss(.15,.95,u)),hz+lerp(.0,.72,ss(.2,1,u))); loc=(x+k*math.sin(t*91),p+.0,hz+h+k*math.cos(t*77)); d=(Vector(loc)-Vector((0,.2,hz+.2))).length
    return loc,look,lerp(.05,0,u),lerp(27,33,u),d,lerp(8,1.5,ss(.3,1,u))
bakecam(c,camf,450,606)
def mpos(t): return (1.05+.05*math.sin(t*1.1),lerp(21.,9.5,(t-18.8)/6.2)),.022*abs(math.sin(t*4.2)),.03*math.sin(t*4.2)
for f in range(450,608):
    (x,y),b,r=mpos(f/FPS); mo.location=(x,y,float(ter(np.array([[x]]),np.array([[y]]))[0,0])+b); mo.rotation_euler=(.02,r,0); mo.scale=(1.06,1.06,1.06); mo.keyframe_insert('location',frame=f); mo.keyframe_insert('rotation_euler',frame=f)
linear(mo)
def pf(t,f):
    dv,el,az=sunpos(t); sun.rotation_euler=(math.pi/2-el,0,az); sd.energy=4.2*dv; sd.color=(lerp(.55,.80,dv),lerp(.72,.86,dv),1.); bg.default_value=.12+.22*dv
    e=ember(t); setv(hero,'emb',3.2*e); setv(hero,'w',t*.6); em1.data.energy=5.5*e; em2.data.energy=9*max(e-.9,0)
if __name__=='__main__': render(s,a,pf)

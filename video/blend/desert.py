"""صحراء مالك بن الريب: كثبان وقبر من حجر ورمحه وسيفه. لوحات ضوء خطية (قمر، شمس، سماء) + عمق.
python desert.py <خرج> [عرض] [spp]"""
from bl import *
import random
from mathutils import noise
def hf():                                                # حقل ارتفاع بقمم حادة (متر)
    N=2048;y,x=np.mgrid[0:N,0:N].astype(np.float32)/N*2*np.pi;q=lambda a,b,p:np.sin(a*x+b*y+p);wx=.55*q(1,2,.3)+.35*q(3,-1,1.1)+.22*q(2,5,2.)+.10*q(7,3,.4);h=np.zeros((N,N),np.float32)
    for f,g,A,p in((4,1,1.,.2),(7,-2,.40,1.7),(2,2,.9,3.),(13,3,.10,.9)):
        u=((f*x+g*y+wx*(2.2+f*.14)+p)/(2*np.pi))%1;c=.70;v=np.where(u<c,(u/c)**1.45,((1-u)/(1-c))**1.05);h+=A*v*(.55+.45*q(1,-1,p)*q(2,1,p*2))
    return (h-h.min())/(h.max()-h.min())*26,900./N
def bil(h,x,y): N=h.shape[0];x=x%N;y=y%N;i=np.floor(x).astype(int);j=np.floor(y).astype(int);a=x-i;b=y-j;g=lambda p,q:h[q%N,p%N];return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);w=int(sys.argv[2]) if len(sys.argv)>2 else 960;s=reset(w,int(w*9/16),int(sys.argv[3]) if len(sys.argv)>3 else 32,True);s.view_settings.view_transform='Standard';s.view_settings.look='None'
    h,cs=hf();CX,CY=310.,250.;nx,ny=(1500,1150) if w>1500 else (900,700);an=np.linspace(-.72,.72,nx);ds=np.concatenate([np.geomspace(1.2,60,int(ny*.62)),np.geomspace(60.6,900,ny-int(ny*.62))]);A,D=np.meshgrid(an,ds);X=np.sin(A)*D;Y=np.cos(A)*D
    Z=bil(h,(X+CX)/cs,(Y+CY)/cs);z0=float(bil(h,np.array([CX/cs]),np.array([CY/cs]))[0]);Z=Z-z0;Z=Z*(1-np.exp(-(D/42)**2)*.85)
    r=np.random.default_rng(3);nz=r.random((256,256)).astype(np.float32);n1=bil(nz,X*.35,Y*.35);n2=bil(nz,X*.09+40,Y*.09);n3=bil(nz,X*2.7,Y*2.7)       # تموّجات الريح: متعرّجة وتخف مع البعد
    ph=Y*9.5+X*2.1+n1*5.2+n2*19;rp=np.abs(np.sin(ph*.5));rp=(1-rp)**1.5;Z=Z+.030*rp*(.35+.9*n2)*np.exp(-D/24)+.022*n1+.004*n3
    V=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel();F_=np.stack([i,i+1,i+nx+1,i+nx],1);d=bpy.data.meshes.new('t');d.vertices.add(len(V));d.vertices.foreach_set('co',V.astype(np.float32).ravel());d.loops.add(F_.size);d.loops.foreach_set('vertex_index',F_.astype(np.int32).ravel());d.polygons.add(len(F_));d.polygons.foreach_set('loop_start',np.arange(0,F_.size,4,dtype=np.int32));d.update();d.polygons.foreach_set('use_smooth',np.ones(len(F_),bool));o=bpy.data.objects.new('t',d);bpy.context.collection.objects.link(o)
    sm=mat('sand',(.56,.40,.26),0,.85,bump=.25,scale=60.);d.materials.append(sm);gz=lambda x,y:float(np.interp(math.hypot(x,y),ds,Z[:,int(np.clip((math.atan2(x,y)+.72)/1.44*(nx-1),0,nx-1))]))
    NO=os.environ.get('NOOBJ')                                # عمق الأرض وحدها، لفصل القبر كطبقة
    # القبر
    gx,gy=2.75,8.2;g0=gz(gx,gy);random.seed(5);rk=mat('rock',(.20,.165,.14),0,.85,bump=.9,scale=7.)
    for k in range(95):
        a=random.random()*6.283;q=random.random()**.6;x=gx+1.05*q*math.cos(a);y=gy+.62*q*math.sin(a);rr=random.uniform(.09,.24)*(1.15-.5*q);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=rr,location=(x,y,g0+.44*(1-q**1.6)+random.uniform(-.03,.05)));b=bpy.context.object;b.scale=(random.uniform(.8,1.5),random.uniform(.7,1.2),random.uniform(.5,.85));b.rotation_euler=(random.random()*.7,random.random()*.7,random.random()*6);sd=random.random()*99
        for v in b.data.vertices: v.co*=1+.38*noise.noise(v.co*(1.1/rr)+Vector((sd,0,0)))+.14*noise.noise(v.co*(3/rr)+Vector((0,sd,0)))
        for p in b.data.polygons: p.use_smooth=True
        b.data.materials.append(rk)
    def rod(p,q,r0,r1,m): bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=r0,radius2=r1,depth=(Vector(q)-Vector(p)).length,location=(Vector(p)+Vector(q))/2);b=bpy.context.object;b.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('Z','Y').to_euler();b.data.materials.append(m);return b
    wd=mat('wood',(.11,.06,.035),0,.6,bump=.4,scale=20.);st=mat('steel',(.55,.56,.58),1,.28,bump=.2,scale=18.);lt=mat('lth',(.13,.05,.03),0,.55)
    p0=Vector((gx+.30,gy+.1,g0+.1));up=Vector((.13,.05,1)).normalized();rod(p0,p0+up*2.75,.021,.016,wd)
    def blade(c0,ax,L,wm,m,prof):                             # نصل معيّن المقطع
        sd=ax.cross(Vector((0,1,0))).normalized();fr=ax.cross(sd).normalized();V=[];F=[];n=len(prof)
        for u,k in prof: c=c0+ax*(L*u);V+=[c+sd*wm*k,c+fr*wm*.20*k,c-sd*wm*k,c-fr*wm*.20*k]
        for i in range(n-1):
            for j in range(4): F.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
        me=bpy.data.meshes.new('b');me.from_pydata([tuple(v) for v in V],[],F);me.materials.append(m);bpy.context.collection.objects.link(bpy.data.objects.new('b',me))
    tp=p0+up*2.72;blade(tp,up,.42,.055,st,[(0,.25),(.12,.4),(.3,1),(.55,.78),(1,.01)]);rod(tp-up*.09,tp+up*.02,.026,.024,st)
    for k in range(7): a=tp-up*(.13+.02*k);rod(a-Vector((.026,0,0)),a+Vector((.026,0,0)),.012,.012,lt)
    V=[];F=[];n=22;q0=Vector((gx-1.02,gy-.62,g0+.06));A0=Vector((.60,.22,.62)).normalized();B0=Vector((-.62,-.05,.62)).normalized()   # سيف منحنٍ مسنود على الحجر
    for i in range(n): u=i/(n-1);c0=q0+A0*(.98*u)+B0*(.20*math.sin(u*2.2)**1.);w=.026*(.35+.65*min(1,u*5))*(1 if u<.97 else .9);sd=(B0*.93-A0*.3*(1-u)).normalized();fr=A0.cross(sd).normalized();V+=[c0+sd*w,c0+fr*.005,c0-sd*w,c0-fr*.005]
    for i in range(n-1):
        for j in range(4): F.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
    me=bpy.data.meshes.new('b');me.from_pydata([tuple(v) for v in V],[],F);me.materials.append(st);bpy.context.collection.objects.link(bpy.data.objects.new('b',me));e=q0+A0*.98+B0*(.20*math.sin(2.2));hx=(A0-B0*.25).normalized();rod(e-hx*.01,e+hx*.03,.026,.024,st);rod(e+hx*.02,e+hx*.17,.016,.014,lt);bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,location=e+hx*.18);bpy.context.object.data.materials.append(st)
    if NO:
        for b in list(s.objects):
            if b.name!='t': bpy.data.objects.remove(b)
    c=cam((0,0,1.55),(0,10,1.55+10*math.tan(math.radians(4.6))),27);s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGBA'
    def sun(el,az,e,ang): l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=math.radians(ang);o=bpy.data.objects.new('s',l);bpy.context.collection.objects.link(o);v=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))));o.location=v*50;aim(o,(0,0,0));return o
    B=world((0,0,0))
    if not NO:
        o=sun(15,-66,3.6,.6);shoot(f'{O}/moon.exr');bpy.data.objects.remove(o)
        for nm,el in(('sun1',2.2),('sun2',6.5)): o=sun(el,-3,4.,1.2);shoot(f'{O}/{nm}.exr');bpy.data.objects.remove(o)
        B.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);B.node_tree.nodes['Background'].inputs[1].default_value=1;shoot(f'{O}/amb.exr')
    # العمق: مادة تبعث المسافة
    m=bpy.data.materials.new('z');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;e=n.new('ShaderNodeEmission');cd=n.new('ShaderNodeCameraData');l.new(cd.outputs['View Z Depth'],e.inputs[1]);l.new(e.outputs[0],n['Material Output'].inputs[0]);bpy.context.view_layer.material_override=m;B.node_tree.nodes['Background'].inputs[1].default_value=0;s.cycles.samples=8;s.cycles.use_denoising=False;s.cycles.sample_clamp_direct=0;shoot(f'{O}/z0.exr' if NO else f'{O}/z.exr')

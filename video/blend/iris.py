"""قزحية ماكرو: ألياف مجسّمة، البؤبؤ ساعة ذهبية غارقة، قرنية زجاج، أجفان ورموش. python iris.py <خرج> [حجم] [spp]
ثلاث لوحات: العين بلا عقارب، والعقربان وحدهما (تدوران بالمونتاج)."""
from bl import *
from clock import ring,circ,hand
import random
from mathutils import noise
def fibers(m1):
    random.seed(2)
    c=bpy.data.curves.new('fib','CURVE');c.dimensions='3D';c.bevel_depth=.0034;c.bevel_resolution=1
    for L,(cnt,r0,r1,z) in enumerate(((520,.37,.98,0.),(420,.40,.86,.012),(260,.37,.60,.026))):
        for i in range(cnt):
            a=2*math.pi*i/cnt+random.uniform(-.012,.012);n=16;e=r1*random.uniform(.82,1.02);s=c.splines.new('POLY');s.points.add(n-1);ph=random.random()*9
            for j,p in enumerate(s.points):
                u=j/(n-1);r=r0+(e-r0)*u;w=.050*noise.noise((3*math.cos(a)*1.4,3*math.sin(a)*1.4,u*2.2+L*5))+.018*math.sin(u*13+ph)*u;x=a+w*1.6;col=.030*math.exp(-((r-.56)/.055)**2);h=z+col-.05*(u-.5)**2-.03*u+.010*noise.noise((a*9,u*5,L));p.co=(r*math.cos(x),r*math.sin(x),h,1);p.radius=(1.7-1.1*u)*random.uniform(.6,1.5)
    o=bpy.data.objects.new('fib',c);bpy.context.collection.objects.link(o);c.materials.append(m1);return o
def rad(name,stops,rough=.5,spec=.3,metal=0.,noise_s=0):  # لون حسب البعد عن المركز
    m=mat(name,(1,1,1),metal,rough);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];g=n.new('ShaderNodeNewGeometry');v=n.new('ShaderNodeVectorMath');v.operation='LENGTH';sx=n.new('ShaderNodeVectorMath');sx.operation='MULTIPLY';sx.inputs[1].default_value=(1,1,0);l.new(g.outputs['Position'],sx.inputs[0]);l.new(sx.outputs[0],v.inputs[0]);r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    for p,_ in stops[1:-1]: e.new(p)
    for q,(p,c) in zip(e,stops): q.position=p;q.color=(*c,1)
    l.new(v.outputs['Value'],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Specular IOR Level'].default_value=spec;return m
def lathe(name,f,m,n=160,k=60):                           # سطح دوراني z=f(r)
    V=[];F_=[]
    for i in range(k+1):
        r,z=f(i/k)
        for j in range(n): a=2*math.pi*j/n;V.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(k):
        for j in range(n): F_.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    d=bpy.data.meshes.new(name);d.from_pydata(V,[],F_);d.materials.append(m);[setattr(p,'use_smooth',True) for p in d.polygons];o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);return o
def lid(sg,m,op,tilt):                                    # جفن: شريط سميك يلف حول الكرة
    V=[];F_=[];n,k=90,26
    for i in range(n+1):
        x=-3.2+6.4*i/n;e=op*max(0,1-(x/2.35)**2)**.72 if abs(x)<2.35 else 0
        for j in range(k+1):
            u=j/k;y=e+(u**1.25)*2.6;R=2.15;zz=math.sqrt(max(.05,R*R-min(R*R-.05,x*x*.55+min(y,1.7)**2*.75)))-1.62;lip=.16*math.exp(-((u-.05)/.05)**2)-.10*(u<.02);fold=-.10*math.exp(-((u-.30)/.035)**2);w=.012*noise.noise((x*7,y*7,sg*3))+.02*noise.noise((x*2.4,y*9,1.7*sg));V.append((x,sg*(y+tilt*x),zz+.16+lip+fold+w))
    for i in range(n):
        for j in range(k): a=i*(k+1)+j;F_.append((a,a+k+1,a+k+2,a+1) if sg>0 else (a,a+1,a+k+2,a+k+1))
    d=bpy.data.meshes.new('lid');d.from_pydata(V,[],F_);d.materials.append(m);[setattr(p,'use_smooth',True) for p in d.polygons];o=bpy.data.objects.new('lid',d);bpy.context.collection.objects.link(o);s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=2;return o
def lashes(sg,op,cnt,L,m):
    c=bpy.data.curves.new('lash','CURVE');c.dimensions='3D';c.bevel_depth=.016;c.bevel_resolution=1;random.seed(7+sg)
    for i in range(cnt):
        x=-2.15+4.3*(i+random.uniform(-.45,.45))/cnt;e=op*max(0,1-(x/2.35)**2)**.72;l=L*random.uniform(.7,1.15);dx=x*.22+random.uniform(-.10,.10);s=c.splines.new('POLY');n=10;s.points.add(n-1);z0=math.sqrt(max(.05,2.15**2-x*x*.55-e*e*.75))-1.62+.26
        for j,p in enumerate(s.points): u=j/(n-1);p.co=(x+dx*u*l,sg*(e+.05-.10*u*l+l*.62*u*u),z0+l*.72*math.sin(u*1.5),1);p.radius=1.1*(1-u*.93)
    o=bpy.data.objects.new('lash',c);bpy.context.collection.objects.link(o);c.materials.append(m)
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);sz=int(sys.argv[2]) if len(sys.argv)>2 else 3000;s=reset(sz,int(sz*9/16),int(sys.argv[3]) if len(sys.argv)>3 else 64);s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=12;studio(.10)
    A=[(0,(.0,.0,.0)),(.36,(.02,.012,.006)),(.42,(.42,.20,.055)),(.56,(.50,.30,.12)),(.72,(.20,.19,.15)),(.90,(.07,.085,.085)),(1.,(.012,.014,.016))]
    fibers(rad('fib',A,.38,.5));lathe('bed',lambda u:(.355+.65*u,-.055-.03*u),rad('bed',[(0,(0,0,0)),(.4,(.09,.04,.012)),(.6,(.06,.045,.025)),(.95,(.012,.016,.018)),(1,(.005,.006,.007))],.7))
    sc=rad('sc',[(0,(.0,)*3),(.30,(.03,.03,.03)),(.36,(.10,.095,.09)),(.46,(.40,.36,.34)),(1,(.40,.30,.28))],.35,.5);sc.node_tree.nodes  # بياض العين بمقياس ثلث
    for q in sc.node_tree.nodes:
        if q.type=='VECT_MATH' and q.operation=='MULTIPLY': q.inputs[1].default_value=(1/3,1/3,0)
    lathe('sclera',lambda u:(.99+1.7*u,math.sqrt(max(.01,1.9**2-min(1.88,.99+1.7*u)**2))-1.66),sc)
    gl=bpy.data.materials.new('gl');gl.use_nodes=True;n=gl.node_tree.nodes;l=gl.node_tree.links;g=n.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02;t=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');fr=n.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.38;l.new(fr.outputs[0],mx.inputs[0]);l.new(t.outputs[0],mx.inputs[1]);l.new(g.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs[0])
    lathe('cornea',lambda u:(1.12*u,.34*(1-u*u)**1.9-.03),gl)
    # الساعة في عمق البؤبؤ
    gd=GOLD();lathe('well',lambda u:(.36,-.05-.5*u),mat('w',(.01,.008,.006),.4,.5),k=6);bd=lathe('dial',lambda u:(.0001+.355*u,-.30),brushed('dk',(.05,.04,.035),1.,.4,grime=.5),k=4)
    for i in range(60): a=math.radians(6*i);L=.030 if i%5==0 else .014;w=.0055 if i%5==0 else .0022;r=.345-L;o=ring('t',[(-w,0),(w,0),(w,L),(-w,L)],.012,gd);o.data.bevel_depth=.001;o.rotation_euler=(0,0,-a);o.location=(r*math.sin(a),r*math.cos(a),-.285)
    for i in range(1,13): a=math.radians(30*i);x=text(str(i)[::-1].translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')),gd,'a',.075,.10,.014,res=2);x.rotation_euler=(0,0,0);x.location=(.268*math.sin(a),.268*math.cos(a),-.285)
    o=ring('r',circ(.356),.03,gd,[circ(.347)]);o.data.bevel_depth=.002;o.rotation_euler=(0,0,0);o.location=(0,0,-.27)
    sk=mat('skin',(.42,.27,.21),0,.42,bump=.55,scale=34.);sk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.12
    lid(1,sk,1.02,.03);lid(-1,sk,.93,-.03);hr=mat('hair',(.010,.007,.006),0,.35);lashes(1,1.02,120,1.05,hr);lashes(-1,.93,80,.52,hr)
    area((-2.6,2.6,3.4),(0,0,0),1.3,150,(1,.97,.92),1.0);area((3.4,-.6,2.2),(0,0,0),1.2,45,(1,.66,.38));area((0,-3.2,2.6),(0,0,0),2.,26,(.6,.75,1.));area((.0,.0,1.9),(0,0,-.3),.10,1.1,(1,.75,.45))
    d=9.;c=cam((0,0,d),(0,0,0),36*d/5.0,d+.10,.30)
    H_=[]
    for L,w in((.15,.016),(.25,.010)): o=ring('hand',[(-w,-.18*L),(w,-.18*L),(w*.9,0),(w*1.7,.55*L),(w*2.,.70*L),(0,L),(-w*2.,.70*L),(-w*1.7,.55*L),(-w*.9,0)],.012,gd,[circ(w*.45,20)]);o.data.bevel_depth=.0015;o.rotation_euler=(0,0,0);o.location=(0,0,-.255);o.hide_render=True;H_.append(o)
    shoot(f'{O}/eye.png')
    c.data.lens=36*d/1.05;c.data.dof.focus_distance=d+.27;shoot(f'{O}/pupil.png')
    for o in s.objects:                                      # العقربان وحدهما
        if o.type in('MESH','CURVE') : o.hide_render=True
    s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.render.resolution_x=s.render.resolution_y=int(sz*.6);c.data.lens=36*d/.75
    for o,nm in zip(H_,('hour','minute')): o.hide_render=False;shoot(f'{O}/{nm}.png');o.hide_render=True

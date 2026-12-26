"""نفق الزمن (25.34–26.98): الكاميرا تطير داخل ساعة نحاسية، «يوم» «واحد» ذهب ووجهه نافذة على الشارع، ثم ندخل منها.
python clock.py <مواد> <خرج> من إلى [نسبة]"""
from bl import *
import bmesh,random
T0,T1=25.34,26.98
BR=lambda:brushed('br',(.86,.50,.20),1.,.30,grime=.6,st=(3,3,60));DK=lambda:brushed('dk',(.16,.13,.11),1.,.34,grime=.5);ST=lambda:brushed('st',(.62,.60,.58),1.,.22,grime=.4)
def mesh(name,v,f,m,smooth=False):
    d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m)
    b=o.modifiers.new('b','BEVEL');b.width=.012;b.segments=2;b.limit_method='ANGLE';return o
def ring(name,prof,th,m,holes=None):                      # كفاف خارجي + فتحات، مبثوق على المحور Y
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=th/2;c.bevel_depth=.010;c.bevel_resolution=2
    for P in [prof]+(holes or []): s=c.splines.new('POLY');s.points.add(len(P)-1);s.use_cyclic_u=True;[setattr(q,'co',(x,y,0,1)) for q,(x,y) in zip(s.points,P)]
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(m);o.rotation_euler=(math.pi/2,0,0);return o
circ=lambda r,n=128,cx=0,cy=0:[(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def gear(name,r,teeth,m,th=.10,spokes=5):
    P=[];d=r*2*math.pi/teeth*.42
    for i in range(teeth):
        a=2*math.pi*i/teeth;w=2*math.pi/teeth
        for u,q in((-.27,0),(-.13,1),(.13,1),(.27,0)): R=r-d/2+d*q;P.append((R*math.cos(a+u*w),R*math.sin(a+u*w)))
    H_=[];a0=.24*r;a1=r*.80
    for k in range(spokes):
        b=2*math.pi*k/spokes;w=2*math.pi/spokes;g=.11*r;A=[]
        for j in range(13): t=b+g/a1+(w-2*g/a1)*j/12;A.append((a1*math.cos(t),a1*math.sin(t)))
        for j in range(7): t=b+w-g/a0*.8-(w-1.6*g/a0)*j/6;A.append((a0*math.cos(t),a0*math.sin(t)))
        H_.append(A)
    o=ring(name,P,th,m,H_+[circ(.07*r,32)]);return o
def dial(y,R,m,mn,rot,num=True):                          # ميناء: طوق محفور، علامات، أرقام عربية واقفة
    E=bpy.data.objects.new('dial',None);bpy.context.collection.objects.link(E)
    for a,b,t in((R,R*.955,.16),(R*.70,R*.685,.08)): o=ring('rim',circ(a),t,m,[circ(b)]);o.parent=E
    o=ring('face',circ(R*.95),.03,DK(),[circ(R*.71)]);o.parent=E;o.location=(0,.05,0)
    for i in range(60):
        a=math.radians(i*6);L=.085 if i%5==0 else .045;w=.016 if i%5==0 else .006;x=[(-w*R,0),(w*R,0),(w*R,L*R),(-w*R,L*R)];o=ring('t',x,.05,mn);o.parent=E;o.rotation_euler=(math.pi/2,a,0);r=R*.94-L*R;o.location=(r*math.sin(a),0,r*math.cos(a))
    if num:
        for i in range(1,13):
            a=math.radians(i*30);t=text(str(i)[::-1].translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')),mn,'a',R*.155,.10,.02,res=2);t.parent=E;t.location=(R*.785*math.sin(a),-.02,R*.785*math.cos(a));t['num']=1;t.rotation_euler=(math.pi/2,-rot,0)
    E.location=(0,y,0);E.rotation_euler=(0,rot,0);return E
def hand(E,L,w,m,a):
    P=[(-w,-.18*L),(w,-.18*L),(w*.9,0),(w*1.5,.55*L),(w*1.9,.70*L),(0,L),(-w*1.9,.70*L),(-w*1.5,.55*L),(-w*.9,0)];o=ring('hand',P,.05,m,[circ(w*.45,24)]);o.location=(0,E-.16,0);o.rotation_euler=(math.pi/2,a,0);return o
def window(mt,S,col=2.6):                                 # وجه الحرف = نافذة على الشارع بإحداثيات الشاشة
    n=mt.node_tree.nodes;l=mt.node_tree.links;t=n.new('ShaderNodeTexImage');t.extension='EXTEND';c=n.new('ShaderNodeTexCoord');l.new(c.outputs['Window'],t.inputs[0]);e=n.new('ShaderNodeEmission');e.inputs[1].default_value=col;l.new(t.outputs[0],e.inputs[0]);l.new(e.outputs[0],n['Material Output'].inputs['Surface']);return t
def frame_img(ts,S,i):
    p=f'{S}/3d/st/{i:05d}.png'
    for t in ts:
        o=t.image;t.image=bpy.data.images.load(p)
    if o: bpy.data.images.remove(o)
def solid_word(tx,pos,size):                              # عاج مضيء بحواف ذهب: يُقرأ فوق المسنّنات
    o=text(tx,GOLD(),'t',size,.13,.010);o.location=pos;m=mat('ivory',(0,0,0));n=m.node_tree.nodes;e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(.92,.70,.42,1);e.inputs[1].default_value=1.0;m.node_tree.links.new(e.outputs[0],n['Material Output'].inputs['Surface'])
    f=text(tx,m,'t',size,.0005,0);f.data.offset=-.004;f.parent=o;f.scale=(1,1,1);f.rotation_euler=(0,0,0);f.location=(0,0,.13+.010+.002);return o,f,None
def io(t,a,b): x=min(max((t-a)/(b-a),0),1);return x*x*(3-2*x)
def out(t,a,b,p=4): return 1-(1-min(max((t-a)/(b-a),0),1))**p
if __name__=='__main__':
    S,O=sys.argv[1:3];a,b=float(sys.argv[3]),float(sys.argv[4]);sc=float(sys.argv[5]) if len(sys.argv)>5 else 1;os.makedirs(O,exist_ok=True);step=float(os.environ.get('STEP','1'))
    s=reset(int(1920*sc),int(1080*sc),int(os.environ.get('SPP','40')));studio(.55);g,bn,st,dk=GOLD(),brushed('nm',(1.,.86,.62),1.,.25,grime=.2),ST(),DK();br=BR();random.seed(4)
    D=[dial(3.2+i*5.4,3.3 if i else 3.0,br if i%2==0 else st,g if i%2 else bn,random.uniform(-.5,.5)) for i in range(6)]
    HN=[(hand(3.2+i*5.4,1.15,.075,g,0),hand(3.2+i*5.4,1.95,.05,st if i%2 else bn,0),i) for i in range(6)]
    G=[]
    for i in range(44):
        y=-1.2+i*.85;an=i*2.4;r=random.choice((.9,1.3,1.8,2.5));q=3.1+r*.62+random.uniform(0,1.6);o=gear(f'g{i}',r,int(r*17),[br,dk,st,br][i%4],.16,random.choice((4,5,6)));o.location=(q*math.cos(an)*1.35,y,q*math.sin(an));G.append((o,(1 if i%2 else -1)*2.6/r))
    for y,p,c in((-3.5,260,(1,.72,.40)),(5.5,520,(1,.66,.32)),(13,900,(1,.62,.28)),(24,2600,(1,.70,.38))):
        L=bpy.data.lights.new('p','POINT');L.energy=p;L.color=c;L.shadow_soft_size=.5;o=bpy.data.objects.new('p',L);bpy.context.collection.objects.link(o);o.location=(.6,y,.9)
    area((-5,-5,5),(0,3,0),2.5,900,(1,.86,.66),1.);area((6,-3,-3),(0,4,0),3,420,(.45,.60,1.))
    c=cam((0,-9,0),(0,0,0),30,8,1.6);w1=solid_word('يوم',(1.42,0,.08),1.95);w2=solid_word('واحد',(-1.38,0,.08),1.95)
    x1,x2=1.62*.0,0;gap=.36;tw=w1[0]['w']+w2[0]['w']+gap;p1=tw/2-w1[0]['w']/2;p2=-tw/2+w2[0]['w']/2
    LT=[(o.data,o.data.energy) for o in s.objects if o.type=='LIGHT']
    f0,f1=round(a*30),round(b*30);k=f0
    while k<f1:
        i=int(k);p=f'{O}/{i:05d}.png';k+=step
        if os.path.exists(p): continue
        t=i/30;u=t-T0;dm=1-.88*io(t,25.45,25.95)
        for q,e0 in LT: q.energy=e0*dm              # المسنّنات تخفت حين تصل الكلمة
        for d,(e) in enumerate(D):
            r0=(.16 if d%2 else -.16)*(u+1)+d*.7;e.rotation_euler=(0,r0,0)
            for ch in e.children:
                if 'num' in ch: ch.rotation_euler=(math.pi/2,-r0,0)                       # الأرقام تبقى واقفة مقروءة
        for h,m,i_ in HN: m.rotation_euler=(math.pi/2,u*7+i_,0);h.rotation_euler=(math.pi/2,u*.9+i_*2,0)
        for o,v in G: o.rotation_euler=(math.pi/2,u*v,0)
        dive=max(0,(t-26.52)/.44);y=-14.0+5.6*out(t,T0,T0+.75,3)+.55*u+ (7.65)*min(1,dive)**2.3
        tx=(p2+w2[0]['w']*.5-.30)*min(1,dive*1.7)**1.0;c.location=(.55*math.sin(u*1.4)*(1-min(1,dive))+tx*io(dive,0,.6),y,-.35*(1-io(dive,0,.6))+.0);aim(c,(tx*io(dive,0,.6),4,.05));c.rotation_euler.rotate_axis('Z',.05*math.sin(u*2)*(1-min(1,dive)));c.data.dof.focus_distance=max(.6,-y)
        for (o,f,_),px,t0 in((w1,p1,25.50),(w2,p2,25.93)):
            e=out(t,t0,t0+.38);yy=-7*(1-e);o.location=(px,yy,.05);o.rotation_euler=(math.pi/2,0,.5*(1-e));o.hide_render=f.hide_render=t<t0
        shoot(p);print(i,flush=True)

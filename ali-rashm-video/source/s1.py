from common import *
a=args(); s=reset(a); L=60.
# ---- steel
def steel(name,base,rough,scale=1.,heat=True):
    m=M(name); co=m.add('TexCoord').outputs['Object']; mp=m.add('Mapping',i_0=co,i_3=(scale,scale*.18,scale))
    n=m.add('TexNoise',i_Vector=mp,i_Scale=9.,i_Detail=8.,i_Roughness=.7); sc=m.add('TexNoise',i_Vector=m.add('Mapping',i_0=co,i_3=(40*scale,.5*scale,40*scale)),i_Scale=3.,i_Detail=3.)
    r=m.math('MULTIPLY_ADD',n.outputs[0],.35,rough-.17); r=m.math('MULTIPLY_ADD',sc.outputs[0],.12,r)
    vo=m.add('TexVoronoi',feature='DISTANCE_TO_EDGE',i_Vector=m.add('Mapping',i_0=co,i_2=(.4,.7,.2),i_3=(9,1.1,2.3)),i_Scale=1.6)
    scr=m.math('LESS_THAN',vo.outputs[0],.012); fine=m.add('TexNoise',i_Vector=co,i_Scale=70.,i_Detail=6.,i_Roughness=.7)
    bump=m.add('Bump',i_Strength=.3,i_Distance=.012,i_Height=m.math('SUBTRACT',m.math('ADD',m.math('ADD',n.outputs[0],m.math('MULTIPLY',sc.outputs[0],.6)),m.math('MULTIPLY',fine.outputs[0],.5)),m.math('MULTIPLY',scr,.5)))
    r=m.math('MULTIPLY_ADD',fine.outputs[0],.22,m.math('SUBTRACT',r,.11))
    b=m.pbr(Base_Color=m.mix(n.outputs[0],(*[c*.55 for c in base],1),(*base,1)),Metallic=1.,Roughness=r,Normal=bump.outputs[0])
    if heat:
        y=m.add('SeparateXYZ',i_0=co).outputs[1]
        # heat falls away from chamber (y=L) toward muzzle
        d=m.math('DIVIDE',m.math('SUBTRACT',L,y),m.val(12.,'len')); h=m.math('MULTIPLY',m.math('EXPONENT',m.math('MULTIPLY',d,-1.)),m.val(1.,'heat'))
        # travelling flame front
        fr=m.math('DIVIDE',m.math('SUBTRACT',y,m.val(99.,'front')),m.val(3.,'fw')); fr=m.math('EXPONENT',m.math('MULTIPLY',m.math('MULTIPLY',fr,fr),-1.))
        fl=m.add('TexNoise',i_Vector=m.add('Mapping',i_0=co,i_3=(1.6,.35,1.6)),i_Scale=2.2,i_Detail=6.,i_Roughness=.65)
        h=m.math('ADD',h,m.math('MULTIPLY',fr,m.val(0.,'flash'))); h=m.math('MULTIPLY',h,m.math('MULTIPLY_ADD',fl.outputs[0],1.6,.15))
        col=m.ramp(m.math('MULTIPLY',h,.5,clamp=True),[(0,(1,.07,.008)),(.35,(1,.2,.03)),(.75,(1,.45,.14)),(1,(1,.75,.45))])
        m.set(b.inputs['Emission Color'],col); m.set(b.inputs['Emission Strength'],h)
    m.m.cycles.emission_sampling='NONE'
    return m.surf(b)
def boresteel():
    m=M('bore'); uv=m.add('TexCoord').outputs['UV']; co=m.add('TexCoord').outputs['Object']
    n=m.img('brushed_concrete_rough_1k.jpg',m.add('Mapping',i_0=uv,i_3=(3,8,1)).outputs[0],True,'Linear'); sc=m.img('brushed_concrete_disp_1k.png',m.add('Mapping',i_0=uv,i_3=(14,1.3,1)).outputs[0],True,'Linear')
    fl=m.img('rusty_metal_02_rough_1k.jpg',m.add('Mapping',i_0=uv,i_3=(2,2.5,1)).outputs[0],True,'Linear')
    r=m.math('MULTIPLY_ADD',n,.25,.08); r=m.math('MULTIPLY_ADD',sc,.22,r)
    bump=m.add('Bump',i_Strength=.35,i_Distance=.02,i_Height=m.math('ADD',m.math('MULTIPLY',n,.6),sc))
    y=m.add('SeparateXYZ',i_0=co).outputs[1]; d=m.math('DIVIDE',m.math('SUBTRACT',L,y),m.val(12.,'len')); h=m.math('MULTIPLY',m.math('EXPONENT',m.math('MULTIPLY',d,-1.)),m.val(1.,'heat'))
    fr=m.math('DIVIDE',m.math('SUBTRACT',y,m.val(99.,'front')),m.val(3.,'fw')); fr=m.math('EXPONENT',m.math('MULTIPLY',m.math('MULTIPLY',fr,fr),-1.))
    h=m.math('ADD',h,m.math('MULTIPLY',fr,m.val(0.,'flash'))); h=m.math('MULTIPLY',h,m.math('MULTIPLY_ADD',fl,1.5,.05))
    col=m.ramp(m.math('MULTIPLY',h,.5,clamp=True),[(0,(1,.09,.012)),(.35,(1,.2,.03)),(.75,(1,.45,.14)),(1,(1,.75,.45))])
    b=m.pbr(Base_Color=(.27,.28,.31,1),Metallic=1.,Roughness=r,Normal=bump.outputs[0],Emission_Color=col,Emission_Strength=h); m.m.cycles.emission_sampling='NONE'; return m.surf(b)
bore=boresteel()
out=steel('outer',(.20,.21,.23),.36,1.6,heat=False)
# ---- rifled bore
nt,ny=400,1000; th=np.linspace(0,2*np.pi,nt,endpoint=False); y=np.linspace(0,L,ny); TH,Y=np.meshgrid(th,y,indexing='ij')
ph=TH*4/(2*np.pi)+Y*4/26.; fr=ph-np.floor(ph); g=np.clip((fr-.06)/.05,0,1)*np.clip((.56-fr)/.05,0,1); g=g*g*(3-2*g)
R=.5+.05*g+.09*np.clip((.10-Y)/.10,0,1)**1.6
b=mesh(s,'bore',np.stack([R*np.cos(TH),Y,R*np.sin(TH)],-1).reshape(-1,3),grid(nt,ny,True)[:,::-1],bore,uv=np.stack([TH/(2*np.pi),Y/6.],-1).reshape(-1,2))
s.cycles.glossy_bounces=3; s.cycles.max_bounces=4
# ---- chamber glow disc
gm=M('glow'); co=gm.add('TexCoord').outputs['Object']; nn=gm.add('TexNoise',noise_dimensions='4D',i_Vector=co,i_W=gm.val(0.,'w'),i_Scale=2.6,i_Detail=7.,i_Roughness=.62)
e=gm.add('Emission',i_Color=gm.ramp(nn.outputs[0],[(.25,(.9,.05,.005)),(.5,(1,.26,.04)),(.72,(1,.62,.26))]),i_Strength=gm.math('MULTIPLY',gm.val(1.,'gl'),gm.math('POWER',nn.outputs[0],2.)))
glow=lathe(s,'gl',[(0,L-.1),(.6,L-.1)],gm.surf(e),n=48)
# ---- muzzle exterior (lathe): crown, barrel, brake
lathe(s,'crown',[(.59,0),(.62,-.012),(.93,-.03),(1.0,.0),(1.0,.35)],out)
lathe(s,'brake',[(1.0,.35),(1.03,.30),(1.05,-.55),(1.12,-.62),(1.5,-.62),(1.6,-.52),(1.62,-.2),(1.62,.5),(1.56,.56),(1.56,.75),(1.62,.82),(1.62,3.2),(1.5,3.35),(1.15,3.4),(1.15,16)],out,n=256)
for q in range(3):   # compensator cuts + detent
    pass
def box(name,c,sz,mat,bev=.06):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=sz; bpy.ops.object.transform_apply(location=False,scale=True)
    q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=4; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
# front sight block + post + ears, gas tube, cleaning rod
lathe(s,'sb',[(1.15,4.6),(1.9,4.65),(1.95,4.8),(1.95,8.6),(1.9,8.8),(1.15,8.85)],out)
box('st',(0,6.6,2.7),(1.0,3.0,2.6),out,.15)
for sx in (-1,1):
    e_=box('ear',(sx*.82,6.4,4.9),(.28,1.8,2.6),out,.1); e_.rotation_euler=(0,sx*-.16,0)
bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=2.4,location=(0,6.2,4.8),vertices=48); bpy.context.object.data.materials.append(out); bpy.ops.object.shade_smooth()
g_=lathe(s,'gas',[(0,9),(1.0,9),(1.1,9.1),(1.1,26)],out); g_.location=(0,0,2.9)
c_=lathe(s,'rod',[(0,3.9),(.3,3.95),(.34,4.1),(.34,20)],out,n=48); c_.location=(0,0,-1.9)
wm=M('wood'); wc=wm.add('TexCoord').outputs['Object']; b_=wm.pbr(Base_Color=wm.mix(.55,wm.img('rough_wood_diff_1k.jpg',wm.add('Mapping',i_0=wc,i_3=(.2,.2,.2)).outputs[0],proj='BOX'),(.16,.05,.02,1),'MULTIPLY'),Roughness=.38,Coat_Weight=.4); wood=wm.surf(b_)
hg=lathe(s,'hg',[(1.2,18),(2.7,18.1),(3.1,18.8),(3.2,40)],wood); 
# ---- bullet
cu=M('cu'); cc=cu.add('TexCoord').outputs['Object']; cn=cu.add('TexNoise',i_Vector=cu.add('Mapping',i_0=cc,i_3=(9,1.2,9)),i_Scale=3.,i_Detail=9.,i_Roughness=.7)
yb=cu.add('SeparateXYZ',i_0=cc).outputs[1]
cb=cu.pbr(Base_Color=cu.mix(cn.outputs[0],(.42,.16,.07,1),(.86,.45,.25,1)),Metallic=1.,Roughness=cu.math('MULTIPLY_ADD',cn.outputs[0],.3,.14),Normal=cu.add('Bump',i_Strength=.25,i_Distance=.01,i_Height=cn.outputs[0]).outputs[0],Emission_Color=(1,.16,.02,1),Emission_Strength=cu.math('MULTIPLY',cu.math('MULTIPLY_ADD',yb,1.,-1.3,clamp=True),2.))
tt=np.linspace(0,1,60); og=[(.455*(1-(1-q)**2.15)**.62 if q>0 else 0.012,q*1.75) for q in tt]; og[0]=(.0,.0)
og=[(0.,0.),(.05,.004)]+[(max(.06,r),y) for r,y in og[2:]]+[(.455,2.2),(.44,2.22),(.44,2.3),(.455,2.32),(.455,3.1),(.38,3.35),(0,3.35)]
bul=lathe(s,'bullet',og,cu.surf(cb),n=256)
# engraved rifling marks on the bullet
v=np.empty(len(bul.data.vertices)*3,'f'); bul.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); an=np.arctan2(v[:,2],v[:,0]); p=an*4/(2*np.pi)+v[:,1]*4/26.; fr=p-np.floor(p); gr=np.clip((fr-.62)/.03,0,1)*np.clip((.97-fr)/.03,0,1)*np.clip((v[:,1]-1.2)/.2,0,1)*(v[:,1]<3.2); v[:,[0,2]]*=(1-.045*gr)[:,None]; bul.data.vertices.foreach_set('co',v.ravel()); bul.data.update()
# ---- lights: warm deep in chamber, cold world outside
hot=point(s,(0,L-3,0),0,(1,.32,.07),.3)
follow=point(s,(0,40,0),0,(1,.4,.12),.15)       # burning powder behind bullet
cold=area(s,(0,-14,0),(0,0,0),10,900,(.42,.62,1.))
rimL=area(s,(-9,-3.5,6),(0,1,0),2.2,1500,(.45,.66,1.)); rimR=area(s,(8,1.5,-5),(0,1,0),1.4,420,(.5,.7,1.)); top=area(s,(1,4,13),(0,5,2),6,700,(.4,.6,1.),sy=2)
c=cam(s,20)
nose=area(s,(0,0,0),(0,1,0),.5,0,(.55,.72,1.))
ring=area(s,(0,0,0),(0,1,0),.5,0,(.42,.62,1.)); ring.data.shape='DISK'
ember=point(s,(0,3.2,0),0,(1,.22,.035),.25)
# ---- choreography
TB=1.13  # bullet meets the lens
def camy(t):
    # cruise backwards, then ease out of the muzzle
    if t<TB: return 46-9*t
    y0=46-9*TB
    u=np.clip((t-TB)/(3.72-TB),0,1); v0=9*(3.72-TB); 
    y1=-.75; 
    y=lerp(y0,y1,(u*u*(3-2*u))*.55+u*.45)
    if t>3.72: y=y1-8.6*(1-math.exp(-(t-3.72)*1.05))
    return y
def bully(t): # bullet nose position
    if t<TB: k=np.clip(t/TB,0,1); return camy(t)+lerp(9.5,-.4,k**3.2)
    return camy(t)-(t-TB)*160-1
def camf(t):
    y=camy(t); o=ss(3.6,6.4,t); sh=.012*math.exp(-max(t-TB,0)*2.2)*(t>TB-.05)
    x=o*1.75+.03*math.sin(t*1.3)+sh*math.sin(t*71); z=-o*.9+.02*math.sin(t*1.7+1)+sh*math.cos(t*83)
    look=(o*.12,y+30 if t<3.7 else lerp(y+30,1.0,ss(3.7,5.2,t)),o*.35)
    roll=-.55*t if t<3.6 else -.55*3.6-.55*.9*(1-math.exp(-(t-3.6)/.9)); 
    roll=roll+.0
    lens=lerp(17,34,ss(3.3,6.6,t)); foc=lerp(6.,abs(y)+.2,ss(3.5,4.2,t)); return (x,y,z),look,roll,lens,max(foc,.6),lerp(11,.16,ss(3.6,4.6,t)) if t>3.6 else 11
# keep horizon upright once outside: total roll must end on 2*pi*k
def roll(t):
    end=-math.pi*2*.0
    return lerp(-1.9,0,1-(1-min(t/4.9,1))**1.7)
_c=camf
def camf2(t): l=list(_c(t)); l[2]=roll(t); return l
bakecam(c,camf2,0,164)
for f in range(-1,40):
    t=f/FPS; bul.location=(0,bully(t),0); bul.rotation_euler=(0,-t*7.5,0); bul.keyframe_insert('location',frame=f); bul.keyframe_insert('rotation_euler',frame=f)
linear(bul)
def pf(t,f):
    cy=camy(t); fire=ss(0,.12,t); after=max(t-TB,0); dec=math.exp(-after/1.15)
    setv(bore,'heat',lerp(.10,.075,1-math.exp(-after/1.6))*fire*(1 if t>TB else .5)); setv(bore,'len',lerp(20,13,1-math.exp(-after/1.8)))
    setv(bore,'front',bully(t)+3.5+(2.0 if t<TB else 0)); setv(bore,'fw',1.5 if t<TB else 6.); setv(bore,'flash',(.9*fire if t<TB else 1.6*math.exp(-after/.13)))
    if t>=TB: setv(bore,'front',cy+3+after*22)
    setv(glow.data.materials[0],'gl',lerp(16,9,1-math.exp(-after/1.5))*fire); setv(glow.data.materials[0],'w',t*1.6)
    hot.data.energy=lerp(700,260,1-math.exp(-after/1.4))*fire
    follow.location=(0,bully(t)+4.2,0) if t<TB else (0,cy+3+after*20,0); follow.data.energy=(14*fire if t<TB else 60*math.exp(-after/.16)); 
    nose.location=(.22,cy-.35,.26); nose.rotation_euler=(math.pi/2,0,0); nose.data.size=.18; nose.data.energy=2.2*fire if t<TB else .5*math.exp(-after/.5)
    ring.location=(0,cy-1.2,0); ring.rotation_euler=(math.pi/2,0,0); ring.data.size=.9; ring.data.energy=(3.2*ss(.0,.3,t) if t<3.4 else 3.2*(1-ss(3.4,3.8,t)))
    ember.data.energy=9*ss(4.7,5.25,t)*(.82+.18*math.sin(t*9)*math.sin(t*5.3))*(1-ss(6.35,6.95,t))
    bul.hide_render=t>TB+.06
    ex=ss(2.6,4.6,t); cold.data.energy=500*ss(1.4,3.4,t)*(1-ex*.93); 
    for l,e_ in ((rimL,1500),(rimR,420),(top,700)): l.data.energy=e_*ss(3.2,4.6,t)*lerp(1,.0,ss(5.9,6.7,t))
render(s,a,pf)

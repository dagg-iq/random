from coffin import *
import sdf
a=args(); s=reset(a); s.cycles.diffuse_bounces=3
HWI=.205; ZL=.52; Y0,Y1=-.98,.47
m,co,d,r,bmp=wood('w',dark=.95); wd=m.surf(m.pbr(Base_Color=d,Roughness=r,Normal=bmp.outputs[0]))
# walls: two boards each side, head and foot boards
for sx in (-1,1):
    for k,(z0,z1) in enumerate(((-.16,.165),(.172,.515))):
        o=plank(s,'wall',z0,z1,Y0,Y1,0,.02,wd,seed=40+k+sx); o.rotation_euler=(0,-math.pi/2 if sx>0 else math.pi/2,0)
        o.location=(sx*(HWI),0,0 if sx>0 else 0); 
        if sx<0: o.scale=(-1,1,1)
o=plank(s,'head',-.21,.21,-.17,.515,0,.02,wd,seed=50); o.rotation_euler=(math.pi/2,0,0); o.location=(0,Y1,0)
# lid (slides head->foot)
e=bpy.data.objects.new('lid',None); s.collection.objects.link(e); L0,L1=-.70,.75  # lid local extents along y; leading edge = L0
xs=[-.235,-.118,.012,.121,.235]; g=.0042
for i in range(4):
    p=plank(s,f'l{i}',xs[i]+g/2,xs[i+1]-g/2,L0-.75,L1,0,.02,wd,seed=60+i); p.parent=e
for y in (-1.15,-.25):
    b=plank(s,'bat',-.05,.05,-.19,.19,-.021,.02,wd,seed=70); b.rotation_euler=(0,0,math.pi/2); b.location=(0,y,0); b.parent=e
LE=L0-.75
# grave-soil blockers over the slits + between lid and walls
bk=M('bk'); bk=bk.surf(bk.add('BsdfDiffuse',i_Color=(.01,.01,.01,1)))
blk=[]
for x in [xs[0]]+xs[1:4]+[xs[4]]:
    q=mesh(s,'b',[(x-.045,-1.1,.60),(x+.045,-1.1,.60),(x+.045,.6,.60),(x-.045,.6,.60)],[[0,1,2,3]],bk); blk.append(q)
# ---- mourner
cl=M('cloth'); cn=cl.add('TexNoise',i_Vector=cl.add('TexCoord').outputs['Object'],i_Scale=14.,i_Detail=5.); cloth=cl.surf(cl.pbr(Base_Color=(.004,.0045,.006,1),Roughness=.8,Sheen_Weight=.12,Normal=cl.add('Bump',i_Strength=.3,i_Distance=.01,i_Height=cn.outputs[0]).outputs[0]))
v,f=sdf.build(sdf.abaya,(-.48,-.42,-.02),(.48,.42,1.72),150); body=mesh(s,'mourner',v,f,cloth)
sk=M('skin'); sn=sk.add('TexNoise',i_Vector=sk.add('TexCoord').outputs['Object'],i_Scale=160.,i_Detail=6.); skin=sk.surf(sk.pbr(Base_Color=(.20,.135,.11,1),Roughness=.55,Normal=sk.add('Bump',i_Strength=.25,i_Distance=.0008,i_Height=sn.outputs[0]).outputs[0]))
rng=np.random.default_rng(3)
def hand(sgn):
    # local: origin at lid edge; fingers curl under (z<0) pointing +y; back of hand outside going up/-y
    F=[(-.030,.034,.0078),(-.0100,.043,.0083),(.0100,.041,.0081),(.0285,.030,.0068)]
    def f(P):
        D=None
        for x,l,r in F:
            x*=sgn; j=rng.normal(0,.0015); k1=(x*1.02,-.014,.006); k2=(x*1.05+j,-.010,-.021-.006); k3=(x*1.03+j,l*.45,-.0315); tip=(x*1.0+j*2,l,-.0285)
            q=sdf.cap(P,k1,k2,r*1.12,r*1.05); q=sdf.smin(q,sdf.cap(P,k2,k3,r*1.04,r),.004); q=sdf.smin(q,sdf.cap(P,k3,tip,r,r*.86),.003)
            D=q if D is None else sdf.smin(D,q,.0035)
        bk=sdf.cap(P,(-.022*sgn,-.03,.020),(.02*sgn,-.03,.019),.0135,.012); bk=sdf.smin(bk,sdf.cap(P,(0,-.045,.03),(0,-.10,.062),.027,.021),.03); return sdf.smin(D,bk,.012)
    v,t=sdf.build(f,(-.06,-.12,-.05),(.06,.06,.095),120); return mesh(s,'hand',v,t,skin)
hs=[hand(1),hand(-1)]
arms=[]
for h in hs:
    th=np.linspace(0,1,40); prof=[(.030+.055*q**.6+.005*math.sin(q*15)*(1-q),-q) for q in th]; ar=lathe(s,'arm',prof,cloth,n=64); arms.append(ar)
# ---- dusk sky: big emissive dome-plane with slow cloud
sm=M('sky'); sc=sm.add('TexCoord').outputs['Object']; n1=sm.add('TexNoise',noise_dimensions='4D',i_Vector=sm.add('Mapping',i_0=sc,i_3=(.22,.13,1)).outputs[0],i_W=sm.val(0.,'w'),i_Scale=1.5,i_Detail=8.,i_Roughness=.6)
yy=sm.add('SeparateXYZ',i_0=sc).outputs[1]; gr=sm.math('MULTIPLY_ADD',yy,-.045,.55,clamp=True)
skc=sm.ramp(n1.outputs[0],[(.30,(.022,.046,.085)),(.5,(.062,.112,.18)),(.72,(.17,.26,.36))]); skc=sm.mix(1.,skc,sm.ramp(gr,[(0,(.35,.4,.5)),(1,(2.3,2.2,2.1))]),'MULTIPLY')
sky=mesh(s,'sky',[(-14,-14,7),(14,-14,7),(14,14,7),(-14,14,7)],[[0,3,2,1]],sm.surf(sm.add('Emission',i_Color=skc,i_Strength=sm.val(1.,'k'))))
pl=area(s,(-1.2,.8,3.2),(0,0,0),1.6,60,(.55,.74,1.))
c=cam(s,20)
def ye(t): # leading edge of lid in world y
    a1=.50-.26*ss(9.95,10.6,t)-.26*ss(10.75,11.5,t); return a1-.20*ss(11.70,12.20,t)-.80*ss(12.14,12.80,t)**1.35
def shake(t):
    q=0
    for t0,am in ((12.80,1.),(13.02,.55),(13.2,.5),(13.36,.6),(13.5,.4)):
        if t>=t0: q+=am*math.exp(-(t-t0)*11)*math.sin((t-t0)*95)
    return q
def camf(t):
    k=shake(t); br=math.sin(t*2.4)*.0025
    return (.004*math.sin(t*.8),.0,br+.004*k),(.012*math.sin(t*.5)+.006*k,-.02+.012*math.sin(t*.7),1.),(0.),lerp(19,20.5,ss(9.9,12.9,t)),lerp(.62,.50,ss(10,11.5,t)),lerp(2.2,3.2,ss(10,12,t))
bakecam(c,camf,236,330,up=(0,1,0))
def place(t):
    y=ye(t); e.location=(0,y-LE,ZL+.022); slip=ss(12.38,12.62,t)
    hp=[Vector((-.088,y-.09*slip,ZL+.022+.05*slip)),Vector((.082,y-.004-.09*slip,ZL+.022+.05*slip))]
    by=y-1.05; body.location=(.015+.01*math.sin(t*1.5),by,-.22); body.rotation_euler=(-.56-.035*math.sin(t*1.9),0,.03*math.sin(t*1.2))
    # shoulders after lean
    for i,(h,ar) in enumerate(zip(hs,arms)):
        h.location=hp[i]; h.rotation_euler=(0,0,(-.12,.10)[i]); S=Vector(((-.165,.175)[i],by+.62,.86)); W=hp[i]+Vector((0,-.085,.05)); d_=(S-W); ar.location=W; ar.scale=(1,d_.length,1); ar.rotation_euler=d_.to_track_quat('-Y','Z').to_euler()
obs=[e,body]+hs+arms
for f in range(236,331):
    place(f/FPS)
    for o in obs:
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f); o.keyframe_insert('scale',frame=f)
for o in obs: linear(o)
KT=[13.02,13.36,13.2,13.5,12.9]
def pf(t,f):
    setv(sky.data.materials[0],'w',t*.12); fade=ss(9.85,10.15,t); setv(sky.data.materials[0],'k',1.75*fade); pl.data.energy=120*fade
    for q,k in zip(blk,KT): q.hide_render=t<k
render(s,a,pf)

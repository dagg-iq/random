from coffin import *
a=args(); s=reset(a); s.cycles.transmission_bounces=0
m,co,d,r,bmp=wood('lid')
sp=m.add('SeparateXYZ',i_0=co); HX,HY,HW=.003,-.05,.29   # hand centre / width (m)
uv=m.add('CombineXYZ',i_0=m.math('ADD',m.math('DIVIDE',m.math('SUBTRACT',sp.outputs[0],HX),HW),.5),i_1=m.math('ADD',m.math('DIVIDE',m.math('SUBTRACT',sp.outputs[1],HY),HW*1400/1200),.5),i_2=0.).outputs[0]
T=os.path.join(TEX,''); arr=m.img('hand_arr.png',uv,True,'Cubic','CLIP'); den=m.img('hand_den.png',uv,True,'Cubic','CLIP')
g=m.math('MULTIPLY',den,m.math('DIVIDE',m.math('SUBTRACT',m.val(0.,'thr'),arr),.07,clamp=True))
sp1=m.add('TexVoronoi',i_Vector=co,i_Scale=1500.); spark=m.math('LESS_THAN',sp1.outputs[0],.16)
rim=m.add('TexNoise',i_Vector=m.add('Mapping',i_0=co,i_3=(3.2,.8,1)).outputs[0],i_Scale=40.,i_Detail=10.,i_Roughness=.82); hz=m.math('MULTIPLY',m.math('MULTIPLY_ADD',rim.outputs[0],4.2,-2.15,clamp=True),m.val(0.,'haze'))   # hoarfrost over the whole lid
g=m.math('MAXIMUM',g,m.math('MULTIPLY',hz,.42))
col=m.mix(m.math('MULTIPLY',g,.95,clamp=True),d,(.86,.94,1.,1)); 
bh=m.add('Bump',i_Strength=.55,i_Distance=.0016,i_Height=g,i_Normal=bmp.outputs[0])
b=m.pbr(Base_Color=col,Roughness=m.mix(g,r,(.42,.42,.42,1)),Normal=bh.outputs[0],Emission_Color=(.55,.78,1,1),Emission_Strength=m.math('MULTIPLY_ADD',m.math('MULTIPLY',spark,g),.55,m.math('MULTIPLY',g,.05)))
b.inputs['Specular IOR Level'].default_value=.35; m.m.cycles.emission_sampling='NONE'; lid=m.surf(b)
xs=[-.33,-.205,-.062,.071,.198,.33]; gap=.0065
for i in range(5): plank(s,f'p{i}',xs[i]+gap/2,xs[i+1]-gap/2,-1.0,1.0,0,.022,lid,seed=i+3)
# battens + iron nails
bm,_,bd,br,bb=wood('bat',dark=.8); bat=bm.surf(bm.pbr(Base_Color=bd,Roughness=br,Normal=bb.outputs[0]))
nm=M('nail'); nc=nm.add('TexCoord').outputs['Object']; nn=nm.add('TexNoise',i_Vector=nc,i_Scale=300.,i_Detail=6.); nail=nm.surf(nm.pbr(Base_Color=nm.mix(nn.outputs[0],(.05,.035,.03,1),(.24,.16,.12,1)),Metallic=.8,Roughness=.55,Normal=nm.add('Bump',i_Strength=.5,i_Distance=.0006,i_Height=nn.outputs[0]).outputs[0]))
for y in (-.62,.36):
    for i in range(5):
        for k in (.25,.75):
            q=lathe(s,'n',[(0,.0032),(.0025,.0031),(.0046,.0022),(.0054,.0004),(.0054,-.004)],nail,n=40); q.rotation_euler=(math.pi/2,0,0); q.scale=(1,1,1); q.location=(lerp(xs[i],xs[i+1],k)+.006*math.sin(i*7+k*9),y+.008*math.sin(i*3.3+k*5),.0015)
# box body and dark ground
plank(s,'sl',-.352,-.334,-1.0,1.0,-.004,.42,bat,seed=20); plank(s,'sr',.334,.352,-1.0,1.0,-.004,.42,bat,seed=21)
gm=M('soil'); gc=gm.add('TexCoord').outputs['Object']; mp=gm.add('Mapping',i_0=gc,i_3=(1.6,1.6,1.6)).outputs[0]
gb=gm.pbr(Base_Color=gm.mix(1.,gm.img('brown_mud_dry_diff_1k.jpg',mp),(.35,.33,.33,1),'MULTIPLY'),Roughness=.95,Normal=gm.add('Bump',i_Strength=1.,i_Distance=.02,i_Height=gm.img('brown_mud_dry_disp_1k.png',mp,True)).outputs[0]); 
mesh(s,'g',[(-3,-3,-.45),(3,-3,-.45),(3,3,-.45),(-3,3,-.45)],[[0,1,2,3]],gm.surf(gb))
# the warmth still inside: ember light leaking between the planks
em=M('em'); en=em.add('TexNoise',noise_dimensions='4D',i_Vector=em.add('TexCoord').outputs['Object'],i_W=em.val(0.,'w'),i_Scale=5.,i_Detail=3.)
emi=em.surf(em.add('Emission',i_Color=(1,.21,.03,1),i_Strength=em.math('MULTIPLY',em.val(0.,'e'),em.math('POWER',en.outputs[0],2.))))
mesh(s,'em',[(-.32,-.95,-.05),(.32,-.95,-.05),(.32,.95,-.05),(-.32,.95,-.05)],[[0,1,2,3]],emi)
moon=area(s,(-1.7,1.25,.62),(0,0,0),.35,46,(.50,.70,1.)); fill=area(s,(1.2,-1.5,1.6),(0,0,0),1.6,3.4,(.42,.6,1.)); 
c=cam(s,40)
def camf(t):
    u=expo((t-6.75)/2.0); p=ss(8.85,9.95,t)**2
    loc=(lerp(.10,.0,u)+.004*math.sin(t*1.1),lerp(-.82,-.085,u),lerp(.36,.93,u)*(1-p*.72)+.0)
    look=(0.,lerp(-.12,-.005,u)*(1-p)+p*(-.03),0); roll=lerp(-.16,.03,ss(6.75,9.9,t))
    dist=(Vector(loc)-Vector(look)).length; return loc,look,roll,lerp(38,40,u),dist,lerp(1.1,4.,u)
bakecam(c,camf,162,240)
def pf(t,f):
    k=ss(7.42,7.62,t); thr=.19*k+.86*(1-math.exp(-max(t-7.55,0)/.75))*(t>7.55)
    setv(lid,'thr',thr); setv(lid,'haze',ss(7.9,9.6,t))
    heat=ss(6.8,7.35,t)*(1-ss(7.55,8.75,t)); setv(emi,'e',(9*heat)*(1+.12*math.sin(t*11))); setv(emi,'w',t*.9)
    L=ss(6.9,7.7,t); moon.data.energy=46*L*(1-ss(9.35,9.85,t)); fill.data.energy=3.4*L*(1-ss(9.35,9.85,t)); 
render(s,a,pf)

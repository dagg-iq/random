# red silk carried through the nave by the wind (Blender cloth sim) -> g/silk.npz
import bpy,numpy as np,math,sys
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.frame_start=1; s.frame_end=170; s.render.fps=30
nu,nv=150,34; L,Wd=3.6,.75; vs=[(0,(i/nu-.5)*L,(j/nv-.5)*Wd+.10*math.sin(i/nu*9)) for i in range(nu+1) for j in range(nv+1)]; vs=[(x+.12*math.sin(y*3.1),y,z) for x,y,z in vs]
fs=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
me=bpy.data.meshes.new('s'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('s',me); s.collection.objects.link(o); s.gravity=(0,0,-9.81)
m=o.modifiers.new('c','CLOTH'); c=m.settings; c.quality=6; c.mass=.06; c.tension_stiffness=8; c.compression_stiffness=8; c.shear_stiffness=2; c.bending_stiffness=.02; c.air_damping=1.; c.tension_damping=2; c.compression_damping=2; m.collision_settings.use_self_collision=False; c.effector_weights.gravity=.10; m.point_cache.frame_end=170
def ff(t,st,rot,**k):
    bpy.ops.object.effector_add(type=t,rotation=rot,location=k.pop('loc',(0,0,0))); f=bpy.context.object.field; f.strength=st
    for a,b in k.items(): setattr(f,a,b)
    return f
ff('WIND',float(sys.argv[1]) if len(sys.argv)>1 else 9,(math.radians(80),0,math.radians(38)),noise=1.5,seed=3)       # towards -y ,slightly up
ff('TURBULENCE',float(sys.argv[2]) if len(sys.argv)>2 else 14,(0,0,0),size=.9,noise=1,seed=5,loc=(1,2,0)); ff('TURBULENCE',5,(0,0,0),size=.35,seed=9,loc=(-1,0,1))
V=[]
for f in range(1,171):
    s.frame_set(f); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a=np.empty(len(vs)*3,'f4'); e.data.vertices.foreach_get('co',a); V.append(a.reshape(-1,3))
V=np.array(V); T=np.array([(a,b,c) for a,b,c,d in fs]+[(a,c,d) for a,b,c,d in fs],'i4'); np.savez('g/silk.npz',v=V,t=T,shape=(nu+1,nv+1)); print('silk',V.shape,[V[k].mean(0).round(2).tolist() for k in (0,40,80,120,169)],V[90].min(0).round(2),V[90].max(0).round(2))

import numpy as np; from scene import *
def tri(ms):
    dg=bpy.context.evaluated_depsgraph_get(); VV=[];T=[];o0=0
    for o in ms:
        ev=o.evaluated_get(dg); me=ev.to_mesh(); n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); mw=np.array(ev.matrix_world); VV.append(c.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]); me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); T.append(t.reshape(-1,3)+o0); o0+=n; ev.to_mesh_clear()
    return np.concatenate(VV),np.concatenate(T)
D={}
for u,n in(('74520e87c3ed46898668c83356dd9cfa','rose'),('fda46140e38747f3b69d4ad08f039c94','hand')):
    reset(); e,ms,_=load(u,n)
    if n=='rose':
        for m in ms: d=m.modifiers.new('d','DECIMATE'); d.ratio=.15
    v,t=tri(ms); D[n+'_v']=v; D[n+'_t']=t; print(n,v.shape,t.shape,v.min(0),v.max(0))
for u,n,sub in(('5884a0f5200c44ceaa7d0399bea577f9','perch',2),('30203bf39e5145f19c79e83c550139d3','fly',1)):
    s=reset(); e,ms,new=load(u,n)
    for m in ms: d=m.modifiers.new('s','SUBSURF'); d.levels=sub
    a=bpy.data.actions[0].frame_range; F=[]
    N=24 if n=='fly' else 60
    for k in range(N):
        f=a[0]+(a[1]-a[0])*k/N; s.frame_set(int(f),subframe=f-int(f)); v,t=tri(ms); F.append(v)
    D[n+'_v']=np.array(F,np.float32); D[n+'_t']=t; print(n,D[n+'_v'].shape,D[n+'_v'].min((0,1)),D[n+'_v'].max((0,1)),a)
np.savez('occ.npz',**D)

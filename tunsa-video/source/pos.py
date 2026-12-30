# analytic buffers: world position + object id per pixel (ray casting), supersampled ids
import sys,numpy as np; from scene import *
W=int(sys.argv[1]); out=sys.argv[2]; s,top=room(True); H=W*16//9
for n in('left','right','ceil'): bpy.data.objects[n].hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
P=np.zeros((H,W,3),np.float32); o=V((CX,-CD,CZ)); k=WALLW/CD
import time; t=time.time(); step=1
for y in range(H):
    vz=(.5-(y+.5)/H)*WALLW*H/W+(ZC-CZ)
    for x in range(W):
        vx=((x+.5)/W-.5)*WALLW; d=V((vx,CD,vz)).normalized(); r=s.ray_cast(dg,o,d)
        if r[0]: P[y,x]=r[1]
    if y%200==0: print(y,time.time()-t,flush=True)
np.save(f'{out}/pos.npy',P); print('top',top)

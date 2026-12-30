# glb -> g/<name>.npz : list of parts (pos,nrm,uv) + textures saved as jpg/png
import bpy,sys,numpy as np,os,json,cv2
def tex_of(m):
    if not m or not m.use_nodes: return None,(1,1,1,1),None
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None); em=None
    def walk(s,d=0):
        if d>6 or not s.is_linked: return None
        n=s.links[0].from_node
        if n.type=='TEX_IMAGE': return n.image
        for i in n.inputs:
            r=walk(i,d+1)
            if r: return r
    if b is None:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE': return n.image,(1,1,1,1),None
        return None,(1,1,1,1),None
    im=walk(b.inputs['Base Color']); e=walk(b.inputs['Emission Color']); return im,tuple(b.inputs['Base Color'].default_value),e
def save(im,p):
    if im is None: return ''
    w,h=im.size
    if w==0: return ''
    a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=(np.clip(a.reshape(h,w,4),0,1)*255).astype('u1')[...,[2,1,0,3]]   # GL order (row0=bottom)
    np.save(p,a); return p
def conv(f,name,frames=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); D=bpy.context.evaluated_depsgraph_get(); P={}; mats=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        e=o.evaluated_get(D); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.loop_triangles)
        if n==0: continue
        li=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('loops',li); vi=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('vertices',vi); mi=np.empty(n,'i4'); me.loop_triangles.foreach_get('material_index',mi)
        co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); M=np.array(o.matrix_world); co=co@M[:3,:3].T+M[:3,3]
        nr=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3)@np.linalg.inv(M[:3,:3]); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9
        uv=np.zeros((len(me.loops),2),'f4')
        if me.uv_layers: u=np.empty(len(me.loops)*2,'f4'); me.uv_layers.active.data.foreach_get('uv',u); uv=u.reshape(-1,2)
        V=np.concatenate([co[vi],nr[li],uv[li]],1).astype('f4').reshape(n,3,8)
        for k in np.unique(mi):
            m=o.material_slots[k].material if k<len(o.material_slots) else None; nm=m.name if m else '-'
            P.setdefault(nm,[]).append(V[mi==k])
    out={}; info=[]
    for i,(nm,v) in enumerate(P.items()):
        m=bpy.data.materials.get(nm); im,c,e=tex_of(m); out[f'v{i}']=np.concatenate(v).reshape(-1,8)
        info.append(dict(name=nm,tex=save(im,f'g/{name}_{i}.npy'),em=save(e,f'g/{name}_{i}e.npy'),col=c,alpha=(m.surface_render_method if m else ''),n=len(out[f'v{i}'])//3))
    np.savez(f'g/{name}.npz',**out); json.dump(info,open(f'g/{name}.json','w')); a=np.concatenate([out[k][:,:3] for k in out]); print(name,'parts',len(P),'tris',len(a)//3,'bb',a.min(0).round(2),a.max(0).round(2),flush=True)
if __name__=='__main__':
    for x in sys.argv[1:]:
        f,n=x.split('='); conv(f,n)

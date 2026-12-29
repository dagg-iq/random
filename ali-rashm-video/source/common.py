import bpy,numpy as np,sys,os,math,argparse
from mathutils import Vector,Matrix,Euler
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
FPS=24
TEX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')
def args():
    p=argparse.ArgumentParser(); p.add_argument('--f',default='0:1'); p.add_argument('--step',type=int,default=1); p.add_argument('--w',type=int,default=864)
    p.add_argument('--spp',type=int,default=48); p.add_argument('--out',required=True); p.add_argument('--threads',type=int,default=0); return p.parse_args()
def reset(a,exposure=0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=a.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.045; c.adaptive_min_samples=6
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    try: c.denoising_quality='BALANCED'
    except Exception: pass
    c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=4; c.transmission_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=4; c.use_light_tree=True
    s.render.resolution_x=a.w; s.render.resolution_y=a.w*16//9; s.render.resolution_percentage=100; s.render.fps=FPS
    s.render.use_persistent_data=True; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    if a.threads: s.render.threads_mode='FIXED'; s.render.threads=a.threads
    s.view_settings.view_transform='Raw'
    s.view_layers[0].use_pass_z=True
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
    i=s.render.image_settings
    try: i.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='DWAA' if False else 'ZIP'
    return s
def cam(s,lens=35):
    d=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',d); s.collection.objects.link(o); s.camera=o; d.sensor_fit='VERTICAL'; d.sensor_height=36; d.lens=lens; d.clip_start=.001; d.clip_end=5000; return o
def mesh(s,name,v,f,mat=None,smooth=True,uv=None):
    m=bpy.data.meshes.new(name); v=np.asarray(v,'f'); f=np.asarray(f,'i'); k=f.shape[1]
    m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*k)
    try: m.polygons.foreach_set('loop_total',np.full(len(f),k,'i'))
    except Exception: pass
    if uv is not None:
        l=m.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,'f')[f.ravel()].ravel())
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.full(len(f),smooth)); 
    o=bpy.data.objects.new(name,m); s.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
def grid(nu,nv,wrapu=False):
    u=np.arange(nu if wrapu else nu-1); v=np.arange(nv-1); U,V=np.meshgrid(u,v,indexing='ij'); U2=(U+1)%nu
    return np.stack([U*nv+V,U2*nv+V,U2*nv+V+1,U*nv+V+1],-1).reshape(-1,4)
def lathe(s,name,prof,mat,n=192,axis='y',flip=False):
    p=np.array(prof,'f'); th=np.linspace(0,2*np.pi,n,endpoint=False); r=p[:,0][None];y=p[:,1][None]
    v=np.stack([r*np.cos(th)[:,None],np.broadcast_to(y,(n,len(p))),r*np.sin(th)[:,None]],-1).reshape(-1,3); f=grid(n,len(p),True)
    if flip: f=f[:,::-1]
    return mesh(s,name,v,f,mat)
class M:
    """tiny node helper"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.n=s.t.nodes; s.l=s.t.links; s.n.clear(); s.out=s.n.new('ShaderNodeOutputMaterial')
    def add(s,t,**k):
        n=s.n.new('ShaderNode'+t)
        for a,b in k.items():
            if a.startswith('i_'): 
                key=a[2:]; key=int(key) if key.isdigit() else key.replace('_',' ')
                s.set(n.inputs[key],b)
            else: setattr(n,a,b)
        return n
    def set(s,inp,b):
        if isinstance(b,bpy.types.NodeSocket): s.l.new(b,inp)
        elif isinstance(b,bpy.types.Node): s.l.new(b.outputs[0],inp)
        else: inp.default_value=b
    def math(s,op,a,b=None,c=None,clamp=False):
        n=s.n.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,x in enumerate((a,b,c)):
            if x is not None: s.set(n.inputs[i],x)
        return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.n.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode; s.set(n.inputs[0],f); s.set(n.inputs[6],a); s.set(n.inputs[7],b); return n.outputs[2]
    def val(s,v,name):
        n=s.n.new('ShaderNodeValue'); n.name=name; n.outputs[0].default_value=v; return n.outputs[0]
    def img(s,path,vec=None,noncolor=False,interp='Cubic',ext='REPEAT',proj=None):
        n=s.n.new('ShaderNodeTexImage'); im=bpy.data.images.load(os.path.join(TEX,path) if not os.path.isabs(path) else path,check_existing=True); n.image=im; n.interpolation=interp; n.extension=ext
        if noncolor: im.colorspace_settings.name='Non-Color'
        if proj: n.projection=proj; n.projection_blend=.25
        if vec is not None: s.l.new(vec,n.inputs[0])
        return n.outputs[0]
    def pbr(s,**k):
        n=s.n.new('ShaderNodeBsdfPrincipled')
        for a,b in k.items(): s.set(n.inputs[a.replace('_',' ')],b)
        return n
    def ramp(s,f,pts,interp='LINEAR'):
        n=s.n.new('ShaderNodeValToRGB'); s.set(n.inputs[0],f); e=n.color_ramp; e.interpolation=interp
        while len(e.elements)<len(pts): e.elements.new(.5)
        for q,(p,c) in zip(e.elements,pts): q.position=p; q.color=(*c,1) if len(c)==3 else c
        return n.outputs[0]
    def surf(s,n): s.l.new(n.outputs[0] if isinstance(n,bpy.types.Node) else n,s.out.inputs[0]); return s.m
def setv(m,name,v): m.node_tree.nodes[name].outputs[0].default_value=v
def area(s,loc,look,size,e,col,sy=None,spread=None):
    d=bpy.data.lights.new('a','AREA'); d.energy=e; d.color=col; d.size=size
    if sy: d.shape='RECTANGLE'; d.size_y=sy
    if spread: d.spread=spread
    o=bpy.data.objects.new('a',d); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def point(s,loc,e,col,r=.1):
    d=bpy.data.lights.new('p','POINT'); d.energy=e; d.color=col; d.shadow_soft_size=r; o=bpy.data.objects.new('p',d); s.collection.objects.link(o); o.location=loc; return o
def linear(o):
    a=o.animation_data
    if not a or not a.action: return
    try: fcs=a.action.fcurves
    except AttributeError:
        fcs=[fc for l in a.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
def bakecam(o,fn,f0,f1,up=None):
    """fn(t)->(loc,look,roll,lens,focus,fstop); keys on every frame"""
    for f in range(f0-1,f1+2):
        loc,look,roll,lens,foc,fst=fn(f/FPS); fw=(Vector(look)-Vector(loc)).normalized()
        if up is None: m=fw.to_track_quat('-Z','Y').to_matrix()
        else: rt=fw.cross(Vector(up)).normalized(); uu=rt.cross(fw); m=Matrix((rt,uu,-fw)).transposed()
        m=m@Matrix.Rotation(roll,3,'Z')
        o.location=loc; o.rotation_mode='QUATERNION'; nq=m.to_quaternion()
        if f>f0-1 and nq.dot(o.rotation_quaternion)<0: nq.negate()
        o.rotation_quaternion=nq; o.data.lens=lens
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); o.data.keyframe_insert('lens',frame=f)
        if foc: o.data.dof.use_dof=True; o.data.dof.focus_distance=foc; o.data.dof.aperture_fstop=fst; o.data.dof.keyframe_insert('focus_distance',frame=f); o.data.dof.keyframe_insert('aperture_fstop',frame=f)
    linear(o); linear(o.data)
def render(s,a,perframe):
    os.makedirs(a.out,exist_ok=True); import time,json
    fl=[int(q) for q in a.f.split(',')] if ',' in a.f else range(*map(int,a.f.split(':')),a.step)
    cams={}
    for f in fl:
        p=os.path.join(a.out,f'{f:04d}.exr')
        if os.path.exists(p) and os.path.getsize(p)>1000: continue
        t=time.time(); s.frame_set(f); perframe(f/FPS,f); s.render.filepath=p; bpy.ops.render.render(write_still=True)
        o=s.camera; json.dump(dict(m=[list(r) for r in o.matrix_world],lens=o.data.lens,sh=o.data.sensor_height),open(p[:-4]+'.json','w'))
        print('FRAME',f,round(time.time()-t,1),flush=True)
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return float(x*x*(3-2*x)) if np.ndim(x)==0 else x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def expo(x): x=min(max(x,0),1); return x*x*x*(x*(x*6-15)+10)

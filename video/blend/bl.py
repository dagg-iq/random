"""أساس مشاهد Blender: نص مجسّم، مواد، إضاءة استوديو، إعداد Cycles."""
import bpy,math,sys,os,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import glyph
def reset(w=1920,h=1080,spp=48,transparent=False):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.max_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.film_transparent=transparent;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA' if transparent else 'RGB';s.render.threads_mode='AUTO';return s
def mat(name,col,metal=0.,rough=.4,emit=None,es=0.,bump=0.,scale=40.,rvar=0.,coat=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    if bump or rvar:
        t=n.new('ShaderNodeTexCoord');z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=scale;z.inputs['Detail'].default_value=8;l.new(t.outputs['Object'],z.inputs['Vector'])
        if bump: u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.01;l.new(z.outputs['Fac'],u.inputs['Height']);l.new(u.outputs['Normal'],b.inputs['Normal'])
        if rvar: r=n.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=.65;r.inputs['To Min'].default_value=max(.03,rough-rvar);r.inputs['To Max'].default_value=rough+rvar;l.new(z.outputs['Fac'],r.inputs['Value']);l.new(r.outputs['Result'],b.inputs['Roughness'])
    return m
def brushed(name,col,metal,rough,coat=0.,grime=.5,st=(3,3,160),bump=.12):   # معدن ممشّط: خدوش دقيقة + بقع قِدم
    m=mat(name,col,metal,rough,coat=coat);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];t=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;l.new(t.outputs['Object'],mp.inputs[0])
    z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=3;z.inputs['Detail'].default_value=6;l.new(mp.outputs[0],z.inputs['Vector']);u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.004;l.new(z.outputs['Fac'],u.inputs['Height']);l.new(u.outputs[0],b.inputs['Normal'])
    g=n.new('ShaderNodeTexNoise');g.inputs['Scale'].default_value=5;g.inputs['Detail'].default_value=10;g.inputs['Roughness'].default_value=.7;l.new(t.outputs['Object'],g.inputs['Vector']);r=n.new('ShaderNodeMapRange');r.inputs[1].default_value=.38;r.inputs[2].default_value=.62;r.inputs[3].default_value=1-grime;r.inputs[4].default_value=1.;l.new(g.outputs['Fac'],r.inputs[0])
    x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[6].default_value=(*col,1);l.new(r.outputs[0],x.inputs[7]);l.new(x.outputs[2],b.inputs['Base Color']);q=n.new('ShaderNodeMapRange');q.inputs[1].default_value=.35;q.inputs[2].default_value=.65;q.inputs[3].default_value=rough+.14;q.inputs[4].default_value=rough;l.new(g.outputs['Fac'],q.inputs[0]);l.new(q.outputs[0],b.inputs['Roughness']);return m
def GOLD(): return brushed('g',(1.,.64,.27),1.,.25,grime=.26)
def RED(): return brushed('r',(.42,.006,.003),.60,.38,grime=.65,st=(5,5,40),bump=.25)
def BONE(): return brushed('b',(.80,.72,.60),0.,.55,grime=.38,st=(12,12,12),bump=.35)
def text(txt,m,k='a',size=1.,depth=.10,bevel=.018,name='t',res=5):   # مركزه الأصل، يقابل -Y
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.resolution_u=10;c.extrude=depth;c.bevel_depth=bevel;c.bevel_resolution=res;c.offset=-bevel*.8;C=glyph.contours(glyph.path(txt,k));X=[p[0] for q in C for p in q];x0=(min(p[0] for p in X)+max(p[0] for p in X))/2;y0=(min(p[1] for p in X)+max(p[1] for p in X))/2
    for q in C:
        s=c.splines.new('BEZIER');s.bezier_points.add(len(q)-1);s.use_cyclic_u=True
        for b,(p,l,r) in zip(s.bezier_points,q): b.handle_left_type=b.handle_right_type='FREE';b.co=(p[0]-x0,p[1]-y0,0);b.handle_left=(l[0]-x0,l[1]-y0,0);b.handle_right=(r[0]-x0,r[1]-y0,0)
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.scale=(size,)*3;o.rotation_euler=(math.pi/2,0,0);c.materials.append(m);o['w']=(max(p[0] for p in X)-min(p[0] for p in X))*size;o['h']=(max(p[1] for p in X)-min(p[1] for p in X))*size;return o
def area(loc,to,size,power,col=(1,1,1),sy=None):
    d=bpy.data.lights.new('L','AREA');d.energy=power;d.color=col;d.size=size
    if sy: d.shape='RECTANGLE';d.size_y=sy
    o=bpy.data.objects.new('L',d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,to);return o
def aim(o,to): o.rotation_euler=(Vector(to)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
def cam(loc,to,lens=50,dof=None,fs=2.8):
    d=bpy.data.cameras.new('C');d.lens=lens;o=bpy.data.objects.new('C',d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,to);bpy.context.scene.camera=o
    if dof: d.dof.use_dof=True;d.dof.focus_distance=dof;d.dof.aperture_fstop=fs
    return o
def world(col=(.02,.02,.025),k=1.):
    w=bpy.data.worlds.new('W');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*col,1);w.node_tree.nodes['Background'].inputs[1].default_value=k;return w
def studio(k=1.,tint=(1,.9,.78)):                        # عالم أسود فيه أشرطة ضوء: هذا اللي يعطي المعدن شكله
    w=world((0,0,0));n=w.node_tree.nodes;l=w.node_tree.links;t=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(t.outputs['Generated'],sp.inputs[0]);r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    P=[(0,.004),(.30,.012),(.47,.03),(.50,.10),(.56,.02),(.66,.05),(.72,1.),(.78,1.1),(.84,.06),(1,.25)];e[0].position=0;e[1].position=1
    for p,v in P[1:-1]: e.new(p)
    for q,(p,v) in zip(sorted(e,key=lambda x:x.position),P): q.color=(v*tint[0],v*tint[1],v*tint[2],1)
    m=n.new('ShaderNodeMapRange');m.inputs[1].default_value=-1;l.new(sp.outputs['Z'],m.inputs['Value']);l.new(m.outputs[0],r.inputs[0]);l.new(r.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=k
    p=n.new('ShaderNodeLightPath');q=n.new('ShaderNodeMath');q.operation='SUBTRACT';q.inputs[0].default_value=1;l.new(p.outputs['Is Camera Ray'],q.inputs[1]);z=n.new('ShaderNodeMath');z.operation='MULTIPLY';z.inputs[1].default_value=k;l.new(q.outputs[0],z.inputs[0]);l.new(z.outputs[0],n['Background'].inputs[1]);return w   # الكاميرا ترى سواداً
def shoot(p): bpy.context.scene.render.filepath=p;bpy.ops.render.render(write_still=True)

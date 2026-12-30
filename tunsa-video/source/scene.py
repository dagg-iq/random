import bpy,math,mathutils,sys,os
from mathutils import Vector as V
R=os.path.dirname(os.path.abspath(__file__))
SUN=V((0.52,1.0,-0.21))      # travel direction per metre of y
WALLW=1.80                    # visible width on the wall (m)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.view_settings.view_transform='Raw'; s.render.film_transparent=False
    return s
def img(n,cs='sRGB'):
    i=bpy.data.images.load(f'{R}/tex/{n}',check_existing=True); i.colorspace_settings.name=cs; return i
def pbr(name,tex,scale,ofs=(0,0,0),tint=(1,1,1),rough=1.0,bump=.4,rot=0,coord='UV',val=1.,sat=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Location'].default_value=ofs; mp.inputs['Rotation'].default_value=(0,0,rot)
    l.new(tc.outputs[coord],mp.inputs[0])
    def T(k,cs):
        t=n.new('ShaderNodeTexImage'); t.image=img(f'{tex}_{k}',cs); l.new(mp.outputs[0],t.inputs[0]); t.interpolation='Cubic'; return t
    d=T('diff_1k.jpg','sRGB'); h=n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; l.new(d.outputs[0],h.inputs['Color'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1; l.new(h.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*tint,1)
    l.new(mx.outputs[2],b.inputs['Base Color'])
    r=T('rough_1k.jpg','Non-Color'); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=rough; l.new(r.outputs[0],mm.inputs[0]); l.new(mm.outputs[0],b.inputs['Roughness'])
    nm=n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=bump; l.new(T('nor_gl_1k.jpg','Non-Color').outputs[0],nm.inputs['Color']); l.new(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value=.35
    return m,mx,mp
def simple(name,col,rough=.5,metal=0,trans=0,ior=1.45,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=ior; b.inputs['Specular IOR Level'].default_value=spec
    return m
def quad(name,vs,uv,mat):
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],[tuple(range(len(vs)))]); u=me.uv_layers.new()
    for i,c in enumerate(uv): u.data[i].uv=c
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); return o
def lathe(name,prof,mat,seg=96):
    vs=[];fs=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): fs.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.validate(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    return o
def spline(pts,n=60):
    import numpy as np
    from scipy.interpolate import PchipInterpolator as P
    z=np.array([p[1] for p in pts]); r=np.array([p[0] for p in pts]); zz=np.linspace(z[0],z[-1],n); return [(float(a),float(b)) for a,b in zip(P(z,r)(zz),zz)]
OUT=[(.0215,0),(.0232,.006),(.0275,.022),(.0262,.036),(.0205,.054),(.0212,.064),(.0262,.084),(.0290,.096)]
def glass(loc,tea=True,k=1.):
    """istikan: tulip glass, tea, saucer, spoon"""
    o=spline(OUT); t=.0016
    inn=[(max(r-t,1e-4),z) for r,z in o if z>.007]
    prof=[(0,0)]+o+[(o[-1][0]-t/2,o[-1][1]+.0006)]+inn[::-1]+[(0,.0072)]
    gm=simple('glass',(1,1,1),.0,0,1,1.5)
    g=lathe('glass',prof,gm); L=[g]
    rim=simple('gold',(.83,.55,.18),.22,1)
    for z in (.0925,):
        r=[a for a in o if a[1]<=z][-1][0]; L.append(lathe('rim',[(r+.0001,z),(r+.0006,z+.0003),(r+.0009,z+.0022),(r+.0003,z+.0024)],rim))
    if tea:
        top=.083; tp=[(r-t-.00005,z) for r,z in o if .0075<z<top]
        tm=bpy.data.materials.new('tea'); tm.use_nodes=True; b=tm.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=0; b.inputs['IOR'].default_value=1.33; b.inputs['Base Color'].default_value=(1,1,1,1)
        va=tm.node_tree.nodes.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value=(.86,.24,.03,1); va.inputs['Density'].default_value=62
        tm.node_tree.links.new(va.outputs[0],tm.node_tree.nodes['Material Output'].inputs['Volume'])
        L.append(lathe('tea',[(0,.0074)]+tp+[(0,top)],tm))
    por=simple('porcelain',(.86,.84,.80),.12); red=simple('redline',(.42,.03,.03),.2)
    sa=lathe('saucer',[(0,.003),(.024,.003),(.026,.0),(.030,.0),(.034,.004),(.050,.0095),(.0585,.0135),(.0592,.0145),(.058,.0148),(.049,.0115),(.033,.0062),(.025,.0056),(0,.0056)],por); L.append(sa)
    L.append(lathe('red1',[(.0535,.0130),(.0565,.0143),(.0566,.0145),(.0536,.0133)],red))
    for q in L:
        if q.name.split('.')[0] in('glass','rim','tea'): q.location.z+=.0060
    # spoon
    st=simple('steel',(.75,.74,.72),.18,1)
    cu=bpy.data.curves.new('sp','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0011; sp=cu.splines.new('BEZIER'); P=[(-.052,-.030,.0165),(-.01,-.040,.0135),(.030,-.042,.0150)]
    sp.bezier_points.add(2)
    for p,c in zip(sp.bezier_points,P): p.co=c; p.handle_left_type=p.handle_right_type='AUTO'
    so=bpy.data.objects.new('spoon',cu); bpy.context.scene.collection.objects.link(so); cu.materials.append(st); L.append(so)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=16); bw=bpy.context.object; bw.scale=(.0115,.0072,.0022); bw.location=(.040,-.0425,.0150); bw.data.materials.append(st); L.append(bw)
    for p in bw.data.polygons: p.use_smooth=True
    e=bpy.data.objects.new('istikan',None); bpy.context.scene.collection.objects.link(e); e.location=loc; e.scale=(k,)*3
    for q in L: q.parent=e
    return e,L
def load(u,name):
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{R}/obj/{u}.glb'); new=[o for o in bpy.data.objects if o not in pre]
    bpy.context.view_layer.update()
    for o in list(new):
        if o.name.startswith('Icosphere'): new.remove(o); bpy.data.objects.remove(o)
    ms=[o for o in new if o.type=='MESH']
    e=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: mw=o.matrix_world.copy(); o.parent=e; o.matrix_world=mw
    return e,ms,new
def bbox(ms):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in ms:
        ev=o.evaluated_get(dg); me=ev.to_mesh(); P+=[ev.matrix_world@v.co for v in me.vertices]; ev.to_mesh_clear()
    return V([min(p[i] for p in P) for i in range(3)]),V([max(p[i] for p in P) for i in range(3)])
def place(e,ms,h,xy,z=0,rot=0):
    a,b=bbox(ms); k=h/(b.z-a.z); c=(a+b)/2
    e.matrix_world=mathutils.Matrix.Translation((xy[0],xy[1],z))@mathutils.Matrix.Rotation(rot,4,'Z')@mathutils.Matrix.Scale(k,4)@mathutils.Matrix.Translation((-c.x,-c.y,-a.z)); bpy.context.view_layer.update(); return k
CH=(-.40,-.62); TB=(.33,-.60); TH=.70
GA=(.135,-.66); BT=(.30,-.56); GB=(.43,-.60)
def room(tea=True):
    s=reset()
    up,mxu,_=pbr('upper','painted_plaster_wall',1/1.7,tint=(1.0,.90,.74),bump=.9,val=1.12)
    # stains over the upper paint
    n=up.node_tree.nodes; l=up.node_tree.links
    t=n.new('ShaderNodeTexImage'); t.image=img('grey_plaster_03_diff_1k.jpg'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.42,)*3; mp.inputs['Location'].default_value=(.27,.4,0); tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['UV'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0])
    g=n.new('ShaderNodeRGBToBW'); l.new(t.outputs[0],g.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.18; mr.inputs[2].default_value=.42; mr.inputs[3].default_value=.62; mr.inputs[4].default_value=1.05; l.new(g.outputs[0],mr.inputs[0])
    m2=n.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs['Factor'].default_value=.75; l.new(mxu.outputs[2],m2.inputs[6]); l.new(mr.outputs[0],m2.inputs[7]); l.new(m2.outputs[2],n['Principled BSDF'].inputs['Base Color'])
    da,_,_=pbr('dado','blue_plaster_weathered',1/1.15,ofs=(.1,.05,0),tint=(.60,.80,.78),bump=.7,rough=.62,val=.95)
    fl,_,_=pbr('floor','terrazzo_tiles',1/1.6,tint=(.86,.70,.60),bump=.35,rough=.42,val=.95)
    D=.93; X=3.0; H=3.2
    W=quad('wall_up',[(-X,0,D),(X,0,D),(X,0,H),(-X,0,H)],[(-X,D),(X,D),(X,H),(-X,H)],up)
    quad('wall_dado',[(-X,-.0015,0),(X,-.0015,0),(X,-.0015,D),(-X,-.0015,D)],[(-X,0),(X,0),(X,D),(-X,D)],da)
    quad('dado_top',[(-X,-.0015,D),(X,-.0015,D),(X,0,D),(-X,0,D)],[(0,0),(1,0),(1,.01),(0,.01)],da)
    # hand painted stripe above the dado
    st=simple('stripe',(.13,.10,.075),.5); quad('stripe',[(-X,-.0019,D-.004),(X,-.0019,D-.002),(X,-.0019,D+.014),(-X,-.0019,D+.0125)],[(0,0)]*4,st)
    quad('floor',[(-X,-7,0),(X,-7,0),(X,0,0),(-X,0,0)],[(-X,-7),(X,-7),(X,0),(-X,0)],fl)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.009,.045)); sk=bpy.context.object; sk.scale=(2*X,.018,.09); sk.data.materials.append(simple('skirt',(.16,.115,.085),.45)); sk.name='skirt'
    wh=simple('white',(.55,.50,.42),.9)
    quad('left',[(-2.1,-7,0),(-2.1,0,0),(-2.1,0,H),(-2.1,-7,H)],[(0,0)]*4,wh); quad('right',[(2.1,0,0),(2.1,-7,0),(2.1,-7,H),(2.1,0,H)],[(0,0)]*4,wh); quad('ceil',[(-X,0,H),(X,0,H),(X,-7,H),(-X,-7,H)],[(0,0)]*4,wh)
    c,cm,_=load('c226b9e0cace4a20bf017b7061ada18d','chair'); place(c,cm,.93,CH,0,CHR)
    t_,tm,_=load('86091129fc304b5d951dbd5352dcb04f','table'); k=place(t_,tm,TH,TB,0,.3)
    t_.scale=(t_.scale[0]*.63,t_.scale[1]*.63,t_.scale[2]); bpy.context.view_layer.update()
    a,b=bbox(tm); t_.location.x+=TB[0]-(a.x+b.x)/2; t_.location.y+=TB[1]-(a.y+b.y)/2; bpy.context.view_layer.update(); a,b=bbox(tm); print('table',a,b); top=b.z
    e,L=glass((GA[0],GA[1],top),tea,1.18)
    # empty bottle (the vase whose rose only exists as a shadow)
    bo=[(0,0),(.030,0),(.0325,.004),(.0325,.10),(.031,.115),(.020,.140),(.0125,.155),(.0118,.185),(.0140,.187),(.0140,.196),(.0125,.197),(.0100,.196),(.0098,.155),(.018,.138),(.0285,.114),(.0300,.10),(.0300,.007),(0,.006)]
    gm=simple('bottle',(.80,.93,.86),.02,0,1,1.5); q=lathe('bottle',bo,gm); q.location=(BT[0],BT[1],top)
    # light switch
    for nm,sz,loc,col in(('sw1',(.082,.012,.082),(-.63,-.006,1.30),(.62,.55,.42)),('sw2',(.026,.010,.036),(-.63,-.016,1.30),(.50,.43,.32))):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sz; o.name=nm; o.data.materials.append(simple(nm,col,.35)); bv=o.modifiers.new('b','BEVEL'); bv.width=.003; bv.segments=3
    cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); s.collection.objects.link(co); s.camera=co
    co.location=(CX,-CD,CZ); co.rotation_euler=(math.pi/2,0,0); cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=36*CD/WALLW; cam.shift_y=(ZC-CZ)/WALLW
    return s,top
CHR=-math.pi/2; CX=.14; CD=5.4; CZ=1.22; ZC=1.43
def sunlamp(s,e=1.0,ang=.0093):
    l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.angle=ang; o=bpy.data.objects.new('sun',l); s.collection.objects.link(o); o.rotation_euler=SUN.to_track_quat('-Z','Y').to_euler(); return o
def area(s,loc,rot,sx,sy,e,col=(1,1,1),name='a'):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=col; o=bpy.data.objects.new(name,l); s.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.visible_camera=False; return o

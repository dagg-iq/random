import sys; from scene import *
lay,tea,W,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s,top=room(bool(tea)); s.world=bpy.data.worlds.new('w')
bg=s.world.node_tree.nodes.get('Background') if s.world.node_tree else None
s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[1].default_value=0
c=s.cycles; c.samples=spp; c.use_denoising=True; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.008; c.max_bounces=14; c.transmission_bounces=14; c.transparent_max_bounces=16; c.caustics_refractive=True; c.caustics_reflective=False; c.sample_clamp_indirect=6; c.blur_glossy=.4
glassy=[o for o in bpy.data.objects if o.name.split('.')[0] in('glass','tea','bottle')]
if lay=='S':
    for n in('left','right','ceil'): bpy.data.objects[n].hide_render=True
    for o in glassy: o.visible_shadow=False
    sunlamp(s,math.pi); c.diffuse_bounces=0; c.glossy_bounces=3; c.sample_clamp_indirect=3
    s.view_layers[0].use_pass_position=True; s.view_layers[0].use_pass_object_index=True
if lay=='A':
    area(s,(-2.05,-2.6,1.75),(math.pi/2,0,-math.pi/2),1.3,2.0,16,(1,1,1),'sky')   # skylight through the window
    area(s,(.6,-6.4,2.2),(math.radians(78),0,0),2.5,2.0,9,(1,1,1),'fill')
if lay=='G':
    # first bounce of the light patch, as a cosine emitter lying on the wall
    area(s,(.22,-.006,1.30),(-math.pi/2,0,0),1.36,2.2,10,(1,1,1),'bounce')
s.render.resolution_x=W; s.render.resolution_y=W*16//9
if len(sys.argv)>6:   # crop x0 x1 y0 y1 (fractions, y up)
    s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=map(float,sys.argv[6].split(','))
s.render.image_settings.file_format='OPEN_EXR_MULTILAYER' if False else 'OPEN_EXR'; s.render.image_settings.color_depth='32'; s.render.image_settings.color_mode='RGB'
s.render.filepath=f'{out}/{lay}{tea}.exr'; bpy.ops.render.render(write_still=True)

import bpy,math
def reset(w,h,spp=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.render.resolution_x=w; s.render.resolution_y=h; s.render.threads_mode='AUTO'; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=24
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; return s
def cam(loc,look,lens=50,sx=0,sy=0):
    from mathutils import Vector
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.shift_x=sx; c.shift_y=sy; bpy.context.scene.camera=o; return o
def light(t,loc,look,e,size=1,col=(1,1,1),**k):
    from mathutils import Vector
    l=bpy.data.lights.new('l',t); l.energy=e; l.color=col
    if t=='AREA': l.size=size
    elif t=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    for a,b in k.items(): setattr(l,a,b)
    o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def world(c,s=1): b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
def render(f,png=True):
    s=bpy.context.scene; s.render.filepath=f; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; bpy.ops.render.render(write_still=True)

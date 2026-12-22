import sys,os,time; from base import *; from bpy_extras.object_utils import world_to_camera_view as wv; from mathutils import Vector
OUT='./fr/'; sc=bpy.context.scene if False else None
def kids(o): return [o]+[x for c in o.children for x in kids(c)]
for k in sys.argv[1:]:
    for m in ('scenes','sets','cast','eleph','human'): sys.modules.pop(m,None)
    s=reset(1200,1060,18); s.render.use_persistent_data=False; import scenes as Z
    getattr(Z,'s'+k)(); bg=set(bpy.data.objects); n=20 if k=='5' else 8 if k in '12' else 15
    def clear():
        for o in list(bpy.data.objects):
            if o not in bg: bpy.data.objects.remove(o)
        bpy.data.orphans_purge(do_recursive=True)
    if k!='5' and not os.path.exists(OUT+k+'_bg.png'):
        getattr(Z,'a'+k)(0)
        for o in bpy.data.objects:
            if o not in bg: o.visible_camera=False
        render(OUT+k+'_bg.png'); clear()
    if k!='5':
        s.render.film_transparent=True
        for o in bg:
            if o in Z.HOLD: o.is_holdout=True
            elif o.type in('MESH','CURVE'): o.visible_camera=False
    for i in range(n):
        f=OUT+f'{k}_{i:02d}.png'
        if os.path.exists(f): continue
        t0=time.time(); getattr(Z,'a'+k)(i/n if k=='5' else -.25+.5*i/(n-1)); bpy.context.view_layer.update()
        if k!='5':
            P=[wv(s,s.camera,o.matrix_world@Vector(c)) for o in bpy.data.objects if o not in bg and o.type in('MESH','CURVE') for c in o.bound_box]
            r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x=max(0,min(p.x for p in P)-.02); r.border_max_x=min(1,max(p.x for p in P)+.02); r.border_min_y=max(0,min(p.y for p in P)-.02); r.border_max_y=min(1,max(p.y for p in P)+.02)
        render(f); clear(); print('OK',k,i,round(time.time()-t0,1),flush=True)

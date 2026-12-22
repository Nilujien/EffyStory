import human as H, mh, bpy, math, numpy as np
from mathutils import Vector
CH='macrodetails/height/{g}-child-averagemuscle-averageweight-minheight'
def P(name,col,rough=.4,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a].default_value=v
    return m
def tube(pts,r,m,parent=None,closed=False,res=6):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p[:3]; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=p[3] if len(p)>3 else 1
    s.use_cyclic_u=closed; o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(m)
    if parent: o.parent=parent
    return o
def bones(d): # raccourcis symétriques: 'arm' -> R/L
    return d
def arms(l=(-36,0,0),r=(-36,0,0),le=0,re=0,legs=4):
    """l/r: (baisser, avancer, torsion) ; le/re: flexion du coude"""
    p={'upperarm01.L':[('z',l[0]),('x',-l[1])],'upperarm01.R':[('z',-r[0]),('x',-r[1])],'lowerarm01.L':[('x',-le)],'lowerarm01.R':[('x',-re)],
       'upperleg01.L':[('z',-legs)],'upperleg01.R':[('z',legs)]}
    for s in 'LR':
        for f in (2,3,4,5):
            for j in (1,2,3): p[f'finger{f}-{j}.{s}']=[('z',-14 if s=='L' else 14)]
    return p
def merge(*a):
    o={}
    for d in a:
        for k,v in d.items(): o[k]=o.get(k,[])+v
    return o
def eyes3(h): return (Vector(h['at'](h['J']['eye.L____head'],'head')),Vector(h['at'](h['J']['eye.R____head'],'head')))
def effy(name='Effy',pose=None,hair='hair_toigo_blunt_bob_with_bangs',look=0,nod=0,smile=.9,**k):
    pose=merge(pose or arms(),{'head':[('x',nod),('y',look)],'neck01':[('y',look*.4)]})
    ex={'head/head-scale-vert-incr':.6,'head/head-scale-horiz-incr':.5,'head/head-scale-depth-incr':.6,'head/head-age-decr':.8,'head/head-round':.3,CH:1,'eyes/l-eye-scale-incr':.7,'eyes/r-eye-scale-incr':.7}
    return H.human(name,extra=ex,pose=pose,smile=smile,eyes='brown',skin='young_caucasian_female2',
      parts=[('outfit_wdg_mycenaean_tunic',dict(rough=.8,tint=(1,.62,.05),mix='MULTIPLY',sheen=.2) ,{}),(hair,dict(rough=.45,sat=.75,val=.55),{}),('shoes_shoes01',dict(rough=.35,tint=(.9,.06,.05),mix='COLOR',fac=.9),{})],**{a:b for a,b in k.items() if a!='alt'})
def glasses(h,m,r=.021):
    L,R=eyes3(h); f=(L-R).cross(Vector((0,0,1))).normalized(); 
    if f.y>0: f=-f
    up=Vector((0,0,1)); side=(L-R).normalized(); up=side.cross(f)*-1; up=up if up.z>0 else -up
    for c in (L,R):
        o=c+f*.032-up*.004; tube([o+side*math.cos(t)*r*1.12+up*math.sin(t)*r for t in [i*math.pi/5 for i in range(10)]],.0013,m,h['root'],True)
        s=1 if c is L else -1; e=o+side*s*r*1.12+up*.006; tube([e,e+side*s*.012-f*.02,e+side*s*.016-f*.1],.0012,m,h['root'])
    a=L+f*.032-side*r*1.1; b=R+f*.032+side*r*1.1; tube([a,(a+b)/2+up*.004,b],.0013,m,h['root'])

from mathutils.bvhtree import BVHTree
import random
def moustache(h,col,w=.042,n=700,ln=.02,curl=0):
    rd=random.Random(3); body=h['objs'][[o.name.split('.')[0].endswith('_body') for o in h['objs']].index(True)]
    V=[v.co.copy() for v in body.data.vertices]; bvh=BVHTree.FromPolygons(V,[list(p.vertices) for p in body.data.polygons])
    L,R=eyes3(h); side=(L-R).normalized(); mid=(L+R)/2; up=Vector((0,0,1)); f=side.cross(up).normalized(); f=f if f.y<0 else -f
    # nez = point le plus en avant sous les yeux
    c=[v for v in V if abs((v-mid).dot(side))<.012 and -.07<(v-mid).z<-.01]; nose=max(c,key=lambda v:v.dot(f)); base=nose.z-mid.z-.017
    cu=bpy.data.curves.new('mo','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00055; cu.bevel_resolution=1
    for i in range(n):
        x=rd.uniform(-1,1); z=base+rd.uniform(-.007,.005)*(1-.4*abs(x)); p=mid+side*x*w*.72+up*(z-.004*abs(x)); hit=bvh.ray_cast(p+f*.3,-f)
        if not hit[0]: continue
        r=hit[0]; d=(side*(x*1.1+rd.uniform(-.15,.15))-up*(.75-.3*abs(x)+rd.uniform(-.1,.1))+f*.35).normalized(); l=ln*(.7+.5*rd.random())
        s=cu.splines.new('POLY'); s.points.add(3)
        for k in range(4):
            t=k/3; q=r-f*.001+d*l*t+f*(.004*math.sin(t*3.1))-up*.004*t*t+up*curl*abs(x)*t*t
            s.points[k].co=(*q,1); s.points[k].radius=1-.8*t
    cu.materials.append(P('mo',col,.6)); o=bpy.data.objects.new('mo',cu); bpy.context.collection.objects.link(o); o.parent=h['root']
def lathe(prof,m,parent,loc,n=48,tilt=0):
    V=[];F=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; V.append((r*math.cos(a)*.9,r*math.sin(a)*1.08,z))
    for j in range(len(prof)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('l'); me.from_pydata(V,[],F); me.materials.append(m); me.shade_smooth(); o=bpy.data.objects.new('l',me); bpy.context.collection.objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=(tilt,0,0); return o
def top(h): # sommet du crâne
    b=[o for o in h['objs'] if '_body' in o.name][0]; L,R=eyes3(h); m=(L+R)/2; vs=[v.co for v in b.data.vertices if v.co.z>m.z]; z=max(v.z for v in vs); ys=[v.y for v in vs]; return Vector((m.x,(min(ys)+max(ys))/2,z)),m
def mamie(name='Mamie',pose=None,look=0,nod=0,**k):
    h=H.human(name,age={'old':1},skin='old_caucasian_female',eyes='bluegreen',browtint=(.5,.48,.45),smile=.9,pose=merge(pose or arms(),{'head':[('x',nod),('y',look)]}),extra={'macrodetails/height/{g}-old-averagemuscle-averageweight-minheight':.25,'head/head-fat-incr':.4},
      parts=[('outfit_female_elegantsuit01',{},{}),('hair_toigo_curled_under_bob',dict(sat=.05,val=1.5),{}),('shoes_shoes03',{},{})],**k); glasses(h,P('gl',(.25,.05,.06),.25)); return h
def papi(name='Papi',pose=None,look=0,nod=0,**k):
    h=H.human(name,g='male',age={'old':1},skin='old_caucasian_male',eyes='lightblue',browtint=(.6,.58,.55),smile=.8,pose=merge(pose or arms(),{'head':[('x',nod),('y',look)]}),extra={'head/head-fat-incr':.3},
      parts=[('outfit_male_casualsuit01',{},{}),('hair_short02',dict(sat=.05,val=3),{}),('shoes_shoes06',dict(tint=(.2,.09,.04),mix='COLOR'),{})],**k); moustache(h,(.75,.73,.7)); return h
def directeur(name='Dir',pose=None,look=0,nod=0,**k):
    h=H.human(name,g='male',age={'young':.55,'old':.45},skin='middleage_caucasian_male',eyes='brown',smile=.5,pose=merge(pose or arms(),{'head':[('x',nod),('y',look)]}),extra={'head/head-fat-incr':.5},build='averagemuscle-maxweight',
      parts=[('outfit_toigo_male_double-breasted_suit',dict(tint=(.75,.02,.03),mix='COLOR',val=1.6),{}),('hair_short01',{},{}),('shoes_shoes03',{},{})],**k); moustache(h,(.02,.012,.01),.055,900,.026,.016)
    t,m=top(h); fel=P('hat',(.012,.011,.015),.35); z=t.z-.055; r=.1
    lathe([(0,.21),(.105,.21),(.112,.205),(.101,.1),(.1,.006),(.112,.0),(.158,.012),(.166,.022),(.16,.008),(.1,-.006),(.094,-.006)],fel,h['root'],(t.x,t.y,z),tilt=-.06)
    lathe([(.1025,.045),(.103,.044),(.1025,.008),(.1,.008)],P('rb',(.75,.5,.05),.35),h['root'],(t.x,t.y,z),tilt=-.06); return h

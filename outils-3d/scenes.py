from sets import *
S=lambda t,k=1,p=0: math.sin(2*math.pi*(t*k+p))
IRON=lambda:P('iron',(.35,.34,.33),.38,.95)
HOLD=[]
def wave_arm(t,a=22): 
    p=C.arms(); p['upperarm01.R']=[('z',-18)]; p['lowerarm01.R']=[('z',-62-a*S(t,2))]; return p
def idle(t,p=0,l=4): q=C.arms(l=(-36-1*S(t,1,p),l,0),r=(-36-1*S(t,1,p),l,0),le=12+2*S(t,1,p),re=12); q['spine03']=[('x',.6*S(t,1,p))]; return q
H_=1.12
def camw(width,dist,z,look=0,x=0,az=0):
    """cadre : `width` mètres sur 1200 unités à la distance `dist`; image 1200x1060 dont le bas (700) est centré sur l'axe"""
    return cam((x,-dist,z),(x,0,z+look),36*dist/width,sy=.15)
# 1 --------------------------------------------------------------- musée
def s1():
    world((.5,.62,.8),.22)
    def marb(T,b,tc):
        c=N(T,'TexChecker',{'Vector':tc.outputs['Object'],'Scale':1.0}); n=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':1.4,'Detail':10,'Distortion':2.2}); v=ramp(T,n.outputs[0],[(.42,(1,1,1)),(.5,(.5,.47,.44)),(.56,(1,1,1))]); k=ramp(T,c.outputs['Fac'],[(0,(.07,.045,.035)),(1,(.60,.52,.41))]); T.links.new(N(T,'Mix',{'Factor':.6,'A':k,'B':v},data_type='RGBA',blend_type='MULTIPLY').outputs['Result'],b.inputs['Base Color'])
    fl=mk('fl',[(-14,-14,0),(14,-14,0),(14,8,0),(-14,8,0)],[(0,1,2,3)],nodes('marb',marb,.13))
    def pl(T,b,tc): n=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':3,'Detail':8}); T.links.new(ramp(T,n.outputs[0],[(.3,(.07,.17,.155)),(.7,(.11,.235,.21))]),b.inputs['Base Color']); bump(T,b,n.outputs[0],.15,.02)
    wall=nodes('wall',pl,.85); st=P('stone',(.62,.55,.44),.7); wood=P('wood',(.12,.045,.018),.28)
    box((0,6.2,5),(28,.4,10.5),wall); box((-9.2,0,5),(.4,14,10.5),wall); box((9.2,0,5),(.4,14,10.5),wall); box((0,5.93,.55),(28,.2,1.1),wood,.02); box((0,5.88,1.13),(28,.3,.08),wood,.02); box((0,5.8,7.6),(28,.7,.35),st,.06); box((0,5.7,7.85),(28,.9,.15),st,.03)
    gl=P('win',(1,1,1),.5,**{'Emission Color':(1,.80,.52,1),'Emission Strength':1.35})
    for i in range(5):
        x=-6.4+i*3.2; A=[(-.95,1.75),(.95,1.75)]+[(.95*math.cos(a),5.3+.95*math.sin(a)) for a in np.linspace(0,math.pi,17)]; mk('w',[(x+a,5.95,b) for a,b in A],[tuple(range(len(A)))],gl)
        fr=[(x+a*1.1,5.9,b if b>2 else 1.7) for a,b in A]; poly(fr,.11,st,True); box((x,5.75,1.66),(2.5,.4,.14),st,.03)
        for u in (-.32,.32): tube([(x+u,5.92,1.75),(x+u,5.92,6.15)],.025,wood)
        for v in (2.6,3.5,4.4,5.3): tube([(x-.95,5.92,v),(x+.95,5.92,v)],.025,wood)
        if i<4:
            X=x+1.6; lathe([(.34,0),(.34,.25),(.28,.35),(.23,.45),(.2,3.5),(.19,6.6),(.26,6.75),(.34,7.0),(.36,7.4)],st,(X,5.5,0),40)
    for x in (-6.9,6.9): # vitrines
        box((x,4.4,.45),(2.2,.9,.9),wood,.03); box((x,4.4,1.6),(2.1,.8,1.4),P('glass',(.9,1,1),.02,**{'Transmission Weight':1,'IOR':1.1}));
        for k in range(4): lathe([(0,0),(.12,.0),(.16,.2),(.1,.4),(.05,.5),(.09,.6)],P('pot%d'%k,[(.5,.2,.08),(.3,.3,.2),(.6,.45,.25),(.2,.25,.3)][k],.6),(x-.75+k*.5,4.4,.92),24)
    # voûte vitrée
    for y in (-4,-.5,3): tube([(8.9*math.cos(a),y,8+3.2*math.sin(a)) for a in np.linspace(0,math.pi,15)],.16,st)
    mk('roof',[(8.8*math.cos(a),y,8+3.3*math.sin(a)) for y in (-9,7) for a in np.linspace(0,math.pi,15)],[(i,i+1,i+16,i+15) for i in range(14)],P('rf',(.5,.6,.65),.5,**{'Emission Color':(.55,.75,.9,1),'Emission Strength':.55}))
    box((0,.6,.2),(5.6,2.7,.4),wood,.05); box((0,.6,.42),(5.3,2.45,.06),P('w2',(.2,.085,.035),.3),.02); br=P('brass',(.85,.55,.16),.2,1); box((.55,-.78,.2),(.72,.03,.2),br,.01)
    ro=P('rope',(.5,.01,.02),.7); xs=[-3.1,-1.15,.8,2.75]
    for x in xs: lathe([(0,0),(.17,0),(.17,.02),(.05,.05),(.025,.1),(.022,.9),(.04,.92),(.05,.96),(.035,1.0),(0,1.01)],br,(x,-1.45,0),32)
    for a,b in zip(xs,xs[1:]): tube([(a+(b-a)*t,-1.45,.9-.26*4*t*(1-t)) for t in np.linspace(0,1,9)],.026,ro)
    light('AREA',(-4.5,-5.5,6.5),(0,0,1.6),620,2.2,(1,.88,.7)); light('AREA',(5,-6,4),(0,0,1.5),160,3,(.7,.85,1)); light('SPOT',(-2,-1,9),(0,.6,1.5),900,.4,(1,.9,.72),spot_size=.7,spot_blend=.6)
    camw(7.2,11,1.62,-.09)
    E.elephant('mus',loc=(-.55,.75,.45),face=-14,pose={'ear':6})
def a1(t):
    C.mamie(loc=(-1.7,-2.3,0),face=38,pose=idle(t),look=6,nod=-9,scale=1.1); C.effy(loc=(-.45,-2.5,0),face=30,pose=wave_arm(t),nod=-14+2*S(t),scale=1.25); C.papi(loc=(1.55,-2.2,0),face=-42,pose=idle(t,.3),nod=-10,scale=1.08)
# 2 --------------------------------------------------------------- l'œil
def s2():
    world((.35,.42,.6),.25); light('AREA',(-2.5,-3,2.4),(0,0,1),130,.8,(1,.85,.65)); light('AREA',(2.5,-1.5,3),(.3,.5,1),70,1.2,(.55,.7,1)); light('AREA',(-1.2,2,2),(-.4,0,1),60,.6,(1,.75,.5))
    m=P('oeil',(.05,.02,.01),.03,**{'Coat Weight':1}); T=m.node_tree; b=T.nodes['Principled BSDF']; i=N(T,'TexImage'); i.image=bpy.data.images.load('./eye.png'); tc=N(T,'TexCoord'); mp=N(T,'Mapping',{0:tc.outputs['Window']}); T.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=0
    m['img']=1
    e=E.elephant('gros',loc=(-1.25,.95,-1.42),face=-30,tusk=1,pose={'ear':8}); bpy.context.view_layer.update()
    o=[o for o in e['objs'] if o.name.startswith('groseye')]; o=min(o,key=lambda q:(q.matrix_world@q.data.vertices[0].co).y); W=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); c=W.mean(0); print('OEIL',c)
    # œil de verre agrandi, reflet de savane
    r=.088; u,v=np.meshgrid(np.linspace(0,2*np.pi,49)[:-1],np.linspace(0,np.pi,25)); Q=np.stack([np.cos(u)*np.sin(v),np.sin(u)*np.sin(v),np.cos(v)],-1).reshape(-1,3)*r; F=[(j*48+i,(j+1)*48+i,(j+1)*48+(i+1)%48,j*48+(i+1)%48) for j in range(24) for i in range(48)]
    c=c+np.array([-.0,-.012,0]); g=mk('oeilg',Q,F,m,True,tuple(c)); T.nodes.remove(mp); gg=N(T,'Mapping',{0:tc.outputs['Object'],'Location':(.5,.5,0),'Rotation':(math.radians(90),0,0),'Scale':(1/(2*r*.86),1/(2*r*.86),1/(2*r*.86))},vector_type='POINT'); T.links.new(gg.outputs[0],i.inputs[0]); i.extension='EXTEND'; b.inputs['Emission Strength'].default_value=1.5
    sk=E.skin('sko',True)
    for k,(rr,th,dz) in enumerate([(1.02,.022,0),(1.22,.018,.0),(1.42,.014,.0)]):
        ts=np.linspace(0,2*math.pi,25)[:-1]; pts=[(c[0]+r*rr*1.12*math.cos(a),c[1]-.035+.03*k,c[2]+r*rr*(.93 if math.sin(a)<0 else .9)*math.sin(a)) for a in ts]; tube(pts,th,sk,closed=True)
    la=P('cil',(.02,.015,.012),.6)
    for k in range(26): a=math.radians(35+110*k/25); q=np.array([c[0]+r*1.13*math.cos(a),c[1]-.05,c[2]+r*.95*math.sin(a)]); d=np.array([math.cos(a)*.6,-.6,math.sin(a)*.55]); tube([(*q,1),(*(q+d*.035-np.array([0,0,.006])),.7),(*(q+d*.07+np.array([0,0,.004])),.1)],.0028,la,res=2)
    bk=box((0,4.5,1.5),(14,.2,9),P('fond',(.05,.035,.09),.9)); global EYE; EYE=c
    cam((c[0]-.24,-2.9,c[2]-.10),(c[0]-.24,0,c[2]-.10),36*2.6/1.5,sy=.15)
def a2(t):
    p=idle(t); p['upperarm01.L']=[('z',-20),('x',-38)]; p['lowerarm01.L']=[('x',-45-3*S(t)),('y',10)]
    C.effy(loc=(EYE[0]-.52,-.62,EYE[2]-1.09),face=62,pose=p,look=6,nod=-14+1.5*S(t),smile=1)
# 3/4 ------------------------------------------------------------- cirque
def circus(night):
    tent(.6,13,1.0,.10 if night else 0); 
    if night: ground('g',[(.3,(.02,.035,.012)),(.7,(.06,.08,.03))],1.2,90,amp=.8,flat=22); HOLD.append(grass(90000,(-8,8),(-5,14),.13,(.02,.05,.012),(.07,.11,.03)))
    else: ground('g',[(.3,(.20,.15,.08)),(.7,(.36,.27,.15))],1.2,90,amp=.8,flat=22); HOLD.append(grass(70000,(-8,8),(-5,14),.11,(.10,.14,.03),(.30,.28,.09)))
    r=random.Random(4)
    for i in range(16):
        x=-26+i*3.5+r.uniform(-1,1); y=30+r.uniform(-3,5); h=r.uniform(5,8); tube([(x,y,0),(x,y,h*.6)],.18,bark()); leaves([((x,y,h*.7),(1.8,1.8,h*.38))],9000,.1,(.02,.04,.012),(.07,.10,.03),i)
    # roulottes
    for x,c in ((-8.5,(.12,.28,.3)),(10.5,(.45,.05,.04))):
        q=P('car%.0f'%x,c,.45); box((x,14,1.5),(3.6,1.8,1.8),q,.06); box((x,14,2.5),(3.9,2.1,.18),P('to',(.6,.5,.35),.6),.08); box((x-.4,13.08,1.7),(.8,.05,.7),P('vit',(1,.8,.4),.2,**{'Emission Color':(1,.6,.2,1),'Emission Strength':4 if night else .1}))
        for k in (-1.1,1.1): tube([(x+k+.45*math.cos(a),13,.45+.45*math.sin(a)) for a in np.linspace(0,6.28,13)[:-1]],.05,P('rou',(.5,.3,.06),.5),closed=True)
    c=[(1,.62,.2),(1,.25,.1),(.3,.9,.6)]; e=5 if night else 1
    bulbs((-9,7,5.2),(0,7.2,5.6),12,.9,c,e); bulbs((0,7.2,5.6),(9,7,5.2),12,.9,c,e); 
    for x in (-9,0.0,9): tube([(x,7.2,0),(x,7.2,5.7)],.05,P('mat',(.25,.16,.09),.7))
def s3():
    circus(True); T=bpy.context.scene.world.node_tree; tc=N(T,'TexCoord'); v=N(T,'TexVoronoi',{'Vector':tc.outputs['Generated'],'Scale':95}); st=ramp(T,v.outputs['Distance'],[(0,(1,1,1)),(.045,(0,0,0))]); g=N(T,'SeparateXYZ',{0:tc.outputs['Generated']}); gr=ramp(T,g.outputs[2],[(0,(.045,.07,.17)),(.45,(.008,.014,.05))]); a=N(T,'Mix',{'Factor':1,'A':gr,'B':st},data_type='RGBA',blend_type='ADD'); T.links.new(a.outputs['Result'],T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=1.0
    light('SUN',(6,-4,8),(0,0,0),1.7,.02,(.55,.7,1)); light('AREA',(-4.5,-5,3.2),(0,0,1),330,1,(1,.66,.36)); light('AREA',(3,5.5,5),(1,0,1),420,3,(1,.6,.28)); light('POINT',(0,6,4.5),(0,0,0),260,.5,(1,.6,.25))
    mo=mk('moon',*[(lambda n:([(0,0,0)]+[(math.cos(2*math.pi*i/n),0,math.sin(2*math.pi*i/n)) for i in range(n)],[(0,1+i,1+(i+1)%n) for i in range(n)]))(48)][0],P('lune',(1,1,1),1,**{'Emission Color':(1,.93,.75,1),'Emission Strength':3}),loc=(14.5,58,19.5)); mo.scale=(1.7,)*3
    i=IRON(); tube([(1.35,-.95,-.1),(1.35,-.95,.42)],.05,i); lathe([(0,.40),(.09,.40),(.09,.45),(0,.45)],i,(1.35,-.95,0),20)
    for f in FEET3: chain([(1.35,-.95,.33),((1.35+f[0])/2,(-.95+f[1])/2-.15,.05),(f[0],f[1],f[3])],i); cuff(f[0],f[1],i,f[2],f[3])
    camw(8.0,12,1.55,-.1,.1)
FEET3=[(.95,.25,.235,.33),(2.55,.9,.19,.27),(1.75,-1.45,.115,.17)]
def a3(t):
    d=dict(head=(-14+1.5*S(t),2*S(t)),ear=5+6*S(t),tail=9*S(t,2),trunk=[-4,-3+2*S(t),2,3*S(t),4,10,12],trunkside=[2*S(t,1,.2)]*7)
    foot('a3a',.95,(.95,.25),-22,d); foot('a3b',.76,(2.55,.9),-28,{**d,'ear':4+6*S(t,1,.4),'tail':9*S(t,2,.3)},tusk=0,mat='sk2',matk=dict(base=(.27,.225,.205),dust=(.40,.30,.23))); foot('a3c',.46,(1.75,-1.45),-34,{**d,'ear':8+8*S(t,2,.2)},tusk=0,headscale=1.2)
    C.papi(loc=(-2.05,-1.5,0),face=40,pose=idle(t),nod=2,scale=1.08); C.mamie(loc=(-1.42,-1.8,0),face=36,pose=idle(t,.4),nod=2,scale=1.1); p=idle(t,.2); p['upperarm01.L']=[('z',-25),('x',-45)]; p['lowerarm01.L']=[('x',-20-4*S(t))]; C.effy(loc=(-.72,-2.2,0),face=40,pose=p,look=8,smile=-.4,scale=1.25)
def foot(n,s,f,face,pose,**k):
    """place l'éléphant pour que sa patte avant droite soit en f"""
    a=math.radians(face); x,y=.74*s,-.43*s; return E.elephant(n,scale=s,face=face,pose=pose,loc=(f[0]-(x*math.cos(a)-y*math.sin(a)),f[1]-(x*math.sin(a)+y*math.cos(a)),0),**k)
FEET4=[(-.75,.2),(1.75,1.3),(-.45,-1.75)]
def s4():
    circus(False); skyg([(0,(.95,.62,.38)),(.10,(.62,.62,.62)),(.35,(.18,.36,.62)),(1,(.06,.17,.42))],(-6,20,5),[(6,(1,.55,.25),.5)],.8,.6,(1,.82,.68)); light('SUN',(-7,-8,7),(0,0,0),3.6,.02,(1,.80,.56)); camw(8.0,12,1.55,-.1,.1)
def a4(t):
    j=lambda p:dict(head=(3+3*S(t,1,p),3*S(t,1,p)),ear=14+13*S(t,1,p),tail=14*S(t,2,p),trunk=[6,6+4*S(t,1,p),6,8,10+6*S(t,1,p),16,20])
    foot('a4a',.95,FEET4[0],-24,j(0)); foot('a4b',.78,FEET4[1],-26,j(.35),tusk=0,mat='sk2',matk=dict(base=(.27,.225,.205),dust=(.40,.30,.23))); foot('a4c',.46,FEET4[2],-30,{**j(.6),'trunk':[25,28,25,20+8*S(t),10,-10,-20]},tusk=0,headscale=1.2)
    p=idle(t); p['upperarm01.L']=[('z',4)]; p['lowerarm01.L']=[('z',58+3*S(t))]; h=C.effy(loc=(1.12,-2.75,0),face=-10,pose=p,scale=1.25); w=Vector(h['at'](h['J']['wrist.L____tail'],'wrist.L')) 
    g=P('cle',(.95,.62,.12),.18,1); k=w+Vector((.03,-.045,.05)); tube([k+Vector((.045*math.cos(a),0,.09+.045*math.sin(a))) for a in np.linspace(0,6.28,13)[:-1]],.009,g,h['root'],True); tube([k+Vector((0,0,.045)),k+Vector((0,0,-.1))],.009,g,h['root'])
    for z in (-.09,-.06): tube([k+Vector((0,0,z)),k+Vector((.04,0,z))],.008,g,h['root'])
    C.directeur(loc=(1.98,-2.3,0),face=-22,pose=idle(t,.3),look=-12,nod=8,scale=1.05)
from mathutils import Vector
# 5 --------------------------------------------------------------- mer
def sea(t):
    r=np.random.default_rng(5); n=330; gx=np.linspace(-1,1,n); gx=np.sign(gx)*np.abs(gx)**1.5*70; gy=np.linspace(0,1,n)**2.2*260-15; X,Y=np.meshgrid(gx,gy,indexing='ij'); Z=np.zeros_like(X); DX=np.zeros_like(X); DY=np.zeros_like(X)
    for i in range(46):
        L=11*.905**i+.35; k=2*math.pi/L; a=math.radians(200+r.normal(0,32)); w=min(3,max(1,round(math.sqrt(9.8*k)*5/2/math.pi))); A=.0135*L**.95; ph=k*(X*math.cos(a)+Y*math.sin(a))-2*math.pi*w*t+r.uniform(0,6.28); fade=np.clip(1-(np.abs(Y)/(L*28)),0,1); Z+=A*np.sin(ph)*fade; DX+=A*.8*math.cos(a)*np.cos(ph)*fade; DY+=A*.8*math.sin(a)*np.cos(ph)*fade
    V=np.stack([X+DX,Y+DY,Z],-1).reshape(-1,3); I=np.arange(n*n).reshape(n,n); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    m=bpy.data.materials.get('eau')
    if not m:
        def f(T,b,tc):
            g=N(T,'NewGeometry'); s=N(T,'SeparateXYZ',{0:g.outputs['Position']}); q=N(T,'TexNoise',{'Vector':g.outputs['Position'],'Scale':3.5,'Detail':8,'Roughness':.7}); h=N(T,'Math',{0:s.outputs[2],1:N(T,'Math',{0:q.outputs[0],1:.55},operation='MULTIPLY').outputs[0]},operation='ADD'); T.links.new(ramp(T,h.outputs[0],[(.25,(.004,.045,.06)),(.62,(.02,.14,.15)),(.74,(.65,.72,.7))]),b.inputs['Base Color']); bump(T,b,q.outputs[0],.25,.06)
        m=nodes('eau',f,.08)
    return mk('mer',V,F,m,True)
def s5():
    skyg([(0,(1,.42,.16)),(.07,(.90,.42,.26)),(.22,(.46,.36,.44)),(.5,(.12,.20,.40)),(1,(.04,.09,.25))],(7,30,2.6),[(1400,(1,.75,.4),14),(60,(1,.5,.18),1.0),(8,(1,.4,.15),.35)],.85,.75,(1,.50,.33)); light('SUN',(9,30,6),(0,0,0),2.6,.02,(1,.55,.28)); light('AREA',(-7,-12,7),(0,0,2),1500,5,(1,.78,.6)); camw(14.6,17,2.9,.0)
    r=np.random.default_rng(8); B=[((x:=r.uniform(-50,50)),r.uniform(90,130),r.uniform(18,46),r.uniform(5,12)) for _ in range(9)]
def ship(t):
    root=bpy.data.objects.new('nav',None); col().objects.link(root); before=set(bpy.data.objects)
    def hull(T,b,tc): s=N(T,'SeparateXYZ',{0:tc.outputs['Object']}); n=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':1.5,'Detail':10}); c=ramp(T,N(T,'MapRange',{0:s.outputs[2],1:-1,2:2.2}).outputs[0],[(0,(.10,.012,.01)),(.43,(.10,.012,.01)),(.44,(.75,.7,.6)),(.475,(.42,.02,.02))]); T.links.new(N(T,'Mix',{'Factor':.45,'A':c,'B':ramp(T,n.outputs[0],[(.35,(.45,.3,.22)),(.5,(1,1,1))])},data_type='RGBA',blend_type='MULTIPLY').outputs['Result'],b.inputs['Base Color'])
    hm=bpy.data.materials.get('coque') or nodes('coque',hull,.42); L=5.5; n=60; prof=[(-1.2,.55),(-.6,.8),(0,.92),(.8,.98),(1.55,1.04)]; V=[];F=[]
    for i in range(n+1):
        u=i/n*2-1; w=1.75*(1-abs(u)**(3.2 if u<0 else 2.6))**.75+.01; sh=.42*max(0,u)**2+.22*max(0,-u)**2
        for sd in (-1,1):
            for z,k in prof: V.append((u*L*(.90+.10*(z+1.2)/2.75)+(.25*(z) if u>.8 else 0)*max(0,u-.8)*5,sd*w*k,z+sh*(z>0)*z/1.55))
    m5=len(prof)
    for i in range(n):
        for s in (0,1):
            for j in range(m5-1): a=(i*2+s)*m5+j; b_=((i+1)*2+s)*m5+j; F.append((a,b_,b_+1,a+1) if s==0 else (a+1,b_+1,b_,a))
        F.append(((i*2)*m5+m5-2,((i+1)*2)*m5+m5-2,((i+1)*2+1)*m5+m5-2,(i*2+1)*m5+m5-2))
    mk('coque',V,F,hm,True)
    wh=P('blanc',(.8,.76,.68),.4); bk=P('noir',(.02,.02,.025),.4); br=bpy.data.materials.get('laiton') or P('laiton',(.8,.5,.15),.25,1); dk=P('teck',(.36,.2,.1),.6)
    for sd in (-1,1): tube([(V[(i*2+(sd>0))*m5+m5-1]) for i in range(0,n+1,4)],.05,wh)
    box((-3.0,0,1.65),(2.5,1.9,1.5),wh,.06); box((-3.0,0,2.45),(2.9,2.3,.1),dk,.03); lathe([(.42,2.45),(.42,3.6),(.44,3.6),(.44,3.95),(.36,3.95),(.36,3.5)],bk,(-3.25,.35,0),40); lathe([(.45,3.0),(.45,3.35)],br,(-3.25,.35,0),40)
    gl=P('hub',(.05,.12,.15),.05)
    for x in (-3.8,-3.0,-2.2): o=lathe([(0,0),(.17,0),(.17,.03),(.23,.03),(.23,0)],br,(0,0,0),32); o.rotation_euler=(math.pi/2,0,0); o.location=(x,-.96,1.75); o=lathe([(0,.0),(.17,.0)],gl); o.rotation_euler=(math.pi/2,0,0); o.location=(x,-1.0,1.75)
    for x in (-4.3,-3.65,-3.0,-2.35,-1.7): tube([(x,-1.05,2.5),(x,-1.05,3.2)],.02,wh)
    for z in (2.85,3.2): tube([(-4.3,-1.05,z),(-1.7,-1.05,z)],.018,wh)
    tube([(4.0,0,1.3),(4.0,0,5.6)],.06,dk); tube([(4,0,5.3),(-3.2,.3,4.1)],.012,bk); tube([(4,0,5.3),(5.4,0,1.95)],.012,bk)
    # personnages à bord
    j=lambda p:dict(ear=16+12*S(t,1,p),tail=10*S(t,2,p),head=(8,3*S(t,1,p)),trunk=[35,42,38+4*S(t,1,p),32,20+6*S(t,1,p),-25,-35])
    E.elephant('n1',scale=.74,loc=(-.35,.1,1.12),face=-14,pose=j(0)); E.elephant('n2',scale=.58,loc=(2.1,.25,1.12),face=-16,pose=j(.4),tusk=0,mat='sk2',matk=dict(base=(.27,.225,.205),dust=(.40,.30,.23))); E.elephant('n3',scale=.36,loc=(1.05,-.85,1.35),face=-20,pose=dict(ear=10+8*S(t),trunk=[5,5,8,10,14,16,18],head=(-4,0)),tusk=0,headscale=1.2)
    C.papi(loc=(-3.75,-.55,2.5),face=15,pose=idle(t),scale=1.1); C.mamie(loc=(-2.35,-.6,2.5),face=-8,pose=idle(t,.4),scale=1.12); C.effy(loc=(3.25,-.5,1.5),face=-6,pose=wave_arm(t),scale=1.3)
    for o in set(bpy.data.objects)-before:
        if o.parent is None and o is not root: o.parent=root
    root.rotation_euler=(math.radians(1.2*S(t,1,.2)),math.radians(-1.8*S(t)),math.radians(-7)); root.location=(0,1.2,.05+.12*S(t,1,.25))
def a5(t): sea(t); ship(t)
# 6 --------------------------------------------------------------- savane
def s6():
    skyg([(0,(1,.50,.16)),(.08,(.95,.50,.22)),(.25,(.70,.46,.36)),(.55,(.22,.30,.46)),(1,(.08,.16,.36))],(2.4,30,5.2),[(700,(1,.82,.45),14),(40,(1,.6,.22),1.0),(6,(1,.45,.15),.3)],.85,.5,(1,.62,.42)); light('SUN',(3,16,6),(0,0,0),5.0,.02,(1,.62,.32)); light('AREA',(-6,-12,7),(0,0,1.5),1500,6,(1,.80,.60)); 
    g=ground('g',[(.3,(.26,.15,.06)),(.7,(.46,.30,.12))],.8,200,amp=2.2,flat=34)
    pond=lambda x,y:((x-1.15)/2.35)**2+((y+1.35)/.95)**2<1
    HOLD.append(grass(110000,(-9,9),(-6,22),.42,(.38,.24,.06),(.72,.52,.18),avoid=lambda x,y:(((x-.6)/4.2)**2+((y+.9)/2.6)**2<1)&(y>-4.2),lean=.5)); HOLD.append(grass(16000,(-4,5),(-5.8,2),.10,(.30,.26,.08),(.55,.42,.16),3,avoid=pond)); grass(90000,(-40,40),(14,70),.6,(.42,.27,.08),(.70,.50,.18),2,w=.012)
    n=60; mk('mare',[(1.15,-1.35,.03)]+[(1.15+2.35*(1+.10*math.sin(3*a+1)+.07*math.sin(5*a)+.03*math.sin(11*a))*math.cos(a),-1.35+.95*(1+.13*math.sin(3*a+2)+.06*math.sin(7*a))*math.sin(a),.03) for a in np.linspace(0,2*math.pi,n,endpoint=False)],[(0,1+i,1+(i+1)%n) for i in range(n)],nodes('ma',lambda T,b,tc:(bump(T,b,N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':5,'Detail':3}).outputs[0],.12,.03),setattr(b.inputs['Base Color'],'default_value',(.05,.075,.06,1)))[0],.04))
    acacia(-6.8,16,1.35,1); acacia(8.2,20,1.8,2); acacia(-14,42,2,3); acacia(17,50,2.2,4); acacia(2,60,2,5)
    # montagnes lointaines
    x=np.linspace(-160,160,160); h=9+7*np.exp(-((x-40)/38)**2)*2+2.5*np.sin(x*.07)+1.2*np.sin(x*.21); V=np.concatenate([np.stack([x,np.full(160,190.),np.full(160,-3.)],1),np.stack([x,np.full(160,200.),h],1)]); mk('mont',V,[(i,i+1,161+i,160+i) for i in range(159)],P('mt',(.36,.27,.30),1),True)
    for k,(x,y,s) in enumerate([(-5.4,15,.85),(-2.8,17,.95),(.6,18,.9),(3.6,16.5,.8),(-1.0,14.2,.42)]): E.elephant(f'h{k}',scale=s,loc=(x,y,0),face=-8,pose=dict(legs={'FL':(14,-10),'FR':(-12,0),'HL':(-12,0),'HR':(14,-8)},ear=12),mat='sk3',matk=dict(base=(.30,.21,.155),dust=(.46,.32,.21)),tusk=1 if s>.5 else 0)
    camw(8.4,12,1.6,-.1,.3)
def a6(t):
    j=lambda p:dict(ear=18+14*S(t,1,p),tail=14*S(t,2,p),head=(10,3*S(t,1,p)),trunk=[35,42,38+5*S(t,1,p),32,20+8*S(t,1,p),-25,-35])
    E.elephant('v1',scale=.95,loc=(-1.75,.55,0),face=-20,pose=j(0)); E.elephant('v2',scale=.78,loc=(3.5,.55,0),face=202,pose=j(.4),tusk=0,mat='sk2',matk=dict(base=(.27,.225,.205),dust=(.40,.30,.23)))
    E.elephant('v3',scale=.47,loc=(.75,-1.45,-.05+.05*abs(S(t))),face=-24,pose={**j(.2),'legs':{'FL':(20*S(t),-14),'FR':(-16*S(t),-6),'HL':(-10*S(t),0),'HR':(10*S(t),-6)}},tusk=0,headscale=1.2)
    C.effy(loc=(-.85,-2.75,0),face=22,pose=wave_arm(t),nod=-6,scale=1.25)
    C.mamie(loc=(-1.5,-2.2,0),face=36,pose=idle(t),nod=-6,scale=1.1); C.papi(loc=(-2.05,-1.75,0),face=42,pose=idle(t,.4),nod=-6,scale=1.08)

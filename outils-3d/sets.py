import bpy,math,numpy as np,random
from base import *; import cast as C, eleph as E
from cast import P,tube
def col(): return bpy.context.collection
def mk(name,V,F,m,smooth=False,loc=(0,0,0),attr=None):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],F if isinstance(F,list) else F.tolist()); me.materials.append(m)
    if smooth: me.shade_smooth()
    if attr is not None: a=me.attributes.new('c','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(attr,'f4'))
    o=bpy.data.objects.new(name,me); col().objects.link(o); o.location=loc; return o
def box(c,s,m,bev=0,rz=0):
    x,y,z=[v/2 for v in s]; V=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)]; o=mk('b',V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,loc=c); o.rotation_euler=(0,0,rz)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def lathe(prof,m,loc=(0,0,0),n=48,smooth=True):
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in prof for i in range(n)]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; return mk('la',V,F,m,smooth,loc)
def nodes(name,fn,rough=.8,**k):
    m=P(name,(.5,.5,.5),rough,**k); T=m.node_tree; b=T.nodes['Principled BSDF']; tc=T.nodes.new('ShaderNodeTexCoord'); fn(T,b,tc); return m
def N(T,t,inp={},**props):
    n=T.nodes.new('ShaderNode'+t)
    for k,v in props.items(): setattr(n,k,v)
    for k,v in inp.items():
        if hasattr(v,'links'): T.links.new(v,n.inputs[k])
        else: n.inputs[k].default_value=v
    return n
def ramp(T,f,stops):
    r=N(T,'ValToRGB',{0:f}); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
    return r.outputs[0]
def bump(T,b,f,s=.3,d=.02): T.links.new(N(T,'Bump',{'Height':f,'Strength':s,'Distance':d}).outputs[0],b.inputs['Normal'])
def ground(name,stops,scale=1.5,size=80,rough=.95,amp=0,b=.5,y0=0,flat=9):
    def f(T,bs,tc):
        n=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':scale,'Detail':9,'Roughness':.62}); T.links.new(ramp(T,n.outputs[0],stops),bs.inputs['Base Color']); n2=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':scale*14,'Detail':8,'Roughness':.7}); bump(T,bs,n2.outputs[0],b,.05)
    m=nodes(name,f,rough); n=140; g=np.linspace(-size,size,n); g=np.sign(g)*np.abs(g/size)**1.7*size; X,Y=np.meshgrid(g,g,indexing='ij'); R=np.sqrt(X**2+Y**2); Z=amp*np.clip((R-flat)/25,0,1)*(np.sin(X*.09+1)+np.sin(Y*.07+X*.04)+1.2)
    V=np.stack([X,Y,Z],-1).reshape(-1,3); I=np.arange(n*n).reshape(n,n); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); return mk(name,V,F,m,True)
def grass(n,x,y,h,c1,c2,seed=1,avoid=None,lean=.35,w=.006,zf=None):
    r=np.random.default_rng(seed); px=r.uniform(*x,n); py=y[0]+(y[1]-y[0])*r.random(n)**1.5
    clump=np.sin(px*2.1+1.3*np.sin(py*1.7))+np.sin(py*2.7+px); k=clump>-1.0+.0; px,py,clump=px[k],py[k],clump[k]
    if avoid: k=~avoid(px,py); px,py,clump=px[k],py[k],clump[k]
    n=len(px); H=h*r.uniform(.45,1.15,n)*(1+.22*clump); a=r.uniform(0,2*np.pi,n); l=lean*H*r.uniform(.2,1.3,n); dx,dy=np.cos(a),np.sin(a); s=a+np.pi/2; wx,wy=np.cos(s)*w,np.sin(s)*w
    d=np.maximum(1,(py-y[0])/6); wx,wy=wx*d,wy*d; z0=np.zeros(n)
    V=np.stack([np.stack([px-wx,py-wy,z0],1),np.stack([px+wx,py+wy,z0],1),np.stack([px+dx*l*.35+wx*.7,py+dy*l*.35+wy*.7,H*.6],1),np.stack([px+dx*l*.35-wx*.7,py+dy*l*.35-wy*.7,H*.6],1),np.stack([px+dx*l,py+dy*l,H*.97],1)],1).reshape(-1,3)
    i=np.arange(n)*5; F=[*np.stack([i,i+1,i+2,i+3],1).tolist(),*np.stack([i+3,i+2,i+4],1).tolist()]; at=np.repeat(r.random(n),5)
    def f(T,b,tc): A=N(T,'Attribute',attribute_name='c'); T.links.new(ramp(T,A.outputs['Fac'],[(0,c1),(1,c2)]),b.inputs['Base Color']); b.inputs['Transmission Weight'].default_value=0
    return mk('grass',V,F,nodes('gr',f,.6),attr=at)
def leaves(blobs,n,size,c1,c2,seed=0):
    r=np.random.default_rng(seed); Vs=[];
    per=n//len(blobs)
    for c,rad in blobs:
        d=r.normal(size=(per,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d*=r.random((per,1))**.35; Vs.append(np.array(c)+d*np.array(rad))
    p=np.concatenate(Vs); n=len(p); a=r.normal(size=(n,3)); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(a,r.normal(size=(n,3))); b/=np.linalg.norm(b,axis=1,keepdims=True); s=size*r.uniform(.6,1.3,(n,1))
    V=np.stack([p-a*s,p-b*s*.4,p+a*s,p+b*s*.4],1).reshape(-1,3); F=np.arange(4*n).reshape(-1,4)
    def f(T,bs,tc): A=N(T,'Attribute',attribute_name='c'); T.links.new(ramp(T,A.outputs['Fac'],[(0,c1),(1,c2)]),bs.inputs['Base Color'])
    return mk('lv',V,F,nodes('lf',f,.6),attr=np.repeat(r.random(n),4))
def bark():
    def f(T,b,tc): n=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':6,'Detail':8,'Distortion':1.5}); T.links.new(ramp(T,n.outputs[0],[(.3,(.06,.04,.025)),(.7,(.22,.15,.1))]),b.inputs['Base Color']); bump(T,b,n.outputs[0],.8,.06)
    return nodes('bark',f,.9)
def acacia(x,y,s=1,seed=0,c=((.05,.075,.02),(.16,.19,.05))):
    r=random.Random(seed); m=bark(); top=3.6*s; tr=(x+.25*s,y,1.9*s); tube([(x,y,-.2,1.25),(x-.1*s,y,.8*s,1),(*tr,.8)],.2*s,m); B=[]
    for i in range(9):
        a=2*math.pi*i/9+r.uniform(-.3,.3); d=r.uniform(1.1,2.9)*s; e=(tr[0]+d*math.cos(a),y+d*math.sin(a),top+r.uniform(-.15,.35)*s); tube([(*tr,1),(tr[0]+.35*d*math.cos(a),y+.35*d*math.sin(a),2.8*s,.6),(*e,.2)],.1*s,m); B.append(((e[0],e[1],e[2]+.15*s),(1.25*s,1.25*s,.28*s)))
    B.append(((tr[0],y,top+.45*s),(1.8*s,1.8*s,.35*s))); leaves(B,26000,.06*s,*c,seed)
def poly(pts,r,m,closed=False):
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for a,b in zip(s.points,pts): a.co=(*b,1)
    s.use_cyclic_u=closed; c.materials.append(m); o=bpy.data.objects.new('p',c); col().objects.link(o); return o
def skyg(stops,sun,glow,strength=1,clouds=.0,cc=(1,.8,.65)):
    from mathutils import Vector
    T=bpy.context.scene.world.node_tree; tc=N(T,'TexCoord'); g=tc.outputs['Generated']; z=N(T,'SeparateXYZ',{0:g}).outputs[2]; c=ramp(T,z,stops)
    d=N(T,'VectorMath',{0:g,1:tuple(Vector(sun).normalized())},operation='DOT_PRODUCT').outputs['Value']
    for p,cl,k in glow:
        q=N(T,'Math',{0:N(T,'Math',{0:d,1:0},operation='MAXIMUM').outputs[0],1:p},operation='POWER').outputs[0]; e=N(T,'Mix',{'Factor':1,'A':c,'B':N(T,'Mix',{'Factor':q,'A':(0,0,0,1),'B':tuple(x*k for x in cl)+(1,)},data_type='RGBA').outputs['Result']},data_type='RGBA',blend_type='ADD'); c=e.outputs['Result']
    if clouds:
        mp=N(T,'Mapping',{0:g,'Scale':(1.6,1.6,7)}); n=N(T,'TexNoise',{'Vector':mp.outputs[0],'Scale':1.5,'Detail':9,'Roughness':.6,'Distortion':.3}); f=ramp(T,n.outputs[0],[(.5,(0,0,0)),(.72,(clouds,)*3)]); f=N(T,'Mix',{'Factor':1,'A':f,'B':ramp(T,z,[(.02,(0,0,0)),(.12,(1,1,1))])},data_type='RGBA',blend_type='MULTIPLY').outputs['Result']; c=N(T,'Mix',{'Factor':f,'A':c,'B':(*cc,1)},data_type='RGBA').outputs['Result']
    T.links.new(c,T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=strength
def sky(elev,rot,strength=.25,air=1,dust=1,sun=False):
    T=bpy.context.scene.world.node_tree; t=T.nodes.new('ShaderNodeTexSky'); t.sky_type='MULTIPLE_SCATTERING'; t.sun_elevation=math.radians(elev); t.sun_rotation=math.radians(rot); t.sun_disc=sun; t.air_density=air; t.aerosol_density=dust; T.links.new(t.outputs[0],T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=strength; return t
def tent(x,y,s=1,glow=0):
    def f(T,b,tc):
        g=N(T,'SeparateXYZ',{0:tc.outputs['Object']}); a=N(T,'Math',{0:g.outputs[1],1:g.outputs[0]},operation='ARCTAN2'); q=N(T,'Math',{0:a.outputs[0],1:12/math.pi/2*2},operation='MULTIPLY'); fr=N(T,'Math',{0:q.outputs[0],1:1},operation='FLOORED_MODULO'); st=N(T,'Math',{0:fr.outputs[0],1:.5},operation='GREATER_THAN')
        n=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':1.2,'Detail':8}); w=N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':90}); c=ramp(T,st.outputs[0],[(0,(.55,.02,.025)),(1,(.82,.74,.58))]); d=N(T,'Mix',{'Factor':.35,'A':c,'B':ramp(T,n.outputs[0],[(.3,(.45,.4,.35)),(.65,(1,1,1))])},data_type='RGBA',blend_type='MULTIPLY')
        T.links.new(d.outputs['Result'],b.inputs['Base Color']); bump(T,b,w.outputs[0],.15,.004)
        if glow: T.links.new(c,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=glow
    m=nodes('tent',f,.75); n=240; V=[];F=[]
    prof=[(5.6,0),(5.7,1.3),(5.75,2.7)]+[(5.95*(1-t)**1.0+.12*t-1.0*math.sin(math.pi*t)*.9,2.75+4.6*t**1.12) for t in np.linspace(0,1,14)]
    for j,(r,z) in enumerate(prof):
        for i in range(n):
            a=2*math.pi*i/n; k=(.05*math.sin(a*24) if j<3 else .10*abs(math.sin(a*12))*(1-(j-3)/13)) ; V.append(((r+k*(j<3))*math.cos(a),(r+k*(j<3))*math.sin(a),z-(k if j>=3 else 0)))
    for j in range(len(prof)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    o=mk('tent',V,F,m,True,(x,y,0)); o.scale=(s,)*3
    # lambrequin festonné
    V=[];F=[]
    for i in range(n):
        a=2*math.pi*i/n; d=.28+.3*abs(math.sin(a*12)); V+=[(6.0*math.cos(a),6.0*math.sin(a),2.8),(6.05*math.cos(a),6.05*math.sin(a),2.8-d)]
    for i in range(n): k=(i+1)%n; F.append((2*i,2*k,2*k+1,2*i+1))
    o=mk('val',V,F,P('gold',(.7,.38,.05),.45),True,(x,y,0)); o.scale=(s,)*3
    pol=P('pole',(.5,.45,.38),.5); tube([(x,y,7.2*s),(x,y,8.9*s)],.05*s,pol); mk('flag',[(0,0,0),(.45,.1,.05),(.95,-.05,-.02),(.95,-.05,.55),(.45,.1,.62),(0,0,.6)],[(0,1,4,5),(1,2,3,4)],P('fl',(.8,.45,.03),.7),True,(x,y,8.25*s))
    # entrée
    a=-math.pi/2+.12; ex,ey=x+5.75*s*math.cos(a),y+5.75*s*math.sin(a); mk('door',[(-.8*s,0,0),(.8*s,0,0),(.62*s,0,1.7*s),(0,.02,2.4*s),(-.62*s,0,1.7*s)],[(0,1,2,3,4)],P('dk',(.02,.008,.012),.9),loc=(ex,ey-.06,0))
def bulbs(p,q,n,sag,cs,e):
    w=P('wire',(.02,.02,.02),.6); f=lambda t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,p[2]+(q[2]-p[2])*t-sag*4*t*(1-t)); tube([f(i/12) for i in range(13)],.012,w)
    for i in range(n):
        c=cs[i%len(cs)]; m=bpy.data.materials.get('bu%d'%(i%len(cs))) or P('bu%d'%(i%len(cs)),c,.3,**{'Emission Color':(*c,1),'Emission Strength':e}); a=f((i+.5)/n); lathe([(0,-.09),(.05,-.075),(.07,-.03),(.05,.03),(.025,.05),(0,.05)],m,(a[0],a[1],a[2]-.06),16)
def chain(pts,m,link=.075,th=.012):
    pts=np.array(pts,'f8'); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; n=int(d[-1]/(link*.72)); 
    c=[np.array([np.interp(t,d,pts[:,k]) for k in range(3)]) for t in np.linspace(0,d[-1],n)]
    for i in range(n-1):
        u=c[i+1]-c[i]; u/=np.linalg.norm(u)+1e-9; s=np.cross(u,(0,0,1)); s/=np.linalg.norm(s)+1e-9; v=np.cross(u,s); v=s if i%2 else v; o=c[i]
        tube([o+u*link*.5*math.cos(a)+v*link*.3*math.sin(a) for a in np.linspace(0,2*math.pi,9)[:-1]],th,m,closed=True,res=2)
def cuff(x,y,m,r=.25,z=.36): lathe([(r,z-.05),(r+.02,z-.05),(r+.02,z+.05),(r,z+.05),(r,z-.05)],m,(x,y,0),32)

"""Éléphant d'Afrique : champ de distance -> maillage, puis squelette (peau pondérée)"""
import bpy,math,numpy as np,os
from skimage.measure import marching_cubes
from mathutils import Matrix
C='./cache/'; os.makedirs(C,exist_ok=True)
def cone(p,a,b,ra,rb):
    a=np.array(a,'f4');b=np.array(b,'f4'); ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def ell(p,c,r):
    q=(p-np.array(c,'f4')); r=np.array(r,'f4'); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
TR=[(2.02,0,2.33),(2.24,0,2.02),(2.36,0,1.66),(2.41,0,1.28),(2.41,0,.92),(2.42,0,.6),(2.50,0,.36),(2.66,0,.27)]; TRr=[.27,.225,.185,.155,.13,.112,.095,.075]
TA=[(-1.52,0,2.2),(-1.68,0,1.8),(-1.72,0,1.4),(-1.71,0,1.0)]
LEG={'FL':[(.72,.34,1.85,.43),(.66,.42,1.25,.25),(.72,.43,.62,.185),(.74,.43,.16,.215)],'HL':[(-.98,.32,1.85,.5),(-.80,.40,1.08,.29),(-1.02,.41,.55,.18),(-.95,.41,.16,.205)]}
def field(p,parts=False):
    y=p.copy(); y[...,1]=np.abs(y[...,1]); D={}
    b=smin(ell(p,(.6,0,1.98),(.85,.66,.86)),ell(p,(-.2,0,1.80),(1.05,.77,.82)),.35); b=smin(b,ell(p,(-.95,0,2.0),(.68,.62,.78)),.35)
    b=smin(b,ell(p,(.75,0,2.62),(.5,.3,.27)),.3); D['body']=b
    h=smin(cone(p,(.95,0,2.25),(1.5,0,2.42),.6,.42),ell(p,(1.68,0,2.48),(.44,.38,.52)),.25); h=smin(h,ell(y,(1.72,.12,2.86),(.27,.2,.18)),.25)
    h=smin(h,ell(y,(1.82,.25,2.3),(.26,.18,.24)),.15); h=smin(h,cone(y,(1.86,.17,2.25),(2.12,.215,2.0),.155,.115),.12); h=smin(h,ell(y,(1.9,.30,2.56),(.16,.07,.05)),.12)
    ey=ell(y,(1.955,.325,2.44),(.075,.05,.055)); h=smin(h,ey,.05)
    j=cone(p,(1.6,0,2.05),(2.0,0,1.8),.2,.075); D['head']=smin(h,j,.16)
    t=None
    for i in range(len(TR)-1):
        q=cone(p,TR[i],TR[i+1],TRr[i],TRr[i+1]); t=q if t is None else smin(t,q,.05)
    # anneaux de la trompe
    s=np.clip((2.35-p[...,2])/2.0,0,1); t=t+.0055*np.sin(p[...,2]*62+3*np.sin(p[...,0]*5))*np.clip(s*6,0,1); D['trunk']=t
    for n,L in LEG.items():
        for sd in (1,-1):
            q=p.copy(); q[...,1]*=sd; d=None
            for i in range(3):
                e=cone(q,L[i][:3],L[i+1][:3],L[i][3],L[i+1][3]); d=e if d is None else smin(d,e,.12)
            d=smin(d,ell(q,(L[3][0]+.03,L[3][1],.09),(.235,.225,.13)),.08); D[n[0]+('L' if sd==1 else 'R')]=np.maximum(d,-p[...,2])
    t=None
    for i in range(3):
        q=cone(p,TA[i],TA[i+1],.075-.015*i,.06-.015*i); t=q if t is None else smin(t,q,.03)
    D['tail']=t
    f=smin(D['body'],D['head'],.3); f=smin(f,D['trunk'],.13)
    for n in ('FL','FR','HL','HR'): f=smin(f,D[n],.17)
    f=smin(f,D['tail'],.08)
    # plis de peau
    x,yy,z=p[...,0],p[...,1],p[...,2]
    f=f+.006*np.sin(24*z+5*np.sin(2.3*x)+3*np.sin(3*yy))*np.exp(-((x-1.15)/.25)**2)+.005*np.sin(34*z+2*np.sin(6*x))*np.clip(1.3-z,0,1)*(np.abs(x)<1.3)+.006*np.sin(20*x+4*np.sin(3*z))*np.exp(-((z-1.35)/.3)**2)*(np.abs(x-.05)<.7)
    return (f,D) if parts else f
def build(vox=.022):
    fn=C+f'el{vox}.npz'
    if os.path.exists(fn): z=np.load(fn); return z['V'],z['F'],z['W']
    lo=np.array([-1.95,-1.05,-.06]); hi=np.array([2.95,1.05,3.2]); n=((hi-lo)/vox).astype(int); X=[lo[i]+vox*np.arange(n[i]) for i in range(3)]
    vol=np.empty(n,'f4'); 
    for i in range(0,n[0],16):
        g=np.stack(np.meshgrid(X[0][i:i+16],X[1],X[2],indexing='ij'),-1).astype('f4'); vol[i:i+16]=field(g)
    V,F,_,_=marching_cubes(vol,0,spacing=(vox,)*3); V=V+lo; F=F[:,::-1]
    _,D=field(V[None].astype('f4'),True); 
    B=['body','head']+[f't{i}' for i in range(7)]+[a+b+c for a in 'FH' for b in 'LR' for c in 'ul']+['tail','ear']
    w=np.zeros((len(V),len(B)))
    def s(d,k=.07): return np.exp(-np.maximum(d[0],0)/k)
    w[:,0]=s(D['body']); w[:,1]=s(D['head'],.09)
    # trompe : poids le long de la chaîne
    P=np.array(TR); T=s(D['trunk'],.05); cum=np.zeros(len(V)); best=np.full(len(V),9.)
    for i in range(7):
        ab=P[i+1]-P[i]; t=np.clip(((V-P[i])@ab)/(ab@ab),0,1); d=np.linalg.norm(V-P[i]-t[:,None]*ab,axis=1); m=d<best; best[m]=d[m]; cum[m]=i+t[m]
    for i in range(7): w[:,2+i]=T*np.clip(1-np.abs(cum-i-.5),0,1) if 0<i<6 else T*(np.clip(1.5-cum,0,1) if i==0 else np.clip(cum-5.5,0,1))
    w[V[:,0]<1.9,2:9]=0
    for k,(a,b) in enumerate([(a,b) for a in 'FH' for b in 'LR']):
        z=V[:,2]; q=s(D[a+b],.06)*np.clip((1.95-z)/.45,0,1)*2; q[(V[:,1]>0)!=(b=='L')]=0; kn=1.25 if a=='F' else 1.05; lo_=np.clip((kn+.15-z)/.3,0,1); w[:,9+2*k]=q*(1-lo_); w[:,10+2*k]=q*lo_
    low=V[:,2]<1.15; w[low&(V[:,0]>-1.45)&(V[:,0]<1.6),0]*=.02
    w[:,17]=s(D['tail'],.04)*(V[:,0]<-1.45)*np.clip((2.2-V[:,2])/.3,0,1)*3
    w/=w.sum(1,keepdims=True); np.savez(fn,V=V,F=F,W=w); return V,F,w
def ear(n=56,m=44):
    """grande oreille africaine, paramétrée u (attache->bord) v (haut->bas)"""
    top=np.array; O=[(0,.38),(.12,.55),(.38,.66),(.66,.58),(.86,.34),(.92,.02),(.84,-.32),(.66,-.62),(.44,-.88),(.30,-.92),(.2,-.74),(.12,-.5),(.03,-.34)]
    from scipy.interpolate import splprep,splev
    A=np.array(O).T; tck,_=splprep(A,s=0,k=3); e=np.array(splev(np.linspace(0,1,m),tck)).T
    base=np.stack([np.zeros(m)+.0,np.linspace(.36,-.33,m)],1)
    V=[];F=[]
    for i in range(n+1):
        u=i/n
        for j in range(m):
            q=base[j]*(1-u)+e[j]*u; r=q[0]; th=.028*(1-u**3)+.006
            wav=.035*math.sin(q[1]*13+r*5)*r*r+.02*math.sin(q[1]*27)*max(0,r-.4)
            out=.62*r-.36*r*r+wav-.10*max(0,q[1]-.42)*2
            V.append((-r,out,q[1],th))
    V=np.array(V); a=V[:,:3].copy(); b=V[:,:3].copy(); a[:,1]+=V[:,3]/2; b[:,1]-=V[:,3]/2; X=np.concatenate([a,b]); N=(n+1)*m
    for i in range(n):
        for j in range(m-1): q=(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j); F.append(q); F.append(tuple(N+k for k in q[::-1]))
    edge=[i*m for i in range(n+1)]+[n*m+j for j in range(1,m)]+[i*m+m-1 for i in range(n-1,-1,-1)]
    for p,q in zip(edge,edge[1:]): F.append((p,N+p,N+q,q))
    return X,F
def skin(name,obj=False,*,base=(.235,.215,.205),dust=(.36,.30,.24),dark=(.10,.085,.075),wet=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links.new; b=N['Principled BSDF']
    if obj: at=N.new('ShaderNodeTexCoord'); co=at.outputs['Object']
    else: at=N.new('ShaderNodeAttribute'); at.attribute_name='rest'; co=at.outputs['Vector']
    def noise(s,d=6,r=.6,di=0): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; n.inputs['Distortion'].default_value=di; L(co,n.inputs['Vector']); return n.outputs['Fac']
    def ramp(f,a,b_,ca,cb): r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=a; r.color_ramp.elements[1].position=b_; r.color_ramp.elements[0].color=(*ca,1); r.color_ramp.elements[1].color=(*cb,1); L(f,r.inputs[0]); return r.outputs['Color']
    def mix(a,b_,f,t='MIX'):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=t; L(a,x.inputs['A']); L(b_,x.inputs['B'])
        if isinstance(f,(int,float)): x.inputs['Factor'].default_value=f
        else: L(f,x.inputs['Factor'])
        return x.outputs['Result']
    # plis : cellules étirées + bruit
    def cells(sc,st):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; w=N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=4; L(co,w.inputs['Vector']); a=N.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; L(w.outputs['Color'],a.inputs[0]); a.inputs[1].default_value=(.16,)*3; L(co,a.inputs[2]); L(a.outputs[0],mp.inputs['Vector'])
        v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=sc; L(mp.outputs[0],v.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value=.11; L(v.outputs['Distance'],r.inputs[0]); return r.outputs[0]
    c1=cells(17,(1,1,2.6)); c2=cells(52,(1,1,1.7)); fine=noise(90,4)
    big=noise(1.6,5); col=mix(ramp(big,.35,.65,base,tuple(x*1.25 for x in base)),ramp(noise(3,8,.65),.4,.75,base,dust),.55)
    mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; L(c1,mm.inputs[0]); L(c2,mm.inputs[1])
    col=mix(col,ramp(mm.outputs[0],0,.7,tuple(.55+x for x in dark),(1,1,1)),.55,'MULTIPLY'); L(col,b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.82-.4*wet; b.inputs['Specular IOR Level'].default_value=.25
    p=None
    for f,s,d in ((c1,.5,.009),(c2,.5,.005),(fine,.35,.003),(noise(14,6),.4,.012)):
        q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=s; q.inputs['Distance'].default_value=d; L(f,q.inputs['Height'])
        if p: L(p,q.inputs['Normal'])
        p=q.outputs['Normal']
    L(p,b.inputs['Normal']); return m
def simple(n,c,r,**k):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    for a,v in k.items(): b.inputs[a].default_value=v
    return m
def obj(name,V,F,m,rest,root):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],[list(map(int,f)) for f in F]); a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(rest,'f4').ravel()); me.materials.append(m); me.shade_smooth(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.parent=root; return o
def rm(ax,d): return np.array(Matrix.Rotation(math.radians(d),3,ax))
PH={'body':(0,0,1.9),'head':(1.05,0,2.35),'tail':TA[0]}
def pose_mats(p):
    """p: trunk=[7 angles°] (+ = vers l'avant/haut), head=(tangage,lacet), ear=angle, legs={'FL':(cuisse,genou)}, tail"""
    def M(h,R): h=np.array(h,'f8'); m=np.eye(4); m[:3,:3]=R; m[:3,3]=h-R@h; return m
    G=[None]*19; G[0]=np.eye(4); hp=p.get('head',(0,0)); G[1]=M(PH['head'],rm('Z',hp[1])@rm('Y',-hp[0])); q=G[1]; tw=p.get('trunkside',[0]*7)
    for i in range(7): q=q@M(TR[i],rm('Y',-p.get('trunk',[0]*7)[i])@rm('X',tw[i])); G[2+i]=q
    k=9
    for a in 'FH':
        for b in 'LR':
            L=LEG[a+'L']; t=p.get('legs',{}).get(a+b,(0,0)); u=M(L[0][:3],rm('Y',-t[0])); G[k]=u; G[k+1]=u@M(L[1][:3],rm('Y',-t[1])); k+=2
    G[17]=M(TA[0],rm('X',p.get('tail',0))); G[18]=G[1]; return np.stack(G)
def app(V,w,G): M=np.einsum('vb,bij->vij',w,G); return np.einsum('vij,vj->vi',M[:,:3,:3],V)+M[:,:3,3]
def elephant(name='El',pose={},tusk=1,scale=1,loc=(0,0,0),face=0,mat='sk',matk={},vox=.022,headscale=1,earscale=1,eyemat=None):
    V,F,W=build(vox); G=pose_mats(pose); root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); m=skin(mat,**matk)
    def hs(X,w): # tête plus grosse pour un bébé
        if headscale==1: return X
        c=np.array(PH['head']); return X+(X-c)*(headscale-1)*w[:,None]
    HW=W[:,1:9].sum(1); parts=[obj(name+'_c',app(hs(V,HW),W,G),F,m,V,root)]
    one=lambda n,b: np.eye(19)[[b]*n]
    X,EF=ear(); ang=pose.get('ear',0)
    for s in (1,-1):
        E=X*np.array([1.05,1,1.05])*earscale; a=math.radians(16+ang); ca,sa=math.cos(a),math.sin(a); R=np.array([[ca,sa,0],[-sa,ca,0],[0,0,1]]); E=E@R.T; E[:,1]=np.abs(1)*E[:,1]+.36; E[:,0]+=1.5; E[:,2]+=2.53; E[:,1]*=s
        r=X+np.array([5,s*3,0]); parts.append(obj(name+f'_e{s}',app(hs(E,np.ones(len(E))),one(len(E),1),G),EF if s==1 else [f[::-1] for f in EF],m,r,root))
    import itertools
    def sph(c,r,mt,b,nm):
        u,v=np.meshgrid(np.linspace(0,2*np.pi,25)[:-1],np.linspace(0,np.pi,13)); S=np.stack([np.cos(u)*np.sin(v),np.sin(u)*np.sin(v),np.cos(v)],-1).reshape(-1,3)*np.array(r)+np.array(c); f=[(j*24+i,(j+1)*24+i,(j+1)*24+(i+1)%24,j*24+(i+1)%24) for j in range(12) for i in range(24)]
        w=one(len(S),b); parts.append(obj(name+nm,app(hs(S,np.full(len(S),1. if b==1 else 0)),w,G),f,mt,S,root))
    em=eyemat or simple('eleye',(.045,.018,.008),.04,**{'Coat Weight':1})
    for s in (1,-1): sph((1.985,s*.352,2.437),(.05,.04,.046),em,1,'eye')
    nm=simple('nail',(.42,.36,.29),.5)
    for k,(a,s) in enumerate([(a,s) for a in 'FH' for s in (1,-1)]):
        L=LEG[a+'L'][3]
        for t in ((-50,-22,4,30) if a=='F' else (-36,0,36)):
            q=math.radians(t); sph((L[0]+.03+.215*math.cos(q),s*L[1]+.205*math.sin(q),.065),(.032,.042,.05),nm,10+2*k,'n')
    if tusk:
        iv=simple('ivory',(.78,.69,.52),.28,**{'Subsurface Weight':.2,'Subsurface Scale':.02})
        for s in (1,-1):
            pts=np.array([(2.04,.21,2.06),(2.24,.26,1.80),(2.5,.32,1.62),(2.78,.33,1.60),(2.78+.24*tusk,.29,1.60+.12*tusk)]); from scipy.interpolate import splprep,splev
            t,_=splprep(pts.T,s=0,k=3); c=np.array(splev(np.linspace(0,1,40),t)).T; S=[];f=[]
            for i,q in enumerate(c):
                d=c[min(i+1,39)]-c[max(i-1,0)]; d/=np.linalg.norm(d); n1=np.cross(d,(0,1,0)); n1/=np.linalg.norm(n1); n2=np.cross(d,n1); r=.072*(1-(i/39)**2.2*.93)
                for j in range(16): z=2*math.pi*j/16; S.append(q+r*(math.cos(z)*n1+math.sin(z)*n2))
            S=np.array(S); S[:,1]*=s; f=[(i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j) for i in range(39) for j in range(16)]; f=f if s==1 else [x[::-1] for x in f]
            parts.append(obj(name+'tusk',app(hs(S,np.ones(len(S))),one(len(S),1),G),f,iv,S,root))
    # touffe de la queue
    cu=bpy.data.curves.new('tuft','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.004; cu.bevel_resolution=1; rng=np.random.default_rng(1)
    for i in range(70):
        a=np.array(TA[3])+rng.normal(0,.012,3)+np.array([0,0,rng.uniform(0,.15)]); q=np.stack([a+np.array([rng.normal(0,.05),rng.normal(0,.05),0])*t*t-np.array([0,0,.34*t*rng.uniform(.8,1.1)]) for t in np.linspace(0,1,5)]); q=app(q,one(5,17),G); sp=cu.splines.new('POLY'); sp.points.add(4)
        for k in range(5): sp.points[k].co=(*q[k],1); sp.points[k].radius=1-.7*k/4
    cu.materials.append(simple('hairb',(.02,.016,.014),.6)); o=bpy.data.objects.new('tuft',cu); bpy.context.collection.objects.link(o); o.parent=root; parts.append(o)
    root.scale=(scale,)*3; root.location=loc; root.rotation_euler=(0,0,math.radians(face)); return dict(root=root,objs=parts,G=G)
UP=dict(trunk=[35,42,38,32,20,-25,-35],head=(10,0),ear=22)

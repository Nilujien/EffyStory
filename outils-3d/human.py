import bpy,math,numpy as np,mh
from mathutils import Matrix,Vector
BM,B=mh.load('base.pack'); TM,TA=mh.load('targets.pack')
P0=B['positions'].reshape(-1,3).astype('f8'); NV=len(P0)
W=np.zeros((NV,163))
for v in range(NV):
    a,b=B['wOff'][v],B['wOff'][v+1]; W[v,B['wBone'][a:b]]=B['wVal'][a:b]
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
def target(n,w,P):
    if n not in TM['targets']: print('MISSING',n); return
    o,c,s=TM['targets'][n]; i=np.cumsum(TA['idx'][o:o+c].astype('i8'))
    for k,ax in enumerate('xyz'):
        d=np.cumsum((TA[ax+'lo'][o:o+c].astype('u2')|(TA[ax+'hi'][o:o+c].astype('u2')<<8)).astype('i8'))
        d=(d&65535).astype('u2').astype('i2'); P[i,k]+=w*s*d
def rot(ax,deg):
    return np.array(Matrix.Rotation(math.radians(deg),3,{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}.get(ax,ax)))
def conv(p): return np.stack([p[:,0],-p[:,2],p[:,1]],1)*.1
def img(f,cs='sRGB'):
    i=bpy.data.images.load(mh.A+'textures/'+f,check_existing=True); i.colorspace_settings.name=cs; return i
def mat(name,diffuse=None,normal=None,rough=.6,tint=None,sss=0,alpha=False,mix='MULTIPLY',fac=1,spec=.4,sheen=0,sat=1,val=1):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; L=n.links.new
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if diffuse:
        t=n.nodes.new('ShaderNodeTexImage'); t.image=img(diffuse); o=t.outputs['Color']
        h=n.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; L(o,h.inputs['Color']); o=h.outputs['Color']
        if tint:
            x=n.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mix; x.inputs['Factor'].default_value=fac; L(o,x.inputs['A']); x.inputs['B'].default_value=(*tint,1); o=x.outputs['Result']
        L(o,b.inputs['Base Color'])
        if alpha: L(t.outputs['Alpha'],b.inputs['Alpha'])
    elif tint: b.inputs['Base Color'].default_value=(*tint,1)
    if normal:
        t=n.nodes.new('ShaderNodeTexImage'); t.image=img(normal,'Non-Color'); q=n.nodes.new('ShaderNodeNormalMap'); L(t.outputs['Color'],q.inputs['Color']); L(q.outputs['Normal'],b.inputs['Normal'])
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.35,.2); b.inputs['Subsurface Scale'].default_value=.008
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    return m
def mesh(name,P,faces,uvs,m,sub=1):
    me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],faces); 
    if uvs is not None:
        l=me.uv_layers.new(); l.data.foreach_set('uv',np.asarray(uvs,'f4').ravel())
    me.materials.append(m); me.shade_smooth(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def faces(a,quad=False):
    fv,fu=a['faceVerts'],a['faceUVs']; uv=a['uvs'].reshape(-1,2)
    if 'faceSizes' in a: sz=a['faceSizes'].tolist()
    else: sz=np.full(len(fv)//4,4)
    F=[];U=[];o=0
    for s in sz: F.append(fv[o:o+s].tolist()); U.append(uv[fu[o:o+s]]); o+=s
    return F,U
ORDER=[b['name'] for b in BM['bones']]; IX={n:i for i,n in enumerate(ORDER)}
def human(name,g='female',age={'child':1},race='caucasian',build='averagemuscle-averageweight',extra={},pose={},parts=[],skin='young_caucasian_female',skinval=1,eyes='brown',smile=.6,scale=1,loc=(0,0,0),face=0,lash=True,brow='eyebrow001',browtint=(.12,.06,.03)):
    """pose: {bone:[(axis,deg),..]} axes MH: x gauche-droite, y haut, z avant"""
    P=P0.copy()
    for a,w in age.items():
        target(f'macrodetails/{race}-{g}-{a}',w,P); target(f'macrodetails/universal-{g}-{a}-{build}',w,P)
        target(f'macrodetails/proportions/{g}-{a}-{build}-idealproportions',w*.6,P)
    for t,w in extra.items():
        target(t.format(g=g),w,P)
    e='expression/units/caucasian/'
    target(e+'mouth-corner-puller',smile,P)
    J={k:P[v].mean(0) for k,v in BM['joints'].items()}
    G={}
    def glob(n):
        if n in G: return G[n]
        b=BM['bones'][IX[n]]; M=np.eye(4)
        R=np.eye(3)
        for ax,d in pose.get(n,[]): R=rot(ax,d)@R
        h=J[b['head']]; M[:3,:3]=R; M[:3,3]=h-R@h
        G[n]=(glob(b['parent'])@M) if b.get('parent') else M
        return G[n]
    GM=np.stack([glob(n) for n in ORDER])
    def skinit(X,w):
        M=np.einsum('vb,bij->vij',w,GM); return np.einsum('vij,vj->vi',M[:,:3,:3],X)+M[:,:3,3]
    hide=np.zeros(NV,bool); objs=[]; allm=[]
    for f,mt,opt in parts:
        m,a=mh.load('proxies/'+f+'.pack')
        r=a['refs'].reshape(-1,3); w=a['weights'].reshape(-1,3); off=a['offsets'].reshape(-1,3)
        sc=np.array([abs(P[s[0]][k]-P[s[1]][k])/s[2] if s else 1 for k,s in enumerate(m['scale'])]) if m.get('scale') else np.ones(3)
        X=(P[r]*w[...,None]).sum(1)+off*sc
        ww=(W[r]*np.abs(w)[...,None]).sum(1); ww/=ww.sum(1,keepdims=True)
        if opt.get('inflate'):
            pass
        if 'deleteVerts' in a and not opt.get('nodel'): hide[a['deleteVerts']]=True
        F,U=faces(a); d=m['material']
        mm=mt if not isinstance(mt,dict) else mat(name+f,d.get('diffuse'),d.get('normal'),alpha=d.get('alpha')!='opaque',**mt)
        if opt.get('fn'): X=opt['fn'](X,P)
        allm.append((name+'_'+f,skinit(X,ww),F,np.concatenate(U),mm,opt.get('sub',1)))
    F,U=faces(B); reg=B['regions']; keep=[k for k,f in enumerate(F) if reg[f].max()<255 and not hide[f].all()]
    allm.append((name+'_body',skinit(P,W),[F[k] for k in keep],np.concatenate([U[k] for k in keep]),mat(name+'skin','skin_'+skin+'.jpg',rough=.5,sss=.25,val=skinval,sat=.95),1))
    # yeux
    def prox(f,m,s=1):
        q,a=mh.load('proxies/'+f+'.pack'); r=a['refs'].reshape(-1,3); w=a['weights'].reshape(-1,3); off=a['offsets'].reshape(-1,3)
        sc=np.array([abs(P[z[0]][k]-P[z[1]][k])/z[2] if z else 1 for k,z in enumerate(q['scale'])]) if q.get('scale') else np.ones(3)
        X=(P[r]*w[...,None]).sum(1)+off*sc; ww=(W[r]*np.abs(w)[...,None]).sum(1); ww/=ww.sum(1,keepdims=True); F,U=faces(a)
        allm.append((name+'_'+f,skinit(X,ww),F,np.concatenate(U),m,s))
    prox('eyes_low-poly',mat(name+'eye','eyes_'+eyes+'.png',rough=.05,spec=.6))
    if lash: prox('eyelashes_eyelashes02',mat(name+'lash',mh.load('proxies/eyelashes_eyelashes02.pack')[0]['material']['diffuse'],alpha=True),0)
    if brow: prox('eyebrows_'+brow,mat(name+'brow',mh.load('proxies/eyebrows_'+brow+'.pack')[0]['material']['diffuse'],alpha=True,tint=browtint,fac=1),0)
    zmin=min(conv(X)[:,2].min() for _,X,*_ in allm)
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root)
    for n,X,F,U,m,s in allm:
        o=mesh(n,conv(X)-np.array([0,0,zmin]),F,U,m,s); o.parent=root; objs.append(o)
    root.scale=(scale,)*3; root.location=loc; root.rotation_euler=(0,0,math.radians(face))
    root['h']=float(max(o.data.vertices and max(v.co.z for v in o.data.vertices) for o in objs))
    head=skinit(J['head____head'][None],np.eye(163)[[IX['head']]])
    def at(p,bone): return (conv((GM[IX[bone]][:3,:3]@np.asarray(p,'f8')+GM[IX[bone]][:3,3])[None])[0]-np.array([0,0,zmin]))
    return dict(root=root,objs=objs,at=at,J=J,P=P,GM=GM,IX=IX)

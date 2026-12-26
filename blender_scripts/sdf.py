import numpy as np, bpy, math
from skimage.measure import marching_cubes
V=lambda *a: np.array(a,dtype=np.float32)
class Grid:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,np.float32); s.h=h
        s.n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1
        s.ax=[s.lo[i]+h*np.arange(s.n[i],dtype=np.float32) for i in range(3)]
        s.d=np.full(s.n,0.2,np.float32)
    def win(s,lo,hi):
        a=np.clip(np.floor((np.array(lo)-s.lo)/s.h).astype(int),0,s.n-1); b=np.clip(np.ceil((np.array(hi)-s.lo)/s.h).astype(int)+1,1,s.n)
        sl=tuple(slice(a[i],b[i]) for i in range(3))
        X,Y,Z=np.meshgrid(s.ax[0][sl[0]],s.ax[1][sl[1]],s.ax[2][sl[2]],indexing='ij',sparse=True)
        return sl,X,Y,Z
    def put(s,sl,e,k,op):
        d=s.d[sl]
        if op=='add':
            h=np.maximum(k-np.abs(d-e),0)/k; s.d[sl]=np.minimum(d,e)-h*h*k*.25
        elif op=='sub':
            e=-e; h=np.maximum(k-np.abs(d-e),0)/k; s.d[sl]=np.maximum(d,e)+h*h*k*.25
    def cone(s,a,b,r1,r2,k=.03,op='add',zs=1.,ys=1.):
        a=np.array(a,np.float32);b=np.array(b,np.float32);m=max(r1,r2)*max(zs,ys,1)+k+3*s.h
        sl,X,Y,Z=s.win(np.minimum(a,b)-m,np.maximum(a,b)+m)
        ba=b-a
        # z/y scale about the axis
        px=X-a[0]; py=(Y-a[1]); pz=(Z-a[2])
        t=np.clip((px*ba[0]+py*ba[1]+pz*ba[2])/max(ba@ba,1e-9),0,1); t=t*t*(3-2*t)*.3+t*.7
        dx=px-t*ba[0];dy=(py-t*ba[1])/ys;dz=(pz-t*ba[2])/zs
        s.put(sl,(np.sqrt(dx*dx+dy*dy+dz*dz)-(r1+(r2-r1)*t))*min(1,zs,ys),k,op)
    def ell(s,c,r,k=.03,op='add',rot=None):
        c=np.array(c,np.float32);r=np.array(r,np.float32);m=r.max()+k+3*s.h
        sl,X,Y,Z=s.win(c-m,c+m)
        p=[X-c[0],Y-c[1],Z-c[2]]
        if rot is not None:  # rows = local axes
            p=[rot[i][0]*p[0]+rot[i][1]*p[1]+rot[i][2]*p[2] for i in range(3)]
        q=[p[i]/r[i] for i in range(3)]
        k0=np.sqrt(q[0]**2+q[1]**2+q[2]**2); k1=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)))+1e-6
        s.put(sl,k0*(k0-1)/k1,k,op)
    def mesh(s):
        v,f,n,_=marching_cubes(s.d,0,spacing=(s.h,)*3); return v+s.lo,f[:,::-1]
def frame(y,x):
    y=np.array(y,float);y/=np.linalg.norm(y);x=np.array(x,float);x-=y*(x@y);x/=np.linalg.norm(x);return np.array([x,y,np.cross(x,y)])
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def g2b(v): v=np.asarray(v); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)
def b2g(v): v=np.asarray(v); return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
def mkobj(name,v,f,target=None,keep=None):
    me=bpy.data.meshes.new(name); me.from_pydata(g2b(v).tolist(),[],f.tolist()); me.validate()
    # orientation check
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    vv=g2b(v); vol=np.einsum('ij,ij->i',vv[f[:,0]],np.cross(vv[f[:,1]],vv[f[:,2]])).sum()
    if vol<0: me.flip_normals()
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    if target and len(f)>target:
        m=o.modifiers.new('sm','SMOOTH'); m.factor=.5; m.iterations=1
        bpy.ops.object.modifier_apply(modifier='sm')
        m=o.modifiers.new('d','DECIMATE'); m.ratio=target/len(f)
        if keep is not None:
            g=o.vertex_groups.new(name='k'); w=keep(v)
            for lv in np.unique(np.round(w,1)):
                g.add(np.nonzero(np.round(w,1)==lv)[0].tolist(),float(lv),'REPLACE')
            m.vertex_group='k'; m.invert_vertex_group=True; m.vertex_group_factor=1.
        bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()
    o.data.shade_smooth(); o.select_set(False); return o
def verts(o):
    a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return b2g(a.reshape(-1,3))
def vnorm(o):
    a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('normal',a); return b2g(a.reshape(-1,3))
def setdata(o,col,uv2y=None,mat='M'):
    me=o.data; v=verts(o); n=len(v)
    if col.shape[1]==3: col=np.c_[col,np.ones(n)]
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',col.astype(np.float32).ravel()); me.color_attributes.active_color=ca
    li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li)
    if uv2y is None: uv2y=np.zeros(n)
    for nm,dat in(('UVMap',np.c_[v[:,0],1-v[:,1]]),('UV2',np.c_[v[:,2],1-uv2y])):
        l=me.uv_layers.new(name=nm); l.data.foreach_set('uv',dat[li].astype(np.float32).ravel())
    m=bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m)
def segd(v,a,b):
    a=np.array(a);b=np.array(b);ba=b-a;t=np.clip((v-a)@ba/max(ba@ba,1e-9),0,1)[:,None]; return np.linalg.norm(v-a-t*ba,axis=1)
def armature(bones):
    """bones: dict name->(head,tail,parent,radius)"""
    a=bpy.data.armatures.new('Rig'); o=bpy.data.objects.new('Rig',a); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t,p,r) in bones.items():
        b=a.edit_bones.new(n); b.head=g2b(h).tolist(); b.tail=g2b(t).tolist()
        if p: b.parent=a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def bind(o,arm,W,names):
    """W: verts x bones"""
    idx=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,idx,1); w/=w.sum(1,keepdims=True)
    gs=[o.vertex_groups.new(name=n) for n in names]
    for i in range(len(W)):
        for j,x in zip(idx[i],w[i]):
            if x>.01: gs[j].add([i],float(x),'REPLACE')
    m=o.modifiers.new('A','ARMATURE'); m.object=arm; o.parent=arm
def smoothw(o,W,it):
    e=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); n=len(W)
    import scipy.sparse as sp
    A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); dg=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(it): W=.4*W+.6*(A@W)/dg[:,None]
    return W
def export(path,skin=True):
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_animations=False,export_skins=skin,export_apply=not skin,export_tangents=False)
def noise(v,f,seed=0):
    r=np.random.RandomState(seed); o=0
    for i in range(6):
        d=r.normal(size=3);d/=np.linalg.norm(d); o=o+np.sin(v@d*f*(1+.35*i)+r.rand()*6.3+1.5*np.sin(v@np.roll(d,1)*f*.7))/6
    return o

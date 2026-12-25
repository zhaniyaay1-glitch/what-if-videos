"""Blender side: materials, body / head / face objects, per-frame update."""
import bpy, numpy as np
from mathutils import Matrix
import char
def mat(n,c,r=.5,spec=.5,sss=0,emit=0,**k):
    m=bpy.data.materials.new(n)
    if not m.node_tree: m.use_nodes=True
    I=bsdf(m).inputs; I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=r; I['Specular IOR Level'].default_value=spec
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.6,.4); I['Subsurface Scale'].default_value=.02
    if emit: I['Emission Color'].default_value=(*c,1); I['Emission Strength'].default_value=emit
    return m
def bsdf(m): return next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def mesh(n,P,faces,m,smooth=True,col=None):
    """Fast mesh from numpy: faces is (k,3) or (k,4)."""
    me=bpy.data.meshes.new(n); faces=np.asarray(faces,np.int32); k=faces.shape[1]; me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel())
    me.loops.add(faces.size); me.loops.foreach_set('vertex_index',faces.ravel()); me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start',np.arange(0,faces.size,k,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.full(len(faces),smooth)); me.update(calc_edges=True)
    for x in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(x)
    o=bpy.data.objects.new(n,me); (col or bpy.context.scene.collection).objects.link(o); return o
def setv(o,P): o.data.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); o.data.update()
class Stick:
    def __init__(s,cache):
        s.b=char.Body(cache); black=mat('body_black',(.014,.014,.016),.52,.42); headm=mat('head',(.86,.845,.81),.46,.35,.25); ink=mat('face_ink',(.008,.008,.009),.26,.5); hi=mat('eye_light',(1,1,1),.3,.5,0,.7); tg=mat('tongue',(.62,.09,.09),.4)
        s.body=mesh('Body',s.b.d['P'],s.b.d['quad'],black); bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=char.HEADR); s.head=bpy.context.object; s.head.name='Head'; s.head.data.materials.append(headm); s.head.data.polygons.foreach_set('use_smooth',[True]*len(s.head.data.polygons)); s.head.rotation_mode='QUATERNION'
        s.f={}; q=char.grid()
        for k,P in char.face(dict(char.NEUTRAL)).items(): o=mesh('Face_'+k,P,q,hi if k.startswith('hi') else tg if k=='tongue' else ink); o.parent=s.head; s.f[k]=o
    def set(s,J,H,hR,F):
        setv(s.body,s.b.pose(J)); M=Matrix.Identity(4)
        for i in range(3):
            for j in range(3): M[i][j]=hR[i,j]
            M[i][3]=H[i]
        s.head.matrix_basis=M
        for k,P in char.face(F).items(): setv(s.f[k],P)

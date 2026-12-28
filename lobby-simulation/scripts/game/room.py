# one light mesh of the whole room for the headset: every object thinned by how large it looks from the desk
import bpy,numpy as np,json,time; from mathutils import Vector
t0=time.time(); bpy.ops.wm.open_mainfile(filepath='/home/user/work/lobby/live3.blend'); S=bpy.context.scene; S.frame_set(0)
P={'Arman body','Dana body','Guest 1 body','Guest 2 body','Previous guest body','passport','key'}; eye=Vector((0,0,1.6)); jobs=[]
for o in list(S.objects):
    if o.type not in('MESH','CURVE','FONT','SURFACE') or o.name in P or o.hide_render or (o.parent and o.parent.name=='Suitcase'): continue
    bb=[o.matrix_world@Vector(b) for b in o.bound_box]; c=sum(bb,Vector())/8; r=max((b-c).length for b in bb); near=min(max((c-eye).length-r*.6,.35),30); jobs.append((o,r,near))
dg=bpy.context.evaluated_depsgraph_get(); V=[];I=[];info=[];nv=0; before=0
for k,(o,r,near) in enumerate(jobs):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=sum(max(0,len(p.vertices)-2) for p in me.polygons) if len(me.polygons)<300000 else len(me.loops)-2*len(me.polygons); before+=n
    if n==0: continue
    want=max(400,26000*min(1.5,r/near)); me.transform(o.matrix_world)
    if n>want*1.3:
        q=bpy.data.objects.new('q',me); S.collection.objects.link(q); m=q.modifiers.new('d','DECIMATE'); m.ratio=want/n; m.use_collapse_triangulate=True; d2=bpy.context.evaluated_depsgraph_get(); q.update_tag(); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(q.evaluated_get(d2)); bpy.data.objects.remove(q)
    me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); i=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',i); mats=[s.material.name if s.material else '' for s in o.material_slots][:3]
    V.append(np.stack([v[:,0],v[:,2],-v[:,1]],1)); I.append(i+nv); info.append([o.name,len(i)//3,round(r,2),round(near,2),mats]); nv+=len(v)
V=np.concatenate(V); I=np.concatenate(I).astype(np.uint32); V.astype('<f4').tofile('/home/user/work/game/room_v.f32'); I.tofile('/home/user/work/game/room_i.u32'); json.dump(info,open('/home/user/work/game/room.json','w')); print('before',before,'after',len(I)//3,'verts',len(V),round(time.time()-t0),'s')

# puts the baked performance on the characters inside the lobby .blend
import bpy,sys,math,json,struct,numpy as np,os; sys.path.insert(0,'/home/user/work/act'); sys.path.insert(0,'/home/user/work/lobby')
from mathutils import Matrix,Quaternion; from people import mats; from rig import SK,qm,qc,qr
O='/home/user/work/act/out/'; C=Matrix(((1,0,0),(0,0,-1),(0,1,0))); cq=np.array([*C.to_quaternion()])[[1,2,3,0]]
def conv(q): return qm(qm(np.broadcast_to(cq,q.shape),q),np.broadcast_to(qc(cq),q.shape))
KEEP=['Bip01','Pelvis','Spine','Spine1','Spine2','Neck','Head']+[s+b for s in('L_','R_') for b in('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Finger0','Finger1','Finger2','Finger3','Finger4','Finger11','Finger21')]
def load(n):
    b=open(O+n+'.act','rb').read(); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+hl]); nb=len(h['bones']); o=4+hl; Q=np.frombuffer(b,'<f4',h['n']*nb*4,o).reshape(-1,nb,4).astype(float); o+=Q.size*4; R=np.frombuffer(b,'<f4',h['n']*7,o).reshape(-1,7).astype(float); o+=R.size*4; M=np.frombuffer(b,'<f4',h['n']*len(h['morphs']),o).reshape(h['n'],-1); o+=M.size*4; return h,Q,R,M,np.frombuffer(b,'<f4',h['n'],o)
def curve(cb,path,i,fr,v,grp=None):
    if np.ptp(v)<2e-4 and abs(v[0]-(1 if path.endswith('quaternion') and i==0 else 0))<2e-4: return
    f=cb.fcurves.new(path,index=i); k=f.keyframe_points; k.add(len(fr)); k.foreach_set('co',np.stack([fr,v],1).ravel().astype(np.float32)); k.foreach_set('interpolation',np.full(len(fr),1,np.uint8)); f.update()
def action(ob,name):
    a=bpy.data.actions.new(name); s=a.slots.new(ob.id_type,ob.name); l=a.layers.new('L'); st=l.strips.new(type='KEYFRAME'); cb=st.channelbag(s,ensure=True); ob.animation_data_create(); ob.animation_data.action=a; ob.animation_data.action_slot=s; return cb
def person(label,n,step):
    h,Q,R,M,V=load(n); sk=SK[h['char']]; par=[b['par'] for b in sk['bones']]; rq=np.array([b['q'] for b in sk['bones']]); rW=[None]*len(par)
    for j,p in enumerate(par): rW[j]=rq[j] if p<0 else qm(rW[p],rq[j])
    fr=np.arange(0,h['n'],step); W=[None]*len(par)
    for j,p in enumerate(par): W[j]=R[fr,3:] if p<0 else qm(W[p],Q[fr,j])
    pre=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath='/home/user/work/rend/chars/'+h['char']+'/m.fbx'); N=[o for o in bpy.data.objects if o not in pre]; arm=next(o for o in N if o.type=='ARMATURE'); mats(N,h['char']); arm.name=label; arm.animation_data_clear()
    aw=arm.matrix_world.to_3x3().normalized().to_quaternion(); aq=np.array([aw.x,aw.y,aw.z,aw.w]); cb=action(arm,label+' acting'); nm={b.name.replace(' ','_'):b for b in arm.data.bones}; PW={}
    for j,x in enumerate(sk['bones']):
        b=nm.get(x['n']); 
        if b is None: continue
        D=conv(qm(W[j],np.broadcast_to(qc(rW[j]),W[j].shape))); r=b.matrix_local.to_quaternion(); rl=np.array([r.x,r.y,r.z,r.w]); D=qm(qm(np.broadcast_to(qc(aq),D.shape),D),np.broadcast_to(aq,D.shape)); P=qm(D,np.broadcast_to(rl,D.shape)); PW[b.name]=(P,rl)
    for x in sk['bones']:
        s=x['n'].replace('Bip01_','') if x['n']!='Bip01' else 'Bip01'
        if s not in KEEP: continue
        b=nm.get(x['n']); 
        if b is None: continue
        P,rl=PW[b.name]
        if b.parent: pP,pr=PW[b.parent.name]; loc=qm(qc(pP),P); rr=qm(qc(pr),rl)
        else: loc=P; rr=rl
        B=qm(np.broadcast_to(qc(rr),loc.shape),loc); sg=np.sign((B[1:]*B[:-1]).sum(-1)); sg[sg==0]=1; B[1:]*=np.cumprod(sg)[:,None]; pb=arm.pose.bones[b.name]; pb.rotation_mode='QUATERNION'
        for i,k in enumerate((3,0,1,2)): curve(cb,f'pose.bones["{b.name}"].rotation_quaternion',i,fr,B[:,k])
        if x['n'] in('Bip01','Bip01_Pelvis') and (b.parent is None):
            wp=np.stack([R[fr,0],-R[fr,2],R[fr,1]],1); ml=b.matrix_local; mi=np.array((arm.matrix_world@ml).inverted()); lp=np.c_[wp,np.ones(len(wp))]@mi.T
            for i in range(3): curve(cb,f'pose.bones["{b.name}"].location',i,fr,lp[:,i])
    me=next(o for o in N if o.type=='MESH'); me.name=label+' body'
    if me.data.shape_keys:
        import re; kb=me.data.shape_keys.key_blocks; mp={}
        for k in list(kb)[1:]:
            q=re.findall(r'((?:AA_VI|AK)_.*)',k.name); mp.update({q[0]:k.name} if q else {})
        use=[(i,m) for i,m in enumerate(h['morphs']) if M[:,i].max()>.08 and m in mp and label in('Arman','Dana')]; keepn={mp[m] for _,m in use}
        for k in list(kb)[1:]:
            if k.name not in keepn: me.shape_key_remove(k)
        if use:
            cs=action(me.data.shape_keys,label+' face')
            for i,m in use: curve(cs,f'key_blocks["{mp[m]}"].value',0,np.arange(0,h['n'],3),M[::3,i])
        else: me.shape_key_clear()
    if V.min()<.5: 
        c2=action(me,label+' visible'); e=np.where(np.diff(V)!=0)[0]; f=c2.fcurves.new('hide_viewport'); 
        for x in[0]+[int(i)+1 for i in e]: q=f.keyframe_points.insert(x,float(V[x]<.5)); q.interpolation='CONSTANT'
    return arm
def props(step=2):
    from mathutils import Vector
    def an(o,n):
        D=np.fromfile(O+n+'.prop','<f4').reshape(-1,8).astype(float); fr=np.arange(0,len(D),step); o.rotation_mode='QUATERNION'; q=conv(D[fr,3:7]); sg=np.sign((q[1:]*q[:-1]).sum(-1)); sg[sg==0]=1; q[1:]*=np.cumprod(sg)[:,None]; cb=action(o,n+' move')
        for i,v in enumerate((D[fr,0],-D[fr,2],D[fr,1])): curve(cb,'location',i,fr,v)
        for i,k in enumerate((3,0,1,2)): curve(cb,'rotation_quaternion',i,fr,q[:,k])
        return D
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/user/work/obj/glb/ebd45b98bd7c4d95953b2f65a98572b3.glb'); N=[o for o in bpy.data.objects if o not in pre]; bpy.context.view_layer.update(); L=[o for o in N if o.type=='MESH']; v=[o.matrix_world@Vector(c) for o in L for c in o.bound_box]; mn=[min(p[i] for p in v) for i in range(3)]; mx=[max(p[i] for p in v) for i in range(3)]; k=.99/(mx[2]-mn[2]); T=Matrix.Scale(k,4)@Matrix.Translation((-(mn[0]+mx[0])/2,-(mn[1]+mx[1])/2,-mn[2])); r=bpy.data.objects.new('Suitcase',None); bpy.context.scene.collection.objects.link(r)
    for o in L: m=T@o.matrix_world; o.parent=r; o.matrix_parent_inverse=Matrix(); o.matrix_basis=m
    for o in N:
        if o.type!='MESH': bpy.data.objects.remove(o)
    an(r,'suitcase')
    for n,sz,col in(('passport',(.088,.125,.005),(.30,.03,.05,1)),('key',(.054,.0856,.0012),(.75,.6,.38,1))):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=n; o.data.transform(Matrix.Diagonal((*sz,1))); m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=col; o.data.materials.append(m); D=an(o,n); V=D[:,7]; e=np.where(np.diff(V)!=0)[0]; f=o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves.new('hide_viewport')
        for x in[0]+[int(i)+1 for i in e]: q=f.keyframe_points.insert(x,float(V[x]<.5)); q.interpolation='CONSTANT'
def cast():
    for l,n,s in(('Arman','arman',3),('Dana','dana',4),('Guest 1','q1',8),('Guest 2','q2',8),('Previous guest','prev',4)): person(l,n,s)
    props(); S=bpy.context.scene; S.render.fps=30; S.frame_start=0; S.frame_end=int(json.load(open(O+'times.json'))['end']*30)
    for k,(a) in json.load(open(O+'times.json')).items():
        nm={'a1':'Episode 1: Arman speaks','d3':'Episode 2: room not ready','P1':'PAUSE 1','a6':'Episode 3','P2':'PAUSE 2','a11':'Episode 4','P3':'PAUSE 3','a15':'Ending'}.get(k)
        if nm: S.timeline_markers.new(nm,frame=int((a if np.isscalar(a) else a[0][0])*30))

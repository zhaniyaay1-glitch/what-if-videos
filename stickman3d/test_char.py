import bpy,sys,numpy as np,time
sys.path.insert(0,sys.path[0]); import char; from char import V; from rig import *
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; cache,out=sys.argv[1:3]
k=Stick(cache); J=char.rest(); k.set(J,V(0.01,0,1.43+.2),char.ypr(0,0,0),dict(char.NEUTRAL))
mesh('floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],mat('floor',(.55,.6,.62),.8))
def L(t,e,l,look,size=1.):
    d=bpy.data.lights.new('l',t); d.energy=e; o=bpy.data.objects.new('l',d); S.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(look)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    if t=='AREA': d.size=size
    else: d.angle=.1
L('SUN',3,(3,-3,5),(0,0,1)); L('AREA',90,(-2.2,1.6,2.6),(0,0,1.2)); 
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=next(n for n in W.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.6,.75,.95,1); bg.inputs[1].default_value=.7
c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.sensor_height=36; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o
R=S.render; R.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=16; S.cycles.use_denoising=True; S.view_settings.view_transform='Standard'; R.image_settings.file_format='PNG'
def shot(n,l,t,lens,w=480,h=640): c.lens=lens; o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); R.resolution_x,R.resolution_y=w,h; R.filepath=f'{out}_{n}.png'; bpy.ops.render.render(write_still=True)
shot('full',(4.2,-1.8,1.3),(0,0,.95),58); shot('hand',(1.2,-1.1,1.15),(0,-.47,.98),75)
F=dict(char.NEUTRAL); shot('neutral',(1.9,-.55,1.7),(0,0,1.6),100)
F.update(openL=1.27,openR=1.27,brL=.1,brR=.1,mo=.8,mw=.075,ms=0,bc=.02); k.set(J,V(.01,0,1.63),np.eye(3),F); shot('surprise',(1.9,-.55,1.7),(0,0,1.6),100)
F=dict(char.NEUTRAL); F.update(brL=.075,brR=-.03,btL=.15,btR=-.12,ms=-.35,mw=.085,mt=.12,mx=-.03,gx=.05,gy=.06); k.set(J,V(.01,0,1.63),char.ypr(0,-.1,.18),F); shot('confused',(1.9,-.55,1.7),(0,0,1.6),100)
F=dict(char.NEUTRAL); F.update(openL=.86,openR=.86,brL=.05,brR=.05,ms=1.1,mw=.17,mo=.35,cheek=1); k.set(J,V(.01,0,1.63),np.eye(3),F); shot('happy',(1.9,-.55,1.7),(0,0,1.6),100)

"""python render.py OUTDIR WIDTH SAMPLES FRAMES   FRAMES like 0-359 or 0-359:12 or 10,140,200"""
import bpy,sys,os,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix,Vector
import anim,env,char; from rig import *
out,wid,spp,fr=sys.argv[1:5]; cache=os.path.join(os.path.dirname(out.rstrip('/')),'body.npz'); os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; apple=env.build(anim.AR); st=Stick(cache)
def lamp(t,e,col,**k):
    d=bpy.data.lights.new(t,t); d.energy=e; d.color=col; [setattr(d,a,b) for a,b in k.items()]; o=bpy.data.objects.new(t,d); S.collection.objects.link(o); return o
def aim(o,l,t): o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
sun=lamp('SUN',4.4,(1,.86,.66),angle=.035); aim(sun,(6.5,-3.2,5.6),(0,0,0)); rim=lamp('AREA',85,(1,.88,.70),size=1.6); fill=lamp('AREA',16,(.72,.84,1),size=2.2)
cd=bpy.data.cameras.new('Cam'); cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cam=bpy.data.objects.new('Cam',cd); S.collection.objects.link(cam); S.camera=cam; cd.dof.use_dof=True
R=S.render; R.engine='CYCLES'; w=int(wid); R.resolution_x=w; R.resolution_y=w*16//9; R.use_persistent_data=True; R.image_settings.file_format='PNG'; R.image_settings.compression=30; R.fps=30
c=S.cycles; c.device='CPU'; c.samples=int(spp); c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.adaptive_min_samples=min(6,int(spp)); c.use_denoising=int(spp)>2; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=4; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False; c.seed=3
S.view_settings.view_transform='AgX'
for l in ('AgX - Medium High Contrast','Medium High Contrast'):
    try: S.view_settings.look=l; break
    except TypeError: pass
S.view_settings.exposure=.50
def upd(f):
    t=f/anim.FPS; J,HC,HR,F=anim.pose(t); st.set(J,HC,HR,F); p,r=anim.apple(t); M=Matrix.Identity(4)
    for i in range(3):
        for j in range(3): M[i][j]=r[i,j]
        M[i][3]=p[i]
    apple.matrix_world=M; l,tg,lens,fs,foc=anim.camera(t); aim(cam,l,tg); cd.lens=lens; cd.dof.aperture_fstop=fs; v=(Vector(tg)-Vector(l)).normalized(); cd.dof.focus_distance=(Vector(foc)-Vector(l)).dot(v)-.12
    c_=anim.px(t); aim(rim,(c_-1.9,1.75,2.5),(c_,0,1.25)); aim(fill,(c_+1.4,-2.8,1.9),(c_,0,1.1))
# helper lights touch only the character and the apple, never the set
only=bpy.data.collections.new('Actor'); [only.objects.link(o) for o in [st.body,st.head,apple]+list(st.f.values())+list(apple.children)]; rim.light_linking.receiver_collection=only; fill.light_linking.receiver_collection=only
c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
# cheaper light bounces: first bounce traced, the rest from ambient occlusion
S.render.use_simplify=True; c.use_fast_gi=True; c.fast_gi_method='REPLACE'; c.ao_bounces_render=1; S.world.light_settings.distance=6; S.world.light_settings.ao_factor=.72
c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.adaptive_min_samples=4; c.adaptive_threshold=.06
c.use_light_tree=False
if os.environ.get('ND'): c.use_denoising=False
fr_=[]
for q in fr.split(','):
    a,_,s=q.partition(':'); a,_,b=a.partition('-'); fr_+=list(range(int(a),int(b or a)+1,int(s or 1)))
t0=time.time()
for f in fr_:
    p=os.path.join(out,'f%04d.png'%f)
    if os.path.exists(p) and os.path.getsize(p)>1000: continue
    upd(f); R.filepath=os.path.join(out,'tmp.png'); bpy.ops.render.render(write_still=True); os.replace(R.filepath,p); print('FRAME',f,round(time.time()-t0,1),flush=True); t0=time.time()

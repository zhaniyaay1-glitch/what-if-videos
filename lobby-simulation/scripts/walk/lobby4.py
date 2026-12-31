exec(compile(open('/home/user/work/lobby/base.py').read(),'base.py','exec'))
import os
W='/home/user/work/'; ABO=W+'abo/glb/'; OBJ=W+'obj/glb/'
RU=random.Random(5)
# ---------- photo-based materials (UV in metres)
def tex(n,l,p,vec,colour=True,box=False):
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.image.colorspace_settings.name='sRGB' if colour else 'Non-Color'
    if box: t.projection='BOX'; t.projection_blend=.15
    l.new(vec,t.inputs[0]); return t
def tmat(name,diff,size=1.,nor=None,rough=None,tint=(1,1,1),sat=1.,gain=1.,r=(.3,.5),nstr=.5,coat=0,sheen=0,g='Z',box=False,spec=.5):
    m=mat(name,rough=r[0],coat=coat,sheen=sheen,spec=spec); n,l,b=nodes(m); m['g']=g
    if box: src=n.new('ShaderNodeNewGeometry').outputs['Position']
    else: u=n.new('ShaderNodeUVMap'); u.uv_map='UVMap'; src=u.outputs[0]
    mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size,)*3; l.new(src,mp.inputs[0]); v=mp.outputs[0]
    t=tex(n,l,diff,v,box=box); h=n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=gain; l.new(t.outputs[0],h.inputs['Color'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1; l.new(h.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); l.new(mx.outputs[2],b.inputs['Base Color'])
    if rough:
        q=tex(n,l,rough,v,False,box); mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=r[0]; mr.inputs['To Max'].default_value=r[1]; l.new(q.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],b.inputs['Roughness'])
    if nor:
        q=tex(n,l,nor,v,False,box); nm=n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=nstr; l.new(q.outputs[0],nm.inputs['Color']); l.new(nm.outputs[0],b.inputs['Normal'])
    return m
P=W+'ph/t/'; X=W+'tex/'
def ph(k): return dict(diff=P+k+'_diff.jpg',nor=P+k+'_nor_gl.jpg' if os.path.exists(P+k+'_nor_gl.jpg') else None,rough=P+k+'_rough.jpg')
WT=(.50,.40,.33)
M['walnut']=tmat('walnut',**ph('smoked_walnut_veneer'),size=1.6,tint=WT,r=(.30,.48),coat=.12,g='Z'); M['walnutx']=tmat('walnutx',**ph('smoked_walnut_veneer'),size=1.6,tint=WT,r=(.30,.48),coat=.12,g='X'); M['walnuty']=tmat('walnuty',**ph('smoked_walnut_veneer'),size=1.6,tint=WT,r=(.30,.48),coat=.12,g='Y')
M['ebony']=tmat('ebony',**ph('smoked_walnut_veneer'),size=1.6,tint=(.13,.10,.085),r=(.32,.5),g='Z')
M['portoro']=tmat('portoro',X+'st_marble_038_basecolor.jpg',1.5,r=(.09,.09),gain=1.25,g='X',spec=.55); M['crema']=tmat('crema',X+'acg_marble_020_basecolor.jpg',1.7,r=(.14,.14),gain=1.42,sat=.9,g='Z')
M['plaster']=tmat('plaster',P+'beige_wall_001_diff.jpg',1.1,P+'beige_wall_001_nor_gl.jpg',P+'beige_wall_001_rough.jpg',tint=(1.0,1.0,1.02),gain=1.42,sat=.62,r=(.7,.9),nstr=.35)
M['drape']=tmat('drape',P+'velour_velvet_diff.jpg',.9,P+'velour_velvet_nor_gl.jpg',None,sat=0,tint=(.62,.50,.38),gain=1.0,r=(.8,.8),sheen=.4,g='Z'); M['staffc']=tmat('staffc',X+'acg_carpet_011_basecolor.jpg',.8,sat=.12,tint=(.33,.32,.33),r=(.95,.95),g='X'); M['ropev']=mat('ropev',(.10,.008,.014),.7,sheen=.05); M['exitm']=mat('exit2',(.004,.03,.012),.5,emit=(.01,.34,.10),es=1.0)
M['steel']=mat('steel',(.62,.60,.57),.30,1); M['gold']=mat('gold',(.78,.60,.36),.22,1); M['off']=mat('off',(.88,.87,.84),.6); M['halo']=mat('halo',emit=(1,.76,.48),es=10); M['ring']=mat('ring',emit=(1,.83,.62),es=13); M['linen']=mat('linen',emit=(1,.74,.46),es=3.0); M['alab']=mat('alab',emit=(1,.80,.56),es=5.5)
M['scA']=mat('scA',emit=(1,1,1),es=1.05,img='scrA_m.png' if os.environ.get('MORNING') else 'scrA_n.png' if os.environ.get('NIGHT') else 'scrA.png',rough=.25); M['scB']=mat('scB',emit=(1,1,1),es=1.05,img='scrB_m.png' if os.environ.get('MORNING') else 'scrB_n.png' if os.environ.get('NIGHT') else 'scrB.png',rough=.25)
for k in range(3): M[f'bc{k}']=mat(f'bc{k}',rough=.3,img=f'broc{k}.png')
def sheer():
    m=bpy.data.materials.new('sheer'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; o=n['Material Output']; a=n.new('ShaderNodeBsdfTransparent'); b=n.new('ShaderNodeBsdfTranslucent'); c=n.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=c.inputs[0].default_value=(.86,.83,.77,1)
    x=n.new('ShaderNodeMixShader'); y=n.new('ShaderNodeMixShader'); x.inputs[0].default_value=.55; l.new(b.outputs[0],x.inputs[1]); l.new(c.outputs[0],x.inputs[2]); y.inputs[0].default_value=.62; l.new(a.outputs[0],y.inputs[1]); l.new(x.outputs[0],y.inputs[2]); l.new(y.outputs[0],o.inputs[0]); return m
def pane():
    m=bpy.data.materials.new('pane'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; o=n['Material Output']; a=n.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(.90,.93,.92,1); g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.0; f=n.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.52
    k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=1.6; k.use_clamp=True; l.new(f.outputs[0],k.inputs[0]); x=n.new('ShaderNodeMixShader'); l.new(k.outputs[0],x.inputs[0]); l.new(a.outputs[0],x.inputs[1]); l.new(g.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
M['sheer']=sheer(); M['pane']=pane()
def slabs():
    m=mat('slabs',rough=.12); n,l,b=nodes(m); S0=1.2; g=n.new('ShaderNodeNewGeometry').outputs['Position']
    ad=n.new('ShaderNodeVectorMath'); ad.inputs[1].default_value=(S0/2,0,0); l.new(g,ad.inputs[0]); dv=n.new('ShaderNodeVectorMath'); dv.operation='SCALE'; dv.inputs['Scale'].default_value=1/S0; l.new(ad.outputs[0],dv.inputs[0]); fl=n.new('ShaderNodeVectorMath'); fl.operation='FLOOR'; l.new(dv.outputs[0],fl.inputs[0])
    wn=n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='2D'; l.new(fl.outputs[0],wn.inputs['Vector']); of=n.new('ShaderNodeVectorMath'); of.operation='SCALE'; of.inputs['Scale'].default_value=9; l.new(wn.outputs['Color'],of.inputs[0])
    sc=n.new('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=1/2.1; l.new(g,sc.inputs[0]); v=n.new('ShaderNodeVectorMath'); l.new(sc.outputs[0],v.inputs[0]); l.new(of.outputs[0],v.inputs[1])
    t=tex(n,l,X+'acg_marble_004_basecolor.jpg',v.outputs[0]); hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.25; l.new(t.outputs[0],hs.inputs['Color'])
    mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.60; mr.inputs['To Max'].default_value=.70; l.new(wn.outputs['Value'],mr.inputs[0]); l.new(mr.outputs[0],hs.inputs['Value'])
    br=n.new('ShaderNodeTexBrick'); br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=S0; br.inputs['Row Height'].default_value=S0; br.inputs['Mortar Size'].default_value=.0016; br.inputs['Mortar Smooth'].default_value=.1; l.new(ad.outputs[0],br.inputs['Vector'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(br.outputs['Fac'],mx.inputs['Factor']); l.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.20,.17,.14,1); l.new(mx.outputs[2],b.inputs['Base Color'])
    ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.3; l.new(g,ns.inputs['Vector']); r2=n.new('ShaderNodeMapRange'); r2.inputs['To Min'].default_value=.08; r2.inputs['To Max'].default_value=.20; l.new(ns.outputs[0],r2.inputs[0]); l.new(r2.outputs[0],b.inputs['Roughness']); return m
M['slabs']=slabs()
# ---------- box with metric UVs along the material grain
_box=box
def uvm(o):
    me=o.data; mt=me.materials[0] if me.materials else None; g='XYZ'.index(mt.get('g','Z')) if mt else 2; uv=me.uv_layers.new(name='UVMap'); a,b=RU.random()*7,RU.random()*7
    for p in me.polygons:
        k=max(range(3),key=lambda i:abs(p.normal[i])); ax=[i for i in range(3) if i!=k]; u=g if g in ax else ax[0]; v=[i for i in ax if i!=u][0]
        for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(c[u]+a,c[v]+b)
    return o
def box(*a,**k): return uvm(_box(*a,**k))
MX=Matrix.Diagonal((-1,1,1,1))
def mirror(objs):
    out=[]
    for o in objs:
        d=o.copy(); COL.objects.link(d); d.matrix_world=MX@o.matrix_world; out.append(d)
    return out
def track(fn):
    pre=set(COL.objects); fn(); return [o for o in COL.objects if o not in pre]
def both(fn): return mirror(track(fn))
# ---------- imported models
CACHE={}
def asset(path):
    if path in CACHE: return CACHE[path]
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new=[o for o in bpy.data.objects if o not in pre]; bpy.context.view_layer.update(); L=[]
    for o in new:
        if o.type=='MESH': me=o.data.copy(); me.transform(o.matrix_world); L.append(me)
    for o in new: bpy.data.objects.remove(o)
    v=[p.co for me in L for p in me.vertices]; mn=[min(q[i] for q in v) for i in range(3)]; mx=[max(q[i] for q in v) for i in range(3)]
    CACHE[path]=(L,mn,mx); return CACHE[path]
def put(path,x,y,rz=0,z=0,h=None,w=None,d=None,name='asset',pre=None):
    L,mn,mx=asset(path); s=h/(mx[2]-mn[2]) if h else w/(mx[0]-mn[0]) if w else d/(mx[1]-mn[1]) if d else 1; out=[]
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(s,4)@(pre or Matrix())@Matrix.Translation((-(mn[0]+mx[0])/2,-(mn[1]+mx[1])/2,-mn[2]))
    for me in L: o=bpy.data.objects.new(name,me); COL.objects.link(o); o.matrix_world=T; o['occ']=1; out.append(o)
    return out
def desat(objs,sat=0,val=1):
    for o in objs:
        for m in o.data.materials:
            if not m or m.get('ds'): continue
            m['ds']=1; n,l=m.node_tree.nodes,m.node_tree.links; b=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
            if not b: continue
            for s in ('Base Color','Emission Color'):
                i=b.inputs[s]
                if i.is_linked: hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val; f=i.links[0].from_socket; l.new(f,hs.inputs['Color']); l.new(hs.outputs[0],i)
                else: c=i.default_value; g=.3*c[0]+.6*c[1]+.1*c[2]; i.default_value=tuple((g+(c[k]-g)*sat)*val for k in range(3))+(1,)
def rot_text(s,x,y,z,size,mt,rz=0,ext=.006,font='montserrat-0.4.2.tgz/package/600SemiBold/Montserrat_600SemiBold.ttf',sp=1.0):
    o=text(s,x,y,z,size,mt,rz,ext); o.data.font=bpy.data.fonts.load(W+'fonts/x_expo-google-fonts-'+font,check_existing=True); o.data.space_character=sp; return o
H=3.3
# ---------- floors and ceiling
box('floor',-9.4,9.4,-6,9.4,-.1,0,'slabs')
box('staffc',-1.93,3.2,-1.5,.80,0,.008,'staffc')
def band(x0,x1,y0,y1,w,mt,z=.0012,z0=-.01):
    for a in [(x0,x1,y0,y0+w),(x0,x1,y1-w,y1),(x0,x0+w,y0+w,y1-w),(x1-w,x1,y0+w,y1-w)]: box('band',*a,z0,z,mt)
band(-2.25,2.25,1.75,7.15,.14,'portoro')
box('ceil',-9.4,9.4,-6,9.4,H+.24,H+.4,'ceil')
for a in [(-9.4,-2.6,-6,9.4),(2.6,9.4,-6,9.4),(-2.6,2.6,-6,1.9),(-2.6,2.6,7.0,9.4)]: box('drop',*a,H,H+.26,'ceil')
for a in [(-2.6,2.6,1.9,1.98),(-2.6,2.6,6.92,7.0),(-2.6,-2.52,1.98,6.92),(2.52,2.6,1.98,6.92)]: box('lip',*a,H,H+.07,'off',.004)
for a in [(-2.5,2.5,1.985,2.0),(-2.5,2.5,6.90,6.915),(-2.515,-2.5,2.0,6.90),(2.5,2.515,2.0,6.90)]: box('cove',*a,H+.075,H+.10,'cove')
band(-2.74,2.74,1.76,7.14,.012,'gold',H+.01,H-.004)
# ---------- perimeter
def left_wall():
    box('w',-7.15,-7,1.45,2.7,0,H,'plaster');box('w',-7.15,-7,2.7,4.7,2.45,H,'plaster');box('w',-7.15,-7,4.7,8.5,0,H,'plaster')
    for a in [(-7.02,-6.96,2.58,2.70,0,2.57),(-7.02,-6.96,4.70,4.82,0,2.57),(-7.02,-6.96,2.70,4.70,2.45,2.57)]: box('jam',*a,'portoro',.004)
    box('sk',-7,-6.982,1.45,2.58,0,.12,'ebony',.003);box('sk',-7,-6.982,4.82,8.5,0,.12,'ebony',.003)
    # entrance wall: walnut panels with shadow gaps, art above the sofa
    box('w',-7.1,-2.0,8.56,8.7,0,H,'ebony')
    for i in range(4): x0=-6.98+i*1.215; box('pn',x0,x0+1.205,8.5,8.56,.12,H,'walnut',.003)
    box('w',-2.12,-2.0,8.46,8.62,0,H,'portoro',.004); box('sk',-7,-2.12,8.482,8.56,0,.115,'ebony')
both(left_wall)
# left: corridor, right: lift
box('cor',-9.4,-9.25,1.5,6,0,H,'plaster');box('corb',-9.3,-7.15,1.4,1.5,0,H,'plaster');box('corc',-9.3,-7.15,5.9,6,0,H,'plaster')
put(ABO+'B075Z99L7R.glb',-9.02,3.7,math.pi/2,w=1.4); put(ABO+'B075HWDTMM.glb',-9.0,3.35,z=.82,h=.30); put(ABO+'B075HWHVN6.glb',-9.235,3.75,math.pi/2,z=1.25,w=1.25)
box('lb',7.10,7.2,2.7,4.7,0,2.45,'portoro'); 
for y0,y1 in ((3.02,3.695),(3.705,4.38)): box('ld',7.06,7.10,y0,y1,.01,2.2,'steel',.002)
box('lf',7.03,7.10,2.96,3.02,0,2.26,'gold');box('lf',7.03,7.10,4.38,4.44,0,2.26,'gold');box('lf',7.03,7.10,2.96,4.44,2.2,2.26,'gold'); box('lp',7.08,7.10,4.53,4.61,1.05,1.32,'steel',.002); cyl('lpb',0,0,0,.004,.013,'halo'); q=bpy.data.objects['lpb']; q.matrix_world=Matrix.Translation((7.08,4.57,1.18))@Matrix.Rotation(-math.pi/2,4,'Y')
# back and window side
box('wB',-7.15,3.3,-5.15,-5,0,H,'plaster'); box('skb',-7,3.2,-5,-4.982,0,.12,'ebony',.003)
box('w',-7.15,-7,-5,-4.5,0,H,'plaster');box('w',-7.15,-7,-4.5,1.0,0,.32,'plaster');box('w',-7.15,-7,-4.5,1.0,2.86,H,'plaster');box('w',-7.15,-7,1.0,1.45,0,H,'plaster')
for y in (-4.5,-3.14,-1.77,-.41,.95): box('wm',-7.12,-7.04,y,y+.05,.32,2.86,'black',.004)
box('wm',-7.12,-7.04,-4.5,1.0,.32,.37,'black');box('wm',-7.12,-7.04,-4.5,1.0,2.81,2.86,'black'); quad('gl',[(-7.08,-4.5,.32),(-7.08,1.0,.32),(-7.08,1.0,2.86),(-7.08,-4.5,2.86)],'pane'); box('sill',-7.08,-6.90,-4.5,1.0,.30,.33,'crema',.004)
def curt(y0,y1,x,amp,n,mt,z1=3.02):
    N=n*12; K=5; vs=[];fs=[];uvs=[]; r=random.Random(int(y0*100)); ph0=[r.uniform(-.5,.5) for _ in range(n+2)]
    for i in range(N+1):
        t=i/N; y=y0+(y1-y0)*t; q=t*n
        for k in range(K+1):
            z=.02+(z1-.02)*k/K; a=amp*(1.15-.35*k/K); vs.append((x+a*math.sin(q*2*math.pi+ph0[int(q)]*(1-k/K)*.8)+.01*math.sin(q*5+k),y+.006*math.sin(k+q),z)); uvs.append((z,t*n*amp*5))
    for i in range(N):
        for k in range(K): b=i*(K+1)+k; fs.append((b,b+K+1,b+K+2,b+1))
    me=bpy.data.meshes.new('cu'); me.from_pydata(vs,[],fs); u=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices: u.data[li].uv=uvs[me.loops[li].vertex_index]
    return add('curt',me,mt,True,True)
for a in [(-4.9,-4.15),(-2.1,-1.45),(.55,1.35)]: curt(*a,-6.80,.05,8,'drape')
curt(-4.2,-2.05,-6.91,.026,20,'sheer');curt(-1.5,.6,-6.91,.026,20,'sheer'); box('rail',-6.95,-6.74,-5,1.4,3.02,3.06,'off',.004)
# entrance
for x in (-2.0,-1.02,-.04,.98,1.94): box('mul',x,x+(.06 if abs(x)!=.04 else .08),8.52,8.6,0,2.85,'black',.003)
for z in (0,2.24,2.79): box('mul',-2,2,8.52,8.6,z,z+.06,'black',.003)
quad('gl',[(-2,8.56,.05),(2,8.56,.05),(2,8.56,2.8),(-2,8.56,2.8)],'pane'); box('lint',-2,2,8.5,8.64,2.85,H,'walnutx')
both(lambda:(cyl('hnd',-.13,8.47,.75,1.65,.014,'gold',seg=20),box('hs',-.137,-.123,8.47,8.53,.85,.87,'gold'),box('hs',-.137,-.123,8.47,8.53,1.53,1.55,'gold')))
box('ext',-.26,.26,8.44,8.48,2.56,2.74,'exitm',.004); rot_text('ШЫҒУ',0,8.435,2.65,.105,'white',0,.001); box('mat',-1.5,1.5,7.3,8.4,0,.010,'blackm',.003); band(-1.53,1.53,7.27,8.43,.03,'gold',.011)
# ---------- four identical columns, mirrored about the centre line
def col(y,x=-2.95):
    box('plinth',x-.33,x+.33,y-.33,y+.33,0,.20,'portoro',.006); box('br',x-.285,x+.285,y-.285,y+.285,.20,.215,'gold')
    for k in range(3): z=.215+k*.975; box('col',x-.27,x+.27,y-.27,y+.27,z,z+.971,'crema',.008); box('cj',x-.262,x+.262,y-.262,y+.262,z+.965,z+.98,'ebony')
    box('br',x-.285,x+.285,y-.285,y+.285,3.138,3.153,'gold'); box('cap',x-.31,x+.31,y-.31,y+.31,3.153,H,'crema',.006)
    # sconce on the inner face: the columns face each other
    box('scb',x+.27,x+.285,y-.055,y+.055,1.70,2.40,'gold',.003); box('sca',x+.285,x+.335,y-.04,y+.04,1.76,2.34,'alab',.012,seg=3)
both(lambda:(col(3.2),col(5.7)))
# ---------- centre lane
def rug(k,x,y,rz,w): return put(ABO+k+'.glb',x,y,rz,z=.001,w=w,name='rug')
rug('B07HSL753S',0,3.6,math.pi/2,3.0)
def posts():
    for y in (2.35,3.6,4.85):
        x=-1.42; cyl('po',x,y,0,.012,.165,'gold',.160,seg=48); cyl('po',x,y,.012,.03,.16,'gold',.03,seg=48); cyl('po',x,y,.03,.93,.024,'gold',seg=28); cyl('po',x,y,.86,.90,.034,'gold',seg=28); ball('po',x,y,.965,.036,'gold',True)
    for y0,y1 in ((2.35,3.6),(3.6,4.85)):
        N=26;K=10;vs=[];fs=[]
        for i in range(N+1):
            t=i/N; y=y0+.034+(y1-y0-.068)*t; z=.88-.20*4*t*(1-t); sl=-.20*4*(1-2*t)/(y1-y0); nx=math.hypot(1,sl); r=.018 if .05<t<.95 else .021
            for j in range(K): a=2*math.pi*j/K; vs.append((-1.42+r*math.cos(a),y-r*math.sin(a)*sl/nx,z+r*math.sin(a)/nx))
        for i in range(N):
            for j in range(K): fs.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
        me=bpy.data.meshes.new('rope'); me.from_pydata(vs,[],fs); add('rope',me,'ropev',True,True)
both(posts)
def torus(cx,cy,cz,R,h,t,mt,inner):
    for (r0,r1,m) in ((R,R+t,mt),(R-.012,R,inner)):
        N=96; vs=[];fs=[]
        for i in range(N):
            a=2*math.pi*i/N
            for (r,z) in ((r0,-h/2),(r1,-h/2),(r1,h/2),(r0,h/2)): vs.append((cx+r*math.cos(a),cy+r*math.sin(a),cz+z))
        for i in range(N):
            for j in range(4): fs.append((i*4+j,i*4+(j+1)%4,((i+1)%N)*4+(j+1)%4,((i+1)%N)*4+j))
        me=bpy.data.meshes.new('tor'); me.from_pydata(vs,[],fs); me.update(); add('chand',me,m,True,False)
for R,z in ((.95,2.72),(.62,2.93),(.34,3.10)):
    torus(0,4.45,z,R,.045,.012,'gold','ring')
    for k in range(3): a=2*math.pi*k/3+.5; cyl('wire',(R+.006)*math.cos(a),4.45+(R+.006)*math.sin(a),z,H+.24,.0015,'black',seg=6)
# ---------- seating, mirrored either side of the entrance
def glow(x,y,z0,z1,r0,r1,e): cyl('shade',x,y,z0,z1,r0,'linen',r1,seg=48); l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=(1,.74,.46); l.shadow_soft_size=.1; o=bpy.data.objects.new('p',l); o.location=(x,y,z0-.06); COL.objects.link(o)
def lamp(x,y): put(ABO+'B07HK5HDPZ.glb',x,y); glow(x,y,1.18,1.505,.158,.155,16)
def seats():
    rug('B071J4VYGH',-4.7,6.75,0,3.0); put(ABO+'B07B4MF2N5.glb',-4.7,7.85,0); put(ABO+'B07QD9BBRW.glb',-4.7,6.55,.3,z=.008); put(ABO+'B072PZVYC2.glb',-6.05,6.45,math.radians(78)); 
    put(ABO+'B075HRFFTG.glb',-4.55,8.47,0,z=1.32,w=1.25); lamp(-6.25,7.9); put(OBJ+'1ab9bf841df04c07b1819be596327629.glb',-2.62,7.85,.6,h=1.62); put(ABO+'B075HR7KY9.glb',-4.55,6.5,z=.478,h=.26)
seat_l=track(seats)
for o in mirror([o for o in seat_l if o.type!='LIGHT']): pass
l=bpy.data.lights.new('p','POINT'); l.energy=16; l.color=(1,.74,.46); l.shadow_soft_size=.1; o=bpy.data.objects.new('p',l); o.location=(6.25,7.9,1.12); COL.objects.link(o)
both(lambda: put(OBJ+'ff00360145c444ef9b63ec27644e9a58.glb',-6.45,2.0,1.1,h=1.85))
both(lambda: put(OBJ+'be65b876e67e48e7a2085101c4d788ec.glb',-6.45,5.35,.4,h=1.75))
# ---------- lounge on the left (Arman sits here at the end)
CH=(-3.45,-1.95); FACE=math.atan2(1.15,1.0)
rug('B07QGG4CK1',-4.45,-1.55,math.radians(8),3.6)
put(ABO+'B07J2W39LG.glb',CH[0],CH[1],FACE+math.pi/2,w=.94,name='armchair'); put(ABO+'B07J2W39LG.glb',-5.95,-.55,math.radians(-28)+math.pi/2,w=.94); put(ABO+'B075X4N3FM.glb',-5.35,-3.2,math.radians(58)+math.pi/2)
put(ABO+'B07QD9BBRW.glb',-4.55,-1.35,.9,z=.012,w=.9); put(W+'../khronosgroup/gltf-sample-assets/Models/GlassVaseFlowers/glTF-Binary/GlassVaseFlowers.glb',-4.5,-1.3,.4,z=.44,h=.34); lamp(-3.75,-3.35); put(OBJ+'c2207e3e18ba454f8ceb43f208d0927c.glb',-6.35,-4.4,.5,h=1.7); put(OBJ+'be65b876e67e48e7a2085101c4d788ec.glb',-6.3,.9,2.2,h=1.6)
put(ABO+'B07HSM4J4Y.glb',-2.4,-4.965,math.pi,z=1.25,w=1.1); put(ABO+'B075Z99L7R.glb',-2.4,-4.74,math.pi,w=1.4); put(ABO+'B07HKGHTGF.glb',-2.85,-4.74,z=.82); glow(-2.85,-4.74,1.105,1.325,.158,.153,8); put(ABO+'B075HWDTMM.glb',-1.95,-4.74,z=.82,h=.28)
# ---------- reception back wall
box('back',-2.0,3.2,-1.66,-1.54,0,H,'ebony')
for x0,x1 in [(-1.99,-1.30),(-1.29,-.60),(2.05,2.62),(2.63,3.2)]: box('bp',x0,x1,-1.54,-1.50,0,H,'walnut',.003)
for i in range(13): x=-.585+i*.0; 
box('mp',-.57,2.02,-1.54,-1.485,.90,2.92,'crema',.004); box('bpt',-.59,2.04,-1.54,-1.50,2.92,H,'walnut',.003); box('bpb',-.59,2.04,-1.54,-1.50,0,.92,'walnut',.003); band_=[box('hl',-.585,2.035,-1.53,-1.515,2.915,2.935,'halo')]
rot_text('ҚАБЫЛДАУ',.725,-1.45,2.02,.25,'gold',math.pi,.014,sp=1.12); box('und',.30,1.15,-1.485,-1.478,1.76,1.768,'gold')
put(ABO+'B07B8PXTVL.glb' if False else ABO+'B075HR7KY9.glb',-1.55,-1.27,z=.90,h=.32)
ck=mat('clockf',rough=.35,img='clock_n.png' if os.environ.get('NIGHT') else 'clock.png'); 
def disc(cx,cy,cz,R,mt):
    N=64; me=bpy.data.meshes.new('disc'); me.from_pydata([(cx+R*math.cos(2*math.pi*i/N),cy,cz+R*math.sin(2*math.pi*i/N)) for i in range(N)],[],[tuple(range(N))]); uv=me.uv_layers.new(name='UVMap')
    for li,lp in enumerate(me.loops): c=me.vertices[lp.vertex_index].co; uv.data[li].uv=((-(c.x-cx))/(2*R)*.98+.5,(c.z-cz)/(2*R)*.98+.5)
    if me.polygons[0].normal.y<0: me.flip_normals()
    return add('disc',me,mt)
c0=cyl('ckr',0,0,0,.035,.215,'gold',seg=64); c0.matrix_world=Matrix.Translation((-1.295,-1.50,2.2))@Matrix.Rotation(-math.pi/2,4,'X'); disc(-1.295,-1.463,2.2,.200,ck)
box('cab',-1.98,2.05,-1.50,-1.06,.06,.86,'ebony'); box('cabt',-1.99,2.07,-1.50,-1.04,.86,.90,'portoro',.004)
for i in range(6): x=-1.97+i*.67; box('dr',x,x+.662,-1.06,-1.042,.09,.845,'walnut',.003); box('dh',x+.25,x+.41,-1.042,-1.022,.78,.79,'gold',.002)
for i,c in enumerate(['ebony','off','plastic','off','ebony','plastic']): box('fold',-.95+i*.052,-.95+i*.052+.048,-1.42,-1.14,.90,1.20,c,.003); box('fl',-.95+i*.052+.012,-.95+i*.052+.036,-1.141,-1.1385,1.02,1.12,'paper')
put(ABO+'B07HKGHTGF.glb',1.75,-1.27,z=.90); glow(1.75,-1.27,1.185,1.405,.158,.153,8); box('key',.35,.75,-1.40,-1.16,.90,.99,'walnutx',.004)
prn=put(OBJ+'d55f6fca7c3d45c883bbff770672970d.glb',2.72,-1.12,math.pi,h=1.12); desat(prn,.0)
# right wall with staff door, ends before the hall so the hall is symmetrical
box('w',3.2,3.34,-1.66,-1.0,0,H,'plaster');box('w',3.2,3.34,.05,1.33,0,H,'plaster');box('w',3.2,3.34,-1.0,.05,2.15,H,'plaster');box('w',3.2,7.15,1.33,1.45,0,H,'plaster'); box('sk',3.34,7,1.45,1.468,0,.12,'ebony',.003); box('sk',3.182,3.2,.11,1.468,0,.12,'ebony',.003)
for a in [(-1.06,-1.0,0,2.15),(.05,.11,0,2.15),(-1.06,.11,2.15,2.21)]: box('dj',3.17,3.37,*a,'ebony',.003)
box('w',5.0,5.12,-2.2,1.4,0,H,'plaster');box('w',3.34,5.1,-2.2,-2.08,0,H,'plaster'); put(ABO+'B073P6QSST.glb',4.985,-.47,-math.pi/2,z=1.4,w=.6) if os.path.exists(ABO+'B073P6QSST.glb') else None
box('pl',3.188,3.2,.17,.49,1.50,1.60,'gold',.002); rot_text('ҚЫЗМЕТКЕРЛЕРГЕ',3.187,.33,1.55,.028,'blackm',-math.pi/2,.0005)
put(ABO+'B075HRFFTG.glb',3.175,.93,-math.pi/2,z=1.25,w=.74)
both(lambda: put(ABO+'B075HWHVN6.glb',-6.965,6.7,math.pi/2,z=1.2,w=1.35))
# ---------- reception desk: high counter in the middle, two equal lower wings
def fluted(x0,x1,y,z0,z1):
    box('fb',x0,x1,y-.03,y-.012,z0,z1,'ebony'); n=round((x1-x0)/.045); p=(x1-x0)/n
    for i in range(n): box('fs',x0+i*p+.004,x0+(i+1)*p-.004,y-.014,y+.006,z0,z1,'walnut',.004)
fluted(-.72,.72,1.04,.10,1.06); box('kick',-.72,.72,1.0,1.03,0,.10,'gold',.002); box('ledl',-.70,.70,1.035,1.042,1.050,1.062,'halo')
box('ledge',-.74,.74,.76,1.08,1.065,1.105,'portoro',.005,seg=3); box('riser',-.72,.72,.80,.815,.92,1.066,'walnutx')
def wing(): 
    fluted(-1.98,-.72,1.25,.10,.88); box('kick',-1.98,-.72,1.21,1.24,0,.10,'gold',.002); box('wt',-2.01,-.70,.90,1.29,.885,.925,'portoro',.005,seg=3); box('chk',-.735,-.705,.80,1.255,0,.885,'walnuty'); box('chk2',-.735,-.705,.80,1.05,.925,1.066,'walnuty'); box('end',-2.0,-1.97,.90,1.255,0,.886,'walnuty'); box('ledw',-1.96,-.74,1.245,1.252,.868,.880,'halo')
both(wing)
# staff side: oiled walnut worktops
box('wtc',-.70,.70,.44,.80,.885,.92,'walnutx',.004); box('wtl',-2.0,-.70,.40,.905,.885,.92,'walnutx',.004); box('ret',-2.0,-1.42,-.50,.40,.885,.92,'walnuty',.004); box('rets',-2.0,-1.97,-.50,.90,0,.886,'walnuty'); box('retf',-2.0,-1.42,-.50,-.47,0,.886,'walnut')
box('modp',-.70,.72,.77,.80,0,.886,'walnut'); box('ped',-1.40,-.95,.48,.86,.04,.86,'ebony',.004); box('ped2',.22,.68,.48,.78,.04,.86,'ebony',.004)
for k in range(3): 
    for x0,x1 in((-1.39,-.96),(.23,.67)): box('dr',x0,x1,.462,.482,.06+k*.267,.06+k*.267+.258,'walnutx',.003); box('dh',(x0+x1)/2-.07,(x0+x1)/2+.07,.448,.462,.06+k*.267+.20,.06+k*.267+.21,'gold')
def monitor(x,y,rz,scr,w=.56,z0=.9202):
    o=put(OBJ+'5e384da966574a9a9a337d413dd37b9a.glb',x,y,rz,z=z0,w=w,name='mon'); desat(o,0,.8)
    L,mn,mx=asset(OBJ+'5e384da966574a9a9a337d413dd37b9a.glb'); s=w/(mx[0]-mn[0]); from mathutils.bvhtree import BVHTree
    cx,cy=(mn[0]+mx[0])/2,(mn[1]+mx[1])/2; ts=[]; 
    for me in L: ts.append(BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]))
    def hit(u,v):
        h=[t.ray_cast(Vector((cx+u,mn[1]-50,v)),Vector((0,1,0)))[0] for t in ts]; h=[q.y for q in h if q]; return min(h) if h else None
    zc=mn[2]+(mx[2]-mn[2])*.62; y0=hit(0,zc); hw=0
    while hit(hw+4,zc) is not None and abs(hit(hw+4,zc)-y0)<3: hw+=4
    zt=zc; zb=zc
    while hit(0,zt+4) is not None and abs(hit(0,zt+4)-y0)<3: zt+=4
    while hit(0,zb-4) is not None and abs(hit(0,zb-4)-y0)<3: zb-=4
    print('screen',round(hw*2*s,3),round((zt-zb)*s,3),flush=True)
    T=Matrix.Translation((x,y,z0))@Matrix.Rotation(rz,4,'Z'); q=lambda u,v:T@Vector((u*s,(y0-cy)*s-.0015,(v-mn[2])*s)); m_=2
    quad('ms',[q(-hw+m_,zb+m_),q(hw-m_,zb+m_),q(hw-m_,zt-m_),q(-hw+m_,zt-m_)],scr)
monitor(-1.00,.63,math.radians(57),'scA'); monitor(1.12,1.10,math.radians(-19),'scB',.52,.9255)
KB=OBJ+'04496fdafe5b4d1aaf60e2edf26f85ce.glb'; MS=OBJ+'b782768a5ec1453fb2587bd9d82aaf7e.glb'; TEL=OBJ+'6510ae6088d346649a27582764077d20.glb'
def kb(x,y,rz,z): desat(put(KB,x,y,rz+math.pi/2,z=z,d=.44),0,1)
kb(-.62,.56,math.radians(33),.921); kb(.98,.955,math.radians(-8),.926)
def mouse(x,y,rz,z): desat(put(MS,x,y,rz,z=z,d=.115),0,.8)
mouse(-.31,.60,math.radians(15),.921); mouse(1.27,.96,math.radians(-10),.926)
put(TEL,.42,.62,math.radians(-22),z=.921,w=.24); put(TEL,1.62,1.08,math.radians(-20),z=.926,w=.23)
box('pad',-.05,.10,.52,.73,.92,.931,'paper',.001,rot=.10); o=cyl('pen',0,0,-.07,.07,.0042,'black',seg=12); o.matrix_world=Matrix.Translation((.045,.62,.936))@Matrix.Rotation(.9,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
cyl('cup',-1.55,.55,.92,1.02,.038,'steel',.040); 
for i,a in enumerate((-.012,.010,.018)): o=cyl('pn',0,0,0,.15,.004,['gold','black','off'][i],seg=8); o.matrix_world=Matrix.Translation((-1.55+a*.6,.55,.93))@Matrix.Rotation(a*9,4,'Y')@Matrix.Rotation(.1-a*5,4,'X')
put(OBJ+'cc21b304c4bb4750bdde7a8fb538b116.glb',.52,.93,0,z=1.105,w=.092)
def broch():
    box('bs',-.66,-.36,.86,1.0,1.105,1.112,'steel',.002)
    for k in range(3):
        x=-.655+k*.1; quad('bq',[(x+.092,.965,1.113),(x,.965,1.113),(x,.915,1.245),(x+.092,.915,1.245)],f'bc{k}'); quad('bq',[(x,.895,1.113),(x+.092,.895,1.113),(x+.092,.9145,1.245),(x,.9145,1.245)],f'bc{2-k}')
broch()
both(lambda: put(ABO+'B075HWDTMM.glb',-1.83,1.09,z=.925,h=.27))
# ---------- lighting
def dl(x,y,p=70,ang=88): cyl('dlr',x,y,H-.004,H+.002,.058,'off',seg=40); cyl('dl',x,y,H-.007,H-.003,.040,'down',seg=32); spot(x,y,H-.03,p,ang,.8)
for x,y in [(3.6,2.2),(4.7,3.7),(4.7,5.4),(6.1,3.7),(3.7,7.6),(5.6,7.6),(6.2,6.0)]: dl(x,y); dl(-x,y)
for x,y in [(-3.0,.4),(-5.2,.5),(-3.0,-2.4),(-5.3,-2.3),(-4.2,-4.2),(-2.2,-4.2),(0,7.75)]: dl(x,y)
for x,y in [(-1.0,-.45),(.72,-.45),(2.4,-.35)]: dl(x,y,60,95)
for x in (-.5,.5): dl(x,1.45,42,76)
for x in (-1.35,1.35): dl(x,1.05,40,76)
def picl(x,y,tx,ty,p=26):
    l=bpy.data.lights.new('s','SPOT'); l.energy=p; l.spot_size=math.radians(46); l.spot_blend=.8; l.color=(1,.88,.72); l.shadow_soft_size=.04; o=bpy.data.objects.new('spot',l); o.location=(x,y,H-.04); o.rotation_euler=(Vector((tx,ty,1.7))-Vector((x,y,H-.04))).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o)
for s in (-1,1): picl(4.55*s,7.55,4.55*s,8.47)
picl(-2.4,-4.0,-2.4,-4.96); picl(.725,-.75,.725,-1.48,30)
for y in (-.4,): dl(4.2,y,45,95)
for y in (2.6,4.8): dl(-8.2,y,50,95)
area(0,4.45,H+.16,4.2,4.2,130); area(-4.6,-1.6,H-.05,3,3,55)
for s in (-1,1): area(4.8*s,4.8,H-.05,3,4,60)
# ---------- night outside
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n,l=w.node_tree.nodes,w.node_tree.links; e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(W+'ph/h/'+os.environ.get('ENVIMG','hansaplatz_1k.exr')); tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(float(os.environ.get('ENVROT','0')))); l.new(tc.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],e.inputs[0]); l.new(e.outputs[0],n['Background'].inputs[0]); n['Background'].inputs[1].default_value=float(os.environ.get('ENV','.35'))
c=bpy.data.cameras.new('c'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; cam=bpy.data.objects.new('cam',c); cam.location=(0,0,1.6); cam.rotation_euler=(math.pi/2,0,0); COL.objects.link(cam); S.camera=cam; c.clip_start=.02
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=8; cy.diffuse_bounces=4; cy.glossy_bounces=4; cy.transmission_bounces=6; cy.transparent_max_bounces=12; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=30; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02
S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='16'
args=sys.argv[1:]; mode=args[0] if args else 'none'
if os.environ.get('MORNING'):   # daylight: sun through the windows on the left, lamps lower and less yellow
    sun=bpy.data.lights.new('sun','SUN'); sun.energy=float(os.environ.get('SUN','5')); sun.angle=math.radians(1.2); sun.color=(1,.90,.76); so=bpy.data.objects.new('sun',sun); az,el=math.radians(float(os.environ.get('SAZ','28'))),math.radians(float(os.environ.get('SEL','27'))); so.rotation_euler=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),-math.sin(el))).to_track_quat('-Z','Y').to_euler(); COL.objects.link(so)
    for k,q in dict(linen=.35,ring=.75,alab=.6,halo=.8).items():
        for x in M[k].node_tree.nodes:
            if x.type=='BSDF_PRINCIPLED': x.inputs['Emission Strength'].default_value*=q
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type in('AREA','SPOT','POINT'): c0=o.data.color; o.data.color=(1,(c0[1]+.97)/2,(c0[2]+.92)/2); o.data.energy*=dict(AREA=.85,SPOT=.75,POINT=.35)[o.data.type]
    def sky(y,z,sy,sz,x,p,rot): l=bpy.data.lights.new('sky','AREA'); l.shape='RECTANGLE'; l.size=sy; l.size_y=sz; l.energy=p; l.color=(.86,.93,1); o=bpy.data.objects.new('sky',l); o.location=(x,y,z); o.rotation_euler=rot; COL.objects.link(o); o.visible_camera=False; o.visible_glossy=False
    sky(-1.75,1.6,5.2,2.5,-6.6,190,(0,-math.pi/2,0)); sky(0,0,3.9,2.7,0,0,(0,0,0)) if 0 else None
    dl=bpy.data.lights.new('sky2','AREA'); dl.shape='RECTANGLE'; dl.size=3.9; dl.size_y=2.6; dl.energy=150; dl.color=(.86,.93,1); do=bpy.data.objects.new('sky2',dl); do.location=(0,8.35,1.4); do.rotation_euler=(-math.pi/2,0,0); COL.objects.link(do); do.visible_camera=False; do.visible_glossy=False
if os.environ.get('NIGHT'):   # half past midnight: the ceiling light is turned down, table and wall lamps stay, a little blue comes in from the street
    G_=lambda k,d: float(os.environ.get(k,d))
    for k,q in dict(cove=G_('COVE',.16),down=.35,ring=G_('RING',.30),halo=.35,alab=G_('ALAB',.55),linen=1.05,shade=1.0,scA=.52,scB=.52,led=.8).items():
        for x in M[k].node_tree.nodes:
            if x.type=='BSDF_PRINCIPLED': x.inputs['Emission Strength'].default_value*=q
            if x.type=='EMISSION': x.inputs['Strength'].default_value*=q
    for o in bpy.data.objects:
        if o.type!='LIGHT': continue
        x,y=o.location.x,o.location.y; desk=abs(x)<2.6 and -.8<y<1.8; t=o.data.type
        o.data.energy*=(.95 if desk else .20) if t=='SPOT' else G_('AREA',.13) if t=='AREA' else 1.
        if t=='SPOT' and not desk: o.data.color=(1,.80,.58)
    def moon(loc,rot,a,b,p): l=bpy.data.lights.new('moon','AREA'); l.shape='RECTANGLE'; l.size=a; l.size_y=b; l.energy=p; l.color=(.42,.60,1); o=bpy.data.objects.new('moon',l); o.location=loc; o.rotation_euler=rot; COL.objects.link(o); o.visible_camera=False; o.visible_glossy=False
    moon((-6.6,-1.75,1.6),(0,-math.pi/2,0),5.2,2.5,G_('MOON',26)); moon((0,8.35,1.4),(-math.pi/2,0,0),3.9,2.6,G_('MOON',26)*.9)
def render(path,wd,h,spp,loc=(0,0,1.6)): cam.location=loc; S.render.resolution_x=wd; S.render.resolution_y=h; cy.samples=spp; S.render.filepath=path; bpy.ops.render.render(write_still=True)
if mode=='prev': S.render.threads_mode='FIXED'; S.render.threads=4; render(D+(args[2] if len(args)>2 else 'prev2.exr'),1280,640,int(args[1]))
if mode=='views':
    c.type='PERSP'; c.lens_unit='FOV'; cy.samples=int(args[1]); S.render.resolution_x=1000; S.render.resolution_y=700
    V=dict(front=(0,-8,84),left=(62,-14,80),leftback=(122,-10,75),back=(180,-5,88),right=(-60,-14,80),rightback=(-98,-6,75),down=(0,-58,90),mon=(55,-30,55))
    for nme in args[2].split(','):
        y,pi,f=V[nme]; cam.location=(0,0,1.6); cam.rotation_euler=(math.pi/2+math.radians(pi),0,math.radians(y)); c.angle=math.radians(f); S.render.filepath=D+'v_'+nme+'.exr'; bpy.ops.render.render(write_still=True)

if mode=='save':
    import tempfile
    td=tempfile.mkdtemp(); mxs=int(args[2])
    if len(args)>3:
        sys.path.insert(0,W+'lobby'); import people2; people2.cast(); S.sequence_editor_create(); q=S.sequence_editor.strips.new_sound('Sound',W+'act/out/preview.ogg',1,0); q.sound.pack(); S.sync_mode='AUDIO_SYNC'; S.frame_set(int(12*30))
        M['pane'].surface_render_method='BLENDED'
    for k,i in enumerate(list(bpy.data.images)):
        if i.users==0: bpy.data.images.remove(i); continue
        if i.source!='FILE' or not i.size[0]: continue
        if i.filepath.endswith('.exr'): i.pack(); continue
        big=max(i.size); f=min(1,(mxs if any(k in i.filepath for k in('walnut','marble','head_color','body_color','scr')) else mxs//2)/big); al=i.depth in(32,64) and i.alpha_mode!='NONE' and any(l.from_node.type=='TEX_IMAGE' and l.from_node.image==i and l.from_socket.name=='Alpha' for m in bpy.data.materials if m.node_tree for l in m.node_tree.links)
        if f<1: i.scale(int(i.size[0]*f),int(i.size[1]*f))
        p=f'{td}/{k}.'+('png' if al else 'jpg'); i.file_format='PNG' if al else 'JPEG'; cs=i.colorspace_settings.name; i.save(filepath=p,quality=88) if not al else i.save(filepath=p)
        if i.packed_file: i.unpack(method='REMOVE')
        i.filepath=p; i.reload(); i.colorspace_settings.name=cs; i.pack()
    c.type='PERSP'; c.lens_unit='FOV'; c.angle=math.radians(84); cam.rotation_euler=(math.radians(82),0,0)
    bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True); print('saved',len(bpy.data.objects),os.path.getsize(args[1])//10**6,'MB')

if mode=='check':
    # monitors must be clear of every counter part; mirrored items must match about x=0
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    def bv(o): me=o.data; return BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
    mons=[o for o in COL.objects if o.name.startswith('mon')]; cnt=[o for o in COL.objects if o.type=='MESH' and o.name.split('.')[0] in('ledge','riser','wt','chk','chk2','fs','fb','ledl','ledw')]
    bad=0
    for a in mons:
        A=bv(a)
        for b in cnt:
            n=len(A.overlap(bv(b)))
            if n: bad+=1; print('HIT',a.name,b.name,n)
    print('monitor parts',len(mons),'counter parts',len(cnt),'collisions',bad)
    for nm in('col','plinth','scb','po','rope'):
        P=sorted((round((o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8)).x,3),round((o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8)).y,3)) for o in COL.objects if o.name.split('.')[0]==nm)
        Q=sorted((round(-x,3),y) for x,y in P); print(nm,len(P),'mirror ok' if all(min(abs(x-a)+abs(y-b) for a,b in Q)<.004 for x,y in P) else 'NOT MIRRORED')
if mode=='depth':
    cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.max_bounces=0; cy.transparent_max_bounces=16; cy.pixel_filter_type='BOX'; cy.filter_width=.01; vl=S.view_layers[0]; vl.use_pass_position=True; vl.use_pass_normal=False; S.render.image_settings.file_format='OPEN_EXR_MULTILAYER' if hasattr(S.render.image_settings,'media_type')==False else 'OPEN_EXR'
    try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception as e: print(e)
    S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'; render(D+'depth.exr',int(args[1]),int(args[1])//2,1)
if mode=='probe':
    S.render.image_settings.color_depth='32'
    for n,l in dict(arman=(0,1.28,1.5),dana=(.95,.62,1.5),queue=(.92,2.85,1.5),wait=(-.75,2.7,1.5),lounge=(-3.1,-1.6,1.2),door=(2.6,-.45,1.5)).items(): render(D+f'pr_{n}.exr',256,128,int(args[1]),l)

if mode=='final': cy.adaptive_threshold=.012; S.render.threads_mode='FIXED'; S.render.threads=3; render(D+'final.exr',3840,1920,int(args[1]))
EXTRA=[(.40,.04,1.62),(-.40,.04,1.62),(0,.34,1.86),(0,-.22,1.22)]
if mode=='extra':
    cy.adaptive_threshold=.02; S.render.threads_mode='FIXED'; S.render.threads=4
    for i,l in enumerate(EXTRA): render(D+f'extra{i}.exr',1920,960,int(args[1]),l)
if mode=='extradepth':
    cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.max_bounces=0; cy.transparent_max_bounces=16; cy.pixel_filter_type='BOX'; cy.filter_width=.01; vl=S.view_layers[0]; vl.use_pass_position=True; vl.use_pass_normal=False
    try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception as e: print(e)
    S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'
    for i,l in enumerate(EXTRA): render(D+f'extrad{i}.exr',1920,960,1,l)

if mode=='front':  # the part of the room in front of the desk, twice as sharp: 7680 wide for the full circle
    cy.adaptive_threshold=.014; S.render.threads_mode='FIXED'; S.render.threads=4; r=S.render; r.use_border=True; r.use_crop_to_border=True
    r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.5-72/360,.5+72/360,.5-54/180,.5+30/180; render(D+'front.exr',7680,3840,int(args[1]))

if mode=='names':
    from collections import defaultdict
    q=defaultdict(list)
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE','EMPTY') and o.type!='EMPTY': b=[o.matrix_world@Vector(c) for c in o.bound_box]; q[o.name.split('.')[0]].append((min((v-Vector((0,0,1.6))).length for v in b),min(v.x for v in b),max(v.x for v in b),min(v.y for v in b),max(v.y for v in b),min(v.z for v in b),max(v.z for v in b)))
    for k,v in sorted(q.items(),key=lambda z:min(x[0] for x in z[1])): a=[min(x[1] for x in v),max(x[2] for x in v),min(x[3] for x in v),max(x[4] for x in v),min(x[5] for x in v),max(x[6] for x in v)]; print('OB',k,len(v),*(round(x,1) for x in a))
# the room behind things: objects are invisible to the camera only, so light and shadows stay as they are
if mode in('behind','behinddepth'):
    small={'po','rope','chand','wire','mon','ms','bq','bs','key','cup','pen','pad','fold','fl','ped'}; big={'asset','armchair','shade','col','cj','sca','scb','plinth','br','cap','ledge','chk','chk2','riser','modp','wt','wtl','wtc','fs','fb','kick','ledl','ledw','end','ret','retf','rets','dr','dh','ped','ped2'}
    def near(o): b=[o.matrix_world@Vector(c) for c in o.bound_box]; m=sum(b,Vector())/8; return math.hypot(m.x,m.y)<2.35
    def hide(k):
        n=0
        for o in bpy.data.objects:
            q=o.name.split('.')[0]; h=q in small or (q=='asset' and near(o)) or (k and q in big and (k==1 or q not in('asset','armchair','shade')))
            if h: o.visible_camera=False; n+=1
        print('hidden for the camera:',n,flush=True)
    r=S.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.14,.86,.15,.80; S.render.threads_mode='FIXED'; S.render.threads=4
    if mode=='behind': cy.adaptive_threshold=.02
    else:
        cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.max_bounces=0; cy.transparent_max_bounces=16; cy.pixel_filter_type='BOX'; cy.filter_width=.01; vl=S.view_layers[0]; vl.use_pass_position=True; vl.use_pass_normal=False
        try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
        except Exception as e: print(e)
        S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'
    for k in map(int,args[2].split(',')) if len(args)>2 else (0,1): hide(k); render(D+f"{'back' if mode=='behind' else 'backd'}{k}.exr",3200,1600,int(args[1]))

if mode=='lift':   # the lift with its doors open, seen from the same place: only the part of the full circle around it, twice as sharp as the full picture
    for o in list(bpy.data.objects):
        q=o.name.split('.')[0]
        if q=='ld': bpy.data.objects.remove(o)
    for o in list(bpy.data.objects):   # the dark panel behind the doors gets a hole
        if o.name.split('.')[0]=='lb': bpy.data.objects.remove(o)
    box('lb2',7.10,7.2,2.7,3.02,0,2.45,'portoro');box('lb2',7.10,7.2,4.38,4.7,0,2.45,'portoro');box('lb2',7.10,7.2,3.02,4.38,2.2,2.45,'portoro')
    X0,X1,Y0,Y1,Z=7.2,8.75,2.95,4.45,2.32
    box('lc',X0,X1,Y0-.03,Y0,0,Z,'walnut');box('lc',X0,X1,Y1,Y1+.03,0,Z,'walnut');box('lc',X1,X1+.03,Y0,Y1,0,Z,'walnut');box('lc',X0-.1,X1,Y0,Y1,-.03,.004,'portoro');box('lc',X0,X1,Y0,Y1,Z,Z+.03,'ceil')
    box('lcs',X1-.012,X1,Y0+.12,Y1-.12,.95,2.05,'steel',.003); box('lch',X1-.07,X1-.045,Y0+.15,Y1-.15,.86,.89,'gold',.004)   # a steel panel and a handrail on the back wall
    for y in(Y0+.04,Y1-.04): box('lch',X0+.15,X1-.1,min(y,y+(.03 if y<3.5 else -.03)),max(y,y+(.03 if y<3.5 else -.03)),.86,.89,'gold',.004)
    box('lsk',X1-.014,X1,Y0,Y1,0,.10,'steel');box('lsk',X0,X1,Y0,Y0+.014,0,.10,'steel');box('lsk',X0,X1,Y1-.014,Y1,0,.10,'steel'); box('sill2',7.03,7.2,3.02,4.38,-.004,.006,'steel')
    for o in bpy.data.objects:   # what stands between the student and the lift is left out of this picture (its light and shadow stay)
        if o.type=='MESH' and max((o.matrix_world@Vector(c)).x for c in o.bound_box)<7.02 and min((o.matrix_world@Vector(c)).x for c in o.bound_box)>.5: o.visible_camera=False
    for n in('w','sk'):
        for o in bpy.data.objects:
            if o.name.split('.')[0]==n: b=[o.matrix_world@Vector(c) for c in o.bound_box]; o.visible_camera=not(min(v.x for v in b)>2.5 and max(v.y for v in b)<2.6)
    ld=bpy.data.lights.new('cab','AREA'); ld.shape='RECTANGLE'; ld.size=1.0; ld.size_y=.9; ld.energy=float(os.environ.get('CAB','26')); ld.color=(1,.90,.76); lo=bpy.data.objects.new('cab',ld); S.collection.objects.link(lo); lo.location=((X0+X1)/2,(Y0+Y1)/2,Z-.02)
    r=S.render; r.use_border=True; r.use_crop_to_border=True; b=(.650,.698,.430,.537); r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b; S.render.threads_mode='FIXED'; S.render.threads=4; cy.adaptive_threshold=.012; O=W+('lobby/n/' if os.environ.get('NIGHT') else D); render(O+'lift.exr',int(args[2]) if len(args)>2 else 7680,int(args[2])//2 if len(args)>2 else 3840,int(args[1])); print('LIFT DONE',flush=True)

if mode in('morning','night'):   # every picture of the case, one after the other; what exists already is skipped
    import time as _t; O=W+('lobby/n/' if mode=='night' else 'lobby/m/'); os.makedirs(O,exist_ok=True); S.render.threads_mode='FIXED'; S.render.threads=4; r=S.render
    def one(name,fn):
        if os.path.exists(O+name+'.exr'): print('have',name,flush=True); return
        t=_t.time(); fn(O+name+'_part.exr'); os.replace(O+name+'_part.exr',O+name+'.exr'); print('done',name,round((_t.time()-t)/60,1),'min',flush=True)
    def area(b): r.use_border=bool(b); r.use_crop_to_border=bool(b); 
    def bord(a,b,c_,d): r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a,b,c_,d
    def probe(l):
        def f(p): S.render.image_settings.color_depth='32'; render(p,256,128,64,l); S.render.image_settings.color_depth='16'
        return f
    cy.adaptive_threshold=.02
    for n,l in dict(arman=(0,1.28,1.5),dana=(.95,.62,1.5),queue=(-.7,1.5,1.5),lounge=(-3.1,-1.6,1.2)).items(): one('pr_'+n,probe(l))
    def front(p): area(1); bord(.5-72/360,.5+72/360,.5-54/180,.5+30/180); cy.adaptive_threshold=.018; render(p,7680,3840,64); area(0); cy.adaptive_threshold=.02
    one('front',front); one('plate',lambda p:render(p,3840,1920,72))
    for i,l in enumerate(EXTRA): one(f'extra{i}',lambda p,l=l:render(p,1920,960,56,l))
    small={'po','rope','chand','wire','mon','ms','bq','bs','key','cup','pen','pad','fold','fl','ped'}; big={'asset','armchair','shade','col','cj','sca','scb','plinth','br','cap','ledge','chk','chk2','riser','modp','wt','wtl','wtc','fs','fb','kick','ledl','ledw','end','ret','retf','rets','dr','dh','ped','ped2'}
    def near(o): b=[o.matrix_world@Vector(c) for c in o.bound_box]; m=sum(b,Vector())/8; return math.hypot(m.x,m.y)<2.35
    def hide(k):
        for o in bpy.data.objects:
            q=o.name.split('.')[0]
            if q in small or (q=='asset' and near(o)) or (k and q in big and (k==1 or q not in('asset','armchair','shade'))): o.visible_camera=False
    def back(k):
        def f(p): hide(k); area(1); bord(.14,.86,.15,.80); render(p,3200,1600,56); area(0)
        return f
    for k in(0,2,1): one(f'back{k}',back(k))
    print('ALL DONE',flush=True)

if mode=='walktest':   # how few samples are enough: a part of the picture from the desk, to compare with the finished one
    import time as _t; S.render.threads_mode='FIXED'; S.render.threads=4; r=S.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.36,.62,.36,.60
    for n,th in((16,.05),(28,.03)): cy.adaptive_threshold=th; t=_t.time(); render(D+f'wt{n}.exr',3840,1920,n); print('WT',n,round(_t.time()-t,1),'s',flush=True)

if mode=='mesh':   # the whole room for walking: every object thinned by how large it looks from the nearest place where the student may stand
    import numpy as np,json,time as _t; from mathutils import Vector as V3
    t0=_t.time(); spots=[V3(p+(1.6,)) for p in((0,0),(2.6,1),(0,2.5),(0,6.3),(-2.1,4),(2.1,4),(-4.4,4.4),(4.4,4.4),(-3.6,.9),(-4.6,.2),(-2.8,-3.1),(-3.6,6.9),(3.6,6.9),(-6,3.6),(6,3.6),(4.6,2.1),(-4.6,2.1),(1,-.5),(-1,-.5))]
    VV=[];II=[];info=[];nv=0;before=0; dg=bpy.context.evaluated_depsgraph_get()
    for o in list(bpy.data.objects):
        if o.type not in('MESH','CURVE','FONT','SURFACE') or o.hide_render: continue
        bb=[o.matrix_world@V3(b) for b in o.bound_box]; c0=sum(bb,V3())/8; r=max((b-c0).length for b in bb); lo=V3([min(b[i] for b in bb) for i in range(3)]); hi=V3([max(b[i] for b in bb) for i in range(3)])
        if lo.y>8.75 or hi.y<-5.2 or lo.x>9.3: continue
        near=max(.6,min((V3([min(max(p[i],lo[i]),hi[i]) for i in range(3)])-p).length for p in spots)); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=sum(max(0,len(p.vertices)-2) for p in me.polygons) if len(me.polygons)<300000 else len(me.loops)-2*len(me.polygons); before+=n
        if n==0: continue
        want=max(250,8500*min(1.5,r/near)); me.transform(o.matrix_world)
        if n>want*1.3:
            q=bpy.data.objects.new('q',me); S.collection.objects.link(q); m=q.modifiers.new('d','DECIMATE'); m.ratio=want/n; m.use_collapse_triangulate=True; q.update_tag(); bpy.context.view_layer.update(); d2=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(q.evaluated_get(d2)); bpy.data.objects.remove(q)
        me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); i=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',i)
        VV.append(np.stack([v[:,0],v[:,2],-v[:,1]],1)); II.append(i+nv); info.append([o.name,len(i)//3,n,round(r,2),round(near,2)]); nv+=len(v)
    VV=np.concatenate(VV); II=np.concatenate(II).astype(np.uint32); VV.astype('<f4').tofile(W+'walk/v.f32'); II.tofile(W+'walk/i.u32'); json.dump(info,open(W+'walk/info.json','w')); print('MESH before',before,'after',len(II)//3,'verts',len(VV),round(_t.time()-t0),'s',flush=True)

# the pictures for walking: places (x, y) of the camera, chosen by walk/pick.py; what exists already is skipped
WALK=[(-3.7,2.05),(0,6.4),(-2.95,-3.2),(4.55,4.3),(-4.5,5.0),(0,2.7),(2.45,.45),(-5.1,.35),(3.75,6.7),(-3.75,6.9)]; WALK=[(x,y,1.6) for x,y in WALK]+[(2.05,-.7,1.1),(-.95,-.7,1.1)]   # the last two are small and low: they only fill what is hidden under the desk
if mode in('walk','walkdepth'):
    import time as _t; ROOM='n' if os.environ.get('NIGHT') else 'm' if os.environ.get('MORNING') else 'e'; O=W+'walk/'+ROOM+'/'; os.makedirs(O,exist_ok=True); r=S.render; r.threads_mode='FIXED'; r.threads=4; r.use_persistent_data=True
    box('w',-1.2,-1.08,-5,-1.66,0,H,'plaster'); box('sk',-1.218,-1.2,-5,-1.66,0,.12,'ebony',.003)   # behind the reception wall the hotel ends here
    if mode=='walk':
        spp=int(args[1]); cy.adaptive_threshold=float(args[2])
        for i,(x,y,z) in enumerate(WALK):
            p=O+f'w{i}.exr'
            if os.path.exists(p) or len(args)>3 and str(i) not in args[3].split(','): continue
            t=_t.time(); part=O+f'part{os.getpid()}.exr'; render(part,*((3840,1920) if z==1.6 else (1920,960)),spp,(x,y,z)); os.replace(part,p); print('done',ROOM,i,round((_t.time()-t)/60,1),'min',flush=True)
        print('ALL DONE',ROOM,flush=True)
    else:
        cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.max_bounces=0; cy.transparent_max_bounces=16; cy.pixel_filter_type='BOX'; cy.filter_width=.01; vl=S.view_layers[0]; vl.use_pass_position=True; vl.use_pass_normal=False
        try: r.image_settings.media_type='MULTI_LAYER_IMAGE'
        except Exception as e: print(e)
        r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='32'
        [render(O+f'd{i}.exr',1920,960,1,(x,y,z)) for i,(x,y,z) in enumerate(WALK) if not os.path.exists(O+f'd{i}.exr')]
        print('DEPTH DONE',flush=True)

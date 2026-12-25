"""Stylised park: paved path, apple tree, grass, bench, lamps, fence, bushes, houses, soft sky."""
import bpy, numpy as np, math
from rig import mat, mesh, bsdf
RG=np.random.default_rng(11)
def noise_mix(m,c1,c2,scale,bump=0,bscale=None,detail=4):
    t=m.node_tree; b=bsdf(m); tc=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[1].position=.35,.68; e[0].color,e[1].color=(*c1,1),(*c2,1)
    t.links.new(tc.outputs['Object'],n.inputs['Vector']); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump:
        q=t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=bscale or scale*6; q.inputs['Detail'].default_value=3; p=t.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.02; t.links.new(tc.outputs['Object'],q.inputs['Vector']); t.links.new(q.outputs[0],p.inputs['Height']); t.links.new(p.outputs[0],b.inputs['Normal'])
    return m
def tubeG(P,R,n=14):
    P=np.asarray(P,float); R=np.broadcast_to(R,len(P)); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); a=np.cross(t,[.31,.2,.93]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(t,a); k=np.linspace(0,2*np.pi,n,endpoint=False)
    V=(P[:,None]+R[:,None,None]*(a[:,None]*np.cos(k)[None,:,None]+b[:,None]*np.sin(k)[None,:,None])).reshape(-1,3); i=np.arange(len(P)-1)[:,None]*n; j=np.arange(n)[None]; jj=(j+1)%n; return V,np.stack([i+j,i+jj,i+n+jj,i+n+j],-1).reshape(-1,4)
def bez(a,b,c,n=14): t=np.linspace(0,1,n)[:,None]; return (1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c)
class Geo:
    def __init__(s): s.V=[];s.F=[];s.n=0
    def add(s,V,F): s.V.append(V); s.F.append(F+s.n); s.n+=len(V)
    def make(s,n,m,smooth=True): return mesh(n,np.concatenate(s.V),np.concatenate(s.F),m,smooth)
def box(l,sz,m,bev=.015,rz=0,ry=0,rx=0,name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=(rx,ry,rz)); o=bpy.context.object; o.name=name; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
    if bev: k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=2; k.limit_method='ANGLE'
    return o
def ico(l,s,m,sub=3,rough=0,seed=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=l); o=bpy.context.object; o.scale=s; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if rough: P=np.array([v.co[:] for v in o.data.vertices]); g=np.random.default_rng(seed); w=sum(np.sin(P@g.normal(0,2.4,3)+g.uniform(0,6)) for _ in range(5))/5; o.data.vertices.foreach_set('co',(P*(1+rough*w[:,None])).ravel())
    return o
def leaves(C,R,n,size,seed=1,squash=.8):
    """n folded leaves on the shells of the balls (C,R)."""
    g=np.random.default_rng(seed); C=np.asarray(C,float); R=np.asarray(R,float); k=g.choice(len(C),n,p=R**2/np.sum(R**2)); d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); p=C[k]+d*(R[k]*g.uniform(.80,1.08,n))[:,None]*np.array([1,1,squash])
    nn=d+g.normal(0,.45,(n,3))+[0,0,.35]; nn/=np.linalg.norm(nn,axis=1,keepdims=True); u=np.cross(nn,g.normal(size=(n,3))); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(nn,u); s=(size*g.uniform(.7,1.25,n))[:,None]
    V=np.stack([p-u*s,p+v*s*.5+nn*s*.16,p+u*s,p-v*s*.5+nn*s*.16],1).reshape(-1,3); i=np.arange(n)[:,None]*4; F=np.concatenate([i+[0,1,2],i+[0,2,3]],1).reshape(-1,3); return V,F
def leafmesh(name,V,F,mats,seed=0):
    o=mesh(name,V,F,mats,False); g=np.random.default_rng(seed); o.data.polygons.foreach_set('material_index',np.repeat(g.integers(0,len(mats),len(F)//2),2).astype(np.int32)); return o
def link(o,l,s=1,rz=0):
    q=bpy.data.objects.new(o.name+'_i',o.data); bpy.context.scene.collection.objects.link(q); q.location=l; q.scale=(s,)*3 if np.isscalar(s) else s; q.rotation_euler=(0,0,rz); return q
def leafmat(n,c): 
    m=mat(n,c,.55,.3); b=bsdf(m); t=m.node_tree; tr=t.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(c[0]*1.7+.03,min(c[1]*1.5,1),c[2]*.8,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.32; out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); t.links.new(b.outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0]); return m
def applegeo():
    a=np.linspace(0,2*np.pi,32,endpoint=False); b=np.linspace(0,np.pi,20); A,B=np.meshgrid(a,b); r=1-.10*np.exp(-(B/.38)**2)*2.6-.05*np.exp(-((np.pi-B)/.35)**2)*2; r*=1+.018*np.cos(5*A)*np.sin(B/2)**4; w=1.04-.10*(B/np.pi)
    V=np.stack([r*np.sin(B)*np.cos(A)*w,r*np.sin(B)*np.sin(A)*w,r*np.cos(B)*.95],-1).reshape(-1,3); i=np.arange(19)[:,None]*32; j=np.arange(32)[None]; jj=(j+1)%32; return V,np.stack([i+j,i+32+j,i+32+jj,i+jj],-1).reshape(-1,4)
def make_apple(r,red,stem,leaf):
    V,F=applegeo(); o=mesh('Apple',V*r,F,red); s=mesh('Stem',*tubeG(bez((0,0,.62*r),(0,.02*r,1.0*r),(.16*r,.1*r,1.32*r),8),np.linspace(.055,.075,8)*r,8),stem); s.parent=o
    u=np.linspace(0,1,9); w=np.sin(np.pi*u**.8)*.24; P=[]
    for i,x in enumerate(u):
        for k in(-1,0,1): P.append((.08*r+x*.85*r,k*w[i]*r+.05*r,1.08*r+.30*r*np.sin(x*2.2)+abs(k)*.06*r))
    l=mesh('AppleLeaf',np.array(P),[(i*3+k,i*3+k+1,i*3+k+4,i*3+k+3) for i in range(8) for k in(0,1)],leaf); l.parent=o; return o
def build(apple_r):
    S=bpy.context.scene; G=[leafmat('leaf%d'%i,c) for i,c in enumerate([(.045,.21,.025),(.085,.30,.03),(.16,.40,.04),(.27,.46,.05)])]; dark=mat('leafcore',(.018,.085,.012),.9,.1)
    bark=noise_mix(mat('bark',(.2,.1,.05),.9,.2),(.10,.05,.026),(.24,.135,.075),5,.9,16); wood=noise_mix(mat('wood',(.5,.25,.1),.55,.3),(.36,.15,.055),(.50,.24,.10),3,.25,30); iron=mat('iron',(.022,.035,.034),.4,.5); white=mat('paint',(.78,.76,.70),.55,.3)
    grass=noise_mix(mat('ground',(.1,.3,.05),.95,.1),(.055,.17,.022),(.115,.27,.035),.9,.5,40); stone=noise_mix(mat('curb',(.5,.5,.48),.8,.3),(.42,.40,.36),(.60,.57,.51),4,.35,40)
    red=noise_mix(mat('apple',(.6,.02,.02),.22,.5),(.50,.012,.012),(.70,.05,.02),6); stem=mat('stem',(.10,.05,.02),.8)
    # ground with soft hills
    n=90; g=np.linspace(-1,1,n); X,Y=np.meshgrid(np.sign(g)*np.abs(g)**1.6*70,np.sign(g)*np.abs(g)**1.6*70,indexing='ij'); d=np.clip((np.abs(Y)-9)/25,0,1)**1.4+np.clip((np.abs(X)-14)/30,0,1)**1.4*(np.abs(Y)>1.5); Z=d*(2.6+1.6*np.sin(X*.11+1)*np.cos(Y*.09)); i=np.arange(n-1)[:,None]*n+np.arange(n-1)[None]; i=i.ravel(); mesh('Ground',np.stack([X,Y,Z-.004],-1).reshape(-1,3),np.stack([i,i+n,i+n+1,i+1],1),grass)
    # path of worn slabs and curb stones
    slab=[noise_mix(mat('slab%d'%k,(.6,.5,.4),.82,.25),c,tuple(x*1.22 for x in c),3.5,.4,45) for k,c in enumerate([(.47,.375,.275),(.53,.435,.33),(.41,.33,.25)])]
    for row,y in enumerate((-.62,-.0,.62)):
        x=-15.+row*.33
        while x<15:
            w=RG.uniform(.72,1.12); box((x+w/2,y,-.028+RG.uniform(-.003,.003)),(w-.022,.598,.06),slab[RG.integers(3)],.012,RG.uniform(-.004,.004)); x+=w
    box((0,0,-.03),(31,1.86,.03),dark,0)
    for y in(-1.0,1.0):
        x=-15.
        while x<15: w=RG.uniform(.5,.75); box((x+w/2,y,.012),(w-.014,.125,.10+RG.uniform(-.006,.008)),stone,.022,RG.uniform(-.01,.01)); x+=w
    # grass blades in tufts
    N=150000; k=9000; tx=np.where(RG.random(k)<.72,RG.uniform(-9,6,k),RG.uniform(-15,12,k)); ty=np.where(RG.random(k)<.42,-1.09-RG.random(k)**1.4*2.6,1.09+RG.random(k)**1.35*6.5); q=RG.integers(0,k,N); x=tx[q]+RG.normal(0,.055,N); y=ty[q]+RG.normal(0,.055,N); ok=np.abs(y)>1.07; x,y=x[ok],y[ok]; N=len(x); a=RG.uniform(0,6.283,N); h=RG.uniform(.045,.115,N)*(1+.5*RG.random(k)[q][ok]); w=RG.uniform(.005,.0085,N); lx,ly=RG.normal(0,.35,N)*h,RG.normal(0,.35,N)*h
    B=np.stack([np.stack([x-np.cos(a)*w,y-np.sin(a)*w,0*x],-1),np.stack([x+np.cos(a)*w,y+np.sin(a)*w,0*x],-1),np.stack([x+lx,y+ly,h],-1)],1).reshape(-1,3); o=mesh('Grass',B,np.arange(3*N).reshape(-1,3),G,False); o.data.polygons.foreach_set('material_index',RG.choice(4,N,p=[.28,.38,.24,.10]).astype(np.int32))
    # flowers
    pet=[mat('petal%d'%i,c,.6,.3) for i,c in enumerate([(.85,.83,.76),(.86,.42,.03),(.70,.10,.22),(.33,.20,.68)])]; geo=[Geo() for _ in pet]; mid=Geo(); st=Geo()
    for c in range(34):
        cx,cy,m=RG.uniform(-8,5),RG.choice([-1,1])*RG.uniform(1.25,2.5),RG.integers(4)
        for _ in range(RG.integers(4,9)):
            p=np.array([cx+RG.normal(0,.13),cy+RG.normal(0,.10),RG.uniform(.13,.23)]); st.add(*tubeG(np.array([[p[0],p[1],0],[p[0]+.004,p[1],p[2]/2],p]),.0035,5)); r=RG.uniform(.019,.028); tl=RG.normal(0,.35,2)
            for j in range(6):
                b=j*1.0472; u=np.array([np.cos(b),np.sin(b),.25+tl[0]*np.cos(b)+tl[1]*np.sin(b)]); v=np.array([-np.sin(b),np.cos(b),0]); geo[m].add(np.array([p,p+u*r*.7+v*r*.42,p+u*r*1.35,p+u*r*.7-v*r*.42]),np.array([[0,1,2,3]]))
            z=np.array([[0,0,1],[1,0,0],[0,1,0],[-1,0,0],[0,-1,0]])*r*.36; mid.add(p+z,np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,1]]))
    for i,q in enumerate(geo): q.make('Petals%d'%i,pet[i])
    mid.make('Mid',pet[1]); st.make('FStems',G[1])
    # apple tree with a bough over the path
    T=Geo(); T.add(*tubeG(bez((1.15,2.05,-.1),(1.0,2.0,1.0),(1.12,1.85,2.3),18),np.interp(np.linspace(0,1,18),[0,.08,.3,1],[.34,.23,.165,.125]),20))
    for e,m_,r0 in (((.50,-.15,3.12),(1.0,1.0,3.05),.085),((-.35,2.1,3.6),(.7,2.1,3.0),.08),((2.5,1.6,3.7),(1.7,1.6,3.0),.08),((1.4,3.2,3.9),(1.2,2.4,3.2),.075),((1.1,1.6,4.4),(1.1,1.7,3.4),.08),((1.9,.3,3.5),(1.5,1.0,3.2),.06)): T.add(*tubeG(bez((1.12,1.87,2.15),m_,e,16),np.linspace(r0,.018,16),12))
    T.make('AppleTree',bark); C=[(.55,.12,3.42),(1.15,.75,3.65),(-.2,1.9,3.75),(.35,1.2,3.95),(2.35,1.6,3.85),(1.4,3.0,4.0),(1.1,1.7,4.55),(1.9,.55,3.75),(.4,2.7,4.1),(2.2,2.5,4.2)]; R=[.55,.68,.72,.75,.72,.78,.85,.55,.7,.7]
    leafmesh('Canopy',*leaves(C,R,30000,.062,3),G,1)
    for c,r in zip(C,R): ico(c,(r*.80,r*.80,r*.62),dark,2,.1)
    A=make_apple(apple_r,red,stem,G[2])
    for x,y,z,s in ((.20,.02,2.98,.95),(.95,.0,3.02,1.),(1.35,.35,3.05,.9),(.62,.62,2.97,.9),(-.45,1.5,3.2,1.),(.1,1.0,3.35,1.),(1.9,.2,3.3,.95),(2.4,1.0,3.35,1.),(.55,-.35,3.32,.9),(1.75,1.0,3.15,1.),(-.75,1.9,3.5,1.),(2.9,1.6,3.6,1.)):
        for q in [A]+list(A.children):
            i=link(q,(x,y,z),s,x*9)
    # shared trees and bushes
    c2=[(0,0,3.3),(.75,.2,2.8),(-.7,.3,2.9),(.15,-.7,2.8),(-.1,.7,3.0),(.3,.1,4.05),(-.35,-.25,3.8)]; r2=[.95,.72,.70,.68,.72,.72,.66]; tc=leafmesh('TreeLeaves',*leaves(c2,r2,9000,.105,5),G,2); core=Geo(); tk=mesh('TreeTrunk',*tubeG(bez((0,0,-.3),(.05,0,1.2),(0,.05,2.9),12),np.interp(np.linspace(0,1,12),[0,.12,1],[.27,.17,.10]),14),bark)
    cores=[ico(np.array(c),(r*.84,r*.84,r*.68),dark,2,.1) for c,r in zip(c2,r2)]
    bl=leafmesh('BushLeaves',*leaves([(0,0,.34),(.42,.08,.28),(-.40,.05,.29),(.1,-.2,.24)],[.42,.32,.33,.30],3800,.047,8),G[:3],3); bc=[ico(c,(r*.86,r*.86,r*.70),dark,2,.1) for c,r in zip([(0,0,.34),(.42,.08,.28),(-.40,.05,.29),(.1,-.2,.24)],[.42,.32,.33,.30])]
    def put(parts,l,s,rz):
        for p in parts:
            c=np.array(p.location)*s; ca,sa=math.cos(rz),math.sin(rz); q=link(p,(l[0]+c[0]*ca-c[1]*sa,l[1]+c[0]*sa+c[1]*ca,l[2]+c[2]),tuple(np.array(p.scale)*s),rz)
    for x,y,s,z in ((-6.2,3.0,1.0,0),(-10.5,2.7,1.15,0),(-3.4,6.4,1.25,0),(4.6,4.6,1.1,0),(8.2,2.9,1.1,0),(-8.4,7.6,1.4,.0),(.8,8.4,1.4,0),(-13.5,5.4,1.5,0),(-9.0,-3.4,1.15,0),(-13.0,-3.0,1.2,0),(-17.5,3.0,1.5,.2),(-18.5,-2.8,1.5,.2),(5.5,10.5,1.6,.2),(-6.0,12.5,1.8,.6),(-14,11,1.8,.6),(-1.5,15,1.9,1.0),(11,8,1.6,.2),(-23,1.9,1.9,.6),(-24,-1.8,1.9,.6),(-28,5.5,2.2,1.),(-28,-5.5,2.2,1.)): put([tc,tk]+cores,(x,y,z-.02),s,x*1.7)
    for x,y,s in ((-7.6,1.75,1.),(-5.1,2.3,1.15),(-.75,2.55,1.1),(2.55,2.4,1.2),(3.6,1.75,.9),(-9.3,1.8,1.1),(-11.6,1.75,1.2),(-6.4,-2.0,.95),(-10.2,-1.95,1.1),(-13.8,1.9,1.3),(-13.6,-1.9,1.2),(-2.0,4.7,1.3),(5.8,2.1,1.2),(-15.6,-1.8,1.3)): put([bl]+bc,(x,y,0),s,x*2.1)
    for o in [tc,tk,bl]+cores+bc: o.location=(0,0,-60)
    # bench, lamps, bin, fence
    bx,by=-2.75,1.62
    for k in range(4): box((bx,by-.17+k*.115,.455),(1.55,.095,.036),wood,.01)
    for k in range(3): box((bx,by+.29+k*.028,.60+k*.125),(1.55,.032,.098),wood,.01,0,0,-.22)
    I=Geo()
    for s in(-.64,.64):
        I.add(*tubeG(bez((bx+s,by-.20,0),(bx+s,by-.24,.3),(bx+s,by-.16,.43),8),.021,10)); I.add(*tubeG(bez((bx+s,by+.36,0),(bx+s,by+.20,.42),(bx+s,by+.40,.93),12),.021,10)); I.add(*tubeG(np.array([[bx+s,by-.18,.43],[bx+s,by+.05,.43],[bx+s,by+.27,.43]]),.018,8)); I.add(*tubeG(bez((bx+s,by-.20,.43),(bx+s,by-.32,.72),(bx+s,by+.32,.67),12),.018,10))
    I.make('BenchIron',iron); glow=mat('lampglass',(1,.86,.60),.25,.5,0,.9)
    for x,y in((-4.35,1.36),(-9.1,1.36),(3.05,1.36),(-14,1.36),(-6.7,-1.36),(-11.6,-1.36)):
        L=Geo(); L.add(*tubeG(np.array([[x,y,z] for z in(0,.05,.10,.42,.46,.5,1.5,2.55,2.6,2.66)]),np.array([.11,.11,.062,.055,.07,.036,.030,.026,.055,.055]),16)); L.add(*tubeG(np.array([[x,y,z] for z in(2.97,2.99,3.07,3.12,3.18)]),np.array([.17,.17,.08,.03,.012]),18)); L.make('Lamp',iron); mesh('LampGlass',*tubeG(np.array([[x,y,z] for z in(2.65,2.67,2.8,2.95,2.975)]),np.array([.06,.09,.135,.145,.10]),18),glow)
    x=-15.
    while x<9:
        if not(.2<x<2): box((x,3.45,.42),(.075,.075,.86),white,.012)
        x+=1.35
    for z in(.32,.66): box((-3.0,3.42,z),(24.5,.035,.085),white,.008)
    for k in range(10): x,y=RG.uniform(-9,5),RG.choice([-1,1])*RG.uniform(1.25,1.8); r=RG.uniform(.045,.12); ico((x,y,r*.3),(r*1.25,r,r*.75),stone,2,.22,k)
    # houses far away
    plaster=[noise_mix(mat('wall%d'%i,c,.9,.2),c,tuple(v*1.12 for v in c),2) for i,c in enumerate([(.62,.38,.22),(.58,.56,.48),(.32,.45,.50)])]; tile=noise_mix(mat('tile',(.4,.1,.06),.8,.2),(.30,.07,.04),(.42,.12,.06),4); win=mat('win',(.10,.17,.24),.12,.6)
    for k,(x,y,z,s) in enumerate(((-11.5,15.5,.5,1.5),(3.5,17,1.1,1.6),(-3.5,21,1.8,1.7),(11,15,.9,1.5),(-31,1.8,1.0,1.5))):
        w,dp,h=3.4*s,3.0*s,2.5*s; box((x,y,z+h/2-2),(w,dp,h+4),plaster[k%3],.03)
        for e in(-1,1): box((x+e*w*.27,y,z+h+w*.20),(w*.72,dp*1.12,.12*s),tile,.03,0,e*.68)
        q=Geo(); q.add(np.array([[x-w/2,y-dp/2+.01,z+h-.02],[x+w/2,y-dp/2+.01,z+h-.02],[x,y-dp/2+.01,z+h+w*.41]]),np.array([[0,1,2]])); q.make('Gable',plaster[k%3],False)
        for e in(-.27,.27): box((x+e*w,y-dp/2-.02,z+h*.58),(.62*s,.08,.85*s),white,.02); box((x+e*w,y-dp/2-.06,z+h*.58),(.48*s,.05,.71*s),win,.01)
    # sky
    W=bpy.data.worlds.new('Sky'); S.world=W
    if not W.node_tree: W.use_nodes=True
    t=W.node_tree; bg=next(x for x in t.nodes if x.type=='BACKGROUND'); tc_=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.86,.80,.68,1); e[1].color=(.09,.27,.62,1); e[1].position=.62; k=e.new(.16); k.color=(.42,.62,.84,1)
    mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,2.6); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.3; nz.inputs['Detail'].default_value=6; cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.50; cr.color_ramp.elements[1].position=.68; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; ci=[i for i in mx.inputs if i.type=='RGBA']; ci[1].default_value=(1.05,1.0,.93,1)
    t.links.new(tc_.outputs['Generated'],sx.inputs[0]); t.links.new(sx.outputs['Z'],r.inputs[0]); t.links.new(tc_.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],nz.inputs['Vector']); t.links.new(nz.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],mx.inputs[0]); t.links.new(r.outputs[0],ci[0]); t.links.new([o for o in mx.outputs if o.type=='RGBA'][0],bg.inputs[0]); bg.inputs[1].default_value=.95
    return A

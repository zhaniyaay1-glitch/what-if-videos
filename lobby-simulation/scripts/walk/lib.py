# the walking model of the lobby: welded mesh, rays, floor map. three.js axes: x right, y up, z towards the back wall (blender y = -z)
import numpy as np,json,trimesh
W='/home/user/work/walk/'
def raw():
    V=np.fromfile(W+'v.f32','<f4').reshape(-1,3); I=np.fromfile(W+'i.u32','<u4').reshape(-1,3); return V,I
def weld():
    V,I=raw(); q=np.round(V*3000).astype(np.int64); k=(q[:,0]+40000)*(1<<40)+(q[:,1]+40000)*(1<<20)+(q[:,2]+40000); u,ix,inv=np.unique(k,return_index=True,return_inverse=True); Q=q[ix]; J=inv[I]; ob=np.concatenate([np.full(t,i) for i,(n,t,*_) in enumerate(json.load(open(W+'info.json')))])
    ok=(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2]); return Q/3000.,J[ok],ob[ok]
def rayer(V,I):
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    return RayMeshIntersector(trimesh.Trimesh(V,I,process=False))

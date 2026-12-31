import sys; sys.path.insert(0,'/home/user/work/walk'); from lib import *; from scipy import ndimage as nd; from PIL import Image,ImageDraw
V,I,ob=weld(); info=json.load(open(W+'info.json')); print('welded',len(V),len(I))
R=40; X0,Y0=-9.5,-5.5; nx,ny=int(19*R),int(14.5*R); g=np.zeros((ny,nx),bool)   # 2.5 cm; blender axes
P=V[I]; P=np.stack([P[...,0],-P[...,2],P[...,1]],-1); lo,hi=P[...,2].min(1),P[...,2].max(1); m=(hi>.10)&(lo<1.75); T=P[m]
rs=np.random.RandomState(1); a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; k=np.minimum(4000,np.ceil(a*6000)+3).astype(int); t=np.repeat(np.arange(len(T)),k); r=rs.rand(len(t),2); s=np.sqrt(r[:,0]); q=(1-s)[:,None]*T[t,0]+(s*(1-r[:,1]))[:,None]*T[t,1]+(s*r[:,1])[:,None]*T[t,2]
q=q[(q[:,2]>.10)&(q[:,2]<1.75)]; ix=((q[:,0]-X0)*R).astype(int); iy=((q[:,1]-Y0)*R).astype(int); ok=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny); cnt=np.zeros((ny,nx)); np.add.at(cnt,(iy[ok],ix[ok]),1); g=cnt>0
def wall(x0,y0,x1,y1): g[int((y0-Y0)*R):int((y1-Y0)*R)+1,int((x0-X0)*R):int((x1-X0)*R)+1]=1
wall(-6.75,2.6,-6.65,4.8)   # the corridor on the left is only looked into
wall(-3.8,-5,-3.7,-3.4); wall(-7.1,-2.6,-6.3,-2.5)   # behind the sofa there is nothing to do
wall(3.2,-1.1,3.3,.2)     # the staff door
wall(-2.0,8.2,2.0,8.3)    # the street
wall(-1.25,-5,-1.15,-1.6)  # behind the reception wall there is nothing to see
wall(-9.5,-5.1,9.5,-5.0)
g=nd.binary_closing(np.pad(g,4),iterations=3)[4:-4,4:-4]|g
lab,n=nd.label(~g); fill=lab!=lab[int((0-Y0)*R),int((0-X0)*R)]
sd=nd.distance_transform_edt(~fill)/R; ins=nd.distance_transform_edt(fill)/R; sd=np.where(fill,-ins,sd); np.save(W+'sdf.npy',sd.astype(np.float32))
free=sd>.21; lab,n=nd.label(free); me=lab==lab[int((0-Y0)*R),int((0-X0)*R)]; np.save(W+'free.npy',me); print('walkable',me.sum()/R/R,'m2')
im=np.zeros((ny,nx,3),np.uint8); im[g]=(200,200,200); im[me]=(40,110,60); im[free&~me]=(110,60,40); im=Image.fromarray(im[::-1]); im.resize((nx*2,ny*2)).save(W+'floor.png')

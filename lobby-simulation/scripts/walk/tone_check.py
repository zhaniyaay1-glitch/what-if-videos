# do the walking pictures have the same tone as the picture at the desk? Compares the same surfaces seen by both. Arguments: room e|m|n, picture numbers
import gzip,numpy as np,json,sys; from PIL import Image
K=sys.argv[1]; W='/home/user/work/game/web/'; O=W+'data/walk/'; J=json.load(open(O+'walk.json'))['places']; plate=json.load(open(W+'data/'+{'e':'','m':'ring/','n':'noise/'}[K]+'room.json'))['plate']
c=np.load('/tmp/claude-0/s/930610329952/scratchpad/cover.npz'); S,N,sure=c['S'],c['N'],c['sure']
def look(f,C,S): p=np.asarray(Image.open(f).convert('RGB').resize((1920,960),Image.BOX),np.float32); d=S-np.array(C); l=np.linalg.norm(d,axis=1); d/=l[:,None]; return p[np.clip(((.5-np.arcsin(d[:,1])/np.pi)*960).astype(int),0,959),np.clip(((np.arctan2(d[:,0],-d[:,2])/(2*np.pi)+.5)*1920).astype(int),0,1919)]
for i in map(int,sys.argv[2:]):
    m=(sure[0]>.9)&(sure[i+1]>.9); a=look(W+plate,[0,1.6,0],S[m]); b=look(O+f'{K}/w{i}.webp',J[i],S[m]); up=np.abs(N[m][:,1])<.3   # walls and furniture, not the shiny floor
    print(K,i,'points',m.sum(),'desk',np.median(a[up],0).round(1),'walking',np.median(b[up],0).round(1),'middle difference',np.median(b[up]-a[up],0).round(1),'| all',np.median(b-a,0).round(1))

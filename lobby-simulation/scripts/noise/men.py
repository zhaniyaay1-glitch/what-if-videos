# Асхат: a tired father in a plain grey T-shirt (no print, no tattoo), shadows under the eyes, stubble. Нұрлан: the festive neighbour in a light blue shirt
import numpy as np,shutil,os; from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
R='/home/user/work/rend/chars/'
def op(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)/255
def sv(a,p): Image.fromarray((np.clip(a,0,1)*255).round().astype(np.uint8)).save(p)
def grid(a): h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]; return x/w,y/h
def fill(a,m,s=24):   # paints over a place with its surroundings, keeping a little cloth grain
    ix=edt(m,return_distances=False,return_indices=True); b=a[ix[0],ix[1]]; w=gf((~m).astype(float),s)+1e-4; c=np.stack([gf(a[...,k]*~m,s)/w for k in range(3)],-1); e=gf(m.astype(float),3)[...,None]; e=np.maximum(e,m[...,None]); g=np.random.RandomState(1).randn(*m.shape); g=gf(g,.8); g=(g/g.std()*.012)[...,None]; return a*(1-e)+(c+g*c.mean()*2)*e
S,O=R+'Male_Adult_09/',R+'Askhat/'; shutil.rmtree(O,ignore_errors=True); shutil.copytree(S,O)
a=op(S+'body_color.png'); x,y=grid(a)
pr=((x>.445)&(x<.580)&(y>.540)&(y<.672))|((x>.530)&(x<.625)&(y>.772)&(y<.832)); a=fill(a,pr,70)
# the tattoo on one forearm: the skin of the other forearm, mirrored, only there
tt=(x>.085)&(x<.128)&(y>.735)&(y<.832); mir=a[:,::-1]; e=gf(tt.astype(float),9)[...,None]; e=np.clip(e*1.6,0,1)
loc=lambda q:np.stack([gf(q[...,k],60) for k in range(3)],-1); a=a*(1-e)+(mir*(loc(np.where(tt[...,None],mir,a))/np.maximum(loc(mir),.02)))*e
L=a.mean(2); mx,mn=a.max(2),a.min(2)
shirt=((x>.325)&(x<.675)&(y<.845))|((y>.425)&(y<.585)&((x<.318)|(x>.682))); dark=np.clip((.30-L)/.06,0,1)*np.clip((.14-(mx-mn))/.04,0,1); m=gf((shirt*dark),1.2)
rel=np.clip((L+.02)/(gf(L*dark,30)/np.maximum(gf(dark.astype(float),30),.05)+.02),.4,1.9)**.75; me=np.random.RandomState(5).randn(*L.shape); me=gf(me,(2.2,.7)); me/=me.std()
col=np.array([.315,.335,.375]); a=a*(1-m[...,None])+(col*(rel*(1+.055*me))[...,None])*m[...,None]
je=(y<.462)&((x<.302)|(x>.698)); jm=gf(je.astype(float)*(1-m),1.5)[...,None]; g=a.mean(2,keepdims=True); a=a*(1-jm)+((a*.55+g*.45)*np.array([.62,.66,.76]))*jm; sv(a,O+'body_color.png')
h=op(S+'head_color.png'); X,Y=grid(h); skin=np.clip((h.mean(2)-.33)/.08,0,1)*np.clip((h[...,0]-h[...,2]-.05)/.06,0,1)*(Y<.76)
q=np.zeros(X.shape)
for s in(-1,1):   # shadows and small bags under the eyes (the eyes stand at .43 and .57)
    cx=.5+s*.0705; q+=np.exp(-((X-cx)/.034)**2-((Y-.3125)/.0125)**2)*.95+np.exp(-((X-cx+s*.026)/.013)**2-((Y-.300)/.015)**2)*.5
q=np.clip(q,0,1)*skin; h=h*(1-q[...,None]*np.array([.21,.27,.22]))
rs=np.random.RandomState(3); st=rs.rand(*X.shape); st=gf((st>.965).astype(float),(1.0,.6)); st/=st.max(); jaw=np.exp(-((X-.5)/.125)**4)*np.clip((Y-.375)/.03,0,1)*np.clip((.515-Y)/.035,0,1); up=np.exp(-((X-.5)/.055)**4)*np.exp(-((Y-.377)/.010)**2); side=np.exp(-((np.abs(X-.5)-.150)/.03)**2)*np.clip((Y-.33)/.05,0,1)*np.clip((.45-Y)/.05,0,1)
lip=np.exp(-((X-.5)/.060)**4)*np.exp(-((Y-.408)/.019)**4); b=np.clip(np.maximum.reduce([jaw*.85,up,side*.45])*(1-lip),0,1)*skin; h=h*(1-(b*(.17+.62*st))[...,None]*np.array([.92,1,1.])); sv(h,O+'head_color.png')
S,O=R+'Business_Male_06/',R+'Nurlan/'; shutil.rmtree(O,ignore_errors=True); shutil.copytree(S,O)
a=op(S+'body_color.png'); x,y=grid(a); L=a.mean(2); mx,mn=a.max(2),a.min(2); sh=np.clip((L-.30)/.08,0,1)*np.clip((.10-(mx-mn))/.04,0,1)*(((x>.31)&(x<.69)&(y<.82))|((y>.42)&(y<.845)&((x<.32)|(x>.68)))); sh=gf(sh,.8)[...,None]
c=np.array([.545,.690,.900])*(L[...,None]**1.25); a=a*(1-sh)+c*sh; tr=((y<.45)&((x<.31)|(x>.69))); t=gf(tr.astype(float),1)[...,None]; a=a*(1-t)+(a*1.15+np.array([.012,.014,.026]))*t; sv(a,O+'body_color.png')
h=op(S+'head_color.png'); X,Y=grid(h); sv(h,O+'head_color.png'); print('ok',h.shape)

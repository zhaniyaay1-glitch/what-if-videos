# Гүлнар: the uniform in quiet burgundy, a face of about 55 (folds, fine lines, bags under the eyes) and grey in the hair
import numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as gf
S='/home/user/work/rend/chars/Medical_Female_01/'; O='/home/user/work/rend/chars/Gulnar/'
a=np.asarray(Image.open(S+'body_color.png').convert('RGB')).astype(float)/255; h,w,_=a.shape; y,x=np.mgrid[0:h,0:w]; x=x/w; y=y/h; mx,mn=a.max(2),a.min(2); white=np.clip((mn-.42)/.12,0,1)*np.clip((.16-(mx-mn))/.05,0,1); blue=np.clip((a[...,2]-a[...,0]-.05)/.05,0,1); L=a.mean(2)
trou=((y>.585)&((x<.30)|(x>.70))); shoe=(y<.29)&((x<.335)|(x>.665)); tun=~trou&~shoe; o=a.copy()
for mask,col,gain in((tun,(.385,.135,.165),1.10),(trou,(.135,.125,.13),1.2),(shoe,(.14,.125,.12),1.2)): m=(white*mask)[...,None]; o=o*(1-m)+np.clip(np.array(col)*(L[...,None]**1.35)*gain,0,1)*m
b=blue[...,None]; o=o*(1-b)+np.clip(np.array((.90,.84,.74))*(L[...,None]*1.7),0,1)*b; Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(O+'body_color.png')
im=Image.open(S+'head_color.png').convert('RGB'); q=np.asarray(im).astype(float)/255; h,w,_=q.shape; K=2; G=np.zeros((h,w))
def line(P,width,deep,soft):   # a groove along a smooth curve; P in parts of the picture
    global G
    P=np.array(P,float); t=np.linspace(0,1,len(P)); c=np.polyfit(t,P,min(3,len(P)-1)); tt=np.linspace(0,1,90); C=np.stack([np.polyval(c[:,0],tt),np.polyval(c[:,1],tt)],1); m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m)
    for i in range(89): z=np.sin(np.pi*min(1,max(0,(i+3)/95)))**.6; d.line([tuple(C[i]*[w,h]),tuple(C[i+1]*[w,h])],fill=int(255*z),width=max(1,int(width*w)))
    G=np.maximum(G,(.55*gf(np.asarray(m).astype(float)/255,soft*1.5*w)+.6*gf(np.asarray(m).astype(float)/255,soft*3.2*w))*deep*FADE_)
rs=np.random.RandomState(2); FADE_=1.
for s in(-1,1):
    X=lambda v:.5+s*v
    line([(X(.036),.352),(X(.052),.372),(X(.064),.398),(X(.068),.428)],.0032,1.15,.0022)      # from the nose to the corner of the mouth
    line([(X(.056),.426),(X(.060),.441),(X(.058),.456)],.0025,.35,.0026)                        # below the corner of the mouth
    line([(X(.037),.300),(X(.058),.3105),(X(.080),.309),(X(.096),.299)],.0026,.85,.0020)       # bag under the eye
    line([(X(.034),.294),(X(.055),.3015),(X(.078),.301)],.0016,.45,.0012)
    for k,(dy,ln) in enumerate(((-.010,.026),(.000,.032),(.010,.028),(.018,.020))): line([(X(.104),.283+dy*.5),(X(.104+ln*.5),.283+dy*1.05),(X(.104+ln),.283+dy*1.9)],.0013,.42,.0011)   # corners of the eyes
    line([(X(.011),.262),(X(.0125),.248),(X(.011),.236)],.0017,.34,.0016)                       # between the brows
    
    for k in range(4): line([(X(.012+.012*k),.3945),(X(.012+.0125*k),.4015)],.0010,.38,.0008)   # above the lip
for k,(yy,dp) in enumerate(((.198,.26),(.212,.38),(.227,.30))): line([(.415+.006*k,yy+.004),(.46,yy-.002),(.50,yy+.001),(.54,yy-.002),(.585-.006*k,yy+.004)],.0015,dp,.0012)
for yy in(.545,.575): line([(.36,yy-.012),(.44,yy+.002),(.50,yy+.006),(.56,yy+.002),(.64,yy-.012)],.0020,.45,.0018)
l=q.mean(2); Y,Xx=np.mgrid[0:h,0:w]; Xx=Xx/w; Y=Y/h
side=gf(G,.004*w)-G*.0; q=q*(1-.26*G[...,None]*np.array([.80,1.05,1.1]))*(1+.05*np.clip(side-G,0,1)[...,None])
spots=np.zeros((h,w))
for _ in range(26): cx,cy,r=rs.uniform(.34,.66),rs.uniform(.20,.46),rs.uniform(.0012,.0034); spots+=np.exp(-(((Xx-cx)**2+(Y-cy)**2)/r**2))*rs.uniform(.25,.7)
skin=np.clip((l-.38)/.1,0,1); q=q*(1-.12*np.clip(spots,0,1)[...,None]*skin[...,None]*np.array([.7,1,1.2])); m=q.mean(2,keepdims=True); q=q*(1-.10*skin[...,None])+m*.10*skin[...,None]
hair=np.clip((.30-l)/.10,0,1)*((Y<.50)|((Y>.66)&(Xx>.12))); st=gf(rs.randn(h,w),(9,1.1)); st=st/st.std(); st2=gf(rs.randn(h,w),(22,2.6)); st2/=st2.std(); temple=np.exp(-((np.abs(Xx-.5)-.23)/.10)**2)*np.exp(-((Y-.22)/.17)**2); g=(hair*np.clip((st+.45*st2-.35)/.9,0,1)*(.34+.66*temple)*.62)[...,None]; q=q*(1-g)+np.array([.60,.585,.56])*g; Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8)).save(O+'head_color.png')
# the same folds in the surface, so that the light catches them
n=Image.open(S+'head_normal.png').convert('RGB'); nw,nh=n.size; N=np.asarray(n).astype(float)/127.5-1; H=np.asarray(Image.fromarray((np.clip(G,0,1.2)/1.2*255).astype(np.uint8)).resize((nw,nh),Image.BICUBIC)).astype(float)/255; H=gf(H,.0006*nw); gy,gx=np.gradient(-H); k=.055*nw/2; N[...,0]-=gx*k*.42; N[...,1]+=gy*k*.42; N/=np.linalg.norm(N,axis=2,keepdims=True); Image.fromarray(((N+1)*127.5).clip(0,255).astype(np.uint8)).save(O+'head_normal.png'); print('done',q.shape,N.shape,'deepest',G.max().round(2))

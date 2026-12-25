"""Synthesised park ambience and foley, timed from the animation itself. python sound.py out.wav"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
import anim
SR=48000; N=int(anim.DUR*SR); g=np.random.default_rng(5); out=np.zeros((N,2)); t=np.arange(N)/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def put(s,at,gain,pan=0.):
    i=int(at*SR); s=s[:max(0,N-i)]; out[i:i+len(s),0]+=s*gain*np.sqrt((1-pan)/2); out[i:i+len(s),1]+=s*gain*np.sqrt((1+pan)/2)
def thump(f0,f1,d,noise,lo,hi):
    x=np.arange(int(d*SR))/SR; f=f1+(f0-f1)*np.exp(-x*40); b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*(5.5/d)); return b+noise*bp(g.normal(size=len(x)),lo,hi)*np.exp(-x*(9/d))
for c in range(2):                                    # breeze in leaves
    w=bp(g.normal(size=N),250,3200,1); m=.55+.25*np.sin(2*np.pi*.13*t+c)+.2*np.sin(2*np.pi*.31*t+2*c+1); out[:,c]+=.012*w/np.std(w)*m
def chirp(k):                                         # small bird phrase
    s=[]
    for _ in range(k):
        d=g.uniform(.05,.11); x=np.arange(int(d*SR))/SR; f=g.uniform(3100,4300); f=f+g.uniform(-900,900)*np.sin(np.pi*x/d)+120*np.sin(2*np.pi*42*x); s+=[np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/d)**2,np.zeros(int(g.uniform(.03,.09)*SR))]
    return np.concatenate(s)
for at,k,v,p in ((.35,4,.020,-.6),(1.9,3,.013,.7),(2.8,5,.017,-.2),(6.0,3,.012,.6),(7.0,5,.019,-.5),(8.9,3,.012,.4),(10.5,4,.017,-.3),(11.5,4,.018,.5)): put(chirp(k),at,v,p)
for S in 'LR':                                        # footsteps: soft sole on stone, heel then toe
    for land,_,x,h,a,_ in anim.PL[S]:
        if land<=0: continue
        v=.16*(.45+.55*a); put(thump(150,75,.10,.5,300,2600),land,v,-.1 if S=='L' else .1); put(thump(210,120,.05,.7,900,5000),land+.07,v*.35)
v=(anim.TL-anim.REL)*anim.G; at=anim.TL; k=.42       # apple: branch snap, falls, bounces with falling energy
put(bp(g.normal(size=int(.03*SR)),1800,7000)*np.exp(-np.arange(int(.03*SR))/SR*160),anim.REL-.02,.22,.2)
for e in(.36,.32,.25,0):
    put(thump(260,120,.13,.45,350,3000),at,k,.15); v*=e; at+=2*v/anim.G; k*=.42
put(thump(300,190,.06,.8,700,4500),anim.GR,.07); put(thump(240,150,.07,.5,500,3000),anim.CATCH,.17,.1)
put(bp(g.normal(size=int(.22*SR)),500,2500)*np.sin(np.pi*np.linspace(0,1,int(.22*SR)))**2,4.50,.035)   # quick arm whoosh
f=int(.25*SR); out[:f]*=np.linspace(0,1,f)[:,None]; out[-f:]*=np.linspace(1,0,f)[:,None]
sf.write(sys.argv[1],out/max(1,np.abs(out).max()/.95),SR); print('peak',np.abs(out).max().round(3),'rms',np.sqrt((out**2).mean()).round(4))

# own small sounds of case 3: the far beat of the party upstairs (a loop without a seam), the bell and the door of the lift
import numpy as np,soundfile as sf,subprocess,os; from scipy.signal import butter,sosfiltfilt; O='/home/user/work/game/web/snd/noise/'; sr=48000; rs=np.random.RandomState(4)
B=60/118; bars=8; n=int(round(B*4*bars*sr)); t=np.arange(n)/sr; x=np.zeros(3*n)
def add(at,y,g=1.):
    i=int(at*sr)+n; x[i:i+len(y)]+=g*y[:len(x)-i]
def kick(): s=np.arange(int(.32*sr))/sr; f=46+70*np.exp(-s*34); return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-s*9.5)
def tone(f,d,dec=5): s=np.arange(int(d*sr))/sr; y=sum(np.sin(2*np.pi*f*k*s)/k**1.4 for k in(1,2,3,4)); return y*np.minimum(1,s/.012)*np.exp(-s*dec)*np.minimum(1,(d-s)/.03)
root=[55,55,43.65,43.65,49,49,41.2,49]; mel=[4,5,7,5,4,2,0,2]; sc=lambda f,k:f*4*2**(k/12)
for rep in(-1,0,1):
    T=rep*n/sr
    for b in range(bars):
        for q in range(4):
            a=T+(b*4+q)*B; add(a,kick(),1.); add(a+B/2,tone(root[b],B*.46,4),.55)
            if q%2: c=rs.randn(int(.12*sr))*np.exp(-np.arange(int(.12*sr))/sr*38); add(a,c,.22)
            add(a+(B*.75 if q==3 else 0),tone(sc(root[b],[0,3,7,12][q]),B*.7,6),.16)
y=x[n:2*n]; tl=np.concatenate([y,y,y]); lo=sosfiltfilt(butter(3,170,fs=sr,output='sos'),tl)+.42*sosfiltfilt(butter(2,620,fs=sr,output='sos'),tl)
# people behind a wall: a soft murmur that also closes in a circle
m=rs.randn(n); m=np.fft.irfft(np.fft.rfft(m)*(lambda f:np.exp(-((np.log(np.maximum(f,1)/260))/.55)**2))(np.fft.rfftfreq(n,1/sr)),n); am=np.fft.irfft(np.fft.rfft(rs.randn(n))*(np.fft.rfftfreq(n,1/sr)<3.5),n); m=m/np.abs(m).max()*(.45+.55*np.clip(am/am.std(),-1,2)/2); y=lo[n:2*n]; y=y/np.abs(y).max()*.8+m*.10; sf.write('/tmp/party.wav',y*.8,sr); print('seam',abs(y[0]-y[-1]).round(4),'length',round(n/sr,2))
s=np.arange(int(1.6*sr))/sr; d=sum(a*np.sin(2*np.pi*f*s)*np.exp(-s*k) for f,a,k in((1318,.6,3.4),(2637,.18,5),(3960,.07,8)))*np.minimum(1,s/.004); sf.write('/tmp/ding.wav',d*.45,sr)
s=np.arange(int(1.9*sr))/sr; r=rs.randn(len(s)); r=sosfiltfilt(butter(2,[180,900],btype='band',fs=sr,output='sos'),r); r=r/np.abs(r).max()*np.sin(np.pi*np.clip(s/1.7,0,1))**.7*.5; c=np.exp(-((s-1.68)/.012)**2)*np.sin(2*np.pi*130*s)*.5; sf.write('/tmp/lift.wav',r+c,sr)
for k in('party','ding','lift'): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/tmp/{k}.wav','-c:a','libopus','-b:a','56k',O+k+'.ogg'],check=True); print(k,os.path.getsize(O+k+'.ogg')//1000,'KB')

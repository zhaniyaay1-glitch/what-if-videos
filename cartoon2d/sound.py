"""python sound.py out.wav  - music bed and sound effects for genes.js (30 s, all synthesised)"""
import sys,numpy as np,soundfile as sf
SR=48000; N=30*SR; A=np.zeros((N,2)); M=np.zeros((N,2)); g=np.random.default_rng(5); T=lambda d:np.arange(int(d*SR))/SR
def put(s,at,v=1.,pan=0.,B=A):
    i=int(at*SR); s=s[:max(0,N-i)]*v
    if i>=0 and len(s): B[i:i+len(s),0]+=s*(1-max(pan,0)); B[i:i+len(s),1]+=s*(1+min(pan,0))
def env(t,a,d): return np.minimum(t/a,1)*np.exp(-t/d)
def sweep(f0,f1,d,sh=1.): t=T(d); f=f0*(f1/f0)**((t/d)**sh); return np.sin(2*np.pi*np.cumsum(f)/SR)
def band(d,lo,hi):
    n=int(d*SR); F=np.fft.rfft(g.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); F*=np.exp(-(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/np.log(hi/lo)*1.6)**2*2); s=np.fft.irfft(F,n); return s/np.abs(s).max()
def mar(f,d=.45): t=T(d); return env(t,.002,.13)*(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t/.03))
def bell(f,d=.9): t=T(d); return env(t,.001,.28)*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.1)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.05))
def pop(f=420): t=T(.11); return sweep(f,f*2.3,.11)*env(t,.002,.035)
def whoosh(d=.34): t=T(d); return band(d,500,3200)*np.sin(np.pi*t/d)**2
def boing(f=170,d=.42): t=T(d); return np.sin(2*np.pi*np.cumsum(f*(1+.9*t/d)+45*np.sin(2*np.pi*17*t)*np.exp(-t/.2))/SR)*env(t,.004,.16)
def thud(f=90,d=.4): t=T(d); return sweep(f*1.8,f*.6,d,.4)*env(t,.002,.11)+.35*band(d,120,900)*np.exp(-t/.04)
def tick(f=2100): t=T(.03); return np.sin(2*np.pi*f*t)*np.exp(-t/.005)
hz=lambda m:440*2**((m-69)/12)
# music: 120 bpm, C Am F G; it sneaks during the "downside" gag
CH=[[60,64,67,72],[57,60,64,69],[53,57,60,65],[55,59,62,67]]; PAT=[0,2,1,3,2,1,3,2]
for bar in range(15):
    c=CH[bar%4] if bar<14 else CH[0]; q=.35 if 10<=bar<12 else 1.
    for i,k in enumerate(PAT):
        if bar==14 and i>4: break
        put(mar(hz(c[k]+12)),bar*2+i*.25,.15*q*(1.15 if i%4==0 else .85),(-.35 if i%2 else .35),M)
    for b in(0,1.5): t=T(.42); put(np.tanh(1.6*np.sin(2*np.pi*hz(c[0]-24)*t))*env(t,.006,.2),bar*2+b*(1 if bar<14 else 0),.22*q,0,M)
    if q==1 and bar<14:
        for b in(.5,1.5): t=T(.12); put(band(.12,900,5200)*np.exp(-t/.028),bar*2+b,.10,0,M)
        for b in np.arange(.25,2,.5): t=T(.05); put(band(.05,6000,14000)*np.exp(-t/.012),bar*2+b,.045,.2,M)
for c in(3,7.6,12,16.4,20.6,26): put(whoosh(),c-.06,.30)
for c in(3,7.6,12,16.4,20.6,22.8,26): put(pop(380),c+.12,.20); put(pop(520),c+.26,.24)
# 1 slot machine
for i in range(5): put(tick(1500),.22+i*.045,.22,.4)
for t in np.arange(.47,1.95,.067): put(tick(2300 if t<1.35 else 1900),t,.10,-.2)
for i,t in enumerate((1.35,1.65,1.95)): put(thud(130,.2),t,.42,-.2); put(bell(hz(76+i*4),.4),t,.10,-.2)
for i in range(14): put(bell(hz([84,88,91,96][i%4]),.5),2.0+i*.065,.10,(-1)**i*.4)
for i in range(16): put(bell(3200+g.random()*2600,.15),2.15+g.random()*.75,.035,g.random()-.5)
# 2 piano
for i in range(4): put(thud(150,.12),3.12+i*.24,.18)
put(sweep(2100,520,.56,1.3)*np.linspace(.3,1,int(.56*SR)),4.19,.14); put(thud(62,.8),4.75,.95); t=T(.9); put(band(.9,300,4200)*np.exp(-t/.13),4.75,.42)
for m in(36,37,43,48,49,54,60,61,66): t=T(1.8); f=hz(m); put(sum(np.sin(2*np.pi*f*k*t)/k**1.3 for k in(1,2,3,4))*env(t,.002,.5),4.75+g.random()*.05,.055,g.random()-.5)
for i in range(9): put(thud(220+g.random()*300,.09),5.0+g.random()*.75,.12,g.random()*1.4-.7)
put(bell(hz(91),.5),5.92,.22); put(boing(240,.3),6.32,.14)
# 3 muscles
for n in range(6):
    t0=7.6+(n+.35)/2.1
    if t0<10.5:
        for k in range(4): t=T(.05); put(band(.05,1200,7000)*np.exp(-t/.012),t0+k*.035,.13)
for i,t in enumerate((8.65,9.45,10.25)): put(boing(150+i*45,.5),t,.34); put(pop(300+i*90),t,.25)
t=T(.22); put(band(.22,900,6000)*np.exp(-t/.07),10.28,.20)
for i,m in enumerate((67,72,76)): put(bell(hz(m),.7),10.64+i*.09,.13)
# 4 sleep
for t in np.arange(12.25,13.6,.085): put(tick(1700 if int(t*24)%2 else 1300),t,.13,.3)
for t0 in(12.15,13.1): t=T(.75); put(band(.75,90,420)*np.sin(np.pi*t/.75)**2*(1+.6*np.sin(2*np.pi*24*t)),t0,.17,-.3)
put(boing(200,.5),13.96,.34); put(thud(100,.3),14.55,.40)
for i,m in enumerate((72,76,79,84,88)): put(bell(hz(m),.7),14.58+i*.06,.10,(-1)**i*.3)
# 5 running
for i in range(20): put(thud(170,.09),16.5+i*np.pi/15,.13,(-1)**i*.12)
for t0 in np.arange(16.5,19.6,.28): t=T(.16); put(band(.16,500,2400)*np.sin(np.pi*t/.16)**2,t0,.065,.35)
t=T(.42); put(band(.42,700,2600)*np.sin(np.pi*t/.42)*(1+.8*np.sin(2*np.pi*31*t)),18.2,.13); put(sweep(500,1300,.16)*env(T(.16),.01,.08),18.95,.12); put(whoosh(.3),18.15,.14)
# 6 pool
for t in(20.95,21.3): put(boing(150,.25),t,.17,-.4)
put(boing(130,.6),21.6,.36,-.3); t=T(1.1); put(band(1.1,350,5200)*np.exp(-t/.2),22.2,.50); put(sweep(900,85,.58,.8)*np.linspace(1,.6,int(.58*SR)),22.24,.20)
put(thud(48,.9),22.8,.95); t=T(.5); put(band(.5,200,1800)*np.exp(-t/.08),22.8,.3)
for i in range(18): f=300+g.random()*500; put(sweep(f,f*1.9,.08)*env(T(.08),.01,.03),23.0+g.random()*2.8,.07,g.random()-.5)
for t in(24.35,24.55): d=.13; put(np.tanh(3*sweep(700,1250,d))*np.sin(np.pi*T(d)/d),t,.09,.4)
# 7 choice
for i in range(4): put(pop(360+i*70),26.25+i*.13,.26,(-1)**(i+1)*.3)
for i in range(4): put(bell(hz(79+i*2),.35),27.2+i*.55,.12,(-1)**(i+1)*.3)
for i,m in enumerate((72,76,79,84)): put(bell(hz(m),1.),29.35+i*.03,.12)
X=M*.62+A; X[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]; X=np.tanh(X*1.15); sf.write(sys.argv[1],X/np.abs(X).max()*.89,SR)

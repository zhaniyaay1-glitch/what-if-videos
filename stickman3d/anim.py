"""The 12-second performance: every value is a function of time, so the timing is easy to change."""
import numpy as np
from char import *
import char
DUR=12.0; FPS=30; G=9.81; CUTS=[0,3.3,6.4,8.2,12.0]
def ss(u): u=np.clip(u,0,1); return u*u*u*(u*(6*u-15)+10)
def K(t,*k):
    """Eased keys (time,value,...)."""
    k=[(k[i],k[i+1]) for i in range(0,len(k),2)]
    if t<=k[0][0]: return k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<=b: return x+(y-x)*ss((t-a)/(b-a))
    return k[-1][1]
def H(t,k):
    if t<=k[0][0]: return k[0][1]
    for (a,x,u),(b,y,v) in zip(k,k[1:]):
        if t<=b: h=b-a; s=(t-a)/h; return (2*s**3-3*s*s+1)*x+(s**3-2*s*s+s)*h*u+(3*s*s-2*s**3)*y+(s**3-s*s)*h*v
    return k[-1][1]
T0,TS,SL=4.30,.52,.56; SPD=SL/TS
def px(t):
    if t<=T0: return -.14+SPD*(t-T0)
    return H(t,[(4.30,-.14,SPD),(4.50,.03,.45),(4.62,.035,-.45),(4.85,-.16,-.85),(5.10,-.27,-.1),(5.45,-.25,.03),(5.9,-.23,0),(7.0,-.23,0),(7.4,-.18,0),(8.2,-.17,.1),(8.72,.08,.55),(9.25,.19,0),(9.7,.19,0),(10.4,.21,0),(12,.22,0)])
# foot plants: land time, lift time, x, swing height, strength of heel roll, forward bulge of the swing before it
PL={'R':[],'L':[]}
for k in range(13,-1,-1): PL['R' if k%2==0 else 'L'].append([T0-TS*k,T0-TS*k+.65,.14-SL*k,.085,1,0])
PL['L'][-1][1]=4.43; PL['L']+=[[4.75,5.52,-.45,.10,.45,.34],[5.86,7.0,-.34,.045,.3,0],[7.34,9.93,-.24,.04,.3,0],[10.36,99,.10,.06,.6,0]]
PL['R'][-1][1]=4.88; PL['R']+=[[5.12,8.27,-.12,.055,.35,0],[8.70,99,.36,.085,.8,0]]
def foot(S,t):
    P=PL[S]; sd=1 if S=='L' else -1; i=max([j for j,p in enumerate(P) if p[0]<=t],default=0); p=P[i]; q=P[i+1] if i+1<len(P) else None; a=q[4] if q else 0; y=sd*K(t,4.4,.062,5.2,.088)
    if q is None or t<=p[1]:
        th=.75*a*ss((t-p[1]+.24)/.24) if q else 0; th+=-.24*p[4]*(1-ss((t-p[0])/.09)); x,z=p[2],0
    else:
        u=(t-p[1])/(q[0]-p[1]); x=p[2]+(q[2]-p[2])*(u*u*(3-2*u))+q[5]*np.sin(np.pi*u)**1.4; z=q[3]*np.sin(np.pi*min(u*1.05,1))**1.2; th=.75*a*(1-ss(u/.62))-.24*a*ss((u-.45)/.55)
    if S=='L': th+=K(t,8.75,0,9.25,.80,9.62,.80,9.95,.0)*(1 if 8.7<t<9.95 else 0)
    if th>=0: B=V(x+FOOT,y,ANK+z); A=B+V(-FOOT*np.cos(th),0,FOOT*np.sin(th))
    else: A=V(x,y,ANK+z); B=A+V(FOOT*np.cos(th),0,-FOOT*np.sin(th))
    return A,B
# ---------- apple
AR=.064; REL=3.80; Z0=2.95; TL=REL+np.sqrt(2*(Z0-AR)/G); GR=9.50; TOSS,CATCH=10.94,11.42
def apple_free(t):
    p=V(.56,-.06,Z0)
    if t<REL: return p+V(0,0,0),0.
    if t<TL: p[2]-=.5*G*(t-REL)**2; return p,.6*(t-REL)
    x=.56; y=-.06; v=(TL-REL)*G; t1=TL; roll=.46; vx=.22
    for e in(.36,.32,.25):
        v*=e; d=2*v/G
        if t<t1+d: s=t-t1; return V(x+vx*s,y-.25*vx*s,AR+v*s-.5*G*s*s),roll+3.0*(x+vx*s-.56)/AR*.5
        x+=vx*d; y-=.25*vx*d; t1+=d; vx*=.8
    s=min(t-t1,.7); x2=x+vx*s-.5*vx/.7*s*s; return V(x2,y-.25*(x2-x),AR),roll+3.0*(x2-.56)/AR*.5
AP=apple_free(9.0)[0]
def torso(t):
    w=1-ss((t-4.28)/.3); ph=np.pi*(t-T0)/TS; br=np.sin(2*np.pi*t/3.1)
    z=K(t,4.30,.853,4.50,.858,4.63,.805,4.78,.832,4.98,.815,5.35,.858,5.9,.870,8.2,.870,8.45,.856,8.74,.81,9.32,.455,9.62,.455,9.72,.440,10.36,.874,10.6,.870,10.82,.848,10.96,.876,11.2,.870,11.44,.870,11.54,.853,11.8,.870)+w*(-.015*np.cos(2*ph-.35))+.0025*br*(1-w)
    y=-.020*np.sin(ph)*w+K(t,8.4,0,8.8,-.012,9.3,-.02,10.3,-.0)
    lean=K(t,4.36,.055,4.52,.115,4.72,-.24,4.92,-.13,5.15,-.17,5.7,-.03,6.1,.02,6.4,.03,6.95,.05,7.25,-.10,7.95,-.09,8.2,.03,8.7,.20,9.32,.92,9.62,.93,10.3,.03,10.5,.02,10.82,.05,10.98,-.02,11.3,-.03,11.54,.04,11.8,.01)
    bend=K(t,4.40,.03,4.55,.06,4.75,-.05,5.0,.02,5.7,.03,8.3,.03,8.9,.12,9.35,.24,9.62,.24,10.35,.03)
    yawp=.10*np.cos(ph)*w; yawc=-.11*np.cos(ph-.1)*w+K(t,4.5,0,4.74,-.10,5.6,0,8.6,0,9.3,.20,9.65,.18,10.3,-.02,11.45,-.03,11.85,-.10)
    roll=-.03*np.sin(ph)*w+K(t,7.05,0,7.35,.03,7.95,.03,8.2,0)
    P=V(px(t),y,z); d=lambda a,yw:ypr(yw,a,0)@V(0,0,1)
    S0=P; S1=S0+d(lean,yawp*.5)*.185+V(0,-roll*.18,0); S2=S1+d(lean+bend,0)*.19; N=S2+d(lean+2*bend,yawc)*(.180+.003*br); Tm=ypr(yawc,lean+1.6*bend,roll); Pm=ypr(yawp,lean*.35,roll)
    return P,[S0,S1,S2,N],Tm,Pm,w,ph,br
HK=lambda t,*k:K(t,*k)
def head(t):
    """Head follows the body a little late (overlapping action)."""
    _,sp,Tm,_,w,ph,_=torso(t); l=t-.05
    pit=K(l,1.2,.02,1.5,.05,2.3,.05,2.7,.0,4.20,.02,4.36,.10,4.47,.10,4.68,-.20,4.90,.22,5.15,.40,5.9,.42,6.75,.40,7.12,-.52,7.95,-.50,8.22,.36,8.7,.50,9.3,.86,9.65,.86,10.35,.36,10.90,.33,11.12,.10,11.24,.10,11.46,.36,11.58,.36,11.84,.02)+.022*np.cos(2*ph-.9)*w
    yaw=K(l,.8,0,1.25,-.20,2.2,-.20,2.6,.02,4.3,.02,4.6,-.03,5.0,-.05,6.75,-.05,7.12,.02,7.5,.02,7.62,-.10,7.95,-.08,8.2,-.02,9.3,-.08,10.35,-.32,11.5,-.32,11.86,-.60)
    rol=K(l,4.5,0,4.75,-.05,5.3,0,7.2,0,7.5,-.20,7.92,-.18,8.2,0,11.55,0,11.9,.09)+.02*np.sin(ph-.4)*w
    R=ypr(yaw,pit,rol); return sp[-1]+R@V(.012,0,HEADR*.90),R
def blink(t,ts=(.95,2.55,3.55,5.62,6.62,8.02,8.98,10.28,11.62)):
    o=1.
    for b in ts: o=min(o,1-ss((t-b)/.075) if t<b+.09 else ss((t-b-.09)/.13))
    return o
def expr(t):
    F=dict(NEUTRAL); s=K(t,4.44,0,4.60,1.1,4.75,1,5.05,.85,5.55,.12,5.95,0); c=K(t,7.12,0,7.38,1,7.86,1,8.06,0); h=K(t,10.45,0,10.8,.55,11.42,.62,11.75,1); g=K(t,11.0,0,11.10,.5,11.36,.5,11.50,1,12.0,1)*h
    op=blink(t)*(1+.27*s+.05*c-.10*h)
    F.update(openL=op,openR=op*(1-.10*c),brL=.10*s+.085*c+.045*h,brR=.10*s-.028*c+.045*h,btL=.05*s+.06*c,btR=.05*s-.10*c,bc=.015*s+.012*h,mo=.80*s+.42*g,mw=.115-.030*s-.028*c+.045*h,ms=.12*(1-s)-.42*c+.85*h,mt=-.016*c,mx=-.03*c,cheek=h)
    F['gx']=K(t,.75,0,.95,-.07,2.1,-.07,2.45,.0,4.3,0,6.4,-.02,7.0,0,7.45,.05,7.62,.05,7.70,-.06,7.95,-.05,8.1,0,10.3,-.05,11.5,-.05,11.65,0)
    F['gy']=K(t,4.18,0,4.28,.09,4.36,.06,4.46,-.02,4.58,-.09,5.6,-.10,5.95,-.09,6.7,-.09,6.95,.05,7.95,.05,8.12,-.09,9.6,-.08,10.35,-.09,10.92,-.09,11.06,.05,11.2,.06,11.42,-.09,11.56,-.09,11.72,0); return F
def arm_fk(Tm,sh,sd,a,b,e):
    f=lambda A,B:Tm@V(np.sin(A)*np.cos(B),sd*np.sin(B),-np.cos(A)*np.cos(B)); u=f(a,b); v=f(a+e,b*.45); return sh+u*UA,sh+u*UA+v*FA,v
def mixn(a,b,w): return nrm(a*(1-w)+b*w)
def slerp(a,b,w):
    o=np.arccos(np.clip(a@b,-1,1)); return a if o<1e-5 else (np.sin((1-w)*o)*a+np.sin(w*o)*b)/np.sin(o)
def hold(t):
    z=K(t,10.45,0,10.62,0,10.82,-.075)
    if t>10.82: z=H(t,[(10.82,-.075,0),(TOSS,.045,1.3),(11.06,.095,0),(11.30,.05,0),(CATCH,.03,-.45),(11.54,-.055,0),(11.80,0,0)])
    return V(.21+.30,-.185,1.105+z)
def pose(t):
    P,sp,Tm,Pm,w,ph,br=torso(t); N=sp[-1]; J=dict(T=Tm,spine=sp,breath=.030*br); up=nrm(N-sp[2]); base=N-up*.088
    HC,HR=head(t)
    for S,sd in SIDES:
        lag=.03 if S=='L' else 0.; tt=t-lag; sw=sd*np.cos(ph-.12)*w; j=K(tt,4.50,0,4.70,1.10,4.86,.94,5.10,1,5.40,.9,5.85,0)
        a=.40*sw+.03*w+.03; b=.13+.02*(1-w); e=.20+.20*max(sw,0)+.06*(1-w)
        if S=='L': a+=K(t,8.4,0,8.9,-.25,9.35,-.75,9.7,-.7,10.4,.0); b+=K(t,8.6,0,9.3,.28,9.7,.25,10.4,0); e+=K(t,8.8,0,9.35,.35,10.4,0,10.9,0,11.3,.5,11.8,.65); a+=K(t,11.3,0,11.8,-.12)
        a=a*(1-j)+.50*j; b=b*(1-j)+.66*j; e=e*(1-j)+1.78*j
        sh=base+Tm@V(0,sd*.078,-.004+.004*br+.018*j); el,wr,fd=arm_fk(Tm,sh,sd,a,b,e); d=fd; n=Tm@V(.10,-sd,.0); n=mixn(n,Tm@V(1,0,.05),min(j,1)); cu=.34*(1-min(j,1))+.02; spd=.35+.65*min(j,1); pole=nrm(el-(sh+wr)/2+V(-.02,0,-.01))
        if S=='R':
            q=K(t,6.76,0,7.20,1,7.91,1,8.36,0); qf=K(t,6.78,0,7.26,1,7.88,1,8.34,0)   # scratches the back of the head: elbow leads, hand follows
            if max(q,qf)>0:                                              # each bone swings along its own arc, so the elbow never flips
                k=np.sin(2*np.pi*3.6*(t-7.25))*K(t,7.26,0,7.38,1,7.76,1,7.88,0); tg=HC+HR@V(-.135,-.262,.105+.016*k); e1=ik(sh,tg,UA,FA,V(-.15,-1,-.45))
                u=nrm(slerp(nrm(el-sh),nrm(e1-sh),q)); fm=nrm(V(.80,-.58,.12)); f=slerp(slerp(nrm(wr-el),fm,qf),slerp(fm,nrm(tg-e1),qf),qf); el=sh+u*UA; wr=el+f*FA; pole=nrm(el-(sh+wr)/2)
                d=mixn(f,HR@nrm(V(-.42,.42,.80)),qf*qf); n=mixn(n,HR@nrm(V(.30,.93,-.05)),qf); cu=cu*(1-qf)+(.42+.10*k)*qf
            gd,gn=nrm(V(.80,.05,-.60)),nrm(V(-.60,.05,-.80)); hd,hn=nrm(V(.93,.10,.22)),nrm(V(-.22,.05,.97)); gw=AP-gn*.112-gd*(HANDL+.012)
            q=K(t,8.62,0,9.42,1); r=K(t,9.72,0,10.42,1)
            if q>0:
                tg=gw+V(-.05,0,.16)*(1-ss((t-9.05)/.42)); wr=wr+(tg-wr)*q; d=mixn(d,gd,q); n=mixn(n,gn,q); pole=pole*(1-q)+V(-.5,-.55,.25)*q; cu=cu*(1-q)+K(t,9.38,.12,9.56,.60)*q; spd=.6
            if r>0:
                g=hold(t); wr=wr*(1-r)+g*r+V(.05,-.02,0)*np.sin(np.pi*r); d=slerp(gd,hd,r); n=nrm((gn*(1-r)-hn*r)*np.cos(np.pi*r)+V(0,1,0)*np.sin(np.pi*r)); pole=mixn(V(-.5,-.55,.25),V(-.55,-.35,-.6),r); cu=K(t,9.9,.60,10.4,.46,10.88,.44,10.96,.20,11.36,.18,11.48,.46)
        v=wr-sh; l=np.linalg.norm(v); m=(UA+FA)*.985
        if l>m*.93: wr=sh+v/l*(m*.93+m*.07*np.tanh((l-m*.93)/(m*.07)))
        J['ar'+S]=base+up*.018+Tm@V(0,sd*.010,0); J['sh'+S]=sh; J['el'+S]=ik(sh,wr,UA,FA,pole); J['wr'+S]=wr; J['hd'+S]=d; J['hn'+S]=n; J['cu'+S]=cu; J['sp'+S]=spd
        A,B=foot(S,t); h=P+Pm@V(0,sd*.050,-.018); J['lr'+S]=P+Pm@V(0,sd*.012,.042); J['hp'+S]=h; J['kn'+S]=ik(h,A,TH,SH,V(1,sd*K(t,8.7,.05,9.3,.22,9.7,.22,10.3,.05),.15)); J['an'+S]=A; J['to'+S]=B
    return J,HC,HR,expr(t)
def in_hand(t):
    J=pose(t)[0]; d,n,s=handframe(J['hdR'],J['hnR']); return J['wrR']+d*(HANDL+.012)+n*.112,np.stack([d,n,s],1)
def apple(t):
    if t<GR: p,a=apple_free(t); return p,rot((0,1,0),a)
    R0=rot((0,1,0),apple_free(GR)[1]); H0=in_hand(GR)[1]
    if TOSS<t<CATCH:
        a,b=in_hand(TOSS)[0],in_hand(CATCH)[0]; T=CATCH-TOSS; s=t-TOSS; v=(b-a)/T+V(0,0,G*T/2); return a+v*s-V(0,0,.5*G*s*s),rot((.3,1,.1),2*np.pi*ss(s/T)*1.)@in_hand(TOSS)[1]@H0.T@R0
    p,h=in_hand(t); return p,h@H0.T@R0
def camera(t):
    """location, target, lens, f-stop, focus point"""
    HC=head(t)[0]; sh=.012*np.exp(-9*max(t-TL,0))*np.sin(70*(t-TL)) if t>TL else 0
    if t<CUTS[1]:
        x=px(t); u=t/CUTS[1]; return V(x+2.75-.95*ss(u*.5+.25)*1.0-.35*u,-3.55+.35*u,1.02+.16*u),V(x+.28,0,1.02),47,2.2,HC
    if t<CUTS[2]:
        u=(t-CUTS[1])/(CUTS[2]-CUTS[1]); k=K(t,3.72,0,4.62,1); return V(3.75-.55*u,-1.95+.10*u,1.12-.10*u+sh),V(.20-.16*k,-.02,1.50-.44*k+sh*.7),39+3*k,1.9,HC
    if t<CUTS[3]:
        u=(t-CUTS[2])/(CUTS[3]-CUTS[2]); f=K(t,6.75,0,7.2,1,7.95,1,8.2,.6); m=(head(t-.12)[0]+head(t)[0]+head(t+.12)[0])/3; return V(1.62-.20*u,-.78+.06*u,1.70+.02*f),m+V(.02,-.035,-.035),63+2*u,2.4,HC
    u=(t-CUTS[3])/(CUTS[4]-CUTS[3]); lo=K(t,8.45,0,9.25,1,9.75,1,10.5,0); e=ss(u); foc=HC
    return V(3.10-1.0*e,-2.30+.72*e,.92-.30*lo+.42*ss((t-9.7)/1.6)),V(.30+.02*e+.20*lo,-.06,.93-.34*lo+.33*ss((t-9.8)/1.4)),46+6*e-3*lo,2.2,foc
if __name__=='__main__':
    import sys; n=int(DUR*FPS); prev=None; mx={}
    for f in range(n):
        t=f/FPS; J,HC,HR,F=pose(t); a=apple(t)[0]
        for S in 'LR':
            for q,(i,j,l) in dict(arm=('sh','wr',UA+FA),leg=('hp','an',TH+SH)).items(): r=np.linalg.norm(J[i+S]-J[j+S])/l; k=q+S; mx[k]=max(mx.get(k,(0,0)),(round(r,3),round(t,2)))
        if prev is not None:
            for k in('wrR','wrL','anR','anL','elR','elL','knR','knL'):
                v=np.linalg.norm(J[k]-prev[0][k])*FPS; mx['v_'+k]=max(mx.get('v_'+k,(0,0)),(round(v,2),round(t,2)))
            v=np.linalg.norm(a-prev[1])*FPS; mx['v_apple']=max(mx.get('v_apple',(0,0)),(round(v,2),round(t,2))); v=np.linalg.norm(HC-prev[2])*FPS; mx['v_head']=max(mx.get('v_head',(0,0)),(round(v,2),round(t,2)))
        prev=(J,a,HC)
    for k,v in mx.items(): print(k,v)
    print('apple jump at grab',np.linalg.norm(in_hand(GR)[0]-apple_free(GR)[0]).round(4),'apple rests at',AP.round(3),'lands',round(TL,3))

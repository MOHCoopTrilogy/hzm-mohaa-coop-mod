"""the French voice: dry cuts (scratch), then the same voice from inside a burning house far off (baked), and a 30 s preview"""
import numpy as np,subprocess,io,wave,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=44100; SRC='vox/user_french_1.mp3'; OUT=r'H:\hzm_work\wt_t1l1crash\sound\coop\housefire'; os.makedirs(OUT,exist_ok=True); os.makedirs('vox/dry',exist_ok=True)
def ff(src): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar',str(SR),'-f','s16le','-'],stdout=subprocess.PIPE,check=True).stdout,np.int16).astype(float)/32768
def wr(p,x,sr=SR):
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
x=ff(SRC); n=int(.01*SR); env=np.sqrt(np.convolve(x*x,np.ones(n)/n,'same'))
def quiet(t,w=.16): a,b=int((t-w)*SR),int((t+w)*SR); a=max(a,0); return (a+env[a:b].argmin())/SR
C=[0.]+[quiet(t) for t in (1.04,2.04,2.95)]+[min(len(x)/SR,3.95)]; print('cuts',np.round(C,3),'level at cuts dB',[round(20*np.log10(env[min(int(c*SR),len(env)-1)]+1e-6),1) for c in C],'peak dB',round(20*np.log10(env.max()),1))
rng=np.random.default_rng(8)
def lp(s,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),s)
def hp(s,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),s)
t=np.arange(int(1.5*SR))/SR; room=rng.normal(size=len(t))*np.exp(-t*6.9/.42); room=lp(hp(room,200),2400); room/=np.sqrt((room**2).sum())
yard=rng.normal(size=len(t))*np.exp(-t*6.9/1.35)*(1-np.exp(-t/.05)); yard=lp(hp(yard,220),1700); yard/=np.sqrt((yard**2).sum())
def far(d):
    s=np.concatenate([d,np.zeros(int(1.5*SR))]); m=.80*lp(s,2300)+.14*lp(s,4200)+.05*s; m=hp(m,190)          # a wall and the open gap in it
    w=m+.42*fftconvolve(m,room)[:len(m)]
    for dt,g,f in ((.118,.24,1800),(.205,.17,1400),(.334,.11,1100)): k=int(dt*SR); e=np.zeros_like(w); e[k:]=lp(w,f)[:-k]; w=w+g*e   # tree line and barn
    w=w+.34*fftconvolve(w,yard)[:len(w)]; a=int(.004*SR); w[:a]*=np.linspace(0,1,a); b=int(.35*SR); w[-b:]*=np.linspace(1,0,b)**2; return w/np.abs(w).max()*.80
V={}
for i,k in enumerate('abcd'):
    a,b=int(C[i]*SR),int(C[i+1]*SR); d=x[a:b].copy(); f=int(.012*SR); d[:f]*=np.linspace(0,1,f); g=int(.03*SR); d[-g:]*=np.linspace(1,0,g); d/=np.abs(d).max()*1.05; wr('vox/dry/french_%s.wav'%k,d); V[k]=V['french_'+k]=far(d); wr(OUT+'\\french_%s.wav'%k,resample_poly(V[k],1,2),SR//2); print(k,round(len(d)/SR,2),'s dry',round(len(V[k])/SR,2),'s baked, rms dB',round(20*np.log10(np.sqrt((V[k]**2).mean())),1))
def take(src,t0,t1,name,fi=.02,fo=.06):
    y=ff(src)[int(t0*SR):int(t1*SR)].copy(); y[:int(fi*SR)]*=np.linspace(0,1,int(fi*SR)); y[-int(fo*SR):]*=np.linspace(1,0,int(fo*SR)); y/=np.abs(y).max()*1.05
    wr('vox/dry/%s.wav'%name,y); V[name]=far(y); wr(OUT+'\\%s.wav'%name,resample_poly(V[name],1,2),SR//2); print(name,round(len(y)/SR,2),'s')
W='dl/fs_439518_hq.mp3'
for k,(a_,b_) in zip('abcd',((17.44,19.65),(24.84,26.57),(29.53,31.28),(39.08,40.76))): take(W,a_-.03,b_+.05,'woman_'+k)
B1=ff('dl/fs_631487_hq.mp3'); n=int(.05*SR); e=np.convolve(B1**2,np.ones(int(2.6*SR)),'valid'); s0=int(np.argmax(e[:int(26*SR)])); 
q=np.sqrt(np.convolve(B1**2,np.ones(n)/n,'same')); lo=s0+int(np.argmin(q[s0:s0+int(.4*SR)])); hi=lo+int(2.4*SR)+int(np.argmin(q[lo+int(2.4*SR):lo+int(2.9*SR)]))
take('dl/fs_631487_hq.mp3',lo/SR,hi/SR,'baby_a'); take('dl/fs_442655_hq.mp3',12.30,14.66,'baby_b')
for k in 'abcd': V[k]=V.get('french_'+k,V[k])
# preview: 30 s of the real time table (16..46 s after the hit) from the windmill, 4500 units off
import paks,pickle
open('vox/fire.wav','wb').write(paks.read('sound/amb/amb_fireloop_01.wav')); f=ff('vox/fire.wav'); L=30*SR; f=np.resize(f,L*2); r=np.interp(np.arange(L)*.62,np.arange(len(f)),f); fire=.5*lp(f[:L],3200)+1.0*lp(r,900); fire=fire/np.sqrt((fire**2).mean())*10**(-27/20); ramp=np.linspace(.6,1.2,L); mix=fire*ramp
from voxtab import TAB
for where,vg,fg in (('windmill',-11,-27),('road',-5,-20)):
    m=fire/10**(-27/20)*10**(fg/20)*ramp
    for tt,w in TAB:
        if 16<=tt<45.5 and w in V:
            p=1+rng.uniform(-.03,.03); v=V[w]; v=np.interp(np.arange(int(len(v)/p))*p,np.arange(len(v)),v)*10**(vg/20)*rng.uniform(.85,1.1); k=int((tt-16)*SR); v=v[:L-k]; m[k:k+len(v)]+=v
    m/=max(1,np.abs(m).max()*1.1); wr('vox/preview_%s_30s.wav'%where,m)
    subprocess.run(['ffmpeg','-v','error','-y','-i','vox/preview_%s_30s.wav'%where,'-b:a','160k','vox/preview_%s_30s.mp3'%where],check=True)

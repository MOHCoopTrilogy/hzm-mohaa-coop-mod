"""[2026-12-20] user: the mother and the baby in the burning house "sound like it's echoing in a tunnel ... needs to sound more
realistic acoustically". voxcut.py baked a 0.42 s room, three slap echoes and a 1.35 s yard reverb into every take (and the game's
own reverb comes on top). This recuts the same dry takes: a person behind a wall with a blown-open side, heard outdoors. The wall
takes some treble, a small furnished room colours the first 80 ms, and nothing else: open fields give no echo.
usage: python voxdry.py <vox/dry dir> <out dir>"""
import sys,os,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
D,O=sys.argv[1:3]
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768,w.getframerate()
def f(s,c,k,sr,o=1): return sosfilt(butter(o,c,k,fs=sr,output='sos'),s)
def loud(x): # rms of the loudest half of the 20 ms frames
    n=441;e=np.array([np.mean(x[i:i+n]**2) for i in range(0,len(x)-n,n)]);return np.sqrt(np.sort(e)[len(e)//2:].mean())
rng=np.random.default_rng(20)
for n in ['woman_'+k for k in 'abcd']+['baby_a','baby_b']+['french_'+k for k in 'abcd']:
    x,sr=rd(os.path.join(D,n+'.wav'));old,osr=rd(os.path.join(O,n+'.wav'))
    x=np.concatenate([x,np.zeros(int(.30*sr))]);m=.50*f(x,1500,'low',sr)+.42*f(x,4200,'low',sr)+.16*x;m=f(m,150,'high',sr,2)
    t=np.arange(int(.22*sr))/sr;r=rng.normal(size=len(t))*np.exp(-t*6.9/.16);r[:int(.004*sr)]=0;r=f(f(r,250,'high',sr),3200,'low',sr,2);r/=np.sqrt((r**2).sum())
    y=m+.14*fftconvolve(m,r)[:len(m)];y[-int(.08*sr):]*=np.linspace(1,0,int(.08*sr))
    y=resample_poly(y,1,2) if sr==44100 else y
    y*=min(loud(old)/loud(y),.89/np.abs(y).max())
    w=wave.open(os.path.join(O,n+'.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(22050);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
    def tail(s,r):  # energy after the voice stops, against the voice
        k=int((len(x)/sr-.30)*r);return 10*np.log10((s[k+int(.05*r):]**2).sum()/(s[:k]**2).sum()+1e-9)
    print(n,'%.2f -> %.2f s  tail %.1f -> %.1f dB  loud %.3f -> %.3f'%(len(old)/osr,len(y)/22050,tail(old,osr),tail(y,22050),loud(old),loud(y)))

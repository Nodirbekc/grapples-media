import numpy as np, sys
from scipy.io import wavfile
sr=44100; bpm=float(sys.argv[3]) if len(sys.argv)>3 else 140; sh=2**((int(sys.argv[4]) if len(sys.argv)>4 else 0)/12); np.random.seed(int(sys.argv[5]) if len(sys.argv)>5 else 0); beat=60/bpm; dur=float(sys.argv[2]); n=int(sr*dur); out=np.zeros(n)
t=lambda d: np.arange(int(sr*d))/sr
def add(sig,at):
    i=int(at*sr); j=min(n,i+len(sig)); 
    if i<n: out[i:j]+=sig[:j-i]
def kick(): x=t(0.35); f=50+120*np.exp(-x*30); return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-x*7)*0.9
def snare(): x=t(0.2); return (np.random.randn(len(x))*0.5+np.sin(2*np.pi*190*x)*0.3)*np.exp(-x*18)*0.6
def hat(): x=t(0.05); return np.random.randn(len(x))*np.exp(-x*90)*0.18
def bell(fr): x=t(0.22); s=(np.sign(np.sin(2*np.pi*fr*x))+np.sign(np.sin(2*np.pi*fr*1.48*x)))*0.5; return s*np.exp(-x*12)*0.16
def bass(fr,d): x=t(d); f=fr*(1+0.6*np.exp(-x*25)); s=np.tanh(2.5*np.sin(2*np.pi*np.cumsum(f)/sr)); return s*np.minimum(1,(d-x)*20)*0.45
mel=[[0,3,7,3,10,7,5,3],[0,7,5,3,0,3,5,7],[0,3,5,10,7,5,3,2]][(int(sys.argv[5]) if len(sys.argv)>5 else 0)%3]; root=146.83/2*2  # D
k=0; time=0.0; step=beat/4
while time<dur:
    s=k%16
    if s in (0,6,10): add(kick(),time)
    if s in (4,12): add(snare(),time)
    if s%2==1: add(hat(),time)
    if s%2==0: add(bell(sh*587.33*2**(mel[(k//2)%8]/12)),time)
    if s in (0,10): add(bass(sh*73.42*2**(mel[(k//16)%8]/12)/1,step*5),time)
    time+=step; k+=1
fade=int(sr*1.2); out[-fade:]*=np.linspace(1,0,fade)
out=np.tanh(out*1.2)*0.8
wavfile.write(sys.argv[1],sr,(out*32767).astype(np.int16))

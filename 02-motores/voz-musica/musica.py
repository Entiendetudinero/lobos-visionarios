# Pista propia "Manada" - 100% generada por código, sin derechos de terceros.
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt
SR=44100; BPM=100; beat=60/BPM; DUR=float(sys.argv[1]) if len(sys.argv)>1 else 32
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
def t(n): return np.arange(n)/SR
def mtof(m): return 440*2**((m-69)/12)
def env(n,a=0.005,r=None):
    e=np.ones(n); ai=max(1,int(a*SR)); e[:ai]=np.linspace(0,1,ai)
    if r: e*=np.exp(-t(n)/r)
    return e
def add(sig,start,pan=0.0,gain=1.0):
    i=int(start*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*gain; L[i:j]+=s*(1-pan)/1; R[i:j]+=s*(1+pan)/1
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
rng=np.random.default_rng(7)
# progresión Am - F - C - G (2 compases cada uno = 8 tiempos)
prog=[[57,60,64],[53,57,60],[48,55,60,64],[55,59,62]]
bars=int(DUR/(4*beat))+1
for b in range(bars):
    ch=prog[(b//2)%4]; s=b*4*beat
    # pad: sierras desafinadas filtradas
    n=int(4*beat*SR)+2000; x=np.zeros(n); tt=t(n)
    for m in ch:
        for d in (-0.08,0.0,0.08):
            ph=2*np.pi*mtof(m+12+d)*tt; x+=2*((ph/(2*np.pi))%1)-1
    x=lp(x,1400)*np.minimum(1,tt/0.4)*np.minimum(1,(n/SR-tt)/0.3)
    add(x/len(ch)/3,s,0,0.10)
    # bajo
    root=ch[0]-12 if ch[0]>50 else ch[0]
    for k in range(4):
        nn=int(beat*0.9*SR); tb=t(nn); y=np.sin(2*np.pi*mtof(root-12)*tb)+0.3*np.sin(2*np.pi*mtof(root)*tb)
        add(y*env(nn,0.01,0.35),s+k*beat,0,0.22 if b>=2 else 0.0)
    # arpegio pluck en corcheas
    arp=ch+[ch[0]+12]
    for k in range(8):
        m=arp[(k*3+b)%len(arp)]+12; nn=int(0.4*SR); tp=t(nn)
        y=(np.sign(np.sin(2*np.pi*mtof(m)*tp))*0.4+np.sin(2*np.pi*mtof(m)*tp))
        y=lp(y,2600)*env(nn,0.002,0.12)
        add(y,s+k*beat/2,(-0.5 if k%2 else 0.5),0.06)
        add(y,s+k*beat/2+beat*0.75,(0.5 if k%2 else -0.5),0.025)  # eco
    # batería desde el compás 2
    if b>=2:
        for k in range(4):
            nn=int(0.35*SR); tk=t(nn); f=50+90*np.exp(-tk/0.03)
            kick=np.sin(2*np.pi*np.cumsum(f)/SR)*env(nn,0.001,0.12); add(kick,s+k*beat,0,0.55)
            hh=hp(rng.standard_normal(int(0.05*SR)),7000)*env(int(0.05*SR),0.001,0.012)
            add(hh,s+k*beat+beat/2,0.3,0.12)
            if k in(1,3):
                sn=hp(rng.standard_normal(int(0.25*SR)),1500)*env(int(0.25*SR),0.001,0.06)
                add(sn,s+k*beat,-0.1,0.16)
# fundido y master
fade=int(2*SR); g=np.ones(N); g[-fade:]=np.linspace(1,0,fade); g[:int(0.5*SR)]=np.linspace(0,1,int(0.5*SR))
st=np.stack([L*g,R*g],1); st/=np.max(np.abs(st))+1e-9; st=np.tanh(st*1.3)*0.85
sf.write(sys.argv[2] if len(sys.argv)>2 else 'manada.wav',st,SR)

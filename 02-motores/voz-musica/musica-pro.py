#!/usr/bin/env python3
"""Pista propia "Manada PRO" (trap cinematográfico oscuro, 90 BPM), 100% generada por código, sin derechos de terceros.
Uso: python3 musica-pro.py <segundos> salida.wav"""
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt
SR=44100; BPM=90; B=60/BPM; DUR=float(sys.argv[1]); OUT=sys.argv[2]
N=int(SR*(DUR+1)); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(3)
tt=lambda n: np.arange(n)/SR; mtof=lambda m: 440*2**((m-69)/12)
lp=lambda x,f: sosfilt(butter(2,f,'low',fs=SR,output='sos'),x); hp=lambda x,f: sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def add(s,t0,pan=0,g=1):
    i=int(t0*SR); j=min(N,i+len(s))
    if i<N: L[i:j]+=s[:j-i]*g*(1-pan); R[i:j]+=s[:j-i]*g*(1+pan)
prog=[[53,56,60],[49,53,56],[56,60,63],[51,55,58]]  # Fm Db Ab Eb
bars=int(DUR/(4*B))+2
for b in range(bars):
    s=b*4*B; ch=prog[b%4]; n=int(4*B*SR)+4000; t=tt(n); x=np.zeros(n)
    for m in ch:
        for d in (-.1,0,.1): x+=2*((mtof(m+d)*t)%1)-1
    x=lp(x,900+500*np.sin(b))*np.minimum(1,t/.6)*np.minimum(1,(n/SR-t)/.4); add(x/9,s,0,.16)
    # 808: kick con cola grave en la tónica
    root=ch[0]-24
    for k in ([0,2.5] if b%2 else [0,1.5,2.75]):
        n2=int(1.2*SR); t2=tt(n2); f=mtof(root)*(1+3*np.exp(-t2*40)); ph=2*np.pi*np.cumsum(f)/SR
        add(np.tanh(1.6*np.sin(ph))*np.exp(-t2*2.2),s+k*B,0,.5)
    # clap en 3
    n3=int(.25*SR); t3=tt(n3); cp=hp(rng.standard_normal(n3),900)*np.exp(-t3*22); add(cp,s+2*B,0,.22)
    # hats 1/8 con redobles al final de cada 4 compases
    step=B/2 if b%4!=3 else B/4
    for h in np.arange(0,4*B,step):
        n4=int(.05*SR); hh=hp(rng.standard_normal(n4),7000)*np.exp(-tt(n4)*90); add(hh,s+h,.3 if int(h/step)%2 else -.3,.07)
    # arpegio pluck
    if b>=1:
        for i,m in enumerate([ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+24]*2):
            n5=int(.4*SR); t5=tt(n5); p=np.sign(np.sin(2*np.pi*mtof(m)*t5))*.5+np.sin(2*np.pi*mtof(m)*t5)
            add(lp(p,2500)*np.exp(-t5*9),s+i*B/2,-.4 if i%2 else .4,.05)
out=np.stack([L,R],1)[:int(SR*DUR)]; fade=int(SR*1.2); out[-fade:]*=np.linspace(1,0,fade)[:,None]
out/=np.abs(out).max()*1.12; sf.write(OUT,out,SR); print(OUT,DUR,'s')

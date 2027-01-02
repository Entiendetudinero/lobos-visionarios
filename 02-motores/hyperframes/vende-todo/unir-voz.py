#!/usr/bin/env python3
"""Une las frases ya limpias en voz.wav. Uso: unir-voz.py carpeta-de-frases salida.wav"""
import sys,numpy as np,soundfile as sf
# frase, desde, hasta, silencio después
F=[("a1",0,9,.3),("b2",0,9,1.0),("d3",0,9,.4),("w3",0,9,.5),("b4",0,9,1.75),("b5",0,1.07,.45),("b5",1.07,2.5,.45),("b5",2.65,9,.85),("b6",0,2.07,.5),("b6",2.15,9,1.35),
("a7",0,1.3,.35),("a7",1.38,9,.7),("b8",0,9,2.6),("c9",0,2.3,.35),("c9",2.3,9,2.9)]
o=[np.zeros(int(.15*24000))]
for n,a,b,p in F:
    x,s=sf.read(f"{sys.argv[1]}/{n}.wav");assert s==24000;x=x[int(a*s):int(b*s)].copy();r=int(.012*s);x[:r]*=np.linspace(0,1,r);x[-r:]*=np.linspace(1,0,r)
    e=np.array([np.sqrt((x[i:i+240]**2).mean()) for i in range(0,len(x),240)]);m=np.convolve(np.where(np.convolve(e,np.ones(9)/9,"same")<.006,.05,1.),np.ones(5)/5,"same")
    x*=np.repeat(m,240)[:len(x)] if len(m)>4 else 1
    t=sum(map(len,o))/s;print(n,round(t,2),round(t+len(x)/s,2));o+=[x,np.zeros(int(p*s))]
o=np.concatenate(o);sf.write(sys.argv[2],o,24000);print("total",round(len(o)/24000,2))

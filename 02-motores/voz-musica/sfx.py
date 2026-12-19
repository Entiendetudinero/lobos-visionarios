#!/usr/bin/env python3
"""Efectos de sonido propios (whoosh en cortes, impactos, pops de mensaje, escáner) sincronizados con los eventos que escribe reels-pro/render.js.
Uso: python3 sfx.py salida.eventos.json salida_sfx.wav"""
import numpy as np, soundfile as sf, sys, json
from scipy.signal import butter, sosfilt
SR=44100; ev=json.load(open(sys.argv[1])); N=int(SR*(ev['tot']+1)); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(9)
tt=lambda n: np.arange(n)/SR
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def add(s,t0,g=1,pan=0):
    i=max(0,int(t0*SR)); j=min(N,i+len(s)); L[i:j]+=s[:j-i]*g*(1-pan); R[i:j]+=s[:j-i]*g*(1+pan)
def whoosh():
    n=int(.55*SR); t=tt(n); x=rng.standard_normal(n); e=np.sin(np.pi*np.minimum(1,t/.55))**2
    lo=bp(x,300,1200)*e; hi=bp(x,1500,6000)*e*np.linspace(.2,1,n); return (lo+hi)*.8
def boom():
    n=int(1.4*SR); t=tt(n); f=45+80*np.exp(-t*6); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.5); s+=bp(rng.standard_normal(n),80,800)*np.exp(-t*12)*.5; return np.tanh(s*1.5)
def pop():
    n=int(.12*SR); t=tt(n); return np.sin(2*np.pi*(900+900*np.exp(-t*40))*t)*np.exp(-t*35)
def tick():
    n=int(.18*SR); t=tt(n); return (np.sin(2*np.pi*1600*t)+.5*np.sin(2*np.pi*2400*t))*np.exp(-t*30)
def rise():
    n=int(.9*SR); t=tt(n); x=bp(rng.standard_normal(n),2000,9000)*(t/.9)**2; return x+np.sin(2*np.pi*np.cumsum(200+600*t)/SR)*(t/.9)**3*.3
def scan():
    n=int(1.1*SR); t=tt(n); return np.sin(2*np.pi*np.cumsum(400+900*t)/SR)*.25*np.sin(np.pi*t/1.1)+bp(rng.standard_normal(n),3000,8000)*.15*np.sin(np.pi*t/1.1)
def teclas(d=2.0):
    n=int(d*SR); x=np.zeros(n); t=0.0
    while t<d-.05:
        k=int(.03*SR); tk=tt(k); c=bp(rng.standard_normal(k),1800,7000)*np.exp(-tk*180)+np.sin(2*np.pi*rng.uniform(250,400)*tk)*np.exp(-tk*120)*.4
        i=int(t*SR); x[i:i+k]+=c[:max(0,min(k,n-i))]*rng.uniform(.5,1); t+=rng.uniform(.05,.11)
    return x*.9
def ding():
    n=int(.9*SR); t=tt(n); a=np.sin(2*np.pi*1318*t)*np.exp(-t*6); b=np.sin(2*np.pi*1760*t)*np.exp(-np.maximum(0,t-.12)*6)*(t>.12)
    return (a+b)*.5
def caja():
    n=int(1.0*SR); t=tt(n); bell=sum(np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,d in ((2093,5),(2637,6),(3136,7),(4186,9)))*.3
    coins=np.zeros(n)
    for k in range(9):
        i=int(rng.uniform(.08,.5)*SR); m=int(.06*SR); coins[i:i+m]+=bp(rng.standard_normal(m),5000,12000)*np.exp(-tt(m)*70)*rng.uniform(.3,.8)
    clk=bp(rng.standard_normal(int(.05*SR)),800,3000)*np.exp(-tt(int(.05*SR))*80); bell[:len(clk)]+=clk
    return bell+coins
def latido():
    n=int(1.0*SR); t=tt(n); x=np.zeros(n)
    for t0,g in ((0,1),(.28,.7)):
        i=int(t0*SR); m=int(.25*SR); tm=tt(m); x[i:i+m]+=np.sin(2*np.pi*np.cumsum(55+40*np.exp(-tm*30))/SR)*np.exp(-tm*14)*g
    return np.tanh(x*1.8)
lib={'whoosh':(whoosh,-.12,.55),'impact':(boom,0,.8),'boom':(boom,0,.55),'pop':(pop,0,.35),'tick':(tick,0,.3),'rise':(rise,-.9,.4),'scan':(scan,0,.35),'teclas':(teclas,0,.22),'ding':(ding,0,.3),'caja':(caja,0,.45),'latido':(latido,0,.6)}
for e in ev['ev']:
    f,off,g=lib[e['k']]; add(f(e['d']) if 'd' in e else f(),e['t']+off,g,rng.uniform(-.2,.2))
out=np.stack([L,R],1)[:int(SR*ev['tot'])]; out/=max(1,np.abs(out).max()*1.05); sf.write(sys.argv[2],out,SR); print(sys.argv[2])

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
def bomba():  # golpe de "última hora": succión inversa + braam grave + boom + cola metálica
    n=int(2.6*SR); t=tt(n); x=np.zeros(n); pre=int(.45*SR)
    tp=tt(pre); x[:pre]+=bp(rng.standard_normal(pre),400,5000)*(tp/.45)**3*.7               # succión
    m=n-pre; tm=tt(m); f=55
    br=sum(np.sign(np.sin(2*np.pi*f*k*(1+.003*j)*tm))*(.6/k) for k in (1,2,3) for j in (-1,1))
    lo=lambda y,c: sosfilt(butter(2,c,'low',fs=SR,output='sos'),y); w=np.exp(-tm*3)
    br=(lo(br,2000)*w+lo(br,260)*(1-w))*np.exp(-tm*1.1)*.5  # braam que se oscurece
    sub=np.sin(2*np.pi*np.cumsum(38+70*np.exp(-tm*8))/SR)*np.exp(-tm*1.6)
    met=bp(rng.standard_normal(m),2500,7000)*np.exp(-tm*4)*.25
    x[pre:]+=np.tanh((br+sub*1.2+met)*1.6); return x
def noticiero():  # sintonía corta de informativo: 3 golpes de metal + campana
    n=int(1.6*SR); x=np.zeros(n)
    for i,(t0,m) in enumerate(((0,64),(.18,71),(.36,76))):
        k=int(.9*SR); tk=tt(k); fr=440*2**((m-69)/12)
        st=sum(np.sign(np.sin(2*np.pi*fr*h*tk))/h for h in (1,1.5,2))*np.exp(-tk*(5 if i<2 else 2.5))
        st=sosfilt(butter(2,3500,'low',fs=SR,output='sos'),st)*.35; j=int(t0*SR); x[j:j+k]+=st[:n-j]
    k=int(1.2*SR); tk=tt(k); j=int(.36*SR); x[j:j+k]+=(np.sin(2*np.pi*1975*tk)+.5*np.sin(2*np.pi*2960*tk))*np.exp(-tk*3)*.25
    return x
def reloj(d=3.0):  # tic-tac de cuenta atrás
    n=int(d*SR); x=np.zeros(n)
    for k in range(int(d/.5)):
        m=int(.05*SR); tm=tt(m); fr=2300 if k%2 else 1700
        c=(np.sin(2*np.pi*fr*tm)+bp(rng.standard_normal(m),2000,8000)*.6)*np.exp(-tm*90); i=int(k*.5*SR); x[i:i+m]+=c[:n-i]
    return x
def glitch():
    n=int(.35*SR); x=np.zeros(n)
    for k in range(7):
        i=int(rng.uniform(0,.3)*SR); m=int(rng.uniform(.01,.04)*SR); tm=tt(m)
        x[i:i+m]+=np.sign(np.sin(2*np.pi*rng.uniform(200,3000)*tm))*rng.uniform(.3,.8)
    return bp(x,300,9000)
def timbre():  # ding-dong de puerta
    n=int(1.6*SR); t=tt(n); x=np.zeros(n)
    for f0,t0 in ((659,0),(523,.45)):
        i=int(t0*SR); tm=t[:n-i]; x[i:]+=(np.sin(2*np.pi*f0*tm)+.4*np.sin(2*np.pi*f0*2.76*tm)*np.exp(-tm*6))*np.exp(-tm*2.2)
    return x*.6
def vibra():  # móvil vibrando sobre una mesa: dos zumbidos
    n=int(.75*SR); t=tt(n); e=((t<.28)|((t>.4)&(t<.68))).astype(float); e=sosfilt(butter(1,60,'low',fs=SR,output='sos'),e)
    return (np.tanh(3*np.sin(2*np.pi*155*t))*.5+bp(rng.standard_normal(n),200,900)*.35)*e
def zarpa():  # cuatro garras rasgando
    n=int(.6*SR); x=np.zeros(n)
    for k in range(4):
        i=int(k*.035*SR); m=int(.32*SR); tm=tt(m); x[i:i+m]+=bp(rng.standard_normal(m),900+k*500,7000)*np.exp(-tm*11)*np.minimum(1,tm*60)
    return x*.8
def grunido():  # gruñido grave de lobo
    n=int(2.2*SR); t=tt(n); f=62+14*np.sin(2*np.pi*.7*t)+3*rng.standard_normal(n).cumsum()/np.sqrt(n); ph=2*np.pi*np.cumsum(f)/SR
    src=sum(np.sin(k*ph)/k**.7 for k in range(1,22)); am=.55+.45*np.sin(2*np.pi*(23+3*np.sin(2*np.pi*.9*t))*t)
    x=bp(src,90,700)*am+bp(src,900,2200)*am*.25+bp(rng.standard_normal(n),300,1800)*am*.35
    return np.tanh(x*1.2)*np.sin(np.pi*np.minimum(1,t/2.2))**.8*.7
def viento(d=5.0):  # aire frío de fondo
    n=int(d*SR); t=tt(n); g=.5+.5*np.sin(2*np.pi*.17*t+1)*np.sin(2*np.pi*.31*t)
    return (bp(rng.standard_normal(n),180,700)*(.4+g)+bp(rng.standard_normal(n),900,1600)*g*.4)*np.minimum(1,np.minimum(t/.8,(d-t)/.8))*.6
def rasga():  # papel que se rompe
    n=int(.95*SR); t=tt(n); g=np.repeat(rng.uniform(.1,1,n//220+1),220)[:n]
    return bp(rng.standard_normal(n),1200,9000)*g*np.minimum(1,t*25)*np.exp(-np.maximum(0,t-.55)*9)*.9
def sello():  # sello de goma contra la mesa
    n=int(.6*SR); t=tt(n); return np.tanh((np.sin(2*np.pi*np.cumsum(70+120*np.exp(-t*40))/SR)*np.exp(-t*11)+bp(rng.standard_normal(n),400,3500)*np.exp(-t*60)*1.3)*1.8)
def subida(d=1.6):  # tensión que crece y se corta de golpe
    n=int(d*SR); t=tt(n); return (bp(rng.standard_normal(n),800,7000)*(t/d)**3+np.sin(2*np.pi*np.cumsum(110+330*(t/d)**2)/SR)*(t/d)**2*.35)*.8
def dorado():  # algo se vuelve de oro: campanas metálicas que suben en cascada y dejan brillo
    n=int(2.4*SR); x=np.zeros(n); fr=[523,659,784,988,1175,1568,1976,2637,3136,3951]
    for k,f in enumerate(fr):
        i=int(k*.055*SR); tm=tt(n-i); x[i:]+=sum(np.sin(2*np.pi*f*r*tm)*g*np.exp(-tm*d) for r,g,d in ((1,1,2.2),(2.76,.35,4),(5.4,.12,7)))*.16
    t=tt(n); return x+bp(rng.standard_normal(n),6000,12000)*np.exp(-t*2.2)*np.minimum(1,t*8)*(.6+.4*np.sin(2*np.pi*11*t))*.22
def telefono(d=3.0):  # móvil sonando: tono + vibración sobre la mesa
    n=int(d*SR); t=tt(n); on=((t%1.5)<.8).astype(float); on=sosfilt(butter(1,60,'low',fs=SR,output='sos'),on)
    mel=np.where((t*8).astype(int)%2,np.sin(2*np.pi*1047*t),np.sin(2*np.pi*1319*t))
    return on*(mel*.35+np.sign(np.sin(2*np.pi*150*t))*bp(rng.standard_normal(n),100,600)*.5)
def aullido():
    n=int(3.2*SR); t=tt(n); f=np.interp(t,[0,.5,1.3,2.3,3.2],[270,430,470,440,300])*(1+.008*np.sin(2*np.pi*5.2*t)); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)+.45*np.sin(2*ph)+.16*np.sin(3*ph)+bp(rng.standard_normal(n),400,1500)*.12; x*=np.interp(t,[0,.35,2.2,3.2],[0,1,.8,0])
    for dl,g in ((.11,.35),(.23,.25),(.41,.16)):  # eco de montaña
        k=int(dl*SR); y=np.zeros(n); y[k:]=x[:-k]; x=x+y*g
    return x*.55
def tension(d=4.0):  # zumbido grave que crece
    n=int(d*SR); t=tt(n); x=sum(np.sin(2*np.pi*f*t+p) for f,p in ((55,0),(58.3,1),(82.4,2),(110.7,.5)))*.3
    return (x+bp(rng.standard_normal(n),60,300)*.3)*(t/d)**1.5
lib={'dorado':(dorado,0,.6),'telefono':(telefono,0,.4),'aullido':(aullido,0,.4),'tension':(tension,0,.55),'grunido':(grunido,0,.75),'viento':(viento,0,.3),'rasga':(rasga,0,.7),'sello':(sello,0,.9),'subida':(subida,0,.45),'vibra':(vibra,0,.5),'zarpa':(zarpa,-.03,.8),'timbre':(timbre,0,.45),'bomba':(bomba,-.45,.9),'noticiero':(noticiero,0,.5),'reloj':(reloj,0,.35),'glitch':(glitch,0,.45),'whoosh':(whoosh,-.12,.55),'impact':(boom,0,.8),'boom':(boom,0,.55),'pop':(pop,0,.35),'tick':(tick,0,.3),'rise':(rise,-.9,.4),'scan':(scan,0,.35),'teclas':(teclas,0,.22),'ding':(ding,0,.3),'caja':(caja,0,.45),'latido':(latido,0,.6)}
for e in ev['ev']:
    f,off,g=lib[e['k']]; add(f(e['d']) if 'd' in e else f(),e['t']+off,g,rng.uniform(-.2,.2))
out=np.stack([L,R],1)[:int(SR*ev['tot'])]; out/=max(1,np.abs(out).max()*1.05); sf.write(sys.argv[2],out,SR); print(sys.argv[2])

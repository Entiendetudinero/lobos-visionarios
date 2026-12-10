# Pistas propias estilo videojuego (chiptune 8-bit) - 100% generadas por código, sin derechos de terceros.
# Uso: python3 musica-8bit.py <segundos> <salida.wav> [arcade|navidad]
import numpy as np, soundfile as sf, sys
SR=44100; DUR=float(sys.argv[1]); OUT=sys.argv[2]; VAR=sys.argv[3] if len(sys.argv)>3 else "arcade"
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(3)
def mtof(m): return 440*2**((m-69)/12)
def pulse(f,n,duty=0.5):
    ph=(np.arange(n)*f/SR)%1; return np.where(ph<duty,1.0,-1.0)
def tri(f,n):
    ph=(np.arange(n)*f/SR)%1; return 4*np.abs(ph-0.5)-1
def env(n,a=0.003,d=0.08,s=0.6,rel=0.03):
    t=np.arange(n)/SR; e=np.minimum(1,t/a); e=np.where(t>a,s+(1-s)*np.exp(-(t-a)/d),e)
    r=int(rel*SR); e[-r:]*=np.linspace(1,0,r) if n>r else 1; return e
def add(sig,start,pan=0.0,g=1.0):
    i=int(start*SR)
    if i>=N: return
    j=min(N,i+len(sig)); s=sig[:j-i]*g; L[i:j]+=s*(1-pan); R[i:j]+=s*(1+pan)
def note(m,start,dur,kind="sq",duty=0.5,g=0.1,pan=0.0,vib=False):
    n=int(dur*SR)
    if m is None or n<10: return
    f=mtof(m)
    if vib: f=f*(1+0.006*np.sin(2*np.pi*6*np.arange(n)/SR)); ph=np.cumsum(f)/SR%1; x=np.where(ph<duty,1.0,-1.0)
    else: x=tri(f,n) if kind=="tri" else pulse(f,n,duty)
    add(x*env(n),start,pan,g)
def noise(start,dur,g,decay):
    n=int(dur*SR); x=rng.choice([-1.0,1.0],n); x=np.repeat(x[::4],4)[:n]  # ruido "NES" de baja resolución
    add(x*np.exp(-np.arange(n)/SR/decay),start,0,g)
def kick(start):
    n=int(0.12*SR); t=np.arange(n)/SR; f=60+300*np.exp(-t/0.02)
    add(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t/0.05),start,0,0.22)

if VAR=="arcade":   # La menor heroico, 150 BPM
    BPM=150; prog=[57,53,48,55]          # Am F C G
    mel=[69,None,72,74,76,None,74,72, 69,None,72,74,72,None,69,67, 65,None,69,72,74,None,72,69, 67,None,71,74,79,None,77,76]
else:               # "navidad": Do mayor alegre con campanitas, 132 BPM
    BPM=132; prog=[48,57,53,55]          # C Am F G
    mel=[76,79,84,79,76,None,74,76, 72,76,81,76,72,None,71,72, 69,72,77,72,74,None,76,77, 79,None,74,None,71,74,79,None]
b=60/BPM; e8=b/2; bars=int(DUR/(4*b))+1
for bar in range(bars):
    s=bar*4*b; root=prog[bar%4]
    third=root+(3 if VAR=="arcade" and bar%4==0 else 4); fifth=root+7
    for k in range(8):                    # bajo triangular en corcheas con salto de octava
        note(root-12+(12 if k%2 else 0),s+k*e8,e8*0.9,"tri",g=0.32)
    for k in range(16):                   # arpegio rápido (pulso 12,5 %)
        m=[root+12,third+12,fifth+12,root+24][k%4]
        note(m,s+k*e8/2,e8/2*0.95,duty=0.125,g=0.035,pan=0.4)
    if bar>=1:                            # melodía principal (pulso 25 %) desde el compás 2
        seg=mel[(bar%4)*8:(bar%4)*8+8]
        for k,m in enumerate(seg):
            ln=e8*(2 if k+1<8 and seg[k+1] is None else 1)*0.92
            note(m,s+k*e8,ln,duty=0.25,g=0.075,pan=-0.25,vib=True)
            note(m,s+k*e8+e8*0.75,ln,duty=0.25,g=0.02,pan=0.4)   # eco
    for k in range(4):                    # batería de ruido
        kick(s+k*b) if k in (0,2) else noise(s+k*b,0.15,0.16,0.04)
        noise(s+k*b+e8,0.04,0.05,0.008)
    if VAR=="navidad":                    # cascabeles
        for k in range(8): noise(s+k*e8+e8/2,0.05,0.03,0.01)
        if bar%2==0: note(root+36,s,b*2,duty=0.5,g=0.03,pan=0.5)
# intro y fundido
g=np.ones(N); g[:int(0.3*SR)]=np.linspace(0,1,int(0.3*SR)); f=int(1.5*SR); g[-f:]=np.linspace(1,0,f)
st=np.stack([L*g,R*g],1); st/=np.max(np.abs(st))+1e-9; st*=0.85
sf.write(OUT,st,SR); print(OUT,DUR,VAR)

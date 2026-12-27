#!/usr/bin/env python3
"""Reel «5 palabras para la foto de tu producto». Uso: build.py guion.json salida_dir
Voz Alex (Kokoro em_alex, '|' = pausa) → voz.wav, data.json (tramos y frases con tiempos), eventos.json (sfx)."""
import json,sys,os,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
G=json.load(open(sys.argv[1]));O=sys.argv[2];os.makedirs(O,exist_ok=True)
C=os.path.expanduser('~/.cache/kokoro/');k=Kokoro(C+'kokoro-v1.0.onnx',C+'voices-v1.0.bin')
FON={'ia':'ˈia'}
SR=24000;PAUSA=.3;GAP=.45;INTRO=.9;out=[np.zeros(int(INTRO*SR))];t=INTRO;tramos=[];ev=[]
for i,g in enumerate(G):
  parts=[p.strip() for p in g['voz'].split('|') if p.strip()];t0=t;fr=[]
  for p in parts:
    a,sr=k.create(p,voice='em_alex',speed=1.05,lang='es');fr.append({'t0':t,'t1':t+len(a)/sr,'txt':p});out+= [a,np.zeros(int(PAUSA*sr))];t+=len(a)/sr+PAUSA
  extra=.5 if g['k'] in('p5','split') else 0
  out.append(np.zeros(int((GAP+extra)*SR)));t+=GAP+extra
  tramos.append({**g,'t0':t0,'t1':t,'frases':fr})
voz=np.concatenate(out);tot=t+1.6;voz=np.concatenate([voz,np.zeros(int(1.6*SR))]);sf.write(f'{O}/voz.wav',voz,SR)
for tr in tramos:
  K=tr['k'];a=tr['t0']
  if K=='hook':ev+= [{'k':'impact','t':.05},{'k':'glitch','t':1.0}]
  elif K=='regla':ev+= [{'k':'whoosh','t':a-.1},{'k':'teclas','t':a+.2,'d':1.4}]
  elif K.startswith('p'):ev+= [{'k':'whoosh','t':a-.15},{'k':'teclas','t':a+.25,'d':.9},{'k':'pop','t':a+1.3}]+([{'k':'ding','t':a+1.4}] if K=='p5' else [])
  elif K=='split':ev+= [{'k':'impact','t':a-.05}]
  elif K=='cta':ev+= [{'k':'pop','t':a+.3},{'k':'pop','t':tr['frases'][1]['t0']}]
  elif K=='outro':ev+= [{'k':'rise','t':a-.4}]
json.dump({'tot':tot,'tramos':tramos},open(f'{O}/data.json','w'),ensure_ascii=False);json.dump({'tot':tot,'ev':ev},open(f'{O}/eventos.json','w'))
print(f'{tot:.1f} s')

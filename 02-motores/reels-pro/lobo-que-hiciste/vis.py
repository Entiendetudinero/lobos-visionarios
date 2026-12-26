#!/usr/bin/env python3
"""Visemas de la boca de Anderson para todo el reel: whisper (palabras) en sus frases → reglas del español (avatar-3d/visemes.py).
Uso (python con faster_whisper): vis.py data.json carpeta_voces salida_vis.json"""
import json,sys,subprocess,os
from faster_whisper import WhisperModel
D=json.load(open(sys.argv[1]));VD=sys.argv[2];out=sys.argv[3];m=WhisperModel('small',device='cpu',compute_type='int8')
words=[]
for l in D['lines']:
    if l['who']!='A':continue
    s,_=m.transcribe(f"{VD}/{l['i']:02d}.wav",language='es',word_timestamps=True)
    off=None
    for seg in s:
        for w in seg.words:
            if off is None: off=w.start
            words.append([l['t0']+w.start-off+0.02,l['t0']+w.end-off+0.02,w.word.strip()])
N=int(D['tot']*30)+2;json.dump(words,open('/tmp/_w.json','w'));json.dump([0]*N,open('/tmp/_e.json','w'))
V=os.environ.get('VISEMES','/mnt/project-files/lobos-visionarios/02-motores/avatar-3d/visemes.py')
subprocess.run(['python3',V,'/tmp/_w.json','/tmp/_e.json',out],check=True);print(len(words),'palabras')

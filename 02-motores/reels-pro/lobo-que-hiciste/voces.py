#!/usr/bin/env python3
"""Voces de «Lobo, ¿qué hiciste?». Uso: voces.py L|A dialogo.json carpeta [indices]
Cada línea: [quien, subtítulo, (texto hablado opcional; '|' = pausa de 0,32 s)]. L = Kokoro em_alex; A = voz clonada de Anderson (Chatterbox, venv /tmp/cb).
A: genera con varias semillas y se queda con la que whisper transcribe igual al texto (evita repeticiones)."""
import json,sys,os,re,numpy as np,soundfile as sf
who,dj,out=sys.argv[1],sys.argv[2],sys.argv[3];sel=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
D=json.load(open(dj));os.makedirs(out,exist_ok=True);PAUSA=.32
todo=[(i,l) for i,l in enumerate(D) if l[0]==who and (sel is None or i in sel)]
norm=lambda s:re.sub(r'[^a-záéíóúñü ]','',s.lower()).split()
if who=='L':
  from kokoro_onnx import Kokoro
  C=os.path.expanduser('~/.cache/kokoro/');k=Kokoro(C+'kokoro-v1.0.onnx',C+'voices-v1.0.bin')
  # palabras inglesas con su pronunciación real (no "españolizada"): fonemas IPA directos
  FON={'instagram':'ˈinstaɡɾam','facebook':'fˈeisbuk','youtube':'jutˈub','tiktok':'tˈiktok','reel':'rˈil','ril':'rˈil','reels':'rˈils','shorts':'ʃˈoɾts','chatgpt':'tʃˌat dʒˌi pi tˈi','online':'onlˈain'}
  def fon(p):
    out=[];buf=[]
    for w in re.split(r'(\s+)',p):
      key=re.sub(r'[^a-z]','',w.lower())
      if key in FON:
        if ''.join(buf).strip():out.append(k.tokenizer.phonemize(''.join(buf),'es'))
        buf=[];pre=re.match(r'^\W*',w).group();post=re.search(r'\W*$',w).group();out.append(pre+FON[key]+post)
      else:buf.append(w)
    if ''.join(buf).strip():out.append(k.tokenizer.phonemize(''.join(buf),'es'))
    return ' '.join(out)
  for i,l in todo:
    parts=[p.strip() for p in (l[2] if len(l)>2 else l[1]).split('|') if p.strip()];seg=[]
    for p in parts:
      a,sr=k.create(fon(p),voice='em_alex',speed=1.04,is_phonemes=True);seg+=[a,np.zeros(int(PAUSA*sr))]
    sf.write(f'{out}/{i:02d}.wav',np.concatenate(seg[:-1]),sr);print(i,flush=True)
else:
  import torch,torchaudio as ta
  from chatterbox.mtl_tts import ChatterboxMultilingualTTS
  from faster_whisper import WhisperModel
  torch.set_num_threads(4);m=ChatterboxMultilingualTTS.from_pretrained(device="cpu");W=WhisperModel('small',device='cpu',compute_type='int8')
  REF="/mnt/project-files/lobos-visionarios/01-marca/avatar-anderson/voz/referencia-clonado-v2.wav"
  for i,l in todo:
    txt=l[2] if len(l)>2 else l[1];best=None
    for sd in (7,21,33,45,58):
      torch.manual_seed(sd+i);x=m.generate(txt.replace('|',','),language_id="es",audio_prompt_path=REF,exaggeration=0.6,cfg_weight=0.3)
      ta.save('/tmp/_v.wav',x,m.sr);s,_=W.transcribe('/tmp/_v.wav',language='es',word_timestamps=True);s=list(s)
      got=norm(' '.join(y.text for y in s));want=norm(txt);end=max([w.end for y in s for w in y.words] or [x.shape[1]/m.sr])
      ok=got==want;print(i,sd,ok,got,flush=True)
      if ok or best is None: best=(x[:, :int((end+.25)*m.sr)],ok)
      if ok:break
    ta.save(f'{out}/{i:02d}.wav',best[0],m.sr)

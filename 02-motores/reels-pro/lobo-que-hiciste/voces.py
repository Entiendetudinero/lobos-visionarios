import json,sys,numpy as np,soundfile as sf
D=json.load(open('sys.argv[2] if len(sys.argv)>2 else 'piloto-dialogo.json''))
if sys.argv[1]=='L':
  from kokoro_onnx import Kokoro;import os
  C=os.path.expanduser('~/.cache/kokoro/');k=Kokoro(C+'kokoro-v1.0.onnx',C+'voices-v1.0.bin')
  for i,(w,t) in enumerate(D):
    if w!='L':continue
    a,sr=k.create(t,voice='em_alex',speed=1.08,lang='es');sf.write(f'/tmp/lqh/voz/{i:02d}.wav',a,sr);print(i,len(a)/sr,flush=True)
else:
  import torch,torchaudio as ta
  from chatterbox.mtl_tts import ChatterboxMultilingualTTS
  torch.set_num_threads(3);m=ChatterboxMultilingualTTS.from_pretrained(device="cpu")
  for i,(w,t) in enumerate(D):
    if w!='A':continue
    torch.manual_seed(7+i)
    x=m.generate(t,language_id="es",audio_prompt_path="/mnt/project-files/lobos-visionarios/01-marca/avatar-anderson/voz/referencia-clonado-v2.wav",exaggeration=0.6,cfg_weight=0.3)
    ta.save(f'/tmp/lqh/voz/{i:02d}.wav',x,m.sr);print(i,x.shape[1]/m.sr,flush=True)

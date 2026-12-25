import json,torch,torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(4)
m=ChatterboxMultilingualTTS.from_pretrained(device="cpu")
REF="/mnt/project-files/lobos-visionarios/01-marca/avatar-anderson/voz/referencia-clonado-v2.wav"
lines=["¡Hola, familia! Bienvenidos a Lobos Noticias.",
"Soy el lobo de la manada, y desde hoy te cuento cada semana lo que pasa en la inteligencia artificial.",
"Y lo más importante: cómo usarlo para vender más, desde tu móvil.",
"Esto apenas empieza. Quédate cerca."]
torch.manual_seed(7);out=[];tl=[];t=0
for i,l in enumerate(lines):
    w=m.generate(l,language_id="es",audio_prompt_path=REF,exaggeration=0.5,cfg_weight=0.3)
    d=w.shape[1]/m.sr;tl.append([round(t,2),round(t+d,2),l]);t+=d+0.4
    out+=[w,torch.zeros(1,int(0.4*m.sr))];print(i,round(d,2),flush=True)
ta.save("/tmp/vz/lobo.wav",torch.cat(out,1),m.sr);json.dump(tl,open("/tmp/vz/tl.json","w"),ensure_ascii=False)

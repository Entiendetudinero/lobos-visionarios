#!/usr/bin/env python3
"""Crea pistas nuevas con ACE-Step 1.5 (IA gratis, licencia MIT, sirve sin tarjeta gráfica: 1-2 min por pista de 40 s, 15 GB de RAM).
Uso: musica-ia.py pistas.json carpeta/      Instalar: uv pip install torch diffusers==0.44.0 transformers accelerate soundfile
pistas.json: [{"n": nombre, "p": descripción en inglés, "l": letra o partes, "v": idioma, "d": segundos, "bpm": 90, "k": "F minor", "s": semilla}]
Reglas:
- En "p": estilo, emoción, instrumentos y textura (crisp, airy, warm). El tempo y el tono van en "bpm" y "k", no en "p".
- En "l": partes como "[Intro - ticking clock]", "[Build-Up]", "[Drop]", "[Outro]" para que la música evolucione; sin voz, "[Instrumental]".
- Hacer 2 o 3 semillas y elegir. Después, siempre, acabado-musica.py. Las cantadas: comprobar la letra con Whisper."""
import json, sys, time, torch, soundfile as sf
from pathlib import Path
from diffusers import AceStepPipeline
p = AceStepPipeline.from_pretrained('ACE-Music/acestep-v15-xl-turbo-diffusers', torch_dtype=torch.bfloat16)
if torch.cuda.is_available(): p.enable_model_cpu_offload()
sal = Path(sys.argv[2]); sal.mkdir(parents=True, exist_ok=True)
for j in json.load(open(sys.argv[1])):
    t = time.time(); s = j.get('s', 1)
    a = p(prompt=j['p'], lyrics=j.get('l', '[Instrumental]'), vocal_language=j.get('v', 'unknown'), audio_duration=float(j.get('d', 40)), num_inference_steps=8,
          bpm=j.get('bpm'), keyscale=j.get('k'), timesignature='4', generator=torch.Generator().manual_seed(s)).audios
    f = sal / f"{j['n']}.wav"; sf.write(f, a[0].float().cpu().numpy().T, 48000); print(f, round(time.time() - t), 's', flush=True)

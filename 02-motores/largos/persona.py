#!/usr/bin/env python3
"""El oro solo cubre a la persona del clip, no el fondo. Lo llama render.js cuando la escena lleva "oro": {"persona": true}.
Uso: python3 persona.py clips/x clips/x-oro   (modelo U2-Net human seg, Apache 2.0; se descarga la primera vez)"""
import sys, urllib.request
from pathlib import Path
import numpy as np, onnxruntime as ort
from PIL import Image, ImageChops, ImageFilter
M = Path.home() / ".cache/u2/hs.onnx"
if not M.exists():
    M.parent.mkdir(parents=True, exist_ok=True); urllib.request.urlretrieve("https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx", M)
s = ort.InferenceSession(str(M), providers=["CPUExecutionProvider"]); ent = s.get_inputs()[0].name
F = sorted(Path(sys.argv[1]).glob("*.jpg")); PASO = 3
def mascara(f):
    a = np.asarray(Image.open(f).convert("RGB").resize((320, 320), Image.BILINEAR), np.float32); a = (a / max(a.max(), 1) - (.485, .456, .406)) / (.229, .224, .225)
    m = s.run(None, {ent: a.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min() + 1e-6)
    return Image.fromarray((np.clip((m - .25) / .5, 0, 1) * 255).astype(np.uint8))
claves = list(range(0, len(F), PASO)) + [len(F) - 1]; K = {i: mascara(F[i]) for i in dict.fromkeys(claves)}
for i, f in enumerate(F):
    a = i // PASO * PASO; b = min(a + PASO, len(F) - 1); m = K[a] if b == a else Image.blend(K[a], K[b], (i - a) / (b - a))
    o = Path(sys.argv[2]) / f.name; im = Image.open(f).convert("RGB"); m = m.resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    Image.composite(Image.open(o).convert("RGB"), im, m).save(o, quality=93)
print(len(F), "cuadros")

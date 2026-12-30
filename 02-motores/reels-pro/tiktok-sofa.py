#!/usr/bin/env python3
"""Vídeo corto de un solo plano: persona real (clip con cualquier fondo) recortada con RVM sobre un salón, con el sofá y el lobo detrás.
Uso: python3 tiktok-sofa.py carpeta salida.mp4 [t1 t2 …]   (con tiempos: solo guarda esos fotogramas)
Carpeta: src/ (persona), room/ (salón), sofa.png (sofá en croma verde), rvm.onnx (RobustVideoMatting, GPL-3)."""
import sys, os, subprocess, numpy as np, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, OUT = sys.argv[1], sys.argv[2]; TS = [float(x) for x in sys.argv[3:]]; AQ = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 30, 12
TXT = [(0, 3, ["¿Pasas mucho", "tiempo en TikTok?"], 0), (3, 7, ["Ese rato también", "sirve para crear tu", "*negocio digital*", "desde casa"], 1),
       (7, 10, ["Lleva trabajo.", "El primer paso, gratis:", "*comenta IA* en mi", "Instagram"], 1), (10, 12, ["¿Desde qué país", "nos ves?"], 1)]
EMO = {0: "🤔", 3: "🌍"}
def fuente(t):
    f = ImageFont.truetype(AQ + "/Montserrat.ttf" if os.path.exists(AQ + "/Montserrat.ttf") else D + "/m.ttf", t)
    try: f.set_variation_by_axes([900])
    except Exception: pass
    return f
def emoji(e, t):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109); im = Image.new("RGBA", (136, 128)); ImageDraw.Draw(im).text((0, 0), e, font=f, embedded_color=True); return im.resize((t, int(t * 128 / 136)), Image.LANCZOS)
def cartel(i):
    L = TXT[i][2]; T = 98 if len(L) == 2 else 82; f = fuente(T); im = Image.new("RGBA", (W, 520)); d = ImageDraw.Draw(im); y = 20 if len(L) > 2 else 90
    for j, l in enumerate(L):
        az = "*" in l; tr = [(p, k % 2) for k, p in enumerate(l.split("*")) if p]; an = sum(d.textlength(p, font=f) for p, _ in tr); e = EMO.get(i) if j == len(L) - 1 else None
        s = f
        mx = 940 - (T + 18 if e else 0)
        if an > mx: s = fuente(int(T * mx / an)); an = sum(d.textlength(p, font=s) for p, _ in tr)
        x = (W - an - (T + 18 if e else 0)) / 2
        for p, c in tr:
            d.text((x, y), p, font=s, fill="#5cc0ff" if c else "white", stroke_width=9, stroke_fill="#06101f"); x += d.textlength(p, font=s)
        if e: im.alpha_composite(emoji(e, T), (int(x + 18), int(y + 14)))
        y += int(T * 1.18)
    sh = Image.new("RGBA", im.size); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7))); sh.alpha_composite(im); return sh
C = [cartel(i) for i in range(4)]
# sofá: quita el croma verde y su reflejo
s = np.asarray(Image.open(D + "/sofa.png").convert("RGB")).astype(np.float32); g = s[..., 1] - np.maximum(s[..., 0], s[..., 2]); a = np.clip(1 - (g - 6) / 22, 0, 1)
gris = (np.abs(s.max(-1) - s.min(-1)) < 40) & (s.max(-1) > 120); a[gris] = 0; a[: int(.5 * a.shape[0])] = 0
s[..., 1] = np.minimum(s[..., 1], np.maximum(s[..., 0], s[..., 2])); SOFA = Image.fromarray(np.dstack([s * [.62, .6, .66], a * 255]).clip(0, 255).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(1.6))
sa = SOFA.getchannel("A").filter(ImageFilter.MinFilter(3)); SOFA.putalpha(sa); SOFA = SOFA.resize((2208, 1242), Image.LANCZOS)
LO = Image.open(AQ + "/lobo3d-izq.png").convert("RGBA"); lh = 1560; LO = LO.resize((int(353 * lh / 900), lh), Image.LANCZOS)
la = np.asarray(LO).astype(np.float32); la[..., :3] = la[..., :3] * [1.0, .93, .86] * .92; LO = Image.fromarray(la.clip(0, 255).astype(np.uint8), "RGBA")
yy = np.linspace(0, 1, H)[:, None, None]; som = np.interp(yy, [0, .06, .27, .34, .775, .85, 1], [.55, .42, .34, 0, 0, .95, 1])
SES = ort.InferenceSession(D + "/rvm.onnx", providers=["CPUExecutionProvider"]); rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
ESC, BASE, CX = .80, 1650, 625
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
N = DUR * FPS; NS = len(os.listdir(D + '/src'))  # si el clip es más corto que el vídeo, vuelve hacia atrás
quiero = {int(t * FPS) for t in TS}
ff = None if TS else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for n in range(N):
    if TS and n > max(quiero): break
    if TS and not any(0 <= q - n < 6 for q in quiero): continue
    t = n / FPS; p = Image.open(f"{D}/src/{1 + (n if n < NS else 2 * NS - 2 - n):04d}.jpg").convert("RGB"); x = np.asarray(p).astype(np.float32).transpose(2, 0, 1)[None] / 255
    fgr, pha, *rec = SES.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": np.array([.3], np.float32)})
    if TS and n not in quiero: continue
    f = fgr[0].transpose(1, 2, 0) * [1.02, .98, .95]; al = np.clip((pha[0, 0] - .06) / .88, 0, 1)
    PER = Image.fromarray((np.dstack([f, al]) * 255).clip(0, 255).astype(np.uint8), "RGBA"); PER = PER.resize((int(1920 * ESC), int(1080 * ESC)), Image.LANCZOS)
    im = Image.open(f"{D}/room/{n+1:04d}.jpg").convert("RGB").resize((1536, 1920)).crop((228, 0, 1308, 1920)).convert("RGBA")
    k = 1 + .006 * np.sin(t * 1.7); lo = LO.resize((int(LO.width * (1 + (k - 1) * .4)), int(LO.height * k)), Image.BICUBIC).rotate(.7 * np.sin(t * .85) - 1.2, Image.BICUBIC, center=(LO.width / 2, LO.height * .7))
    im.paste(lo, (-28, 545 + int(LO.height * (1 - k))), lo)
    im.paste(SOFA, (CX - 1180, 440), SOFA)
    sm = Image.new("L", im.size); sm.paste(PER.getchannel("A").point(lambda v: int(v * .5)), (CX - PER.width // 2 + 18, BASE - PER.height + 16)); im.paste((8, 8, 14), (0, 0), sm.filter(ImageFilter.GaussianBlur(22)))
    im.paste(PER, (CX - PER.width // 2, BASE - PER.height), PER)
    z = 1 + .05 * t / DUR; cw, ch = W / z, H / z; im = im.convert("RGB").resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * .55, (W + cw) / 2, (H - ch) * .55 + ch))
    im = Image.fromarray((np.asarray(im) * (1 - som) + np.array([5, 9, 18]) * som).clip(0, 255).astype(np.uint8)).convert("RGBA")
    for i, (a0, b0, _, anim) in enumerate(TXT):
        if a0 <= t < b0:
            e = ease((t - a0) / .22) if anim else 1; c = C[i]
            if e < 1: c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * e)))
            im.alpha_composite(c, (0, 118 + int((1 - e) * 40)))
    im = im.convert("RGB")
    if TS: im.save(f"{OUT}-{t:.1f}.jpg", quality=90)
    else: ff.stdin.write(im.tobytes())
if ff: ff.stdin.close(); ff.wait()

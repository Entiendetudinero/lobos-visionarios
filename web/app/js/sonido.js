// Aullido corto sintetizado con Web Audio (sin archivo de audio que descargar).
// iOS solo deja sonar audio creado durante un toque: llama a preparar() dentro del clic.
let audio;

export function preparar() {
  try {
    audio ??= new (window.AudioContext || window.webkitAudioContext)();
    audio.resume();
  } catch {}
}

export function aullar() {
  if (!audio) return;
  const t = audio.currentTime + 0.05;
  const salida = audio.createGain();
  salida.gain.setValueAtTime(0, t);
  salida.gain.linearRampToValueAtTime(0.22, t + 0.18);
  salida.gain.setValueAtTime(0.22, t + 1.3);
  salida.gain.exponentialRampToValueAtTime(0.001, t + 2.2);

  const filtro = audio.createBiquadFilter();
  filtro.type = 'lowpass';
  filtro.frequency.value = 1600;
  filtro.connect(salida).connect(audio.destination);

  // Vibrato del aullido
  const lfo = audio.createOscillator();
  const lfoGanancia = audio.createGain();
  lfo.frequency.value = 5.5;
  lfoGanancia.gain.value = 10;
  lfo.connect(lfoGanancia);

  for (const [tipo, volumen] of [['sine', 1], ['sawtooth', 0.18]]) {
    const osc = audio.createOscillator();
    const g = audio.createGain();
    osc.type = tipo;
    g.gain.value = volumen;
    osc.frequency.setValueAtTime(360, t);
    osc.frequency.exponentialRampToValueAtTime(640, t + 0.55);
    osc.frequency.setValueAtTime(640, t + 1.3);
    osc.frequency.exponentialRampToValueAtTime(430, t + 2.2);
    lfoGanancia.connect(osc.frequency);
    osc.connect(g).connect(filtro);
    osc.start(t);
    osc.stop(t + 2.3);
  }
  lfo.start(t);
  lfo.stop(t + 2.3);
}

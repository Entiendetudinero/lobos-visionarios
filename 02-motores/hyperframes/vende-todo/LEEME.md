# «Lo vende todo y no le queda nada» (borrador, 1 ene 2027)
40 s, voz clonada de Anderson y voz diseñada para la pastelera. Cuenta: 20 − 8 − 3 = 9; 9 ÷ 3 h = 3 $ la hora. Cartel corregido: 29 − 11 = 18; 18 ÷ 3 h = 6 $ la hora.
1. Frases limpias en una carpeta → `unir-voz.py carpeta voz.wav`; `sonido-cine.py sonido.json voz.wav ev.json mezcla.wav` con ev.json `{"tot":40.17,"ev":[]}`.
2. `preparar-clips.sh carpeta` (con `clips/`, `mezcla.wav` y `Caveat.woff2`; créditos en `largos/clips/vende-todo.creditos.txt`).
3. `hacer.py /tmp/hf/vende` y `hyperframes render --background`.
Prueba del encargo: Qwen2.5-1.5B (gratuito) dio 9 $ por tarta y 3 $ por hora.
Pie: «20 − 8 − 3 = 9. Entre 3 horas, 3 dólares la hora. ¿Has hecho ya tu cuenta? Guárdalo 🐺»
Sin aprobar: no programar hasta el sí de Anderson. Hueco propuesto: 12 ene, 19:40.

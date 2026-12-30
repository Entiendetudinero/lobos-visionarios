# «Todavía despierto» (reel, 56,7 s)
1. `cd 02-motores/largos && python3 bajar-clips.py elegir candidatos.json guion.json /tmp/w/td` con los clips de `clips/todavia-despierto.creditos.txt`.
2. En `/tmp/w/td` hacen falta también `mezcla.wav` (voz + `sonido-cine.py` con `sonido.json`) y `panel.png` (pantalla del robot).
3. `bash preparar-clips.sh /tmp/w/td` recorta, da color y mete la escena detrás de la puerta (el clip trae fondo verde).
4. `python3 hacer.py /tmp/hf/todavia` escribe el `index.html`; luego `hyperframes render --background -o salida.mp4`.

La voz clonada pasa siempre antes por `02-motores/voz-musica/limpia-clon.py` (quita el «shhh» del inicio de cada trozo) y sin pasos de aire en `sonido.json` (`"paso": false`).

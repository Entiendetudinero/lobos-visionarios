# Sonido de los reels

Motor: `02-motores/voz-musica/sonido-cine.py`. `reels-pro/hacer.sh` lo usa solo si el guion lleva `"sonido"` en alguna escena; sin él, el reel suena como siempre. Ejemplo completo: `reels-pro/piezas/muestra-sonido-cine.json`.

## Reglas
1. **Arranque distinto en cada reel.** El sonido entra en el segundo 0 y cuenta algo (vibra un móvil, llaman a la puerta). No repetir el arranque del reel anterior.
2. **El lugar se oye.** Si el vídeo muestra lluvia, metro u oficina, se pone su ambiente.
3. **Silencio antes de lo importante.** Uno o dos cortes de 0,5 a 1 s por reel, en un hueco de la voz. Más, cansa.
4. **La música cuenta la historia:** lejana en el problema (`energia` 0.2), abierta en la solución (`energia` 1), y puede cambiar de estilo.
5. **Se oye en un móvil.** Su altavoz casi no da graves: un golpe que solo tiene graves no existe. Medir por encima de 350 Hz.
6. **Misma firma al final:** aullido lejano y golpe antes del logo.

## Opciones
- `arranque`: mensaje, llamada, puerta, llaves, alarma, cinta, rebobina, lobo, moneda, golpe.
- `ambiente`: lluvia, ciudad, metro, noche, oficina, plato.
- `fx`: `[["portazo", 14.1, 0.8]]` = sonido, segundo dentro de la escena, volumen.
- `silencio`: `[[4.7, 5.35]]`, en segundos dentro de la escena. `voz.py` ajusta la duración: mirar los huecos de la voz ya generada.

**Voz clonada:** antes de mezclar, `limpia-clon.py voz.wav limpia.wav`; y en las escenas `"paso": false` o `"paso_grave"`, porque los pasos de aire suenan a «shhh» (Anderson, 31 dic).

# Música propia con IA

Pistas listas en `01-marca/musica/ia`. En el guion de un reel: `"musica": "ia-suspenso"` (también `ia-dolor`, `ia-logro`, `ia-noticiero`, `ia-latino`, `ia-himno`, esta última cantada: no ponerla bajo una voz). Si el vídeo es más largo que la pista, se repite con un fundido.

Pistas nuevas: `musica-ia.py` las crea, `acabado-musica.py` las prepara para el móvil (los dos en `02-motores/voz-musica`).

## Reglas, y de dónde salen
1. **Lo que atrapa es el cambio, no el agudo constante.** Un sonido de pronto más brillante o áspero capta la atención, pero uno más oscuro que el resto lo hace igual ([estudio, 5 experimentos de 15-20 personas](https://pmc.ncbi.nlm.nih.gov/articles/PMC10133446/)). Cambiar el brillo al empezar, en los giros y en el logro.
2. **Bajo la voz, la música deja sitio entre 1 y 4 kHz**, que es donde se entiende lo que se dice ([Sound on Sound](https://www.soundonsound.com/techniques/mixing-mobile)). `acabado-musica.py --voz` lo hace y lo devuelve en las pausas.
3. **El móvil no da graves:** se añaden sus armónicos entre 350 y 1400 Hz. Objetivo: un 30 % o más de la energía por encima de 350 Hz.
4. **Comprobar en mono:** muchos altavoces suenan así.
5. **Con música se atiende más que en silencio**; que sea más rápida no lo mejora con claridad ([estudio, 24 personas](https://pmc.ncbi.nlm.nih.gov/articles/PMC9713244)).
6. **Por partes:** intro, subida, golpe y final, 2 o 3 semillas, y elegir ([guía de ACE-Step](https://github.com/ACE-Step/ACE-Step-1.5)).
7. **No prometer efectos de frecuencias «mágicas»** (432 Hz, 528 Hz): no los hemos comprobado.

Licencia: ACE-Step es MIT y sus autores permiten el uso comercial. No publican la lista de música con la que aprendió.

# 06-manychat · Mensajes automáticos de Instagram

- `flujos.json`: los flujos (palabras, textos, etiquetas, regalo). Cuando montes uno en ManyChat, cambia su `estado` a `activo`.
- `manychat.py revisar`: avisa si un "Comenta X" de los próximos 14 días no tiene flujo activo o su regalo no existe. `--web` comprueba además que la página responde.
- `manychat.py textos IA`: imprime los textos del flujo, listos para pegar en ManyChat.
- Los regalos son páginas en `regalos/` servidas por GitHub Pages: https://entiendetudinero.github.io/lobos-visionarios/regalos/guia/ y /regalos/prompt/
- Si el regalo vive en la web, el flujo lleva además `enlace` con la dirección completa. La palabra IA entrega https://lobosvisionarios.es/gratis/ (código en `web/gratis/`).

ManyChat no deja crear flujos por API, por eso se montan a mano una vez (guía paso a paso en el Claude Doc del proyecto) y este archivo lleva el control.

#!/bin/bash
# Alternativa a GitHub Actions: ejecuta el publicador desde tu Mac.
# Requiere: el repo clonado en ~/lobos-visionarios, un archivo .env y git con acceso de escritura.
# Los archivos siguen sirviéndose desde GitHub Pages (Instagram necesita una URL pública).
set -euo pipefail
cd "$HOME/lobos-visionarios"
set -a; source .env; set +a
git pull --quiet --rebase
/usr/bin/python3 05-publicador/publicar.py publicar || true
git add -A 04-calendario 03-contenido
git diff --cached --quiet || (git commit -qm "publicador (Mac): calendario actualizado" && git push --quiet)

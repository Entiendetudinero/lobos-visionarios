#!/usr/bin/env bash
# Instala HyperFrames (Apache 2.0, gratis) y su manual en la carpeta que se le pase. Uso: preparar.sh /tmp/hf
set -euo pipefail
V=0.10.82; D=${1:?carpeta de trabajo}; mkdir -p "$D"
npm i --prefix "$D/cli" "hyperframes@$V" gsap@3.14.2
[ -d "$D/src" ] || git clone -q --depth 1 https://github.com/heygen-com/hyperframes.git "$D/src"
HYPERFRAMES_NO_TELEMETRY=1 "$D/cli/node_modules/.bin/hyperframes" telemetry disable
echo "CLI: $D/cli/node_modules/.bin/hyperframes · manual: $D/src/skills · piezas: $D/src/registry"

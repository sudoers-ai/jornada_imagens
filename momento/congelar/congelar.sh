#!/bin/sh
# Congela o momento v1-padrao-2026-09 num container descartavel
# python:3.11-slim, com as versoes travadas em requirements.txt (as mesmas
# dos cursos). Deterministico: rodar de novo produz os mesmos bytes.
#
# Uso:  ./congelar.sh [destino]
# Padrao do destino: ../v1-padrao-2026-09
set -e
AQUI=$(cd "$(dirname "$0")" && pwd)
RAIZ=$(cd "$AQUI/.." && pwd)
DEST="${1:-$RAIZ/v1-padrao-2026-09}"
mkdir -p "$DEST"
docker run --rm \
  -e PYTHONHASHSEED=0 \
  -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)" \
  -v "$RAIZ":/src:ro \
  -v "$DEST":/saida \
  python:3.11-slim \
  sh -c 'pip install --no-cache-dir -q -r /src/congelar/requirements.txt && python -I /src/congelar/congelar.py /saida && chown -R "${HOST_UID}:${HOST_GID}" /saida'
echo "ok: $DEST"

#!/bin/sh
# Congela UM momento seguinte num container descartavel python:3.11-slim, com as
# versoes travadas (as mesmas dos cursos). Sem vaga de laboratorio, sem subir
# servico. Deterministico: rodar de novo produz os mesmos bytes.
#
# Uso:  ./congelar_ext.sh <nome-do-momento> [destino]
# Padrao do destino: ../<nome-do-momento>
set -e
NOME="${1:?uso: congelar_ext.sh <nome-do-momento> [destino]}"
AQUI=$(cd "$(dirname "$0")" && pwd)
MOMENTO=$(cd "$AQUI/.." && pwd)
DEST="${2:-$MOMENTO/$NOME}"
mkdir -p "$DEST"
docker run --rm --memory=1g \
  -e PYTHONHASHSEED=0 \
  -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)" \
  -v "$MOMENTO":/src:ro \
  -v "$DEST":/saida \
  python:3.11-slim \
  sh -c 'pip install --no-cache-dir -q -r /src/extensoes/requirements.txt && python -I /src/extensoes/congelar_ext.py "'"$NOME"'" /saida && chown -R "${HOST_UID}:${HOST_GID}" /saida'
echo "ok: $DEST"

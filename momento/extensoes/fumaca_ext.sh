#!/bin/sh
# Prova de fumaca da imagem so de dados de um momento seguinte.
# Sobe um container descartavel, recomputa o sha256 de cada arquivo DENTRO do
# container e compara com o MOMENTO.json; confere versoes travadas, md5 do
# gerador e a coerencia do resumo. Sai != 0 se algo nao bate.
set -eu
NOME="${1:?uso: fumaca_ext.sh <nome-do-momento> [ref]}"
REF="${2:-ghcr.io/sudoers-ai/liga-dados:$NOME}"
DIR="$(cd "$(dirname "$0")" && pwd)"
MOM="/momento/$NOME"
echo "[fumaca] imagem: $REF"
if [ "$NOME" = "v1-historico-2020" ]; then
  somas=$(docker run --rm "$REF" sh -c "cd $MOM && sha256sum MOMENTO.json serie.csv")
else
  somas=$(docker run --rm "$REF" sh -c "cd $MOM && sha256sum MOMENTO.json *.csv carga_oltp.sql universo/*.csv")
fi
docker run --rm "$REF" cat "$MOM/MOMENTO.json" | python3 -I "$DIR/conferidor_ext.py" "$somas"

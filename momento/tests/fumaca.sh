#!/bin/sh
# Prova de fumaca da imagem so de dados do momento.
# Sobe um container descartavel, confere a versao do busybox, recomputa o
# sha256 de cada arquivo DENTRO do container (raiz OLTP + universo/) e compara
# com o MOMENTO.json; confere ainda as versoes travadas (Faker/numpy), o md5
# do gerador, as contagens e o resumo do universo. Sai != 0 se algo nao bate.
set -eu
REF="${1:-ghcr.io/sudoers-ai/liga-dados:v1-padrao-2026-09}"
DIR="$(cd "$(dirname "$0")" && pwd)"
MOM=/momento/v1-padrao-2026-09
echo "[fumaca] imagem: $REF"

docker run --rm "$REF" busybox 2>/dev/null | head -1 || true

somas=$(docker run --rm "$REF" sh -c "cd $MOM && sha256sum MOMENTO.json *.csv carga_oltp.sql universo/*.csv")
docker run --rm "$REF" cat "$MOM/MOMENTO.json" | python3 -I "$DIR/conferidor.py" "$somas"

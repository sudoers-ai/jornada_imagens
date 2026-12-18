#!/usr/bin/env bash
# Sentinela dos momentos: um momento publicado e IMUTAVEL. Para cada momento
# listado em .github/momentos-publicados.txt (linhas "<nome> <sha256>"), calcula
# o sha256 do conteudo de momento/<nome>/ e compara. Divergencia reprova.
# Arquivo vazio (nenhum momento publicado ainda) => passa.
set -euo pipefail

lista=".github/momentos-publicados.txt"
if [ ! -s "$lista" ] || ! grep -qvE '^[[:space:]]*(#|$)' "$lista"; then
  echo "sentinela-momentos: nenhum momento publicado listado (nada a conferir)"
  exit 0
fi

falhas=0
while read -r nome esperado; do
  case "$nome" in ''|\#*) continue ;; esac
  dir="momento/$nome"
  if [ ! -d "$dir" ]; then
    echo "::error::momento publicado sumiu: $dir"
    falhas=1
    continue
  fi
  # sha256 determinista: dos sha256 de cada arquivo, ordenados pelo caminho
  atual=$(cd "$dir" && find . -type f -print0 | sort -z \
    | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
  if [ "$atual" != "$esperado" ]; then
    echo "::error::momento $nome mudou (esperado $esperado, atual $atual)"
    falhas=1
  else
    echo "ok: momento $nome imutavel ($atual)"
  fi
done < "$lista"

[ "$falhas" -eq 0 ] || { echo "sentinela-momentos: REPROVOU"; exit 1; }
echo "sentinela-momentos: ok"

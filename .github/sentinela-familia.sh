#!/usr/bin/env bash
# Sentinela do contrato da familia: nenhum Dockerfile do repositorio usa 'latest'
# (nem FROM sem tag), e todo FROM de imagem nossa (ghcr.io/sudoers-ai/...) usa a
# variavel ${FAMILIA} em vez de uma tag fixa.
set -euo pipefail

falhas=0
mapfile -t dockerfiles < <(find imagens momento -name Dockerfile 2>/dev/null | sort)

if [ ${#dockerfiles[@]} -eq 0 ]; then
  echo "sentinela-familia: nenhum Dockerfile encontrado (nada a conferir)"
  exit 0
fi

for df in "${dockerfiles[@]}"; do
  # 1. nenhum uso de :latest em FROM
  if grep -iE '^FROM .*:latest([[:space:]]|$)' "$df" >/dev/null; then
    echo "::error file=$df::usa :latest"
    falhas=1
  fi
  # 2. cada FROM: interno precisa de ${FAMILIA}; externo precisa de tag fixa
  while IFS= read -r ref; do
    [ -z "$ref" ] && continue
    case "$ref" in
      *ghcr.io/sudoers-ai/*)
        if ! printf '%s' "$ref" | grep -qF '${FAMILIA}'; then
          echo "::error file=$df::FROM de imagem nossa sem \${FAMILIA}: $ref"
          falhas=1
        fi ;;
      *:*) : ;;                       # terceiro com tag fixa: ok
      '${'*) : ;;                     # base vinda de ARG (ex. ${OLLAMA_BASE}): ok
      *)
        echo "::error file=$df::FROM sem tag (latest implicito): $ref"
        falhas=1 ;;
    esac
  done < <(grep -iE '^FROM ' "$df" | sed -E 's/^[Ff][Rr][Oo][Mm][[:space:]]+//; s/[[:space:]]+[Aa][Ss][[:space:]]+.*//' | sed -E 's/^--platform=[^[:space:]]+[[:space:]]+//')
done

if [ "$falhas" -ne 0 ]; then
  echo "sentinela-familia: REPROVOU"
  exit 1
fi
echo "sentinela-familia: ok (${#dockerfiles[@]} Dockerfiles)"

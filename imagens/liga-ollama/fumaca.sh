#!/bin/sh
# Prova de fumaca da liga-ollama. Sobe o servidor dentro de um container
# descartavel, SEM rede, e confere que os dois modelos ja estao embutidos.
set -eu

REF="${1:-ghcr.io/sudoers-ai/liga-ollama:2027.1}"

falha() { echo "FALHOU: $1"; exit 1; }
ok()    { echo "ok: $1"; }

echo "== prova de fumaca de $REF =="

# sobe o servidor sem rede e lista os modelos embutidos
lista=$(docker run --rm --network none --entrypoint sh "$REF" -c '
  ollama serve >/dev/null 2>&1 &
  for i in $(seq 1 30); do ollama list >/dev/null 2>&1 && break; sleep 1; done
  ollama list
')
echo "$lista"

echo "$lista" | grep -qi 'qwen2.5' || falha "modelo de geracao qwen2.5 nao embutido"
ok "qwen2.5 embutido"
echo "$lista" | grep -qi 'all-minilm' || falha "modelo de embeddings all-minilm nao embutido"
ok "all-minilm embutido"

echo "== prova de fumaca verde =="

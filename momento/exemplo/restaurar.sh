#!/bin/sh
# Volta ao momento original: para o banco, apaga SO o volume de dados do banco
# e sobe de novo (o momento recarrega na primeira subida). Alvo: poucos segundos.
# Pede confirmacao; SIM=1 pula a pergunta.
set -eu
cd "$(dirname "$0")"
PROJ="${COMPOSE_PROJECT_NAME:-liga}"

if [ "${SIM:-0}" != "1" ]; then
  printf 'Isto APAGA o banco e volta ao momento original. Digite SIM para continuar: '
  read -r r
  [ "$r" = "SIM" ] || { echo "cancelado."; exit 1; }
fi

docker compose rm -sf db >/dev/null 2>&1 || true
docker volume rm -f "${PROJ}_db_dados" >/dev/null 2>&1 || true
docker compose up -d
echo "momento restaurado."

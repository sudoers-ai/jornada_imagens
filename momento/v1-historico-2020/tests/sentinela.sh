#!/bin/sh
# Sentinela: falha se mudar UM BYTE dos dados congelados de v1-historico-2020/.
# O manifesto tests/v1-historico-2020.sha256 e gerado junto com o momento e versionado.
set -eu
cd "$(dirname "$0")/.."
sha256sum -c tests/v1-historico-2020.sha256
echo "sentinela OK: v1-historico-2020/ intacto."

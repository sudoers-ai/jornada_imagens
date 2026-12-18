#!/bin/sh
# Sentinela: falha se mudar UM BYTE de v1-padrao-2026-09/.
# O manifesto tests/momento.sha256 e gerado junto com o momento e versionado.
set -eu
cd "$(dirname "$0")/.."
sha256sum -c tests/momento.sha256
echo "sentinela OK: v1-padrao-2026-09/ intacto."

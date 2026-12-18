#!/bin/sh
# Sentinela: falha se mudar UM BYTE dos dados congelados de v1-crescimento-2026-12/.
# O manifesto tests/v1-crescimento-2026-12.sha256 e gerado junto com o momento e versionado.
set -eu
cd "$(dirname "$0")/.."
sha256sum -c tests/v1-crescimento-2026-12.sha256
echo "sentinela OK: v1-crescimento-2026-12/ intacto."

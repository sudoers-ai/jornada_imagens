#!/usr/bin/env bash
# ==========================================================================
# Prova de fumaca da liga-linux. Sobe um container descartavel e confere:
#  - o Debian e o trixie (codinome travado pelo digest no Dockerfile);
#  - ps, crontab, nano, less e git existem e respondem;
#  - os comandos das etapas (grep, wc, sort, cut, awk, sed, find) dao a saida
#    esperada sobre os dados de prova montados so leitura.
# Sai com erro se qualquer coisa nao bater.
# ==========================================================================
set -euo pipefail
REF="${1:?uso: testar.sh <imagem:tag>}"
AQUI="$(cd "$(dirname "$0")" && pwd)"
NOME="unif-linux-fumaca-$$"

falhou() { echo "FALHOU: $1" >&2; exit 1; }

# --- codinome do Debian travado
CODINOME="$(docker run --rm "$REF" bash -c '. /etc/os-release; echo $VERSION_CODENAME')"
echo "Debian codinome: $CODINOME"
[ "$CODINOME" = "trixie" ] || falhou "codinome $CODINOME != trixie (o digest travado mudou?)"

# --- ferramentas presentes e respondendo
docker run --rm "$REF" bash -c '
  set -e
  ps -e >/dev/null        || exit 21
  command -v crontab >/dev/null || exit 22
  nano --version >/dev/null     || exit 23
  less --version >/dev/null     || exit 24
  git --version  >/dev/null     || exit 25
  for c in grep wc sort cut awk sed find; do command -v $c >/dev/null || exit 26; done
' || falhou "alguma ferramenta nao respondeu (codigo acima)"
echo "ferramentas: ps crontab nano less git grep wc sort cut awk sed find OK"

# --- versoes travadas (registradas para o relatorio/lock)
echo "--- versoes ---"
docker run --rm "$REF" dpkg-query -W procps cron nano less git ca-certificates

# --- comandos das etapas sobre os dados de prova (so leitura)
SAIDA="$(docker run --rm -v "$AQUI":/prova:ro "$REF" bash /prova/pipeline.sh)"
ESPERADO="$(cat "$AQUI/esperado.txt")"
if [ "$SAIDA" != "$ESPERADO" ]; then
  echo "--- esperado ---"; echo "$ESPERADO"
  echo "--- obtido ---";   echo "$SAIDA"
  falhou "a saida dos comandos das etapas diverge do esperado"
fi
echo "comandos das etapas: saida igual ao esperado OK"
echo "PROVA DE FUMACA: OK ($REF)"

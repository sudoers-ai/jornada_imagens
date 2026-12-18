#!/usr/bin/env bash
# Prova de fumaca da liga-jupyter em containers descartaveis.
# Chamado por 'make testar'. Nao sobe nada permanente; limpa o que cria.
set -euo pipefail

IMAGEM="${IMAGEM:-ghcr.io/sudoers-ai/liga-jupyter}"
TAG="${TAG:-2027.1}"
BASE="${BASE:-ghcr.io/sudoers-ai/liga-base:2027.1}"
PREFIXO="${PREFIXO:-unif-jupyter}"
AQUI="$(cd "$(dirname "$0")" && pwd)"
REF="${IMAGEM}:${TAG}"

SRV="${PREFIXO}-srv"
TMP="$(mktemp -d)"
cleanup() {
  docker rm -f "${SRV}" >/dev/null 2>&1 || true
  rm -rf "${TMP}"
}
trap cleanup EXIT

echo "== 1/5 imagens presentes (local, ou puxadas do registro) =="
# Em CI o buildx --push publica no registro mas nao carrega no daemon local;
# usa a local se existir, senao puxa.
docker image inspect "${REF}"  >/dev/null 2>&1 || docker pull "${REF}"  >/dev/null
docker image inspect "${BASE}" >/dev/null 2>&1 || docker pull "${BASE}" >/dev/null

echo "== 2/5 usuario nao-root herdado da base =="
QUEM="$(docker run --rm "${REF}" id -un)"
UID0="$(docker run --rm "${REF}" id -u)"
echo "usuario=${QUEM} uid=${UID0}"
if [ "${UID0}" = "0" ]; then
  echo "ERRO: a imagem roda como root"; exit 1
fi

echo "== 3/5 versoes travadas e imports (fumaca.py) =="
docker run --rm -v "${AQUI}/teste:/teste:ro" "${REF}" python /teste/fumaca.py
echo "-- pip check --"
docker run --rm "${REF}" pip check

echo "== 4/5 nada da base trocou de versao (pip freeze base x jupyter) =="
docker run --rm "${BASE}" pip freeze | sort > "${TMP}/base.txt"
docker run --rm "${REF}"  pip freeze | sort > "${TMP}/jup.txt"
python3 - "${TMP}/base.txt" "${TMP}/jup.txt" <<'PY'
import sys
def ler(p):
    d = {}
    for ln in open(p):
        ln = ln.strip()
        if not ln or ln.startswith('#') or '==' not in ln:
            continue
        nome, ver = ln.split('==', 1)
        d[nome.lower()] = ver
    return d
base, jup = ler(sys.argv[1]), ler(sys.argv[2])
conflitos = []
comuns = 0
for nome, ver in base.items():
    if nome in jup:
        comuns += 1
        if jup[nome] != ver:
            conflitos.append(f"{nome}: base {ver} -> jupyter {jup[nome]}")
if conflitos:
    print("ERRO: pacotes da base trocaram de versao na jupyter:")
    for c in conflitos:
        print("  - " + c)
    sys.exit(1)
print(f"ok: {comuns} pacotes em comum, todos na mesma versao da base")
PY

echo "== 5/5 JupyterLab sobe, /api responde e roda um notebook =="
PORTA=""
for p in $(seq 19001 19099); do
  if ! (ss -ltn 2>/dev/null || netstat -ltn 2>/dev/null) | grep -q ":${p} "; then
    PORTA="${p}"; break
  fi
done
[ -n "${PORTA}" ] || { echo "ERRO: nenhuma porta livre acima de 19000"; exit 1; }
echo "porta escolhida (so em 127.0.0.1): ${PORTA}"

docker run -d --name "${SRV}" -p "127.0.0.1:${PORTA}:${PORTA}" \
  -v "${AQUI}/teste:/teste:ro" "${REF}" \
  jupyter lab --no-browser --ip=0.0.0.0 --port="${PORTA}" \
  --ServerApp.token='' --ServerApp.password='' --ServerApp.disable_check_xsrf=True >/dev/null

echo "-- esperando /api --"
OK=""
for _ in $(seq 1 60); do
  if curl -fsS "http://127.0.0.1:${PORTA}/api" 2>/dev/null | grep -q '"version"'; then
    OK="sim"; break
  fi
  sleep 2
done
if [ -z "${OK}" ]; then
  echo "ERRO: /api nao respondeu"; docker logs "${SRV}" 2>&1 | tail -30; exit 1
fi
echo "resposta de /api:"
curl -fsS "http://127.0.0.1:${PORTA}/api"
echo

echo "-- nbconvert executa o notebook --"
docker exec "${SRV}" jupyter nbconvert --to notebook --execute \
  /teste/mini.ipynb --output /tmp/mini.saida.ipynb
docker exec "${SRV}" sh -c "python -c \"import json,sys; nb=json.load(open('/tmp/mini.saida.ipynb')); outs=sum(len(c.get('outputs',[])) for c in nb['cells']); print('saidas no notebook:', outs); sys.exit(0 if outs>0 else 1)\""

echo
echo "TESTAR OK: liga-jupyter:${TAG} passou em todas as provas"

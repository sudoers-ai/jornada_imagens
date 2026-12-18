#!/bin/sh
# Prova de fumaca da liga-python:2027.1.
# Sobe containers descartaveis e confere o que a imagem promete.
# Sai com erro (exit 1) assim que algo nao bate.
set -eu

REF="${1:-ghcr.io/sudoers-ai/liga-python:2027.1}"
PY_ESPERADO="Python 3.11.18"

falha() { echo "FALHOU: $1"; exit 1; }
ok()    { echo "ok: $1"; }

echo "== prova de fumaca de $REF =="

# Em CI a imagem vem do registro (o buildx --push nao carrega no daemon local),
# entao o primeiro "docker run" teria de puxar e o aviso de pull (stderr) se
# misturaria na saida capturada. Puxa antes; local, usa a que ja existe.
docker image inspect "$REF" >/dev/null 2>&1 || docker pull "$REF" >/dev/null 2>&1 || falha "nao consegui obter a imagem $REF"

# 1. versao exata do Python
v=$(docker run --rm "$REF" python --version 2>&1)
[ "$v" = "$PY_ESPERADO" ] || falha "python --version: esperado '$PY_ESPERADO', veio '$v'"
ok "$v"

# 2. fuso horario America/Sao_Paulo (sem horario de verao: -0300)
z=$(docker run --rm "$REF" date +%z)
[ "$z" = "-0300" ] || falha "fuso: esperado -0300, veio '$z'"
ok "fuso $z (America/Sao_Paulo)"

# 3. idioma
l=$(docker run --rm "$REF" sh -c 'echo "$LANG $LC_ALL"')
[ "$l" = "C.UTF-8 C.UTF-8" ] || falha "idioma: esperado 'C.UTF-8 C.UTF-8', veio '$l'"
ok "idioma $l"

# 4. usuario nao-root liga com uid/gid 1000
idout=$(docker run --rm "$REF" id)
echo "$idout" | grep -q 'uid=1000(liga)' || falha "id: sem uid=1000(liga) -> $idout"
echo "$idout" | grep -q 'gid=1000(liga)' || falha "id: sem gid=1000(liga) -> $idout"
ok "$idout"

# 5. escrever em /trabalho funciona
w=$(docker run --rm "$REF" sh -c 'cd /trabalho && echo conteudo > arquivo.txt && cat arquivo.txt')
[ "$w" = "conteudo" ] || falha "escrita em /trabalho: veio '$w'"
ok "escrita em /trabalho"

# 6. pip install --user de um pacote pequeno funciona
docker run --rm "$REF" sh -c '
  set -e
  pip install --user --quiet "six==1.17.0"
  python -c "import six; assert six.__version__ == \"1.17.0\", six.__version__"
  test -f "$HOME/.local/lib/python3.11/site-packages/six.py"
' >/dev/null || falha "pip install --user de six==1.17.0"
ok "pip install --user (six==1.17.0 em \$HOME/.local)"

# 7. pip check (sem dependencias quebradas na base)
docker run --rm "$REF" pip check >/dev/null || falha "pip check"
ok "pip check"

echo "== prova de fumaca verde =="

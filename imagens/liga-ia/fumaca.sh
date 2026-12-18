#!/bin/sh
# Prova de fumaca da liga-ia. Sobe containers descartaveis e confere o que a
# imagem promete. Sai com erro (exit 1) assim que algo nao bate.
set -eu

REF="${1:-ghcr.io/sudoers-ai/liga-ia:2027.1}"

falha() { echo "FALHOU: $1"; exit 1; }
ok()    { echo "ok: $1"; }

echo "== prova de fumaca de $REF =="

# 1. torch em CPU, versao travada
t=$(docker run --rm "$REF" python -c 'import torch; print(torch.__version__)')
case "$t" in
  2.5.1*) ok "torch $t" ;;
  *) falha "torch: esperado 2.5.1 (CPU), veio '$t'" ;;
esac
docker run --rm "$REF" python -c 'import torch,sys; sys.exit(0 if not torch.cuda.is_available() else 1)' \
  || falha "torch deveria ser CPU (cuda indisponivel)"
ok "torch sem CUDA"

# 2. sentence-transformers na versao travada
s=$(docker run --rm "$REF" python -c 'import sentence_transformers as st; print(st.__version__)')
[ "$s" = "3.3.1" ] || falha "sentence-transformers: esperado 3.3.1, veio '$s'"
ok "sentence-transformers $s"

# 3. o modelo embutido carrega SEM rede e gera 384 dimensoes
d=$(docker run --rm --network none "$REF" python -c 'from sentence_transformers import SentenceTransformer; m=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2"); print(m.encode(["oi"]).shape[1])')
[ "$d" = "384" ] || falha "embeddings: esperado 384 dimensoes offline, veio '$d'"
ok "all-MiniLM-L6-v2 offline, 384 dimensoes"

# 4. as demais bibliotecas importam
docker run --rm "$REF" python -c 'import pypdf, lxml, pgvector' >/dev/null || falha "import pypdf/lxml/pgvector"
ok "pypdf, lxml, pgvector"

# 5. sem dependencias quebradas
docker run --rm "$REF" pip check >/dev/null || falha "pip check"
ok "pip check"

echo "== prova de fumaca verde =="

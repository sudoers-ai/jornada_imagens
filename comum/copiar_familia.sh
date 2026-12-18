#!/usr/bin/env bash
# ==========================================================================
# copiar_familia.sh - leva as pecas comuns e a copia fiel dos Dockerfiles da
# familia para um curso, e grava os checksums que a sentinela confere.
#
#   copiar_familia.sh <pasta-do-curso> [ref-git]
#
# Sem ref-git, copia os Dockerfiles da arvore de trabalho (imagens/*/).
# Com ref-git (ex. unif/base), copia do que estiver naquele ramo/commit.
# Idempotente: rodar de novo so reescreve as copias e o CHECKSUMS.txt.
# ==========================================================================
set -euo pipefail

COMUM="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$COMUM/.." && pwd)"

curso="${1:-}"
ref="${2:-}"
if [ -z "$curso" ]; then
  echo "uso: copiar_familia.sh <pasta-do-curso> [ref-git]" >&2
  exit 2
fi
if [ ! -d "$curso" ]; then
  echo "X pasta do curso nao existe: $curso" >&2
  exit 2
fi
curso="$(cd "$curso" && pwd)"
destino_familia="$curso/ferramentas/familia"

# 1) as pecas comuns no raiz do curso
mkdir -p "$destino_familia"
cp "$COMUM/liga.mk"           "$curso/liga.mk"
cp "$COMUM/checar_familia.py" "$curso/checar_familia.py"
cp "$COMUM/gerar_videos.py"   "$curso/gerar_videos.py"

# 1b) terceiros.txt: o comum sobrescreve o do curso. As entradas PROPRIAS do curso
#     (linhas do terceiros.txt dele que nao estao no comum) vao antes para o
#     terceiros.local.txt, que este script nunca sobrescreve e que o
#     checar_familia.py tambem le. Curso sem entradas proprias: nada muda.
if [ -f "$curso/terceiros.txt" ]; then
  proprias="$(grep -vxFf "$COMUM/terceiros.txt" "$curso/terceiros.txt" \
    | grep -v '^[[:space:]]*#' | grep -v '^[[:space:]]*$' || true)"
  if [ -n "$proprias" ]; then
    local_txt="$curso/terceiros.local.txt"
    if [ ! -f "$local_txt" ]; then
      printf '%s\n' "# Imagens de terceiros proprias deste curso (alem do terceiros.txt comum)." \
        "# O copiar_familia.sh nao mexe neste arquivo; o checar_familia.py le os dois." > "$local_txt"
    fi
    while IFS= read -r linha; do
      grep -qxF -- "$linha" "$local_txt" || printf '%s\n' "$linha" >> "$local_txt"
    done <<< "$proprias"
    echo "   terceiros proprios do curso preservados em terceiros.local.txt"
  fi
fi
cp "$COMUM/terceiros.txt"     "$curso/terceiros.txt"

# 2) a copia fiel dos Dockerfiles da familia
rm -rf "$destino_familia"
mkdir -p "$destino_familia"
if [ -n "$ref" ]; then
  nomes="$(git -C "$REPO" ls-tree -r --name-only "$ref" -- imagens/ | sed -n 's#^imagens/\([^/]*\)/Dockerfile$#\1#p')"
  for nome in $nomes; do
    mkdir -p "$destino_familia/$nome"
    git -C "$REPO" show "$ref:imagens/$nome/Dockerfile" > "$destino_familia/$nome/Dockerfile"
  done
else
  for d in "$REPO"/imagens/*/; do
    [ -f "$d/Dockerfile" ] || continue
    nome="$(basename "$d")"
    mkdir -p "$destino_familia/$nome"
    cp "$d/Dockerfile" "$destino_familia/$nome/Dockerfile"
  done
fi

# 2b) os catalogos de video do canal e dos artigos do Medium (copia fiel para a prova nao depender
#      desta maquina); o videos.yml do curso aponta para ca
if [ -d "$COMUM/videos" ]; then
  mkdir -p "$destino_familia/videos"
  cp "$COMUM/videos/"*.tsv "$destino_familia/videos/" 2>/dev/null || true
fi

# 3) os checksums (liga.mk, checar_familia.py, gerar_videos.py, cada Dockerfile
#    e cada catalogo de video), caminhos relativos a pasta do curso
checks="$destino_familia/CHECKSUMS.txt"
{
  echo "# sha256 das pecas comuns e da copia fiel - nao editar"
  cd "$curso"
  sha256sum liga.mk checar_familia.py gerar_videos.py
  find ferramentas/familia \( -name Dockerfile -o -name '*.tsv' \) | sort | xargs -r sha256sum
} > "$checks"

n_df="$(find "$destino_familia" -name Dockerfile | wc -l | tr -d ' ')"
echo "OK copiado para $curso: liga.mk, checar_familia.py, $n_df Dockerfile(s), CHECKSUMS.txt"
echo "   lembre: acrescente .liga.lock ao .gitignore do curso."

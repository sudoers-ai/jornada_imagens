#!/usr/bin/env bash
# ==========================================================================
# rodar.sh - prova as pecas comuns com um curso de mentira (busybox).
# Nao precisa de vaga de laboratorio: so containers busybox minusculos.
#
#   bash teste/rodar.sh
#
# Faz:
#   1. testes de unidade do checar_familia.py (python puro);
#   2. copiar_familia.sh num curso temporario e checar_familia.py aprova;
#   3. logica do liga.mk: trava .liga.lock, aviso de versao nova,
#      atualizar recusando com chamado aberto;
#   4. se houver Docker: restaurar-momento apaga so o volume do banco e
#      sobe de novo; conferir-momento e liga-momento-instalado.
# ==========================================================================
set -euo pipefail

COMUM="$(cd "$(dirname "$0")/.." && pwd)"
PREFIXO="unif-comum-teste"
falhas=0
ok()  { echo "  OK  $1"; }
nao() { echo "  X   $1"; falhas=$((falhas + 1)); }

echo "== 1. testes de unidade da sentinela =="
python3 -m unittest -v "$(dirname "$0")/test_checar_familia.py" 2>&1 | tail -3 || nao "unittest"

echo "== 1b. testes de unidade do gerador de videos =="
python3 -m unittest -v "$(dirname "$0")/test_gerar_videos.py" 2>&1 | tail -3 || nao "unittest gerar_videos"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"; docker compose -p '"$PREFIXO"' down -v >/dev/null 2>&1 || true' EXIT

echo "== 2. copiar_familia.sh + checar_familia.py =="
mkdir -p "$tmp/repo/imagens/liga-exemplo"
cp -r "$COMUM" "$tmp/repo/comum"
printf 'FROM python:3.11-slim-bookworm\n' > "$tmp/repo/imagens/liga-exemplo/Dockerfile"
mkdir -p "$tmp/curso"
printf 'FAMILIA=2027.1\nMOMENTO=v1-padrao-2026-09\n' > "$tmp/curso/liga.versao"
cat > "$tmp/curso/docker-compose.yml" <<'YML'
name: unif-comum-teste
services:
  db:
    image: ghcr.io/sudoers-ai/liga-base:${FAMILIA}
  cache:
    image: redis:7.4
YML
printf 'include liga.mk\n\nsubir: .liga.lock liga-aviso\n\t@echo subiu\n' > "$tmp/curso/Makefile"
bash "$tmp/repo/comum/copiar_familia.sh" "$tmp/curso" >/dev/null
if (cd "$tmp/curso" && python3 checar_familia.py >/dev/null); then ok "checar_familia aprova o curso bom"; else nao "checar deveria aprovar"; fi
# adulterar a copia fiel -> deve reprovar
printf 'FROM python:3.12\n' > "$tmp/curso/ferramentas/familia/liga-exemplo/Dockerfile"
if (cd "$tmp/curso" && python3 checar_familia.py >/dev/null 2>&1); then nao "checar deveria reprovar copia adulterada"; else ok "checar reprova copia fiel adulterada"; fi
bash "$tmp/repo/comum/copiar_familia.sh" "$tmp/curso" >/dev/null  # restaura

# --- catalogo do Medium: copia fiel + checksum; entradas proprias de terceiros ---
mkdir -p "$tmp/repo/comum/videos"
printf 'data\ttitulo\turl\n14 Dec 2026\tArtigo\thttps://medium.com/@a/artigo-7c64a1560619\n\n' > "$tmp/repo/comum/videos/medium_teste.tsv"
bash "$tmp/repo/comum/copiar_familia.sh" "$tmp/curso" >/dev/null
cmp -s "$tmp/repo/comum/videos/medium_teste.tsv" "$tmp/curso/ferramentas/familia/videos/medium_teste.tsv" \
  && ok "copiar leva o catalogo do Medium, fiel" || nao "catalogo do Medium nao copiado fiel"
grep -q 'ferramentas/familia/videos/medium_teste.tsv' "$tmp/curso/ferramentas/familia/CHECKSUMS.txt" \
  && ok "catalogo do Medium entra no CHECKSUMS" || nao "catalogo do Medium fora do CHECKSUMS"
printf 'x\n' >> "$tmp/curso/ferramentas/familia/videos/medium_teste.tsv"
if (cd "$tmp/curso" && python3 checar_familia.py >/dev/null 2>&1); then nao "checar deveria reprovar catalogo do Medium adulterado"; else ok "checar reprova catalogo do Medium adulterado"; fi
bash "$tmp/repo/comum/copiar_familia.sh" "$tmp/curso" >/dev/null
[ ! -e "$tmp/curso/terceiros.local.txt" ] && ok "curso sem terceiros proprios: nao cria terceiros.local.txt" || nao "criou terceiros.local.txt sem necessidade"
cmp -s "$tmp/curso/terceiros.txt" "$COMUM/terceiros.txt" && ok "terceiros.txt do curso igual ao comum" || nao "terceiros.txt divergiu do comum"
printf 'meu/proprio\n' >> "$tmp/curso/terceiros.txt"
bash "$tmp/repo/comum/copiar_familia.sh" "$tmp/curso" >/dev/null
grep -qx 'meu/proprio' "$tmp/curso/terceiros.local.txt" && ok "copiar preserva terceiro proprio em terceiros.local.txt" || nao "terceiro proprio perdido"
cmp -s "$tmp/curso/terceiros.txt" "$COMUM/terceiros.txt" && ok "terceiros.txt volta a ser o comum" || nao "terceiros.txt nao e o comum"
bash "$tmp/repo/comum/copiar_familia.sh" "$tmp/curso" >/dev/null
[ "$(grep -c '^meu/proprio$' "$tmp/curso/terceiros.local.txt")" -eq 1 ] && ok "copiar de novo nao duplica o terceiro proprio" || nao "terceiro proprio duplicou"
rm -f "$tmp/curso/terceiros.local.txt" "$tmp/repo/comum/videos/medium_teste.tsv"
bash "$tmp/repo/comum/copiar_familia.sh" "$tmp/curso" >/dev/null  # volta ao estado do curso bom

echo "== 3. logica do liga.mk (sem Docker) =="
cd "$tmp/curso"
rm -f .liga.lock .cenarios.json
make instalar DC=true >/dev/null
grep -q '^FAMILIA=2027.1' .liga.lock && ok "instalar grava .liga.lock" || nao ".liga.lock nao gravado"
# --- F1: .env recebe FAMILIA e MOMENTO para o docker compose cru funcionar ---
grep -q '^FAMILIA=2027.1$' .env && ok "instalar grava FAMILIA no .env (compose cru)" || nao "instalar nao gravou FAMILIA no .env"
grep -q '^MOMENTO=v1-padrao-2026-09$' .env && ok "instalar grava MOMENTO no .env (compose cru)" || nao "instalar nao gravou MOMENTO no .env"
make instalar DC=true >/dev/null   # idempotente: rodar de novo nao duplica
[ "$(grep -c '^FAMILIA=' .env)" -eq 1 ] && ok "instalar nao duplica FAMILIA no .env" || nao "FAMILIA duplicou no .env"
# atualiza a linha existente e preserva as outras
printf 'OUTRA=valor\nFAMILIA=velho\nMAIS=x\n' > .env
make subir DC=true >/dev/null 2>&1
grep -q '^OUTRA=valor$' .env && grep -q '^MAIS=x$' .env && ok "subir preserva as outras linhas do .env" || nao "subir mexeu nas outras linhas do .env"
grep -q '^FAMILIA=2027.1$' .env && [ "$(grep -c '^FAMILIA=' .env)" -eq 1 ] && ok "subir atualiza a linha FAMILIA sem duplicar" || nao "subir nao atualizou FAMILIA direito"
# .env.example traz a linha vazia -> liga-env preenche
printf 'FAMILIA=\nMOMENTO=\nREDE=liga\n' > .env.example
rm -f .env
make subir DC=true >/dev/null 2>&1
grep -q '^FAMILIA=2027.1$' .env && grep -q '^REDE=liga$' .env && ok "liga-env preenche a linha vazia vinda do .env.example" || nao ".env.example nao foi preenchido"
# restaurar-momento tambem leva o .env junto
rm -f .env .env.example
make restaurar-momento DC=true SIM=1 >/dev/null 2>&1
grep -q '^MOMENTO=v1-padrao-2026-09$' .env && ok "restaurar-momento leva o .env junto" || nao "restaurar-momento nao gravou o .env"
rm -f .env
printf 'FAMILIA=2027.2\nMOMENTO=v1-padrao-2026-09\n' > liga.versao
saida="$(make subir DC=true 2>&1 || true)"; \
if printf '%s' "$saida" | grep -q "versao nova"; then ok "avisa versao nova apos git pull"; else nao "deveria avisar versao nova"; fi
grep -q '^FAMILIA=2027.1' .liga.lock && ok "trava mantem a familia instalada" || nao "trava trocou sozinha"
printf '{\n  "abertos": {"j1": "x"},\n  "resolvidos": {},\n  "dicas": {}\n}\n' > .cenarios.json
if make atualizar DC=true >/dev/null 2>&1; then nao "atualizar deveria recusar com chamado aberto"; else ok "atualizar recusa com chamado aberto"; fi
printf '{\n  "abertos": {},\n  "resolvidos": {},\n  "dicas": {}\n}\n' > .cenarios.json
make atualizar DC=true >/dev/null 2>&1 && grep -q '^FAMILIA=2027.2' .liga.lock && ok "atualizar troca sem chamado aberto" || nao "atualizar nao trocou"
cd - >/dev/null

echo "== 4. Docker (busybox): restaurar e conferir momento =="
if ! docker info >/dev/null 2>&1; then
  echo "  (pulado: Docker indisponivel)"
else
  bb="$tmp/bb"; mkdir -p "$bb"; cp "$COMUM/liga.mk" "$bb/"
  printf 'FAMILIA=2027.1\nMOMENTO=v1-padrao-2026-09\n' > "$bb/liga.versao"
  cat > "$bb/docker-compose.yml" <<'YML'
name: unif-comum-teste
services:
  db:
    image: busybox:1.37
    command: ["sh","-c","sleep infinity"]
    volumes:
      - pgdata:/dados
volumes:
  pgdata:
YML
  printf 'include liga.mk\n' > "$bb/Makefile"
  LER='docker compose exec -T db cat /dados/MOMENTO'
  cd "$bb"
  docker compose up -d db >/dev/null 2>&1
  docker compose exec -T db sh -c 'echo v1-padrao-2026-09 > /dados/MOMENTO'
  [ "$(make -s liga-momento-instalado LIGA_CMD_MOMENTO="$LER")" = "v1-padrao-2026-09" ] \
    && ok "liga-momento-instalado le o momento do banco" || nao "liga-momento-instalado"
  make -s conferir-momento LIGA_CMD_MOMENTO="$LER" >/dev/null && ok "conferir-momento aprova quando bate" || nao "conferir-momento deveria aprovar"
  make restaurar-momento SIM=1 >/dev/null 2>&1; sleep 1
  if docker compose exec -T db cat /dados/MOMENTO >/dev/null 2>&1; then nao "restaurar nao apagou o volume do banco"; else ok "restaurar-momento apaga so o volume do banco e sobe"; fi
  docker compose exec -T db sh -c 'echo v1-pequena-2026-03 > /dados/MOMENTO'
  saida="$(make -s conferir-momento LIGA_CMD_MOMENTO="$LER" 2>&1 || true)"; \
  if printf '%s' "$saida" | grep -q "Este banco e do momento"; then ok "conferir-momento avisa banco de outro momento"; else nao "conferir-momento deveria avisar"; fi
  docker compose down -v >/dev/null 2>&1
  cd - >/dev/null
fi

echo ""
if [ "$falhas" -eq 0 ]; then echo "TUDO VERDE"; else echo "$falhas FALHA(S)"; exit 1; fi

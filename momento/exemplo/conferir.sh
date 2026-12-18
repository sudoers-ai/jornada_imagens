#!/bin/sh
# Exporta cada tabela ordenada pela chave e compara o sha256 com o que esta
# gravado no momento (liga.momento). Verde = os numeros batem byte a byte com
# o momento congelado. Vermelho (saida != 0) = alguem mexeu nos dados.
set -eu
cd "$(dirname "$0")"
DC="docker compose"
U="${POSTGRES_USER:-liga}"
D="${POSTGRES_DB:-liga}"

falhou=0
while IFS='|' read -r arq sel; do
  [ -z "$arq" ] && continue
  esp=$($DC exec -T db psql -tAq -U "$U" -d "$D" \
        -c "SELECT conteudo->'arquivos'->'$arq'->>'sha256' FROM liga.momento LIMIT 1" </dev/null)
  got=$($DC exec -T db psql -q -U "$U" -d "$D" \
        -c "\\copy ($sel) TO STDOUT WITH (FORMAT csv)" </dev/null 2>/dev/null | sha256sum | cut -d' ' -f1)
  if [ "$esp" = "$got" ]; then
    echo "ok    $arq  $got"
  else
    echo "ERRO  $arq  banco=$got  momento=$esp"
    falhou=1
  fi
done <<'EOF'
categorias.csv|SELECT id, descricao FROM public.categorias ORDER BY id
produtos.csv|SELECT id, id_categoria, descricao, valor_unit FROM public.produtos ORDER BY id
pessoas.csv|SELECT id, nome, sexo, dt_nasc FROM public.pessoas ORDER BY id
pedidos.csv|SELECT id, id_pessoa, dt_venda, valor_total FROM public.pedidos ORDER BY id
itens_pedidos.csv|SELECT id_pedido, id_produto, qtde, valor_total FROM public.itens_pedidos ORDER BY id_pedido, id_produto
auditoria_pedidos.csv|SELECT id_pedido, dispositivo, geohash, telefone FROM public.auditoria_pedidos ORDER BY id_pedido
EOF

if [ "$falhou" = "0" ]; then
  echo "MOMENTO CONFERIDO: todas as tabelas batem com ${LIGA_MOMENTO:-o momento}."
else
  echo "MOMENTO DIVERGENTE: restaure com 'make restaurar-momento'."
fi
exit $falhou

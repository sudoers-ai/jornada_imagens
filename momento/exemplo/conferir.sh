#!/bin/sh
# Exporta cada tabela ordenada pela chave e compara o sha256 com o que esta
# gravado no momento (liga.momento). Verde = os dados do banco batem, byte a
# byte, com o momento congelado (public OLTP + o universo inteiro no schema
# liga). Vermelho (saida != 0) = alguem mexeu nos dados.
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
universo/categorias.csv|SELECT id, descricao, atributos_esperados FROM liga.categorias ORDER BY id
universo/produtos.csv|SELECT id, id_categoria, categoria, descricao, valor_unit, atributos, estoque, ativo FROM liga.produtos ORDER BY id
universo/pessoas.csv|SELECT id, nome, sexo, dt_nasc, cpf, email, telefone, uf, cidade, dispositivo_padrao, device_id, created_at FROM liga.pessoas ORDER BY id
universo/dispositivos.csv|SELECT device_id, modelo, so, qtd_donos, compartilhado FROM liga.dispositivos ORDER BY device_id
universo/pedidos.csv|SELECT id, id_pessoa, dt_venda, valor_total, fraude, motivo_fraude, geohash, lat, lon, dispositivo, device_id, uf, telefone FROM liga.pedidos ORDER BY id
universo/itens_pedidos.csv|SELECT id_pedido, id_produto, descricao, categoria, qtde, valor_unit, valor_total FROM liga.itens_pedidos ORDER BY id_pedido, id_produto
universo/eventos.csv|SELECT id, id_pessoa, ts, dia, id_sessao, tipo_evento, id_produto, categoria, dispositivo, device_id, geohash, duracao_ms FROM liga.eventos ORDER BY id
universo/reviews.csv|SELECT id, id_produto, id_pessoa, id_pedido, nota, titulo, comentario, compra_verificada, created_at FROM liga.reviews ORDER BY id
universo/aneis_fraude.csv|SELECT id_anel, dispositivo, device_id, telefone FROM liga.aneis_fraude ORDER BY id_anel
universo/aneis_fraude_membros.csv|SELECT id_anel, id_pessoa FROM liga.aneis_fraude_membros ORDER BY id_anel, id_pessoa
EOF

if [ "$falhou" = "0" ]; then
  # o nome vem do banco: no host não existe variável com ele
  nome=$($DC exec -T db psql -tAq -U "$U" -d "$D" -c "SELECT nome FROM liga.momento LIMIT 1" </dev/null)
  echo "MOMENTO CONFERIDO: todas as tabelas batem com ${nome:-o momento}."
else
  echo "MOMENTO DIVERGENTE: restaure com 'make restaurar-momento'."
fi
exit $falhou

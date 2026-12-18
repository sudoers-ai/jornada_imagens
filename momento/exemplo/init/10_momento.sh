#!/bin/sh
# Carrega o momento congelado no banco, na PRIMEIRA subida.
# Roda depois de 00_schema.sql (ordem alfabetica do /docker-entrypoint-initdb.d).
#
#   public : carga_oltp.sql (INSERTs) - compativel com jornada_dados.
#   liga   : o universo inteiro, por COPY de cada CSV de universo/.
set -eu
MOM="/momento/$LIGA_MOMENTO"
UNI="$MOM/universo"
echo "[momento] carregando $LIGA_MOMENTO de $MOM"

# ---- public (OLTP) ----
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -f "$MOM/carga_oltp.sql"

# ---- liga (universo inteiro) ----
# Ordem respeita as chaves estrangeiras. CSV sem cabecalho, formato COPY csv.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<SQL
\copy liga.categorias            FROM '$UNI/categorias.csv'            WITH (FORMAT csv)
\copy liga.produtos              FROM '$UNI/produtos.csv'              WITH (FORMAT csv)
\copy liga.pessoas               FROM '$UNI/pessoas.csv'               WITH (FORMAT csv)
\copy liga.dispositivos          FROM '$UNI/dispositivos.csv'          WITH (FORMAT csv)
\copy liga.pedidos               FROM '$UNI/pedidos.csv'               WITH (FORMAT csv)
\copy liga.itens_pedidos         FROM '$UNI/itens_pedidos.csv'         WITH (FORMAT csv)
\copy liga.eventos               FROM '$UNI/eventos.csv'               WITH (FORMAT csv)
\copy liga.reviews               FROM '$UNI/reviews.csv'               WITH (FORMAT csv)
\copy liga.aneis_fraude          FROM '$UNI/aneis_fraude.csv'          WITH (FORMAT csv)
\copy liga.aneis_fraude_membros  FROM '$UNI/aneis_fraude_membros.csv'  WITH (FORMAT csv)
SQL

# ---- registro do momento ----
CONTEUDO=$(cat "$MOM/MOMENTO.json")
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
     -v nome="$LIGA_MOMENTO" -v conteudo="$CONTEUDO" <<'SQL'
INSERT INTO liga.momento (nome, conteudo)
VALUES (:'nome', :'conteudo'::jsonb)
ON CONFLICT (nome) DO NOTHING;
SQL

echo "[momento] pronto"

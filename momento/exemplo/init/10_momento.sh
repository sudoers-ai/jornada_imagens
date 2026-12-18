#!/bin/sh
# Carrega o momento congelado no banco, na PRIMEIRA subida.
# Roda depois de 00_schema.sql (ordem alfabetica do /docker-entrypoint-initdb.d).
set -eu
MOM="/momento/${LIGA_MOMENTO}"
echo "[momento] carregando ${LIGA_MOMENTO} de ${MOM}"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -f "$MOM/carga_oltp.sql"

CONTEUDO=$(cat "$MOM/MOMENTO.json")
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
     -v nome="$LIGA_MOMENTO" -v conteudo="$CONTEUDO" <<'SQL'
CREATE SCHEMA IF NOT EXISTS liga;
CREATE TABLE IF NOT EXISTS liga.momento (
    nome          text PRIMARY KEY,
    conteudo      jsonb NOT NULL,
    carregado_em  timestamptz NOT NULL DEFAULT now()
);
INSERT INTO liga.momento (nome, conteudo)
VALUES (:'nome', :'conteudo'::jsonb)
ON CONFLICT (nome) DO NOTHING;
SQL

echo "[momento] pronto"

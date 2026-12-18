# exemplo — modelo de uso do momento no curso

Cada curso copia estes arquivos. O momento entra como imagem so de dados; o
Postgres unico da familia carrega dele na primeira subida.

## Arquivos

- `.env` — convencao do curso (versionado, sem segredo): nome do momento e
  imagens travadas (`liga-dados` por tag; Postgres por digest).
- `docker-compose.yml` — servico `liga-dados` (popula um volume nomeado e sai)
  e servico `db` (monta o volume so leitura e carrega o momento).
- `init/00_schema.sql` — as 6 tabelas OLTP (schema `public`) e o universo
  inteiro (schema `liga`); roda antes da carga.
- `init/10_momento.sh` — carrega `carga_oltp.sql` no `public`, faz `COPY` de
  cada CSV de `universo/` no `liga` e grava o nome do momento em
  `liga.momento` (com o MOMENTO.json).
- `Makefile`, `conferir.sh`, `restaurar.sh`.

## Uso

    make subir
    make conferir-momento     # verde = public + liga batem byte a byte com o momento
    make restaurar-momento    # volta ao original; SIM=1 pula a confirmacao
    make baixar               # para tudo (mantem o banco; restaurar desfaz)

- **Restaurar** apaga SO o volume de dados do banco e sobe de novo; o momento
  recarrega. Nao mexe nos dados congelados.
- `docker compose down` + `up` **mantem** o que o aluno mudou; so o
  `restaurar-momento` volta ao original.
- Senha de laboratorio: `liga` / `liga` (nao e segredo de producao).

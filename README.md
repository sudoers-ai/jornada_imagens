# jornada_imagens

Imagens comuns da Jornada de Dados e os momentos congelados da Liga Sudoers.

Contrato (cada pasta em imagens/<nome>/ ou momento/ tem o seu Dockerfile, Makefile e teste de fumaça):


## 1. Imagens e tags

Registro: `ghcr.io/sudoers-ai/<nome>:<tag>`, públicas. Tag = ano.mês da construção (`2026.12`). Tag nunca é reescrita; um conserto vira `2026.12.1`. Nunca `latest`. Toda imagem leva a etiqueta `org.opencontainers.image.source=https://github.com/sudoers-ai/jornada_imagens`.

| Imagem | Sobre | Conteúdo |
|---|---|---|
| liga-base:2026.12 | python:3.11-slim (bookworm) | cliente Postgres, make, git, curl; pandas, numpy 2.1.3, pyarrow, duckdb, Faker 33.1.0, psycopg2, SQLAlchemy, PyYAML, requests, bs4, boto3 + mc, fastapi, uvicorn, httpx, confluent-kafka, pytest; o gerador canônico e os momentos em /opt/liga/momentos/ |
| liga-jupyter:2026.12 | liga-base | jupyterlab, nbconvert, matplotlib, seaborn, scikit-learn 1.7.2, scipy, statsmodels, deltalake, mlflow |
| liga-spark:<versão>-2026.12 | liga-jupyter | JRE 17 + pyspark. **Versão: decisão do dono (3.5 ou 4.x).** O U1 constrói as duas para medir; publica-se só a escolhida |
| liga-ia:2026.12 | liga-jupyter | torch 2.5.1 CPU, sentence-transformers 3.3.1, pypdf, lxml, pgvector; modelo all-MiniLM-L6-v2 embutido |
| liga-airflow:2026.12 | apache/airflow:2.9.3-python3.11 | dbt-postgres 1.8.2 |
| liga-linux:2026.12 | debian:stable-slim | procps, cron, nano, less |
| liga-postgres:2026.12 | pgvector/pgvector:pg16 | Postgres 16 Debian + vector, vazio |
| liga-postgres:liga-2026.12 | liga-postgres:2026.12 | **o momento**: banco `liga` já carregado |

Fora: NoSQL, Ollama, antifraude do mlops, série de 5 anos, deep learning, corpus do RAG, cursos do zero, pilha-mãe jornada_dados, imagem única.

## 2. O momento

- Nome `liga-AAAA.MM`; o primeiro é `liga-2026.12` = saída do gerador canônico atual (md5 do .py c3dfeabc…), semente 42, 500 pessoas, 200 produtos, 5.000 pedidos, hoje fixo em 01/09/2026. Gerado uma vez e congelado. Só o núcleo: extensões de curso não entram.
- Duas formas, com os mesmos bytes de origem:
  - **arquivos** em liga-base: `/opt/liga/momentos/liga-2026.12/` (CSV por tabela + `MOMENTO.json` com data, semente, versões de Faker e numpy, md5 do gerador, contagens e sha256 de cada arquivo). Momento novo é acrescentado ao lado; o antigo nunca muda e nunca sai da imagem.
  - **banco** em liga-postgres:liga-2026.12: os dados ficam gravados em `PGDATA=/var/lib/postgresql/momento`, fora do volume padrão; tabela `liga.momento` com o mesmo MOMENTO.json.
- Restaurar em segundos: o curso monta um volume nomeado em `/var/lib/postgresql/momento`. Volume vazio é preenchido pelo Docker com o conteúdo da imagem; restaurar = parar o banco, apagar o volume, subir de novo.
- Sentinela `conferir-momento`: exporta cada tabela ordenada pela chave e compara o sha256 com o MOMENTO.json.

## 3. Convenção em cada curso

`.env` (versionado, sem segredo):
```
LIGA_TAG=2026.12
LIGA_MOMENTO=liga-2026.12
```
`docker-compose.yml`: `image: ghcr.io/sudoers-ai/liga-jupyter:${LIGA_TAG}` (no lugar de `build:`); banco `image: ghcr.io/sudoers-ai/liga-postgres:${LIGA_MOMENTO}` com o volume nomeado em `/var/lib/postgresql/momento`.
`Makefile`: `make restaurar-momento` (pede confirmação; `SIM=1` pula) e `make conferir-momento`. O resto do Makefile não muda.
O curso que lê arquivos lê `/opt/liga/momentos/${LIGA_MOMENTO}/`. As extensões do curso continuam no curso e rodam sobre o momento.


# liga-base

Imagem base da Liga Sudoers (familia 2027.1). Faz `FROM` da liga-python
(fuso, usuario `liga`, `/trabalho` e as variaveis do Python ja vem de la) e
acrescenta pacotes de sistema, bibliotecas e o gerador. As outras imagens
dos cursos (a comecar pela liga-jupyter) fazem `FROM` desta, pela tag local.

Tag local: `ghcr.io/sudoers-ai/liga-base:2027.1`. Faz `FROM ghcr.io/sudoers-ai/liga-python:${FAMILIA}` (a familia entra pelo build-arg `FAMILIA`, com padrao `2027.1`).

## O que tem

- Python 3.11 (herdado da liga-python:2027.1, Debian bookworm, patch travado
  `3.11.18`).
- Ferramentas de sistema: cliente Postgres (`psql`), `make`, `git`, `curl`.
- Cliente `mc` do MinIO (binario estatico, copiado da imagem travada
  `pgsty/minio`, a mesma versao que o curso de cloud usa hoje).
- Bibliotecas Python com versoes todas travadas (ver `requirements.txt`):
  pandas, numpy, pyarrow, duckdb, Faker, psycopg2-binary, SQLAlchemy, PyYAML,
  requests, beautifulsoup4, httpx, boto3, confluent-kafka, fastapi, uvicorn,
  pydantic, pytest.
- Gerador canonico do universo em `/opt/liga/gerador/liga_sudoers_gen.py`
  (copia fiel, md5 `c3dfeabc068088781c6dcab709f8831b`).
- Diretorio `/opt/liga/momentos/` vazio: os momentos congelados entram depois,
  num passo de juncao.
- Usuario nao-root `liga` (uid 1000), diretorio de trabalho `/trabalho`.

## Para quais cursos

Base comum de toda a Jornada de Dados. As versoes seguem os cursos que ja
usam o gerador canonico (governanca, ds_eda, ds_estatistica, ds_escala,
spark, ml, mlops, modelagem, modelagem_ds), para que a semente 42 gere o
mesmo universo em todos.

## Como construir e testar

```
make construir   # docker build -t ghcr.io/sudoers-ai/liga-base:2027.1 .
make testar      # prova de fumaca: versoes, importacoes, mc, md5 do gerador
make tamanho     # tamanho medido da imagem
```

A prova de fumaca sobe containers descartaveis, confere cada versao travada
e o md5 do gerador dentro da imagem, e roda o gerador com `--resumo`. Sai com
erro se algo nao bate.

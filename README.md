# jornada_imagens

Imagens comuns da Jornada de Dados e os momentos congelados da Liga Sudoers.

Registro: \`ghcr.io/sudoers-ai/<nome>:<tag>\`, publicas. Cada pasta em
\`imagens/<nome>/\` (e cada momento em \`momento/<nome>/\`) tem o seu Dockerfile,
Makefile e prova de fumaca. Toda imagem leva a etiqueta
\`org.opencontainers.image.source=https://github.com/sudoers-ai/jornada_imagens\`.

## 1. A familia 2027.1

Uma versao para a familia inteira: todas as imagens de um ciclo saem juntas e
se testam juntas. O ciclo 2027.1 e o das turmas de abril. Dentro do ciclo,
Python, bibliotecas, motores e modelos **nao mudam**. Um conserto so do sistema
operacional sai como \`2027.1.1\`; trocar qualquer biblioteca abre \`2027.2\`.
Nunca \`latest\`. As versoes e os digests ficam em \`familia.env\` e
\`familia-2027.1.lock\`.

| Imagem | Base | Conteudo |
|---|---|---|
| liga-python | python:3.11-slim-bookworm (patch travado) | fuso America/Sao_Paulo, usuario liga (uid 1000), /trabalho, variaveis padrao. Degrau 0 de todas |
| liga-base | liga-python | cliente Postgres, make, git, curl; pandas, numpy, pyarrow, duckdb, Faker, psycopg2, SQLAlchemy, PyYAML, requests, bs4, boto3 + mc, fastapi, uvicorn, httpx, confluent-kafka, pytest; o gerador canonico |
| liga-jupyter | liga-base | jupyterlab, nbconvert, matplotlib, seaborn, scikit-learn, scipy, statsmodels, deltalake, mlflow |
| liga-spark | liga-jupyter | JRE 17 + pyspark. **Versao: decisao do dono (3.5.x ou 4.x).** Sem \`SPARK_VERSION\` em familia.env, o workflow pula esta imagem |
| liga-ia | liga-jupyter | torch 2.5.1 CPU, sentence-transformers 3.3.1, pypdf, lxml, pgvector; all-MiniLM-L6-v2 embutido |
| liga-airflow | apache/airflow:2.9.3-python3.11 | dbt-postgres |
| liga-linux | debian bookworm slim | procps, cron, nano, less, git |
| liga-ollama | ollama/ollama:0.5.4 | qwen2.5:1.5b e all-minilm embutidos no build |

Terceiros (uma versao por servico, com digest no lock): o Postgres unico
\`pgvector/pgvector:pg16\`, minio, kafka, debezium, prometheus, grafana,
metabase, nginx, statsd-exporter e os motores NoSQL (mongo, mongo-express,
redis, neo4j, cassandra, clickhouse).

## 2. Os momentos da Liga

Cada momento e uma foto imutavel dos dados da loja, como uma imagem so de dados:
\`ghcr.io/sudoers-ai/liga-dados:v1-<capitulo>-<AAAA-MM>\` (CSV/Parquet + SQL +
MOMENTO.json com data, semente, versoes, md5 do gerador, contagens e sha256 de
cada arquivo). Quem fixa a etiqueta recebe sempre os mesmos bytes. Um momento
novo e um acrescimo; os antigos nunca mudam. Mudar a logica do gerador abre
\`v2\`, e o \`v1\` continua la. Os bytes tambem ficam no git deste repositorio, em
\`momento/<nome>/\`.

## 3. Como publicar um ciclo

As imagens sao construidas e publicadas nos servidores do GitHub (Actions), nao
a mao. Para publicar o ciclo \`2027.1\`, basta empurrar a tag:

\`\`\`
git tag 2027.1
git push origin 2027.1
\`\`\`

O workflow \`.github/workflows/publicar.yml\` (tambem disparavel a mao em
"Actions", com a opcao de incluir \`linux/arm64\`):

1. **prep** — le \`familia.env\`: a tag do ciclo, as plataformas (sempre
   \`linux/amd64\`; \`linux/arm64\` so quando ligado) e se a liga-spark entra
   (so com \`SPARK_VERSION\` preenchido).
2. Constroi na ordem das camadas: **liga-python -> liga-base -> liga-jupyter ->
   liga-spark e liga-ia**; em paralelo, **liga-airflow, liga-linux, liga-ollama
   e os momentos** (\`liga-dados:<momento>\`).
3. Cada passo recusa a tag se ela ja existir no registro (nada e sobrescrito),
   publica em \`ghcr.io/sudoers-ai/<nome>:<tag>\` com cache do GitHub, e roda a
   prova de fumaca (\`make testar\`) da imagem publicada.
4. No fim, **lock**: le o digest de cada imagem nossa e grava em
   \`familia-2027.1.lock\` (comita no main e guarda como artefato).

Um conserto de sistema operacional e so empurrar a tag \`2027.1.1\`.

## 4. Como um curso fixa familia e momento

O curso guarda um arquivo \`liga.versao\` (versionado, sem segredo):

\`\`\`
FAMILIA=2027.1
MOMENTO=v1-padrao-2026-09
\`\`\`

No \`docker-compose.yml\`, \`image: ghcr.io/sudoers-ai/liga-jupyter:${FAMILIA}\`
(sem \`build:\` e sem tag solta); o momento entra como \`liga-dados:${MOMENTO}\`.
O Postgres e sempre \`pgvector/pgvector:pg16\`. A sentinela do curso recusa
imagem fora da familia e \`latest\`, e confere o digest pelo lock.

## 5. Retencao

Imagem publica no registro nao custa nada: **nada se apaga e nada se
sobrescreve**. Um ciclo deixa de receber consertos 12 meses depois de o seguinte
sair e ganha o aviso "antigo" aqui no README. A copia fiel dos Dockerfiles (em
cada curso, em \`ferramentas/familia/\`) e o lock permitem reconstruir qualquer
ciclo a qualquer momento.

## 6. Conferencia

\`.github/workflows/conferir.yml\` roda em cada pull request e push no main: lint
dos Dockerfiles (hadolint), contrato da familia
(\`.github/sentinela-familia.sh\`: todo FROM de imagem nossa usa \`${FAMILIA}\`,
ninguem usa \`latest\`) e a sentinela dos momentos
(\`.github/sentinela-momentos.sh\`: nenhum byte de um momento publicado muda).

# liga-airflow

Orquestrador da familia de imagens 2027.1 da Jornada de Dados.

## O que tem

- Apache Airflow `2.9.3` sobre Python 3.11 (imagem oficial `apache/airflow:2.9.3-python3.11`).
- `git`, `postgresql-client` e `curl` (apt).
- `dbt-postgres 1.8.2` num ambiente isolado em `/opt/dbt-venv`, chamado por
  caminho absoluto `/opt/dbt-venv/bin/dbt` (variavel `DBT`). Fica separado para
  nao brigar com as dependencias do Airflow. Todas as versoes do pip ficam
  travadas em `requirements.txt`.
- Fuso `America/Sao_Paulo`.

## Para quais cursos

O curso de DataOps (orquestracao com Airflow e carga com dbt). A imagem nao
traz DAGs: cada curso monta os seus em `/opt/airflow/dags`.

## Construir e testar

```sh
make construir   # docker build -t ghcr.io/sudoers-ai/liga-airflow:2027.1 .
make testar      # prova de fumaca (versoes travadas + Airflow de ponta a ponta)
make tamanho     # tamanho da imagem
```

A prova de fumaca confere `airflow version` (2.9.3), `dbt --version`
(dbt-postgres 1.8.2), `pip check` no venv do dbt e roda `airflow db migrate`
num SQLite descartavel seguido de `airflow dags list` com o DAG de exemplo em
`teste/`.

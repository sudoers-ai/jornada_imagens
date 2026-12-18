# liga-jupyter:2027.1

Imagem de caderno da familia 2027.1. Sobre a `liga-base`: JupyterLab e a caixa
de ciencia de dados que os cursos usam para abrir notebooks e rodar as trilhas.

## O que tem (acrescentado sobre a base)

JupyterLab 4.3.4, nbformat, nbconvert, ipykernel; matplotlib, seaborn;
scikit-learn 1.7.2 (decisao do plano da familia), joblib, scipy, statsmodels;
deltalake (Delta Lake em Rust); mlflow 3.18.0 (ciclo de vida do modelo).
Tudo o que ja vem da base (pandas, numpy, pyarrow, duckdb, Faker, requests,
SQLAlchemy, psycopg2, boto3, fastapi, etc.) NAO e reinstalado: o Dockerfile
prende as versoes da base como restricao, entao nenhum pacote da base troca
de versao. Usuario nao-root (liga) herdado da base.

## Para quais cursos

Os cursos de notebook da Jornada: ds_* (python, eda, estatistica, fundamentos,
series_temporais, cloud, ia_analytics, storytelling, capstone), lakehouse,
modelagem_ds, ml e mlops. Spark e IA montam a sua imagem em cima desta.

Nota: cursos hoje em scikit-learn 1.5.2 (ds_eda, ds_fundamentos,
ds_series_temporais, ds_capstone, modelagem_ds) sobem para 1.7.2 e migram no
lote U2b (as respostas e textos que conferem numeros exatos sao refeitos la).

## Como construir e testar

Precisa da `liga-base:2027.1` ja construida localmente.

```
make construir   # docker build -t ghcr.io/sudoers-ai/liga-jupyter:2027.1 .
make testar      # prova de fumaca em containers descartaveis
make tamanho     # tamanho e delta sobre a base (alvo +0,55 GB)
```

`make testar` confere as versoes travadas e os imports, roda `pip check`,
compara o `pip freeze` da base com o da jupyter (nenhum pacote comum pode
mudar de versao), sobe o JupyterLab num container descartavel (porta so em
127.0.0.1, acima de 19000), confere que `/api` responde e executa um notebook
pequeno com nbconvert. Sai com erro se algo nao bate.

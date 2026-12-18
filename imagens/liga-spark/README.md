# liga-spark:2027.1

PySpark sobre a \`liga-jupyter\` da familia 2027.1, com uma JVM (Java 17).

## O que tem

- \`FROM ghcr.io/sudoers-ai/liga-jupyter:${FAMILIA}\` (herda JupyterLab, pandas,
  scikit-learn, deltalake, mlflow etc.).
- JRE 17 headless (\`default-jre-headless\` do bookworm) e \`procps\`.
- \`pyspark\` na versao que o build receber em \`SPARK_VERSION\`.

## A versao do Spark ainda e decisao do dono

A avaliacao sugere 3.5.x ou 4.x. Por isso **nao ha versao padrao**: ela entra
pelo build-arg \`SPARK_VERSION\`. Enquanto \`familia.env\` tiver \`SPARK_VERSION=\`
vazio, o workflow de publicacao **pula** esta imagem. O que os cursos usam hoje:

| Curso | Como roda | Spark | Java | Delta | ANSI |
|---|---|---|---|---|---|
| jornada_dados_spark | cluster (imagem oficial) | 4.2.1 | 17 | nao | nao |
| ds_escala | local[*] (um container) | 3.5.3 | 17 | nao | nao |
| ds_plataformas | local (um container) | 3.5.3 | 17 | nao | nao |

## Como construir e testar

\`\`\`
make construir SPARK_VERSION=3.5.3   # docker build com FAMILIA e SPARK_VERSION
make testar                          # prova de fumaca (java, SparkSession, pip check)
make tamanho
\`\`\`

#!/bin/sh
# Prova de fumaca da liga-spark. Sobe containers descartaveis e confere o que a
# imagem promete. Sai com erro (exit 1) assim que algo nao bate.
# Se SPARK_VERSION estiver no ambiente, confere a versao exata do PySpark.
set -eu

REF="${1:-ghcr.io/sudoers-ai/liga-spark:2027.1}"

falha() { echo "FALHOU: $1"; exit 1; }
ok()    { echo "ok: $1"; }

echo "== prova de fumaca de $REF =="

# 1. Java presente (o PySpark precisa de uma JVM)
j=$(docker run --rm "$REF" sh -c 'java -version 2>&1 | head -1' || true)
case "$j" in
  *version*) ok "java: $j" ;;
  *) falha "java nao encontrado: '$j'" ;;
esac

# 2. PySpark importa e cria uma SparkSession local que conta linhas
c=$(docker run --rm "$REF" python -c 'from pyspark.sql import SparkSession; s=SparkSession.builder.master("local[1]").appName("fumaca").getOrCreate(); print(s.range(5).count()); s.stop()' 2>/dev/null | tail -1)
[ "$c" = "5" ] || falha "SparkSession local: esperado 5, veio '$c'"
ok "SparkSession local[1] conta 5"

# 3. (opcional) versao exata do PySpark
if [ -n "${SPARK_VERSION:-}" ]; then
  v=$(docker run --rm "$REF" python -c 'import pyspark; print(pyspark.__version__)')
  [ "$v" = "$SPARK_VERSION" ] || falha "pyspark: esperado $SPARK_VERSION, veio '$v'"
  ok "pyspark $v"
fi

# 4. sem dependencias quebradas
docker run --rm "$REF" pip check >/dev/null || falha "pip check"
ok "pip check"

echo "== prova de fumaca verde =="

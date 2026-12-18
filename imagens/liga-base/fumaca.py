# -*- coding: utf-8 -*-
# Prova de fumaca da imagem liga-base: confere versoes travadas,
# importa as bibliotecas de fato, confere o md5 do gerador canonico e
# a presenca das ferramentas de sistema e do cliente mc.
import sys
import shutil
import hashlib
import importlib
import importlib.metadata as md

ESPERADO = {
    "pandas": "2.2.3",
    "numpy": "2.1.3",
    "pyarrow": "21.0.0",
    "duckdb": "1.1.3",
    "Faker": "33.1.0",
    "psycopg2-binary": "2.9.10",
    "SQLAlchemy": "2.0.36",
    "PyYAML": "6.0.2",
    "requests": "2.32.3",
    "beautifulsoup4": "4.12.3",
    "httpx": "0.28.1",
    "boto3": "1.35.76",
    "confluent-kafka": "2.6.1",
    "fastapi": "0.165.0",
    "uvicorn": "0.55.0",
    "pydantic": "2.14.4",
    "pytest": "9.2.0",
}

IMPORTS = [
    "pandas", "numpy", "pyarrow", "duckdb", "faker", "psycopg2",
    "sqlalchemy", "yaml", "requests", "bs4", "httpx", "boto3",
    "confluent_kafka", "fastapi", "uvicorn", "pydantic", "pytest",
]

FERRAMENTAS = ["psql", "make", "git", "curl", "mc"]

GERADOR = "/opt/liga/gerador/liga_sudoers_gen.py"
MD5_ESPERADO = "c3dfeabc068088781c6dcab709f8831b"

falhas = []

for pkg, ver in ESPERADO.items():
    try:
        inst = md.version(pkg)
    except Exception as e:
        falhas.append("versao %s: nao instalado (%s)" % (pkg, e))
        continue
    if inst != ver:
        falhas.append("versao %s: esperado %s, achei %s" % (pkg, ver, inst))

for mod in IMPORTS:
    try:
        importlib.import_module(mod)
    except Exception as e:
        falhas.append("import %s: %s" % (mod, e))

for ferr in FERRAMENTAS:
    if shutil.which(ferr) is None:
        falhas.append("ferramenta %s: nao encontrada no PATH" % ferr)

try:
    with open(GERADOR, "rb") as fh:
        got = hashlib.md5(fh.read()).hexdigest()
    if got != MD5_ESPERADO:
        falhas.append("gerador md5: esperado %s, achei %s" % (MD5_ESPERADO, got))
except Exception as e:
    falhas.append("gerador: nao consegui ler %s (%s)" % (GERADOR, e))

if falhas:
    print("FALHA na prova de fumaca:")
    for f in falhas:
        print("  - " + f)
    sys.exit(1)

print("prova de fumaca OK: versoes travadas, importacoes, ferramentas, mc e md5 do gerador conferem")

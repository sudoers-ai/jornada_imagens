#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificador da prova de fumaca. Le o MOMENTO.json pelo stdin e a lista de
sha256 recomputados (argv[1], saida de 'sha256sum'). Sai != 0 se algo nao bate."""
import json
import sys

somas = sys.argv[1]
doc = json.load(sys.stdin)

reais = {}
for linha in somas.strip().splitlines():
    sha, nome = linha.split()
    reais[nome.lstrip("*")] = sha

erros = []
v = doc.get("versoes", {})
if v.get("faker") != "33.1.0":
    erros.append("faker=%s (esperado 33.1.0)" % v.get("faker"))
if v.get("numpy") != "2.1.3":
    erros.append("numpy=%s (esperado 2.1.3)" % v.get("numpy"))
if doc.get("gerador", {}).get("md5") != "c3dfeabc068088781c6dcab709f8831b":
    erros.append("md5 do gerador=%s" % doc.get("gerador", {}).get("md5"))
for nome, meta in doc["arquivos"].items():
    if "sha256" not in meta:
        continue
    got = reais.get(nome)
    if got != meta["sha256"]:
        erros.append("%s: %s != %s" % (nome, got, meta["sha256"]))
alvos = {"categorias.csv": 12, "produtos.csv": 200, "pessoas.csv": 500, "pedidos.csv": 5000}
for nome, n in alvos.items():
    c = doc["arquivos"].get(nome, {}).get("contagem")
    if c != n:
        erros.append("%s contagem=%s (esperado %s)" % (nome, c, n))

if erros:
    print("[fumaca] FALHOU:")
    for e in erros:
        print("  -", e)
    sys.exit(1)
print("[fumaca] OK: %d arquivos conferidos; versoes travadas, md5 e contagens batem." % len(reais))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificador da prova de fumaca dos momentos seguintes (generico).

Le o MOMENTO.json pelo stdin e a lista de sha256 recomputados (argv[1], saida
de 'sha256sum'). Confere, SEM numeros chumbados (cada momento tem os seus):

  * versoes travadas presentes (faker/numpy; pandas quando houver);
  * md5 do gerador canonico (c3dfeabc068088781c6dcab709f8831b);
  * sha256 de cada arquivo (raiz e universo/) == o gravado no MOMENTO.json;
  * coerencia do resumo: a contagem de cada CSV do universo bate com o resumo.

Sai != 0 se algo nao bate.
"""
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

r = doc.get("resumo", {})
par = {
    "categorias": "universo/categorias.csv",
    "produtos": "universo/produtos.csv",
    "pessoas": "universo/pessoas.csv",
    "dispositivos": "universo/dispositivos.csv",
    "pedidos": "universo/pedidos.csv",
    "itens_pedidos": "universo/itens_pedidos.csv",
    "eventos_clickstream": "universo/eventos.csv",
    "reviews": "universo/reviews.csv",
}
for chave, arq in par.items():
    if arq in doc["arquivos"] and chave in r:
        c = doc["arquivos"][arq].get("contagem")
        if c != r.get(chave):
            erros.append("%s: resumo=%s mas CSV=%s" % (arq, r.get(chave), c))

if erros:
    print("[fumaca] FALHOU (%s):" % doc.get("nome"))
    for e in erros:
        print("  -", e)
    sys.exit(1)
print("[fumaca] OK (%s): %d arquivos conferidos; versoes, md5 e resumo batem." % (doc.get("nome"), len(reais)))

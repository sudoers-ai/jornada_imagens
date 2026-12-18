#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificador da prova de fumaca. Le o MOMENTO.json pelo stdin e a lista de
sha256 recomputados (argv[1], saida de 'sha256sum'). Sai != 0 se algo nao bate.

Confere: versoes travadas (Faker/numpy), md5 do gerador, sha256 de cada
arquivo (raiz OLTP e universo/), contagens-ancora e o resumo do universo
(235 fraudes / 4,70%, 6 aneis) batendo com as contagens dos CSV congelados.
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

alvos = {"categorias.csv": 12, "produtos.csv": 200, "pessoas.csv": 500, "pedidos.csv": 5000}
for nome, n in alvos.items():
    c = doc["arquivos"].get(nome, {}).get("contagem")
    if c != n:
        erros.append("%s contagem=%s (esperado %s)" % (nome, c, n))

r = doc.get("resumo", {})
if r.get("pedidos_fraudulentos") != 235:
    erros.append("resumo.pedidos_fraudulentos=%s (esperado 235)" % r.get("pedidos_fraudulentos"))
if r.get("taxa_fraude_pct") != 4.7:
    erros.append("resumo.taxa_fraude_pct=%s (esperado 4.7)" % r.get("taxa_fraude_pct"))
if r.get("aneis_fraude") != 6:
    erros.append("resumo.aneis_fraude=%s (esperado 6)" % r.get("aneis_fraude"))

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
    c = doc["arquivos"].get(arq, {}).get("contagem")
    if c != r.get(chave):
        erros.append("%s: resumo=%s mas CSV=%s" % (arq, r.get(chave), c))
cm = doc["arquivos"].get("universo/aneis_fraude_membros.csv", {}).get("contagem")
if cm != 30:
    erros.append("universo/aneis_fraude_membros.csv contagem=%s (esperado 30)" % cm)

if erros:
    print("[fumaca] FALHOU:")
    for e in erros:
        print("  -", e)
    sys.exit(1)
print("[fumaca] OK: %d arquivos conferidos; versoes, md5, contagens e resumo (235 fraudes / 4,70%%, 6 aneis) batem." % len(reais))

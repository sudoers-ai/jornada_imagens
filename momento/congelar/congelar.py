#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Congela o momento v1-padrao-2026-09 da Liga Sudoers.

Roda o gerador canonico (liga_sudoers_gen.py, universo v1) com a semente e os
tamanhos padrao e grava, de forma DETERMINISTICA, em <destino>/:

  RAIZ (compativel com o OLTP do repo jornada_dados - NAO muda byte nenhum):
    - um CSV por tabela OLTP (categorias, produtos, pessoas, pedidos,
      itens_pedidos, auditoria_pedidos), na ordem da chave, no MESMO formato
      de texto que o PostgreSQL produz com COPY ... WITH (FORMAT csv).
    - carga_oltp.sql: a saida exata do gerador em --formato sql (INSERTs),
      compativel com o esquema OLTP (schema public).

  universo/ (o UNIVERSO INTEIRO do gerador - esquema liga):
    - um CSV por entidade de gerar_universo() com TODOS os campos: categorias,
      produtos, pessoas, dispositivos, pedidos, itens_pedidos, eventos,
      reviews, aneis_fraude e a tabela filha aneis_fraude_membros.
    - mesmo formato de texto do COPY csv, para o conferir-momento comparar
      byte a byte a tabela liga.* exportada do banco com o CSV congelado.

  MOMENTO.json: nome, universo, data fixa, semente, tamanhos, versoes de
    Faker/numpy/Python, md5 do gerador, o resumo() do universo e, por arquivo
    (raiz e universo/), contagem, colunas, chave de ordem e sha256.

Rodar duas vezes com o mesmo ambiente produz exatamente os mesmos bytes.
NAO depende do relogio da maquina: a unica data e a data fixa do universo.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from decimal import Decimal

_AQUI = os.path.dirname(os.path.abspath(__file__))
_GERADOR = os.path.normpath(os.path.join(_AQUI, "..", "gerador"))
sys.path.insert(0, _GERADOR)
from liga_sudoers_gen import (  # noqa: E402
    gerar_universo, escrever_sql, SEMENTE, N_PESSOAS, N_PRODUTOS, N_PEDIDOS,
)

NOME = "v1-padrao-2026-09"
UNIVERSO = "v1"
DATA_FIXA = "2026-09-01"   # o "hoje" fixo do gerador; nao usamos o relogio


# --------------------------------------------------------------------------
# Formatacao identica ao COPY ... WITH (FORMAT csv) do PostgreSQL
# --------------------------------------------------------------------------
def _csv_field(s: str) -> str:
    """So poe aspas quando o valor tem virgula, aspas, quebra de linha ou CR."""
    if any(c in s for c in (",", '"', "\n", "\r")):
        return '"' + s.replace('"', '""') + '"'
    return s


def _num(v) -> str:
    """numeric(10,2): o mesmo texto que o Postgres devolve (2 casas)."""
    return str(Decimal(str(v)).quantize(Decimal("0.01")))


def _num6(v) -> str:
    """numeric(9,6): coordenadas com 6 casas."""
    return str(Decimal(str(v)).quantize(Decimal("0.000001")))


def _ts(iso: str) -> str:
    """timestamp: o Postgres troca o 'T' do ISO por espaco."""
    return iso.replace("T", " ")


def _bool(b) -> str:
    """boolean: o COPY csv emite 't'/'f'."""
    return "t" if b else "f"


def _jtxt(v) -> str:
    """Campo aninhado gravado como JSON em coluna text (casteavel a jsonb)."""
    return json.dumps(v, ensure_ascii=False)


def _cell(v) -> str:
    """None -> campo vazio (NULL do COPY csv); o resto vira texto."""
    return "" if v is None else str(v)


def _escrever_csv(caminho: str, linhas) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "wb") as fh:
        for linha in linhas:
            campos = [_csv_field(_cell(c)) for c in linha]
            fh.write((",".join(campos) + "\n").encode("utf-8"))


def _sha256(caminho: str) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as fh:
        for bloco in iter(lambda: fh.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def _md5(caminho: str) -> str:
    h = hashlib.md5()
    with open(caminho, "rb") as fh:
        for bloco in iter(lambda: fh.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


# --------------------------------------------------------------------------
# Tabelas OLTP (schema public) - EXATAMENTE como no momento de hoje
# --------------------------------------------------------------------------
def tabelas_oltp(u):
    tabelas = {}
    tabelas["categorias.csv"] = (
        ["id", "descricao"],
        [(c["id"], c["descricao"]) for c in sorted(u.categorias, key=lambda x: x["id"])],
    )
    tabelas["produtos.csv"] = (
        ["id", "id_categoria", "descricao", "valor_unit"],
        [(p["id"], p["id_categoria"], p["descricao"], _num(p["valor_unit"]))
         for p in sorted(u.produtos, key=lambda x: x["id"])],
    )
    tabelas["pessoas.csv"] = (
        ["id", "nome", "sexo", "dt_nasc"],
        [(p["id"], p["nome"], p["sexo"], p["dt_nasc"])
         for p in sorted(u.pessoas, key=lambda x: x["id"])],
    )
    pedidos_ord = sorted(u.pedidos, key=lambda x: x["id"])
    tabelas["pedidos.csv"] = (
        ["id", "id_pessoa", "dt_venda", "valor_total"],
        [(p["id"], p["id_pessoa"], _ts(p["dt_venda"]), _num(p["valor_total"]))
         for p in pedidos_ord],
    )
    itens = []
    for p in pedidos_ord:
        for it in p["itens"]:
            itens.append((p["id"], it["id_produto"], it["qtde"], _num(it["valor_total"])))
    itens.sort(key=lambda r: (r[0], r[1]))
    tabelas["itens_pedidos.csv"] = (["id_pedido", "id_produto", "qtde", "valor_total"], itens)
    tabelas["auditoria_pedidos.csv"] = (
        ["id_pedido", "dispositivo", "geohash", "telefone"],
        [(p["id"], p["auditoria"]["dispositivo"], p["auditoria"]["geohash"], p["auditoria"]["telefone"])
         for p in pedidos_ord],
    )
    chaves = {"itens_pedidos.csv": ["id_pedido", "id_produto"]}
    return tabelas, chaves


# --------------------------------------------------------------------------
# Universo inteiro (schema liga) - TODAS as entidades e campos
# --------------------------------------------------------------------------
def tabelas_universo(u):
    t = {}
    chaves = {}

    t["categorias.csv"] = (
        ["id", "descricao", "atributos_esperados"],
        [(c["id"], c["descricao"], _jtxt(c["atributos_esperados"]))
         for c in sorted(u.categorias, key=lambda x: x["id"])],
    )
    chaves["categorias.csv"] = ["id"]

    t["produtos.csv"] = (
        ["id", "id_categoria", "categoria", "descricao", "valor_unit",
         "atributos", "estoque", "ativo"],
        [(p["id"], p["id_categoria"], p["categoria"], p["descricao"], _num(p["valor_unit"]),
          _jtxt(p["atributos"]), p["estoque"], _bool(p["ativo"]))
         for p in sorted(u.produtos, key=lambda x: x["id"])],
    )
    chaves["produtos.csv"] = ["id"]

    t["pessoas.csv"] = (
        ["id", "nome", "sexo", "dt_nasc", "cpf", "email", "telefone", "uf",
         "cidade", "dispositivo_padrao", "device_id", "created_at"],
        [(p["id"], p["nome"], p["sexo"], p["dt_nasc"], p["cpf"], p["email"],
          p["telefone"], p["uf"], p["cidade"], p["dispositivo_padrao"],
          p["device_id"], _ts(p["created_at"]))
         for p in sorted(u.pessoas, key=lambda x: x["id"])],
    )
    chaves["pessoas.csv"] = ["id"]

    t["dispositivos.csv"] = (
        ["device_id", "modelo", "so", "qtd_donos", "compartilhado"],
        [(d["device_id"], d["modelo"], d["so"], d["qtd_donos"], _bool(d["compartilhado"]))
         for d in sorted(u.dispositivos, key=lambda x: x["device_id"])],
    )
    chaves["dispositivos.csv"] = ["device_id"]

    pedidos_ord = sorted(u.pedidos, key=lambda x: x["id"])
    t["pedidos.csv"] = (
        ["id", "id_pessoa", "dt_venda", "valor_total", "fraude", "motivo_fraude",
         "geohash", "lat", "lon", "dispositivo", "device_id", "uf", "telefone"],
        [(p["id"], p["id_pessoa"], _ts(p["dt_venda"]), _num(p["valor_total"]),
          _bool(p["fraude"]), p["motivo_fraude"],
          p["auditoria"]["geohash"], _num6(p["auditoria"]["lat"]), _num6(p["auditoria"]["lon"]),
          p["auditoria"]["dispositivo"], p["auditoria"]["device_id"],
          p["auditoria"]["uf"], p["auditoria"]["telefone"])
         for p in pedidos_ord],
    )
    chaves["pedidos.csv"] = ["id"]

    itens = []
    for p in pedidos_ord:
        for it in p["itens"]:
            itens.append((p["id"], it["id_produto"], it["descricao"], it["categoria"],
                          it["qtde"], _num(it["valor_unit"]), _num(it["valor_total"])))
    itens.sort(key=lambda r: (r[0], r[1]))
    t["itens_pedidos.csv"] = (
        ["id_pedido", "id_produto", "descricao", "categoria", "qtde", "valor_unit", "valor_total"],
        itens,
    )
    chaves["itens_pedidos.csv"] = ["id_pedido", "id_produto"]

    # u.eventos ja vem ordenado por (id_pessoa, ts) de forma estavel; o id
    # sequencial fixa uma chave unica de ordem para o conferir byte a byte.
    t["eventos.csv"] = (
        ["id", "id_pessoa", "ts", "dia", "id_sessao", "tipo_evento", "id_produto",
         "categoria", "dispositivo", "device_id", "geohash", "duracao_ms"],
        [(i + 1, e["id_pessoa"], _ts(e["ts"]), e["dia"], e["id_sessao"], e["tipo_evento"],
          e["id_produto"], e["categoria"], e["dispositivo"], e["device_id"],
          e["geohash"], e["duracao_ms"])
         for i, e in enumerate(u.eventos)],
    )
    chaves["eventos.csv"] = ["id"]

    t["reviews.csv"] = (
        ["id", "id_produto", "id_pessoa", "id_pedido", "nota", "titulo",
         "comentario", "compra_verificada", "created_at"],
        [(r["id"], r["id_produto"], r["id_pessoa"], r["id_pedido"], r["nota"],
          r["titulo"], r["comentario"], _bool(r["compra_verificada"]), _ts(r["created_at"]))
         for r in sorted(u.reviews, key=lambda x: x["id"])],
    )
    chaves["reviews.csv"] = ["id"]

    aneis_ord = sorted(u.aneis_fraude, key=lambda x: x["id_anel"])
    t["aneis_fraude.csv"] = (
        ["id_anel", "dispositivo", "device_id", "telefone"],
        [(a["id_anel"], a["dispositivo"], a["device_id"], a["telefone"]) for a in aneis_ord],
    )
    chaves["aneis_fraude.csv"] = ["id_anel"]

    membros = []
    for a in aneis_ord:
        for pid in sorted(a["membros"]):
            membros.append((a["id_anel"], pid))
    t["aneis_fraude_membros.csv"] = (["id_anel", "id_pessoa"], membros)
    chaves["aneis_fraude_membros.csv"] = ["id_anel", "id_pessoa"]

    return t, chaves


def _meta(caminho, colunas, chave, linhas):
    return {
        "colunas": colunas,
        "ordenado_por": chave,
        "contagem": len(linhas),
        "bytes": os.path.getsize(caminho),
        "sha256": _sha256(caminho),
    }


def main() -> None:
    destino = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.getcwd(), NOME)
    os.makedirs(destino, exist_ok=True)

    u = gerar_universo()  # semente 42, 500 / 200 / 5000, hoje fixo 2026-09-01

    arquivos = {}

    # ---- OLTP (raiz) ----
    oltp, chaves_oltp = tabelas_oltp(u)
    for nome, (colunas, linhas) in oltp.items():
        caminho = os.path.join(destino, nome)
        _escrever_csv(caminho, linhas)
        arquivos[nome] = _meta(caminho, colunas, chaves_oltp.get(nome, colunas[:1]), linhas)

    # ---- universo inteiro (universo/) ----
    uni, chaves_uni = tabelas_universo(u)
    for nome, (colunas, linhas) in uni.items():
        rel = "universo/" + nome
        caminho = os.path.join(destino, rel)
        _escrever_csv(caminho, linhas)
        arquivos[rel] = _meta(caminho, colunas, chaves_uni[nome], linhas)

    # ---- carga_oltp.sql: saida exata do gerador em --formato sql ----
    sql_path = escrever_sql(u, destino)
    sql_nome = os.path.basename(sql_path)
    arquivos[sql_nome] = {"bytes": os.path.getsize(sql_path), "sha256": _sha256(sql_path)}

    gerador_py = os.path.join(_GERADOR, "liga_sudoers_gen.py")
    try:
        import faker
        faker_ver = faker.VERSION
    except Exception:  # pragma: no cover
        faker_ver = None
    try:
        import numpy
        numpy_ver = numpy.__version__
    except Exception:  # pragma: no cover
        numpy_ver = None

    momento = {
        "nome": NOME,
        "universo": UNIVERSO,
        "data": DATA_FIXA,
        "semente": SEMENTE,
        "tamanhos": {"pessoas": N_PESSOAS, "produtos": N_PRODUTOS, "pedidos": N_PEDIDOS},
        "versoes": {
            "python": "%d.%d.%d" % sys.version_info[:3],
            "faker": faker_ver,
            "numpy": numpy_ver,
        },
        "gerador": {"arquivo": "liga_sudoers_gen.py", "md5": _md5(gerador_py)},
        "resumo": u.resumo(),
        "arquivos": arquivos,
    }

    with open(os.path.join(destino, "MOMENTO.json"), "w", encoding="utf-8") as fh:
        json.dump(momento, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")

    print("congelado em:", destino)
    print(json.dumps({k: v.get("contagem") for k, v in arquivos.items() if "contagem" in v},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()

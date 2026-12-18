#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Congela o momento v1-padrao-2026-09 da Liga Sudoers.

Roda o gerador canonico (liga_sudoers_gen.py, universo v1) com a semente e os
tamanhos padrao e grava, de forma DETERMINISTICA, em <destino>/:

  - um CSV por tabela OLTP (ordem da chave, UTF-8), no MESMO formato de texto
    que o PostgreSQL produz com COPY ... WITH (FORMAT csv). E isso que permite
    ao conferir-momento comparar byte a byte a tabela exportada do banco com
    o CSV congelado.
  - carga_oltp.sql: a saida exata do gerador em --formato sql (INSERTs),
    compativel com o esquema OLTP do repo jornada_dados.
  - MOMENTO.json: nome, universo, data fixa, semente, tamanhos, versoes de
    Faker/numpy/Python, md5 do gerador e, por arquivo, contagem e sha256.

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
from liga_sudoers_gen import gerar_universo, escrever_sql, SEMENTE, N_PESSOAS, N_PRODUTOS, N_PEDIDOS  # noqa: E402

NOME = "v1-padrao-2026-09"
UNIVERSO = "v1"
DATA_FIXA = "2026-09-01"   # o "hoje" fixo do gerador; nao usamos o relogio


def _csv_field(s: str) -> str:
    """Igual ao COPY ... WITH (FORMAT csv) do PostgreSQL: so poe aspas quando
    o valor tem virgula, aspas, quebra de linha ou retorno de carro."""
    if any(c in s for c in (",", '"', "\n", "\r")):
        return '"' + s.replace('"', '""') + '"'
    return s


def _num(v) -> str:
    """numeric(10,2): o mesmo texto que o Postgres devolve (2 casas)."""
    return str(Decimal(str(v)).quantize(Decimal("0.01")))


def _ts(iso: str) -> str:
    """timestamp: o Postgres troca o 'T' do ISO por espaco."""
    return iso.replace("T", " ")


def _escrever_csv(caminho: str, colunas, linhas) -> None:
    with open(caminho, "wb") as fh:
        for linha in linhas:
            campos = [_csv_field(str(c)) for c in linha]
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


def main() -> None:
    destino = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.getcwd(), NOME)
    os.makedirs(destino, exist_ok=True)

    u = gerar_universo()  # semente 42, 500 / 200 / 5000, hoje fixo 2026-09-01

    # ---- CSV por tabela, na ordem da chave, formato do Postgres ----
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

    arquivos = {}
    for nome, (colunas, linhas) in tabelas.items():
        caminho = os.path.join(destino, nome)
        _escrever_csv(caminho, colunas, linhas)
        arquivos[nome] = {
            "colunas": colunas,
            "ordenado_por": colunas[: (2 if nome == "itens_pedidos.csv" else 1)],
            "contagem": len(linhas),
            "bytes": os.path.getsize(caminho),
            "sha256": _sha256(caminho),
        }

    # ---- carga_oltp.sql: saida exata do gerador em --formato sql ----
    sql_path = escrever_sql(u, destino)
    sql_nome = os.path.basename(sql_path)
    arquivos[sql_nome] = {
        "bytes": os.path.getsize(sql_path),
        "sha256": _sha256(sql_path),
    }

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

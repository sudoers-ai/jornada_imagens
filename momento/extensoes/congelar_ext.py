# -*- coding: utf-8 -*-
"""Congela os momentos SEGUINTES da Liga (pequena, crescimento, historico).

Reusa a PARTE COMUM do congelamento canonico (momento/congelar/congelar.py):
mesma formatacao de CSV (COPY ... WITH FORMAT csv), mesmo MOMENTO.json, mesmo
escrever_sql. So o CONTEUDO de cada momento vem das extensoes:

  v1-pequena-2026-03     -> extensoes/pequena.py     (recorte do nucleo)
  v1-crescimento-2026-12 -> extensoes/crescimento.py (nucleo + pessoas/pedidos novos)
  v1-historico-2020      -> extensoes/historico.py   (serie diaria, outra forma)

Deterministico: rodar duas vezes no mesmo ambiente produz os mesmos bytes.
Nao usa o relogio. Uso:  python -I congelar_ext.py <nome-do-momento> <destino>
"""
from __future__ import annotations

import json
import os
import sys

_AQUI = os.path.dirname(os.path.abspath(__file__))
_CONG = os.path.normpath(os.path.join(_AQUI, "..", "congelar"))
_GER = os.path.normpath(os.path.join(_AQUI, "..", "gerador"))
# ordem de busca: gerador canonico primeiro (liga_sudoers_gen), depois a parte
# comum (congelar) e por fim as extensoes (pequena/crescimento/historico).
sys.path.insert(0, _AQUI)
sys.path.insert(0, _CONG)
sys.path.insert(0, _GER)

import congelar  # noqa: E402  (parte comum: tabelas_oltp, tabelas_universo, _meta...)
from liga_sudoers_gen import gerar_universo, escrever_sql, SEMENTE  # noqa: E402
import pequena  # noqa: E402
import crescimento  # noqa: E402
import historico  # noqa: E402


# data-ancora (o "corte"/fim de cada momento; nunca o relogio)
DATAS = {
    "v1-pequena-2026-03": pequena.CORTE,
    "v1-crescimento-2026-12": "2026-11-30",
    "v1-historico-2020": historico.FIM,
}


class UniversoVar:
    """Universo-like com as listas de um momento; resumo() igual ao canonico."""

    def __init__(self, semente, categorias, produtos, pessoas, dispositivos,
                 pedidos, eventos, reviews, aneis_fraude):
        self.semente = semente
        self.categorias = categorias
        self.produtos = produtos
        self.pessoas = pessoas
        self.dispositivos = dispositivos
        self.pedidos = pedidos
        self.eventos = eventos
        self.reviews = reviews
        self.aneis_fraude = aneis_fraude

    def resumo(self) -> dict:
        fraudes = [p for p in self.pedidos if p["fraude"]]
        motivos = {}
        for p in fraudes:
            motivos[p["motivo_fraude"]] = motivos.get(p["motivo_fraude"], 0) + 1
        return {
            "semente": self.semente,
            "categorias": len(self.categorias),
            "produtos": len(self.produtos),
            "pessoas": len(self.pessoas),
            "dispositivos": len(self.dispositivos),
            "pedidos": len(self.pedidos),
            "itens_pedidos": sum(len(p["itens"]) for p in self.pedidos),
            "eventos_clickstream": len(self.eventos),
            "reviews": len(self.reviews),
            "pedidos_fraudulentos": len(fraudes),
            "taxa_fraude_pct": round(100 * len(fraudes) / max(len(self.pedidos), 1), 2),
            "fraude_por_motivo": motivos,
            "aneis_fraude": len(self.aneis_fraude),
        }


def _universo_pequena():
    u = gerar_universo()
    r = pequena.recortar(u)
    return UniversoVar(SEMENTE, r["categorias"], r["produtos"], r["pessoas"],
                       r["dispositivos"], r["pedidos"], r["eventos"],
                       r["reviews"], r["aneis_fraude"])


def _universo_crescimento():
    u = gerar_universo()
    extra = crescimento.acrescentar(u)
    return UniversoVar(
        SEMENTE,
        list(u.categorias), list(u.produtos),
        list(u.pessoas) + extra["pessoas"],
        list(u.dispositivos) + extra["dispositivos"],
        list(u.pedidos) + extra["pedidos"],
        list(u.eventos),                        # clickstream fica igual ao nucleo
        list(u.reviews) + extra["reviews"],
        list(u.aneis_fraude),                   # aneis sao do nucleo
    )


def _congelar_universo(u, nome, destino):
    """Grava OLTP + universo/ + carga_oltp.sql + MOMENTO.json, formato canonico."""
    os.makedirs(destino, exist_ok=True)
    arquivos = {}

    oltp, chaves_oltp = congelar.tabelas_oltp(u)
    for nm, (colunas, linhas) in oltp.items():
        caminho = os.path.join(destino, nm)
        congelar._escrever_csv(caminho, linhas)
        arquivos[nm] = congelar._meta(caminho, colunas, chaves_oltp.get(nm, colunas[:1]), linhas)

    uni, chaves_uni = congelar.tabelas_universo(u)
    for nm, (colunas, linhas) in uni.items():
        rel = "universo/" + nm
        caminho = os.path.join(destino, rel)
        congelar._escrever_csv(caminho, linhas)
        arquivos[rel] = congelar._meta(caminho, colunas, chaves_uni[nm], linhas)

    sql_path = escrever_sql(u, destino)
    sql_nome = os.path.basename(sql_path)
    arquivos[sql_nome] = {"bytes": os.path.getsize(sql_path), "sha256": congelar._sha256(sql_path)}

    return arquivos, u.resumo()


def _congelar_historico(nome, destino):
    """So uma serie diaria (data, peso_kg).

    Ao contrario das tabelas relacionais (COPY csv, sem cabecalho), a serie sai
    COM cabecalho "data,peso_kg": e, DE PROPOSITO, byte a byte igual ao
    dados/serie_peso.csv de jornada_dados_ds_series_temporais (mesmo sha256),
    para que os numeros ja fixados daquele curso continuem valendo.
    """
    os.makedirs(destino, exist_ok=True)
    linhas = [(r["data"], r["peso_kg"]) for r in historico.tabela()]
    caminho = os.path.join(destino, "serie.csv")
    with open(caminho, "wb") as fh:
        fh.write(b"data,peso_kg\n")
        for data, peso in linhas:
            fh.write(("%s,%s\n" % (data, peso)).encode("utf-8"))
    meta = {
        "colunas": ["data", "peso_kg"],
        "ordenado_por": ["data"],
        "contagem": len(linhas),
        "bytes": os.path.getsize(caminho),
        "sha256": congelar._sha256(caminho),
    }
    arquivos = {"serie.csv": meta}
    pesos = [p for _, p in linhas]
    resumo = {
        "semente": historico.SEMENTE,
        "serie_dias": len(linhas),
        "peso_kg_min": min(pesos),
        "peso_kg_max": max(pesos),
        "peso_kg_total": int(sum(pesos)),
        "inicio": linhas[0][0],
        "fim": linhas[-1][0],
    }
    return arquivos, resumo


def _escrever_momento(nome, destino, arquivos, resumo):
    gerador_py = os.path.join(_GER, "liga_sudoers_gen.py")
    try:
        import faker
        faker_ver = faker.VERSION
    except Exception:
        faker_ver = None
    try:
        import numpy
        numpy_ver = numpy.__version__
    except Exception:
        numpy_ver = None
    try:
        import pandas
        pandas_ver = pandas.__version__
    except Exception:
        pandas_ver = None

    momento = {
        "nome": nome,
        "universo": "v1",
        "data": DATAS[nome],
        "semente": SEMENTE,
        "versoes": {
            "python": "%d.%d.%d" % sys.version_info[:3],
            "faker": faker_ver,
            "numpy": numpy_ver,
            "pandas": pandas_ver,
        },
        "gerador": {"arquivo": "liga_sudoers_gen.py", "md5": congelar._md5(gerador_py)},
        "resumo": resumo,
        "arquivos": arquivos,
    }
    with open(os.path.join(destino, "MOMENTO.json"), "w", encoding="utf-8") as fh:
        json.dump(momento, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")


def main():
    if len(sys.argv) < 3:
        raise SystemExit("uso: congelar_ext.py <nome-do-momento> <destino>")
    nome, destino = sys.argv[1], sys.argv[2]
    os.makedirs(destino, exist_ok=True)

    if nome == "v1-pequena-2026-03":
        arquivos, resumo = _congelar_universo(_universo_pequena(), nome, destino)
    elif nome == "v1-crescimento-2026-12":
        arquivos, resumo = _congelar_universo(_universo_crescimento(), nome, destino)
    elif nome == "v1-historico-2020":
        arquivos, resumo = _congelar_historico(nome, destino)
    else:
        raise SystemExit("momento desconhecido: " + nome)

    _escrever_momento(nome, destino, arquivos, resumo)
    print("congelado:", nome, "->", destino)
    print(json.dumps({k: v.get("contagem") for k, v in arquivos.items() if "contagem" in v}, ensure_ascii=False))


if __name__ == "__main__":
    main()

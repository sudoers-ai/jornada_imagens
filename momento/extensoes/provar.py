# -*- coding: utf-8 -*-
"""
Prova das extensoes dos momentos (PROVISORIO).

Enquanto o ramo unif/momento nao commita o script de congelamento canonico,
este harness congela cada momento do MESMO jeito descrito no contrato (um CSV
por tabela, ordem da chave, UTF-8) e prova, sem Docker:

  * determinismo: congelar duas vezes (gerando do zero) da os mesmos sha256;
  * prefixo exato: toda linha do nucleo dentro de pequena e de crescimento e,
    byte a byte, a linha do momento v1-padrao (as linhas comuns tem o mesmo
    sha256);
  * tamanhos em disco.

Quando o script canonico existir, a PARTE COMUM (escrita de CSV, MOMENTO.json,
imagem) passa a ser dele; aqui ficam so as extensoes (pequena/crescimento/
historico). Uso:  python provar.py /saida
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import sys

from liga_sudoers_gen import gerar_universo
import pequena
import crescimento
import historico


def _v(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if x is None:
        return ""
    return str(x)


# tabela -> (colunas, funcao de chave para ordenar)
COLS = {
    "categorias": (["id", "descricao"], lambda r: r["id"]),
    "produtos": (["id", "id_categoria", "categoria", "descricao", "valor_unit", "estoque", "ativo"], lambda r: r["id"]),
    "pessoas": (["id", "nome", "sexo", "dt_nasc", "cpf", "email", "telefone", "uf", "cidade",
                 "dispositivo_padrao", "device_id", "created_at"], lambda r: r["id"]),
    "dispositivos": (["device_id", "modelo", "so", "qtd_donos", "compartilhado"], lambda r: r["device_id"]),
    "pedidos": (["id", "id_pessoa", "dt_venda", "valor_total", "fraude", "motivo_fraude"], lambda r: r["id"]),
    "itens_pedidos": (["id_pedido", "id_produto", "descricao", "categoria", "qtde", "valor_unit", "valor_total"],
                      lambda r: (r["id_pedido"], r["id_produto"])),
    "auditoria_pedidos": (["id_pedido", "geohash", "lat", "lon", "dispositivo", "device_id", "uf", "telefone"],
                          lambda r: r["id_pedido"]),
    "eventos": (["id_pessoa", "ts", "dia", "id_sessao", "tipo_evento", "id_produto", "categoria",
                 "dispositivo", "device_id", "geohash", "duracao_ms"],
                lambda r: (r["id_pessoa"], r["ts"], r["id_sessao"], r["tipo_evento"], r["id_produto"])),
    "reviews": (["id", "id_produto", "id_pessoa", "id_pedido", "nota", "titulo", "comentario",
                 "compra_verificada", "created_at"], lambda r: r["id"]),
    "aneis_fraude": (["id_anel", "dispositivo", "device_id", "telefone", "membros"], lambda r: r["id_anel"]),
    "serie": (["data", "peso_kg"], lambda r: r["data"]),
}


def _achatar_pedidos(pedidos):
    """De pedidos aninhados do gerador tira itens_pedidos e auditoria_pedidos."""
    itens, aud = [], []
    for p in pedidos:
        for it in p["itens"]:
            itens.append(dict(it, id_pedido=p["id"]))
        a = p["auditoria"]
        aud.append(dict(a, id_pedido=p["id"]))
    return itens, aud


def montar(nome, u):
    """dict tabela -> lista de linhas, ja no formato plano."""
    if nome == "v1-historico-2020":
        return {"serie": historico.tabela()}

    if nome == "v1-padrao-2026-09":
        t = {"categorias": list(u.categorias), "produtos": list(u.produtos),
             "pessoas": list(u.pessoas), "dispositivos": list(u.dispositivos),
             "pedidos": list(u.pedidos), "eventos": list(u.eventos),
             "reviews": list(u.reviews), "aneis_fraude": list(u.aneis_fraude)}
    elif nome == "v1-pequena-2026-03":
        t = dict(pequena.recortar(u))
    elif nome == "v1-crescimento-2026-12":
        extra = crescimento.acrescentar(u)
        t = {"categorias": list(u.categorias), "produtos": list(u.produtos),
             "pessoas": list(u.pessoas) + extra["pessoas"],
             "dispositivos": list(u.dispositivos) + extra["dispositivos"],
             "pedidos": list(u.pedidos) + extra["pedidos"],
             "eventos": list(u.eventos),
             "reviews": list(u.reviews) + extra["reviews"],
             "aneis_fraude": list(u.aneis_fraude)}
    else:
        raise ValueError(nome)

    itens, aud = _achatar_pedidos(t["pedidos"])
    t["itens_pedidos"] = itens
    t["auditoria_pedidos"] = aud
    return t


def _linha_csv(cols, r):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([_v(r.get(c)) if c != "membros" else json.dumps(r.get("membros"))
                for c in cols])
    return buf.getvalue()


def congelar(tabelas, destino):
    """Escreve um CSV por tabela, ordem da chave. Devolve sha256/bytes/linhas
    e um indice linha-a-linha (chave -> linha csv) para a prova de prefixo."""
    os.makedirs(destino, exist_ok=True)
    meta, indice = {}, {}
    for nome, linhas in sorted(tabelas.items()):
        cols, chave = COLS[nome]
        linhas = sorted(linhas, key=chave)
        caminho = os.path.join(destino, nome + ".csv")
        with open(caminho, "w", encoding="utf-8", newline="") as fh:
            fh.write(",".join(cols) + "\n")
            porchave = {}
            for r in linhas:
                s = _linha_csv(cols, r)
                fh.write(s)
                porchave[chave(r)] = s
        indice[nome] = porchave
        dados = open(caminho, "rb").read()
        meta[nome] = {"sha256": hashlib.sha256(dados).hexdigest(),
                      "bytes": len(dados), "linhas": len(linhas)}
    return meta, indice


MOMENTOS = ["v1-padrao-2026-09", "v1-pequena-2026-03",
            "v1-crescimento-2026-12", "v1-historico-2020"]


def rodada(raiz):
    u = gerar_universo()
    metas, indices = {}, {}
    for m in MOMENTOS:
        metas[m], indices[m] = congelar(montar(m, u), os.path.join(raiz, m))
    return metas, indices


def main():
    raiz = sys.argv[1] if len(sys.argv) > 1 else "/saida"
    a_meta, a_idx = rodada(os.path.join(raiz, "a"))
    b_meta, b_idx = rodada(os.path.join(raiz, "b"))

    # 1) determinismo: congelar duas vezes = mesmos sha256
    det = {}
    for m in MOMENTOS:
        iguais = all(a_meta[m][t]["sha256"] == b_meta[m][t]["sha256"] for t in a_meta[m])
        det[m] = iguais

    # 2) prefixo exato: linhas comuns com o nucleo tem a mesma linha (sha256)
    def prefixo(momento):
        res = {}
        pad = a_idx["v1-padrao-2026-09"]
        for t, porchave in a_idx[momento].items():
            if t not in pad:
                continue
            comuns = set(porchave) & set(pad[t])
            iguais = sum(1 for k in comuns if porchave[k] == pad[t][k])
            res[t] = {"comuns": len(comuns), "iguais": iguais,
                      "ok": iguais == len(comuns)}
        return res

    pref_peq = prefixo("v1-pequena-2026-03")
    pref_cre = prefixo("v1-crescimento-2026-12")

    # 3) tamanhos
    tamanhos = {m: {"total_bytes": sum(v["bytes"] for v in a_meta[m].values()),
                    "tabelas": {t: a_meta[m][t]["linhas"] for t in a_meta[m]}}
                for m in MOMENTOS}

    relatorio = {
        "determinismo": det,
        "prefixo_pequena": pref_peq,
        "prefixo_crescimento": pref_cre,
        "tamanhos": tamanhos,
        "sha256_a": {m: {t: a_meta[m][t]["sha256"] for t in a_meta[m]} for m in MOMENTOS},
    }
    print(json.dumps(relatorio, ensure_ascii=False, indent=1))

    ok = (all(det.values())
          and all(v["ok"] for v in pref_peq.values())
          and all(v["ok"] for v in pref_cre.values()))
    print("RESULTADO:", "VERDE" if ok else "VERMELHO")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

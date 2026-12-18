# -*- coding: utf-8 -*-
"""
Extensao do momento v1-pequena-2026-03: a loja pequena do comeco.

NAO gera dado novo. Recorta um PREFIXO do nucleo (universo v1, o mesmo
gerador canonico, a mesma semente 42): as primeiras N pessoas e so os
pedidos delas ate uma data de corte. Cada linha que sai daqui e, byte a
byte, a mesma linha do momento v1-padrao-2026-09. E por isso que o nucleo
dentro de pequena e prefixo exato do nucleo cheio.

Para quem e: os cursos do zero (SQL do Zero, Linux do Zero). Eles precisam
de uma loja que caiba na cabeca - poucas dezenas de clientes e de pedidos -
e de propriedades didaticas, em especial HAVER CLIENTES SEM COMPRA (para o
LEFT JOIN / NOT IN). O recorte abaixo preserva isso.

Como nao ha sorteio (e um recorte deterministico do nucleo), nao ha semente
propria: acrescentar pequena nao muda nenhum outro momento, e pequena nao
muda uma linha do nucleo.

Numeros do recorte (medidos no nucleo, semente 42):
  N = 40 primeiras pessoas  |  corte = ate 2026-03-31 (o primeiro mes da loja)
  -> 40 pessoas, 60 pedidos, 11 pessoas sem compra, catalogo completo.
"""
from __future__ import annotations

NOME = "v1-pequena-2026-03"
N_PESSOAS = 40
CORTE = "2026-03-31"          # inclusive; o nucleo comeca em 2026-03-05


def recortar(u):
    """Devolve um dict tabela -> lista de linhas, todas copiadas do nucleo.

    u e o Universo do gerador canonico (gerar_universo()).
    """
    ids_pessoa = set(range(1, N_PESSOAS + 1))

    pessoas = [p for p in u.pessoas if p["id"] in ids_pessoa]
    categorias = list(u.categorias)                 # catalogo completo (identico)
    produtos = list(u.produtos)                     # catalogo completo (identico)

    pedidos = [p for p in u.pedidos
               if p["id_pessoa"] in ids_pessoa and p["dt_venda"][:10] <= CORTE]
    ids_pedido = set(p["id"] for p in pedidos)

    # derivados: so o que pertence ao recorte, copiado verbatim
    reviews = [r for r in u.reviews if r["id_pedido"] in ids_pedido]
    eventos = [e for e in u.eventos if e["id_pessoa"] in ids_pessoa]

    # aneis de fraude: so os que estao INTEIROS dentro das primeiras N pessoas
    aneis = [a for a in u.aneis_fraude if set(a["membros"]) <= ids_pessoa]

    # catalogo de dispositivos: so os device_id citados pelo recorte, verbatim
    device_ids = set(p["device_id"] for p in pessoas)
    for a in aneis:
        device_ids.add(a["device_id"])
    for ped in pedidos:
        device_ids.add(ped["auditoria"]["device_id"])
    dispositivos = [d for d in u.dispositivos if d["device_id"] in device_ids]

    return {
        "categorias": categorias,
        "produtos": produtos,
        "pessoas": pessoas,
        "dispositivos": dispositivos,
        "pedidos": pedidos,
        "eventos": eventos,
        "reviews": reviews,
        "aneis_fraude": aneis,
    }

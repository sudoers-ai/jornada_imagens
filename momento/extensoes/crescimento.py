# -*- coding: utf-8 -*-
"""
Extensao do momento v1-crescimento-2026-12: a Liga depois que cresceu.

Parte do nucleo (universo v1, gerador canonico, semente 42) e ACRESCENTA
pessoas novas (ids 501 em diante) e os pedidos novos (ids 5001 em diante),
sorteados DIA A DIA ate 2026-11-30. Nenhuma linha do nucleo e tocada: as
pessoas 1..500, os produtos, as categorias e os primeiros 5.000 pedidos saem
identicos ao momento v1-padrao-2026-09 (prefixo exato).

Molde: o eventos.py de jornada_dados_ds_escala - a tecnica do crescimento
semeado por dia. A QUANTIDADE de cada dia vem de uma curva de crescimento
deterministica (independe das outras extensoes); o CONTEUDO de cada dia e
semeado por (semente, dia), entao gerar so um dia, ou todos, da os mesmos
bytes, e acrescentar um dia no fim nao muda os dias anteriores.

Semente propria, derivada de 42 e do nome "crescimento" (SEMENTE_CRESC),
para nao colidir com nenhuma outra extensao.

Para quem e: os cursos de volume - ds_escala, ds_capstone (usa 45 mil
pedidos), ds_cloud (usa 20 mil) e spark. O alvo abaixo (50 mil pedidos no
total) serve aos tres e cabe num notebook de 8 GB.

O clickstream (tabela eventos) NAO e congelado aqui: ele e muitos milhoes de
linhas e e regenerado pelo proprio curso ds_escala, deterministicamente, por
cima deste cadastro. Aqui a tabela eventos fica igual a do nucleo.
"""
from __future__ import annotations

import hashlib
import random
from datetime import datetime, timedelta

import numpy as np

from liga_sudoers_gen import (CATEGORIAS, MODELOS_DISPOSITIVO, TAXA_FRAUDE_DEVICE, TAXA_FRAUDE_GEO,
                              TITULOS_REVIEW, FRASES_REVIEW, TAXA_REVIEW, UF_LEGITIMAS, UF_SUSPEITAS,
                              _device_id, _geo_da_uf, _so_do_modelo, _telefone)

try:
    from faker import Faker
except ImportError:  # pragma: no cover
    raise SystemExit("Faltou a lib Faker. Rode: pip install -r requirements.txt")

NOME = "v1-crescimento-2026-12"

# semente derivada de 42 e do nome, estavel entre maquinas
SEMENTE_CRESC = 42 * 1_000_003 + int(hashlib.sha256(b"crescimento").hexdigest()[:8], 16)

# a janela do crescimento: do primeiro dia do nucleo ate 30/11/2026
INICIO = datetime(2026, 3, 5, 12, 0, 0)
FIM = datetime(2026, 11, 30, 23, 59, 59)
DIAS = (FIM.date() - INICIO.date()).days + 1      # 271 dias

NOVAS_PESSOAS = 5_000           # ids 501..5500
NOVOS_PEDIDOS = 45_000          # ids 5001..50000
# a loja cresce: comeca devagar e acelera (fator do primeiro ao ultimo dia)
CRESCE_DE, CRESCE_ATE = 1.0, 6.0


def _curva():
    """Peso de cada dia: crescimento geometrico suave, com fim de semana mais
    fraco. Deterministica, nao usa semente."""
    dias = np.arange(DIAS)
    base = CRESCE_DE * (CRESCE_ATE / CRESCE_DE) ** (dias / (DIAS - 1))
    dow = np.array([(INICIO + timedelta(days=int(d))).weekday() for d in dias])
    fds = np.where(dow >= 5, 0.6, 1.0)
    return base * fds


def _repartir(total, pesos):
    """Divide 'total' inteiro entre os dias na proporcao de 'pesos', somando
    exatamente 'total'. Deterministico (cumulativo-piso)."""
    pesos = np.asarray(pesos, dtype=float)
    cum = np.floor(total * np.cumsum(pesos) / pesos.sum()).astype(np.int64)
    return np.diff(np.concatenate([[0], cum]))


def _nova_pessoa(pid, dia_dt, fake, rnd):
    """Uma pessoa nova, no MESMO formato do gerador canonico."""
    sexo = rnd.choice(["M", "F"])
    uf = rnd.choice(UF_LEGITIMAS)
    return {
        "id": pid,
        "nome": fake.name_male() if sexo == "M" else fake.name_female(),
        "sexo": sexo,
        "dt_nasc": fake.date_of_birth(minimum_age=18, maximum_age=80).isoformat(),
        "cpf": fake.cpf(),
        "email": f"usuario{pid}@ligasudoers.com.br",
        "telefone": _telefone(rnd),
        "uf": uf,
        "cidade": fake.city(),
        "dispositivo_padrao": rnd.choice(MODELOS_DISPOSITIVO),
        "device_id": _device_id(rnd),
        "created_at": (dia_dt - timedelta(days=rnd.randint(0, 30))).isoformat(),
    }


def _novo_pedido(pid, pessoa, dia_dt, produtos, rnd):
    """Um pedido novo, no MESMO formato do gerador canonico. So fraude
    geografica e de troca de dispositivo (aneis sao do nucleo, nao crescem)."""
    dt = dia_dt + timedelta(seconds=rnd.randint(0, 86399))
    dispositivo = pessoa["dispositivo_padrao"]
    device_id = pessoa["device_id"]
    telefone = pessoa["telefone"]
    uf = pessoa["uf"]
    fraude, motivo = False, None

    sorteio = rnd.random()
    if sorteio < TAXA_FRAUDE_GEO:
        uf = rnd.choice(UF_SUSPEITAS)
        fraude, motivo = True, "geolocalizacao"
    elif sorteio < TAXA_FRAUDE_GEO + TAXA_FRAUDE_DEVICE:
        outros = [m for m in MODELOS_DISPOSITIVO if m != pessoa["dispositivo_padrao"]]
        dispositivo = rnd.choice(outros)
        device_id = _device_id(rnd)
        fraude, motivo = True, "troca_dispositivo"

    itens, total = [], 0.0
    for prod in rnd.sample(produtos, rnd.randint(1, 5)):
        qtde = rnd.randint(1, 4)
        vt = round(prod["valor_unit"] * qtde, 2)
        total += vt
        itens.append({
            "id_produto": prod["id"], "descricao": prod["descricao"],
            "categoria": prod["categoria"], "qtde": qtde,
            "valor_unit": prod["valor_unit"], "valor_total": vt,
        })
    return {
        "id": pid, "id_pessoa": pessoa["id"], "dt_venda": dt.isoformat(),
        "valor_total": round(total, 2), "itens": itens,
        "auditoria": dict(zip(("geohash", "lat", "lon"), _geo_da_uf(uf, rnd)), **{
            "dispositivo": dispositivo, "device_id": device_id,
            "uf": uf, "telefone": telefone,
        }),
        "fraude": fraude, "motivo_fraude": motivo,
    }


def acrescentar(u):
    """Recebe o Universo do nucleo (gerar_universo()) e devolve as linhas
    NOVAS por tabela (ids > os do nucleo). Nao altera u."""
    curva = _curva()
    pessoas_dia = _repartir(NOVAS_PESSOAS, curva)
    pedidos_dia = _repartir(NOVOS_PEDIDOS, curva)

    prox_pessoa = max(p["id"] for p in u.pessoas) + 1          # 501
    prox_pedido = max(p["id"] for p in u.pedidos) + 1          # 5001
    prox_review = (max((r["id"] for r in u.reviews), default=0) + 1)

    pessoas_nucleo = list(u.pessoas)
    novas_pessoas, novos_pedidos, novas_reviews = [], [], []
    todas_pessoas = list(pessoas_nucleo)      # cresce ao longo dos dias

    for dia in range(DIAS):
        dia_dt = datetime(INICIO.year, INICIO.month, INICIO.day) + timedelta(days=dia, hours=0)
        rnd = random.Random(SEMENTE_CRESC * 1_000_000 + dia)
        fake = Faker("pt_BR")
        Faker.seed(SEMENTE_CRESC + dia)

        # pessoas que chegam hoje
        for _ in range(int(pessoas_dia[dia])):
            p = _nova_pessoa(prox_pessoa, dia_dt, fake, rnd)
            novas_pessoas.append(p)
            todas_pessoas.append(p)
            prox_pessoa += 1

        # pedidos de hoje: de qualquer pessoa que ja existe
        for _ in range(int(pedidos_dia[dia])):
            pessoa = rnd.choice(todas_pessoas)
            ped = _novo_pedido(prox_pedido, pessoa, dia_dt, u.produtos, rnd)
            novos_pedidos.append(ped)
            prox_pedido += 1
            # review do pedido novo, mesma taxa do nucleo
            if rnd.random() < TAXA_REVIEW:
                item = rnd.choice(ped["itens"])
                nota = rnd.choices([1, 2, 3, 4, 5], weights=[5, 8, 15, 32, 40])[0]
                novas_reviews.append({
                    "id": prox_review, "id_produto": item["id_produto"],
                    "id_pessoa": ped["id_pessoa"], "id_pedido": ped["id"],
                    "nota": nota, "titulo": rnd.choice(TITULOS_REVIEW[nota]),
                    "comentario": " ".join(rnd.sample(FRASES_REVIEW[nota], k=rnd.randint(1, 2))),
                    "compra_verificada": True, "created_at": ped["dt_venda"],
                })
                prox_review += 1

    # catalogo de dispositivos das pessoas novas (device_id unico cada)
    novos_dispositivos = []
    for p in novas_pessoas:
        novos_dispositivos.append({
            "device_id": p["device_id"], "modelo": p["dispositivo_padrao"],
            "so": _so_do_modelo(p["dispositivo_padrao"]),
            "qtd_donos": 1, "compartilhado": False,
        })

    return {
        "pessoas": novas_pessoas,
        "pedidos": novos_pedidos,
        "reviews": novas_reviews,
        "dispositivos": novos_dispositivos,
    }

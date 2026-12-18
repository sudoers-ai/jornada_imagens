# -*- coding: utf-8 -*-
"""
Extensao do momento v1-historico-2020: o passado da mesma loja.

Serie DIARIA do peso transportado pela Liga Sudoers, em quilos, de
2020-01-01 a 2024-12-31. Com tendencia, sazonalidade semanal e anual,
feriados e eventos da Liga - tudo o que uma serie real tem.

Molde e semente: COPIA FIEL do gerador de jornada_dados_ds_series_temporais
(gerador/serie_peso.py), com a MESMA semente 42 e o MESMO intervalo. E de
proposito: o curso series_temporais ja fixou numeros sobre essa serie
(liga/referencia.json). Derivar outra semente mudaria os numeros daquele
curso, o que a regra proibe. Por isso historico reproduz a serie byte a byte
(a prova confere que bate com a serie_peso.csv do curso). Como e uma serie
independente, acrescentar historico nao muda pequena nem crescimento.

Continuidade com o nucleo ("a loja de 2025 cresce a partir dela"):
  a tendencia e NIVEL_BASE + TENDENCIA_DIA * t. No ultimo dia de 2024
  (t = 1826) o nivel-base chega a ~1.274 kg/dia; a serie segue subindo no
  mesmo ritmo ate o inicio do nucleo (2026-03), sem salto. A funcao
  nivel_tendencia(data) devolve esse nivel em qualquer data, inclusive depois
  de 2024, e e isso que amarra a serie historica ao comeco da loja de 2026.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NOME = "v1-historico-2020"

SEMENTE = 42
INICIO = "2020-01-01"
FIM = "2024-12-31"

NIVEL_BASE = 1000.0
TENDENCIA_DIA = 0.15

# fator por dia da semana: 2a(0) sai vazio, 6a(4) cheio, fim de semana fraco
FATOR_SEMANA = np.array([0.80, 0.95, 1.05, 1.15, 1.25, 0.70, 0.50])

# feriados nacionais (mes, dia): quase nao ha transporte
FERIADOS = {(1, 1), (4, 21), (5, 1), (9, 7), (10, 12), (11, 2), (11, 15), (12, 25)}
MEIO_FERIADO = {(12, 24), (12, 31)}

# eventos da Liga (mes, dia): mutirao de entregas, pico de carga
EVENTOS = {(3, 15): 1.7, (6, 20): 1.5, (11, 11): 1.9}


def gerar():
    """DataFrame com data (datetime) e peso_kg (int). Identico ao curso."""
    rng = np.random.default_rng(SEMENTE)
    datas = pd.date_range(INICIO, FIM, freq="D")
    t = np.arange(len(datas))

    tendencia = NIVEL_BASE + TENDENCIA_DIA * t
    semanal = FATOR_SEMANA[datas.dayofweek.to_numpy()]
    dia_do_ano = datas.dayofyear.to_numpy()
    anual = 1.0 + 0.20 * np.sin(2 * np.pi * (dia_do_ano - 80) / 365.0)

    feriado = np.ones(len(datas))
    evento = np.ones(len(datas))
    for i, d in enumerate(datas):
        chave = (d.month, d.day)
        if chave in FERIADOS:
            feriado[i] = 0.35
        elif chave in MEIO_FERIADO:
            feriado[i] = 0.55
        if chave in EVENTOS:
            evento[i] = EVENTOS[chave]

    ruido = 1.0 + rng.normal(0.0, 0.05, len(datas))
    peso = tendencia * semanal * anual * feriado * evento * ruido
    peso = np.clip(np.rint(peso), 50, None).astype(int)

    return pd.DataFrame({"data": datas, "peso_kg": peso})


def nivel_tendencia(data_iso: str) -> float:
    """O nivel-base (kg/dia) da tendencia em qualquer data, inclusive depois de
    2024. E o fio que liga a serie historica ao comeco do nucleo (2026)."""
    t = (pd.Timestamp(data_iso) - pd.Timestamp(INICIO)).days
    return NIVEL_BASE + TENDENCIA_DIA * t


def tabela():
    """As linhas da serie, ja em texto, para o congelamento (ordem = data)."""
    df = gerar()
    return [{"data": d.strftime("%Y-%m-%d"), "peso_kg": int(v)}
            for d, v in zip(df["data"], df["peso_kg"])]

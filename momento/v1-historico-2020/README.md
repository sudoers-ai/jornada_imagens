# Momento v1-historico-2020

O passado da mesma loja: a serie DIARIA do peso transportado pela Liga Sudoers,
em quilos, de 2020-01-01 a 2024-12-31. Tem tendencia, sazonalidade semanal e
anual, feriados e eventos da Liga.

Receita: `extensoes/historico.py` - copia fiel do molde de
jornada_dados_ds_series_temporais (`gerador/serie_peso.py`), com a MESMA
semente 42 e o MESMO intervalo. De proposito: aquele curso ja fixou numeros
sobre essa serie, e derivar outra semente mudaria os numeros dele. A prova
confere que o `serie.csv` gerado e byte a byte igual ao `dados/serie_peso.csv`
do curso (mesmo sha256) - o curso nao muda.

## Numeros congelados (medidos)

| Tabela | Linhas |
|---|---|
| serie (data, peso_kg) | 1.827 dias |

Tamanho em disco (CSV): ~28 KB.

## Continuidade com o nucleo

A tendencia e `NIVEL_BASE + TENDENCIA_DIA * t`. No ultimo dia de 2024 o
nivel-base chega a ~1.274 kg/dia e segue subindo no mesmo ritmo ate o comeco do
nucleo (2026-03), sem salto. A funcao `historico.nivel_tendencia(data)` devolve
esse nivel em qualquer data: e o fio que liga a serie historica a loja de 2026,
que "cresce a partir dela".

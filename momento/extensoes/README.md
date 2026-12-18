# Extensoes dos momentos da Liga

Os momentos SEGUINTES da Liga (todos do universo v1, mesmo gerador, mesma
semente 42; a "pessoa 1" e a mesma em todos). Cada extensao parte do nucleo
(o momento `v1-padrao-2026-09`, gerado por `liga_sudoers_gen.py`) e:

- nao altera NENHUMA linha do nucleo;
- tem a sua propria semente, derivada de 42 e do nome, entao acrescentar uma
  extensao nao muda o resultado das outras.

| Arquivo | Momento | O que faz |
|---|---|---|
| `pequena.py` | `v1-pequena-2026-03` | recorta um PREFIXO do nucleo: as 40 primeiras pessoas e so os pedidos delas ate 2026-03-31 |
| `crescimento.py` | `v1-crescimento-2026-12` | ACRESCENTA pessoas (501+) e pedidos (5001+) sorteados dia a dia ate 2026-11-30 |
| `historico.py` | `v1-historico-2020` | serie diaria de peso transportado, 2020-2024 (copia fiel do molde de series_temporais) |

`liga_sudoers_gen.py` e copia fiel do gerador canonico (md5
`c3dfeabc068088781c6dcab709f8831b`), so para estas extensoes rodarem sozinhas.

## Como o congelamento funciona

O FORMATO e a MECANICA do congelamento (um CSV por tabela na ordem da chave,
o `MOMENTO.json` com sha256, a imagem `liga-dados:<momento>` sobre o busybox)
sao do executor do primeiro momento (`v1-padrao-2026-09`). Quando aquele
script estiver pronto, ele congela tambem estes momentos a partir das
extensoes acima - a parte comum nao muda.

Enquanto isso, `provar.py` congela do mesmo jeito descrito no contrato e PROVA,
sem Docker, o que uma extensao precisa garantir:

```
# container descartavel, sem subir servico, sem vaga de laboratorio
docker run --rm --memory=1g -v "$PWD":/ext:ro -v /tmp/saida:/saida python:3.11-slim \
  bash -lc "cp /ext/*.py /tmp/ && pip install -q -r /ext/requirements.txt && cd /tmp && python provar.py /saida"
```

Provas (todas VERDES na medicao):

- **determinismo**: congelar duas vezes (gerando do zero) da os mesmos sha256
  em cada tabela de cada momento;
- **prefixo exato**: toda linha do nucleo dentro de `pequena` e de
  `crescimento` e, byte a byte, a mesma linha de `v1-padrao-2026-09` (as 10
  tabelas batem: pessoas, produtos, pedidos, itens, auditoria, eventos,
  reviews, dispositivos, aneis, categorias);
- **historico sem mexer no curso**: `serie.csv` e byte a byte igual ao
  `dados/serie_peso.csv` de jornada_dados_ds_series_temporais (mesmo sha256),
  entao os numeros ja fixados daquele curso continuam valendo.

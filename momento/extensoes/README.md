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
no mesmo texto do `COPY ... WITH (FORMAT csv)`, o `MOMENTO.json` com sha256, a
imagem `liga-dados:<momento>` sobre o busybox) sao do primeiro momento
(`v1-padrao-2026-09`, em `momento/congelar/congelar.py`). O congelamento destas
extensoes REUSA essa parte comum: `congelar_ext.py` importa as mesmas funcoes
de `congelar.py` e so troca o CONTEUDO (recorte/acrescimo/serie). Cada momento
ja esta congelado na sua pasta `momento/<momento>/` com `MOMENTO.json`,
sentinela de bytes (`tests/<momento>.sha256`), `Dockerfile` e `Makefile`.

Regenerar (deterministico, num container descartavel; sem vaga de laboratorio):

```
./congelar_ext.sh v1-pequena-2026-03        # ou v1-crescimento-2026-12 / v1-historico-2020
```

Construir e provar a imagem (precisa de vaga de laboratorio):

```
cd ../v1-pequena-2026-03 && make construir && make testar && make sentinela
```

`provar.py` continua como harness rapido, sem Docker, que congela do mesmo
jeito e confere determinismo e prefixo exato de uma vez para os tres momentos.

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

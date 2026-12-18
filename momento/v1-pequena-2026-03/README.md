# Momento v1-pequena-2026-03

A loja pequena do comeco da Liga Sudoers. E um PREFIXO do nucleo (universo v1,
semente 42): as 40 primeiras pessoas e so os pedidos delas ate 2026-03-31. Cada
linha e, byte a byte, a mesma linha do momento `v1-padrao-2026-09`.

Receita: `extensoes/pequena.py` (N=40 pessoas, corte 2026-03-31). Sem sorteio
proprio (e um recorte), entao nao muda nenhuma outra extensao nem o nucleo.

## Para quem e

Os cursos do zero (SQL do Zero, Linux do Zero): uma loja que cabe na cabeca,
com a propriedade didatica que importa - HAVER CLIENTES SEM COMPRA (para o
LEFT JOIN / NOT IN).

## Numeros congelados (medidos)

| Tabela | Linhas |
|---|---|
| categorias | 12 |
| produtos | 200 |
| pessoas | 40 |
| pessoas sem nenhum pedido | 11 |
| pedidos | 60 |
| itens_pedidos | 170 |
| reviews | 21 |
| dispositivos | 41 |
| eventos (clickstream) | 238 |
| aneis_fraude | 0 |

Datas dos pedidos: de 2026-03-05 a 2026-03-31. Tamanho em disco (CSV): ~60 KB.

## O que muda em relacao ao dado feito a mao de hoje

O `banco/liga.sql` do SQL do Zero hoje tem dado proprio, feito a mao. Trocar
por este prefixo canonico muda estes numeros (a adaptacao do texto do curso e
do lote U3, com revisao da gerencia):

| Numero | Hoje (liga.sql) | Com v1-pequena |
|---|---|---|
| clientes | 40 | 40 |
| clientes sem compra | 5 | 11 |
| produtos | 20 | 200 (catalogo canonico completo) |
| categorias | 4 | 12 |
| pedidos | 150 | 60 |
| datas | set-dez/2026 | 2026-03 |

As colunas tambem diferem: o canonico traz `valor_total`, `fraude` e a
`auditoria` em tabela separada; o schema didatico de hoje tem `status`,
`cupom` e `frete`. Reconciliar isso e do lote U3.

Linux do Zero: o `dados/vendas.csv` de hoje tem sujeira didatica de proposito
(linha vazia, linha duplicada, UFs fora de SP/MG/RJ). O universo canonico, por
construcao, nao tem esses defeitos; essa sujeira continua como extensao do
proprio curso.

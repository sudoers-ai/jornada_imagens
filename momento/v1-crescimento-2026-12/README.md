# Momento v1-crescimento-2026-12

A Liga Sudoers depois que cresceu. Parte do nucleo (universo v1, semente 42) e
ACRESCENTA pessoas novas (ids 501 em diante) e os pedidos novos (ids 5001 em
diante), sorteados dia a dia ate 2026-11-30. Nenhuma linha do nucleo e tocada:
as pessoas 1..500, os produtos, as categorias e os 5.000 primeiros pedidos saem
identicos ao `v1-padrao-2026-09` (prefixo exato, provado byte a byte).

Receita: `extensoes/crescimento.py`. Semente propria derivada de 42 e do nome.
A quantidade de cada dia vem de uma curva de crescimento deterministica; o
conteudo de cada dia e semeado por (semente, dia), no molde do `eventos.py` de
ds_escala.

## Para quem e

Os cursos de volume: ds_escala, ds_capstone (usa 45 mil pedidos), ds_cloud
(usa 20 mil) e spark. O alvo de 50 mil pedidos serve aos tres e cabe num
notebook de 8 GB.

## Numeros congelados (medidos)

| Tabela | Linhas |
|---|---|
| categorias | 12 |
| produtos | 200 |
| pessoas | 5.500 (500 do nucleo + 5.000 novas) |
| pedidos | 50.000 (5.000 do nucleo + 45.000 novos) |
| itens_pedidos | 150.104 |
| auditoria_pedidos | 50.000 |
| reviews | 15.110 |
| dispositivos | 5.506 |
| eventos (clickstream) | 3.210 (do nucleo, ver abaixo) |
| aneis_fraude | 6 (do nucleo) |

Tamanho em disco (CSV, todas as tabelas): ~17,8 MB.

## O clickstream nao e congelado aqui

A tabela `eventos` (clickstream) fica igual a do nucleo. O clickstream do
crescimento sao muitos milhoes de linhas e e regenerado pelo proprio ds_escala,
deterministicamente, por cima deste cadastro (o `eventos.py` daquele curso).
Congelar aqui so inflaria o momento sem necessidade.

## Fraude

As pessoas novas tem a mesma taxa de fraude geografica e de troca de
dispositivo do nucleo, mas NAO formam aneis novos: os aneis sao do nucleo.

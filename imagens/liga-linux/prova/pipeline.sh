#!/usr/bin/env bash
# Roda, dentro do container, os comandos que as etapas do curso usam sobre os
# dados de prova montados em /prova (so leitura). A saida e comparada com
# prova/esperado.txt. Nao grava nada.
set -euo pipefail
cd /prova
echo "== linhas"
wc -l < vendas.csv
echo "== erros"
grep ERRO acessos.log
echo "== por uf"
tail -n +2 vendas.csv | cut -d, -f2 | sort | uniq -c | sort -rn
echo "== soma"
awk -F, 'NR>1 {s+=$4} END {printf "%.2f\n", s}' vendas.csv
echo "== ordenado"
sort vendas.csv | head -1

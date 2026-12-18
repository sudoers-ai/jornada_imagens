# liga-linux

Imagem do curso **Linux do Zero** da Jornada de Dados (familia 2027.1).
E um Debian slim de verdade, leve, so para o aluno praticar no terminal: nenhuma
porta abre na maquina dele.

## O que tem

Parte de um Debian slim travado por digest e acrescenta o que o curso usa e a
imagem enxuta nao traz:

- `procps` (ps/top), `cron` (crontab), `nano` (editor), `less` (ler arquivo
  grande), `git` (a conferencia dos Primeiros Passos pode rodar aqui) e os
  certificados.
- Usuario **root** e pasta de trabalho **/trabalho**, iguais aos do curso.

Nao ha `pip` nesta imagem, por isso nao ha `requirements.txt`.

## Para quais cursos

- **Linux do Zero** (hoje usa `debian:stable-slim` + procps, cron, nano, less).
- **Primeiros Passos** pode rodar a conferencia do `git` nela.

## Base travada

`FROM debian:stable-slim@sha256:a64d9dbf633e2a2503afac76be521dc25d9b5765150b30d31a3914d4ae969cab`

`debian:stable-slim` muda sozinho com o tempo; o digest, nao. Esse digest e o
**Debian 13 (trixie) slim**, construido em 2026-11-23 (o mesmo que o curso roda
hoje, so que agora preso e reproduzivel). A unica diferenca em relacao ao curso
de hoje e a inclusao do `git`.

## Como construir

```bash
make construir     # docker build -t ghcr.io/sudoers-ai/liga-linux:2027.1 .
```

## Como testar

```bash
make testar        # sobe um container descartavel e confere:
                   #  - o Debian e o trixie (codinome travado pelo digest);
                   #  - ps, crontab, nano, less, git respondem;
                   #  - grep/wc/sort/cut/awk/sed/find dao a saida esperada
                   #    sobre os dados de prova em prova/ (so leitura).
make tamanho       # tamanho da imagem construida
```

A prova de fumaca sai com erro se qualquer versao travada ou saida nao bater.

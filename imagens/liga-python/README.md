# liga-python:2027.1

Degrau 0 da familia de imagens 2027.1 da Jornada de Dados. Quase todas as
outras imagens da familia (liga-base, liga-jupyter, liga-spark, liga-ia, ...)
fazem `FROM` desta imagem; fora dela ficam so a liga-airflow e a liga-linux.

## O que tem

- Base `python:3.11.18-slim-bookworm` (patch mais recente de Python 3.11 sobre
  Debian bookworm no momento da construcao).
- Fuso horario `America/Sao_Paulo` (via `tzdata`), idioma `C.UTF-8`.
- Variaveis padrao: `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUNBUFFERED=1`,
  `PIP_NO_CACHE_DIR=1`, `PIP_DISABLE_PIP_VERSION_CHECK=1`.
- Usuario nao-root `liga` (uid/gid 1000) com HOME em `/home/liga`.
- Pasta de trabalho `/trabalho`, de dono `liga`.
- Nenhuma biblioteca Python alem do que ja vem na imagem oficial.

## Para quais cursos

Base comum de todos os cursos da Jornada que rodam em Python, por meio das
demais imagens da familia que fazem `FROM` dela. Imagens que precisam instalar
pacotes de sistema devem voltar a `USER root` logo depois do `FROM` e retornar
a `USER liga` no fim.

## Como construir e testar

```
make construir   # docker build -t ghcr.io/sudoers-ai/liga-python:2027.1 .
make testar      # prova de fumaca (versao, fuso, usuario, /trabalho, pip --user)
make tamanho     # tamanho da imagem construida
```

A prova de fumaca (`fumaca.sh`) sobe containers descartaveis e sai com erro se
qualquer item nao bater: versao exata do Python, fuso `-0300`, idioma
`C.UTF-8`, `id` com `uid=1000(liga)`, escrita em `/trabalho`,
`pip install --user` de um pacote pequeno e `pip check`.

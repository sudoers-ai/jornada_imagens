# Imagem base da Liga Sudoers: Python 3.11 (bookworm) com as bibliotecas
# comuns dos cursos, o cliente mc do MinIO e o gerador canonico do universo.
# As demais imagens (liga-jupyter etc.) fazem FROM desta, por tag local.

# o cliente mc vem da mesma imagem travada que o curso de cloud usa hoje
FROM pgsty/minio:RELEASE.2026-08-04T00-00-00Z AS minio

FROM python:3.11.18-slim-bookworm

LABEL org.opencontainers.image.source=https://github.com/sudoers-ai/jornada_imagens

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=America/Sao_Paulo

# ferramentas de sistema: cliente Postgres, make, git, curl
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      postgresql-client make git curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# o cliente mc (binario estatico, da versao do servidor; no fork pgsty e mcli)
COPY --from=minio /usr/bin/mcli /usr/local/bin/mc

# bibliotecas Python, versoes todas travadas
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# gerador canonico (copia fiel, md5 c3dfeabc...) e o diretorio dos momentos.
# Os momentos entram depois, num passo de juncao: aqui fica so a pasta vazia.
RUN mkdir -p /opt/liga/gerador /opt/liga/momentos
COPY gerador/liga_sudoers_gen.py /opt/liga/gerador/liga_sudoers_gen.py

# usuario nao-root da Liga
RUN useradd --uid 1000 --create-home --shell /bin/bash liga \
 && mkdir -p /trabalho \
 && chown -R liga:liga /trabalho /opt/liga

USER liga
WORKDIR /trabalho
CMD ["bash"]

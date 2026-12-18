# Momento v1-padrao-2026-09 da Liga Sudoers: imagem SO de dados, imutavel.
# Nao roda nada de longa duracao. Entrega os arquivos congelados num volume
# nomeado; o Postgres do curso carrega deles na primeira subida.
# Build context = esta pasta (momento/).
FROM busybox:1.37.0
LABEL org.opencontainers.image.source=https://github.com/sudoers-ai/jornada_imagens
LABEL org.opencontainers.image.title=liga-dados
LABEL org.opencontainers.image.version=v1-padrao-2026-09
LABEL org.opencontainers.image.description="Dados congelados do universo v1 da Liga Sudoers (momento padrao, 2026-09)."
COPY v1-padrao-2026-09/ /momento/v1-padrao-2026-09/
CMD ["true"]

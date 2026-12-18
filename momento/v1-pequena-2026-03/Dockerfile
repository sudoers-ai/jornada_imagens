# Momento v1-pequena-2026-03 da Liga Sudoers: imagem SO de dados, imutavel.
# Nao roda nada de longa duracao. Entrega os arquivos congelados num volume
# nomeado; o Postgres do curso carrega deles na primeira subida.
# Build context = esta pasta (momento/v1-pequena-2026-03/).
FROM busybox:1.37.0
LABEL org.opencontainers.image.source=https://github.com/sudoers-ai/jornada_imagens
LABEL org.opencontainers.image.title=liga-dados
LABEL org.opencontainers.image.version=v1-pequena-2026-03
LABEL org.opencontainers.image.description="Dados congelados do universo v1 da Liga Sudoers (momento pequeno, 2026-03): a loja do comeco, prefixo do nucleo, para os cursos do zero."
COPY . /momento/v1-pequena-2026-03/
CMD ["true"]

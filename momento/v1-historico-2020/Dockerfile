# Momento v1-historico-2020 da Liga Sudoers: imagem SO de dados, imutavel.
# Nao roda nada de longa duracao. Entrega os arquivos congelados num volume
# nomeado; o Postgres do curso carrega deles na primeira subida.
# Build context = esta pasta (momento/v1-historico-2020/).
FROM busybox:1.37.0
LABEL org.opencontainers.image.source=https://github.com/sudoers-ai/jornada_imagens
LABEL org.opencontainers.image.title=liga-dados
LABEL org.opencontainers.image.version=v1-historico-2020
LABEL org.opencontainers.image.description="Serie historica diaria do universo v1 da Liga Sudoers (2020-2024): o passado da loja, para o curso de series temporais."
COPY . /momento/v1-historico-2020/
CMD ["true"]

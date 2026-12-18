# momento — v1-padrao-2026-09

O **primeiro momento da Liga Sudoers** como imagem *so de dados*: os dados do
universo `v1` (o gerador canonico) gerados UMA vez, congelados com nome e data
e nunca mais alterados. Cada curso fixa um momento e confere sempre os mesmos
numeros; um momento novo nunca muda o antigo; o aluno restaura o original em
segundos.

## O que tem

| Caminho | O que e |
|---|---|
| `gerador/liga_sudoers_gen.py` | copia fiel do gerador canonico (universo v1, md5 `c3dfeabc068088781c6dcab709f8831b`). Nao editar. |
| `congelar/` | script que roda o gerador e grava os arquivos de forma deterministica |
| `v1-padrao-2026-09/` | os dados congelados: um CSV por tabela, `carga_oltp.sql` e `MOMENTO.json` |
| `Dockerfile` | imagem `ghcr.io/sudoers-ai/liga-dados:v1-padrao-2026-09` (FROM busybox, so dados) |
| `exemplo/` | modelo de uso no curso: compose + Makefile + carga, com `restaurar-momento` e `conferir-momento` |
| `tests/` | prova de fumaca da imagem e a sentinela de bytes do momento |

## O momento

- Universo `v1`, semente **42**, **500** pessoas / **200** produtos / **5.000** pedidos,
  "hoje" fixo em **01/09/2026** (determinismo total: o gerador nao le o relogio).
- Versoes travadas (as mesmas dos cursos): **Faker 33.1.0**, **numpy 2.1.3**,
  **Python 3.11**. O gerador importa so o Faker; numpy entra apenas para
  registrar a mesma versao dos cursos.
- `MOMENTO.json`: nome, universo, data fixa, semente, tamanhos, versoes, md5 do
  gerador e, por arquivo, contagem e sha256.
- As 6 tabelas OLTP: `categorias`, `produtos`, `pessoas`, `pedidos`,
  `itens_pedidos`, `auditoria_pedidos`. Os CSV saem na ordem da chave e no
  MESMO formato que o PostgreSQL produz com `COPY ... WITH (FORMAT csv)`, para o
  `conferir-momento` comparar byte a byte.

## Como regenerar os dados (deterministico)

    make congelar      # roda o gerador num container python:3.11-slim descartavel

Rodar duas vezes produz exatamente os mesmos bytes.

## Como construir e testar a imagem

    make construir     # docker build -t ghcr.io/sudoers-ai/liga-dados:v1-padrao-2026-09 .
    make testar        # prova de fumaca (versoes, contagens e sha256)
    make tamanho       # tamanho da imagem
    make sentinela     # falha se mudar um byte de v1-padrao-2026-09/

Precisa de uma vaga de laboratorio e memoria livre; nunca publicar daqui.

## Como o curso usa (pasta `exemplo/`)

    cd exemplo
    make subir               # liga-dados popula o volume; o banco carrega o momento
    make conferir-momento    # exporta cada tabela e compara o sha256 com o momento
    make restaurar-momento   # volta ao original (SIM=1 pula a confirmacao)

# momento — v1-padrao-2026-09

O **primeiro momento da Liga Sudoers** como imagem *so de dados*: o universo
`v1` (o gerador canonico) gerado UMA vez, congelado com nome e data e nunca
mais alterado. Cada curso fixa um momento e confere sempre os mesmos numeros;
um momento novo nunca muda o antigo; o aluno restaura o original em segundos.

Este momento congela o **universo inteiro** do gerador (todas as entidades e
todos os campos de `gerar_universo()`): alem das 6 tabelas OLTP, traz o
rotulo de fraude e o motivo, os aneis de fraude, o catalogo de dispositivos,
os campos completos das pessoas (cpf, e-mail, UF, cidade, telefone...), os
eventos de clique e as reviews.

## O que tem

| Caminho | O que e |
|---|---|
| `gerador/liga_sudoers_gen.py` | copia fiel do gerador canonico (universo v1, md5 `c3dfeabc068088781c6dcab709f8831b`). Nao editar. |
| `congelar/` | script que roda o gerador e grava os arquivos de forma deterministica |
| `v1-padrao-2026-09/*.csv` + `carga_oltp.sql` | as 6 tabelas OLTP (schema `public`), compativeis com o `oltp.sql` do repo jornada_dados. **Nao mudam.** |
| `v1-padrao-2026-09/universo/*.csv` | o universo inteiro (schema `liga`): um CSV por entidade, todos os campos |
| `v1-padrao-2026-09/MOMENTO.json` | nome, universo, data, semente, versoes, md5 do gerador, `resumo` e, por arquivo, contagem/colunas/chave/sha256 |
| `Dockerfile` | imagem `ghcr.io/sudoers-ai/liga-dados:v1-padrao-2026-09` (FROM busybox, so dados) |
| `exemplo/` | modelo de uso no curso: compose + carga do `public` e do `liga`, com `restaurar-momento` e `conferir-momento` |
| `tests/` | prova de fumaca da imagem e a sentinela de bytes do momento |

## O momento

- Universo `v1`, semente **42**, **500** pessoas / **200** produtos / **5.000** pedidos,
  "hoje" fixo em **01/09/2026** (determinismo total: o gerador nao le o relogio).
- Versoes travadas (as mesmas dos cursos): **Faker 33.1.0**, **numpy 2.1.3**,
  **Python 3.11**.
- Resumo do universo (gravado em `MOMENTO.json` e conferido na fumaca):
  pessoas 500, produtos 200, categorias 12, dispositivos 506, pedidos 5.000,
  itens 14.976, eventos 3.210, reviews 1.497, **fraudes 235 (4,70%)**
  (dispositivo_compartilhado 112, troca_dispositivo 77, geolocalizacao 46),
  **aneis de fraude 6** (5 membros cada).

## Tabelas do momento (para os cursos)

### Schema `public` — OLTP (compativel com jornada_dados, nao muda)

Os 6 CSV da raiz, na ordem da chave e no MESMO formato que o PostgreSQL produz
com `COPY ... WITH (FORMAT csv)`:

- `categorias.csv`        — id, descricao
- `produtos.csv`          — id, id_categoria, descricao, valor_unit
- `pessoas.csv`           — id, nome, sexo, dt_nasc
- `pedidos.csv`           — id, id_pessoa, dt_venda, valor_total
- `itens_pedidos.csv`     — id_pedido, id_produto, qtde, valor_total
- `auditoria_pedidos.csv` — id_pedido, dispositivo, geohash, telefone

### Schema `liga` — universo inteiro (`universo/*.csv`)

Um CSV por entidade do gerador, todos os campos, na ordem da chave e no formato
`COPY ... WITH (FORMAT csv)`. Campos aninhados (`atributos`, `atributos_esperados`)
ficam como **JSON em coluna `text`** (casteie com `::jsonb` quando precisar);
`booleanos` saem como `t`/`f`; coordenadas como `numeric(9,6)`.

- `universo/categorias.csv`           — id, descricao, atributos_esperados *(JSON)*; chave id
- `universo/produtos.csv`             — id, id_categoria, categoria, descricao, valor_unit, atributos *(JSON)*, estoque, ativo; chave id
- `universo/pessoas.csv`              — id, nome, sexo, dt_nasc, cpf, email, telefone, uf, cidade, dispositivo_padrao, device_id, created_at; chave id
- `universo/dispositivos.csv`         — device_id, modelo, so, qtd_donos, compartilhado; chave device_id
- `universo/pedidos.csv`              — id, id_pessoa, dt_venda, valor_total, fraude, motivo_fraude, geohash, lat, lon, dispositivo, device_id, uf, telefone; chave id
- `universo/itens_pedidos.csv`        — id_pedido, id_produto, descricao, categoria, qtde, valor_unit, valor_total; chave (id_pedido, id_produto)
- `universo/eventos.csv`              — id, id_pessoa, ts, dia, id_sessao, tipo_evento, id_produto, categoria, dispositivo, device_id, geohash, duracao_ms; chave id
- `universo/reviews.csv`              — id, id_produto, id_pessoa, id_pedido, nota, titulo, comentario, compra_verificada, created_at; chave id
- `universo/aneis_fraude.csv`         — id_anel, dispositivo, device_id, telefone; chave id_anel
- `universo/aneis_fraude_membros.csv` — id_anel, id_pessoa *(tabela filha do campo `membros`)*; chave (id_anel, id_pessoa)

> `motivo_fraude` e NULL (campo vazio no CSV) quando o pedido nao e fraude.
> `pedidos.device_id` pode apontar um aparelho fora de `dispositivos` (troca de
> dispositivo cria um device_id novo) — por isso essa coluna nao tem FK.

## Como regenerar os dados (deterministico)

    make congelar      # roda o gerador num container python:3.11-slim descartavel

Rodar duas vezes produz exatamente os mesmos bytes.

## Como construir e testar a imagem

    make construir     # docker build -t ghcr.io/sudoers-ai/liga-dados:v1-padrao-2026-09 .
    make testar        # prova de fumaca (versoes, contagens, resumo e sha256)
    make tamanho       # tamanho da imagem
    make sentinela     # falha se mudar um byte de v1-padrao-2026-09/

Precisa de uma vaga de laboratorio e memoria livre; nunca publicar daqui.

## Como o curso usa (pasta `exemplo/`)

    cd exemplo
    make subir               # liga-dados popula o volume; o banco carrega public + liga
    make conferir-momento    # exporta cada tabela e compara o sha256 com o momento
    make restaurar-momento   # volta ao original (SIM=1 pula a confirmacao)

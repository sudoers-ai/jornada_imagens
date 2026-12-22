# comum/ - pecas compartilhadas da familia de imagens

Cada curso da Jornada copia estas pecas como copia fiel (a sentinela confere
o checksum). Nao edite as copias dentro do curso: mude aqui e copie de novo.

- `liga.mk` - alvos de familia e momento para o Makefile do curso
- `checar_familia.py` - sentinela que o `testar-docs` do curso chama. Aceita a imagem com
  `${FAMILIA}`/`${MOMENTO}` ou com padrao (`${FAMILIA:-<liga.versao>}`/`${MOMENTO:-<liga.versao>}`,
  para o compose subir sem `.env`); o padrao tem de ser igual ao do `liga.versao`, em qualquer linha do compose.
  Imagem de terceiro pode levar `${VAR:-padrao}` na tag (ex.: `${VERSAO:-v1}`)
- `gerar_videos.py` - monta as secoes de video do curso a partir do `videos.yml`
- `videos/` - copia fiel dos catalogos: video do canal (um `.tsv` por canal) e artigos do Medium
  (`medium_<data>.tsv`)
- `copiar_familia.sh` - leva as pecas e os Dockerfiles para um curso
- `provas-publico.yml` - modelo do `.github/workflows/provas.yml`
- `terceiros.txt` - imagens de terceiros aceitas (ate existir o lock). Entradas proprias de
  um curso ficam no `terceiros.local.txt` dele (veja abaixo)
- `teste/` - prova tudo com um curso de mentira (busybox): `bash teste/rodar.sh`

## Como um curso adota (passo a passo)

1. Rode `bash /caminho/para/comum/copiar_familia.sh .` na pasta do curso
   (ou `... . unif/base` para pegar os Dockerfiles de um ramo).
2. Crie `liga.versao` com duas linhas: `FAMILIA=2027.1` e `MOMENTO=v1-padrao-2026-09`.
3. No topo do `Makefile` do curso, acrescente `include liga.mk`.
4. No `docker-compose.yml`, troque cada `build:`/tag solta por
   `image: ghcr.io/sudoers-ai/liga-<nome>:${FAMILIA}` (e o banco de dados
   pelo `image: ...liga-dados:${MOMENTO}` entregando `/momento` num volume).
5. Faca `subir` e `instalar` dependerem de `.liga.lock liga-aviso`.
6. Acrescente `.liga.lock` ao `.gitignore` do curso.
7. Se algum servico precisa de `build:` local de proposito (exercicio),
   liste o nome do servico em `ferramentas/familia_excecoes.txt`.
8. No `testar-docs`, chame `python3 checar_familia.py` e `make conferir-videos`
   (o alvo `conferir-videos` vem do `liga.mk`; sem `videos.yml` ele e um no-op).
9. Copie `provas-publico.yml` para `.github/workflows/provas.yml` e implemente
   `testar-sem-solucao` no Makefile (etapas e chamados reprovam sem solucao + `testar-docs`).
10. Rode `make instalar && make subir` e confira com `make conferir-momento`.

O `liga.mk` grava `FAMILIA` e `MOMENTO` no `.env` do curso (alvo `liga-env`,
chamado por `instalar`, `subir` e `restaurar-momento`) de forma idempotente -
reescreve o `.env` sem a linha antiga e poe a nova no fim (arquivo
temporario + `mv`, sem `sed -i`, que no Mac pede sufixo), nao duplica e nao
mexe nas outras linhas. Assim os comandos `docker compose` crus escritos nos READMEs
(sem `make`) funcionam num shell limpo, e ao trocar de momento o `.env`
acompanha. Se o curso tiver `.env.example`, ele pode ja trazer as linhas
`FAMILIA=`/`MOMENTO=` vazias que o `liga-env` preenche; se nao tiver, o alvo
cria o `.env` e acrescenta as duas linhas.

O `conferir-momento` sai com erro (codigo 1 na receita) quando o banco e de
outro momento. Se o banco responde mas nao tem a tabela `liga.momento` (base
carregada antes da unificacao), diz "Sua base e de antes do momento: rode make
restaurar-momento"; so quando o banco nao responde diz "Nao consegui ler o
momento do banco. Ele esta no ar? (make subir)". Quem distingue os dois casos
e `LIGA_CMD_BANCO_RESPONDE` (comando que sai 0 se o banco responde; o padrao
roda `SELECT 1` no psql). Curso que troca `LIGA_CMD_MOMENTO` por outro
banco deve trocar tambem esta variavel.

## Texto padrao da secao "Instalar" do README do curso

> ## Instalar
>
> Voce vai precisar do Docker aberto. So isso.
>
> 1. `make instalar` - baixa as ferramentas prontas da Jornada (so na primeira
>    vez; depois fica guardado no seu computador).
> 2. `make subir` - liga tudo e deixa o ambiente pronto com os dados da Liga.
>
> Pronto. Comece pela primeira pasta da trilha.
>
> Dica: se um dia aparecer "ha versao nova", e porque a Jornada melhorou as
> ferramentas. Enquanto voce estiver no meio de um desafio, nada muda. Quando
> quiser atualizar, feche os desafios abertos e rode `make atualizar`.

## Videos por etapa e cortes de apoio (parametrizavel)

O mapa de videos de um curso fica num `videos.yml` na raiz do curso (so ids; os
titulos vem sempre do catalogo, verbatim - nunca se inventa id nem titulo). O
`gerar_videos.py` le o `videos.yml` + o catalogo do canal e reescreve, entre
marcadores, a secao de videos de cada etapa e de cada chamado, e as secoes
"Material de apoio" (cortes por tema) e "Para aprofundar" no README do curso.
Trocar de curso ou de canal e so trocar o `videos.yml` e o catalogo.

### O `videos.yml` (subconjunto de YAML, so a stdlib le)

O runner nao instala PyYAML, entao o `gerar_videos.py` le um subconjunto simples:
mapeamentos aninhados e listas de escalares, indentacao de 2 espacos, comentarios
em linhas que comecam por `#`. Nada de fluxo (`[..]`, `{..}`), ancoras nem tipos.

```yaml
canal: "@TalkSudoers"            # so referencia (nao entra no link)
catalogo: ferramentas/familia/videos/canal_2026-12-18.tsv  # o .tsv deste canal
curso_readme: README.md
etapas_glob: trilha/*/README.md  # ordenado por nome (ou uma lista, veja abaixo)
chamados_path: cenarios/{c}/chamado.md   # {c} = a chave do chamado
etapas:                          # etapa sem video so nao aparece aqui
  05_proveniencia:               # chave: nome da pasta (recomendado) ou N
    - kWVAAT_fgEs
chamados:
  j1:
    - Hg0D4-jEIWA
apoio_titulo: "## 🎬 Cortes de apoio"                    # opcional; padrao "## 📚 Material de apoio"
apoio_intro: "Cortes rapidos do dia a dia da coleta."   # opcional; sem ele, generico
apoio:                           # cortes (origem shorts) agrupados por tema
  O que faz um engenheiro de dados:
    - YoMq30qhiK8
aprofundar_titulo: "## Aulas para ir além"              # opcional; padrao "## Para aprofundar"
aprofundar_intro: "Aulas de ingestao na industria."     # opcional; sem ele, generico
aprofundar:                      # aulas mais longas, por tema
  Ingestao na industria:
    - 3pznlvdPDis
```

As chaves `etapas_glob`, `chamados_path` e `curso_readme` deixam o mesmo gerador
servir a cursos com estrutura diferente - basta apontar para onde ficam as etapas
e os chamados daquele curso.

A chave de cada etapa pode ser **o nome da pasta** (ex.: `05_proveniencia`) ou o
numero `N` (o N-esimo README do `etapas_glob`, ordenado). Prefira o nome da pasta:
assim, inserir uma etapa no meio da trilha nao faz os videos das etapas seguintes
escorregarem. O numero continua funcionando para compatibilidade.

### Etapas em pastas diferentes: `etapas_glob` como lista

Quando as etapas de um curso nao ficam todas sob a mesma pasta, `etapas_glob`
aceita uma lista de padroes (um por linha, com `- `, indentada sob a chave):

```yaml
etapas_glob:
  - modelagem/*/README.md
  - data_simulator/README.md
  - etl/README.md
etapas:
  01_modelo_conceitual:
    - kWVAAT_fgEs
  etl:
    - Hg0D4-jEIWA
```

Cada padrao e ordenado por nome e os padroes seguem a ordem da lista; um arquivo
que casa com dois padroes conta uma vez. Com **mais de um padrao so vale o nome da
pasta** (a posicao `N` seria ambigua e o gerador reprova); com um padrao so,
lista ou texto, o numero continua valendo. Dois READMEs de etapa em pastas com o
mesmo nome tambem reprovam (a chave ficaria ambigua). Os `videos.yml` que ja
tinham um unico `etapas_glob` em texto continuam funcionando sem mudar nada.

### Titulos das secoes do README do curso

Os titulos padrao sao `## 📚 Material de apoio` e `## Para aprofundar`. Se o
curso ja tem uma secao com o mesmo titulo (por exemplo, a lista de documentos
chamada "Material de apoio"), troque o titulo gerado com os campos opcionais
`apoio_titulo` e `aprofundar_titulo` (a linha inteira, com os `#`):

```yaml
apoio_titulo: "## 🎬 Cortes de apoio"
aprofundar_titulo: "## Aulas para ir além"
```

Sem os campos, o texto gerado e o de sempre.

As introducoes das secoes do README do curso sao genericas por padrao - apoio:
"Cortes rápidos que ajudam no dia a dia." e aprofundar: "Aulas mais longas, para
quem quer ir além da trilha." Os campos opcionais `apoio_intro` e `aprofundar_intro`
no `videos.yml` trocam cada texto (ex.: um curso de coleta pode usar "Cortes
rápidos que ajudam no dia a dia da coleta.").

### Dica de apoio (gratis) em cada chamado

A secao gerada em cada chamado e `## 💡 Dica de apoio (grátis)`: traz o corte do
chamado e, quando houver, um artigo do Medium. Ela explica o conceito, nunca a
resposta, e e separada das tres dicas de codigo do chamado (no app a 2a e a 3a
custam tokens; a de apoio nunca custa). O gerador nao mexe nas dicas de codigo.
Um chamado que so tem artigo tambem recebe a dica de apoio.

### Artigos do Medium

O catalogo do Medium e um `.tsv` com cabecalho; as colunas sao lidas pelo **nome**
(`data`, `uso`, `titulo`, `url`), em qualquer ordem, e linhas vazias e sem data sao
aceitas. A copia atual (`medium_2026-12-18.tsv`) e o export completo: 48 artigos,
com `uso` = `curso` (27), `liga` (4), `fora` (11) ou `ingles-duplicado` (6). **So
artigo com `uso=curso` entra em curso**: um id com outro uso reprova na conferencia
e na geracao, com a mensagem "artigo <id> tem uso '<uso>' no catalogo do Medium (so
uso=curso entra em curso)". Um catalogo sem a coluna `uso` (formato antigo: `data`,
`titulo`, `url`) continua valendo e aceita todo artigo dele. O **id** de um artigo e o codigo hexadecimal no fim
da URL (ex.: `7c64a1560619`); titulo e URL saem sempre verbatim do catalogo. No
`videos.yml`, aponte o catalogo e ponha os ids em chaves proprias (mesma forma das
chaves de video, so ids):

```yaml
catalogo_medium: ferramentas/familia/videos/medium_2026-12-18.tsv
artigos_etapas:        # chave: nome da pasta da etapa (ou N), como em etapas
  05_proveniencia:
    - 7c64a1560619
artigos_chamados:      # chave: a do chamado, como em chamados
  j1:
    - 7c64a1560619
artigos_aprofundar:    # tema de aprofundar (junta ao tema que ja existe, ou cria um)
  Ingestão na indústria:
    - 7c64a1560619
```

O link do artigo e a URL do catalogo, marcada "— artigo". O artigo vem depois dos
videos da mesma secao. Uma etapa com artigo passa a se chamar "Vídeos e artigos
desta etapa" (so artigo: "Artigos desta etapa"); a introducao de aprofundar com
artigo passa a "Aulas e artigos mais longos, ...". Um id de artigo fora do
catalogo do Medium, com uso diferente de curso (quando ha a coluna) ou um id de
video posto como artigo reprova na conferencia, e
artigos sem `catalogo_medium` tambem. Nao ha teste de link para o Medium (ele
devolve 403 a clientes automaticos); a prova e o id estar no catalogo.

### Desafio Bilingue

**O convite esta desligado** (`BILINGUE_ABERTA = False` no `gerar_videos.py`): a
insignia Bilingue aparece como "Em breve" no app e no site, entao nenhum curso
convida para ela. Com a chave desligada o gerador nao escreve o convite nem os links
do desafio (e remove os que ja estavam); os ids do `videos.yml` ficam e continuam
sendo conferidos. No dia em que a insignia abrir: ligue o `BILINGUE_ABERTA` do app,
mude a chave para `True` aqui (e o teste `test_vem_desligada`), copie a familia
para os cursos e rode o gerador. O que segue vale com a chave ligada.

A chave `desafio_bilingue` do `videos.yml` lista ids de artigo **em ingles**. O
gerador poe, no fim da secao "Para aprofundar" do README do curso (criada se o
curso nao tiver aprofundar), o convite do desafio e o link de cada artigo
(titulo e URL verbatim do catalogo do Medium):

```yaml
catalogo_medium: ferramentas/familia/videos/medium_2026-12-18.tsv
desafio_bilingue:
  - 66fec7ee8b6f
```

O texto e sempre este (uma vez, mesmo com varios artigos), e nao promete tokens:
e so a insignia.

> 🇬🇧 Desafio Bilíngue: leia este artigo em inglês e converse sobre ele com o Cogno, em inglês, para ganhar a insígnia Bilíngue.

So entram artigos com `uso=ingles-duplicado` e o artigo "Why a Data Mart?"
(`9fc79c5e6d60`, `uso=curso`, escrito em ingles). Qualquer outro id (de curso, liga,
fora, ou fora do catalogo) reprova na geracao e na conferencia, dizendo o id e o uso.
Um artigo que ja esta em `artigos_aprofundar` e passa para o desafio sai de la (o
gerador nao tira da lista sozinho). Rodar de novo nao muda nada.

### O catalogo

A fonte dos titulos e das origens e um `.tsv` de tres colunas (id, titulo,
origem: `videos`, `shorts` ou `playlist:<nome>`). A familia guarda uma copia
fiel em `comum/videos/`; o `copiar_familia.sh` a leva para
`ferramentas/familia/videos/` no curso (com checksum), para a prova do GitHub
nao depender de nenhuma maquina. Outro canal = outro `.tsv` + outro `videos.yml`.

### terceiros.txt e as entradas proprias do curso

O `copiar_familia.sh` sobrescreve o `terceiros.txt` do curso com o comum. As
imagens de terceiros que so aquele curso usa vao em `terceiros.local.txt` (na raiz
do curso, mesmo formato: um repo por linha, sem tag). O `checar_familia.py` le os
dois e o `copiar_familia.sh` nunca sobrescreve o `.local`. Se o `terceiros.txt` do
curso ainda tinha uma entrada propria (linha que nao esta no comum), a copia a leva
para o `terceiros.local.txt` antes de sobrescrever (sem duplicar). Curso sem
entradas proprias: nada muda e o `.local` nao e criado.

### Como usar

```bash
python3 gerar_videos.py            # reescreve as secoes do curso (na pasta atual)
python3 gerar_videos.py --conferir # so confere (nao grava); 1 se algo mudou
make conferir-videos               # o mesmo, via liga.mk (o testar-docs chama)
```

Link por origem: aula `https://www.youtube.com/watch?v=<id>`, corte
`https://www.youtube.com/shorts/<id>`. Um corte dentro de etapa ou chamado sai
marcado como "corte rapido". Rodar de novo com os mesmos dados nao muda nada
(idempotente).

**Regiao orfa.** Quando uma etapa, um chamado ou uma secao do README do curso
(`apoio`, `aprofundar`) deixa de ter itens no `videos.yml` (a chave sumiu ou a lista
ficou vazia), a regiao que o gerador escreveu antes nao pode ficar la, velha, para o
aluno ler. O gerador percorre todos os arquivos de etapa (`etapas_glob`) e todos os
chamados que existem no curso (`chamados_path`, com `{c}` varrendo as pastas) e
**remove** a regiao entre `<!-- videos:inicio -->` e `<!-- videos:fim -->`
(marcadores inclusive, sem linhas em branco sobrando; nada fora dos marcadores muda).
Com `--conferir`, a regiao orfa reprova com a mensagem "regiao de video orfa em
<arquivo>: o videos.yml nao tem mais itens para ela"; rode `python3 gerar_videos.py`
para limpar. Rodar de novo nao muda nada.

Onde nao houver os marcadores `<!-- videos:inicio -->` /
`<!-- videos:fim -->` (rotulos `apoio` e `aprofundar` no README do curso), a
secao e criada no fim do arquivo.

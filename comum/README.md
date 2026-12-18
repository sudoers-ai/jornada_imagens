# comum/ - pecas compartilhadas da familia de imagens

Cada curso da Jornada copia estas pecas como copia fiel (a sentinela confere
o checksum). Nao edite as copias dentro do curso: mude aqui e copie de novo.

- `liga.mk` - alvos de familia e momento para o Makefile do curso
- `checar_familia.py` - sentinela que o `testar-docs` do curso chama
- `copiar_familia.sh` - leva as pecas e os Dockerfiles para um curso
- `provas-publico.yml` - modelo do `.github/workflows/provas.yml`
- `terceiros.txt` - imagens de terceiros aceitas (ate existir o lock)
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
8. No `testar-docs`, chame `python3 checar_familia.py`.
9. Copie `provas-publico.yml` para `.github/workflows/provas.yml` e implemente
   `testar-sem-solucao` no Makefile (etapas e chamados reprovam sem solucao + `testar-docs`).
10. Rode `make instalar && make subir` e confira com `make conferir-momento`.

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

# Imagem do momento v1-historico-2020 (so dados).
IMAGEM ?= ghcr.io/sudoers-ai/liga-dados
TAG    ?= v1-historico-2020
NOME   := v1-historico-2020
REF    := $(IMAGEM):$(TAG)

.PHONY: congelar construir testar tamanho sentinela

# Regenera os arquivos congelados (container descartavel; deterministico).
congelar:
	../extensoes/congelar_ext.sh $(NOME)

# Constroi a imagem so de dados.
construir:
	docker build -t $(REF) .

# Prova de fumaca: recomputa o sha256 dentro do container e confere o MOMENTO.json.
testar:
	@../extensoes/fumaca_ext.sh $(NOME) $(REF)

# Tamanho da imagem.
tamanho:
	@docker image ls $(IMAGEM):$(TAG) --format '{{.Repository}}:{{.Tag}}  {{.Size}}'

# Falha se mudar um byte de v1-historico-2020/.
sentinela:
	@./tests/sentinela.sh

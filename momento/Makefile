# Imagem do momento v1-padrao-2026-09 (so dados).
IMAGEM ?= ghcr.io/sudoers-ai/liga-dados
TAG    ?= v1-padrao-2026-09
REF    := $(IMAGEM):$(TAG)

.PHONY: congelar construir testar tamanho sentinela

# Regenera os arquivos congelados (container descartavel; deterministico).
congelar:
	./congelar/congelar.sh

# Constroi a imagem so de dados.
construir:
	docker build -t $(REF) .

# Prova de fumaca: sobe um container descartavel, confere versoes travadas,
# contagens e o sha256 de cada arquivo contra o MOMENTO.json.
testar:
	@./tests/fumaca.sh $(REF)

# Tamanho da imagem.
tamanho:
	@docker image ls $(IMAGEM):$(TAG) --format '{{.Repository}}:{{.Tag}}  {{.Size}}'

# Falha se mudar um byte de v1-padrao-2026-09/.
sentinela:
	@./tests/sentinela.sh

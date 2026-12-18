# ==========================================================================
# liga-linux - atalhos de manutencao da imagem
#   make construir   constroi a imagem com a tag exata da familia
#   make testar      prova de fumaca (sobe um container descartavel e confere)
#   make tamanho     mostra o tamanho da imagem construida
# ==========================================================================
.DEFAULT_GOAL := ajuda
SHELL := /bin/bash

IMAGEM := ghcr.io/sudoers-ai/liga-linux
TAG    := 2027.1
REF    := $(IMAGEM):$(TAG)

.PHONY: ajuda construir testar tamanho

ajuda:
	@echo "make construir | make testar | make tamanho   (imagem $(REF))"

construir: ## constroi a imagem
	docker build -t $(REF) .

testar: ## prova de fumaca: versoes travadas e comandos das etapas
	@bash prova/testar.sh $(REF)

tamanho: ## tamanho da imagem
	@docker image ls $(REF) --format 'tamanho: {{.Size}}'

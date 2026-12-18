# liga-jupyter:2027.1 — imagem de caderno da familia 2027.1.
# Variaveis de vaga/projeto para a maquina compartilhada:
#   PREFIXO=unif-jupyter  (prefixo dos containers; so pare/remova os seus)
IMAGEM ?= ghcr.io/sudoers-ai/liga-jupyter
TAG    ?= 2027.1
BASE   ?= ghcr.io/sudoers-ai/liga-base:$(TAG)
PREFIXO ?= unif-jupyter

export IMAGEM TAG BASE PREFIXO

.PHONY: construir testar tamanho

construir:
	docker build --build-arg FAMILIA=$(TAG) -t $(IMAGEM):$(TAG) .

testar:
	bash ./testar.sh

tamanho:
	@base=$$(docker image inspect -f '{{.Size}}' $(BASE)); \
	jup=$$(docker image inspect -f '{{.Size}}' $(IMAGEM):$(TAG)); \
	delta=$$((jup - base)); \
	printf 'base    %s = %s GB\n' "$(BASE)" "$$(awk "BEGIN{printf \"%.2f\", $$base/1073741824}")"; \
	printf 'jupyter %s = %s GB\n' "$(IMAGEM):$(TAG)" "$$(awk "BEGIN{printf \"%.2f\", $$jup/1073741824}")"; \
	printf 'delta sobre a base = %s GB (alvo +0,55 GB)\n' "$$(awk "BEGIN{printf \"%.2f\", $$delta/1073741824}")"

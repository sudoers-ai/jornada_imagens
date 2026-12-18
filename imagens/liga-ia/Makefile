IMAGEM := ghcr.io/sudoers-ai/liga-ia
TAG    := 2027.1
REF    := $(IMAGEM):$(TAG)

.PHONY: construir testar tamanho

construir:
	docker build --build-arg FAMILIA=$(TAG) -t $(REF) .

testar:
	sh fumaca.sh $(REF)

tamanho:
	@docker image ls $(REF) --format '{{.Repository}}:{{.Tag}}  {{.Size}}'

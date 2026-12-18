IMAGEM := ghcr.io/sudoers-ai/liga-python
TAG    := 2027.1
REF    := $(IMAGEM):$(TAG)

.PHONY: construir testar tamanho

construir:
	docker build -t $(REF) .

testar:
	sh fumaca.sh $(REF)

tamanho:
	@docker image ls $(REF) --format '{{.Repository}}:{{.Tag}}  {{.Size}}'

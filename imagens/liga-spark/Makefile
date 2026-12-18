IMAGEM        := ghcr.io/sudoers-ai/liga-spark
TAG           := 2027.1
REF           := $(IMAGEM):$(TAG)
# Versao do Spark: decisao do dono ainda aberta. Passe SPARK_VERSION=... .
SPARK_VERSION ?=

.PHONY: construir testar tamanho

construir:
	@test -n "$(SPARK_VERSION)" || { echo "defina SPARK_VERSION=<versao> (decisao do dono ainda aberta)"; exit 1; }
	docker build --build-arg FAMILIA=$(TAG) --build-arg SPARK_VERSION=$(SPARK_VERSION) -t $(REF) .

testar:
	sh fumaca.sh $(REF)

tamanho:
	@docker image ls $(REF) --format '{{.Repository}}:{{.Tag}}  {{.Size}}'

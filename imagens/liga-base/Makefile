IMG := ghcr.io/sudoers-ai/liga-base:2026.12

.PHONY: construir testar tamanho

construir:
	docker build -t $(IMG) .

testar:
	@echo ">> prova de fumaca (versoes, importacoes, ferramentas, mc, md5 do gerador)"
	docker run --rm --name unif-base-fumaca \
	  -v "$(CURDIR)/fumaca.py:/fumaca.py:ro" $(IMG) python /fumaca.py
	@echo ">> gerador canonico --resumo"
	docker run --rm --name unif-base-resumo \
	  $(IMG) python /opt/liga/gerador/liga_sudoers_gen.py --resumo

tamanho:
	@docker image ls $(IMG) --format '{{.Repository}}:{{.Tag}}  {{.Size}}'

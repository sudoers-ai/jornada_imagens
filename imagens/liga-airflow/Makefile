# liga-airflow: construir, testar (prova de fumaca) e tamanho.
IMAGEM := ghcr.io/sudoers-ai/liga-airflow
TAG    := 2027.1
REF    := $(IMAGEM):$(TAG)

.PHONY: construir testar tamanho

construir:
	docker build -t $(REF) .

# Prova de fumaca: sobe containers descartaveis, confere as versoes travadas
# e roda o Airflow de ponta a ponta num SQLite descartavel dentro do container.
# Sai com erro se algo nao bate.
testar:
	@echo "==> airflow version (espera 2.9.3)"
	docker run --rm $(REF) airflow version | grep -qx 2.9.3
	@echo "==> dbt --version (espera dbt-postgres 1.8.2)"
	docker run --rm --entrypoint /opt/dbt-venv/bin/dbt $(REF) --version 2>&1 | grep -q "postgres: 1.8.2"
	@echo "==> pip check no venv do dbt"
	docker run --rm --entrypoint /opt/dbt-venv/bin/pip $(REF) check
	@echo "==> airflow db migrate (SQLite descartavel) + dags list (DAG de exemplo)"
	docker run --rm \
	  -e AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:////tmp/airflow-fumaca.db \
	  -e AIRFLOW__CORE__EXECUTOR=SequentialExecutor \
	  -e AIRFLOW__CORE__LOAD_EXAMPLES=False \
	  -v $(CURDIR)/teste:/opt/airflow/dags:ro \
	  $(REF) bash -lc 'airflow db migrate && airflow dags list' | grep -q exemplo_liga
	@echo "==> OK: prova de fumaca passou"

tamanho:
	@docker image ls $(REF) --format '{{.Repository}}:{{.Tag}}  {{.Size}}'

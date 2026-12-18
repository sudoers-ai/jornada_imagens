"""DAG minimo de exemplo, so para a prova de fumaca do `airflow dags list`.
Nao faz parte da imagem: e montado em /opt/airflow/dags no teste."""
from datetime import datetime

from airflow import DAG
from airflow.operators.empty import EmptyOperator

with DAG(
    dag_id="exemplo_liga",
    start_date=datetime(2026, 9, 1),
    schedule=None,
    catchup=False,
    tags=["liga"],
) as dag:
    inicio = EmptyOperator(task_id="inicio")
    fim = EmptyOperator(task_id="fim")
    inicio >> fim

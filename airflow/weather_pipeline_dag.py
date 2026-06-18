from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "etl_owner",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
}

with DAG(
    dag_id="weather_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    default_args=default_args,
) as dag:

    extract_weather = BashOperator(
        task_id="extract_weather",
        bash_command="python /opt/airflow/dags/etl/extract_weather.py",
        retries=2,
    )

    load_to_postgres = BashOperator(
        task_id="load_to_postgres",
        bash_command="python /opt/airflow/dags/etl/load_to_postgres.py",
        retries=2,
    )

    transform_analytics = BashOperator(
        task_id="transform_analytics",
        bash_command="python /opt/airflow/dags/etl/transform_analytics.py",
        retries=1,
    )

    produce_kafka = BashOperator(
        task_id="produce_kafka",
        bash_command="python /opt/airflow/dags/kafka/producer.py",
        retries=2,
    )

    extract_weather >> load_to_postgres >> transform_analytics >> produce_kafka
    
# Setup and Run Instructions

This document explains how to run the project locally using Docker Compose and the included scripts.

Prerequisites

- Docker Desktop (with Docker Compose)
- Python 3.9+ and pip (for running Streamlit or local scripts)
- Ports used by project:
  - PostgreSQL: 5434 (container `weather_postgres`)
  - Kafka: 9092
  - Zookeeper: 2181
  - Airflow webserver: 8080 (if using the included image)
  - Streamlit: 8501

Quick start (Docker Compose)

1. Start services:

```powershell
docker-compose up -d
```

2. Initialize database schema (run once after DB is up):

```powershell
docker exec -it weather_postgres psql -U weather_user -d weather_db -f /workspace/sql/staging.sql
docker exec -it weather_postgres psql -U weather_user -d weather_db -f /workspace/sql/analytics.sql
```

If `docker exec` paths differ, execute the SQL files from your host using `psql` with the mapped port `5434`.

Run the streaming components

- Start the Kafka consumer (writes to `staging_weather` table):

```powershell
python kafka/consumer.py
```

- Start the Kafka producer (simulates or replays data):

```powershell
python kafka/producer.py
```

- Start PySpark streaming job (optional):

```powershell
python kafka/spark_streaming.py
```

Flink (recommended alternative to Spark)

Prerequisites:

- Apache Flink installed (download prebuilt binary from https://flink.apache.org/downloads.html)
- Java (JDK 11+) and `FLINK_HOME`/`JAVA_HOME` environment variables set
- Place required connector jars in `FLINK_HOME/lib`: the PostgreSQL JDBC driver and the Flink Kafka connector matching your Flink version

Run the PyFlink job:

```powershell
flink run -py kafka/flink_streaming.py
```

If you prefer to run in a separate Python environment, ensure `pyflink` is installed:

```powershell
pip install apache-flink
```

Notes:

- The Flink job reads `weather_topic`, computes 1-minute aggregates per city and writes to `weather_analytics` via JDBC.
- Add the PostgreSQL JDBC driver JAR to `FLINK_HOME/lib` so the connector can write to Postgres.
- If you need I can add a `run_flink.bat` helper to automate `FLINK_HOME` and the command.
Docker-based Flink (no local install)

I added a Docker Compose Flink setup and helper scripts to run Flink inside Docker. Steps:

1. Download required JARs (Kafka connector + PostgreSQL JDBC):

```powershell
.
./scripts/download_flink_jars.ps1
```

2. Start services (this will start Postgres, Kafka, Zookeeper and Flink):

```powershell
docker-compose up -d
```

3. Submit the Flink job (helper submits `kafka/flink_streaming.py`):

```powershell
./scripts/run_flink_docker.ps1
```

Flink UI will be available at `http://localhost:8081`.

Run Airflow DAG (if using local Airflow container)

- Access Airflow UI on `http://localhost:8080` and unpause `weather_pipeline` DAG.

Run Streamlit dashboard (locally)

```powershell
streamlit run dashboard/app.py
```

Notes

- Database connection values are in code (e.g. `dashboard/app.py`, `kafka/consumer.py`). Adjust `DB_HOST`/`DB_PORT` if your Postgres runs on a different host/port.
- The consumer uses an upsert into `staging_weather` to keep the pipeline idempotent.
- If you need to reset staging data, truncate the `staging_weather` table:

```powershell
docker exec -it weather_postgres psql -U weather_user -d weather_db -c "TRUNCATE TABLE staging_weather;"
```

Troubleshooting

- If Streamlit shows connection errors, verify Postgres is reachable at `localhost:5434` and credentials match.
- If Kafka producer/consumer fail, verify Kafka container is up and `bootstrap_servers` is `localhost:9092`.

Contact

If you want, I can add a `docker-compose.override.yml` or scripts to automate DB initialization and Streamlit startup.

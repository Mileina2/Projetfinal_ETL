## Diagramme d'architecture

Ce fichier contient une représentation visuelle (Mermaid) de l'architecture du pipeline de données.

```mermaid
flowchart LR
  A[Open-Meteo API / Source de données] --> B(ETL Batch - `etl/extract_weather.py`)
  B --> C[staging_weather (Postgres)]
  C --> D[Transformations SQL / ELT]
  D --> E[weather_analytics (Postgres)]

  subgraph Streaming
    F[Producer (kafka/producer.py)] -->|push| G[Kafka Topic: weather_topic]
    G --> H[Flink (PyFlink) - `kafka/flink_streaming.py`]
    H -->|write| E
  end

  I[Airflow DAG - `airflow/weather_pipeline_dag.py`] --- B
  I --- F
  I --- D

  J[Dashboard Streamlit - `dashboard/app.py`] -->|read| E

  style C fill:#f9f,stroke:#333,stroke-width:1px
  style H fill:#ff9,stroke:#333,stroke-width:1px
  style I fill:#9ff,stroke:#333,stroke-width:1px

```

Notes:
- Le composant Flink nécessite les JARs de connecteurs (dossier `flink-jars/`) dans le classpath.
- Postgres contient une couche `staging` puis une couche `analytics` utilisée par le dashboard.
- Airflow orchestre les tâches batch et déclenche/coordonne le flux streaming si nécessaire.
# Diagramme d'architecture

```mermaid
flowchart LR
    A[Open-Meteo API] --> B[Extraction (etl/extract_weather.py)]
    B --> C[weather_data.csv]
    C --> D[Load (etl/load_to_postgres.py)]
    D --> E[Postgres staging: staging_weather]
    E --> F[Transform (etl/transform_analytics.py) / SQL]
    F --> G[Postgres analytics: weather_analytics]
    G --> H[Dashboard: Streamlit app (dashboard/app.py)]
    C --> I[Kafka Producer (kafka/producer.py)]
    I --> J[Kafka Topic: weather_topic]
    J --> K[Kafka Consumer (kafka/consumer.py)]
    K --> E
    subgraph Orchestration
      L[Airflow DAG: weather_pipeline] 
      L --> B
      L --> D
      L --> F
      L --> I
    end
```

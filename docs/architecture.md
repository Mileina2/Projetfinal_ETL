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

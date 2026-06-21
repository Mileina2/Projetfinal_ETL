"""PyFlink streaming job: read JSON from Kafka, aggregate and write to Postgres.

This script creates a Kafka source table, performs 1-minute tumbling aggregations
and writes results to a JDBC sink (`weather_analytics`). The job is intended to be
submitted to the Flink JobManager (container) with the connectors present on the
Flink classpath.
"""

from pyflink.table import EnvironmentSettings, TableEnvironment


def main():
    # Create TableEnvironment in streaming mode
    env_settings = EnvironmentSettings.in_streaming_mode()
    t_env = TableEnvironment.create(env_settings)

    # Source: Kafka topic with JSON messages. `time` is provided as ISO-8601 string
    # and converted to TIMESTAMP via computed column `ts`. A small watermark is set.
    t_env.execute_sql(
        """
        CREATE OR REPLACE TABLE kafka_source (
            city STRING,
            `time` STRING,
            ts AS TO_TIMESTAMP(`time`),
            temperature DOUBLE,
            humidity INT,
            wind_speed DOUBLE,
            WATERMARK FOR ts AS ts - INTERVAL '5' SECOND
        ) WITH (
            'connector' = 'kafka',
            'topic' = 'weather_topic',
            'properties.bootstrap.servers' = 'weather_kafka:9092',
            'properties.group.id' = 'flink_group',
            'format' = 'json',
            'json.timestamp-format.standard' = 'ISO-8601',
            'scan.startup.mode' = 'earliest-offset'
        )
        """
    )

    # Sink: Postgres via JDBC. Primary key is logical; Flink will upsert accordingly.
    t_env.execute_sql(
        """
        CREATE OR REPLACE TABLE jdbc_sink (
            city STRING,
            avg_temperature DOUBLE,
            avg_humidity DOUBLE,
            avg_wind_speed DOUBLE,
            calculation_date DATE,
            PRIMARY KEY (city, calculation_date) NOT ENFORCED
        ) WITH (
            'connector' = 'jdbc',
            'url' = 'jdbc:postgresql://weather_postgres:5432/weather_db',
            'table-name' = 'weather_analytics',
            'driver' = 'org.postgresql.Driver',
            'username' = 'weather_user',
            'password' = 'weather_password'
        )
        """
    )

    # Insert aggregated results (1-minute tumbling windows)
    # Calculation_date is the window start cast to DATE for daily aggregation keys.
    t_env.execute_sql(
        """
        INSERT INTO jdbc_sink
        SELECT
            city,
            AVG(temperature) AS avg_temperature,
            AVG(humidity) AS avg_humidity,
            AVG(wind_speed) AS avg_wind_speed,
            CAST(TUMBLE_START(ts, INTERVAL '1' MINUTE) AS DATE) AS calculation_date
        FROM kafka_source
        GROUP BY TUMBLE(ts, INTERVAL '1' MINUTE), city
        """
    )


if __name__ == '__main__':
    main()

from pyflink.table import EnvironmentSettings, TableEnvironment


def main():
    env_settings = EnvironmentSettings.in_streaming_mode()
    t_env = TableEnvironment.create(env_settings)

    # Source: Kafka topic with JSON messages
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
            'properties.bootstrap.servers' = 'kafka:9092',
            'properties.group.id' = 'flink_group',
            'format' = 'json',
            'json.timestamp-format.standard' = 'ISO-8601',
            'scan.startup.mode' = 'earliest-offset'
        )
        """
    )

    # Sink: Postgres via JDBC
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

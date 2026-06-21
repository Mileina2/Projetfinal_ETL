schema = StructType([
"""Spark Structured Streaming job (alternative to Flink).

This module demonstrates how to consume Kafka, compute 1-minute aggregates and
upsert results into Postgres using a foreachBatch writer.
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, window
from pyspark.sql.types import StructType, StructField, StringType, TimestampType, DoubleType, IntegerType
import pandas as pd
from sqlalchemy import create_engine, text


# Postgres connection (used inside foreachBatch via SQLAlchemy)
DB_USER = "weather_user"
DB_PASSWORD = "weather_password"
DB_HOST = "localhost"
DB_PORT = "5434"
DB_NAME = "weather_db"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


schema = StructType([
    StructField("city", StringType()),
    StructField("time", TimestampType()),
    StructField("temperature", DoubleType()),
    StructField("humidity", IntegerType()),
    StructField("wind_speed", DoubleType()),
])


def upsert_batch(df, epoch_id):
    """Convert micro-batch to pandas and upsert rows into Postgres.

    Args:
        df: Spark DataFrame for the batch.
        epoch_id: Spark epoch id (unused here but required by API).
    """
    # If there are no rows, skip the upsert
    if df.count() == 0:
        return

    pdf = df.toPandas()
    # derive a calculation date from window column (window start)
    pdf["calculation_date"] = pd.to_datetime(pdf["window"]).dt.date

    upsert_sql = text(
        """
        INSERT INTO weather_analytics (city, avg_temperature, avg_humidity, avg_wind_speed, calculation_date)
        VALUES (:city, :avg_temperature, :avg_humidity, :avg_wind_speed, :calculation_date)
        ON CONFLICT (city, calculation_date) DO UPDATE
        SET avg_temperature = EXCLUDED.avg_temperature,
            avg_humidity = EXCLUDED.avg_humidity,
            avg_wind_speed = EXCLUDED.avg_wind_speed;
        """
    )

    with engine.begin() as conn:
        for _, row in pdf.iterrows():
            params = {
                "city": row["city"],
                "avg_temperature": float(row["avg_temperature"]),
                "avg_humidity": float(row["avg_humidity"]),
                "avg_wind_speed": float(row["avg_wind_speed"]),
                "calculation_date": row["calculation_date"],
            }
            conn.execute(upsert_sql, params)


def main():
    spark = SparkSession.builder \
        .appName("weather_spark_stream") \
        .config("spark.sql.shuffle.partitions", "1") \
        .getOrCreate()

    # Read from Kafka
    df = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", "localhost:9092")
        .option("subscribe", "weather_topic")
        .option("startingOffsets", "earliest")
        .load()
    )

    json_df = df.select(from_json(col("value").cast("string"), schema).alias("data"))
    exploded = json_df.select("data.*")

    # Aggregate: mean over 1 minute tumbling windows
    agg = (
        exploded.withWatermark("time", "2 minutes")
        .groupBy(window(col("time"), "1 minute"), col("city"))
        .agg(
            {"temperature": "avg", "humidity": "avg", "wind_speed": "avg"}
        )
    )

    # Normalize column names
    result = agg.select(
        col("city"),
        col("window"),
        col("avg(temperature)").alias("avg_temperature"),
        col("avg(humidity)").alias("avg_humidity"),
        col("avg(wind_speed)").alias("avg_wind_speed"),
    )

    query = (
        result.writeStream
        .outputMode("update")
        .foreachBatch(lambda df, epoch_id: upsert_batch(df, epoch_id))
        .start()
    )

    query.awaitTermination()


if __name__ == "__main__":
    main()

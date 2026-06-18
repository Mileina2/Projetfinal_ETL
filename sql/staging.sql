CREATE TABLE IF NOT EXISTS staging_weather (
    city VARCHAR(100) NOT NULL,
    observation_time TIMESTAMP NOT NULL,
    temperature FLOAT,
    humidity INTEGER,
    wind_speed FLOAT,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (city, observation_time)
);
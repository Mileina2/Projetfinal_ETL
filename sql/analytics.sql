CREATE TABLE IF NOT EXISTS weather_analytics (
    city VARCHAR(100) NOT NULL,
    avg_temperature FLOAT,
    avg_humidity FLOAT,
    avg_wind_speed FLOAT,
    calculation_date DATE NOT NULL DEFAULT CURRENT_DATE,
    PRIMARY KEY (city, calculation_date)
);
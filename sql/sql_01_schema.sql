CREATE TABLE IF NOT EXISTS listings_raw (
    id SERIAL PRIMARY KEY,
    price NUMERIC,
    apartment_type TEXT,
    metro_station TEXT,
    minutes_to_metro NUMERIC,
    region TEXT,
    number_of_rooms NUMERIC,
    area NUMERIC,
    living_area NUMERIC,
    kitchen_area NUMERIC,
    floor NUMERIC,
    number_of_floors NUMERIC,
    renovation TEXT
);

CREATE TABLE IF NOT EXISTS listings_clean (
    id INTEGER PRIMARY KEY,
    log_price NUMERIC,
    price_per_sqm NUMERIC,
    metro_station TEXT,
    minutes_to_metro NUMERIC,
    region TEXT,
    number_of_rooms NUMERIC,
    area NUMERIC,
    living_area NUMERIC,
    kitchen_area NUMERIC,
    floor NUMERIC,
    number_of_floors NUMERIC,
    floor_ratio NUMERIC,
    living_ratio NUMERIC,
    kitchen_ratio NUMERIC,
    is_first_floor INTEGER,
    is_last_floor INTEGER,
    is_moscow INTEGER,
    renovation TEXT
);

CREATE TABLE IF NOT EXISTS feature_importance (
    feature TEXT,
    importance NUMERIC
);

CREATE TABLE IF NOT EXISTS pdp_minutes (
    minutes NUMERIC,
    prediction NUMERIC
);

CREATE TABLE IF NOT EXISTS model_metrics (
    id SERIAL PRIMARY KEY,
    model_name TEXT,
    rmse NUMERIC,
    r2 NUMERIC,
    trained_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS top_stations (
    metro_station TEXT,
    cnt INTEGER,
    median_price_sqm NUMERIC
);

CREATE TABLE IF NOT EXISTS region_summary (
    region TEXT,
    cnt INTEGER,
    avg_price NUMERIC,
    median_price NUMERIC,
    avg_price_sqm NUMERIC,
    min_price NUMERIC,
    max_price NUMERIC
);
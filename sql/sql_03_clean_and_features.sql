TRUNCATE listings_clean;

INSERT INTO listings_clean (
    id, log_price, price_per_sqm, metro_station, minutes_to_metro,
    region, number_of_rooms, area, living_area, kitchen_area,
    floor, number_of_floors, floor_ratio, living_ratio, kitchen_ratio,
    is_first_floor, is_last_floor, is_moscow, renovation
)
SELECT
    id,
    LN(price) AS log_price,
    price / NULLIF(area, 0) AS price_per_sqm,
    TRIM(metro_station) AS metro_station,
    minutes_to_metro,
    region,
    number_of_rooms,
    area,
    living_area,
    kitchen_area,
    floor,
    number_of_floors,
    floor::numeric / NULLIF(number_of_floors, 0) AS floor_ratio,
    living_area / NULLIF(area, 0) AS living_ratio,
    kitchen_area / NULLIF(area, 0) AS kitchen_ratio,
    CASE WHEN floor = 1 THEN 1 ELSE 0 END AS is_first_floor,
    CASE WHEN floor = number_of_floors THEN 1 ELSE 0 END AS is_last_floor,
    CASE WHEN region = 'Moscow' THEN 1 ELSE 0 END AS is_moscow,
    renovation
FROM listings_raw
WHERE
    price > 0
    AND area > 0
    AND living_area <= area
    AND kitchen_area <= area
    AND metro_station IS NOT NULL
    AND floor > 0
    AND number_of_floors > 0
    AND floor <= number_of_floors;

-- Проверка
SELECT
    (SELECT COUNT(*) FROM listings_raw) AS raw_count,
    (SELECT COUNT(*) FROM listings_clean) AS clean_count;
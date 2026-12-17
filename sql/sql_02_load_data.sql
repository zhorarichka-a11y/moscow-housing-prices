-- Запуск: psql -U postgres -d cursach -f sql/02_load_data.sql

\copy listings_raw(price, apartment_type, metro_station, minutes_to_metro, region, number_of_rooms, area, living_area, kitchen_area, floor, number_of_floors, renovation) FROM 'C:/data/data.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
# Аналитика факторов стоимости жилья с помощью методов Big Data

Курсовая работа по дисциплине «Технологии хранения больших данных».

## Описание

Проект реализует Big Data пайплайн для анализа факторов, влияющих на стоимость вторичного жилья в Москве и Московской области. Данные загружаются в PostgreSQL, очищаются и обогащаются признаками, затем в Apache Spark обучаются три модели (LinearRegression, RandomForest, GBT), рассчитываются Feature Importance и Partial Dependence (PDP). Результаты визуализируются в Apache Superset.

## Стек

- PostgreSQL — хранение и SQL-агрегации
- Apache Spark (PySpark) — ML-пайплайн
- Docker — изоляция Spark-окружения
- Apache Superset — дашборд
- Python — API-скрипты для Superset

## Структура

- docker/Dockerfile — образ Spark + PySpark + JDBC-драйвер
- sql/sql_01_schema.sql — создание таблиц
- sql/sql_02_load_data.sql — загрузка CSV в listings_raw
- sql/sql_03_clean_and_features.sql — очистка и признаки в listings_clean
- spark/main.py — обучение моделей, Feature Importance, PDP
- superset/superset_connect_db.py — подключение базы к Superset через API
- superset/superset_api.py — вспомогательный скрипт работы с API

## Запуск

### 1. PostgreSQL

Создать базу cursach и выполнить скрипты:

    psql -U postgres -d cursach -f sql/sql_01_schema.sql
    psql -U postgres -d cursach -f sql/sql_02_load_data.sql
    psql -U postgres -d cursach -f sql/sql_03_clean_and_features.sql

В sql_02_load_data.sql путь к CSV нужно поменять на свой. JDBC-драйвер postgresql-42.7.14.jar скачать с https://jdbc.postgresql.org/download/ и положить в корень проекта.

### 2. Spark

    docker build -t spark-coursework docker/
    docker run -it --rm -v "${PWD}:/app" spark-coursework /opt/spark/bin/spark-submit --jars /app/postgresql-42.7.14.jar /app/spark/main.py

### 3. Superset

    docker compose -f docker-compose-image-tag.yml up
    python superset/superset_connect_db.py

Дашборд: http://localhost:8088/superset/dashboard/p/xogjprRp5KW/
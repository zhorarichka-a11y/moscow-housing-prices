FROM apache/spark:3.5.0
USER root

# Устанавливаем Python и утилиты
RUN apt-get update && \
    apt-get install -y python3 python3-pip curl && \
    ln -s /usr/bin/python3 /usr/bin/python && \
    rm -rf /var/lib/apt/lists/*

# Устанавливаем PySpark и pandas
RUN pip install pyspark==3.5.0 pandas

# Скачиваем JDBC драйвер для PostgreSQL прямо в контейнер
RUN curl -L -o /opt/spark/jars/postgresql-42.7.3.jar https://jdbc.postgresql.org/download/postgresql-42.7.3.jar

WORKDIR /app
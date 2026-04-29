# Data Analysis API

REST API для загрузки и анализа данных (CSV/Excel) с использованием Flask, Pandas и PostgreSQL.

## Функциональность

* **Загрузка файлов** (`POST /upload`) — приём CSV и Excel‑файлов, сохранение в БД и на диск.
* **Статистика** (`GET /data/stats?file_id=N`) — расчёт среднего, медианы, корреляции через Pandas.
* **Очистка данных** (`GET /data/clean?file_id=N`) — удаление дубликатов, заполнение пропусков.
* **Визуализация** (`GET /data/plot?file_id=N`) — построение графиков распределения.

## Технологии

* Python 3.11
* Flask
* Pandas
* SQLAlchemy
* PostgreSQL
* Werkzeug

## Запуск проекта

### Предварительные требования

* Установленный Python 3.7+
* Установленный PostgreSQL
* Установленные зависимости

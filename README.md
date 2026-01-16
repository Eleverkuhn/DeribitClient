# Simple Solution Test Task 
--- 
## Запуск 
--- 
1. Склонировать репозиторий:
```bash
git clone https://gitlab.com/eleverkuuhn/simple-solution-test-task
cd simple-solution-test-task
```
2. Создать `.env` файл:
```bash
touch .env
```
3. Заполнить `.env` файл:
```env
ENV = docker

POSTGRES_USER = postgres
POSTGRES_PASSWORD = password
POSTGRES_DB = simplesolution
POSTGRES_HOST = postgres
POSTGRES_PORT = 5432

POSTGRES_TEST_DB = simplesolution_test
POSTGRES_TEST_PORT = 5433

RABBITMQ_PORT = 5672
RABBITMQ_UI_PORT = 15672
RABBITMQ_HOST = rabbitmq

FASTAPI_HOST = fastapi
FASTAPI_PORT = 8000

PYTHONPATH = ./src
```
4. Запустить `Docker` контейнер:
```bash
docker compose up --build
```
5. Дождаться, пока `celery-worker` соберёт и сохранит данные (1 минуту)
6. Перейти на [localhost](http://localhost:8000/ticker_prices/latest?ticker=btc_usd)
7. (Дополнительно) Если понадобится запустить тесты локально, то нужно будет создать файл `.env.local`. Пример файла:
```.env.local
ENV = local
POSTGRES_USER = postgres
POSTGRES_PASSWORD = password
POSTGRES_DB = simplesolution
POSTGRES_HOST = localhost
POSTGRES_PORT = 5432

POSTGRES_TEST_DB = simplesolution_test
POSTGRES_TEST_PORT = 5433

RABBITMQ_PORT = 5672
RABBITMQ_UI_PORT = 15672
RABBITMQ_HOST = localhost

FASTAPI_HOST = localhost
FASTAPI_PORT = 8000

PYTHONPATH = ./src
```
Запуск тестов:
```bash
pytest .
```
## Design Decisions
---
### Общая архитектура
---
Приложение состоит из пяти `Docker` контейнеров:
1. `celery-worker` для запуска `Celery` задачи
2. `celery-beat` для выполнения задачи раз в 1 минуту
3. `RabbitMQ` для обеспечения работы `Celery`. `RabbitMQ` был выбран как один из самых популярных брокеров сообщений. Ранее я уже работал с `Redis` и посчитал, что это тестовое будет отличным поводом расширить пул инструментов
4. `postgres` как основная БД
5. `fastapi` реализация внешнего API для получения доступа к сохранённым данным
### Архитектура приложения
---
Приложение разделено на 4 слоя:
1. `web` — модули, относящиеся к внешнему API
2. `services` — бизнес логика (в данном случае интеграция Deribit API)
3. `data` — модули, связанные с базой данных (создание двжика и сессий, модели `SQLAlchemy`)
4. `general` — основные модули, запускающие различные части приложения (`main` и `deribit_client`),  а также всё, что скрепляет слои приложения: файлы конфигурации, `pydantic` модели и `dependencies`
### API
---
1. `/ticker_prices?ticker=` — получение всех сохранённых данных по указанной валюте
2. `/ticker_prices/latest?ticker=` — получение последней цены валюты
3. `/ticker_prices/by-date?ticker=&date=` — получение цены валюты с фильтром по дате. **Важно**: параметер `date` указывается в `isoformat` с `UTC` таймзоной

```
```
```
```
```
```
```
```
```
```
```

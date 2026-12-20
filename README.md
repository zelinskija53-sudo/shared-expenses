# Общие расходы

Небольшой API для учёта общих трат. Добавьте участников, записывайте расходы с плательщиком, а сервис рассчитает равную долю и баланс каждого. Положительный баланс означает, что участник внёс больше своей доли; отрицательный — меньше.

**Репозиторий:** https://github.com/zelinskija53-sudo/shared-expenses  
**Опубликованная документация (Swagger UI):** https://zelinskija53-sudo.github.io/shared-expenses/

> GitHub Pages показывает документацию. Для выполнения API-запросов запустите приложение локально через Docker и откройте `http://localhost:8000/docs`.

## Запуск

В корневой папке репозитория выполните:

```bash
docker compose up -d --build
```

Swagger UI приложения: http://localhost:8000/docs  
Проверка сервиса: http://localhost:8000/health

Остановить контейнеры: `docker compose down`. Данные сохраняются в Docker volume `expenses-data`.

## Работа с API

Сумма передаётся **в копейках**: `10000` означает 100 рублей.

1. Добавьте участника через `POST /people`:

   ```json
   {"name": "Аня"}
   ```

2. Посмотрите ID участников через `GET /people`.
3. Добавьте расход через `POST /expenses`:

   ```json
   {"title": "Такси", "amount": 10000, "payer_id": 1}
   ```

4. Получите общий итог через `GET /balances`.

Основные маршруты:

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/health` | Проверка состояния |
| GET, POST | `/people` | Список и создание участников |
| GET, POST | `/expenses` | Список и создание расходов |
| GET | `/balances` | Равная доля и баланс участников |

При повторном имени участника API возвращает `409`; если плательщик не найден — `404`. OpenAPI JSON доступен по `/openapi.json`.

## Проверки

Тесты запускаются командой `pytest -q`. GitHub Actions выполняет их при Pull Request и при push в `main`. После успешных тестов workflow собирает и отправляет контейнер в GitHub Container Registry (GHCR), а OpenAPI JSON и Swagger UI публикует в GitHub Pages.

Чтобы скачать опубликованный образ:

```bash
docker pull ghcr.io/zelinskija53-sudo/shared-expenses:latest
```

Локальная сборка Compose по умолчанию использует Dockerfile из репозитория.

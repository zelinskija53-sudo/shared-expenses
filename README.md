# Общие расходы

Сервис хранит участников и совместные траты. У каждой траты есть название, сумма и плательщик. `/balances` распределяет общую сумму поровну; суммы передаются в копейках, положительный баланс означает переплату.

## Запуск в Docker

```powershell
docker compose up -d --build
```

Откройте http://localhost:8000/docs (Swagger UI) или http://localhost:8000/ (проверка сервиса). SQLite сохраняется в Docker volume `expenses-data`.

## API

- `POST /people` JSON `{"name":"Аня"}`; `GET /people`
- `POST /expenses` JSON `{"title":"Такси","amount":12000,"payer_id":1}`; `GET /expenses`
- `GET /balances` — общая сумма, равная доля и балансы
- `GET /health` — статус сервиса
- OpenAPI JSON: `/openapi.json`; Swagger UI: `/docs`

## Проверки

`pytest -q`. GitHub Actions запускает тесты для Pull Request; push в `main` дополнительно публикует контейнер в GHCR и OpenAPI/Swagger страницу в GitHub Pages. Для Pages в Settings → Pages выберите GitHub Actions.

---
name: sf-test-design
description: Генерация тестовых сценариев из спецификаций фичи (api.md, use-case.md, errors.md). Создаёт декларативный scenarios.json в doc/feature/<slug>/tests/ — позитивные сценарии, негативные коды ошибок, граничные значения. Независимо от языка реализации. Вызывай после sf-spec-design.
---

# Навык: Проектирование тестов (`sf-test-design`)

## Шаг 1. Сбор контекста
1. Определи `feature-slug` из `doc/feature/<slug>/requirements/_index.md`.
2. Изучи задействованные сервисы и типы разработки (`front` / `back` / `front+back`).

## Шаг 2. Опрос пользователя (если контекст не полон)
Уточни:
1. **Критичные сценарии** — какие пользовательские пути приоритетны.
2. **Негативные сценарии** — какие ошибки нужно покрыть (400, 401, 403, 404, 409, 422, 429, 500).
3. **Граничные значения** — диапазоны, лимиты, размеры файлов, даты.
4. **SLA** — максимальное время ответа из `08-non-functional-req.md`.

## Шаг 3. Генерация сценариев через скрипт
```bash
python3 .gigacode/extensions/specflow/skills/sf-test-design/scripts/generate_scenarios.py \
  --slug "<feature-slug>" \
  --services "<service1,service2>" \
  --coverage "positive,negative,edge" \
  --sla-ms 2000
```

## Шаг 4. Ручная доработка и проверка
1. Открой `doc/feature/<slug>/tests/scenarios.json`.
2. Добавь/отредактируй сценарии вручную при необходимости.
3. Убедись, что каждый эндпоинт из `api.md` покрыт хотя бы одним позитивным и одним негативным сценарием.

## Шаг 5. Интеграция с тест-раннером
После подготовки сценариев пользователь может запустить тесты:
```bash
# Локально (контракт):
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \
  --slug "<feature-slug>" --mode contract

# На стенде (live):
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \
  --slug "<feature-slug>" --mode live --env stage
```

## Формат scenarios.json
```json
[
  {
    "name": "GET /orders — успешное получение списка",
    "service": "order-service",
    "method": "GET",
    "path": "/api/v1/orders",
    "type": "positive",
    "expected_status": 200,
    "description": "Возвращает список заказов с пагинацией",
    "headers": {},
    "request_body": null,
    "checks": ["status", "schema", "content-type", "sla"]
  },
  {
    "name": "POST /orders — неверный JSON",
    "service": "order-service",
    "method": "POST",
    "path": "/api/v1/orders",
    "type": "negative",
    "expected_status": 422,
    "description": "Отклоняет запрос с невалидным JSON-телом",
    "headers": {"Content-Type": "application/json"},
    "request_body": null,
    "checks": ["status", "error-code"]
  }
]
```

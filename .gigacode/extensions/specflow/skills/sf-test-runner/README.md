# Руководство по автотестам API (SpecFlow)

Расширение `specflow` предоставляет два навыка для тестирования API:
- **`sf-test-design`** — проектирование тестовых сценариев из спецификаций
- **`sf-test-runner`** — запуск тестов в двух режимах: contract и live

---

## Быстрый старт

```bash
# 1. Спроектировать сценарии из api.md
python3 .gigacode/extensions/specflow/skills/sf-test-design/scripts/generate_scenarios.py \
  --slug "<feature-slug>" \
  --services "service1,service2" \
  --coverage "positive,negative,edge" \
  --sla-ms 2000

# 2. Запустить тесты (контракт — без поднятия сервиса)
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \
  --slug "<feature-slug>" \
  --mode contract

# 3. Запустить тесты на стенде (live)
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \
  --slug "<feature-slug>" \
  --mode live \
  --env stage
```

---

## Режим A: Contract (локально, без сервиса)

**Когда использовать:** на этапе разработки, код-комплаенс, быстрая проверка контрактов.

**Как работает:**
1. Скрипт парсит OpenAPI-блоки из `doc/feature/<slug>/spec/back/*/api.md`
2. Проверяет валидность схем OpenAPI 3.0/3.1
3. Запускает in-memory мок-сервер (Python `http.server`)
4. Отправляет запросы к мок-серверу и проверяет ответы

**Требования:** Python 3.8+, ничего больше не нужно (без Docker, без БД).

```bash
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \
  --slug "<feature-slug>" \
  --mode contract
```

**Результат:**
- `doc/feature/<slug>/tests/report_contract.json` — JSON-отчёт
- `doc/feature/<slug>/tests/report_contract.md` — Markdown-отчёт

---

## Режим B: Live (против реального стенда)

**Когда использовать:** после деплоя на стенд, ручное тестирование, CI/CD.

**Подготовка окружения:**

Создайте `doc/test-envs.json`:
```json
{
  "local": {
    "base_url": "http://localhost:8080",
    "token_var": "API_TOKEN"
  },
  "stage": {
    "base_url": "https://stage.example.com",
    "token_var": "API_TOKEN_STAGE"
  }
}
```

**Запуск:**
```bash
export API_TOKEN_STAGE="your-token-here"
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \
  --slug "<feature-slug>" \
  --mode live \
  --env stage
```

**Что проверяет:**
- Статус-коды ответов
- JSON-схемы (сравнение с api.md)
- Заголовки (Content-Type и др.)
- Время ответа (SLA из НФТ)

---

## Формат сценариев (scenarios.json)

Файл: `doc/feature/<slug>/tests/scenarios.json`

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

**Типы сценариев:**
- `positive` — позитивные сценарии (ожидаемый успех)
- `negative` — негативные (ошибки: 400, 401, 403, 404, 409, 422, 429, 500)
- `edge` — граничные значения (пустая страница, большие параметры)

**Проверки (checks):**
- `status` — статус-код
- `schema` — соответствие JSON-схеме
- `content-type` — заголовок Content-Type
- `sla` — время ответа в пределах SLA
- `error-code` — код ошибки в ответе

---

## Интерпретация результатов

**Вывод скрипта:**
```
[2026-12-26T10:30:00Z] [INFO] Фича: payment-refund | Режим: contract
[2026-12-26T10:30:00Z] [INFO] Обработка сервиса: order-service
[2026-12-26T10:30:01Z] [INFO] Мок-сервер запущен на http://127.0.0.1:18080
...
============================================================
✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ
Всего: 15 | Пройдено: 15 | Провалено: 0
============================================================
```

**Коды возврата:**
- `0` — все проверки пройдены
- `1` — есть неудачные проверки

**Файлы отчётов:**
- `report_<env>.json` — машиночитаемый JSON для CI/CD
- `report_<env>.md` — Markdown с таблицей результатов для чтения

---

## Обработка неудач

1. Откройте `doc/feature/<slug>/tests/report_<env>.md`
2. Посмотрите колонку `Ошибки` — там причина провала
3. Если проблема в спецификации — исправьте `api.md`
4. Если проблема в коде сервиса — исправьте код
5. Запустите тесты повторно

---

## Интеграция с пайплайном SpecFlow

```
sf-req-discovery → sf-spec-design → sf-test-design → sf-test-runner → sf-test-review → sf-code-compliance
```

Автотесты запускаются после проектирования спецификаций (`sf-spec-design`) и перед проверкой кода (`sf-code-compliance`).

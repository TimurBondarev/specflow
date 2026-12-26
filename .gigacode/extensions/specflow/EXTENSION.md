# SpecFlow Extension (`sf-`)

Расширение для полного цикла Spec-Driven Development:
1. `sf-project-init` — подготовка проекта (`gigacode.md`, структура папок `doc/adr`, `doc/feature`, `code`).
2. `sf-req-discovery` — сбор требований по 11 пунктам и создание паспорта фичи (`requirements/_index.md`).
3. `sf-spec-design` — проектирование спецификаций (`spec/front`, `spec/back`, `doc/adr`, интерактивный `mockup.html`) с предварительным сбором контекста через `sf-context-explorer`.
4. `sf-spec-review` — аудит спецификаций субагентами (`sf-reviewer-sa`, `sf-reviewer-arch`, `sf-reviewer-sec`).
5. `sf-code-compliance` — проверка соответствия кода спецификации и контроль минимизации правок.
6. `sf-code-quality` — анализ качества, поддерживаемости и производительности кода (субагент `sf-reviewer-perf`).
7. `sf-test-design` — проектирование тестовых сценариев из OpenAPI-спецификаций (позитивные, негативные, граничные).
8. `sf-test-runner` — запуск API-тестов в двух режимах: contract (локально, без сервиса) и live (против реальных хостов).
9. `sf-test-review` — аудит покрытия тестами спецификаций.

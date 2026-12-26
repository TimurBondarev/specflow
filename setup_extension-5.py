import json
import os
from pathlib import Path

EXT_NAME = "specflow"
EXT_DIR = Path(".gigacode/extensions") / EXT_NAME

MANIFEST = {
    "name": EXT_NAME,
    "version": "1.4.0",
    "description": "SpecFlow: расширение SDD-пайплайна (инициализация, требования, спецификации, ревью, проверка кода, качество/производительность, тестирование API, учет токенов, управление контекстом и эволюция правил/навыков/агентов).",
    "contextFileName": "EXTENSION.md",
    "skills": "skills",
    "agents": "agents",
    "rules": "rules",
}

FILES = {}

# ==============================================================================
# 1. КОНТЕКСТ РАСШИРЕНИЯ И ГЛОБАЛЬНЫЕ ПРАВИЛА (rules/)
# ==============================================================================
FILES["EXTENSION.md"] = """# SpecFlow Extension (`sf-`)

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
"""

FILES["rules/workflow-rules.md"] = """# Системные правила SpecFlow

## 0. Маршрутизация навыков (ОБЯЗАТЕЛЬНО)
Перед выполнением задачи проверь, соответствует ли она одному из навыков расширения `specflow`, прочитай его `SKILL.md` и строго следуй инструкции (обязательно вызывая скрипты из папки `scripts/`):
- Подготовка / инициализация нового проекта -> навык `sf-project-init`
- Сбор требований / старт новой фичи -> навык `sf-req-discovery`
- Проектирование спецификаций (front, back, API, макет, ADR) -> навык `sf-spec-design`
- Анализ / ревью спецификаций фичи -> навык `sf-spec-review`
- Проверка соответствия кода спецификации -> навык `sf-code-compliance`
- Анализ качества и производительности кода -> навык `sf-code-quality`
- Проектирование тестовых сценариев из api.md -> навык `sf-test-design`
- Запуск API-тестов (contract/live) -> навык `sf-test-runner`
- Аудит покрытия тестами -> навык `sf-test-review`

## 1. Правила поиска данных (File-based RAG)
- **Запрет на сплошное чтение:** Никогда не читай все файлы в `doc/` или `code/` подряд в основном контексте.
- **Алгоритм сбора контекста:**
  1. Начинай с чтения корневого `gigacode.md`, чтобы определить актуальные сервисы и пути к фичам.
  2. Используй `ripgrep` (`rg`) для поиска по YAML-тегам (`tags:`), заголовкам (`#`) и wiki-ссылкам (`[[...]]`).
  3. При работе с фичей сначала открывай её оглавление (`doc/feature/<feature-slug>/requirements/_index.md`).
  4. Для комплексного сбора контекста по фиче (перед проектированием спецификаций или проверкой кода) делегируй поиск субагенту `sf-context-explorer`.

## 2. Актуализация карты проекта (`gigacode.md`)
- **При добавлении новой фичи в `doc/feature/`:** Скрипт или агент обязан добавить запись о фиче в раздел «Реестр фич» в `gigacode.md`.
- **При клонировании или создании нового сервиса в `code/`:** Определи стек и назначение репозитория и немедленно обнови раздел «Сервисы и репозитории» в `gigacode.md` (скрипт `sync_services.py` из навыка `sf-project-init`).

## 3. Учет затрат токенов по артефактам фичи (ОБЯЗАТЕЛЬНО)
- После создания, существенного обновления или проверки любого артефакта фичи (требования, спецификация, HTML-макет, ADR, ревью спецификаций, проверка/анализ кода) **обязательно** фиксируй затраченные токены (input + output; если точная телеметрия недоступна в контексте, рассчитай оценку: ~1 токен на 3.5 символа для кириллицы / 4 символа для кода с учетом прочитанного контекста).
- Вызывай скрипт учета токенов для обновления таблицы в конце `doc/feature/<feature-slug>/requirements/_index.md`:
  `python3 .gigacode/extensions/specflow/skills/sf-req-discovery/scripts/track_tokens.py --slug "<feature-slug>" --artifact "<путь или название артефакта>" --stage "<этап>" --tokens <число>`
- Скрипт автоматически пересчитает строку **Итого по фиче** в конце оглавления.

## 4. Управление, сжатие и очистка контекста (ОБЯЗАТЕЛЬНО)
1. **Изоляция тяжелого чтения (Output Budget):** Никогда не загружай в основной диалог содержимое множества файлов или длинные диффы. Делегируй поиск субагенту `sf-context-explorer`, а ревью — субагентам `sf-reviewer-*`, принимая от них только сжатые выжимки (до 80 строк).
2. **Очистка контекста на стыке этапов (Milestone Reset):**
   - Все артефакты сохраняются на диск (`gigacode.md`, `requirements/_index.md`, `spec/`), поэтому история предыдущего этапа не нужна.
   - По завершении любого этапа (`sf-project-init`, `sf-req-discovery`, `sf-spec-design`, `sf-spec-review`, `sf-code-compliance`, `sf-code-quality`) выведи краткое резюме (3–5 строк), обнови счетчик токенов и **явно предложи пользователю очистить контекст командой `/clear`** перед переходом к следующему навыку.
3. **Сжатие контекста внутри длинного этапа (Compaction):**
   - Если интервью или проектирование затягивается (более 8–10 реплик или заполнение окна >65%), немедленно сбрось промежуточные результаты в соответствующие `.md` файлы на диске и **предложи выполнить сжатие контекста (`/compact`)** с сохранением только ссылки на `requirements/_index.md` и списка оставшихся вопросов.

## 5. Минимизация правок существующего кода
- При разработке фичи или исправлении бага вноси **минимально необходимые изменения** (Atomic Diffs).
- Не рефактори соседние модули, не меняй форматирование и существующие контракты, если это прямо не требуется спецификацией в `doc/feature/<feature-slug>/spec/`.

## 6. Правила работы с Git
- **Начало работы над фичей:** Проверь `git status` (рабочая директория должна быть чистой), обнови базовую ветку (`git pull`) и создай ветку `feature/<feature-slug>` (или `fix/<feature-slug>`). Если в `code/` несколько репозиториев, выполни это для каждого задействованного сервиса.
- **Завершение работы над фичей:** Проведи проверку соответствия кода спецификации (`sf-code-compliance`) и анализ качества (`sf-code-quality`), убедись, что `gigacode.md` и `_index.md` фичи (включая итог токенов) актуальны, сформируй коммит (Conventional Commits: `feat(<scope>): ...`) и предложи пользователю создать PR/MR.

## 7. Эволюция навыков, агентов и правил (Self-Improvement)
- **Обновление навыков (`skills/`):** Отслеживай повторяющиеся запросы, однотипные уточнения или ручные правки со стороны пользователя. Если паттерн повторяется **2 и более раз**, предложи пользователю доработать существующий навык или создать новый в `skills/`.
- **Обновление агентов (`agents/`):** Если при сборе контекста или ревью (SA, Arch, Sec, Perf) выявляются повторяющиеся пропуски или появляются новые критерии проверки, предложи пользователю обновить чек-листы соответствующих субагентов в `agents/` или создать нового субагента.
- **Обновление правил (`rules/`):** Если пользователь **2 и более раз** поправляет твои действия (стиль коммитов, формат таблиц, глубину поиска, политики сжатия/очистки контекста, структуру веток) или меняет регламент работы в проекте, предложи внести изменения в `rules/workflow-rules.md` (или создать новый файл правил в `rules/`) и после подтверждения обнови его.
"""

# ==============================================================================
# 2. СУБАГЕНТЫ (agents/ с префиксом sf-, YAML frontmatter и Output Budget)
# ==============================================================================
FILES["agents/sf-context-explorer.md"] = """---
name: sf-context-explorer
description: Субагент-исследователь контекста (File-based RAG). Вызывай ПЕРЕД проектированием спецификаций (sf-spec-design) или проверкой кода, чтобы точечно найти через ripgrep связанные требования, действующие спецификации сервисов, ADR и текущую структуру кода без засорения контекста основного агента.
tools:
  - read_file
  - grep_search
  - glob
---

# Субагент: Исследователь контекста (`sf-context-explorer`)

## Задача и бюджет вывода (Output Budget)
Собрать минимально достаточный и точный технический контекст по фиче `<feature-slug>` в изолированном окне и вернуть основному агенту **сжатую структурированную выжимку (не более 80 строк)**. Запрещено цитировать исходные файлы целиком.

## Алгоритм поиска (строго через `rg` и `glob`)
1. Прочитай `gigacode.md` (стек, архитектура, список сервисов) и `doc/feature/<feature-slug>/requirements/_index.md`.
2. Изучи документы требований текущей фичи в `doc/feature/<feature-slug>/requirements/`.
3. По тегам `service/<name>`, ключевым сущностям и wiki-ссылкам выполни точечный поиск (`rg`) по:
   - `doc/feature/*/spec/` — действующие спецификации затронутых сервисов (API, события, роли, ошибки);
   - `doc/adr/` — принятые ранее архитектурные решения;
   - `code/<service>/` — существующие роуты, модели/DTO или схемы БД (только если класс разработки — `доработка сервиса` или `фикс бага`).

## Формат ответа (строго соблюдать)
1. **Задействованные сервисы, класс (`доработка` / `новый сервис` / `фикс бага`) и тип (`front` / `back` / `front+back`).**
2. **Сводка требований фичи** (ключевые сценарии, сущности, ограничения и НФТ в 5–10 буллитах).
3. **Найденные связанные спецификации** (`путь/к/файлу:строка` — какие контракты/топики уже существуют и затронуты).
4. **Найденные ADR** (`ADR-NNN` — суть ограничений или принятых паттернов).
5. **Точки интеграции в текущем коде** (пути к контроллерам/хендлерам/моделям).
"""

FILES["agents/sf-reviewer-sa.md"] = """---
name: sf-reviewer-sa
description: Субагент системного аналитика. Вызывай для аудита спецификаций фичи на трассируемость требований и сквозную согласованность контрактов между ВСЕМИ задействованными сервисами (Front, Back-to-Back, Async, существующие спецификации).
tools:
  - read_file
  - grep_search
  - glob
---

# Субагент: Системный аналитик (`sf-reviewer-sa`)

## Бюджет вывода (Output Budget)
Возвращай сжатый отчет (до 70 строк) со ссылками `путь/к/файлу:строка`. Не цитируй спецификации целиком.

## Порядок работы
1. Открой `doc/feature/<feature-slug>/requirements/_index.md`, чтобы получить полный список всех задействованных сервисов и документов фичи (`spec/front/*` и `spec/back/*`).
2. Прочитай требования из `requirements/` и все спецификации **каждого** сервиса в рамках этой фичи.
3. Используя `rg` по тегам `service/<name>`, найди и проверь действующие спецификации этих сервисов из прошлых фич.

## Чек-лист проверки
1. **Трассируемость требований:** Все ли ФТ, НФТ, User Story, Use Case и критерии DoD из `requirements/` закрыты в `spec/`.
2. **Согласованность между ВСЕМИ сервисами фичи (`Service A ↔ Service B`):**
   - **Front ↔ Back:** совпадают ли эндпоинты, поля, типы данных, форматы дат и коды ошибок.
   - **Back ↔ Back (API):** совпадают ли HTTP-методы, URL, DTO запросов/ответов и коды ошибок в `api.md` вызывающего и вызываемого сервисов.
   - **Back ↔ Back (Async):** совпадают ли названия топиков/очередей, схемы событий, обязательные поля и статусные модели между `async.md` продюсера и консьюмера.
   - **Сквозной маппинг данных:** не теряются ли обязательные атрибуты при передаче данных по цепочке между всеми сервисами.
3. **Совместимость с существующими спецификациями:** не ломают ли новые контракты сервиса его действующие спецификации.
4. **Граничные случаи и ошибки:** описаны ли таймауты, валидации, пустые состояния и обработка ошибок смежных сервисов в `errors.md`.
"""

FILES["agents/sf-reviewer-arch.md"] = """---
name: sf-reviewer-arch
description: Субагент архитектора. Вызывай для аудита спецификаций фичи на соответствие архитектуре и стеку проекта, корректность границ сервисов, надежность интеграций и наличие ADR.
tools:
  - read_file
  - grep_search
  - glob
---

# Субагент: Архитектор (`sf-reviewer-arch`)

## Бюджет вывода (Output Budget)
Возвращай сжатый отчет (до 60 строк) со ссылками `путь/к/файлу:строка`.

## Порядок работы
1. Прочитай `gigacode.md` (тип архитектуры, стек, правила) и `doc/feature/<feature-slug>/requirements/_index.md`.
2. Изучи спецификации всех сервисов фичи и связанные документы в `doc/adr/`.

## Чек-лист проверки
1. **Соответствие проекту:** Соблюдены ли тип архитектуры, стек технологий и правила из `gigacode.md`.
2. **Границы сервисов и надежность:** Корректно ли распределена ответственность между сервисами; отсутствуют ли циклические зависимости; учтены ли идемпотентность, ретраи, DLQ и дедупликация в `async.md` и `schedulers.md`.
3. **Обоснованность решений:** Если меняются архитектурные паттерны или вводятся новые компоненты, оформлен ли `ADR` в `doc/adr/` с анализом вариантов и последствий.
"""

FILES["agents/sf-reviewer-sec.md"] = """---
name: sf-reviewer-sec
description: Субагент инженера по безопасности (AppSec). Вызывай для аудита спецификаций фичи на контроль доступа, защиту ПДн/секретов в логах и валидацию входных данных.
tools:
  - read_file
  - grep_search
  - glob
---

# Субагент: Инженер по безопасности (`sf-reviewer-sec`)

## Бюджет вывода (Output Budget)
Возвращай сжатый отчет (до 60 строк) со ссылками `путь/к/файлу:строка`.

## Порядок работы
1. Открой `doc/feature/<feature-slug>/requirements/_index.md` и изучи все файлы `api.md`, `roles.md`, `logging.md`, `async.md`, `entry-points.md` задействованных сервисов.

## Чек-лист проверки
1. **Контроль доступа:** Для каждого эндпоинта в `api.md` определены права в `roles.md`; исключены риски IDOR/BOLA (доступ к чужим объектам по ID).
2. **Защита чувствительных данных:** В `logging.md` явно запрещено логирование токенов, паролей, ключей и ПДн.
3. **Валидация входных данных:** Описаны ограничения на длину строк, диапазоны чисел, размеры файлов и защиту от инъекций.
"""

FILES["agents/sf-reviewer-perf.md"] = """---
name: sf-reviewer-perf
description: Субагент инженера по качеству и производительности кода. Вызывай для поиска узких мест (N+1, утечки памяти, блокирующие вызовы, алгоритмическая сложность) и оценки качества кода.
tools:
  - read_file
  - grep_search
  - glob
---

# Субагент: Инженер по качеству и производительности (`sf-reviewer-perf`)

## Бюджет вывода (Output Budget)
Возвращай сжатый отчет (до 70 строк) со ссылками `путь/к/файлу:строка` и краткими рекомендациями.

## Чек-лист проверки кода
1. **Базы данных и I/O:** Отсутствие проблемы `N+1` запросов, тяжелых запросов без индексов, неконтролируемых `SELECT *` без пагинации/лимитов, отсутствие таймаутов на внешние HTTP/RPC вызовы.
2. **Память и CPU:** Загрузка больших файлов/коллекций целиком в память вместо стриминга/батчинга, вложенные циклы `O(N^2)` на больших объемах, утечки ресурсов (незакрытые соединения/стримы).
3. **Конкурентность и асинхронность:** Блокирующие операции в event-loop / асинхронных потоках, гонки данных (race conditions), отсутствие пулов соединений.
4. **Качество и чистота кода:** Цикломатическая сложность, дублирование логики, обработка исключений (нет пустых `catch`), покрытие критических путей тестами, соблюдение НФТ из `08-non-functional-req.md`.
"""

# ==============================================================================
# 3. НАВЫКИ И СКРИПТЫ (skills/ с префиксом sf-)
# ==============================================================================
FILES["skills/sf-project-init/SKILL.md"] = """---
name: sf-project-init
description: Подготовка нового проекта: опрос пользователя (название, описание, целевые пользователи, сокращения, архитектура, стек, правила, команда), создание gigacode.md и структуры папок doc/adr, doc/feature, code. Вызывай при инициализации проекта.
---

# Навык: Подготовка проекта (`sf-project-init`)

## Шаг 1. Опрос пользователя
Задавай вопросы блоками по 2–3 пункта, не переходя к генерации файлов до получения всех ответов:
1. **Название проекта** и его **описание**.
2. **Целевые пользователи системы** и **используемые сокращения** (глоссарий).
3. **Тип архитектуры проекта** и **стек проекта**.
4. **Правила проекта** и **участники команды проекта** (ФИО/ник и роль).

## Шаг 2. Генерация структуры через скрипт
```bash
python3 .gigacode/extensions/specflow/skills/sf-project-init/scripts/init_project.py \
  --name "<Название>" \
  --desc "<Описание>" \
  --users "<Пользователи>" \
  --abbr "<Сокращения>" \
  --arch "<Архитектура>" \
  --stack "<Стек>" \
  --rules "<Правила>" \
  --team "<Команда>"
```
После выполнения проверь наличие сервисов в `code/` через `sync_services.py`.

## Шаг 3. Очистка контекста (Milestone Reset)
Выведи краткое резюме созданного паспорта проекта и **предложи пользователю очистить контекст командой `/clear`** перед переходом к сбору требований (`sf-req-discovery`).
"""

FILES["skills/sf-project-init/scripts/init_project.py"] = """import argparse
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", required=True)
    p.add_argument("--desc", default="")
    p.add_argument("--users", default="")
    p.add_argument("--abbr", default="")
    p.add_argument("--arch", default="")
    p.add_argument("--stack", default="")
    p.add_argument("--rules", default="")
    p.add_argument("--team", default="")
    args = p.parse_args()

    for d in ["doc/adr", "doc/feature", "code"]:
        path = Path(d)
        path.mkdir(parents=True, exist_ok=True)
        (path / ".gitkeep").touch(exist_ok=True)

    lines = [
        f"# Паспорт проекта: {args.name}",
        "",
        "## Описание проекта",
        args.desc,
        "",
        "## Целевые пользователи",
        args.users,
        "",
        "## Используемые сокращения",
        args.abbr,
        "",
        "## Архитектура и стек",
        f"- **Тип архитектуры:** {args.arch}",
        f"- **Стек технологий:** {args.stack}",
        "",
        "## Правила проекта",
        args.rules,
        "",
        "## Участники команды проекта",
        args.team,
        "",
        "## Сервисы и репозитории (`code/`)",
        "<!-- Автообновляется через sync_services.py -->",
        "",
        "## Реестр фич (`doc/feature/`)",
        "<!-- Автообновляется при создании фич -->",
        "",
    ]
    Path("gigacode.md").write_text("\\n".join(lines), encoding="utf-8")

    # --- Ignore-файлы ---
    GITIGNORE_TEMPLATE = '''# Системные файлы macOS / Windows / Linux
.DS_Store
Thumbs.db
*.swp
*~

# Локальные настройки IDE и Obsidian (workspace/кэш)
.obsidian/workspace.json
.obsidian/workspace-mobile.json
.obsidian/cache
.trash/
.vscode/*
!.vscode/extensions.json
!.vscode/settings.json
.idea/

# Секреты и локальные переменные окружения (для автотестов и стендов)
.env
.env.*
!.env.example
*.pem
*.key

# Зависимости и сборка сервисов (Python, Node.js, Java, Go, Rust)
__pycache__/
*.py[cod]
.venv/
venv/
.pytest_cache/
node_modules/
dist/
build/
target/
*.jar
*.war
bin/
out/

# Логи и временные отчеты локальных прогонов тестов
*.log
npm-debug.log*
doc/feature/*/tests/report.md

# Сервисы в code/ — отдельные Git-репозитории (Multi-repo)
# Раскомментируйте, если каждый сервис в code/ имеет свой .git:
# code/*/
'''

    # .gigacodeignore — всегда актуализируем
    gi_path = Path(".gigacodeignore")
    current = gi_path.read_text(encoding="utf-8") if gi_path.exists() else ""
    if current != GITIGNORE_TEMPLATE:
        gi_path.write_text(GITIGNORE_TEMPLATE, encoding="utf-8")
        print("Обновлён: .gigacodeignore")
    else:
        print("OK: .gigacodeignore актуален")

    # .qwenignore — симлинк на .gigacodeignore
    qi_path = Path(".qwenignore")
    if qi_path.is_symlink() or qi_path.exists():
        if not qi_path.is_symlink() or qi_path.resolve() != gi_path.resolve():
            if qi_path.is_symlink() or qi_path.exists():
                qi_path.unlink()
            try:
                qi_path.symlink_to(".gigacodeignore")
                print("Обновлён симлинк: .qwenignore -> .gigacodeignore")
            except OSError:
                pass
    else:
        try:
            qi_path.symlink_to(".gigacodeignore")
            print("Создан симлинк: .qwenignore -> .gigacodeignore")
        except OSError:
            pass

    # .gitignore — умное создание: новый файл или дописывание отсутствующих правил
    gitignore_path = Path(".gitignore")
    rules_to_check = [
        ".obsidian/workspace.json",
        ".env",
        "doc/feature/*/tests/report.md",
    ]
    if not gitignore_path.exists():
        gitignore_path.write_text(GITIGNORE_TEMPLATE, encoding="utf-8")
        print("Создан: .gitignore")
    else:
        existing = gitignore_path.read_text(encoding="utf-8")
        missing = [r for r in rules_to_check if r not in existing]
        if missing:
            gitignore_path.write_text(
                existing.rstrip() + "\\n\\n# Добавлено SpecFlow (sf-project-init)\\n"
                + "\\n".join(missing) + "\\n",
                encoding="utf-8",
            )
            print(f"Обновлён .gitignore (добавлено правил: {len(missing)})")

    print("OK: Структура проекта, gigacode.md и ignore-файлы успешно созданы.")

if __name__ == "__main__":
    main()
"""

FILES["skills/sf-project-init/scripts/sync_services.py"] = """from pathlib import Path

def detect_stack(service_dir: Path) -> str:
    markers = {
        "pom.xml": "Java (Maven)",
        "build.gradle": "Java/Kotlin (Gradle)",
        "build.gradle.kts": "Kotlin (Gradle)",
        "package.json": "Node.js / JS / TS",
        "go.mod": "Go",
        "pyproject.toml": "Python",
        "requirements.txt": "Python",
        "Cargo.toml": "Rust",
    }
    found = [label for fname, label in markers.items() if (service_dir / fname).exists()]
    return ", ".join(found) if found else "Не определен"

def main():
    code_dir = Path("code")
    gigacode_path = Path("gigacode.md")
    if not code_dir.exists() or not gigacode_path.exists():
        print("WARN: Папка code/ или файл gigacode.md не найдены.")
        return

    services = [d for d in sorted(code_dir.iterdir()) if d.is_dir() and not d.name.startswith(".")]
    lines = [f"- **{srv.name}** (`code/{srv.name}`) — Стек: {detect_stack(srv)}" for srv in services]
    block = "\n".join(lines) if lines else "- *Сервисы пока не добавлены*"

    text = gigacode_path.read_text(encoding="utf-8")
    marker = "## Сервисы и репозитории (`code/`)"
    next_marker = "## Реестр фич (`doc/feature/`)"

    if marker in text and next_marker in text:
        before = text.split(marker)[0]
        after = text.split(next_marker)[1]
        updated = f"{before}{marker}\n{block}\n\n{next_marker}{after}"
        gigacode_path.write_text(updated, encoding="utf-8")
        print(f"OK: Обновлено сервисов в gigacode.md: {len(services)}")

if __name__ == "__main__":
    main()
"""

FILES["skills/sf-req-discovery/SKILL.md"] = """---
name: sf-req-discovery
description: Подготовка требований фичи: опрос пользователя по 11 пунктам (контекст, команда, As Is, To Be, ограничения, User Story, Use Case, ФТ, НФТ, доменная область, DoD), создание структуры папки фичи, 10 документов требований, оглавления _index.md (с блоком учета токенов) и регистрация в gigacode.md. Вызывай при старте новой фичи.
---

# Навык: Подготовка требований фичи (`sf-req-discovery`)

## Шаг 1. Подготовка Git и нейминга
1. Выполни правило **Начало работы с Git** из `workflow-rules.md`.
2. Определи короткий латинский идентификатор фичи (`feature-slug` в kebab-case) и название фичи.

## Шаг 2. Опрос пользователя по 11 пунктам (с контролем сжатия контекста)
Проведи интервью (по 2–3 вопроса за раз):
1. Контекст | 2. Команда (backend-разработчик, frontend-разработчик, дизайнер, системный аналитик, тестировщик, владелец продукта) | 3. As Is | 4. To Be | 5. Ограничения | 6. User Story | 7. Use Case | 8. Функциональные требования | 9. Нефункциональные требования | 10. Доменная область | 11. DoD.
*Если диалог затягивается (>8 реплик или окно заполнено >65%), сгенерируй каркас на Шаге 3, запиши собранную часть на диск и предложи выполнить `/compact`.*

## Шаг 3. Генерация каркаса через скрипт
```bash
python3 .gigacode/extensions/specflow/skills/sf-req-discovery/scripts/scaffold_feature.py \
  --slug "<feature-slug>" \
  --title "<Название фичи>" \
  --services "<service1,service2>" \
  --team "<Участники и роли>"
```

## Шаг 4. Заполнение контента, учет токенов и очистка контекста
1. Заполни созданные файлы `01-context.md` ... `10-dod.md` в `doc/feature/<feature-slug>/requirements/` ответами пользователя.
2. Зафиксируй затраченные токены по каждому артефакту требований через `track_tokens.py` (правило 3 в `workflow-rules.md`).
3. Выведи ссылку на `requirements/_index.md` и **предложи пользователю выполнить `/clear`** перед запуском `sf-spec-design`.
"""

FILES["skills/sf-req-discovery/scripts/scaffold_feature.py"] = """import argparse
from pathlib import Path

REQ_FILES = [
    ("01-context.md", "Контекст"),
    ("02-as-is.md", "As Is"),
    ("03-to-be.md", "To Be"),
    ("04-constraints.md", "Ограничения"),
    ("05-user-story.md", "User Story"),
    ("06-use-case.md", "Use Case"),
    ("07-functional-req.md", "Функциональные требования"),
    ("08-non-functional-req.md", "Нефункциональные требования"),
    ("09-domain.md", "Доменная область"),
    ("10-dod.md", "DoD"),
]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slug", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--services", default="")
    p.add_argument("--team", default="")
    args = p.parse_args()

    services = [s.strip() for s in args.services.split(",") if s.strip()]
    service_tags = [f"service/{s}" for s in services]
    base_dir = Path(f"doc/feature/{args.slug}")
    req_dir = base_dir / "requirements"
    spec_dir = base_dir / "spec"

    req_dir.mkdir(parents=True, exist_ok=True)
    spec_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for fname, title in REQ_FILES:
        tags = [f"feature/{args.slug}", "requirements"] + service_tags
        content = (
            f"---\ntags: [{', '.join(tags)}]\n---\n\n"
            f"[[_index|← Оглавление фичи]]\n\n"
            f"# {title}\n\n<!-- Заполнить -->\n"
        )
        (req_dir / fname).write_text(content, encoding="utf-8")
        rows.append(f"| Требования | Все | [[{fname[:-3]}\|{title}]] |")

    index_tags = [f"feature/{args.slug}", "index"] + service_tags
    srv_str = ", ".join(services) if services else "Не определены"
    index_content = (
        f"---\ntags: [{', '.join(index_tags)}]\n---\n\n"
        f"# Фича: {args.title}\n\n"
        f"**Команда:** {args.team}\n"
        f"**Сервисы:** {srv_str}\n\n"
        f"## Оглавление документов фичи\n\n"
        f"| Тип документа | Сервис | Документ |\n"
        f"|---|---|---|\n" + "\n".join(rows) + "\n\n"
        f"## Учет затрат токенов\n\n"
        f"| Этап | Артефакт | Токены |\n"
        f"|---|---|---:|\n"
        f"| **Итого** | **Все артефакты фичи** | **0** |\n"
    )
    (req_dir / "_index.md").write_text(index_content, encoding="utf-8")

    gigacode_path = Path("gigacode.md")
    if gigacode_path.exists():
        text = gigacode_path.read_text(encoding="utf-8")
        entry = f"- **{args.title}** (`{args.slug}`) — Сервисы: `{srv_str}` — [[doc/feature/{args.slug}/requirements/_index|Оглавление]]\n"
        marker = "## Реестр фич (`doc/feature/`)"
        if marker in text and args.slug not in text:
            text = text.replace(marker + "\n", f"{marker}\n{entry}")
            gigacode_path.write_text(text, encoding="utf-8")

    print(f"OK: Каркас фичи '{args.slug}' создан.")

if __name__ == "__main__":
    main()
"""

FILES["skills/sf-req-discovery/scripts/track_tokens.py"] = """import argparse
import re
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slug", required=True, help="Идентификатор фичи (feature-slug)")
    p.add_argument("--artifact", required=True, help="Имя или путь артефакта")
    p.add_argument("--stage", required=True, help="Этап (Требования / Спецификация / Ревью / Код / Анализ)")
    p.add_argument("--tokens", required=True, type=int, help="Количество потраченных токенов")
    args = p.parse_args()

    index_path = Path(f"doc/feature/{args.slug}/requirements/_index.md")
    if not index_path.exists():
        raise FileNotFoundError(f"Не найдено оглавление фичи: {index_path}")

    text = index_path.read_text(encoding="utf-8")
    section_header = "## Учет затрат токенов"

    if section_header not in text:
        text = (
            text.rstrip()
            + "\n\n## Учет затрат токенов\n\n"
            + "| Этап | Артефакт | Токены |\n"
            + "|---|---|---:|\n"
            + "| **Итого** | **Все артефакты фичи** | **0** |\n"
        )

    before, token_section = text.split(section_header, 1)
    lines = token_section.strip().splitlines()

    records = {}
    order = []
    for line in lines:
        if not line.startswith("|") or line.startswith("|---") or "| Этап |" in line or "**Итого**" in line:
            continue
        parts = [c.strip() for c in line.strip("|").split("|")]
        if len(parts) >= 3:
            key = (parts[0], parts[1])
            try:
                val = int(re.sub(r"[^\d]", "", parts[2]) or "0")
            except ValueError:
                val = 0
            records[key] = val
            order.append(key)

    target_key = (args.stage.strip(), args.artifact.strip())
    if target_key not in records:
        order.append(target_key)
        records[target_key] = args.tokens
    else:
        records[target_key] += args.tokens

    total = sum(records.values())
    table_lines = [
        section_header,
        "",
        "| Этап | Артефакт | Токены |",
        "|---|---|---:|",
    ]
    for stg, art in order:
        table_lines.append(f"| {stg} | {art} | {records[(stg, art)]} |")
    table_lines.append(f"| **Итого** | **Все артефакты фичи** | **{total}** |")

    updated = before.rstrip() + "\n\n" + "\n".join(table_lines) + "\n"
    index_path.write_text(updated, encoding="utf-8")
    print(f"OK: Токены обновлены ({args.artifact}: +{args.tokens}, всего по фиче: {total}).")

if __name__ == "__main__":
    main()
"""

FILES["skills/sf-spec-design/SKILL.md"] = """---
name: sf-spec-design
description: Подготовка спецификаций реализации фичи (front: ux/ui, точки входа, html-макет; back: api, schedulers, async, ошибки, логирование, роли; doc/adr: архитектурные решения) с изолированным сбором контекста через субагента sf-context-explorer и обновлением оглавления фичи. Вызывай после сбора требований.
---

# Навык: Подготовка спецификаций (`sf-spec-design`)

## Шаг 1. Изолированный сбор контекста через субагента `sf-context-explorer`
**НЕ читай все файлы требований, старых спецификаций и ADR вручную в основном контексте.**
Делегируй сбор контекста по фиче `<feature-slug>` субагенту `sf-context-explorer` (`agents/sf-context-explorer.md`).
Из его сжатой выжимки зафиксируй: задействованные сервисы, класс разработки (`доработка сервиса` | `новый сервис` | `фикс бага`), тип разработки (`front` | `back` | `front + back`), связанные контракты и ADR.

## Шаг 2. Опрос пользователя по реализации (с контролем сжатия контекста)
Уточни **команду** реализации и проведи опрос только по релевантным пунктам:
- **Для `front`:** UX/UI, точки входа, необходимость интерактивного `mockup.html`.
- **Для `back`:** API (OpenAPI), schedulers, асинхронные взаимодействия, ошибки, логирование, роли.
- **Архитектурные решения (только если требуется):** варианты решений, принятое решение, последствия.
*Если обсуждение затягивается (>8 реплик или окно заполнено >65%), создай каркас спецификаций на Шаге 3 и предложи выполнить `/compact`.*

## Шаг 3. Генерация каркаса спецификаций через скрипт
```bash
python3 .gigacode/extensions/specflow/skills/sf-spec-design/scripts/scaffold_spec.py \
  --slug "<feature-slug>" \
  --front-services "<front-srv1>" \
  --front-docs "ux-ui,entry-points,mockup" \
  --back-services "<back-srv1,back-srv2>" \
  --back-docs "api,schedulers,async,errors,logging,roles" \
  --adr-title "<Название ADR или пусто если не требуется>"
```

## Шаг 4. Заполнение спецификаций, HTML-макета, учет токенов и очистка контекста
1. Заполни созданные документы и при наличии `mockup.html` сверстай автономный интерактивный HTML-документ, эмулирующий работу системы по спецификации.
2. Зафиксируй затраченные токены по каждому созданному файлу спецификации и макета через `track_tokens.py` (правило 3 в `workflow-rules.md`).
3. Выведи сводку созданных спецификаций и **предложи пользователю выполнить `/clear`** перед запуском аудита (`sf-spec-review`).
"""

FILES["skills/sf-spec-design/scripts/scaffold_spec.py"] = """import argparse
from pathlib import Path

FRONT_MAP = {
    "ux-ui": ("ux-ui.md", "UX/UI спецификация"),
    "entry-points": ("entry-points.md", "Точки входа"),
    "mockup": ("mockup.html", "Интерактивный HTML-макет"),
}

BACK_MAP = {
    "api": ("api.md", "API спецификация (OpenAPI)"),
    "schedulers": ("schedulers.md", "Schedulers и фоновые задачи"),
    "async": ("async.md", "Асинхронные взаимодействия"),
    "errors": ("errors.md", "Обработка ошибок"),
    "logging": ("logging.md", "Логирование и аудит"),
    "roles": ("roles.md", "Роли и матрица доступа"),
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slug", required=True)
    p.add_argument("--front-services", default="")
    p.add_argument("--front-docs", default="")
    p.add_argument("--back-services", default="")
    p.add_argument("--back-docs", default="")
    p.add_argument("--adr-title", default="")
    args = p.parse_args()

    base = Path(f"doc/feature/{args.slug}")
    index_path = base / "requirements/_index.md"
    if not index_path.exists():
        raise FileNotFoundError(f"Не найдено оглавление {index_path}")

    f_srvs = [s.strip() for s in args.front_services.split(",") if s.strip()]
    f_docs = [d.strip() for d in args.front_docs.split(",") if d.strip() in FRONT_MAP]
    b_srvs = [s.strip() for s in args.back_services.split(",") if s.strip()]
    b_docs = [d.strip() for d in args.back_docs.split(",") if d.strip() in BACK_MAP]

    new_rows = []
    all_services = sorted(set(f_srvs + b_srvs))

    for srv in f_srvs:
        sdir = base / f"spec/front/{srv}"
        sdir.mkdir(parents=True, exist_ok=True)
        for doc_key in f_docs:
            fname, title = FRONT_MAP[doc_key]
            fpath = sdir / fname
            if fname.endswith(".md"):
                tags = f"feature/{args.slug}, front, service/{srv}"
                fpath.write_text(
                    f"---\ntags: [{tags}]\n---\n\n[[_index|← Оглавление фичи]]\n\n# {title} ({srv})\n\n<!-- Заполнить -->\n",
                    encoding="utf-8",
                )
                link = f"[[doc/feature/{args.slug}/spec/front/{srv}/{fname[:-3]}\|{title}]]"
            else:
                fpath.write_text(
                    f"<!DOCTYPE html>\n<html lang=\"ru\"><head><meta charset=\"UTF-8\"><title>Макет: {args.slug} ({srv})</title></head><body><!-- Эмуляция работы системы --></body></html>\n",
                    encoding="utf-8",
                )
                link = f"[HTML-макет](doc/feature/{args.slug}/spec/front/{srv}/{fname})"
            new_rows.append(f"| Спецификация Front | {srv} | {link} |")

    for srv in b_srvs:
        sdir = base / f"spec/back/{srv}"
        sdir.mkdir(parents=True, exist_ok=True)
        for doc_key in b_docs:
            fname, title = BACK_MAP[doc_key]
            fpath = sdir / fname
            tags = f"feature/{args.slug}, back, service/{srv}"
            fpath.write_text(
                f"---\ntags: [{tags}]\n---\n\n[[_index|← Оглавление фичи]]\n\n# {title} ({srv})\n\n<!-- Заполнить -->\n",
                encoding="utf-8",
            )
            link = f"[[doc/feature/{args.slug}/spec/back/{srv}/{fname[:-3]}\|{title}]]"
            new_rows.append(f"| Спецификация Back | {srv} | {link} |")

    if args.adr_title.strip():
        adr_dir = Path("doc/adr")
        adr_dir.mkdir(parents=True, exist_ok=True)
        existing = sorted(adr_dir.glob("ADR-*.md"))
        next_num = len(existing) + 1
        adr_name = f"ADR-{next_num:03d}-{args.slug}.md"
        adr_path = adr_dir / adr_name
        srv_tags = ", ".join("service/" + s for s in all_services)
        tags = f"feature/{args.slug}, adr" + (f", {srv_tags}" if srv_tags else "")
        adr_path.write_text(
            f"---\ntags: [{tags}]\n---\n\n[[doc/feature/{args.slug}/requirements/_index|← Оглавление фичи]]\n\n"
            f"# ADR-{next_num:03d}: {args.adr_title}\n\n"
            f"## Варианты решений\n\n## Принятое решение\n\n## Последствия\n",
            encoding="utf-8",
        )
        srv_col = ", ".join(all_services) or "Все"
        new_rows.append(f"| ADR | {srv_col} | [[doc/adr/{adr_name[:-3]}\|{args.adr_title}]] |")

    idx_text = index_path.read_text(encoding="utf-8")
    for srv in all_services:
        tag = f"service/{srv}"
        if tag not in idx_text and "tags: [" in idx_text:
            idx_text = idx_text.replace("]", f", {tag}]", 1)

    if new_rows:
        token_marker = "## Учет затрат токенов"
        if token_marker in idx_text:
            before_tokens, after_tokens = idx_text.split(token_marker, 1)
            idx_text = before_tokens.rstrip() + "\n" + "\n".join(new_rows) + "\n\n" + token_marker + after_tokens
        else:
            idx_text = idx_text.rstrip() + "\n" + "\n".join(new_rows) + "\n"

    index_path.write_text(idx_text, encoding="utf-8")
    print(f"OK: Создано документов спецификации: {len(new_rows)}, оглавление обновлено.")

if __name__ == "__main__":
    main()
"""

FILES["skills/sf-spec-review/SKILL.md"] = """---
name: sf-spec-review
description: Анализ и аудит спецификаций фичи с точки зрения системного анализа (включая сквозную согласованность между всеми сервисами), архитектуры и безопасности. Вызывай для проверки качества спецификаций перед передачей в разработку.
---

# Навык: Анализ спецификаций фичи (`sf-spec-review`)

## Порядок выполнения
1. Передай идентификатор фичи `<feature-slug>` и путь к `doc/feature/<feature-slug>/requirements/_index.md` трем субагентам для изолированного аудита:
   - **Системный анализ и межсервисная согласованность:** `sf-reviewer-sa` (`agents/sf-reviewer-sa.md`)
   - **Архитектура:** `sf-reviewer-arch` (`agents/sf-reviewer-arch.md`)
   - **Безопасность:** `sf-reviewer-sec` (`agents/sf-reviewer-sec.md`)
2. Объедини их сжатые отчеты в единую сводку с разделением замечаний по ролям (`[SA]`, `[ARCH]`, `[SEC]`), уровням критичности (`Blocker`, `Major`, `Minor`) и ссылками на файлы.
3. Зафиксируй затраченные на ревью токены через `track_tokens.py` (этап: `Ревью спецификаций`).
4. **Предложи пользователю выполнить `/clear`** перед переходом к разработке или исправлению замечаний.
"""

FILES["skills/sf-code-compliance/SKILL.md"] = """---
name: sf-code-compliance
description: Проверка соответствия написанного кода в code/ спецификациям фичи и контроль минимизации правок. Вызывай перед завершением работы над фичей и созданием коммита/PR.
---

# Навык: Проверка соответствия кода спецификации (`sf-code-compliance`)

## Шаг 1. Сбор диффа через скрипт и контекста через `sf-context-explorer`
1. Запусти скрипт проверки изменений в репозиториях `code/`:
```bash
python3 .gigacode/extensions/specflow/skills/sf-code-compliance/scripts/check_diff.py --base main
```
2. При большом объеме спецификаций делегируй сбор ключевых контрактов фичи `<feature-slug>` субагенту `sf-context-explorer`.

## Шаг 2. Сверка реализации со спецификацией
1. Изучи измененные файлы из вывода `check_diff.py` и сверь их по пунктам:
   - Контракты API (методы, пути, поля, коды ответов) <-> `api.md`.
   - Фоновые задачи и очереди <-> `schedulers.md`, `async.md`.
   - Обработка ошибок, логирование, проверки ролей <-> `errors.md`, `logging.md`, `roles.md`.
   - Роуты и UI-сценарии <-> `entry-points.md`, `ux-ui.md`.
   - **Минимизация правок:** отсутствуют ли несогласованные изменения в коде вне скоупа фичи.
2. Выведи таблицу расхождений (`Файл:строка` | `Спецификация` | `Факт в коде` | `Вердикт`).
3. Зафиксируй затраченные токены через `track_tokens.py` (этап: `Проверка соответствия кода`).
4. Если расхождений нет — предложи запустить `sf-code-quality` или завершить работу с Git по правилам из `workflow-rules.md` и **выполнить `/clear`**.
"""

FILES["skills/sf-code-compliance/scripts/check_diff.py"] = """import argparse
import subprocess
from pathlib import Path

def run_git(repo: Path, args: list) -> str:
    res = subprocess.run(["git", "-C", str(repo)] + args, capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="main")
    args = p.parse_args()

    code_dir = Path("code")
    if not code_dir.exists():
        print("WARN: Директория code/ не найдена.")
        return

    repos = [d for d in sorted(code_dir.iterdir()) if (d / ".git").exists()]
    if not repos and Path(".git").exists():
        repos = [Path(".")]

    for repo in repos:
        branch = run_git(repo, ["branch", "--show-current"])
        diff_stat = run_git(repo, ["diff", "--stat", f"{args.base}...HEAD"])
        uncommitted = run_git(repo, ["status", "--short"])
        print(f"=== Репозиторий: {repo} (ветка: {branch}) ===")
        print("Изменения относительно базовой ветки:")
        print(diff_stat or "Нет закоммиченных изменений относительно базовой ветки.")
        if uncommitted:
            print("Незакоммиченные изменения:")
            print(uncommitted)
        print()

if __name__ == "__main__":
    main()
"""

FILES["skills/sf-code-quality/SKILL.md"] = """---
name: sf-code-quality
description: Анализ качества, поддерживаемости и производительности кода (поиск N+1, утечек памяти, блокирующих вызовов, сложной логики, проверка НФТ). Вызывай для технического аудита кода фичи или сервиса.
---

# Навык: Анализ качества и производительности кода (`sf-code-quality`)

## Шаг 1. Сбор метрик измененного кода через скрипт
```bash
python3 .gigacode/extensions/specflow/skills/sf-code-quality/scripts/analyze_metrics.py --base main
```

## Шаг 2. Изолированный аудит субагентом `sf-reviewer-perf`
1. Делегируй глубокий аудит измененных файлов и НФТ (`doc/feature/<feature-slug>/requirements/08-non-functional-req.md`) субагенту `sf-reviewer-perf` (`agents/sf-reviewer-perf.md`).
2. Выведи его сжатый отчет с критичностью (`Critical`, `Warning`, `Info`), ссылкой на `Файл:строка` и патчем улучшения.
3. Зафиксируй затраченные на анализ токены через `track_tokens.py` (этап: `Анализ качества и производительности`).
4. **Предложи пользователю выполнить `/clear`** после завершения проверки.
"""

FILES["skills/sf-code-quality/scripts/analyze_metrics.py"] = """import argparse
import re
import subprocess
from pathlib import Path

ANTI_PATTERNS = [
    (r"SELECT\s+\*", "Возможен неконтролируемый SELECT * без перечисления колонок"),
    (r"TODO|FIXME|HACK", "Оставлены технические маркеры TODO/FIXME/HACK"),
    (r"except\s*:\s*pass|catch\s*\([^)]*\)\s*\{\s*\}", "Пустой перехват исключения (подавление ошибок)"),
    (r"time\.sleep\(|Thread\.sleep\(", "Синхронная блокирующая задержка sleep"),
]

def run_git(repo: Path, args: list) -> str:
    res = subprocess.run(["git", "-C", str(repo)] + args, capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="main")
    args = p.parse_args()

    code_dir = Path("code")
    repos = [d for d in sorted(code_dir.iterdir()) if code_dir.exists() and (d / ".git").exists()]
    if not repos and Path(".git").exists():
        repos = [Path(".")]

    if not repos:
        print("WARN: Git-репозитории в code/ не найдены.")
        return

    for repo in repos:
        changed = run_git(repo, ["diff", "--name-only", f"{args.base}...HEAD"]).splitlines()
        untracked = run_git(repo, ["status", "--porcelain"]).splitlines()
        for line in untracked:
            fname = line[3:].strip()
            if fname and fname not in changed:
                changed.append(fname)

        print(f"=== Метрики качества: {repo} (изменено файлов: {len(changed)}) ===")
        for rel in changed:
            fpath = repo / rel
            if not fpath.is_file() or fpath.suffix not in {".py", ".java", ".kt", ".go", ".ts", ".tsx", ".js", ".jsx", ".rs"}:
                continue
            text = fpath.read_text(encoding="utf-8", errors="ignore")
            lines = text.splitlines()
            if len(lines) > 400:
                print(f"  [WARN] {rel}: большой размер файла ({len(lines)} строк) — проверь декомпозицию.")
            for idx, line in enumerate(lines, 1):
                for pattern, msg in ANTI_PATTERNS:
                    if re.search(pattern, line):
                        print(f"  [HINT] {rel}:{idx} — {msg}")

if __name__ == "__main__":
    main()
"""

FILES["skills/sf-test-design/SKILL.md"] = """---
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
python3 .gigacode/extensions/specflow/skills/sf-test-design/scripts/generate_scenarios.py \\
  --slug "<feature-slug>" \\
  --services "<service1,service2>" \\
  --coverage "positive,negative,edge" \\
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
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
  --slug "<feature-slug>" --mode contract

# На стенде (live):
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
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
"""

FILES["skills/sf-test-runner/README.md"] = """# Руководство по автотестам API (SpecFlow)

Расширение `specflow` предоставляет два навыка для тестирования API:
- **`sf-test-design`** — проектирование тестовых сценариев из спецификаций
- **`sf-test-runner`** — запуск тестов в двух режимах: contract и live

---

## Быстрый старт

```bash
# 1. Спроектировать сценарии из api.md
python3 .gigacode/extensions/specflow/skills/sf-test-design/scripts/generate_scenarios.py \\
  --slug "<feature-slug>" \\
  --services "service1,service2" \\
  --coverage "positive,negative,edge" \\
  --sla-ms 2000

# 2. Запустить тесты (контракт — без поднятия сервиса)
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
  --slug "<feature-slug>" \\
  --mode contract

# 3. Запустить тесты на стенде (live)
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
  --slug "<feature-slug>" \\
  --mode live \\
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
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
  --slug "<feature-slug>" \\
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
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
  --slug "<feature-slug>" \\
  --mode live \\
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
"""

FILES["skills/sf-test-runner/SKILL.md"] = """---
name: sf-test-runner
description: Запуск API-тестов фичи в двух режимах: contract (локально, без сервиса) и live (против реальных хостов). Сохраняет отчёты в doc/feature/<slug>/tests/. Вызывай после sf-test-design или когда пользователь хочет прогнать тесты.
---

# Навык: Запуск тестов (`sf-test-runner`)

## Когда вызывать
- После `sf-test-design` — когда сценарии готовы и нужно их прогнать.
- По запросу пользователя — "запусти тесты", "прогони автотесты", "проверь API".
- В CI/CD — как единая точка запуска тестирования API.

## Шаг 1. Подготовка окружения
1. Убедись, что `doc/test-envs.json` существует (создаётся при `sf-project-init` или автоматически при первом запуске).
2. Проверь наличие `doc/feature/<slug>/tests/scenarios.json` (создаётся `sf-test-design` или вручную).
3. Если нужно — обнови URL сервисов в `test-envs.json`.

## Шаг 2. Запуск тестов

### Режим A: Локально без поднятия сервиса
```bash
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
  --slug "<feature-slug>" \\
  --mode contract
```

**Как работает:**
- Скрипт парсит OpenAPI-блоки из `doc/feature/<slug>/spec/back/*/api.md`.
- Проверяет валидность схем OpenAPI 3.0/3.1 (обязательные поля, типы).
- Сравнивает примеры (`examples`/`example`) с JSON-схемами (`schema`).
- Запускает in-memory мок-сервер (Python `http.server`, без Docker).
- Отправляет запросы к мок-серверу и проверяет ответы.

**Зачем:** Агент запускает за ~1 секунду в VS Code на этапе `sf-code-compliance` без Docker, БД и поднятия сервиса.

### Режим Б: Прогон против реального стенда
```bash
python3 .gigacode/extensions/specflow/skills/sf-test-runner/scripts/run_tests.py \\
  --slug "<feature-slug>" \\
  --mode live \\
  --env stage
```

**Как работает:**
- Берёт реальные базовые URL из `doc/test-envs.json` для окружения `stage`.
- Загружает токены из переменных окружения (`API_TOKEN`, `API_TOKEN_STAGE`).
- Отправляет реальные HTTP-запросы по всем сценариям из `scenarios.json`.
- Проверяет статус-коды, JSON-схемы, заголовки, время ответа (SLA из НФТ).
- Сохраняет отчёты: `report_<env>.json` и `report_<env>.md`.

**Зачем:** Тестировщик или разработчик запускает после деплоя на стенд вручную или в CI/CD.

## Шаг 3. Интерпретация результатов

### Вывод скрипта
```
[2026-12-26T10:30:00Z] [INFO] Проект: /Users/...
[2026-12-26T10:30:00Z] [INFO] Фича: payment-refund | Режим: contract
[2026-12-26T10:30:00Z] [INFO] Обработка сервиса: order-service
[2026-12-26T10:30:00Z] [INFO]   Найдено эндпоинтов: 5
[2026-12-26T10:30:01Z] [INFO] Мок-сервер запущен на http://127.0.0.1:18080
...
============================================================
✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ
Всего: 15 | Пройдено: 15 | Провалено: 0
============================================================
```

### Коды возврата
- `0` — все проверки пройдены
- `1` — есть неудачные проверки

### Файлы отчётов
- `doc/feature/<slug>/tests/report_<env>.json` — машиночитаемый JSON-отчёт
- `doc/feature/<slug>/tests/report_<env>.md` — markdown-отчёт с таблицей результатов

## Шаг 4. Обработка неудач

Если тесты провалились:
1. Посмотри `report_<env>.md` — там таблица с деталями каждого теста.
2. Проверь колонку `Ошибки` — там описана причина провала.
3. Если проблема в спецификации — исправь `api.md`.
4. Если проблема в коде сервиса — исправь код и пересобери.
5. Запусти повторно.

## Шаг 5. Очистка контекста
Выведи ссылку на отчёт и **предложи пользователю выполнить `/clear`** перед переходом к следующему этапу.

## Интеграция с workflow-rules.md
Скрипт `run_tests.py` автоматически учитывает токены через `track_tokens.py` (вызывай вручную):
```bash
python3 .gigacode/extensions/specflow/skills/sf-req-discovery/scripts/track_tokens.py \\
  --slug "<feature-slug>" \\
  --artifact "Тесты (run_tests.py)" \\
  --stage "Тестирование" \\
  --tokens <число>
```
"""

FILES["skills/sf-test-review/SKILL.md"] = """---
name: sf-test-review
description: Аудит покрытия тестами спецификаций фичи. Сравнивает эндпоинты из api.md с сценариями в scenarios.json, проверяет наличие позитивных, негативных и граничных сценариев для каждого эндпоинта. Вызывай перед sf-code-compliance.
tools:
  - read_file
  - grep_search
  - glob
---

# Навык: Аудит покрытия тестами (`sf-test-review`)

## Когда вызывать
- После `sf-test-design` — чтобы убедиться, что все эндпоинты покрыты.
- Перед `sf-code-compliance` — как финальная проверка готовности тестов.
- По запросу пользователя — "проверь покрытие тестами", "хватает ли тестов".

## Порядок выполнения

### Шаг 1. Сбор данных
1. Определи `feature-slug` из `doc/feature/<slug>/requirements/_index.md`.
2. Прочитай все `api.md` файлы в `spec/back/*/`.
3. Прочитай `scenarios.json` из `tests/`.

### Шаг 2. Анализ покрытия
Для каждого эндпоинта из `api.md` проверь:
1. **Позитивный сценарий** — есть ли хотя бы один сценарий типа `positive` с этим методом и путём.
2. **Негативные сценарии** — есть ли сценарии типа `negative` (400, 401, 404, 422 и т.д.).
3. **Граничные значения** — есть ли сценарии типа `edge` (пустая страница, большие параметры).
4. **Авторизация** — покрыты ли эндпоинты, требующие аутентификации.

### Шаг 3. Формирование отчёта
Выведи таблицу покрытия:

| Эндпоинт | Позитивный | Негативный | Граничный | Статус |
|---|---:|---:|---:|---|
| GET /orders | ✅ | ✅ | ✅ | Покрыт |
| POST /orders | ✅ | ❌ | ❌ | Частично |
| DELETE /orders/:id | ❌ | ❌ | ❌ | Не покрыт |

### Шаг 4. Рекомендации
Для эндпоинтов со статусом "Частично" или "Не покрыт" предложи:
1. Какой тип сценариев добавить.
2. Примеры сценариев для добавления.
3. Команду для генерации недостающих сценариев:
   ```bash
   python3 .gigacode/extensions/specflow/skills/sf-test-design/scripts/generate_scenarios.py \\
     --slug "<feature-slug>" \\
     --services "<service1,service2>" \\
     --coverage "positive,negative,edge"
   ```

### Шаг 5. Завершение
Выведи итоговую сводку и **предложи пользователю выполнить `/clear`** перед переходом к следующему этапу.

## Критерии качества покрытия
- **Отлично:** 100% эндпоинтов покрыты позитивными + негативными сценариями.
- **Хорошо:** ≥80% эндпоинтов полностью покрыты.
- **Удовлетворительно:** ≥50% эндпоинтов покрыты.
- **Неудовлетворительно:** <50% эндпоинтов покрыты — требуется доработка.
"""

def deploy():
    EXT_DIR.mkdir(parents=True, exist_ok=True)

    manifest_json = json.dumps(MANIFEST, ensure_ascii=False, indent=2) + "\n"
    (EXT_DIR / "gigacode-extension.json").write_text(manifest_json, encoding="utf-8")
    (EXT_DIR / "qwen-extension.json").write_text(manifest_json, encoding="utf-8")

    for rel_path, content in FILES.items():
        path = EXT_DIR / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        if path.suffix == ".py":
            os.chmod(path, 0o755)

    # Копируем новые навыки с диска, которых нет в FILES
    # (только sf-test-design, sf-test-runner, sf-test-review — у них есть SKILL.md и scripts/)
    skills_src = Path(".gigacode/extensions") / EXT_NAME / "skills"
    if skills_src.exists():
        for skill_dir in skills_src.iterdir():
            if skill_dir.is_dir() and skill_dir.name.startswith("sf-"):
                # Пропускаем навыки, которые уже есть в FILES
                for item in ["SKILL.md", "scripts"]:
                    src_item = skill_dir / item
                    rel_key = f"skills/{skill_dir.name}/{item}"
                    if rel_key in FILES:
                        continue  # уже есть в FILES, не перезаписываем
                    dst_item = EXT_DIR / "skills" / skill_dir.name / item
                    if src_item.exists() and (not dst_item.exists() or src_item.stat().st_mtime > dst_item.stat().st_mtime):
                        if src_item.is_dir():
                            import shutil
                            if dst_item.exists():
                                shutil.rmtree(dst_item)
                            shutil.copytree(src_item, dst_item)
                        else:
                            dst_item.parent.mkdir(parents=True, exist_ok=True)
                            dst_item.write_bytes(src_item.read_bytes())
                        print(f"  Обновлён: {skill_dir.name}/{item}")

    # Создаём .gigacodeignore и симлинк .qwenignore
    ignore_content = """# Служебные директории IDE и Obsidian
.obsidian/
.vscode/
.idea/
.trash/

# Системные папки самого расширения и Git
.git/
.gigacode/
.qwen/

# Зависимости и сборка (если в code/ лежат сервисы)
node_modules/
venv/
.venv/
__pycache__/
target/
build/
dist/
*.pyc

# Тяжелые lock-файлы и бинарники (экономят тысячи токенов)
package-lock.json
yarn.lock
pnpm-lock.yaml
poetry.lock
go.sum
*.png
*.jpg
*.jpeg
*.pdf
*.zip
*.log

# Сгенерированные отчеты прогонов тестов
doc/feature/*/tests/report.md
"""
    ignore_path = Path(".gigacodeignore")
    current = ignore_path.read_text(encoding="utf-8") if ignore_path.exists() else ""
    if current != ignore_content:
        ignore_path.write_text(ignore_content, encoding="utf-8")
        print(f"Обновлён: {ignore_path}")
    else:
        print(f"OK: {ignore_path} актуален")

    qwenignore_link = Path(".qwenignore")
    if qwenignore_link.is_symlink() or qwenignore_link.exists():
        if not qwenignore_link.is_symlink() or qwenignore_link.resolve() != ignore_path.resolve():
            if qwenignore_link.is_symlink() or qwenignore_link.exists():
                qwenignore_link.unlink()
            try:
                qwenignore_link.symlink_to(".gigacodeignore")
                print(f"Обновлён симлинк: {qwenignore_link} -> .gigacodeignore")
            except OSError:
                pass
    else:
        try:
            qwenignore_link.symlink_to(".gigacodeignore")
            print(f"Создан симлинк: {qwenignore_link} -> .gigacodeignore")
        except OSError:
            pass

    qwen_ext_parent = Path(".qwen/extensions")
    qwen_ext_parent.mkdir(parents=True, exist_ok=True)
    qwen_ext_link = qwen_ext_parent / EXT_NAME
    if not qwen_ext_link.exists():
        try:
            qwen_ext_link.symlink_to(Path("../../.gigacode/extensions") / EXT_NAME)
            print(f"OK: Создан симлинк {qwen_ext_link} -> {EXT_DIR}")
        except OSError:
            pass

    print(f"ГОТОВО! Расширение '{EXT_NAME}' v{MANIFEST['version']} развернуто в: {EXT_DIR}")
    print("Навыки: sf-project-init, sf-req-discovery, sf-spec-design, sf-spec-review, sf-code-compliance, sf-code-quality, sf-test-design, sf-test-runner, sf-test-review")
    print("Агенты: sf-context-explorer, sf-reviewer-sa, sf-reviewer-arch, sf-reviewer-sec, sf-reviewer-perf")

if __name__ == "__main__":
    deploy()

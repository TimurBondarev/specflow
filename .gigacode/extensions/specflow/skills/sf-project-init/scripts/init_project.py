import argparse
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
    Path("gigacode.md").write_text("\n".join(lines), encoding="utf-8")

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
                existing.rstrip() + "\n\n# Добавлено SpecFlow (sf-project-init)\n"
                + "\n".join(missing) + "\n",
                encoding="utf-8",
            )
            print(f"Обновлён .gitignore (добавлено правил: {len(missing)})")

    print("OK: Структура проекта, gigacode.md и ignore-файлы успешно созданы.")

if __name__ == "__main__":
    main()

import argparse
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
            f"---
tags: [{', '.join(tags)}]
---

"
            f"[[_index|← Оглавление фичи]]

"
            f"# {title}

<!-- Заполнить -->
"
        )
        (req_dir / fname).write_text(content, encoding="utf-8")
        rows.append(f"| Требования | Все | [[{fname[:-3]}\|{title}]] |")

    index_tags = [f"feature/{args.slug}", "index"] + service_tags
    srv_str = ", ".join(services) if services else "Не определены"
    index_content = (
        f"---
tags: [{', '.join(index_tags)}]
---

"
        f"# Фича: {args.title}

"
        f"**Команда:** {args.team}
"
        f"**Сервисы:** {srv_str}

"
        f"## Оглавление документов фичи

"
        f"| Тип документа | Сервис | Документ |
"
        f"|---|---|---|
" + "
".join(rows) + "

"
        f"## Учет затрат токенов

"
        f"| Этап | Артефакт | Токены |
"
        f"|---|---|---:|
"
        f"| **Итого** | **Все артефакты фичи** | **0** |
"
    )
    (req_dir / "_index.md").write_text(index_content, encoding="utf-8")

    gigacode_path = Path("gigacode.md")
    if gigacode_path.exists():
        text = gigacode_path.read_text(encoding="utf-8")
        entry = f"- **{args.title}** (`{args.slug}`) — Сервисы: `{srv_str}` — [[doc/feature/{args.slug}/requirements/_index|Оглавление]]
"
        marker = "## Реестр фич (`doc/feature/`)"
        if marker in text and args.slug not in text:
            text = text.replace(marker + "
", f"{marker}
{entry}")
            gigacode_path.write_text(text, encoding="utf-8")

    print(f"OK: Каркас фичи '{args.slug}' создан.")

if __name__ == "__main__":
    main()

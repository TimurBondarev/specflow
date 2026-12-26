import argparse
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
                    f"---
tags: [{tags}]
---

[[_index|← Оглавление фичи]]

# {title} ({srv})

<!-- Заполнить -->
",
                    encoding="utf-8",
                )
                link = f"[[doc/feature/{args.slug}/spec/front/{srv}/{fname[:-3]}\|{title}]]"
            else:
                fpath.write_text(
                    f"<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><title>Макет: {args.slug} ({srv})</title></head><body><!-- Эмуляция работы системы --></body></html>
",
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
                f"---
tags: [{tags}]
---

[[_index|← Оглавление фичи]]

# {title} ({srv})

<!-- Заполнить -->
",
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
            f"---
tags: [{tags}]
---

[[doc/feature/{args.slug}/requirements/_index|← Оглавление фичи]]

"
            f"# ADR-{next_num:03d}: {args.adr_title}

"
            f"## Варианты решений

## Принятое решение

## Последствия
",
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
            idx_text = before_tokens.rstrip() + "
" + "
".join(new_rows) + "

" + token_marker + after_tokens
        else:
            idx_text = idx_text.rstrip() + "
" + "
".join(new_rows) + "
"

    index_path.write_text(idx_text, encoding="utf-8")
    print(f"OK: Создано документов спецификации: {len(new_rows)}, оглавление обновлено.")

if __name__ == "__main__":
    main()

import argparse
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
            + "

## Учет затрат токенов

"
            + "| Этап | Артефакт | Токены |
"
            + "|---|---|---:|
"
            + "| **Итого** | **Все артефакты фичи** | **0** |
"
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

    updated = before.rstrip() + "

" + "
".join(table_lines) + "
"
    index_path.write_text(updated, encoding="utf-8")
    print(f"OK: Токены обновлены ({args.artifact}: +{args.tokens}, всего по фиче: {total}).")

if __name__ == "__main__":
    main()

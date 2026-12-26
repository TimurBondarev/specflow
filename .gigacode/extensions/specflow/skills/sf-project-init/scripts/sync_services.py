from pathlib import Path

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
    block = "
".join(lines) if lines else "- *Сервисы пока не добавлены*"

    text = gigacode_path.read_text(encoding="utf-8")
    marker = "## Сервисы и репозитории (`code/`)"
    next_marker = "## Реестр фич (`doc/feature/`)"

    if marker in text and next_marker in text:
        before = text.split(marker)[0]
        after = text.split(next_marker)[1]
        updated = f"{before}{marker}
{block}

{next_marker}{after}"
        gigacode_path.write_text(updated, encoding="utf-8")
        print(f"OK: Обновлено сервисов в gigacode.md: {len(services)}")

if __name__ == "__main__":
    main()

import argparse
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

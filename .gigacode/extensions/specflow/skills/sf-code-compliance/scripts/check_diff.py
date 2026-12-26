import argparse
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

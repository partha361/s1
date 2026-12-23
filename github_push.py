import os
import json
import subprocess
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent
REMOTE_URL = os.environ.get("PEF_GIT_REMOTE", "https://github.com/partha361/s1.git")
BRANCH = os.environ.get("PEF_GIT_BRANCH", "main")


def run(cmd):
    print(">>", " ".join(cmd))
    res = subprocess.run(cmd, cwd=REPO_DIR, text=True, capture_output=True)
    if res.stdout.strip():
        print(res.stdout.strip())
    if res.returncode != 0:
        print(res.stderr.strip(), file=sys.stderr)
        sys.exit(res.returncode)


def ensure_git_repo():
    if not (REPO_DIR / ".git").exists():
        run(["git", "init"])
        run(["git", "branch", "-M", BRANCH])
        run(["git", "remote", "add", "origin", REMOTE_URL])


def sync_files_for_pages():
    # Copy latest built HTML files to standard GitHub Pages names if present
    mapping = {
        "index-v30.html": "index.html",
        "suggestion-v6.html": "suggestion.html",
    }
    for src_name, dst_name in mapping.items():
        src_path = REPO_DIR / src_name
        if src_path.exists():
            (REPO_DIR / dst_name).write_text(src_path.read_text(encoding="utf-8"), encoding="utf-8")
            print(f"Synced {src_name} -> {dst_name}")


def main():
    ensure_git_repo()
    sync_files_for_pages()
    run(["git", "add", "-A"])
    status = subprocess.run(["git", "status", "--porcelain"], cwd=REPO_DIR, text=True, capture_output=True)
    if not status.stdout.strip():
        print("No changes to commit.")
        return
    msg = " ".join(sys.argv[1:]).strip() or "Update Easy Product Finder (v21, POSS pricing & Design Checker)"
    run(["git", "commit", "-m", msg])
    run(["git", "push", "-u", "origin", BRANCH])
    print("GitHub push complete!")


if __name__ == "__main__":
    main()

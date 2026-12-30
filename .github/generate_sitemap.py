"""Regenerate sitemap.xml from tracked indexable files and their last commit dates.

Runs in the GitHub Actions deploy workflow after checkout. Output is
deterministic (dates only) so the committed copy stays meaningful.
"""

import os
import re
import subprocess
from pathlib import PurePosixPath

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://www.deryabino.com/"
OUT = os.path.join(ROOT, "sitemap.xml")

EXCLUDED_NAMES = {"README.md", "LICENSE", "github-deploy-test.txt", "404.htm",
                ".htaccess", "yandex_0c5984bf455e842c.html", "AGENTS.md"}
EXCLUDED_SUFFIXES = {".py", ".ps1", ".bat", ".cmd", ".sh", ".yml", ".yaml",
                     ".zip", ".7z", ".bak", ".tar", ".jpg", ".jpeg", ".gif",
                     ".png", ".ico", ".css", ".xml", ".txt", ".doc", ".h",
                     ".js", ".csv", ".patch", ".work", ".old", ".swf"}
INDEXABLE_SUFFIXES = {".htm", ".html", ".pdf"}


def allowed(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or "\\" in name or ".." in p.parts:
        return False
    if name != ".htaccess" and any(part.startswith(".") for part in p.parts):
        return False
    if p.name in EXCLUDED_NAMES or p.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    if p.suffix.lower() not in INDEXABLE_SUFFIXES:
        return False
    if p.parts[0] == "test":
        return False
    if ".old" in p.name.lower() or p.name.lower().endswith(("-html", "-old")):
        return False
    return True


def tracked_files():
    out = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    return sorted(
        os.fsdecode(n) for n in out.split(b"\0") if n and allowed(os.fsdecode(n))
    )


def last_commit_dates(files):
    """One git log pass: map each file to the date of its last change."""
    dates = {}
    proc = subprocess.Popen(
        ["git", "log", "--pretty=format:#DATE %cs", "--name-only",
         "--diff-filter=ACMT"],
        cwd=ROOT, stdout=subprocess.PIPE)
    current = None
    for raw in proc.stdout:
        line = raw.decode("utf-8", "replace").rstrip("\n")
        if line.startswith("#DATE "):
            current = line[6:]
        elif line and current and line not in dates:
            dates[line] = current
    proc.wait()
    return dates


def main():
    files = tracked_files()
    dates = last_commit_dates(files)
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for name in files:
        date = dates.get(name)
        loc = f"  <url><loc>{BASE}{name}</loc>"
        if date:
            loc += f"<lastmod>{date}</lastmod>"
        parts.append(loc + "</url>")
    parts.append("</urlset>")
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(parts) + "\n")
    print(f"sitemap.xml: {len(files)} urls, "
          f"{sum(1 for f in files if f in dates)} with lastmod")


if __name__ == "__main__":
    main()

import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PATTERN = re.compile(
    rb"(?:https?:)?//(?:www\.)?deryabino\.ru/",
    re.IGNORECASE,
)

BASE_TAG = re.compile(rb"<base\b", re.IGNORECASE)


def save_atomic(path, data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=path.parent,
            prefix=".fix-links-",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(data)

        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    started = time.monotonic()
    root = Path(__file__).resolve().parent.parent

    print(f"Repository: {root}", flush=True)
    print("MODE: APPLY - HTML files will be changed locally.", flush=True)
    print("Reading tracked files from Git...", flush=True)

    try:
        tracked = subprocess.check_output(
            ["git", "ls-files", "-z"],
            cwd=root,
            timeout=120,
        )
    except FileNotFoundError:
        print("ERROR: git command was not found.", flush=True)
        return 1
    except subprocess.TimeoutExpired:
        print("ERROR: Git file listing exceeded 120 seconds.", flush=True)
        return 1
    except subprocess.CalledProcessError:
        print("ERROR: Could not read Git file list.", flush=True)
        return 1

    names = []
    for raw in tracked.split(b"\0"):
        if not raw:
            continue
        name = raw.decode("utf-8")
        relative = Path(name)
        if relative.suffix.lower() not in {".html", ".htm"}:
            continue
        if any(part.startswith(".") for part in relative.parts):
            continue
        names.append(name)

    names.sort()
    total = len(names)
    changed = 0
    replacements = 0
    errors = []
    safe_directories = set()

    print(f"HTML files to scan: {total}", flush=True)

    for number, name in enumerate(names, 1):
        path = root / name
        percent = number / total * 100

        print(
            f"[{number}/{total} | {percent:5.1f}%] CHECK: {name}",
            flush=True,
        )

        try:
            parent = path.parent
            while parent != root and parent not in safe_directories:
                if parent.is_symlink() or parent.is_junction():
                    raise ValueError("Linked directory rejected")
                safe_directories.add(parent)
                parent = parent.parent

            if path.is_symlink():
                raise ValueError("Symbolic link rejected")

            original = path.read_bytes()
            updated, count = PATTERN.subn(b"/", original)

            if not count:
                continue

            if BASE_TAG.search(original):
                raise ValueError(
                    "Page contains <base>; review manually"
                )

            save_atomic(path, updated)
            changed += 1
            replacements += count

            print(
                f"    SAVED: {count} replacements"
                f" | changed files: {changed}"
                f" | total replacements: {replacements}",
                flush=True,
            )

        except Exception as exc:
            errors.append((name, str(exc)))
            print(
                f"    ERROR: {type(exc).__name__}: {exc}",
                flush=True,
            )

    elapsed = time.monotonic() - started

    print("\n========== RESULT ==========", flush=True)
    print(f"HTML files scanned: {total}", flush=True)
    print(f"HTML files changed: {changed}", flush=True)
    print(f"Total replacements: {replacements}", flush=True)
    print(f"Files with errors: {len(errors)}", flush=True)
    print(f"Elapsed seconds: {elapsed:.1f}", flush=True)

    if errors:
        print("\nFiles requiring attention:", flush=True)
        for name, message in errors:
            print(f"{name}: {message}", flush=True)
        return 1

    print("DONE: Local changes saved. Nothing pushed to GitHub.", flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(
            "\nSTOPPED: Previously saved changes remain."
            " You can run the script again to continue.",
            flush=True,
        )
        sys.exit(130)
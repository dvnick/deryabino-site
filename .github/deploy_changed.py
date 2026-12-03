import ftplib
import hashlib
import io
import json
import os
import re
import socket
import ssl
import subprocess
import sys
import time
from pathlib import Path, PurePosixPath

REMOTE = "/www/deryabino.com/"
STATE = ".deryabino-deploy-state.json"
ROOT = Path.cwd().resolve()
EXCLUDED_NAMES = {"README.md", "LICENSE", "github-deploy-test.txt"}
EXCLUDED_SUFFIXES = {".py", ".ps1", ".bat", ".cmd", ".sh", ".yml", ".yaml", ".zip", ".7z", ".bak"}
RETRY_DELAYS = (5, 15, 30, 60)

class BudgetExceeded(Exception):
    pass

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def allowed(name):
    p = PurePosixPath(name)
    if (not name or p.is_absolute() or "\\" in name
            or any(ord(c) < 32 for c in name) or ".." in p.parts):
        raise ValueError("Invalid path")
    if name != ".htaccess" and any(part.startswith(".") for part in p.parts):
        return False
    return (p.name not in EXCLUDED_NAMES
            and p.suffix.lower() not in EXCLUDED_SUFFIXES
            and ".old" not in p.name.lower())

def local_path(name):
    if not allowed(name):
        raise ValueError("Excluded path")
    p = PurePosixPath(name)
    for i in range(1, len(p.parts) + 1):
        if ROOT.joinpath(*p.parts[:i]).is_symlink():
            raise ValueError("Symbolic link rejected")
    local = ROOT.joinpath(*p.parts)
    local.resolve().relative_to(ROOT)
    return local

def hash_file(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            h.update(chunk)
    return h.digest()

def remote_hash(ftp, name):
    h = hashlib.sha256()
    try:
        ftp.retrbinary("RETR " + name, h.update)
    except ftplib.error_perm as exc:
        if str(exc).startswith("550"):
            return None
        raise
    return h.digest()

def save_state(ftp, value):
    ftp.cwd(REMOTE)
    payload = json.dumps(value, ensure_ascii=True).encode("ascii")
    temporary = STATE + ".tmp"
    ftp.storbinary("STOR " + temporary, io.BytesIO(payload))
    if remote_hash(ftp, temporary) != hashlib.sha256(payload).digest():
        raise ValueError("State verification failed")
    ftp.rename(temporary, STATE)

def open_destination(ftp, name):
    ftp.cwd(REMOTE)
    p = PurePosixPath(name)
    for folder in p.parts[:-1]:
        try:
            ftp.cwd(folder)
        except ftplib.error_perm:
            ftp.mkd(folder)
            ftp.cwd(folder)
    return p.name

def upload_verified(ftp, path, filename, expected):
    temporary = ".deryabino-upload-" + hashlib.sha256(filename.encode("utf-8")).hexdigest() + ".tmp"
    with path.open("rb") as stream:
        ftp.storbinary("STOR " + temporary, stream)
    if remote_hash(ftp, temporary) != expected:
        raise ValueError("Temporary file verification failed")
    ftp.rename(temporary, filename)

def connect():
    ftp = ftplib.FTP_TLS(context=ssl.create_default_context(), timeout=60)
    try:
        ftp.connect(os.environ["FTP_SERVER"].strip(), 21)
        ftp.auth()
        ftp.login(os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"])
        ftp.prot_p()
        ftp.set_pasv(True)
        ftp.cwd(REMOTE)
        return ftp
    except BaseException:
        ftp.close()
        raise

def retryable(exc):
    return isinstance(exc, (TimeoutError, ConnectionError, EOFError,
                            socket.gaierror, ssl.SSLError, ftplib.error_temp)) and not isinstance(exc, ssl.SSLCertVerificationError)

class Session:
    def __init__(self, deadline, connector=connect, sleep=time.sleep, clock=time.monotonic):
        self.ftp = None
        self.deadline = deadline
        self.connector = connector
        self.sleep = sleep
        self.clock = clock

    def close(self):
        if self.ftp is not None:
            try:
                self.ftp.close()
            finally:
                self.ftp = None

    def run(self, label, operation):
        for attempt in range(5):
            if self.clock() >= self.deadline:
                raise BudgetExceeded()
            try:
                if self.ftp is None:
                    self.ftp = self.connector()
                return operation(self.ftp)
            except Exception as exc:
                if not retryable(exc):
                    raise
                self.close()
                print(f"RETRY: stage={label}; attempt={attempt+1}/5; error={type(exc).__name__}", flush=True)
                if attempt == 4:
                    raise
                delay = RETRY_DELAYS[attempt]
                if self.clock() + delay >= self.deadline:
                    raise BudgetExceeded() from exc
                self.sleep(delay)

def read_state(ftp):
    ftp.cwd(REMOTE)
    names = {n.rstrip("/").rsplit("/", 1)[-1] for n in ftp.nlst()}
    if STATE not in names:
        return None
    buf = io.BytesIO()
    def receive(chunk):
        if buf.tell() + len(chunk) > 8 * 1024 * 1024:
            raise ValueError("State too large")
        buf.write(chunk)
    ftp.retrbinary("RETR " + STATE, receive)
    return json.loads(buf.getvalue())

def publish_one(ftp, name, path, expected):
    filename = open_destination(ftp, name)
    if remote_hash(ftp, filename) == expected:
        return False
    upload_verified(ftp, path, filename, expected)
    return True

def initialize_state(ftp, value):
    existing = read_state(ftp)
    if existing is not None:
        if existing == value:
            return
        raise ValueError("State exists; refusing baseline reset")
    save_state(ftp, value)

def main():
    session = None
    stage = "Preparing"
    started = time.monotonic()
    try:
        action = os.environ.get("DEPLOY_ACTION", "preview")
        if action not in {"initialize", "preview", "deploy"}:
            raise ValueError("Unknown action")
        budget = int(os.environ.get("DEPLOY_MAX_SECONDS", "18000"))
        if not 1 <= budget <= 18000:
            raise ValueError("Invalid deployment time budget")
        head = git("rev-parse", "HEAD").decode().strip()
        session = Session(started + budget)
        stage = "Reading deployment state"
        state = session.run(stage, read_state)
        if state is None:
            if action != "initialize":
                raise ValueError("No deployment state; refusing automatic baseline reset")
            session.run("Initializing", lambda ftp: initialize_state(ftp, {"version": 1, "commit": head, "pending": []}))
            print("INITIALIZED: Baseline recorded; site files not compared or uploaded.", flush=True)
            return 0
        if action == "initialize":
            raise ValueError("State exists; refusing baseline reset")
        base = state.get("commit")
        if (state.get("version") != 1 or not isinstance(base, str)
                or not re.fullmatch(r"[0-9a-f]{40}", base)):
            raise ValueError("Invalid state")
        if subprocess.run(["git", "merge-base", "--is-ancestor", base, head], cwd=ROOT).returncode != 0:
            raise ValueError("Baseline is not an ancestor; do not force-push main")
        pending = state.get("pending", [])
        if not isinstance(pending, list) or not all(isinstance(n, str) for n in pending):
            raise ValueError("Invalid pending list")
        raw = git("diff", "--no-renames", "--name-only", "--diff-filter=ACMT", "-z", base, head, "--")
        changed = {os.fsdecode(n) for n in raw.split(b"\0") if n}
        tracked = {os.fsdecode(n) for n in git("ls-files", "-z").split(b"\0") if n}
        if ".htaccess" in tracked:
            changed.add(".htaccess")
        if "sitemap.xml" in tracked:
            changed.add("sitemap.xml")
        selected = []
        for name in sorted(changed | set(pending)):
            if not allowed(name) or name not in tracked:
                continue
            path = local_path(name)
            if not path.is_file():
                raise ValueError("Selected path is not a regular file")
            selected.append((name, path))
        deleted = git("diff", "--no-renames", "--name-only", "--diff-filter=D", "-z", base, head, "--")
        for name in deleted.split(b"\0"):
            if name:
                print("KEEP ON SERVER (deleted in Git):", os.fsdecode(name), flush=True)
        print("Baseline:", base, flush=True)
        print("Target:", head, flush=True)
        print("Selected files:", len(selected), flush=True)
        print("Total bytes:", sum(p.stat().st_size for _, p in selected), flush=True)
        if action == "preview":
            for name, _ in selected:
                print("PLAN:", name, flush=True)
            print("PREVIEW ONLY: No remote writes.", flush=True)
            return 0
        if selected:
            stage = "Recording pending batch"
            session.run(stage, lambda ftp: save_state(ftp, {"version": 1, "commit": base, "pending": [n for n, _ in selected]}))
        uploaded = skipped = 0
        for number, (name, path) in enumerate(selected, 1):
            stage = "Publishing: " + name
            print(f"CHECK [{number}/{len(selected)} | {time.monotonic()-started:.0f}s]: {name}", flush=True)
            expected = hash_file(path)
            saved = session.run(stage, lambda ftp: publish_one(ftp, name, path, expected))
            if saved:
                uploaded += 1
                print(f"SAVED: uploaded={uploaded}; identical={skipped}", flush=True)
            else:
                skipped += 1
                print("SKIP: Identical SHA-256; no upload.", flush=True)
        stage = "Recording successful deployment"
        session.run(stage, lambda ftp: save_state(ftp, {"version": 1, "commit": head, "pending": []}))
        print(f"SUCCESS: uploaded={uploaded}; identical={skipped}; total={len(selected)}", flush=True)
        print("No site files were deleted.", flush=True)
        return 0
    except BudgetExceeded:
        print("PAUSED: Time budget reached; run deploy again. No automatic baseline reset.", flush=True)
        return 75
    except Exception as exc:
        print("FAILED at stage:", stage, flush=True)
        print("Error type:", type(exc).__name__, flush=True)
        print("No automatic baseline reset. Pending batch is retained if recorded.", flush=True)
        return 1
    finally:
        if session is not None:
            session.close()

if __name__ == "__main__":
    sys.exit(main())

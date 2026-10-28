import ftplib
import hashlib
import io
import json
import os
import re
import ssl
import subprocess
import sys
from pathlib import Path, PurePosixPath

REMOTE = "/www/deryabino.com/"
STATE = ".deryabino-deploy-state.json"
ROOT = Path.cwd().resolve()
EXCLUDED_NAMES = {"README.md", "LICENSE", "github-deploy-test.txt"}
EXCLUDED_SUFFIXES = {".py", ".ps1", ".bat", ".cmd", ".sh", ".yml", ".yaml", ".zip", ".7z", ".bak"}

def git(*args):
    return subprocess.check_output(["git", *args])

def allowed(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or "\\" in name or any(ord(c) < 32 for c in name):
        raise ValueError("Invalid path")
    if any(part.startswith(".") for part in p.parts):
        return False
    return p.name not in EXCLUDED_NAMES and p.suffix.lower() not in EXCLUDED_SUFFIXES and ".old" not in p.name.lower()

def local_path(name):
    p = PurePosixPath(name)
    for i in range(1, len(p.parts) + 1):
        if ROOT.joinpath(*p.parts[:i]).is_symlink():
            raise ValueError("Symbolic link rejected")
    local = ROOT.joinpath(*p.parts)
    local.resolve().relative_to(ROOT)
    return local

def hash_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.digest()

def save_state(value):
    ftp.cwd(REMOTE)
    payload = json.dumps(value, ensure_ascii=True).encode("ascii")
    temp = STATE + ".tmp"
    ftp.storbinary("STOR " + temp, io.BytesIO(payload))
    ftp.rename(temp, STATE)

ftp = None
stage = "Preparing"
try:
    action = os.environ.get("DEPLOY_ACTION", "preview")
    if action not in {"initialize", "preview", "deploy"}:
        raise ValueError("Unknown action")
    head = git("rev-parse", "HEAD").decode().strip()
    stage = "Connecting with TLS"
    ftp = ftplib.FTP_TLS(context=ssl.create_default_context(), timeout=60)
    ftp.connect(os.environ["FTP_SERVER"].strip(), 21)
    ftp.auth()
    ftp.login(os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"])
    ftp.prot_p()
    ftp.set_pasv(True)
    ftp.cwd(REMOTE)
    names = {n.rstrip("/").rsplit("/", 1)[-1] for n in ftp.nlst()}
    stage = "Reading deployment state"
    if STATE not in names:
        if action != "initialize":
            raise ValueError("No deployment state. Run initialize manually first.")
        save_state({"version": 1, "commit": head, "pending": []})
        print("INITIALIZED: Current commit recorded as baseline.", flush=True)
        print("Existing site files were NOT compared or uploaded.", flush=True)
        sys.exit(0)
    if action == "initialize":
        raise ValueError("State already exists. Refusing to reset baseline.")
    buf = io.BytesIO()
    def receive(chunk):
        if buf.tell() + len(chunk) > 8 * 1024 * 1024:
            raise ValueError("State too large")
        buf.write(chunk)
    ftp.retrbinary("RETR " + STATE, receive)
    state = json.loads(buf.getvalue())
    base = state["commit"]
    if state.get("version") != 1 or not re.fullmatch(r"[0-9a-f]{40}", base):
        raise ValueError("Invalid state")
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, head]).returncode != 0:
        raise ValueError("Baseline is not an ancestor. Do not force-push main.")
    pending = state.get("pending", [])
    if not isinstance(pending, list) or not all(isinstance(n, str) for n in pending):
        raise ValueError("Invalid pending list")
    raw = git("diff", "--no-renames", "--name-only", "--diff-filter=ACMT", "-z", base, head, "--")
    changed = {os.fsdecode(n) for n in raw.split(b"\0") if n}
    tracked = {os.fsdecode(n) for n in git("ls-files", "-z").split(b"\0") if n}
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
    for name, _ in selected:
        print("PLAN:", name, flush=True)
    if action == "preview":
        print("PREVIEW ONLY: No remote writes.", flush=True)
        sys.exit(0)
    if selected:
        stage = "Recording pending batch"
        save_state({"version": 1, "commit": base, "pending": [n for n, _ in selected]})
    for number, (name, path) in enumerate(selected, 1):
        stage = "Opening destination: " + name
        ftp.cwd(REMOTE)
        p = PurePosixPath(name)
        for folder in p.parts[:-1]:
            try:
                ftp.cwd(folder)
            except ftplib.error_perm:
                ftp.mkd(folder)
                ftp.cwd(folder)
        stage = "Uploading: " + name
        print(f"UPLOAD [{number}/{len(selected)}]: {name}", flush=True)
        expected = hash_file(path)
        with path.open("rb") as stream:
            ftp.storbinary("STOR " + p.name, stream)
        stage = "Verifying: " + name
        received = hashlib.sha256()
        ftp.retrbinary("RETR " + p.name, received.update)
        if received.digest() != expected:
            raise ValueError("Verification failed")
    stage = "Recording successful deployment"
    save_state({"version": 1, "commit": head, "pending": []})
    print(f"SUCCESS: {len(selected)} files uploaded and verified.", flush=True)
    print("No site files were deleted.", flush=True)
except Exception as exc:
    print("FAILED at stage:", stage, flush=True)
    print("Error type:", type(exc).__name__, flush=True)
    print("Check baseline, state, permissions and connection. No automatic baseline reset.", flush=True)
    sys.exit(1)
finally:
    if ftp is not None:
        ftp.close()

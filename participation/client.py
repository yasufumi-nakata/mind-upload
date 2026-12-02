"""Run contribution rounds through the official repository's GitHub Issues protocol."""

import argparse
from contextlib import closing, contextmanager
from functools import lru_cache
import hashlib
from importlib.resources import files
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
import time
from urllib.parse import urlencode
from uuid import uuid4

from . import gateway, gpu, tasks


REPOSITORY = "yasufumi-nakata/mind-upload"
ISSUES = f"repos/{REPOSITORY}/issues"
CONTENTS = f"repos/{REPOSITORY}/contents/"
LEDGER_STATE = CONTENTS + "state.json?ref=participation-ledger"
LEDGER_CHALLENGES = CONTENTS + "challenges.json?ref=participation-ledger"
UUID_PATTERN = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
BOT_ID = 41898282
REQUEST_MARK = "<!-- mindupload:v2 -->"
REPLY_MARK = "<!-- mindupload:reply:v2 -->"
POLL_SECONDS = 5
WAIT_SECONDS = 600
ALIASES = {"neuroscience-unresolved-issues": "unsolved"}
SETTINGS_KEYS = {"provider", "allow_paid", "dedicated_prepaid_key", "per_request_usd", "daily_usd", "monthly_usd"}
MODE_REASON = {
    "paused": "次の取得を休止しています。resume で再開できます。",
    "stopped": "この端末での処理を停止しました。提出前の割当は期限に失効します。resume で再開できます。",
    "revoked": "この端末での参加を終了しました。GitHub の認証は gh で管理できます。",
}


class ClientError(RuntimeError):
    pass


class OfficialError(ClientError):
    def __init__(self, code):
        self.code = code if isinstance(code, str) and re.fullmatch(r"[a-z0-9_.-]{1,64}", code) else "request_rejected"
        if self.code == "update_client":
            # The official intake has moved to another catalogue version. Earlier receipts and notes stay valid.
            super().__init__("公式受付のカタログの版が、この配布クライアントと異なります (update_client)。"
                             "最新の mindupload.pyz と SHA-256 を取得して照合してから、新しい巡回を始めてください。"
                             "受付済みの受付番号と提案は引き続き有効です。")
        else:
            super().__init__(f"公式受付が要求を受理しませんでした ({self.code})。")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def sha(obj):
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def catalogue():
    return json.loads(files("participation").joinpath("catalog.json").read_text(encoding="utf-8"))


def gh(method, path, data=None):
    ledger_file = (method == "GET" and (path in (LEDGER_STATE, LEDGER_CHALLENGES) or bool(re.fullmatch(
        re.escape(CONTENTS) + rf"(?:requests/[1-9][0-9]*/[1-9][0-9]*|notes)/{UUID_PATTERN}\.json\?ref=participation-ledger", path))))
    issue_path = re.escape(ISSUES) + r"(?:/[1-9][0-9]*/comments)?"
    allowed = (ledger_file or (method == "GET" and (path == "user" or re.fullmatch(issue_path + r"\?[^#]*", path)))
               or (method == "POST" and re.fullmatch(issue_path, path)))
    if not allowed:
        raise ClientError("GitHub API の送信先を確認してください。")
    command = ["gh", "api", "--hostname", "github.com", "--method", method, path]
    if ledger_file:
        command += ["--header", "Accept: application/vnd.github.raw+json"]
    if data is not None:
        command += ["--input", "-"]
    try:
        process = subprocess.run(command, input=None if data is None else canonical(data).encode("utf-8"),
                                 capture_output=True, timeout=35, check=False)
    except FileNotFoundError:
        raise ClientError("GitHub CLI (gh) をインストールして gh auth login を実行してください。") from None
    except (OSError, subprocess.TimeoutExpired):
        raise ClientError("GitHub との通信を完了できませんでした。同じコマンドで再開できます。") from None
    if process.returncode:
        if ledger_file and re.search(rb"\bHTTP 404\b", process.stderr or b""):
            return None
        raise ClientError("GitHub CLI の認証・接続・リポジトリへの参加権限を確認し、同じコマンドで再開してください。")
    try:
        return json.loads(process.stdout)
    except (ValueError, UnicodeError):
        raise ClientError("GitHub API の応答を読めません。") from None


def account():
    user = gh("GET", "user")
    if type(user.get("id")) is not int or not isinstance(user.get("login"), str):
        raise ClientError("認証済み GitHub アカウントを確認できません。")
    return user["id"], user["login"]


def pages(path, **query):
    page = 1
    while True:
        batch = gh("GET", path + "?" + urlencode({**query, "per_page": 100, "page": page}))
        if not isinstance(batch, list):
            raise ClientError("GitHub の一覧を確認できません。")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def message(body, marker):
    if not isinstance(body, str):
        return None
    head, _, tail = body.replace("\r\n", "\n").partition("\n")
    if head != marker:
        return None
    try:
        obj = json.loads(tail)
    except (ValueError, RecursionError):
        return None
    return obj if isinstance(obj, dict) and type(obj.get("v")) is int and obj["v"] == 2 else None


@lru_cache(maxsize=1)
def _windows_user_sid():
    import subprocess
    executable = Path(os.environ["SystemRoot"]) / "System32" / "whoami.exe"
    try:
        result = subprocess.run([str(executable), "/user", "/fo", "csv", "/nh"],
                                capture_output=True, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    except (OSError, subprocess.SubprocessError):
        raise ClientError("端末の所有者を確認できません。") from None
    sid = re.search(rb"\bS-1-(?:\d+-)+\d+\b", result.stdout)
    if not sid:
        raise ClientError("端末の所有者専用アクセス権を設定できません。")
    return sid.group().decode("ascii")


def protect(path, directory=False):
    if os.name != "nt":
        os.chmod(path, 0o700 if directory else 0o600)
        return
    # chmod on Windows cannot express owner-only access. Protect the DACL from
    # inherited broad permissions and let new SQLite sidecars inherit this ACL.
    import ctypes as ct
    from ctypes import wintypes as wt
    adv = ct.WinDLL("advapi32", use_last_error=True)
    convert = adv.ConvertStringSecurityDescriptorToSecurityDescriptorW
    convert.argtypes = [wt.LPCWSTR, wt.DWORD, ct.POINTER(ct.c_void_p), ct.c_void_p]
    apply = adv.SetFileSecurityW
    apply.argtypes = [wt.LPCWSTR, wt.DWORD, ct.c_void_p]
    pointer = ct.c_void_p()
    inherit = "OICI" if directory else ""
    descriptor = f"D:P(A;{inherit};FA;;;{_windows_user_sid()})(A;{inherit};FA;;;SY)"
    if not convert(descriptor, 1, ct.byref(pointer), None):
        raise ClientError("端末ファイルのアクセス権を作成できません。")
    try:
        if not apply(str(path), 0x80000004, pointer):  # PROTECTED_DACL | DACL
            raise ClientError("保存先を所有者専用にできません。専用のフォルダーを指定してください。")
    finally:
        ct.windll.kernel32.LocalFree(pointer)


@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def open_state(root):
    if root.is_symlink() or root.resolve() in {Path(root.anchor or "/").resolve(), Path.home().resolve(), Path.cwd().resolve()}:
        raise ClientError("MINDUPLOAD_HOME には参加用の専用フォルダーを指定してください。")
    path = root / "github.sqlite3"
    if root.is_dir() and not path.exists() and not (root / "journal.sqlite3").is_file():
        known = {"github.sqlite3", "github.sqlite3-journal", ".gitignore", "rounds", "packets.json", "notes-template.json"}
        if any(p.name not in known for p in root.iterdir()):
            raise ClientError("保存先に別のファイルがあります。参加用の専用フォルダーを指定してください。")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    protect(root, directory=True)
    if path.is_symlink():
        raise ClientError("参加ジャーナルのパスを確認してください。")
    os.close(os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600))
    protect(path)
    try:
        with (root / ".gitignore").open("x", encoding="utf-8") as exclusions:
            exclusions.write("*\n")
    except FileExistsError:
        pass
    db = sqlite3.connect(path, isolation_level=None, timeout=90)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS local(singleton INTEGER PRIMARY KEY, mode TEXT NOT NULL, current_id TEXT, started INTEGER);
        INSERT OR IGNORE INTO local VALUES(1,'active',NULL,0);
        CREATE TABLE IF NOT EXISTS batches(id TEXT PRIMARY KEY, owner INTEGER NOT NULL, selection TEXT NOT NULL,
            version TEXT NOT NULL, projects TEXT NOT NULL, gpu INTEGER NOT NULL, issue INTEGER, finished INTEGER, problem TEXT);
        CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY, batch TEXT NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL,
            posted INTEGER DEFAULT 0, attempted REAL DEFAULT 0, reply TEXT);
        CREATE TABLE IF NOT EXISTS jobs(batch TEXT NOT NULL, project TEXT NOT NULL, lease TEXT NOT NULL, computed TEXT,
            result_request TEXT, receipt_id TEXT UNIQUE, accepted TEXT, fingerprint TEXT, envelope TEXT, notes_request TEXT,
            note_id TEXT, problem TEXT, PRIMARY KEY(batch,project));
        CREATE INDEX IF NOT EXISTS notes_history ON jobs(project,fingerprint);
        CREATE TABLE IF NOT EXISTS reviews(note_id TEXT PRIMARY KEY, state TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rejected_items(request_id TEXT PRIMARY KEY, reason TEXT NOT NULL);
    """)
    return db


def local_mode(db, *, allow_paused=False):
    mode = db.execute("SELECT mode FROM local").fetchone()[0]
    if mode != "active" and not (allow_paused and mode == "paused"):
        raise ClientError(MODE_REASON[mode])


def record_request(db, rid, bid, kind, fields):
    data = {"v": 2, "kind": kind, "id": rid, **fields}
    db.execute("INSERT INTO requests(id,batch,kind,body) VALUES(?,?,?,?)", (rid, bid, kind, canonical(data)))


def begin_batch(db, owner, projects, version, use_gpu, started):
    selection = version + "/" + ",".join(projects)
    with transaction(db):
        local_mode(db)
        existing = db.execute("SELECT id,gpu FROM batches WHERE owner=? AND selection=? AND "
                              "(finished IS NULL OR finished>=?) ORDER BY rowid DESC LIMIT 1",
                              (owner, selection, started)).fetchone()
        if existing:
            if bool(existing["gpu"]) != use_gpu:
                raise ClientError("進行中の割当と CPU/GPU の選択が異なります。同じ設定で再開してください。")
            bid = existing["id"]
        else:
            bid = str(uuid4())
            db.execute("INSERT INTO batches(id,owner,selection,version,projects,gpu) VALUES(?,?,?,?,?,?)",
                       (bid, owner, selection, version, canonical(projects), int(use_gpu)))
            record_request(db, bid, bid, "claim", {"version": version, "projects": projects, "gpu": use_gpu})
        db.execute("UPDATE local SET current_id=?,started=? WHERE started<=?", (bid, started, started))
        return bid


def github_request(db, rid, owner, login):
    """Send once and recover an acknowledgement lost between GitHub and the journal."""
    with transaction(db):
        row = db.execute("SELECT r.*,b.issue FROM requests r JOIN batches b ON r.batch=b.id WHERE r.id=?", (rid,)).fetchone()
        if row["posted"]:
            return row["issue"]
        local_mode(db, allow_paused=row["kind"] != "claim")
        claim = row["kind"] == "claim"
        data = json.loads(row["body"])
        title = "[mindupload] " + row["batch"]
        path = ISSUES if claim else f"{ISSUES}/{row['issue']}/comments"
        found = None
        if row["attempted"]:
            listing = (pages(ISSUES, state="all", creator=login, sort="created", direction="desc") if claim else pages(path))
            found = next((item for item in listing if item.get("user", {}).get("id") == owner
                          and (not claim or (item.get("title") == title and "pull_request" not in item))
                          and message(item.get("body"), REQUEST_MARK) == data), None)
            if found is None and time.time() - row["attempted"] < 15:
                raise ClientError("前回の送信が GitHub に反映されるのを待っています。同じコマンドで再開できます。")
        error = None
        try:
            if found is None:
                db.execute("UPDATE requests SET attempted=? WHERE id=?", (time.time(), rid))
                outgoing = {"body": REQUEST_MARK + "\n" + row["body"]}
                if claim:
                    outgoing["title"] = title
                found = gh("POST", path, outgoing)
            if found.get("user", {}).get("id") != owner or message(found.get("body"), REQUEST_MARK) != data:
                raise ClientError("公式リポジトリで、自分の送信記録を確認できません。")
            issue = found["number"] if claim else row["issue"]
            if type(issue) is not int or issue < 1:
                raise ClientError("受け付けた Issue 番号が無効です。")
            if claim:
                db.execute("UPDATE batches SET issue=? WHERE id=?", (issue, row["batch"]))
            db.execute("UPDATE requests SET posted=1 WHERE id=?", (rid,))
        except (*HANDLED, KeyboardInterrupt) as exc:
            # Keep the send timestamp even when gh did not receive the successful response.
            error = exc
    if error:
        raise error
    return issue


def exchange(db, rid, owner, login):
    row = db.execute("SELECT kind,body,posted,reply FROM requests WHERE id=?", (rid,)).fetchone()
    if row["reply"]:
        answer = json.loads(row["reply"])
    else:
        issue = github_request(db, rid, owner, login)
        url = f"https://github.com/{REPOSITORY}/issues/{issue}"
        emit({"state": "waiting", "kind": row["kind"], "request_id": rid, "issue": url})
        deadline = time.monotonic() + WAIT_SECONDS
        polls = 0
        while True:
            local_mode(db, allow_paused=True)
            polls += 1
            answer = None
            for item in pages(f"{ISSUES}/{issue}/comments"):
                if item.get("user", {}).get("id") != BOT_ID:
                    continue
                candidate = message(item.get("body"), REPLY_MARK)
                if candidate and candidate.get("id") == rid and candidate.get("kind") == row["kind"]:
                    answer = candidate
                    break
            if answer is None and (polls % 6 == 0 or (polls == 1 and row["posted"])):
                # The official ledger commit can succeed even if Actions fails to post its reply comment.
                record = gh("GET", CONTENTS + f"requests/{issue}/{owner}/{rid}.json?ref=participation-ledger")
                if record is not None:
                    candidate = record.get("reply")
                    if (record.get("fingerprint") != sha(json.loads(row["body"])) or not isinstance(candidate, dict)
                            or type(candidate.get("v")) is not int or candidate["v"] != 2
                            or candidate.get("id") != rid or candidate.get("kind") != row["kind"]):
                        raise ClientError("公式台帳の返信と、保存した要求の識別子または SHA-256 が一致しません。")
                    answer = candidate
            if answer is not None:
                db.execute("UPDATE requests SET reply=? WHERE id=?", (canonical(answer), rid))
                break
            if time.monotonic() >= deadline:
                raise ClientError("GitHub Actions の受付を待っています。同じコマンドで続きから確認できます。")
            time.sleep(POLL_SECONDS)
    if "error" in answer:
        raise OfficialError(answer["error"])
    return answer


def write_json(path, obj):
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix="." + path.name + "-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as out:
            json.dump(obj, out, ensure_ascii=False, indent=2)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def load_object(path):
    with Path(path).open("rb") as source:
        raw = source.read(128 * 1024 + 1)
    if len(raw) > 128 * 1024:
        raise ClientError("入力 JSON は 128 KiB 以下にしてください。")
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        raise ClientError("入力ファイルを JSON として読めません。") from None
    if not isinstance(data, dict):
        raise ClientError("入力 JSON の最上位にはオブジェクトが必要です。")
    return data


def load_settings(path):
    settings = load_object(path)
    if set(settings) - SETTINGS_KEYS or settings.get("provider") not in {"ollama", "openrouter"}:
        raise ClientError("推論設定のキーまたは provider を確認してください。APIキーは環境変数で指定します。")
    if settings["provider"] == "ollama" and set(settings) != {"provider"}:
        raise ClientError("ollama の設定には provider だけを記載してください。")
    return settings


def emit(value):
    # UTF-8 console streams are not guaranteed on older Windows installations.
    line = json.dumps(value, ensure_ascii=False)
    try:
        print(line, flush=True)
    except UnicodeEncodeError:
        print(json.dumps(value, ensure_ascii=True), flush=True)


def problem(exc):
    if isinstance(exc, (ClientError, gateway.GatewayError)):
        return str(exc)
    if isinstance(exc, gpu.GPUUnavailable):
        return "OpenCL GPU で計算できませんでした。GPU 環境を確認して同じコマンドで再開してください。"
    if isinstance(exc, OSError):
        return "ファイルまたは端末環境を利用できません。保存先と入力ファイルを確認してください。"
    return "端末の保存データまたは応答形式を確認できません。"


HANDLED = (ClientError, gateway.GatewayError, gpu.GPUUnavailable, OSError, sqlite3.Error, KeyError, ValueError, TypeError)


def load_jobs(db, bid):
    return db.execute("SELECT * FROM jobs WHERE batch=? ORDER BY rowid", (bid,)).fetchall()


def remember_claim(db, bid, jobs, version, projects, use_gpu):
    if not isinstance(jobs, list) or len(jobs) > len(projects):
        raise ClientError("公式受付の割当件数を確認できません。")
    seen = set()
    with transaction(db):
        for unit in jobs:
            project, seed = unit["project"], unit["seed"]
            if project not in projects or project in seen or not tasks.valid_seed(project, seed):
                raise ClientError("公式受付の案件または seed が指定範囲と異なります。")
            if (unit.get("state") != "leased" or type(unit.get("generation")) is not int or unit["generation"] < 1
                    or type(unit.get("expires")) is not int or unit["expires"] < 1
                    or unit.get("backend") != ("gpu" if use_gpu and project == "neurocore" else "cpu")
                    or unit.get("work_unit_id") != f"{version}/{project}/{seed}"):
                raise ClientError("公式受付の割当と計算条件が一致しません。")
            seen.add(project)
            public = {k: unit[k] for k in ("project", "seed", "generation", "work_unit_id", "backend", "expires", "state")}
            db.execute("INSERT OR IGNORE INTO jobs(batch,project,lease) VALUES(?,?,?)", (bid, project, canonical(public)))
    return seen


def calculate(db, bid, version):
    failed = False
    for job in load_jobs(db, bid):
        if job["computed"]:
            continue
        unit = json.loads(job["lease"])
        try:
            local_mode(db, allow_paused=True)
            result = gpu.solve_gpu(unit["seed"]) if unit["backend"] == "gpu" else tasks.solve(job["project"], unit["seed"])
            digest = sha({"version": version, "project": job["project"], "seed": unit["seed"], "result": result})
            db.execute("UPDATE jobs SET computed=?,problem=NULL WHERE batch=? AND project=?",
                       (canonical({"digest": digest, "result": result}), bid, job["project"]))
        except HANDLED as exc:
            failed = True
            db.execute("UPDATE jobs SET problem=? WHERE batch=? AND project=?", (problem(exc), bid, job["project"]))
            emit({"project": job["project"], "state": "error", "reason": problem(exc)})
    return failed


def queue_items(db, bid, kind):
    """Reserve the exact items and UUID together before publishing a comment."""
    with transaction(db):
        items, projects = [], []
        for job in load_jobs(db, bid):
            if kind == "results" and job["computed"] and not job["result_request"]:
                unit = json.loads(job["lease"])
                items.append({**{k: unit[k] for k in ("project", "seed", "generation")},
                              "digest": json.loads(job["computed"])["digest"]})
            elif kind == "notes" and job["envelope"] and not job["notes_request"]:
                items.append({"receipt_id": job["receipt_id"], "envelope": json.loads(job["envelope"])})
            else:
                continue
            projects.append(job["project"])
        if items:
            rid = str(uuid4())
            record_request(db, rid, bid, kind, {"items": items})
            column = "result_request" if kind == "results" else "notes_request"
            db.executemany(f"UPDATE jobs SET {column}=? WHERE batch=? AND project=?", [(rid, bid, p) for p in projects])


def save_reply(db, rid, kind, reply):
    column = "result_request" if kind == "results" else "notes_request"
    jobs = db.execute(f"SELECT * FROM jobs WHERE {column}=?", (rid,)).fetchall()
    field, index = ("receipts", "project") if kind == "results" else ("notes", "receipt_id")
    entries = reply.get(field)
    if not isinstance(entries, list):
        raise ClientError("公式受付の一覧を確認できません。")
    records = {v[index]: v for v in entries}
    if len(records) != len(entries) or set(records) != {j[index] for j in jobs}:
        raise ClientError("送信した項目と公式の受付一覧が一致しません。")
    with transaction(db):
        for job in jobs:
            unit = records[job[index]]
            key = (job["batch"], job["project"])
            if kind == "notes":
                if (unit.get("state") != "pending" or not isinstance(unit.get("note_id"), str)
                        or not re.fullmatch(UUID_PATTERN, unit["note_id"])):
                    raise ClientError("暗号化した提案の受付番号を確認できません。")
                db.execute("UPDATE jobs SET note_id=?,problem=NULL WHERE batch=? AND project=?", (unit["note_id"], *key))
                db.execute("INSERT OR IGNORE INTO reviews VALUES(?,'pending')", (unit["note_id"],))
            else:
                lease, local = json.loads(job["lease"]), json.loads(job["computed"])
                if (any(unit.get(k) != lease[k] for k in ("project", "seed", "generation", "backend", "work_unit_id"))
                        or unit.get("state") != "accepted" or type(unit.get("receipt_id")) is not str
                        or not re.fullmatch(UUID_PATTERN, unit["receipt_id"])
                        or unit.get("digest") != local["digest"] or canonical(unit.get("result")) != canonical(local["result"])):
                    raise ClientError("公式の検算結果と端末の計算結果が一致しません。")
                public = {k: unit[k] for k in ("project", "seed", "generation", "backend", "work_unit_id",
                                                "state", "receipt_id", "digest", "result")}
                db.execute("UPDATE jobs SET receipt_id=?,accepted=?,problem=NULL WHERE batch=? AND project=?",
                           (unit["receipt_id"], canonical(public), *key))


def deliver(db, bid, kind, owner, login):
    queue_items(db, bid, kind)
    column, completed = ("result_request", "receipt_id") if kind == "results" else ("notes_request", "note_id")
    item_errors = {"independent_check_failed", "lease_expired", "stale_generation", "different_note_already_received",
                   "unknown_receipt", "invalid_envelope"}
    while True:
        current = db.execute(f"SELECT {column} FROM jobs WHERE batch=? AND {column} IS NOT NULL AND {completed} IS NULL "
                             f"AND {column} NOT IN (SELECT request_id FROM rejected_items) LIMIT 1", (bid,)).fetchone()
        if current is None:
            break
        rid = current[0]
        try:
            save_reply(db, rid, kind, exchange(db, rid, owner, login))
        except OfficialError as exc:
            if exc.code not in item_errors:
                raise
            # The ledger checks a whole comment atomically. Split a rejected batch so a bad
            # digest or expired allocation does not discard its valid siblings.
            with transaction(db):
                jobs = db.execute(f"SELECT project,receipt_id FROM jobs WHERE {column}=?", (rid,)).fetchall()
                if not jobs:
                    continue  # another invocation already split this request
                if len(jobs) == 1:
                    db.execute("INSERT OR IGNORE INTO rejected_items VALUES(?,?)", (rid, exc.code))
                    db.execute("UPDATE jobs SET problem=? WHERE batch=? AND project=?",
                               (problem(exc), bid, jobs[0]["project"]))
                    emit({"project": jobs[0]["project"], "state": "error", "reason": problem(exc)})
                    continue
                original = json.loads(db.execute("SELECT body FROM requests WHERE id=?", (rid,)).fetchone()[0])["items"]
                match = "project" if kind == "results" else "receipt_id"
                by_key = {item[match]: item for item in original}
                middle = len(jobs) // 2
                for part in (jobs[:middle], jobs[middle:]):
                    new_id = str(uuid4())
                    record_request(db, new_id, bid, kind, {"items": [by_key[j[match]] for j in part]})
                    db.executemany(f"UPDATE jobs SET {column}=? WHERE batch=? AND project=?",
                                   [(new_id, bid, j["project"]) for j in part])
    return db.execute(f"SELECT 1 FROM jobs JOIN rejected_items ON {column}=request_id WHERE batch=? LIMIT 1",
                      (bid,)).fetchone() is not None


def packet(job, batch, cards):
    data = json.loads(job["accepted"])
    fields = ("source", "locator", "work_ja", "work_en", "prompt_ja", "prompt_en", "acceptance_ja", "acceptance_en")
    return {**data, "receipt": data["receipt_id"], "version": batch["version"],
            "issue": f"https://github.com/{REPOSITORY}/issues/{batch['issue']}",
            **{k: cards[job["project"]][k] for k in fields}}


def export_packets(db, root, cards, bid):
    with transaction(db):
        batch = db.execute("SELECT * FROM batches WHERE id=?", (bid,)).fetchone()
        packets = {j["project"]: packet(j, batch, cards) for j in load_jobs(db, bid) if j["accepted"]}
        template = {p: {"locator": unit["locator"], "observation": "", "next_check": ""} for p, unit in packets.items()}
        archive = root / "rounds" / bid
        archive.mkdir(mode=0o700, parents=True, exist_ok=True)
        places = [archive]
        if db.execute("SELECT current_id FROM local").fetchone()[0] == bid:
            places.append(root)
        for folder in places:
            write_json(folder / "packets.json", packets)
            write_json(folder / "notes-template.json", template)
    return packets


def original_note(candidate, locator):
    fields = {"locator", "observation", "next_check"}
    if not isinstance(candidate, dict) or set(candidate) != fields or candidate.get("locator") != locator:
        raise ClientError("提案には課題と同じ locator、observation、next_check が必要です。")
    for field in ("observation", "next_check"):
        text = candidate[field]
        if (not isinstance(text, str) or not 10 <= len(text.strip()) <= 600
                or re.search(r"[\x00-\x08\x0b-\x1f]|https?://|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[A-Za-z0-9_-]{12,}", text, re.I)):
            raise ClientError("観察と次の検証には URL・鍵・制御文字を含まない独自の文章を各10〜600字で記入してください。")
    return {k: candidate[k].strip() for k in fields}


def seal_note(root, note):
    package = files("participation")
    key = json.loads(package.joinpath("review-key.json").read_text(encoding="utf-8"))
    if key.get("kty") != "RSA" or "d" in key or not isinstance(key.get("kid"), str):
        raise ClientError("同梱された審査用公開鍵を確認できません。")
    with tempfile.TemporaryDirectory(dir=root) as folder:
        # zipimport resources cannot be passed to Node as filesystem paths.
        script = Path(folder) / "seal.mjs"
        script.write_bytes(package.joinpath("seal.mjs").read_bytes())
        environment = os.environ.copy()
        environment.pop("NODE_OPTIONS", None)
        try:
            run = subprocess.run(["node", str(script.resolve())], input=canonical({"key": key, "note": note}).encode(),
                                 capture_output=True, timeout=20, env=environment)
        except (OSError, subprocess.TimeoutExpired):
            raise ClientError("提案を暗号化するため、Node.js 18 以降を確認してください。") from None
    if run.returncode:
        raise ClientError("提案の暗号化に失敗しました。Node.js 18 以降と公開鍵を確認してください。")
    try:
        data = json.loads(run.stdout)
        valid = (set(data) == {"v", "kid", "ek", "iv", "ct", "commitment"} and type(data["v"]) is int and data["v"] == 1
                 and data["kid"] == key["kid"] and re.fullmatch(r"[A-Za-z0-9_-]{512}", data["ek"])
                 and re.fullmatch(r"[A-Za-z0-9_-]{16}", data["iv"]) and re.fullmatch(r"[A-Za-z0-9_-]{23,16000}", data["ct"])
                 and re.fullmatch(r"[0-9a-f]{64}", data["commitment"]))
    except (TypeError, ValueError, KeyError, UnicodeError):
        valid = False
    if not valid:
        raise ClientError("暗号化された提案の形式を確認できません。")
    return data


def prepare_note(db, root, owner, project, job, candidate, card, *, specific_round=False):
    note = original_note(candidate, card["locator"])
    fingerprint = sha(note)
    with transaction(db):
        # A retry of the same file after another join belongs to the original receipt.
        prior = db.execute("SELECT j.* FROM jobs j JOIN batches b ON b.id=j.batch "
                           "WHERE b.owner=? AND j.project=? AND j.fingerprint=? ORDER BY j.rowid DESC LIMIT 1",
                           (owner, project, fingerprint)).fetchone()
        if prior:
            if specific_round and (job is None or prior["receipt_id"] != job["receipt_id"]):
                raise ClientError("同じ内容の提案は別の巡回で受け付けています。対象のケースに固有の提案を記入してください。")
            return prior["batch"]
        if job is None:
            raise ClientError("現在の課題ファイルに対応する自分の受付番号がありません。")
        locked = db.execute("SELECT fingerprint FROM jobs WHERE receipt_id=?", (job["receipt_id"],)).fetchone()
        if locked["fingerprint"]:
            raise ClientError("この受付番号への別の提案が既に保存されています。")
        envelope = seal_note(root, note)
        db.execute("UPDATE jobs SET fingerprint=?,envelope=? WHERE receipt_id=?",
                   (fingerprint, canonical(envelope), job["receipt_id"]))
    return job["batch"]


def note_receipts(db, bid):
    return [dict(r) for r in db.execute("SELECT j.project,j.receipt_id,j.note_id,COALESCE(r.state,'pending') AS state "
            "FROM jobs j LEFT JOIN reviews r ON j.note_id=r.note_id WHERE j.batch=? AND j.note_id IS NOT NULL", (bid,))]


def refresh_reviews(db):
    pending = db.execute("SELECT j.note_id,j.receipt_id,j.project FROM jobs j LEFT JOIN reviews r ON j.note_id=r.note_id "
                         "WHERE j.note_id IS NOT NULL AND COALESCE(r.state,'pending') IN ('pending','adopted')").fetchall()
    if not pending:
        return
    snapshot = gh("GET", LEDGER_STATE)
    if not isinstance(snapshot, dict) or not isinstance(snapshot.get("notes"), dict):
        raise ClientError("公式台帳の編集状態を取得できません。保存済みの状態を表示します。")
    updates = []
    for job in pending:
        note = snapshot["notes"].get(job["note_id"])
        if note is None:
            continue
        if (any(note.get(k) != job[k] for k in ("project", "receipt_id", "note_id"))
                or note.get("state") not in {"pending", "adopted", "declined", "published"}):
            raise ClientError("公式台帳の審査状態と保存した受付番号が一致しません。")
        updates.append((job["note_id"], note["state"]))
    with transaction(db):
        db.executemany("INSERT INTO reviews VALUES(?,?) ON CONFLICT(note_id) DO UPDATE SET state=excluded.state "
                       "WHERE reviews.state='pending' OR (reviews.state='adopted' AND excluded.state='published')", updates)


def run_round(db, root, cards, bid, owner, login, settings):
    batch = db.execute("SELECT projects,version,gpu FROM batches WHERE id=?", (bid,)).fetchone()
    projects = json.loads(batch["projects"])
    failed, rejected = False, False
    try:
        claim = exchange(db, bid, owner, login)
        assigned = remember_claim(db, bid, claim["jobs"], batch["version"], projects, bool(batch["gpu"]))
        for project in projects:
            if project not in assigned:
                emit({"project": project, "state": "no_work", "reason": "現在、取得可能な仕事がありません。"})
        failed = calculate(db, bid, batch["version"])
        rejected = deliver(db, bid, "results", owner, login)
        units = export_packets(db, root, cards, bid)
        for unit in units.values():
            emit({k: unit[k] for k in ("project", "seed", "backend", "state", "receipt_id", "receipt", "digest", "result")})
        if settings is not None:
            batches = {bid}
            for job in load_jobs(db, bid):
                if not job["accepted"] or job["envelope"]:
                    continue
                try:
                    local_mode(db, allow_paused=True)
                    note = gateway.run_gateway(units[job["project"]], root, settings)
                    batches.add(prepare_note(db, root, owner, job["project"], job, note, cards[job["project"]]))
                except HANDLED as exc:
                    failed = True
                    emit({"project": job["project"], "state": "error", "reason": problem(exc)})
            for notes_batch in batches:
                rejected = deliver(db, notes_batch, "notes", owner, login) or rejected
                for entry in note_receipts(db, notes_batch):
                    emit(entry)
        db.execute("UPDATE batches SET problem=NULL WHERE id=?", (bid,))
        if not failed:
            db.execute("UPDATE batches SET finished=COALESCE(finished,?) WHERE id=?", (time.time_ns(), bid))
    except HANDLED as exc:
        failed = True
        final = isinstance(exc, OfficialError)
        db.execute("UPDATE batches SET problem=?,finished=CASE WHEN ? THEN ? ELSE finished END WHERE id=?",
                   (problem(exc), final, time.time_ns(), bid))
        emit({"batch": bid, "state": "error", "reason": problem(exc)})
    packets = export_packets(db, root, cards, bid)
    emit({"round_id": bid, "packets": str(root / "packets.json"), "notes_template": str(root / "notes-template.json"),
          "round_packets": str(root / "rounds" / bid / "packets.json")})
    return failed or rejected, packets


def join(db, root, args, cat, cards, started):
    slug = ALIASES.get(args.project, args.project)
    # A retired task keeps its packets and its proposal route, but is never requested again.
    offered = [p for p, card in cards.items() if not card.get("retired")]
    projects = offered if slug == "all" else [slug]
    if any(p not in offered for p in projects) or (args.gpu and "neurocore" not in projects):
        raise ClientError("対象の project slug を確認してください。GPU の対象は neurocore です。")
    if any(n is not None and n < 1 for n in (args.rounds, args.minutes)):
        raise ClientError("--rounds と --minutes は1以上の整数で指定してください。")
    deadline = time.monotonic_ns() + 60_000_000_000 * args.minutes if args.minutes is not None else None
    limit = args.rounds
    if limit is None and not args.until_idle and deadline is None:
        limit = 1
    settings = load_settings(args.gateway) if args.gateway else None
    local_mode(db)
    owner, login = account()
    accepted = dict.fromkeys(projects, 0)
    rounds = 0
    while True:
        mode = db.execute("SELECT mode FROM local").fetchone()[0]
        if mode != "active":
            reason = mode
            break
        if deadline is not None and time.monotonic_ns() >= deadline:
            reason = "time_limit"
            break
        bid = begin_batch(db, owner, projects, cat["version"], args.gpu, started)
        failed, packets = run_round(db, root, cards, bid, owner, login, settings)
        for project in packets:
            accepted[project] += 1
        if packets:
            rounds += 1
            if args.agent:
                emit({"agent": "この巡回の出典を読み、追加の根拠や検証案がある場合は暗号化して提出してください。",
                      "round_id": bid, "submit": f"python mindupload.pyz submit --round {bid} --notes notes.json"})
        if failed:
            reason = "error"
            break
        if not packets:
            reason = "no_work"
            break
        if limit is not None and rounds >= limit:
            reason = "round_limit"
            break
        # begin_batch coalesces overlapping invocations. The next round must
        # start after this one's completion so it can claim a fresh issue.
        started = time.time_ns()
    emit({"state": "session_finished", "reason": reason, "rounds": rounds, "accepted_by_project": accepted})
    return int(reason == "error")


def submit(db, root, args, cards):
    local_mode(db, allow_paused=True)
    notes = load_object(args.notes)
    owner, login = account()
    with transaction(db):
        if args.round is not None:
            if not re.fullmatch(UUID_PATTERN, args.round) or not db.execute(
                    "SELECT 1 FROM batches WHERE id=? AND owner=?", (args.round, owner)).fetchone():
                raise ClientError("指定した巡回IDをこの端末とアカウントで確認できません。")
            receipts = {j["project"]: j["receipt_id"] for j in load_jobs(db, args.round) if j["receipt_id"]}
        else:
            current = load_object(root / "packets.json") if (root / "packets.json").is_file() else {}
            receipts = {p: packet.get("receipt_id") for p, packet in current.items()}
    failed, batches = False, set()
    for slug, candidate in notes.items():
        project = ALIASES.get(slug, slug)
        try:
            if project not in cards:
                raise ClientError("課題一覧にない project slug です。")
            if isinstance(candidate, dict) and candidate.get("observation") == candidate.get("next_check") == "":
                emit({"project": project, "state": "blank"})
                continue
            receipt = receipts.get(project)
            job = db.execute("SELECT j.* FROM jobs j JOIN batches b ON j.batch=b.id WHERE b.owner=? AND j.project=? "
                             "AND j.receipt_id=?", (owner, project, receipt)).fetchone()
            batches.add(prepare_note(db, root, owner, project, job, candidate, cards[project], specific_round=bool(args.round)))
        except HANDLED as exc:
            failed = True
            emit({"project": project if project in cards else "unknown", "state": "error", "reason": problem(exc)})
    for bid in batches:
        try:
            failed = deliver(db, bid, "notes", owner, login) or failed
            for entry in note_receipts(db, bid):
                emit(entry)
        except HANDLED as exc:
            failed = True
            emit({"batch": bid, "state": "error", "reason": problem(exc)})
    return int(failed)


def control(db, root, command):
    if command == "status":
        local = db.execute("SELECT * FROM local").fetchone()
        info = {"mode": local["mode"], "reason": MODE_REASON.get(local["mode"], ""), "receipts": [], "editorial": [],
                "pending": [], "problems": []}
        if local["mode"] != "revoked":
            try:
                refresh_reviews(db)
            except HANDLED as exc:
                info["problems"].append({"state": "last_known_review", "reason": problem(exc)})
        for batch in db.execute("SELECT * FROM batches ORDER BY rowid DESC"):
            url = f"https://github.com/{REPOSITORY}/issues/{batch['issue']}" if batch["issue"] else None
            if not batch["finished"]:
                info["pending"].append({"batch": batch["id"], "projects": json.loads(batch["projects"]), "issue": url})
            if batch["problem"]:
                info["problems"].append({"batch": batch["id"], "reason": batch["problem"]})
            for job in load_jobs(db, batch["id"]):
                if job["receipt_id"]:
                    info["receipts"].append({"project": job["project"], "receipt_id": job["receipt_id"], "issue": url})
                if job["problem"]:
                    info["problems"].append({"project": job["project"], "reason": job["problem"]})
            info["editorial"].extend(note_receipts(db, batch["id"]))
        info["budget"] = (gateway.budget_status(root) if (root / "llm-budget.sqlite3").is_file() else
                          {"day_committed_usd": "0.000000", "month_committed_usd": "0.000000", "unresolved_requests": 0})
        emit(info)
    else:
        mode = {"pause":"paused", "stop":"stopped", "resume":"active", "revoke":"revoked"}[command]
        with transaction(db):
            if db.execute("SELECT mode FROM local").fetchone()[0] == "revoked" and mode != "revoked":
                raise ClientError(MODE_REASON["revoked"])
            db.execute("UPDATE local SET mode=?", (mode,))
            if mode in {"stopped", "revoked"}:
                db.execute("UPDATE batches SET finished=? WHERE finished IS NULL", (time.time_ns(),))
        emit({"mode": mode, "reason": MODE_REASON.get(mode, "")})
    return 0


def main(argv=None):
    started = time.time_ns()
    parser = argparse.ArgumentParser(description="マインドアップロードの公開研究課題に参加します。")
    sub = parser.add_subparsers(dest="command", required=True)
    start = sub.add_parser("join", help="選んだ案件を順に計算して、検算を受けます。")
    start.add_argument("project", help="all または project slug")
    start.add_argument("--until-idle", action="store_true", help="選択した全案件で割当が空になるまで巡回します。")
    start.add_argument("--rounds", type=int, metavar="N", help="この実行で新しい巡回を始める回数の上限です。")
    start.add_argument("--minutes", type=int, metavar="N", help="新しい巡回を始める時間の上限（分）です。開始済みの巡回は完了します。")
    start.add_argument("--gpu", action="store_true", help="NeuroCore の計算に OpenCL GPU を使います。")
    llm = start.add_mutually_exclusive_group()
    llm.add_argument("--agent", action="store_true", help="受付済みの課題から独自の提案を作る際の入力を保存します。")
    llm.add_argument("--gateway", metavar="SETTINGS.json", help="選択した推論サービスで提案を作成し、提出します。")
    proposal = sub.add_parser("submit", help="検算済みの課題への提案を提出します。")
    proposal.add_argument("--notes", required=True)
    proposal.add_argument("--round", metavar="ID", help="保存した巡回IDの課題に提案します。省略時は現在の課題が対象です。")
    for action in ("status", "pause", "stop", "resume", "revoke"):
        sub.add_parser(action)
    task = sub.add_parser("challenge", help="分解して解く公開課題を一覧・確認・提出します。")
    task.add_argument("action", choices=("list", "check", "submit"))
    task.add_argument("--open", action="store_true", help="一覧に公開台帳で受付中の課題だけを表示します。")
    task.add_argument("challenge", nargs="?", help="課題ID（例：leanneuro-parity-8）")
    task.add_argument("class_id", nargs="?", metavar="class", help="まだ区別できない状態のクラス（例：r）")
    task.add_argument("mask", nargs="?", type=int, help="観測のマスク（整数）")
    args = parser.parse_args(argv)
    if args.command == "challenge" and args.open and args.action != "list":
        parser.error("--open は challenge list で指定してください。")
    root = Path(os.getenv("MINDUPLOAD_HOME") or ".mindupload").expanduser()
    try:
        if args.command == "challenge":
            from . import challenge
            return challenge.run(args)
        cat = catalogue()
        cards = {c["id"]: c for c in cat["projects"]}
        with closing(open_state(root)) as db:
            if args.command == "join":
                return join(db, root, args, cat, cards, started)
            if args.command == "submit":
                return submit(db, root, args, cards)
            return control(db, root, args.command)
    except HANDLED as exc:
        emit({"state": "error", "reason": problem(exc)})
        return 1
    except KeyboardInterrupt:
        emit({"state": "interrupted", "reason": "同じ参加フォルダーで再開できます。保存済みの受付番号は status で確認できます。"})
        return 130


if __name__ == "__main__":
    raise SystemExit(main())

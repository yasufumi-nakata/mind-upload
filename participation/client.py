"""One-shot participant CLI. Only public synthetic results go to the fixed intake API."""

import argparse
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import closing, contextmanager
from functools import lru_cache
import hashlib
import http.client
import json
import os
from pathlib import Path
import pkgutil
import re
import secrets
import sqlite3
import tempfile
import time

from . import gateway, gpu, tasks


API_HOST = "mind-upload-work.yasufumi-nakata.chatgpt.site"
ALIASES = {"neuroscience-unresolved-issues": "unsolved"}
ROUTES = {"device", "mine", "status", "lease", "heartbeat", "result", "note", "pause", "stop", "resume", "revoke"}
HEARTBEAT_SECONDS = 60
MODE_REASON = {
    "paused": "新規取得を休止しています。resume で再開できます。",
    "stopped": "実行を停止し、未提出の割当を返却しました。resume で再開できます。",
    "revoked": "この端末の登録は失効しています。",
}
SETTINGS_KEYS = {"provider", "allow_paid", "dedicated_prepaid_key", "per_request_usd", "daily_usd", "monthly_usd"}


class ClientError(RuntimeError):
    pass


class ApiError(ClientError):
    def __init__(self, status, code):
        self.status, self.code = status, code
        super().__init__(f"受付から HTTP {status} ({code}) が返りました。")


def catalogue():
    # A namespace package is possible in a source checkout; the zipapp ships a package.
    try:
        data = pkgutil.get_data(__package__, "catalog.json")
    except (FileNotFoundError, OSError):
        data = None
    if data is None:
        data = Path(__file__).with_name("catalog.json").read_bytes()
    return json.loads(data)


def api(route, token=None, body=None):
    if route not in ROUTES:
        raise ValueError("unknown intake route")
    headers = {"Accept": "application/json", "User-Agent": "mind-upload-participant/1"}
    if token is not None:
        headers["Authorization"] = "Bearer " + token
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    # A direct fixed-host TLS connection never follows a redirect or forwards its bearer token.
    conn = http.client.HTTPSConnection(API_HOST, timeout=20)
    try:
        conn.request("GET" if body is None else "POST", "/v1/" + route, payload, headers)
        response = conn.getresponse()
        if 300 <= response.status < 400:
            raise ApiError(response.status, "redirect_refused")
        raw = response.read(1_048_577)
        if len(raw) > 1_048_576:
            raise ClientError("受付の応答が上限を超えました。")
        try:
            data = json.loads(raw)
        except (ValueError, UnicodeError):
            data = None
        if response.status != 200:
            code = data.get("error") if isinstance(data, dict) else None
            if not isinstance(code, str) or not re.fullmatch(r"[a-z][a-z_]{1,55}", code):
                code = "intake_error"
            raise ApiError(response.status, code)
        if not isinstance(data, dict):
            raise ClientError("受付の応答形式を確認できません。")
        return data
    except (OSError, http.client.HTTPException):
        raise ClientError("受付との通信を完了できませんでした。同じコマンドで再開できます。") from None
    finally:
        conn.close()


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
        raise ClientError("MINDUPLOAD_HOME には端末用の専用フォルダーを指定してください。")
    if root.is_dir() and not (root / "journal.sqlite3").exists():
        known = {"journal.sqlite3", "journal.sqlite3-journal", "llm-budget.sqlite3", "packets.json", "notes-template.json"}
        if any(p.name not in known for p in root.iterdir()):
            raise ClientError("この保存先には別のファイルがあります。端末用の専用フォルダーを指定してください。")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    protect(root, directory=True)
    path = root / "journal.sqlite3"
    if path.is_symlink():
        raise ClientError("端末ジャーナルのパスを確認してください。")
    fd = os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
    os.close(fd)
    protect(path)
    # A chosen state directory can also be inside an unrelated Git checkout.
    # Keep the device journal and the participant's drafts out of its staging area.
    try:
        with (root / ".gitignore").open("x", encoding="utf-8") as exclusions:
            exclusions.write("*\n")
    except FileExistsError:
        pass
    db = sqlite3.connect(path, isolation_level=None, timeout=20)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS device(singleton INTEGER PRIMARY KEY, token TEXT NOT NULL, mode TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rounds(id INTEGER PRIMARY KEY, selection TEXT NOT NULL, finished INTEGER);
        CREATE TABLE IF NOT EXISTS current_round(singleton INTEGER PRIMARY KEY, id INTEGER NOT NULL, started INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS jobs(
            request_id TEXT PRIMARY KEY, project TEXT NOT NULL, version TEXT NOT NULL, backend TEXT NOT NULL,
            state TEXT NOT NULL DEFAULT 'pending', finished INTEGER, receipt TEXT UNIQUE, accepted TEXT,
            note TEXT, review TEXT, problem TEXT);
        CREATE TABLE IF NOT EXISTS members(
            round_id INTEGER NOT NULL, project TEXT NOT NULL, request_id TEXT NOT NULL, PRIMARY KEY(round_id,project));
        CREATE INDEX IF NOT EXISTS by_project ON jobs(project,version);
    """)
    return db


def get_token(db, *, create=False):
    with transaction(db):
        row = db.execute("SELECT token,mode FROM device WHERE singleton=1").fetchone()
        if row:
            return row["token"], row["mode"]
        if create:
            token = secrets.token_urlsafe(32)
            db.execute("INSERT INTO device VALUES(1,?,'unregistered')", (token,))
            return token, "unregistered"
        return None, "unregistered"


def prepare_round(db, version, projects, use_gpu, started):
    # Reserve all request IDs before the first network call. Overlapping commands
    # share pending jobs, even for a single-project selection overlapping "all".
    selection = ",".join(projects)
    with transaction(db):
        current = db.execute(
            "SELECT id FROM rounds WHERE selection=? AND (finished IS NULL OR finished>=?) ORDER BY id DESC LIMIT 1",
            (version + "/" + selection, started)).fetchone()
        rid = current["id"] if current else db.execute(
            "INSERT INTO rounds(selection) VALUES(?)", (version + "/" + selection,)).lastrowid
        db.execute("INSERT INTO current_round VALUES(1,?,?) ON CONFLICT(singleton) DO UPDATE SET "
                   "id=excluded.id,started=excluded.started WHERE excluded.started>=current_round.started", (rid, started))
        if current:
            return rid
        for project in projects:
            found = db.execute(
                "SELECT request_id FROM jobs WHERE project=? AND version=? AND (state='pending' OR finished>=?) "
                "ORDER BY rowid DESC LIMIT 1", (project, version, started)).fetchone()
            request_id = found["request_id"] if found else secrets.token_hex(16)
            if not found:
                backend = "gpu" if use_gpu and project == "neurocore" else "cpu"
                db.execute("INSERT INTO jobs(request_id,project,version,backend) VALUES(?,?,?,?)",
                           (request_id, project, version, backend))
            db.execute("INSERT INTO members VALUES(?,?,?)", (rid, project, request_id))
        return rid


def round_jobs(db, rid):
    return db.execute("SELECT j.* FROM members m JOIN jobs j USING(request_id) WHERE m.round_id=? "
                      "ORDER BY m.rowid", (rid,)).fetchall()


def packet(job, cards):
    unit = json.loads(job["accepted"])
    card = cards[job["project"]]
    return {"version": job["version"], **unit, **{k: card[k] for k in (
        "source", "locator", "work_ja", "work_en", "prompt_ja", "prompt_en", "acceptance_ja", "acceptance_en")}}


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


def export_packets(db, root, cards, rid=None):
    # Read and publish one current selection under the same SQLite write lock.
    # The immutable per-round receipt remains queryable locally after the next round.
    with transaction(db):
        view = db.execute("SELECT id FROM current_round WHERE singleton=1").fetchone()
        active = view["id"] if view else None
        if rid is None:
            rid = active
        packets = {j["project"]: packet(j, cards) for j in round_jobs(db, rid) if j["accepted"]}
        template = {p: {"locator": data["locator"], "observation": "", "next_check": ""} for p, data in packets.items()}
        if rid is not None:
            archive = root / "rounds" / str(rid)
            archive.mkdir(mode=0o700, parents=True, exist_ok=True)
            write_json(archive / "packets.json", packets)
            write_json(archive / "notes-template.json", template)
        if rid == active:
            write_json(root / "packets.json", packets)
            write_json(root / "notes-template.json", template)
    return packets


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def check_unit(unit, job):
    seed = unit.get("seed")
    if (unit.get("project") != job["project"] or type(seed) is not int or not 0 <= seed <= 255
            or type(unit.get("generation")) is not int or unit["generation"] < 1
            or unit.get("backend") != job["backend"]
            or unit.get("version", job["version"]) != job["version"]
            or unit.get("work_unit_id") != f"{job['version']}/{job['project']}/{seed}"):
        raise ClientError("受付の割当と、この端末に保存した計算条件が一致しません。")


def solve_lease(token, job, body):
    with ThreadPoolExecutor(max_workers=1) as executor:
        if job["backend"] == "gpu":
            calculation = executor.submit(gpu.solve_gpu, body["seed"])
        else:
            calculation = executor.submit(tasks.solve, job["project"], body["seed"])
        while not wait((calculation,), timeout=HEARTBEAT_SECONDS).done:
            renewal = api("heartbeat", token, body)
            check_unit(renewal, job)
            if (renewal["seed"], renewal["generation"]) != (body["seed"], body["generation"]):
                raise ClientError("受付で同じ割当を延長できませんでした。")
        return calculation.result()


def compute(db, token, job):
    if job["state"] in {"accepted", "no_work"}:
        return
    if job["state"] == "cancelled":
        raise ClientError("この割当は停止操作で返却済みです。")
    project, request_id = job["project"], job["request_id"]
    for attempt in range(2):
        unit = api("lease", token, {"project": project, "request_id": request_id,
                   "backend": job["backend"], "version": job["version"]})
        if unit.get("state") == "no_work" and unit.get("project") == project:
            db.execute("UPDATE jobs SET state='no_work',finished=?,problem=NULL WHERE request_id=? AND state='pending'",
                       (time.time_ns(), request_id))
            return
        check_unit(unit, job)
        if unit.get("state") == "leased":
            body = {k: unit[k] for k in ("project", "seed", "generation")}
            body["version"] = job["version"]
            try:
                result = solve_lease(token, job, body)
                unit = api("result", token, {**body, "result": result})
            except ApiError as exc:
                if exc.code == "stale_generation" and attempt == 0:
                    continue
                raise
            check_unit(unit, job)
            if (unit["seed"], unit["generation"]) != (body["seed"], body["generation"]) or unit.get("result") != result:
                raise ClientError("受付の計算結果が手元の結果と一致しません。")
        if unit.get("state") != "accepted" or not isinstance(unit.get("receipt"), str) or not unit["receipt"]:
            raise ClientError("検算済みの受付番号を確認できません。")
        digest = hashlib.sha256(canonical({"version": job["version"], "project": project, "seed": unit["seed"],
                                          "result": unit.get("result")}).encode("utf-8")).hexdigest()
        if unit.get("digest") != digest:
            raise ClientError("検算済みデータの SHA-256 が一致しません。")
        # Persist only the public result fields. Never store or print arbitrary server payloads.
        saved = {k: unit[k] for k in ("project", "seed", "generation", "backend", "state", "work_unit_id",
                                        "receipt", "digest", "result", "accepted_at")}
        db.execute("UPDATE jobs SET state='accepted',receipt=?,accepted=?,finished=?,problem=NULL WHERE request_id=?",
                   (unit["receipt"], canonical(saved), time.time_ns(), request_id))
        return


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


def submit_note(db, token, job, candidate, cards):
    fields = {"locator", "observation", "next_check"}
    if not isinstance(candidate, dict) or set(candidate) != fields:
        raise ClientError("提案には locator、observation、next_check が必要です。")
    if candidate["locator"] != cards[job["project"]]["locator"]:
        raise ClientError("提案の出典箇所が課題と一致しません。")
    for key in ("observation", "next_check"):
        value = candidate[key]
        if (not isinstance(value, str) or not 10 <= len(value.strip()) <= 600 or token in value
                or re.search(r"[\x00-\x08\x0b-\x1f]|https?://|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[A-Za-z0-9_-]{12,}", value, re.I)):
            raise ClientError("観察と次の検証には、URL・鍵・制御文字を含まない独自の文章を各10〜600字で記入してください。")
    proposal = {k: candidate[k].strip() for k in fields}
    text = canonical(proposal)
    with transaction(db):
        # Replaying the same notes file after another join must never attach an old note to a new seed.
        prior = db.execute("SELECT * FROM jobs WHERE project=? AND note=? ORDER BY rowid DESC LIMIT 1",
                           (job["project"], text)).fetchone()
        if prior:
            job = prior
        stored = db.execute("SELECT note FROM jobs WHERE request_id=?", (job["request_id"],)).fetchone()[0]
        if stored and stored != text:
            raise ClientError("この受付番号には別の提案が保存されています。status で状態を確認してください。")
        db.execute("UPDATE jobs SET note=? WHERE request_id=?", (text, job["request_id"]))
    reply = api("note", token, {"receipt": job["receipt"], **proposal})
    if reply.get("receipt") != job["receipt"] or reply.get("project") != job["project"] or reply.get("review") not in {
            "pending", "adopted", "declined", "published"}:
        raise ClientError("提案の受付状態を確認できません。")
    db.execute("UPDATE jobs SET review=?,problem=NULL WHERE request_id=?", (reply["review"], job["request_id"]))
    return {"project": job["project"], "receipt": job["receipt"], "review": reply["review"]}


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


def join(db, root, args, cat, cards, started):
    slug = ALIASES.get(args.project, args.project)
    projects = list(cards) if slug == "all" else [slug]
    if any(p not in cards for p in projects) or (args.gpu and "neurocore" not in projects):
        raise ClientError("対象の project slug を確認してください。GPU の対象は neurocore です。")
    settings = load_settings(args.gateway) if args.gateway else None
    token, mode = get_token(db, create=True)
    if mode == "revoked":
        raise ClientError(MODE_REASON[mode])
    rid = prepare_round(db, cat["version"], projects, args.gpu, started)
    try:
        reply = api("device", token, {"projects": projects, "version": cat["version"]})
        if reply.get("registered") is not True or reply.get("version") != cat["version"]:
            raise ClientError("この版での端末登録を確認できません。")
        db.execute("UPDATE device SET mode='active' WHERE mode='unregistered'")
    except HANDLED as exc:
        message = problem(exc)
        for job in round_jobs(db, rid):
            db.execute("UPDATE jobs SET problem=? WHERE request_id=? AND state='pending'", (message, job["request_id"]))
            emit({"project": job["project"], "state": "error", "reason": message})
        return 1

    failed = False
    for job in round_jobs(db, rid):
        project = job["project"]
        try:
            desired = "gpu" if args.gpu and project == "neurocore" else "cpu"
            if job["backend"] != desired:
                raise ClientError(f"既存の割当は {job['backend']} です。同じ設定で再開するか、stop 後に resume してください。")
            compute(db, token, job)
            job = db.execute("SELECT * FROM jobs WHERE request_id=?", (job["request_id"],)).fetchone()
            if not job["accepted"]:
                emit({"project": project, "state": "no_work", "reason": "現在、取得可能な仕事がありません。"})
                continue
            unit = packet(job, cards)
            export_packets(db, root, cards, rid)
            emit({k: unit[k] for k in ("project", "seed", "backend", "state", "receipt", "digest", "result")})
            if settings is not None:
                candidate = json.loads(job["note"]) if job["note"] else gateway.run_gateway(unit, root, settings)
                emit(submit_note(db, token, job, candidate, cards))
        except HANDLED as exc:
            failed = True
            message = problem(exc)
            db.execute("UPDATE jobs SET problem=? WHERE request_id=?", (message, job["request_id"]))
            emit({"project": project, "state": "error", "reason": message})
    export_packets(db, root, cards, rid)
    if not failed:
        db.execute("UPDATE rounds SET finished=COALESCE(finished,?) WHERE id=?", (time.time_ns(), rid))
    emit({"packets": str(root / "packets.json"), "notes_template": str(root / "notes-template.json"),
          "round_packets": str(root / "rounds" / str(rid) / "packets.json")})
    if args.agent:
        emit({"agent": "課題ファイルの出典と結果から独自の観察と次の検証を記入し、"
                       "python mindupload.pyz submit --notes notes.json で提出してください。"})
    return int(failed)


def submit(db, root, args, cards):
    token, mode = get_token(db)
    if not token or mode == "revoked":
        raise ClientError("提出できる端末登録がありません。")
    notes = load_object(args.notes)
    packets_path = root / "packets.json"
    with transaction(db):
        current = load_object(packets_path) if packets_path.is_file() else None
    if current is None:
        current = export_packets(db, root, cards)
    failed = False
    for slug, candidate in notes.items():
        try:
            project = ALIASES.get(slug, slug)
            if isinstance(candidate, dict) and candidate.get("observation") == candidate.get("next_check") == "":
                emit({"project": project, "review": "blank", "reason": "未記入の提案をスキップしました。"})
                continue
            unit = current.get(project, {})
            job = db.execute("SELECT * FROM jobs WHERE project=? AND receipt=? AND state='accepted'",
                             (project, unit.get("receipt"))).fetchone()
            if job is None and isinstance(candidate, dict) and all(isinstance(v, str) for v in candidate.values()):
                text = canonical({k: v.strip() for k, v in candidate.items()})
                job = db.execute("SELECT * FROM jobs WHERE project=? AND note=?", (project, text)).fetchone()
            if job is None:
                raise ClientError("現在の課題ファイルに対応する検算済み受付番号がありません。")
            emit(submit_note(db, token, job, candidate, cards))
        except HANDLED as exc:
            failed = True
            emit({"project": slug if slug in cards else "unknown", "state": "error", "reason": problem(exc)})
    return int(failed)


def control(db, root, command):
    token, mode = get_token(db)
    if command == "status":
        state = {"mode": mode, "receipts": [], "editorial": [], "problems": []}
        remote_receipts = {}
        if token and mode != "revoked":
            try:
                mine = api("mine", token)
                mode = mine["mode"]
                state["mode"] = mode
                state["projects"] = mine["projects"]
                state["editorial"] = [{k: item.get(k) for k in ("project", "receipt", "work_receipt", "review")}
                                      for item in mine.get("editorial", [])]
                db.execute("UPDATE device SET mode=?", (mode,))
                for item in mine["receipts"]:
                    remote_receipts[item["receipt"]] = {k: item.get(k) for k in ("project", "receipt", "review")}
                    if item.get("review"):
                        db.execute("UPDATE jobs SET review=? WHERE receipt=?", (item["review"], item["receipt"]))
            except HANDLED as exc:
                if not (mode == "unregistered" and isinstance(exc, ApiError) and exc.status == 401):
                    state["intake_problem"] = problem(exc)
        state["reason"] = MODE_REASON.get(mode, "")
        receipts = {row["receipt"]: dict(row) for row in db.execute(
            "SELECT project,receipt,review FROM jobs WHERE receipt IS NOT NULL ORDER BY rowid DESC")}
        receipts.update(remote_receipts)
        state["receipts"] = list(receipts.values())
        state["problems"] = [dict(row) for row in db.execute("SELECT project,problem FROM jobs WHERE problem IS NOT NULL")]
        state["pending"] = [row[0] for row in db.execute("SELECT project FROM jobs WHERE state='pending' ORDER BY rowid")]
        if (root / "llm-budget.sqlite3").is_file():
            state["budget"] = gateway.budget_status(root)
        else:
            state["budget"] = {"day_committed_usd": "0.000000", "month_committed_usd": "0.000000",
                               "unresolved_requests": 0}
        emit(state)
        return int("intake_problem" in state)
    if not token:
        raise ClientError("端末はまだ登録されていません。")
    if mode == "revoked":
        if command == "revoke":
            emit({"mode": mode, "reason": MODE_REASON[mode]})
            return 0
        raise ClientError(MODE_REASON[mode])
    desired = {"pause": "paused", "stop": "stopped", "resume": "active", "revoke": "revoked"}[command]
    try:
        reply = api(command, token, {})
        if reply.get("mode") != desired:
            raise ClientError("受付で端末の状態変更を確認できません。")
    except ApiError as exc:
        if command != "revoke" or exc.code != "unknown_or_revoked_device":
            raise
    with transaction(db):
        db.execute("UPDATE device SET mode=?", (desired,))
        if desired in {"revoked", "stopped"}:
            db.execute("UPDATE jobs SET state='cancelled',finished=?,problem=NULL WHERE state='pending'", (time.time_ns(),))
            db.execute("UPDATE rounds SET finished=? WHERE finished IS NULL", (time.time_ns(),))
    emit({"mode": desired, "reason": MODE_REASON.get(desired, "")})
    return 0


def main(argv=None):
    started = time.time_ns()
    parser = argparse.ArgumentParser(description="マインドアップロードの公開研究課題に参加します。")
    sub = parser.add_subparsers(dest="command", required=True)
    start = sub.add_parser("join", help="選んだ案件から1件ずつ計算して提出します。")
    start.add_argument("project", help="all または project slug")
    start.add_argument("--gpu", action="store_true", help="NeuroCore の計算に OpenCL GPU を使います。")
    llm = start.add_mutually_exclusive_group()
    llm.add_argument("--agent", action="store_true", help="受付済みの課題から独自の提案を作る際の入力を保存します。")
    llm.add_argument("--gateway", metavar="SETTINGS.json", help="選択した推論サービスで提案を作成し、提出します。")
    sub.add_parser("submit", help="現在の課題への提案を提出します。").add_argument("--notes", required=True)
    for action in ("status", "pause", "stop", "resume", "revoke"):
        sub.add_parser(action)
    args = parser.parse_args(argv)
    root = Path(os.getenv("MINDUPLOAD_HOME") or ".mindupload").expanduser()
    try:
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


if __name__ == "__main__":
    raise SystemExit(main())

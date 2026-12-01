"""端末で選択した推論経路と、1台専用のUSD予算台帳。外部への送信は公開カタログと合成値に限定します。"""

from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR
import hashlib
import http.client
from importlib.resources import files
import json
import os
from pathlib import Path
import sqlite3

from .tasks import solve


# https://ollama.com/library/qwen2.5:7b and the corresponding official registry manifest.
OLLAMA_MODEL = "qwen2.5:7b"
OLLAMA_DIGEST = "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e"
# https://openrouter.ai/anthropic/claude-haiku-4.5
# https://openrouter.ai/docs/guides/routing/provider-selection#max-price
# https://platform.claude.com/docs/en/models/haiku-4-5/overview
REMOTE_MODEL = "anthropic/claude-haiku-4.5"
REMOTE_ENDPOINT = "Anthropic | anthropic/claude-4.5-haiku-20251001"
MAX_CONTEXT = 200_000
MAX_OUTPUT = 256
INPUT_MICRO_USD = 1  # $1 per million text tokens
OUTPUT_MICRO_USD = 5
# Use the entire context as an upper bound on input. This needs no estimated tokenizer count.
REQUEST_RESERVE = MAX_CONTEXT * INPUT_MICRO_USD + MAX_OUTPUT * OUTPUT_MICRO_USD
_MICRO = Decimal(1_000_000)
_MAX_RESPONSE_BYTES = 128 * 1024
_INSTRUCTION = (
    "Use the supplied public exercise and synthetic result. Write an original, specific observation "
    "and one check another person can perform. Never quote source text or claim biological results. "
    "Return only a JSON object with locator (exactly the supplied locator), observation, and next_check. "
    "Write the last two as one short sentence each, 20 to 600 characters each."
)


class GatewayError(RuntimeError):
    """A short diagnostic safe to display without raw remote content or credentials."""


def _public_input(packet):
    catalog = json.loads(files("participation").joinpath("catalog.json").read_text(encoding="utf-8"))
    project = packet.get("project")
    item = next((p for p in catalog["projects"] if p["id"] == project), None)
    seed = packet.get("seed")
    if item is None or type(seed) is not int or not 0 <= seed < item["seeds"]:
        raise GatewayError("カタログのプロジェクトと、その範囲内の整数seedが必要です。")
    if item["source"] != packet.get("source") or item["locator"] != packet.get("locator"):
        raise GatewayError("カタログと提出課題の出典が一致しません。")
    # Rebuild every byte sent to a model from shipped public material. Extra packet fields,
    # local paths, identities, credentials and any pasted manuscript stay outside the prompt.
    public = {
        "version": catalog["version"], "project": project, "seed": seed,
        "source": item["source"], "locator": item["locator"], "task": item["prompt_en"],
        "acceptance": item["acceptance_en"], "synthetic_result": solve(project, seed),
    }
    return json.dumps(public, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _validate_text(text, locator, secret=None):
    if not isinstance(text, str) or len(text) > 8000:
        raise GatewayError("モデルの回答形式を確認できません。")
    try:
        data = json.loads(text)
    except ValueError:
        raise GatewayError("モデルの回答をJSONとして確認できません。") from None
    if not isinstance(data, dict) or set(data) != {"locator", "observation", "next_check"} or data["locator"] != locator:
        raise GatewayError("モデルの回答と公開課題の出典が一致しません。")
    for key in ("observation", "next_check"):
        value = data[key]
        if not isinstance(value, str) or not 20 <= len(value.strip()) <= 600:
            raise GatewayError("観察と次の検証は各20〜600文字で記述してください。")
        if any(ord(c) < 32 for c in value) or (secret and secret in value):
            raise GatewayError("モデルの回答を安全に記録できません。")
        data[key] = value.strip()
    return data


def _request(host, path, *, body=None, key=None):
    # Direct connections ignore environment proxy settings and never follow redirects.
    if host == "127.0.0.1" and key is None:
        conn = http.client.HTTPConnection(host, port=11434, timeout=60)
    elif host == "openrouter.ai":
        conn = http.client.HTTPSConnection(host, timeout=30)
    else:
        raise GatewayError("未対応の推論接続先です。")
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    try:
        conn.request("POST" if payload is not None else "GET", path, body=payload, headers=headers)
        response = conn.getresponse()
        if response.status != 200:
            raise GatewayError(f"推論サービスがHTTP {response.status}を返しました。")
        raw = response.read(_MAX_RESPONSE_BYTES + 1)
        if len(raw) > _MAX_RESPONSE_BYTES:
            raise GatewayError("推論サービスの応答が上限を超えました。")
        data = json.loads(raw.decode("utf-8"), parse_float=Decimal)
        if not isinstance(data, dict):
            raise GatewayError("推論サービスの応答形式を確認できません。")
        return data
    except (OSError, http.client.HTTPException, UnicodeError, ValueError):
        raise GatewayError("推論サービスの応答を確認できません。") from None
    finally:
        conn.close()


def _ollama(public, locator):
    tags = _request("127.0.0.1", "/api/tags")
    if not any(isinstance(m, dict) and m.get("name") == OLLAMA_MODEL and m.get("digest") == OLLAMA_DIGEST
               for m in tags.get("models", [])):
        raise GatewayError("指定した版の qwen2.5:7b が端末のOllamaにありません。")
    response = _request("127.0.0.1", "/api/generate", body={
        "model": OLLAMA_MODEL, "stream": False, "format": "json", "system": _INSTRUCTION, "prompt": public,
        "options": {"num_predict": MAX_OUTPUT, "temperature": 0},
    })
    if response.get("done") is not True:
        raise GatewayError("端末のOllama推論が完了していません。")
    return _validate_text(response.get("response"), locator)


def _amount(value, *, rounding=None):
    """Convert a nonnegative dollar value into integer microdollars."""
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount < 0 or amount > Decimal("1000000000"):
            raise ValueError
        scaled = amount * _MICRO
        integer = scaled.to_integral_value(rounding=rounding or ROUND_FLOOR)
        if rounding is None and scaled != integer:
            raise ValueError
        return int(integer)
    except (InvalidOperation, ValueError, TypeError):
        raise GatewayError("米ドルの金額を確認できません。") from None


def _today():
    return datetime.now(timezone.utc).date().isoformat()


def _database(state_dir):
    folder = Path(state_dir)
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(folder / "llm-budget.sqlite3", timeout=15)
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS requests (
            job TEXT PRIMARY KEY, started TEXT NOT NULL, finished TEXT, status TEXT NOT NULL,
            reserved INTEGER NOT NULL, actual INTEGER, result TEXT)""")
        db.commit()
        return db
    except Exception:
        db.close()
        raise


def _committed(db, first_day, today):
    # A checkout still outstanding is carried across all date boundaries. A settled request
    # crossing midnight counts toward both intersecting periods to avoid overstating headroom.
    return db.execute("""
        SELECT COALESCE(SUM(COALESCE(actual,reserved)),0) FROM requests
        WHERE finished IS NULL OR (started <= ? AND finished >= ?)
    """, (today, first_day)).fetchone()[0]


def budget_status(state_dir: Path) -> dict:
    """Report local commitments for this installation, with UTC accounting periods."""
    today = _today()
    with closing(_database(state_dir)) as db:
        db.execute("BEGIN")
        unsettled = db.execute("SELECT COUNT(*) FROM requests WHERE finished IS NULL").fetchone()[0]
        return {
            "date_utc": today,
            "day_committed_usd": format(Decimal(_committed(db, today, today)) / _MICRO, ".6f"),
            "month_committed_usd": format(Decimal(_committed(db, today[:7] + "-01", today)) / _MICRO, ".6f"),
            "unresolved_requests": unsettled,
        }


def _recent_result(db, job):
    row = db.execute("SELECT status,result FROM requests WHERE job=?", (job,)).fetchone()
    if not row:
        return None
    if row[0] == "completed":
        return json.loads(row[1])
    raise GatewayError("同じ課題の有料要求を記録済みです。再送は停止しています。")


def _reserve(db, job, daily, monthly):
    today = _today()
    with db:
        db.execute("BEGIN IMMEDIATE")
        cached = _recent_result(db, job)
        if cached is not None:
            return cached
        if db.execute("SELECT 1 FROM requests WHERE status='provider_overrun' LIMIT 1").fetchone():
            raise GatewayError("提供元の実請求が予約額を超えた記録があり、有料送信を停止しています。")
        if _committed(db, today, today) + REQUEST_RESERVE > daily:
            raise GatewayError("1日予算の残額が最大請求額を下回っています。")
        if _committed(db, today[:7] + "-01", today) + REQUEST_RESERVE > monthly:
            raise GatewayError("月間予算の残額が最大請求額を下回っています。")
        db.execute("INSERT INTO requests(job,started,status,reserved) VALUES(?,?,'reserved',?)",
                   (job, today, REQUEST_RESERVE))
    return None


def _verify_remote(key, monthly):
    # These two GETs do not invoke a model. Verify the live service contract before every
    # new paid request, and enforce prices again in the inference request itself.
    data = _request("openrouter.ai", f"/api/v1/models/{REMOTE_MODEL}/endpoints").get("data", {})
    if not isinstance(data, dict) or data.get("id") != REMOTE_MODEL:
        raise GatewayError("モデルの公式カタログを確認できません。")
    entries = [e for e in data.get("endpoints", []) if isinstance(e, dict) and e.get("tag") == "anthropic"]
    if len(entries) != 1:
        raise GatewayError("固定した推論経路を公式カタログで確認できません。")
    entry = entries[0]
    prices = entry.get("pricing", {})
    if (entry.get("name") != REMOTE_ENDPOINT or entry.get("status") != 0
            or entry.get("context_length") != MAX_CONTEXT or not isinstance(prices, dict)
            or _amount(prices.get("prompt"), rounding=ROUND_CEILING) > INPUT_MICRO_USD
            or _amount(prices.get("completion"), rounding=ROUND_CEILING) > OUTPUT_MICRO_USD
            or _amount(prices.get("request", 0), rounding=ROUND_CEILING) != 0):
        raise GatewayError("提供元で確認したモデル・文脈長・単価が料金上限の条件を満たしません。")
    key_info = _request("openrouter.ai", "/api/v1/key", key=key).get("data", {})
    if (not isinstance(key_info, dict) or key_info.get("is_management_key") is not False
            or "limit_reset" not in key_info or key_info["limit_reset"] is not None or key_info.get("limit") is None
            or _amount(key_info["limit"], rounding=ROUND_CEILING) > monthly
            or _amount(key_info.get("limit_remaining"), rounding=ROUND_FLOOR) < REQUEST_RESERVE):
        raise GatewayError("端末専用キーに、月間予算以内の累計上限と十分な残枠が必要です。")


def _openrouter(public, locator, state_dir, settings):
    if settings.get("allow_paid") is not True or settings.get("dedicated_prepaid_key") is not True:
        raise GatewayError("有料推論には明示的な選択と、BYOKを無効にした1台専用の前払いキーが必要です。")
    per_call, daily, monthly = (_amount(settings.get(k)) for k in ("per_request_usd", "daily_usd", "monthly_usd"))
    if min(per_call, daily, monthly) < REQUEST_RESERVE:
        raise GatewayError("指定予算では1要求の最大請求額を予約できません。")
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key or not key.isascii() or any(ord(c) <= 32 or ord(c) >= 127 for c in key):
        raise GatewayError("端末の OPENROUTER_API_KEY を確認してください。")
    job = hashlib.sha256(public.encode("utf-8")).hexdigest()
    with closing(_database(state_dir)) as db:
        cached = _recent_result(db, job)
        if cached is not None:
            return cached
        _verify_remote(key, monthly)
        cached = _reserve(db, job, daily, monthly)
        if cached is not None:
            return cached
        # A single text-only, non-streaming request; no tools, plug-ins, caching, fallback,
        # search, extra headers, or automatic retry. Keep the full reservation on uncertainty.
        try:
            reply = _request("openrouter.ai", "/api/v1/chat/completions", key=key, body={
                "model": REMOTE_MODEL, "max_tokens": MAX_OUTPUT, "temperature": 0, "stream": False,
                "provider": {"only": ["anthropic"], "allow_fallbacks": False, "require_parameters": True,
                             "max_price": {"prompt": INPUT_MICRO_USD, "completion": OUTPUT_MICRO_USD, "request": 0}},
                "plugins": [], "transforms": [], "usage": {"include": True},
                "messages": [{"role": "system", "content": _INSTRUCTION}, {"role": "user", "content": public}],
            })
            usage = reply.get("usage")
            if not isinstance(usage, dict) or usage.get("is_byok") is not False:
                raise GatewayError("専用クレジットの請求額を確認できません。")
            actual = _amount(usage.get("cost"), rounding=ROUND_CEILING)
        except BaseException:
            with db:
                db.execute("UPDATE requests SET status='outcome_unknown' WHERE job=?", (job,))
            raise
        if actual > REQUEST_RESERVE:
            with db:
                db.execute("UPDATE requests SET status='provider_overrun', actual=?, finished=? WHERE job=?",
                           (actual, _today(), job))
            raise GatewayError("提供元の請求額が予約額を超え、有料送信を停止しました。")
        choices = reply.get("choices", [])
        try:
            if not isinstance(choices, list) or len(choices) != 1 or choices[0].get("finish_reason") != "stop":
                raise GatewayError("モデルの回答が完了していません。")
            result = _validate_text(choices[0]["message"]["content"], locator, key)
        except (GatewayError, KeyError, AttributeError, TypeError):
            with db:
                db.execute("UPDATE requests SET status='invalid_output', actual=?, finished=? WHERE job=?",
                           (actual, _today(), job))
            raise GatewayError("検証できる回答が得られませんでした。確認済み請求額を記録しました。") from None
        with db:
            db.execute("UPDATE requests SET status='completed',actual=?,finished=?,result=? WHERE job=?",
                       (actual, _today(), json.dumps(result, ensure_ascii=False), job))
        return result


def run_gateway(packet: dict, state_dir: Path, settings: dict) -> dict:
    """Generate one proposed review from shipped public material; the caller handles submission."""
    public = _public_input(packet)
    if settings.get("provider") == "ollama":
        return _ollama(public, packet["locator"])
    if settings.get("provider") == "openrouter":
        return _openrouter(public, packet["locator"], state_dir, settings)
    raise GatewayError("ollama または openrouter を明示してください。")

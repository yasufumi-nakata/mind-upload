"""Open challenges that participants solve by splitting them into smaller ones.

`mindupload challenge list` shows the open classes, `check` applies one observation on this
device with the same rules as the official intake (participation/challenges.mjs), and
`submit` sends it as an issue and waits for GitHub Actions to verify and record it.
"""

from importlib.resources import files
import json
import re
import time
from uuid import uuid4

from . import client

CLASS_PATTERN = re.compile(r"r[01]{0,64}")
BOARD = client.CONTENTS + "challenges.json?ref=participation-ledger"


def parity(state, mask):
    return bin(state & mask).count("1") & 1


def pairs(count):
    return count * (count - 1) // 2


def definitions():
    return json.loads(files("participation").joinpath("challenges.json").read_text(encoding="utf-8"))["challenges"]


def _split(states, mask):
    groups = ([], [])
    for state in states:
        groups[parity(state, mask)].append(state)
    return groups if groups[0] and groups[1] else None


def _settle(classes, cid):
    node = classes[cid]
    if node["children"]:
        for child in node["children"]:
            _settle(classes, child)
        if all(classes[child]["status"] == "solved" for child in node["children"]):
            node["status"] = "solved"
    elif len(node["states"]) < 2:
        node["status"] = "solved"


def initial_classes(definition):
    classes = {"r": {"states": list(definition["states"]), "status": "open", "mask": None, "by": None, "children": []}}
    leaves = ["r"]
    for mask in definition["existing_masks"]:
        following = []
        for cid in leaves:
            groups = _split(classes[cid]["states"], mask)
            if groups is None:
                following.append(cid)
                continue
            classes[cid].update(status="split", mask=mask, by="existing", children=[cid + "0", cid + "1"])
            for bit, states in enumerate(groups):
                classes[cid + str(bit)] = {"states": states, "status": "open", "mask": None, "by": None, "children": []}
            following += [cid + "0", cid + "1"]
        leaves = following
    _settle(classes, "r")
    return classes


def _entry_from_definition(definition):
    classes = initial_classes(definition)
    return {"id": definition["id"], "project": definition["project"], "bits": definition["bits"], "states": definition["states"],
            "title": {"ja": definition["title_ja"], "en": definition["title_en"]},
            "question": {"ja": definition["question_ja"], "en": definition["question_en"]},
            "classes": [{"class": cid, **node} for cid, node in classes.items()], "steps": [], "contributors": []}


def load_board():
    """The published board, or the starting board before the ledger has published one."""
    board = client.gh("GET", BOARD)
    if board is None:
        return [_entry_from_definition(d) for d in definitions()], "definitions"
    entries = board.get("challenges") if isinstance(board, dict) else None
    if not isinstance(entries, list) or any(not isinstance(e, dict) or not isinstance(e.get("classes"), list) for e in entries):
        raise client.ClientError("公開台帳の課題一覧を読めません。")
    return entries, "ledger"


def evaluate(entry, class_id, mask):
    """Apply one parity observation to one open class without changing anything."""
    classes = {node.get("class"): node for node in entry["classes"]}
    if not isinstance(class_id, str) or not CLASS_PATTERN.fullmatch(class_id) or class_id not in classes:
        return {"error": "unknown_class"}
    node = classes[class_id]
    if node.get("status") != "open":
        return {"error": "class_not_open"}
    if type(mask) is not int or not 1 <= mask < 2 ** entry["bits"]:
        return {"error": "invalid_mask"}
    groups = _split(node["states"], mask)
    if groups is None:
        return {"error": "no_progress"}
    separated = sorted(tuple(sorted((a, b))) for a in groups[0] for b in groups[1])
    return {"class": class_id, "mask": mask, "groups": [list(g) for g in groups],
            "separated": [list(p) for p in separated], "children": [class_id + "0", class_id + "1"]}


def _find(entries, challenge_id):
    entry = next((e for e in entries if e.get("id") == challenge_id), None)
    if entry is None:
        raise client.ClientError("指定された課題が公開台帳にありません。challenge list で確認してください。")
    return entry


def _wait_reply(issue, rid, owner):
    deadline = time.monotonic() + client.WAIT_SECONDS
    while True:
        for item in client.pages(f"{client.ISSUES}/{issue}/comments"):
            if item.get("user", {}).get("id") != client.BOT_ID:
                continue
            candidate = client.message(item.get("body"), client.REPLY_MARK)
            if candidate and candidate.get("id") == rid and candidate.get("kind") == "step":
                return candidate
        record = client.gh("GET", client.CONTENTS + f"requests/{issue}/{owner}/{rid}.json?ref=participation-ledger")
        if isinstance(record, dict) and isinstance(record.get("reply"), dict) and record["reply"].get("id") == rid:
            return record["reply"]
        if time.monotonic() >= deadline:
            raise client.ClientError(f"GitHub Actions の検証を待っています。Issue #{issue} で結果を確認できます。")
        time.sleep(client.POLL_SECONDS)


def run(args):
    entries, origin = load_board()
    if args.action == "list":
        if args.open and origin != "ledger":
            raise client.ClientError("公開台帳から現在の受付状態を確認できません。もう一度お試しください。")
        for entry in entries:
            open_classes = [n for n in entry["classes"] if n.get("status") == "open"]
            if args.open and not open_classes:
                continue
            status = ("open" if open_classes else "solved") if origin == "ledger" else "initial"
            client.emit({"challenge": entry["id"], "project": entry.get("project"), "title": entry.get("title"),
                         "question": entry.get("question"), "bits": entry["bits"], "status": status, "source": origin,
                         "remaining_pairs": sum(pairs(len(n["states"])) for n in open_classes),
                         "open_classes": [{"class": n["class"], "states": n["states"]} for n in open_classes],
                         "contributors": entry.get("contributors", [])})
        return 0
    if args.challenge is None or args.class_id is None or args.mask is None:
        raise client.ClientError("課題ID・クラス・マスクを指定してください。例：challenge check leanneuro-parity-8 r 1")
    entry = _find(entries, args.challenge)
    outcome = evaluate(entry, args.class_id, args.mask)
    if "error" in outcome:
        client.emit({"state": "rejected_locally", "reason": outcome["error"]})
        return 1
    if args.action == "check":
        client.emit({"state": "checked", "challenge": entry["id"], **outcome})
        return 0
    owner, _ = client.account()
    rid = str(uuid4())
    request = {"v": 2, "kind": "step", "id": rid, "challenge": entry["id"], "class": args.class_id, "mask": args.mask}
    created = client.gh("POST", client.ISSUES, {"title": "[mindupload] " + rid,
                                                "body": client.REQUEST_MARK + "\n" + client.canonical(request)})
    issue = created.get("number") if isinstance(created, dict) else None
    if type(issue) is not int or issue < 1:
        raise client.ClientError("提出の Issue を確認できません。")
    client.emit({"state": "waiting", "kind": "step", "request_id": rid,
                 "issue": f"https://github.com/{client.REPOSITORY}/issues/{issue}"})
    reply = _wait_reply(issue, rid, owner)
    client.emit(reply)
    return 1 if "error" in reply else 0

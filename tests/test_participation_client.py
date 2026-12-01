"""Exercise the real ledger and encryption against a local, in-memory GitHub API."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import UUID
import zipfile

from participation import client
from scripts import build_participation

ROOT = Path(__file__).resolve().parents[1]
SLUGS = [p["id"] for p in client.catalogue()["projects"] if not p.get("retired")]
RETIRED = [p["id"] for p in client.catalogue()["projects"] if p.get("retired")]
NOTE = {"locator": "evidence-example", "observation": "The observed finite cases retain the excluded sample count.",
        "next_check": "Compare the excluded counts in two adjacent synthetic assignments."}
BRIDGE = """
import { createInterface } from 'node:readline';
import { applyRequest, initialState } from './participation/ledger.mjs';
let state = initialState();
for await (const line of createInterface({input: process.stdin})) {
  const {req,context} = JSON.parse(line);
  let response;
  try {
    const next = await applyRequest(state, req, context);
    state = next.state;
    response = next.reply;
  } catch(e) { response = {v:2, kind:req.kind, id:req.id, error:e.message}; }
  process.stdout.write(JSON.stringify(response) + '\\n');
}
"""


class GitHubFixture:
    def __init__(self):
        self.proc = subprocess.Popen(["node", "--no-warnings", "--input-type=module", "-e", BRIDGE],
                                     cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8")
        self.owner = {"id": 12345, "login": "research-fixture"}
        self.issues, self.comments, self.posts = [], {}, []
        self.records, self.note_states, self.ledger_reads = {}, {}, []
        self.ledger_online = False
        self.lose = set()
        self.hide = False
        self.forgery = False
        self.clock = 100000
        self.barrier = None
        self.lock = threading.Lock()

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=8)
        self.proc.stdout.close()

    def respond(self, issue, req, opened):
        context = {"issue": issue["number"], "actor": self.owner["id"], "author": issue["user"]["id"],
                   "opened": opened, "now": self.clock}
        self.proc.stdin.write(json.dumps({"req": req, "context": context}) + "\n")
        self.proc.stdin.flush()
        reply = json.loads(self.proc.stdout.readline())
        path = client.CONTENTS + f"requests/{issue['number']}/{self.owner['id']}/{req['id']}.json?ref=participation-ledger"
        self.records[path] = {"fingerprint": client.sha(req), "reply": reply}
        for note in reply.get("notes", []):
            project = next(r["project"] for data in self.records.values() for r in data["reply"].get("receipts", [])
                           if r["receipt_id"] == note["receipt_id"])
            self.note_states[note["note_id"]] = {**note, "project": project}
        thread = self.comments[issue["number"]]
        if self.forgery:
            wrong = dict(reply, error="forged")
            thread.extend({"user": {"id": 9, "login": "github-actions[bot]"},
                           "body": client.REPLY_MARK + "\n" + json.dumps(wrong)} for _ in range(100))
        thread.append({"user": {"id": client.BOT_ID, "login": "github-actions[bot]"},
                       "body": client.REPLY_MARK + "\r\n" + json.dumps(reply)})

    def __call__(self, method, path, data=None):
        if path == "user":
            if self.barrier:
                self.barrier.wait(timeout=8)
            return self.owner.copy()
        with self.lock:
            if path.startswith(client.CONTENTS):
                self.ledger_reads.append(path)
                if path == client.LEDGER_STATE:
                    return {"notes": self.note_states}
                if path.startswith(client.CONTENTS + "notes/"):
                    return self.note_states.get(path.split("/")[-1].split(".")[0])
                return self.records.get(path) if self.ledger_online else None
            parsed = urlsplit(path)
            params = parse_qs(parsed.query)
            if parsed.path == client.ISSUES:
                if method == "GET":
                    rows = [i for i in self.issues if i["user"]["login"] == params.get("creator", [""])[0]]
                else:
                    issue = {"number": len(self.issues) + 1, "user": self.owner.copy(), **data}
                    self.issues.append(issue)
                    self.comments[issue["number"]] = []
                    result = issue
            else:
                self_path = parsed.path.removeprefix(client.ISSUES + "/").split("/")
                if len(self_path) != 2 or self_path[1] != "comments":
                    raise AssertionError(path)
                issue = self.issues[int(self_path[0]) - 1]
                if method == "GET":
                    rows = [c for c in self.comments[issue["number"]] if not self.hide or c["user"]["id"] != client.BOT_ID]
                else:
                    result = {"user": self.owner.copy(), **data}
                    self.comments[issue["number"]].append(result)
            if method == "GET":
                start = (int(params["page"][0]) - 1) * 100
                return rows[start:start + 100]
            req = client.message(data["body"], client.REQUEST_MARK)
            if str(UUID(req["id"])) != req["id"]:
                raise AssertionError("invalid UUID")
            if req["kind"] == "claim" and issue["title"] != "[mindupload] " + req["id"]:
                raise AssertionError("issue title")
            self.posts.append((issue["number"], req))
            self.respond(issue, req, parsed.path == client.ISSUES)
            if req["kind"] in self.lose:
                self.lose.remove(req["kind"])
                raise client.ClientError("acknowledgement interrupted")
            return result


class ParticipantTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.home = self.folder / "participant"
        self.git = GitHubFixture()
        self.addCleanup(self.git.close)
        self.events = []
        for p in (patch.dict(os.environ, MINDUPLOAD_HOME=str(self.home)), patch.object(client, "gh", self.git),
                  patch.object(client, "emit", self.events.append), patch.object(client, "WAIT_SECONDS", 0)):
            p.start()
            self.addCleanup(p.stop)

    def cli(self, *args):
        return client.main(list(args))

    def packets(self):
        return json.loads((self.home / "packets.json").read_text(encoding="utf-8"))

    def file(self, name, obj):
        path = self.folder / name
        path.write_text(json.dumps(obj), encoding="utf-8")
        return str(path)

    def test_all_projects_share_one_issue_and_one_independently_verified_result_comment(self):
        self.assertEqual(self.cli("join", "all", "--agent"), 0)
        self.assertEqual([q["kind"] for _, q in self.git.posts], ["claim", "results"])
        self.assertEqual({n for n, _ in self.git.posts}, {1})
        self.assertEqual(set(self.git.posts[0][1]["projects"]), set(SLUGS))
        self.assertTrue(all(set(i) == {"project", "seed", "generation", "digest"} for i in self.git.posts[1][1]["items"]))
        self.assertEqual(set(self.packets()), set(SLUGS))
        self.assertTrue(all(v["receipt"] == v["receipt_id"] for v in self.packets().values()))
        self.assertEqual(len({v["receipt_id"] for v in self.packets().values()}), len(SLUGS))
        self.assertTrue(all(v == {"locator":"evidence-example", "observation":"", "next_check":""} for v in
                            json.loads((self.home / "notes-template.json").read_text()).values()))
        self.assertEqual(self.cli("join", "all"), 0)
        self.assertEqual({v["seed"] for v in self.packets().values()}, {1})
        self.assertEqual(len(self.git.issues), 2)

    def test_single_project_alias_and_private_directory(self):
        self.assertEqual(self.cli("join", "neuroscience-unresolved-issues"), 0)
        self.assertEqual(self.git.posts[0][1]["projects"], ["unsolved"])
        self.assertEqual(set(self.packets()), {"unsolved"})
        self.assertTrue((self.home / ".gitignore").exists())
        journal = (self.home / "github.sqlite3").read_bytes()
        self.assertNotIn(b"CREATE TABLE device", journal)
        if os.name != "nt":
            self.assertEqual(self.home.stat().st_mode & 0o777, 0o700)
            self.assertEqual((self.home / "github.sqlite3").stat().st_mode & 0o777, 0o600)

    def test_a_catalogue_update_tells_the_participant_to_replace_the_client(self):
        def moved(db, rid, owner, login):
            raise client.OfficialError("update_client")
        with patch.object(client, "exchange", side_effect=moved):
            self.assertEqual(self.cli("join", "all"), 1)
        reason = next(e["reason"] for e in self.events if e.get("state") == "error")
        self.assertIn("update_client", reason)
        self.assertIn("mindupload.pyz", reason)
        self.assertEqual(self.events[-1]["reason"], "error")

    def test_a_retired_task_is_never_requested_and_reaches_no_issue(self):
        self.assertEqual(RETIRED, ["engram"])
        self.assertEqual(self.cli("join", "engram"), 1)
        self.assertEqual(self.events[-1]["state"], "error")
        self.assertEqual(self.git.posts, [])
        self.assertEqual(self.cli("join", "all", "--agent"), 0)
        self.assertNotIn("engram", self.git.posts[0][1]["projects"])
        self.assertNotIn("engram", self.packets())

    def test_repeated_rounds_archive_all_projects_and_allow_targeted_earlier_notes(self):
        self.assertEqual(self.cli("join", "all", "--until-idle", "--rounds", "2", "--agent"), 0)
        self.assertEqual(self.events[-1], {"state":"session_finished", "reason":"round_limit", "rounds":2,
                                           "accepted_by_project":dict.fromkeys(SLUGS, 2)})
        archives = [e for e in self.events if "round_packets" in e]
        self.assertEqual(len(self.git.issues), 2)
        self.assertEqual(len(archives), 2)
        packets = [json.loads(Path(a["round_packets"]).read_text(encoding="utf-8")) for a in archives]
        self.assertEqual([set(p) for p in packets], [set(SLUGS)] * 2)
        self.assertEqual([{v["seed"] for v in p.values()} for p in packets], [{0}, {1}])
        note = self.file("round-one.json", {"theory":NOTE})
        early, later = (a["round_id"] for a in archives)
        self.assertEqual(self.cli("submit","--round",early,"--notes",note), 0)
        submitted = self.git.posts[-1][1]["items"]
        self.assertEqual([item["receipt_id"] for item in submitted], [packets[0]["theory"]["receipt_id"]])
        self.assertEqual(self.cli("submit","--round",early,"--notes",note), 0)
        self.assertEqual(self.cli("submit","--round",later,"--notes",note), 1)
        self.assertEqual(self.cli("submit","--round","missing","--notes",note), 1)
        self.assertEqual(sum(req["kind"] == "notes" for _,req in self.git.posts), 1)

    def test_minutes_finish_current_round_before_starting_another(self):
        with patch.object(client.time, "monotonic_ns", side_effect=[0,0,60_000_000_000]):
            self.assertEqual(self.cli("join","all","--minutes","1","--rounds","5"), 0)
        self.assertEqual(self.events[-1]["reason"], "time_limit")
        self.assertEqual(len(self.git.issues), 1)
        self.assertEqual(len(self.packets()), len(SLUGS))
        for flag in ("--rounds", "--minutes"):
            self.assertEqual(self.cli("join","all",flag,"0"), 1)
        self.assertEqual(len(self.git.issues), 1)

    def test_idle_ends_with_no_polling_for_more_work(self):
        with patch.object(client.gpu, "solve_gpu", side_effect=client.gpu.GPUUnavailable("unavailable")):
            self.assertEqual(self.cli("join","neurocore","--gpu"), 1)
        # The same account has an active lease from the other device.
        with patch.dict(os.environ, MINDUPLOAD_HOME=str(self.folder / "other-device")):
            self.assertEqual(self.cli("join","neurocore","--until-idle"), 0)
        self.assertEqual(self.events[-1], {"state":"session_finished", "reason":"no_work","rounds":0,
                                           "accepted_by_project":{"neurocore":0}})
        self.assertEqual(len(self.git.issues), 2)

    def test_until_idle_without_a_cap_stops_after_the_last_available_round(self):
        exchange = client.exchange
        empty_claims = []
        def finite_queue(db, rid, owner, login):
            kind = db.execute("SELECT kind FROM requests WHERE id=?", (rid,)).fetchone()[0]
            if kind == "claim" and len(self.git.issues) == 2:
                self.assertFalse(empty_claims, "a depleted queue must not be polled again")
                empty_claims.append(rid)
                return {"v":2, "kind":"claim", "id":rid, "jobs":[]}
            return exchange(db, rid, owner, login)
        with patch.object(client, "exchange", side_effect=finite_queue):
            self.assertEqual(self.cli("join","openri","--until-idle"), 0)
        self.assertEqual(self.events[-1], {"state":"session_finished", "reason":"no_work","rounds":2,
                                           "accepted_by_project":{"openri":2}})
        self.assertEqual(len(empty_claims), 1)

    def test_pause_between_rounds_and_continue_with_next_seed(self):
        run_round = client.run_round
        def pause_after_round(*args):
            result = run_round(*args)
            self.assertEqual(self.cli("pause"), 0)
            return result
        with patch.object(client, "run_round", side_effect=pause_after_round):
            self.assertEqual(self.cli("join","openri","--until-idle"), 0)
        self.assertEqual(self.events[-1]["reason"], "paused")
        self.assertEqual(self.packets()["openri"]["seed"], 0)
        self.assertEqual(self.cli("resume"), 0)
        self.assertEqual(self.cli("join","openri","--rounds","1"), 0)
        self.assertEqual(self.packets()["openri"]["seed"], 1)
        self.assertEqual(len(self.git.issues), 2)

    def test_keyboard_interrupt_after_issue_creation_resumes_the_same_receipt(self):
        def interrupt_ack(method, path, data=None):
            reply = self.git(method, path, data)
            if path == client.ISSUES and method == "POST":
                raise KeyboardInterrupt
            return reply
        with patch.object(client,"gh",side_effect=interrupt_ack):
            self.assertEqual(self.cli("join","openri","--until-idle"), 130)
        self.assertEqual(self.cli("join","openri","--rounds","1"), 0)
        self.assertEqual(len(self.git.issues), 1)
        self.assertEqual(self.packets()["openri"]["seed"], 0)

    def test_lost_creation_and_results_ack_recover_original_issue_and_request_ids(self):
        self.git.lose.update(("claim", "results"))
        self.assertEqual(self.cli("join", "all"), 1)
        self.assertEqual(self.cli("join", "all"), 1)
        self.assertEqual(self.cli("join", "all"), 0)
        self.assertEqual(len(self.packets()), len(SLUGS))
        self.assertEqual(len(self.git.issues), 1)
        self.assertEqual(len(self.git.posts), 2)

    def test_concurrent_join_shares_all_receipts(self):
        self.git.barrier = threading.Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            runs = [pool.submit(self.cli, "join", "all") for _ in range(2)]
            self.assertEqual([j.result(timeout=20) for j in runs], [0, 0])
        self.assertEqual(len(self.git.posts), 2)
        self.assertEqual(len(self.packets()), len(SLUGS))

    def test_forged_reply_on_first_page_is_ignored_and_late_actions_reply_can_resume(self):
        self.git.forgery = self.git.hide = True
        self.assertEqual(self.cli("join", "theory"), 1)
        self.assertEqual(self.packets(), {})
        self.git.hide = False
        self.assertEqual(self.cli("join", "theory"), 0)
        self.assertEqual(len(self.git.posts), 2)

    def test_committed_request_recovers_a_lost_bot_reply_and_rejects_a_different_fingerprint(self):
        self.git.hide = True
        self.assertEqual(self.cli("join", "theory"), 1)
        self.git.ledger_online = True
        claim_record = next(iter(self.git.records.values()))
        correct = claim_record["fingerprint"]
        claim_record["fingerprint"] = "0" * 64
        self.assertEqual(self.cli("join", "theory"), 1)
        self.assertEqual(self.packets(), {})
        self.assertEqual(len(self.git.posts), 1)
        claim_record["fingerprint"] = correct
        self.assertEqual(self.cli("join", "theory"), 1)
        self.assertEqual(self.cli("join", "theory"), 0)
        self.assertEqual(len(self.git.posts), 2)
        self.assertEqual(self.packets()["theory"]["seed"], 0)
        self.assertTrue(all("requests/1/12345/" in p and p.endswith("?ref=participation-ledger")
                            for p in self.git.ledger_reads))

    def test_notes_are_batch_sealed_before_github_and_idempotent_after_another_join(self):
        self.assertEqual(self.cli("join", "all", "--agent"), 0)
        path = self.file("notes.json", {p: NOTE for p in SLUGS})
        self.git.lose.add("notes")
        self.assertEqual(self.cli("submit", "--notes", path), 1)
        self.assertEqual(self.cli("submit", "--notes", path), 0)
        self.assertEqual(self.cli("join", "theory"), 0)
        self.assertEqual(self.cli("submit", "--notes", path), 0)
        batches = [q for _, q in self.git.posts if q["kind"] == "notes"]
        self.assertEqual(len(batches), 1)
        self.assertEqual(len(batches[0]["items"]), len(SLUGS))
        self.assertTrue(all(set(i) == {"receipt_id", "envelope"} for i in batches[0]["items"]))
        self.assertNotIn(NOTE["observation"], json.dumps(self.git.posts) + json.dumps(self.events))
        self.assertNotIn(NOTE["observation"].encode(), (self.home / "github.sqlite3").read_bytes())
        for note in self.git.note_states.values():
            note["state"] = "adopted"
        self.assertEqual(self.cli("status"), 0)
        self.assertEqual({n["state"] for n in self.events[-1]["editorial"]}, {"adopted"})

    def test_invalid_private_text_and_wrong_actor_do_not_disclose_or_block_other_projects(self):
        self.assertEqual(self.cli("join", "all"), 0)
        path = self.file("notes.json", {"theory": NOTE, "resources": {**NOTE, "observation":"https://example.test/private"}})
        self.assertEqual(self.cli("submit", "--notes", path), 1)
        self.assertEqual(len(self.git.posts[-1][1]["items"]), 1)
        self.git.owner = {"id": 6789, "login": "other"}
        self.assertEqual(self.cli("submit", "--notes", path), 1)
        self.assertEqual(len(self.git.posts), 3)

    def test_failed_gpu_sends_the_other_projects_and_later_completes_the_original_issue(self):
        with patch.object(client.gpu, "solve_gpu", side_effect=client.gpu.GPUUnavailable("unavailable")):
            self.assertEqual(self.cli("join", "all", "--gpu"), 1)
        self.assertEqual(set(self.packets()), set(SLUGS) - {"neurocore"})
        self.assertEqual(self.cli("join", "all"), 1)
        with patch.object(client.gpu, "solve_gpu", side_effect=lambda seed: client.tasks.solve("neurocore", seed)) as run:
            self.assertEqual(self.cli("join", "all", "--gpu"), 0)
            run.assert_called_once_with(0)
        self.assertEqual(self.packets()["neurocore"]["backend"], "gpu")
        self.assertEqual([len(q["items"]) for _, q in self.git.posts if q["kind"] == "results"], [len(SLUGS) - 1, 1])
        self.assertEqual(self.cli("join", "theory", "--gpu"), 1)

    def test_lease_expiration_is_terminal_and_new_round_can_claim_a_new_generation(self):
        self.git.hide = True
        self.assertEqual(self.cli("join", "openri"), 1)
        self.git.clock += 3601
        self.git.hide = False
        self.assertEqual(self.cli("join", "openri"), 1)
        self.assertTrue(any("lease_expired" in e.get("reason","") for e in self.events))
        self.assertEqual(self.cli("join", "openri"), 0)
        self.assertEqual(self.packets()["openri"]["generation"], 2)

    def test_independent_rejection_of_one_bad_digest_preserves_the_other_results(self):
        with patch.object(client.gpu, "solve_gpu", return_value={"incorrect_fixture": 1}):
            self.assertEqual(self.cli("join", "all", "--gpu"), 1)
        self.assertEqual(set(self.packets()), set(SLUGS) - {"neurocore"})
        self.assertTrue(any(e.get("project") == "neurocore" and "independent_check_failed" in e.get("reason","")
                            for e in self.events))
        self.assertEqual(len(self.git.issues), 1)

    def test_missing_jobs_are_reported_and_gateway_is_opt_in(self):
        with patch.object(client.gpu, "solve_gpu", side_effect=client.gpu.GPUUnavailable("unavailable")):
            self.assertEqual(self.cli("join", "neurocore", "--gpu"), 1)
        with patch.object(client.gateway, "run_gateway", return_value=NOTE) as model:
            self.assertEqual(self.cli("join", "all"), 0)
            model.assert_not_called()
            self.assertNotIn("neurocore", self.packets())
            self.assertTrue(any(e.get("state") == "no_work" for e in self.events))
            self.assertEqual(self.cli("join","theory","--gateway",self.file("bad.json", {"provider":"ollama","api_key":"x"})), 1)
            settings = self.file("settings.json", {"provider":"ollama"})
            self.git.lose.add("notes")
            self.assertEqual(self.cli("join","theory","--gateway",settings), 1)
            self.assertEqual(self.cli("join","theory","--gateway",settings), 0)
            model.assert_called_once()
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.cli("join","theory","--agent","--gateway",settings)

    def test_local_controls_and_status_do_not_change_github_credentials(self):
        self.assertEqual(self.cli("pause"), 0)
        self.assertEqual(self.cli("join", "openri"), 1)
        self.assertEqual(self.cli("status"), 0)
        self.assertEqual(self.events[-1]["mode"], "paused")
        self.assertEqual(self.cli("resume"), 0)
        self.assertEqual(self.cli("join", "openri"), 0)
        self.assertEqual(self.cli("stop"), 0)
        self.assertEqual(self.cli("resume"), 0)
        self.assertEqual(self.cli("revoke"), 0)
        self.assertEqual(self.cli("resume"), 1)
        self.assertEqual(self.cli("status"), 0)
        self.assertEqual(self.events[-1]["mode"], "revoked")
        self.assertEqual(len(self.events[-1]["receipts"]), 1)
        self.assertEqual(len(self.git.posts), 2)

    def test_distributed_zip_loads_catalogue_and_runs_the_bundled_sealer(self):
        build_root = self.folder / "release"
        module = build_root / "participation"
        module.mkdir(parents=True)
        for name in build_participation.MEMBERS:
            shutil.copy2(ROOT / "participation" / name, module / name)
        with patch.object(build_participation, "ROOT", build_root), redirect_stdout(io.StringIO()):
            build_participation.build()
        pyz = build_root / "contribute" / "mindupload.pyz"
        with zipfile.ZipFile(pyz) as archive:
            self.assertIn("participation/seal.mjs", archive.namelist())
            self.assertIn("participation/review-key.json", archive.namelist())
        env = {**os.environ, "PYTHONUTF8": "1"}
        out = subprocess.run([sys.executable,str(pyz),"status"], cwd=self.folder, env=env, check=True, capture_output=True)
        self.assertEqual(json.loads(out.stdout)["mode"], "active")
        script = ("import sys,json; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
                  "from participation.client import seal_note; print(seal_note(Path.cwd(),json.load(sys.stdin))['v'])")
        out = subprocess.run([sys.executable, "-c", script, str(pyz)], cwd=self.folder, env=env, check=True,
                             input=json.dumps(NOTE).encode(), capture_output=True)
        self.assertEqual(out.stdout.strip(), b"1")


class TransportTests(unittest.TestCase):
    def test_gh_destination_is_fixed_and_body_uses_stdin(self):
        with patch.object(client.subprocess, "run") as run:
            run.return_value.returncode, run.return_value.stdout = 0, b"{}"
            client.gh("POST", client.ISSUES, {"body":"example"})
            argv = run.call_args.args[0]
            self.assertEqual(argv, ["gh","api","--hostname","github.com","--method","POST",client.ISSUES,"--input","-"])
            self.assertEqual(json.loads(run.call_args.kwargs["input"]), {"body":"example"})
            with self.assertRaises(client.ClientError):
                client.gh("POST", "https://unrelated.test/", {})
            run.assert_called_once()

    def test_only_approved_ledger_paths_use_raw_get_and_tolerate_a_missing_record(self):
        path = client.CONTENTS + "requests/1/12345/4436a335-701b-48b8-ab91-b91fed62319d.json?ref=participation-ledger"
        with patch.object(client.subprocess, "run") as run:
            run.return_value.returncode, run.return_value.stderr = 1, b"gh: Not Found (HTTP 404)"
            self.assertIsNone(client.gh("GET", path))
            self.assertIn("Accept: application/vnd.github.raw+json", run.call_args.args[0])
            for method, target in (("POST", path), ("GET", path.replace("participation-ledger", "other"))):
                with self.assertRaises(client.ClientError):
                    client.gh(method, target)
            run.assert_called_once()


if __name__ == "__main__":
    unittest.main()

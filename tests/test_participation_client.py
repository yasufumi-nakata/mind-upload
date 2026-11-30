"""Exercise the CLI against an in-process intake, including interrupted and overlapping rounds."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch
import zipfile

from participation import client


ROOT = Path(__file__).resolve().parents[1]
CATALOG = client.catalogue()
SLUGS = [p["id"] for p in CATALOG["projects"]]
NOTE = {"locator": "evidence-example", "observation": "The returned cases have distinct observation counts.",
        "next_check": "Compare each denominator against the original finite model."}


class Intake:
    def __init__(self):
        self.mode = "absent"
        self.projects = set()
        self.accepted = {}
        self.leases = {}
        self.notes = {}
        self.requests = []
        self.empty = set()
        self.lose_result = set()
        self.lose_note = False
        self.lose_registration = False
        self.barrier = None
        self.lock = threading.Lock()
        self.device = None

    def __call__(self, route, token=None, body=None):
        if route == "device" and self.barrier is not None:
            self.barrier.wait(timeout=8)
        with self.lock:
            self.requests.append((route, body))
            if self.device and self.device != token:
                raise ValueError("multiple device tokens")
            if route == "device":
                if self.mode == "revoked":
                    raise client.ApiError(403, "revoked_device")
                self.device = token
                self.projects.update(body["projects"])
                if self.mode == "absent":
                    self.mode = "active"
                if self.lose_registration:
                    self.lose_registration = False
                    raise client.ClientError("lost register acknowledgement")
                return {"registered": True, "version": CATALOG["version"]}
            if self.mode in {"revoked", "absent"}:
                raise client.ApiError(401, "unknown_or_revoked_device")
            if route == "mine":
                return {"mode": self.mode, "projects": sorted(self.projects),
                        "receipts": [dict(u, review="pending" if u["receipt"] in self.notes else None)
                                     for u in self.accepted.values()]}
            if route in {"pause", "stop", "resume", "revoke"}:
                self.mode = {"pause": "paused", "stop": "stopped", "resume": "active", "revoke": "revoked"}[route]
                return {"mode": self.mode}
            if route == "lease":
                project = body["project"]
                if self.mode != "active":
                    raise client.ApiError(409, "device_" + self.mode)
                if project in self.empty:
                    return {"state": "no_work", "project": project}
                key = (project, body["request_id"])
                if key in self.leases:
                    return dict(self.leases[key])
                seed = sum(p == project for p, _ in self.leases)
                unit = {"project": project, "backend": body["backend"], "seed": seed, "generation": 1, "expires": 1000,
                        "state": "leased", "work_unit_id": f"{CATALOG['version']}/{project}/{seed}"}
                self.leases[key] = unit
                return dict(unit)
            if route in {"result", "heartbeat"}:
                if body["version"] != CATALOG["version"]:
                    raise client.ApiError(409, "update_client")
                project, seed = body["project"], body["seed"]
                unit = next(u for (p, _), u in self.leases.items() if p == project and u["seed"] == seed)
                if route == "heartbeat":
                    return dict(unit)
                if unit["state"] != "accepted":
                    result = body["result"]
                    checksum = hashlib.sha256(client.canonical({
                        "version": CATALOG["version"], "project": project, "seed": seed, "result": result
                    }).encode()).hexdigest()
                    unit.update(state="accepted", receipt=f"receipt-{project}-{seed}", digest=checksum,
                                result=result, accepted_at=100)
                    self.accepted[project, seed] = unit
                if project in self.lose_result:
                    self.lose_result.remove(project)
                    raise client.ClientError("lost result acknowledgement")
                return dict(unit)
            if route == "note":
                receipt = body["receipt"]
                if receipt in self.notes and self.notes[receipt] != body:
                    raise client.ApiError(409, "different_note_already_received")
                self.notes[receipt] = body.copy()
                if self.lose_note:
                    self.lose_note = False
                    raise client.ClientError("lost note acknowledgement")
                project = next(u["project"] for u in self.accepted.values() if u["receipt"] == receipt)
                return {"receipt": receipt, "project": project, "review": "pending"}
            raise AssertionError(route)


class ParticipationClientTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.state = self.work / "private"
        self.intake = Intake()
        self.events = []
        self.enter(patch.dict(os.environ, MINDUPLOAD_HOME=str(self.state)))
        self.enter(patch.object(client, "api", self.intake))
        self.enter(patch.object(client, "emit", self.events.append))

    def enter(self, patcher):
        obj = patcher.start()
        self.addCleanup(patcher.stop)
        return obj

    def cli(self, *args):
        return client.main(list(args))

    def file(self, name, value):
        dest = self.work / name
        dest.write_text(json.dumps(value), encoding="utf-8")
        return str(dest)

    def packets(self):
        return json.loads((self.state / "packets.json").read_text(encoding="utf-8"))

    def test_single_project_registers_only_it_and_stores_protected_token(self):
        self.assertEqual(self.cli("join", "neuroscience-unresolved-issues", "--agent"), 0)
        self.assertEqual(self.intake.projects, {"unsolved"})
        self.assertRegex(self.intake.device, r"^[A-Za-z0-9_-]{43}$")
        self.assertEqual(self.packets()["unsolved"]["receipt"], "receipt-unsolved-0")
        self.assertEqual(json.loads((self.state / "notes-template.json").read_text()), {
            "unsolved": {"locator": "evidence-example", "observation": "", "next_check": ""}})
        self.assertNotIn(self.intake.device, json.dumps(self.events) + json.dumps(self.packets()))
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(self.state.stat().st_mode), 0o700)
            self.assertEqual(stat.S_IMODE((self.state / "journal.sqlite3").stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE((self.state / "packets.json").stat().st_mode), 0o600)

    def test_round_recovers_lost_ack_and_advances_only_on_next_successful_invocation(self):
        self.intake.lose_result = {"unsolved"}
        self.assertEqual(self.cli("join", "all"), 1)
        self.assertEqual(len(self.intake.accepted), 8)
        self.assertEqual(set(self.packets()), set(SLUGS) - {"unsolved"})
        self.assertEqual(self.cli("status"), 0)
        self.assertEqual(len(self.events[-1]["receipts"]), 8)
        self.assertEqual(self.cli("join", "all", "--agent"), 0)
        self.assertEqual(len(self.intake.leases), 8)
        self.assertEqual(set(self.packets()), set(SLUGS))
        self.assertEqual(self.cli("join", "all"), 0)
        self.assertEqual(len(self.intake.leases), 16)
        self.assertTrue(all(u["seed"] == 1 for u in self.packets().values()))

    def test_concurrent_first_join_creates_one_token_request_and_receipt(self):
        self.intake.barrier = threading.Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            calls = [pool.submit(self.cli, "join", "theory") for _ in range(2)]
            self.assertEqual([task.result(timeout=15) for task in calls], [0, 0])
        self.assertEqual(len(self.intake.leases), 1)
        self.assertEqual(len(self.intake.accepted), 1)
        self.assertEqual(self.packets()["theory"]["receipt"], "receipt-theory-0")

    def test_resume_of_an_older_interrupted_selection_exports_its_own_packets(self):
        self.intake.lose_result = {"unsolved"}
        self.assertEqual(self.cli("join", "all"), 1)
        self.assertEqual(self.cli("join", "theory"), 0)
        self.assertEqual(set(self.packets()), {"theory"})
        self.assertEqual(self.cli("join", "all"), 0)
        self.assertEqual(set(self.packets()), set(SLUGS))
        self.assertEqual(self.packets()["theory"]["seed"], 0)

    def test_no_work_does_not_block_other_projects(self):
        self.intake.empty = {"engram"}
        self.assertEqual(self.cli("join", "all"), 0)
        self.assertEqual(len(self.intake.accepted), 7)
        self.assertTrue(any(e.get("state") == "no_work" and e["project"] == "engram" for e in self.events))

    def test_private_notes_replay_does_not_attach_to_a_new_seed(self):
        self.assertEqual(self.cli("join", "openri", "--agent"), 0)
        notes = self.file("notes.json", {"openri": NOTE})
        self.intake.lose_note = True
        self.assertEqual(self.cli("submit", "--notes", notes), 1)
        self.assertEqual(self.cli("submit", "--notes", notes), 0)
        self.assertEqual(self.cli("join", "openri"), 0)
        self.assertEqual(self.cli("submit", "--notes", notes), 0)
        self.assertEqual(self.cli("join", "resources"), 0)
        self.assertEqual(self.cli("submit", "--notes", notes), 0)
        self.assertEqual(set(self.intake.notes), {"receipt-openri-0"})

    def test_incorrect_or_private_notes_do_not_block_valid_ones(self):
        self.assertEqual(self.cli("join", "all", "--agent"), 0)
        path = self.file("notes.json", {
            "openri": {**NOTE, "locator": "unknown"}, "theory": NOTE,
            "engram": {**NOTE, "observation": "Authorization " + self.intake.device}})
        self.assertEqual(self.cli("submit", "--notes", path), 1)
        self.assertEqual(set(self.intake.notes), {"receipt-theory-0"})
        self.assertNotIn(self.intake.device, json.dumps(self.events))

    def test_controls_and_recovery_of_lost_registration_ack(self):
        self.intake.lose_registration = True
        self.assertEqual(self.cli("join", "theory"), 1)
        self.assertEqual(self.cli("status"), 0)
        self.assertEqual(self.events[-1]["mode"], "active")
        self.assertEqual(self.cli("pause"), 0)
        self.assertEqual(self.cli("join", "theory"), 1)
        self.assertEqual(self.cli("status"), 0)
        self.assertEqual(self.events[-1]["mode"], "paused")
        self.assertTrue(self.events[-1]["reason"])
        self.assertEqual(self.cli("stop"), 0)
        self.assertEqual(self.cli("resume"), 0)
        self.assertEqual(self.cli("join", "theory"), 0)
        self.assertEqual(self.cli("revoke"), 0)
        self.assertEqual(self.cli("revoke"), 0)
        self.assertEqual(self.cli("join", "theory"), 1)
        self.assertEqual(self.cli("status"), 0)
        self.assertEqual(self.events[-1]["mode"], "revoked")

    def test_opt_in_gpu_failures_do_not_fall_back_or_discard_other_results(self):
        with patch.object(client.gpu, "solve_gpu", side_effect=client.gpu.GPUUnavailable("unavailable")):
            self.assertEqual(self.cli("join", "all", "--gpu"), 1)
        self.assertEqual(len(self.intake.accepted), 7)
        self.assertNotIn(("neurocore", 0), self.intake.accepted)
        with patch.object(client.gpu, "solve_gpu", side_effect=lambda s: client.tasks.solve("neurocore", s)) as run:
            self.assertEqual(self.cli("join", "all", "--gpu"), 0)
            run.assert_called_once_with(0)
        self.assertEqual(self.packets()["neurocore"]["backend"], "gpu")
        self.assertEqual(self.cli("join", "theory", "--gpu"), 1)

    def test_slow_gpu_renews_the_same_version_seed_and_generation(self):
        pulse = threading.Event()
        def local_gpu(seed):
            if not pulse.wait(timeout=3):
                raise RuntimeError("no heartbeat")
            return client.tasks.solve("neurocore", seed)

        def intake(route, token, body=None):
            reply = self.intake(route, token, body)
            if route == "heartbeat":
                pulse.set()
            return reply

        with patch.object(client, "api", intake), patch.object(client, "HEARTBEAT_SECONDS", 0.02), \
                patch.object(client.gpu, "solve_gpu", side_effect=local_gpu):
            self.assertEqual(self.cli("join", "neurocore", "--gpu"), 0)
        identity = {"project": "neurocore", "seed": 0, "generation": 1, "version": CATALOG["version"]}
        self.assertIn(("heartbeat", identity), self.intake.requests)
        result = next(v for route, v in self.intake.requests if route == "result")
        self.assertEqual({k: result[k] for k in identity}, identity)

    def test_external_gateway_requires_explicit_settings_and_submits_only_its_note(self):
        good = self.file("ollama.json", {"provider": "ollama"})
        invalid = self.file("invalid.json", {"provider": "ollama", "api_key": "not-allowed"})
        with patch.object(client.gateway, "run_gateway", return_value=NOTE) as run:
            self.assertEqual(self.cli("join", "unsolved"), 0)
            self.assertEqual(self.cli("join", "openri", "--gateway", invalid), 1)
            run.assert_not_called()
            self.assertEqual(self.cli("join", "openri", "--gateway", good), 0)
            args = run.call_args.args
            self.assertEqual((args[0]["seed"], args[0]["project"], args[2]), (0, "openri", {"provider": "ollama"}))
        self.assertEqual(self.intake.notes["receipt-openri-0"]["next_check"], NOTE["next_check"])
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.cli("join", "openri", "--agent", "--gateway", good)

    def test_gateway_does_not_run_twice_when_note_acknowledgement_is_lost(self):
        settings = self.file("ollama.json", {"provider": "ollama"})
        self.intake.lose_note = True
        with patch.object(client.gateway, "run_gateway", return_value=NOTE) as run:
            self.assertEqual(self.cli("join", "openri", "--gateway", settings), 1)
            self.assertEqual(self.cli("join", "openri", "--gateway", settings), 0)
            run.assert_called_once()
        self.assertEqual(set(self.intake.notes), {"receipt-openri-0"})
        self.assertEqual(len(self.intake.leases), 1)

    def test_wrong_digest_does_not_become_a_local_receipt(self):
        def corrupted(route, token, body=None):
            reply = self.intake(route, token, body)
            return dict(reply, digest="00" * 32) if route == "result" else reply
        with patch.object(client, "api", corrupted):
            self.assertEqual(self.cli("join", "openri"), 1)
        self.assertEqual(self.packets(), {})
        self.assertEqual(self.cli("join", "openri"), 0)
        self.assertEqual(len(self.intake.leases), 1)

    def test_checkouts_and_zipapps_find_the_same_catalogue(self):
        app = self.work / "mindupload.pyz"
        with zipfile.ZipFile(app, "w") as archive:
            archive.writestr("__main__.py", "from participation.client import main\nraise SystemExit(main())")
            archive.writestr("participation/__init__.py", "")
            for name in ("client.py", "gateway.py", "gpu.py", "tasks.py", "catalog.json"):
                archive.write(ROOT / "participation" / name, "participation/" + name)
        proc = subprocess.run([sys.executable, str(app), "status"], cwd=self.work, check=True,
                              capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONUTF8": "1", "MINDUPLOAD_HOME": str(self.work / "zip-state")})
        self.assertEqual(json.loads(proc.stdout)["mode"], "unregistered")


class TransportTests(unittest.TestCase):
    def test_redirect_cannot_receive_a_second_request_or_bearer_token(self):
        conn = Mock()
        conn.getresponse.return_value.status = 307
        with patch.object(client.http.client, "HTTPSConnection", return_value=conn) as connect:
            with self.assertRaisesRegex(client.ApiError, "redirect_refused"):
                client.api("device", "x" * 43, {"projects": ["openri"], "version": CATALOG["version"]})
        connect.assert_called_once_with(client.API_HOST, timeout=20)
        conn.request.assert_called_once()
        self.assertEqual(conn.request.call_args.args[1], "/v1/device")
        conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()

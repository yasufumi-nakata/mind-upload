from argparse import Namespace
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from unittest.mock import patch

from participation import challenge, client

ROOT = Path(__file__).resolve().parents[1]
DEFINITION = challenge.definitions()[0]


def args(action, *rest, only_open=False):
    challenge_id, class_id, mask = (list(rest) + [None, None, None])[:3]
    return Namespace(action=action, open=only_open, challenge=challenge_id, class_id=class_id, mask=mask)


class ChallengeTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.posted = []
        patcher = patch.object(client, "emit", self.events.append)
        patcher.start()
        self.addCleanup(patcher.stop)

    def board(self):
        return [challenge._entry_from_definition(d) for d in challenge.definitions()]

    def test_starting_board_and_local_check(self):
        entry = self.board()[0]
        self.assertEqual([n["class"] for n in entry["classes"] if n["status"] == "open"], ["r"])
        outcome = challenge.evaluate(entry, "r", 1)
        self.assertEqual(outcome["groups"], [[0, 2, 4, 6], [1, 3, 5, 7]])
        self.assertEqual(len(outcome["separated"]), 16)
        for class_id, mask, error in [("r", 0, "invalid_mask"), ("r", 8, "invalid_mask"), ("r", True, "invalid_mask"),
                                      ("r1", 1, "unknown_class"), ("x", 1, "unknown_class")]:
            with self.subTest(class_id=class_id, mask=mask):
                self.assertEqual(challenge.evaluate(entry, class_id, mask), {"error": error})

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the official checker")
    def test_client_and_official_rules_agree(self):
        script = """
            import catalogue from "./participation/challenges.json" with { type: "json" };
            import { applyStep, evaluateStep, initialClasses } from "./participation/challenges.mjs";
            const out = catalogue.challenges.map(def => {
              const start = initialClasses(def);
              const masks = Array.from({length: 2 ** def.bits + 1}, (_, m) => m);
              const target = Object.keys(start).find(id => start[id].status === "open");
              const first = masks.map(m => evaluateStep(def, start, target, m));
              const mask = first.find(result => !result.error).mask;
              const after = applyStep(def, start, target, mask, "s").classes;
              const child = target + "0";
              const second = masks.map(m => evaluateStep(def, after, child, m));
              return { start, target, first, after, child, second };
            });
            process.stdout.write(JSON.stringify(out));
        """
        proc = subprocess.run(["node", "--input-type=module", "-e", script], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", check=True, timeout=30)
        official = json.loads(proc.stdout)
        for definition, expected in zip(challenge.definitions(), official, strict=True):
            start = challenge.initial_classes(definition)
            self.assertEqual(start, expected["start"])
            for phase, classes, target in [("first", start, expected["target"]),
                                           ("second", expected["after"], expected["child"])]:
                entry = {"bits": definition["bits"], "classes": [{"class": k, **v} for k, v in classes.items()]}
                for mask, result in enumerate(expected[phase]):
                    with self.subTest(challenge=definition["id"], phase=phase, mask=mask):
                        self.assertEqual(challenge.evaluate(entry, target, mask), result)

    def test_open_list_uses_live_availability_and_preserves_solved_history(self):
        entries = self.board()
        for node in entries[0]["classes"]:
            node["status"] = "solved"
        with patch.object(client, "gh", return_value={"challenges": entries}):
            challenge.run(args("list", only_open=True))
            self.assertEqual({e["challenge"] for e in self.events}, {e["id"] for e in entries[1:]})
            self.assertTrue(all(e["question"]["ja"] and e["open_classes"] for e in self.events))
            self.events.clear()
            challenge.run(args("list"))
            self.assertEqual(self.events[0]["status"], "solved")
        with patch.object(client, "gh", return_value=None), self.assertRaises(client.ClientError):
            challenge.run(args("list", only_open=True))

    def test_list_and_check_use_the_starting_board_until_the_ledger_publishes_one(self):
        with patch.object(client, "gh", return_value=None) as gh:
            self.assertEqual(challenge.run(args("list")), 0)
            self.assertEqual(challenge.run(args("check", DEFINITION["id"], "r", 6)), 0)
            self.assertEqual(challenge.run(args("check", DEFINITION["id"], "r", 0)), 1)
        self.assertEqual(gh.call_args_list[0].args, ("GET", challenge.BOARD))
        self.assertEqual(self.events[0]["source"], "definitions")
        self.assertEqual(self.events[0]["remaining_pairs"], 28)
        self.assertEqual(self.events[-2]["state"], "checked")
        self.assertEqual(self.events[-1], {"state": "rejected_locally", "reason": "invalid_mask"})
        with patch.object(client, "gh", return_value=None), self.assertRaises(client.ClientError):
            challenge.run(args("check", "unknown-challenge", "r", 1))

    def test_submit_posts_one_request_and_returns_the_official_reply(self):
        board = {"challenges": self.board()}
        replies = []

        def gh(method, path, data=None):
            if method == "GET" and path == challenge.BOARD:
                return board
            if method == "GET" and path == "user":
                return {"id": 9, "login": "solver-one"}
            if method == "POST" and path == client.ISSUES:
                self.posted.append(data)
                request = json.loads(data["body"].split("\n", 1)[1])
                replies.append({"user": {"id": client.BOT_ID}, "body": client.REPLY_MARK + "\n" + json.dumps(
                    {"v": 2, "kind": "step", "id": request["id"], "state": "accepted", "remaining_pairs": 12})})
                return {"number": 42}
            return None

        with patch.object(client, "gh", side_effect=gh), \
                patch.object(client, "pages", side_effect=lambda path, **q: iter(replies)):
            self.assertEqual(challenge.run(args("submit", DEFINITION["id"], "r", 1)), 0)
        self.assertEqual(len(self.posted), 1)
        body = self.posted[0]["body"]
        self.assertTrue(body.startswith(client.REQUEST_MARK + "\n"))
        request = json.loads(body.split("\n", 1)[1])
        self.assertEqual(self.posted[0]["title"], "[mindupload] " + request["id"])
        self.assertEqual({k: request[k] for k in ("v", "kind", "challenge", "class", "mask")},
                         {"v": 2, "kind": "step", "challenge": DEFINITION["id"], "class": "r", "mask": 1})
        self.assertEqual(self.events[-1]["remaining_pairs"], 12)

    def test_an_invalid_step_is_never_sent(self):
        with patch.object(client, "gh", return_value=None) as gh:
            self.assertEqual(challenge.run(args("submit", DEFINITION["id"], "r", 0)), 1)
        self.assertEqual([c.args[0] for c in gh.call_args_list], ["GET"])

    def test_the_client_may_read_the_board_but_nothing_else_new(self):
        allowed = []
        with patch.object(client.subprocess, "run", side_effect=lambda *a, **k: allowed.append(a[0]) or
                          subprocess.CompletedProcess(a[0], 1, b"", b"HTTP 404")):
            self.assertIsNone(client.gh("GET", challenge.BOARD))
            with self.assertRaises(client.ClientError):
                client.gh("GET", client.CONTENTS + "status.json?ref=participation-ledger")
        self.assertEqual(len(allowed), 1)


if __name__ == "__main__":
    unittest.main()

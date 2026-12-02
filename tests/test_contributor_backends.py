from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest
from unittest.mock import patch

from participation import gateway, gpu
from participation.tasks import CASES, TASKS, solve


class GPUBackendTests(unittest.TestCase):
    def test_invalid_seed_never_opens_a_device(self):
        for seed in (True, -1, 256, 0.5):
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                gpu.solve_gpu(seed)
        for case in (True, -1, CASES["neurocore"], 0.5):
            with self.subTest(case=case), self.assertRaises(ValueError):
                gpu._classify(case)

    def test_gpu_matches_cpu_on_available_device(self):
        try:
            gpu.gpu_name()
        except gpu.GPUUnavailable as error:
            self.skipTest(str(error))
        for seed in (0, 37, 128, 255):
            with self.subTest(seed=seed):
                self.assertEqual(gpu.solve_gpu(seed), solve("neurocore", seed))
        # Later versions reach the later cycles, which add one window per participant.
        for case in (1224, 2448 + 611, CASES["neurocore"] - 1):
            with self.subTest(case=case):
                self.assertEqual(gpu._classify(case), TASKS["neurocore"](case))


def packet(seed=0):
    return {"project": "neurocore", "seed": seed, "source": "https://mind-upload.com/projects/neurocore/#evidence-example",
            "locator": "evidence-example", "work_unit_id": "local-test", "prompt_en": "PRIVATE NOTE",
            "result": {"secret": "PRIVATE NOTE"}}


ANSWER = {"locator": "evidence-example", "observation": "The three synthetic groups contain different counts.",
          "next_check": "Repeat the same arithmetic on a different seed and compare the denominators."}
SETTINGS = {"provider": "openrouter", "allow_paid": True, "dedicated_prepaid_key": True,
            "per_request_usd": "0.201280", "daily_usd": "0.201280", "monthly_usd": "0.201280"}


class FakeService:
    """Records the single billed endpoint separately from the two free checks."""

    def __init__(self):
        self.posts = []
        self.cost = "0.0012344"
        self.input_price = "0.000001"
        self.credit = "0.201280"
        self.text = json.dumps(ANSWER)
        self.on_post = None

    def __call__(self, host, path, *, body=None, key=None):
        assert host == "openrouter.ai"
        if path.endswith("/endpoints"):
            assert body is None and key is None
            return {"data": {"id": gateway.REMOTE_MODEL, "endpoints": [{
                "tag": "anthropic", "name": gateway.REMOTE_ENDPOINT, "status": 0,
                "context_length": 200000, "pricing": {"prompt": self.input_price, "completion": "0.000005"},
            }]}}
        assert key == "mock-secret-value"
        if path == "/api/v1/key":
            assert body is None
            return {"data": {"is_management_key": False, "limit_reset": None,
                             "limit": "0.201280", "limit_remaining": self.credit}}
        assert path == "/api/v1/chat/completions"
        self.posts.append(body)
        if self.on_post:
            self.on_post()
        return {"usage": {"cost": self.cost, "is_byok": False},
                "choices": [{"finish_reason": "stop", "message": {"content": self.text}}]}


class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.state = Path(self.directory.name)
        env = patch.dict(os.environ, {"OPENROUTER_API_KEY": "mock-secret-value"})
        env.start()
        self.addCleanup(env.stop)
        self.service = FakeService()

    def call(self, seed=0, **settings):
        return gateway.run_gateway(packet(seed), self.state, {**SETTINGS, **settings})

    def test_ollama_checks_installed_digest_and_uses_only_public_material(self):
        def ollama(host, path, *, body=None):
            self.assertEqual(host, "127.0.0.1")
            if path == "/api/tags":
                return {"models": [{"name": gateway.OLLAMA_MODEL, "digest": gateway.OLLAMA_DIGEST}]}
            self.assertEqual(path, "/api/generate")
            self.assertEqual(body["model"], gateway.OLLAMA_MODEL)
            self.assertEqual(body["options"]["num_predict"], 256)
            self.assertNotIn("PRIVATE NOTE", body["prompt"])
            self.assertEqual(json.loads(body["prompt"])["synthetic_result"], solve("neurocore", 0))
            return {"done": True, "response": json.dumps(ANSWER)}

        with patch.object(gateway, "_request", side_effect=ollama):
            self.assertEqual(gateway.run_gateway(packet(), self.state, {"provider": "ollama"}), ANSWER)
        with patch.object(gateway, "_request", return_value={"models": []}) as request:
            with self.assertRaises(gateway.GatewayError):
                self.call(provider="ollama")
            request.assert_called_once()
        with patch.object(gateway, "_request") as request, self.assertRaises(gateway.GatewayError):
            gateway.run_gateway({**packet(), "source": "https://example.invalid/private"}, self.state,
                                {"provider": "ollama"})
        request.assert_not_called()

    def test_paid_reserve_settle_and_reuse_one_submission(self):
        with patch.object(gateway, "_request", side_effect=self.service):
            self.assertEqual(self.call(), ANSWER)
            self.assertEqual(self.call(), ANSWER)
        self.assertEqual(len(self.service.posts), 1)
        body = self.service.posts[0]
        self.assertEqual(body["max_tokens"], 256)
        self.assertEqual(body["provider"]["only"], ["anthropic"])
        self.assertFalse(body["provider"]["allow_fallbacks"])
        self.assertEqual(body["provider"]["max_price"], {"prompt": 1, "completion": 5, "request": 0})
        self.assertNotIn("PRIVATE NOTE", json.dumps(body))
        status = gateway.budget_status(self.state)
        self.assertEqual(status["day_committed_usd"], "0.001235")
        self.assertEqual(status["month_committed_usd"], "0.001235")
        self.assertEqual(status["unresolved_requests"], 0)
        self.assertNotIn(b"mock-secret", (self.state / "llm-budget.sqlite3").read_bytes())

    def test_no_bill_without_consent_limits_credit_and_verified_price(self):
        with patch.object(gateway, "_request", side_effect=self.service):
            for settings in ({"allow_paid": False}, {"dedicated_prepaid_key": False},
                             {"per_request_usd": ".201279"}, {"daily_usd": "NaN"}, {"monthly_usd": "0"}):
                with self.subTest(settings=settings), self.assertRaises(gateway.GatewayError):
                    self.call(**settings)
            self.service.input_price = ".0000011"
            with self.assertRaises(gateway.GatewayError):
                self.call()
            self.service.input_price = ".000001"
            self.service.credit = ".2012799"
            with self.assertRaises(gateway.GatewayError):
                self.call()
        self.assertEqual(self.service.posts, [])

    def test_unknown_bill_survives_restart_and_new_month(self):
        def timeout():
            raise gateway.GatewayError("timeout")

        self.service.on_post = timeout
        with patch.object(gateway, "_request", side_effect=self.service):
            with patch.object(gateway, "_today", return_value="2026-11-30"), self.assertRaises(gateway.GatewayError):
                self.call()
            with patch.object(gateway, "_today", return_value="2026-12-01"):
                self.assertEqual(gateway.budget_status(self.state)["day_committed_usd"], "0.201280")
                self.assertEqual(gateway.budget_status(self.state)["unresolved_requests"], 1)
                with self.assertRaises(gateway.GatewayError):
                    self.call()
                with self.assertRaises(gateway.GatewayError):
                    self.call(seed=1)
        self.assertEqual(len(self.service.posts), 1)
        with closing(sqlite3.connect(self.state / "llm-budget.sqlite3")) as db:
            self.assertEqual(db.execute("SELECT status FROM requests").fetchone(), ("outcome_unknown",))

    def test_concurrent_jobs_share_one_device_allowance(self):
        active, release = threading.Event(), threading.Event()

        def wait_for_competitor():
            active.set()
            if not release.wait(5):
                raise RuntimeError("test synchronization timeout")

        self.service.on_post = wait_for_competitor
        outcomes = []
        with patch.object(gateway, "_request", side_effect=self.service):
            runner = threading.Thread(target=lambda: outcomes.append(self.call()))
            runner.start()
            try:
                self.assertTrue(active.wait(5))
                with self.assertRaises(gateway.GatewayError):
                    self.call(seed=1)
            finally:
                release.set()
                runner.join(5)
        self.assertEqual(outcomes, [ANSWER])
        self.assertEqual(len(self.service.posts), 1)

    def test_invalid_answer_accounts_cost_and_overrun_stops_future_requests(self):
        self.service.text = "mock-secret-value private raw text"
        with patch.object(gateway, "_request", side_effect=self.service):
            with self.assertRaises(gateway.GatewayError) as failure:
                self.call()
            self.assertNotIn("mock-secret", str(failure.exception))
            with self.assertRaises(gateway.GatewayError):
                self.call()
            self.assertEqual(gateway.budget_status(self.state)["day_committed_usd"], "0.001235")
            self.service.cost = "0.25"
            with self.assertRaises(gateway.GatewayError):
                self.call(seed=1, daily_usd="1", monthly_usd="1")
            with self.assertRaises(gateway.GatewayError):
                self.call(seed=2, daily_usd="1", monthly_usd="1")
        self.assertEqual(len(self.service.posts), 2)

"""OpenRouter client, with simulated responses only. Part of G7."""

import json
import threading
import unittest
import urllib.error
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from tribunal import client
from tribunal.client import RETRY, STOP_AGENT, STOP_RUN, OpenRouterClient, Usage

KEY = "test-key-not-real"


def answer(content="Hello", finish="stop", **changes):
    return {
        "id": "gen-1",
        "model": "maker/model-a",
        "choices": [{"finish_reason": finish, "message": {"content": content}}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15,
                  "cost": 0.0123},
    } | changes


def call(response, status=200):
    """Call the client with one simulated response."""
    def post(url, headers, body, timeout):
        if isinstance(response, Exception):
            raise response
        raw = response if isinstance(response, bytes) else json.dumps(response).encode()
        return status, raw
    return OpenRouterClient(KEY, 1000, post=post).call("maker/model-a", "Question")


class Request(unittest.TestCase):
    def test_request_names_one_model_and_no_fallback(self):
        sent = []

        def post(*request):
            sent.append(request)
            return 200, json.dumps(answer()).encode()

        OpenRouterClient(f" {KEY}\n", 1000, post=post).call("maker/model-a", "Question")
        (url, headers, body, _), = sent
        self.assertEqual(url, "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(headers["Authorization"], f"Bearer {KEY}")
        self.assertEqual(json.loads(body), {
            "model": "maker/model-a",
            "messages": [{"role": "user", "content": "Question"}],
            "max_tokens": 1000,
        })

    def test_missing_key(self):
        for key in (None, "", "  "):
            with self.assertRaisesRegex(ValueError, "No OpenRouter API key"):
                OpenRouterClient(key, 1000)


class Replies(unittest.TestCase):
    def test_answer_with_reported_usage(self):
        reply = call(answer())
        self.assertEqual((reply.outcome, reply.failure, reply.text), ("answered", None, "Hello"))
        self.assertEqual((reply.model, reply.generation_id), ("maker/model-a", "gen-1"))
        self.assertEqual(reply.usage, Usage(10, 5, 15, Decimal("0.0123")))

    def test_missing_or_invalid_usage_is_never_a_number(self):
        for usage in (None, {}, "text", {"cost": "0.01", "prompt_tokens": -1,
                                         "completion_tokens": True, "total_tokens": 1.5}):
            with self.subTest(usage):
                self.assertEqual(call(answer(usage=usage)).usage, Usage())
        self.assertEqual(call(answer(usage={"cost": 0})).usage, Usage(cost=Decimal(0)))

    def test_failures(self):
        def error(code):
            return {"error": {"code": code, "message": "reason"}}

        cases = [
            (answer(""), 200, "empty answer", RETRY),
            (answer(None), 200, "empty answer", RETRY),
            (answer("Half an ans", "length"), 200, "cut off", STOP_AGENT),
            # All tokens went to hidden reasoning, as some models do.
            (answer(None, "length"), 200, "cut off", STOP_AGENT),
            (answer("Half", "content_filter"), 200, "unfinished answer", RETRY),
            (b"<html>not JSON</html>", 200, "malformed response", RETRY),
            (b"\xff\xfe", 200, "malformed response", RETRY),
            ([], 200, "malformed response", RETRY),
            (answer(choices=[]), 200, "malformed response", RETRY),
            (answer(choices=["text"]), 200, "malformed response", RETRY),
            (error(400), 400, "rejected", STOP_RUN),
            (error(401), 401, "rejected", STOP_RUN),
            (error(402), 402, "rejected", STOP_RUN),
            (error(403), 403, "rejected", STOP_RUN),
            (error(404), 404, "rejected", STOP_RUN),
            (error(408), 408, "timeout", RETRY),
            (error(429), 429, "rate limited", RETRY),
            (error(502), 502, "service error", RETRY),
            (b"", 503, "service error", RETRY),
            # Errors inside a response with status 200.
            (error(429), 200, "rate limited", RETRY),
            (error(402), 200, "rejected", STOP_RUN),
            (error("odd"), 200, "service error", RETRY),
            (answer(choices=[{"finish_reason": "error", "message": {"content": "Half"},
                              "error": {"code": 502, "message": "reason"}}]),
             200, "service error", RETRY),
            (TimeoutError(), 200, "timeout", RETRY),
            (urllib.error.URLError(TimeoutError()), 200, "timeout", RETRY),
            (urllib.error.URLError("no route"), 200, "connection failed", RETRY),
            (ConnectionResetError(), 200, "connection failed", RETRY),
        ]
        for response, status, outcome, failure in cases:
            with self.subTest(response=response, status=status):
                reply = call(response, status)
                self.assertEqual((reply.outcome, reply.failure), (outcome, failure))
                self.assertTrue(reply.detail)

    def test_usage_of_a_failed_answer_is_kept(self):
        for response in (answer(""), answer("Half", "length"),
                         answer(error={"code": 502, "message": "reason"})):
            self.assertEqual(call(response).usage.cost, Decimal("0.0123"))

    def test_key_never_appears_in_a_reply(self):
        for response in (answer(), TimeoutError(KEY), urllib.error.URLError(KEY)):
            self.assertNotIn(KEY, repr(call(response)))


class Handler(BaseHTTPRequestHandler):
    """A local stand-in for OpenRouter."""

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(429 if self.path == "/busy" else 200)
        self.end_headers()
        if self.path == "/stalled":
            self.server.release.wait(5)
        elif self.path == "/trickle":
            while not self.server.release.wait(0.05):
                try:
                    self.wfile.write(b" ")
                except OSError:
                    return
        else:
            self.wfile.write(b'{"path": "%s"}' % self.path.encode())

    def log_message(self, *args):
        pass


class RealConnection(unittest.TestCase):
    """The network code itself, against a server on this computer."""

    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.release = threading.Event()
        threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.addCleanup(self.server.release.set)

    def post(self, path, timeout=5):
        url = f"http://127.0.0.1:{self.server.server_port}{path}"
        return client._post(url, {}, b"{}", timeout)

    def test_success_and_error_status(self):
        self.assertEqual(self.post("/ok"), (200, b'{"path": "/ok"}'))
        self.assertEqual(self.post("/busy"), (429, b'{"path": "/busy"}'))

    def test_stalled_and_trickling_answers_time_out(self):
        for path in ("/stalled", "/trickle"):
            with self.subTest(path), self.assertRaises(TimeoutError):
                self.post(path, timeout=0.3)


if __name__ == "__main__":
    unittest.main()

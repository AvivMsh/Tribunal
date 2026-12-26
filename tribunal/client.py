"""The only code that calls OpenRouter.

Every call returns a Reply, also when it fails, so that no attempt can go
unrecorded.
"""

import http.client
import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from decimal import Decimal

URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS_URL = "https://openrouter.ai/api/v1/models"  # public: needs no key and costs nothing
# Seconds without data, and for a slow answer. Enough for 16,000 tokens from a model
# that writes about 27 tokens a second.
TIMEOUT = 600
MAX_LIST = 20_000_000  # bytes read of the model list; it had about 1 million in 2026

# What a failed call means for the run (SPECIFICATION.md, section 8.3).
RETRY = "retry"
STOP_AGENT = "stop agent"
STOP_RUN = "stop run"


@dataclass(frozen=True)
class Usage:
    """Figures reported by OpenRouter. None means not reported, never zero."""

    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    cost: Decimal | None = None  # US dollars


@dataclass(frozen=True)
class Reply:
    outcome: str
    failure: str | None = None  # None, RETRY, STOP_AGENT or STOP_RUN
    text: str = ""
    detail: str = ""  # explains a failure
    model: str | None = None  # the model that answered
    generation_id: str | None = None
    usage: Usage = Usage()
    latency: float = 0.0  # seconds


def fetch_models(url=MODELS_URL, timeout=15):
    """Return the entries of OpenRouter's public model list. Raises OSError or ValueError."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            data = _as_dict(json.loads(response.read(MAX_LIST)))
    except http.client.HTTPException as error:
        raise OSError(type(error).__name__) from error
    if not isinstance(data.get("data"), list):
        raise ValueError("OpenRouter's answer is not a model list")
    return data["data"]


class OpenRouterClient:
    def __init__(self, api_key, max_tokens, timeout=TIMEOUT, post=None):
        if not (api_key or "").strip():
            raise ValueError("No OpenRouter API key is set.")
        self._api_key = api_key.strip()
        self._max_tokens = max_tokens
        self._timeout = timeout
        self._post = post or _post

    def call(self, model, text):
        """Send one input to one model and return a Reply. Never retries."""
        # Only one model is named, so OpenRouter cannot switch to another.
        body = {
            "model": model,
            "messages": [{"role": "user", "content": text}],
            "max_tokens": self._max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        start = time.monotonic()
        try:
            status, raw = self._post(
                URL, headers, json.dumps(body).encode("utf-8"), self._timeout
            )
            result = _read_reply(status, raw)
        except (OSError, http.client.HTTPException) as error:
            timed_out = isinstance(getattr(error, "reason", error), TimeoutError)
            result = {
                "outcome": "timeout" if timed_out else "connection failed",
                "failure": RETRY,
                "detail": type(error).__name__,
            }
        return Reply(latency=round(time.monotonic() - start, 3), **result)


def _post(url, headers, body, timeout):
    """Return the status and body.

    `timeout` limits every wait for data, and stops an answer that trickles in.
    """
    deadline = time.monotonic() + timeout
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        response = urllib.request.urlopen(request, timeout=timeout)
    except urllib.error.HTTPError as error:
        response = error  # an error status still has a body
    with response:
        chunks = []
        while chunk := response.read1(65536):
            chunks.append(chunk)
            if time.monotonic() > deadline:
                raise TimeoutError
        return response.status, b"".join(chunks)


def _read_reply(status, raw):
    """Turn a response into the fields of a Reply."""
    try:
        data = json.loads(raw, parse_float=Decimal)
    except ValueError:
        data = None
    data = _as_dict(data)
    known = {
        "model": _as_text(data.get("model")),
        "generation_id": _as_text(data.get("id")),
        "usage": _read_usage(data.get("usage")),
    }
    choices = data.get("choices")
    choice = _as_dict(choices[0]) if isinstance(choices, list) and choices else {}

    # An error can also arrive inside a response with status 200.
    error = data.get("error") or choice.get("error")
    if status != 200 or error:
        error = _as_dict(error)
        code = error.get("code") if status == 200 else status
        return known | _read_error(code, _as_text(error.get("message")))

    text = _as_text(_as_dict(choice.get("message")).get("content")) or ""
    finish = choice.get("finish_reason")
    if finish == "length":
        return known | {"outcome": "cut off", "failure": STOP_AGENT, "text": text,
                        "detail": "the answer reached the length limit"}
    if not choice:
        return known | {"outcome": "malformed response", "failure": RETRY,
                        "detail": "the response has no answer"}
    if finish != "stop":
        return known | {"outcome": "unfinished answer", "failure": RETRY, "text": text,
                        "detail": f"finish reason: {str(finish)[:50]}"}
    if not text.strip():
        return known | {"outcome": "empty answer", "failure": RETRY,
                        "detail": "the model returned no text"}
    return known | {"outcome": "answered", "text": text}


def _read_error(code, message):
    detail = f"{code}: {(message or 'no message')[:300]}"
    if code == 408:
        return {"outcome": "timeout", "failure": RETRY, "detail": detail}
    if code == 429:
        return {"outcome": "rate limited", "failure": RETRY, "detail": detail}
    if isinstance(code, int) and 400 <= code < 500:
        # Bad key, no credit, spending cap reached, unknown model, bad request.
        return {"outcome": "rejected", "failure": STOP_RUN, "detail": detail}
    return {"outcome": "service error", "failure": RETRY, "detail": detail}


def _read_usage(usage):
    usage = _as_dict(usage)
    names = ("prompt_tokens", "completion_tokens", "total_tokens")
    tokens = {name: usage.get(name) for name in names}
    cost = usage.get("cost")
    return Usage(
        **{name: n if type(n) is int and n >= 0 else None for name, n in tokens.items()},
        cost=Decimal(cost) if type(cost) in (int, Decimal) and cost >= 0 else None,
    )


def _as_dict(value):
    return value if isinstance(value, dict) else {}


def _as_text(value):
    """Return clean text: writable as UTF-8, with \\n as the only line ending."""
    if not isinstance(value, str):
        return None
    value = value.encode("utf-8", "replace").decode("utf-8")
    return value.replace("\r\n", "\n").replace("\r", "\n")

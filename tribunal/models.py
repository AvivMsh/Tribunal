"""Decides which OpenRouter models can be chosen, from OpenRouter's public list.

A model is left out for technical reasons only, never because of its price.
"""

import logging
import re
import threading
import time
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

CONTEXT = 32000  # tokens; enough for a judge's input and a 16,000-token answer
REFRESH = 3600  # seconds until the list is loaded again
RETRY_AFTER = 60  # seconds until a failed load is tried again
# Names that start with "~" are excluded: the model behind them can change.
_ID = re.compile(r"[\w.-]+/[\w.:-]+")

log = logging.getLogger("tribunal")


@dataclass(frozen=True)
class Model:
    id: str
    name: str
    input_price: Decimal  # US dollars per million tokens
    output_price: Decimal
    free: bool


def compatible(entries, max_tokens):
    """Return the usable models of OpenRouter's list by id: free ones first, then by name."""
    models = []
    for entry in entries:
        try:
            model = _read(entry, max_tokens)
        except (AttributeError, InvalidOperation, KeyError, TypeError, ValueError):
            continue  # one odd entry must not hide the others
        if model:
            models.append(model)
    models.sort(key=lambda m: (not m.free, m.name.casefold(), m.id))
    return {model.id: model for model in models}


def _read(entry, max_tokens):
    """Return one entry as a Model, or None if the application cannot use it."""
    id, kinds = entry["id"], entry["architecture"]
    prices = {key: Decimal(value) for key, value in entry["pricing"].items()
              if isinstance(value, str)}
    usable = (
        _ID.fullmatch(id)
        and "text" in kinds["input_modalities"] and kinds["output_modalities"] == ["text"]
        and "/api/v1/chat/completions" in entry["endpoints"]
        # Routers choose a model themselves. They have this maker or no price of their own.
        and not id.startswith("openrouter/")
        and all(price.is_finite() and price >= 0 for price in prices.values())
        and "max_tokens" in entry["supported_parameters"]
        and entry["top_provider"]["max_completion_tokens"] >= max_tokens
        and entry["context_length"] >= CONTEXT
    )
    if not usable:
        return None
    return Model(id, str(entry["name"]).strip() or id, prices["prompt"] * 10**6,
                 prices["completion"] * 10**6, not any(prices.values()))


class Catalogue:
    """The usable models. Loaded when first needed, and again after an hour."""

    def __init__(self, fetch, max_tokens, clock=time.monotonic):
        self._fetch = fetch
        self._max_tokens = max_tokens
        self._clock = clock
        self._lock = threading.Lock()
        self._models = {}
        self._next = None  # when to load the list again

    def models(self):
        """Return the models by id. If loading fails, the last list stays in use."""
        with self._lock:
            if self._next is None or self._clock() >= self._next:
                try:
                    models = compatible(self._fetch(), self._max_tokens)
                    if not models:
                        raise ValueError("the list has no usable model")
                    self._models = models
                    self._next = self._clock() + REFRESH
                except (OSError, ValueError, TypeError) as error:
                    log.error("The model list could not be loaded: %s", error)
                    self._next = self._clock() + RETRY_AFTER
            return self._models


def default_of(models, preferred):
    """Return the preferred model's id if it is offered for free, or another free one's."""
    if preferred in models and models[preferred].free:
        return preferred
    return next((model.id for model in models.values() if model.free), None)


def price(amount):
    """Write a price in dollars with at least two decimals, without rounding it."""
    whole, _, cents = f"{amount.normalize():f}".partition(".")
    return f"{whole}.{cents.ljust(2, '0')}"

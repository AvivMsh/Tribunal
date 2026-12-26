"""Which models can be chosen. Uses a saved sample of OpenRouter's public list."""

import io
import json
import logging
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

from tribunal import client
from tribunal.models import REFRESH, RETRY_AFTER, Catalogue, compatible, default_of, price

SAMPLE = json.loads(Path(__file__).with_name("sample_models.json").read_text(encoding="utf-8"))["data"]


def changed(**changes):
    return SAMPLE[2] | changes  # an entry that is usable without the change


class Compatible(unittest.TestCase):
    def test_sample_keeps_free_and_paid_models_and_leaves_out_the_rest(self):
        models = compatible(SAMPLE, 16000)
        # The sample lists the 8 usable entries first, then one or more for each reason.
        self.assertEqual(set(models), {entry["id"] for entry in SAMPLE[:8]})
        self.assertEqual([model.free for model in models.values()], [True] * 2 + [False] * 6)

    def test_no_price_is_too_high(self):
        dear = changed(pricing={"prompt": "1", "completion": "5"})
        model, = compatible([dear], 16000).values()
        self.assertEqual((model.input_price, model.output_price), (10**6, 5 * 10**6))

    def test_model_with_any_fee_is_not_free(self):
        fee = changed(pricing={"prompt": "0", "completion": "0", "request": "0.01"})
        self.assertFalse(next(iter(compatible([fee], 16000).values())).free)

    def test_unusable_and_odd_entries_do_not_hide_the_others(self):
        self.assertEqual(len(compatible([SAMPLE[2]], 16000)), 1)
        odd = [None, "text", {}, changed(id=5), changed(id="no-maker"), changed(pricing=None),
               changed(pricing={"prompt": "0"}), changed(pricing={"prompt": "free", "completion": "0"}),
               changed(pricing={"prompt": "NaN", "completion": "0"}),
               changed(pricing={"prompt": "-1", "completion": "-1"}), changed(context_length=31999),
               changed(context_length=None), changed(top_provider={"max_completion_tokens": 15999}),
               changed(top_provider={"max_completion_tokens": None}), changed(supported_parameters=[]),
               changed(endpoints=["/api/v1/batches"])]
        for entry in odd:
            with self.subTest(str(entry)[:200]):
                self.assertEqual(list(compatible([entry, SAMPLE[0]], 16000)), [SAMPLE[0]["id"]])


class Choices(unittest.TestCase):
    def test_missing_default_is_replaced_by_a_free_model(self):
        models = compatible(SAMPLE, 16000)
        free = [id for id, model in models.items() if model.free]
        paid = next(id for id, model in models.items() if not model.free)
        self.assertEqual(default_of(models, free[1]), free[1])
        self.assertEqual(default_of(models, "maker/gone"), free[0])
        self.assertEqual(default_of(models, paid), paid)
        self.assertIsNone(default_of({paid: models[paid]}, "maker/gone"))

    def test_prices_are_written_in_full(self):
        for amount, text in (("0", "0.00"), ("40.00000", "40.00"), ("0.1", "0.10"),
                             ("0.0750", "0.075"), ("1E+2", "100.00")):
            self.assertEqual(price(Decimal(amount)), text)


class Loading(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        self.now = 0
        self.answers = []
        self.catalogue = Catalogue(self.fetch, 16000, lambda: self.now)

    def fetch(self):
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    def test_list_is_kept_for_an_hour_and_after_a_failure(self):
        self.answers = [SAMPLE, OSError("down"), [], SAMPLE[:1]]
        self.assertEqual(len(self.catalogue.models()), 8)
        self.now = REFRESH - 1
        self.assertEqual(len(self.catalogue.models()), 8)
        self.assertEqual(len(self.answers), 3)
        for _ in range(2):  # a failure, then an empty list
            self.now += RETRY_AFTER + 1
            self.assertEqual(len(self.catalogue.models()), 8)
        self.assertEqual(len(self.answers), 1)
        self.now += RETRY_AFTER + 1
        self.assertEqual(len(self.catalogue.models()), 1)

    def test_first_load_can_fail_and_is_tried_again(self):
        self.answers = [ValueError("not JSON"), SAMPLE]
        self.assertEqual(self.catalogue.models(), {})
        self.assertEqual(self.catalogue.models(), {})  # not asked again at once
        self.now = RETRY_AFTER
        self.assertEqual(len(self.catalogue.models()), 8)

    def test_public_list_is_read_without_the_key(self):
        def fetch(raw):
            with mock.patch("urllib.request.urlopen", return_value=io.BytesIO(raw)) as urlopen:
                result = client.fetch_models()
            self.assertEqual(urlopen.call_args.args, ("https://openrouter.ai/api/v1/models",))
            return result

        self.assertEqual(fetch(b'{"data": [1]}'), [1])
        for raw in (b"<html>", b"[]", b"{}", b'{"data": 5}', b"\xff"):
            with self.subTest(raw), self.assertRaises(ValueError):
                fetch(raw)


if __name__ == "__main__":
    unittest.main()

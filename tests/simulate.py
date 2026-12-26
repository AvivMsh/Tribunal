"""Runs the real server and page with made-up answers. No model is called.

    python -m tests.simulate [folder for the runs]

Runs go to a temporary folder unless one is given, never to runs/, so that they cannot be mistaken for real results.
"""

import sys
import tempfile
import time
from decimal import Decimal
from pathlib import Path

from waitress import serve

from tests.test_checks import ARGUMENT, RULING
from tests.test_run import IDS, FakeClient
from tribunal.client import Reply, Usage
from tribunal.server import Config, create_app

PORT = 8001
MODEL = "simulated/no-real-model"


class SimulatedClient(FakeClient):
    """Answers slowly, and gives one badly formatted answer and one that breaks a rule."""

    def __init__(self, api_key, max_tokens):
        usage = Usage(1000, 200, 1200, Decimal("0.0015"))
        ruling = RULING.replace("Lawful authority.", "Simulated ruling, not a real result.")
        super().__init__({
            id: [Reply("answered", text=ruling if id.startswith("judge") else ARGUMENT,
                       model=MODEL, usage=usage)] for id in IDS
        }, checks={"grey-worm": [["ADMIT-1"]]})
        self.script["judge-b"].insert(0, Reply("answered", text="Here is my ruling.\n\n" + ruling,
                                               model=MODEL, usage=usage))

    def call(self, model, text):
        time.sleep(1)
        return super().call(model, text)


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="tribunal-"))
    config = Config("simulated", "Simulated answers (no real models)", 1000,
                    {id: MODEL for id in IDS}, MODEL)
    app = create_app({"simulated": config}, "no-key", folder, SimulatedClient)
    print(f"Simulated Tribunal at http://127.0.0.1:{PORT}, runs in {folder}", flush=True)
    serve(app, host="127.0.0.1", port=PORT, ident=None)


if __name__ == "__main__":
    main()

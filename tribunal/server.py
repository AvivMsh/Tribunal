"""The API and the web page (SPECIFICATION.md, sections 8.4 and 8.5)."""

import logging
import re
import threading
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path

from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import HTTPException

from tribunal import storage
from tribunal.client import OpenRouterClient, fetch_models
from tribunal.inputs import ADVOCATES, JUDGES, InputError
from tribunal.models import Catalogue, default_of, price
from tribunal.run import run_agents, start_run

HERE = Path(__file__).resolve().parent
SETTINGS = HERE / "config" / "models.toml"
RUN_ID = re.compile(r"[0-9]{8}-[0-9]{6}-[0-9a-f]{4}")
log = logging.getLogger("tribunal")


class ConfigError(Exception):
    """The configuration file is not valid."""


@dataclass(frozen=True)
class Settings:
    defaults: dict  # agent id -> the model selected first
    max_tokens: int  # length limit for one answer


def load_settings(path=SETTINGS):
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        settings = Settings(data["defaults"], data["max_tokens"])
        if set(settings.defaults) != {agent.id for agent in ADVOCATES + JUDGES}:
            raise ValueError("defaults must name one model for each of the seven agents")
        if not all(isinstance(model, str) for model in settings.defaults.values()):
            raise ValueError("every default must be the name of a model")
        if type(settings.max_tokens) is not int or settings.max_tokens < 1:
            raise ValueError("max_tokens must be a positive whole number")
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise ConfigError(f"{path.name}: {error}") from error
    return settings


class Runner:
    """Runs one Tribunal at a time in the background."""

    def __init__(self, runs_folder, sleep):
        self.active = None  # the id of the run in progress
        self._runs_folder = runs_folder
        self._sleep = sleep
        self._lock = threading.Lock()

    def start(self, models, client):
        """Start a run and return its id, or None if another run is active."""
        with self._lock:
            if self.active:
                return None
            count = len(set(models.values()))
            configuration = f"{count} model{'' if count == 1 else 's'}, chosen on the page"
            run = start_run(models, configuration, self._runs_folder)
            self.active = run.id
            threading.Thread(target=self._work, args=(run, client), daemon=True).start()
            return run.id

    def _work(self, run, client):
        try:
            run_agents(run, client, self._sleep)
        except Exception:  # the saved files already say INCOMPLETE
            log.exception("Run %s stopped because of an error in the application", run.id)
        finally:
            self.active = None


def create_app(settings, api_key, runs_folder=storage.RUNS,
               make_client=OpenRouterClient, sleep=time.sleep, fetch=fetch_models):
    app = Flask(__name__, static_folder=HERE / "web", static_url_path="")
    app.config["MAX_CONTENT_LENGTH"] = 4096
    app.json.sort_keys = False
    runner = Runner(runs_folder, sleep)
    catalogue = Catalogue(fetch, settings.max_tokens)
    api_key = (api_key or "").strip()

    def folder_of(run_id):
        folder = runs_folder / run_id
        return folder if RUN_ID.fullmatch(run_id) and folder.is_dir() else None

    @app.get("/")
    def page():
        return app.send_static_file("index.html")

    @app.get("/api/models")
    def list_models():
        models = catalogue.models()
        return jsonify(
            key_set=bool(api_key),
            agents=[
                {"id": a.id, "name": a.name, "role": a.role,
                 "default": default_of(models, settings.defaults[a.id])}
                for a in ADVOCATES + JUDGES
            ],
            models=[
                {"id": m.id, "name": m.name, "free": m.free,
                 "input_price": price(m.input_price), "output_price": price(m.output_price)}
                for m in models.values()
            ],
        )

    @app.post("/api/runs")
    def start():
        # Only JSON is read: a form on another website cannot send it, so it
        # cannot start runs through a visitor's browser.
        body = request.get_json(silent=True)
        body = body if isinstance(body, dict) else {}
        if not api_key:
            return _error(503, "No OpenRouter API key is set on the server.")
        chosen, agents = body.get("models"), [a.id for a in ADVOCATES + JUDGES]
        if not isinstance(chosen, dict) or set(chosen) != set(agents):
            return _error(400, "Choose one model for each of the seven agents.")
        available = catalogue.models()
        if not available:
            return _error(503, "OpenRouter's model list could not be loaded. Try again in a minute.")
        for model in chosen.values():
            if not isinstance(model, str) or model not in available:
                return _error(400, "A chosen model is not available. Reload the page.")
        models = {id: chosen[id] for id in agents}  # in the panel's order
        try:
            run_id = runner.start(models, make_client(api_key, settings.max_tokens))
        except (InputError, storage.StorageError) as error:
            log.error("A run could not start: %s", error)
            return _error(500, f"The run could not start. {error}")
        if run_id is None:
            return _error(409, "Another run is in progress. Wait until it finishes.")
        return jsonify(id=run_id), 202

    @app.get("/api/runs")
    def list_runs():
        runs = []
        folders = runs_folder.iterdir() if runs_folder.is_dir() else []
        for folder in sorted(folders, reverse=True):
            if not folder_of(folder.name):
                continue
            running = runner.active == folder.name
            entry = {"id": folder.name, "running": running}
            try:
                protocol, budget = storage.read_run(folder)
            except (storage.StorageError, OSError, UnicodeDecodeError):
                runs.append(entry | {"status": "DAMAGED FILES"})
                continue
            total = budget["totals"]["run"]
            runs.append(entry | {
                "status": budget["status"],
                "configuration": budget["configuration"],
                "started": protocol["record"]["Started (UTC)"],
                "cost_usd": total["cost_usd"],
                "calls_without_cost": total["calls_not_reporting"]["cost_usd"],
            })
        return jsonify(runs=runs)

    @app.get("/api/runs/<run_id>")
    def show_run(run_id):
        folder = folder_of(run_id)
        if folder is None:
            return _error(404, "There is no such run.")
        # Read before the files: a run that ends in between is then still
        # reported as running, and the page asks once more.
        running = runner.active == run_id
        try:
            protocol, budget = storage.read_run(folder)
        except (storage.StorageError, OSError, UnicodeDecodeError) as error:
            log.error("Run %s cannot be read: %s", run_id, error)
            return _error(500, "This run's files are damaged and cannot be shown.")
        return jsonify(id=run_id, running=running, protocol=protocol, budget=budget)

    @app.get("/api/runs/<run_id>/files/<name>")
    def download(run_id, name):
        folder = folder_of(run_id)
        if folder is None or name not in storage.FILES or not (folder / name).is_file():
            return _error(404, "There is no such file.")
        kind = "application/json" if name.endswith(".json") else "text/markdown"
        return Response(storage.read_file(folder, name), content_type=f"{kind}; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="{run_id}-{name}"'})

    @app.errorhandler(HTTPException)
    def http_error(error):
        return _error(error.code, error.name)

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
            "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
        )
        return response

    return app


def _error(status, message):
    return jsonify(error=message), status

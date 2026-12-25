"""The API and the web page (SPECIFICATION.md, sections 8.4 and 8.5)."""

import hmac
import logging
import re
import threading
import time
import tomllib
from dataclasses import dataclass

from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import HTTPException

from tribunal import storage
from tribunal.client import OpenRouterClient
from tribunal.inputs import ADVOCATES, JUDGES, ROOT, InputError
from tribunal.run import run_agents, start_run

CONFIGS = ROOT / "config"
RUN_ID = re.compile(r"[0-9]{8}-[0-9]{6}-[0-9a-f]{4}")
MODEL = re.compile(r"[\w.-]+/[\w.:-]+")

log = logging.getLogger("tribunal")


class ConfigError(Exception):
    """A configuration file is not valid."""


@dataclass(frozen=True)
class Config:
    id: str
    title: str
    max_tokens: int  # length limit for one answer
    models: dict  # agent id -> model


def load_configs(folder=CONFIGS):
    """Return the configurations by id, one for each .toml file."""
    agents = [agent.id for agent in ADVOCATES + JUDGES]
    configs = {}
    for path in sorted(folder.glob("*.toml")):
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            title, limit, models = data["title"], data["max_tokens"], data["models"]
            if sorted(models) != sorted(agents):
                raise ValueError("it must name one model for each of the seven agents")
            for model in models.values():
                # "openrouter/..." names are routers that choose a model themselves.
                if not MODEL.fullmatch(model) or model.startswith("openrouter/"):
                    raise ValueError(f"{model!r} is not the name of one model")
            if type(limit) is not int or limit < 1:
                raise ValueError("max_tokens must be a positive whole number")
        except (KeyError, TypeError, ValueError) as error:
            raise ConfigError(f"{path.name}: {error}") from error
        ordered = {id: models[id] for id in agents}
        configs[path.stem] = Config(path.stem, str(title), limit, ordered)
    return configs


class Runner:
    """Runs one Tribunal at a time in the background."""

    def __init__(self, runs_folder, sleep):
        self.active = None  # the id of the run in progress
        self._runs_folder = runs_folder
        self._sleep = sleep
        self._lock = threading.Lock()

    def start(self, config, client):
        """Start a run and return its id, or None if another run is active."""
        with self._lock:
            if self.active:
                return None
            run = start_run(config.models, config.id, self._runs_folder)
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


def create_app(configs, api_key, access_code, runs_folder=storage.RUNS,
               make_client=OpenRouterClient, sleep=time.sleep):
    app = Flask(__name__, static_folder=ROOT / "web", static_url_path="")
    app.config["MAX_CONTENT_LENGTH"] = 4096
    app.json.sort_keys = False
    runner = Runner(runs_folder, sleep)
    api_key, access_code = (api_key or "").strip(), (access_code or "").strip()

    def folder_of(run_id):
        folder = runs_folder / run_id
        return folder if RUN_ID.fullmatch(run_id) and folder.is_dir() else None

    @app.get("/")
    def page():
        return app.send_static_file("index.html")

    @app.get("/api/configs")
    def list_configs():
        names = {agent.id: agent.name for agent in ADVOCATES + JUDGES}
        return jsonify(
            key_set=bool(api_key),
            access_code_set=bool(access_code),
            configurations=[
                {"id": c.id, "title": c.title, "max_tokens": c.max_tokens,
                 "models": {names[id]: model for id, model in c.models.items()}}
                for c in configs.values()
            ],
        )

    @app.post("/api/runs")
    def start():
        body = request.get_json(silent=True)
        body = body if isinstance(body, dict) else {}
        # The code comes first, so that nothing else is revealed without it.
        if not access_code:
            return _error(403, "Starting runs is switched off: no access code is set.")
        if not _same(body.get("access_code"), access_code):
            return _error(403, "The access code is missing or wrong.")
        if not api_key:
            return _error(503, "No OpenRouter API key is set on the server.")
        name = body.get("configuration")
        config = configs.get(name) if isinstance(name, str) else None
        if config is None:
            return _error(400, "Unknown configuration.")
        try:
            run_id = runner.start(config, make_client(api_key, config.max_tokens))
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


def _same(given, expected):
    if not isinstance(given, str):
        return False
    # Takes the same time wherever the first difference is.
    return hmac.compare_digest(given.encode("utf-8", "replace"), expected.encode("utf-8"))

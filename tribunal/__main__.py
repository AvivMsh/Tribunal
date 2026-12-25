"""Starts the application: python -m tribunal"""

import logging
import os
import sys

from waitress import serve

from tribunal.server import ConfigError, create_app, load_configs


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        configs = load_configs()
    except ConfigError as error:
        sys.exit(f"Invalid configuration: {error}")
    api_key = os.environ.get("OPENROUTER_API_KEY")
    access_code = os.environ.get("TRIBUNAL_ACCESS_CODE")
    # Only this computer can connect unless TRIBUNAL_HOST says otherwise.
    host = os.environ.get("TRIBUNAL_HOST", "127.0.0.1")
    port = int(os.environ.get("TRIBUNAL_PORT", "8000"))
    for name, value in (("OPENROUTER_API_KEY", api_key), ("TRIBUNAL_ACCESS_CODE", access_code)):
        if not value:
            print(f"{name} is not set: saved runs can be viewed, but no run can start.")
    print(f"Tribunal is running at http://{host}:{port}  (Ctrl+C stops it)", flush=True)
    serve(create_app(configs, api_key, access_code), host=host, port=port, ident=None)


if __name__ == "__main__":
    main()

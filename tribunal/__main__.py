"""Starts the application: python -m tribunal"""

import logging
import os
import sys

from waitress import serve

from tribunal.server import ConfigError, create_app, load_settings


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        settings = load_settings()
    except ConfigError as error:
        sys.exit(f"Invalid configuration: {error}")
    api_key = os.environ.get("OPENROUTER_API_KEY")
    # Only this computer can connect unless TRIBUNAL_HOST says otherwise.
    host = os.environ.get("TRIBUNAL_HOST", "127.0.0.1")
    port = int(os.environ.get("TRIBUNAL_PORT", "8000"))
    if not api_key:
        print("OPENROUTER_API_KEY is not set: saved runs can be viewed, but no run can start.")
    print(f"Tribunal is running at http://{host}:{port}  (Ctrl+C stops it)", flush=True)
    serve(create_app(settings, api_key), host=host, port=port, ident=None)


if __name__ == "__main__":
    main()

import os
from pathlib import Path
from typing import List

import yaml
from dotenv import dotenv_values
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Open CORS: the assignment requires this endpoint to be reachable from
# an arbitrary grader-hosted page, so we allow any origin here (GET-only).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).parent

DEFAULTS = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}


def load_yaml_layer() -> dict:
    path = BASE_DIR / "config.development.yaml"
    if path.exists():
        with open(path) as f:
            return yaml.safe_load(f) or {}
    return {}


def load_dotenv_layer() -> dict:
    """Parse the .env file layer WITHOUT mutating real process env vars,
    so it stays a distinct layer from the real OS-env layer below."""
    path = BASE_DIR / ".env"
    raw = dotenv_values(str(path)) if path.exists() else {}
    mapped = {}
    for k, v in raw.items():
        if k == "NUM_WORKERS":
            mapped["workers"] = v
        elif k.startswith("APP_"):
            mapped[k[len("APP_") :].lower()] = v
        else:
            mapped[k.lower()] = v
    return mapped


def load_os_env_layer() -> dict:
    mapped = {}
    for k, v in os.environ.items():
        if k.startswith("APP_"):
            mapped[k[len("APP_") :].lower()] = v
    return mapped


def coerce(key: str, value):
    if key in ("port", "workers"):
        return int(value)
    if key == "debug":
        return str(value).strip().lower() in ("true", "1", "yes", "on")
    return str(value)


@app.get("/effective-config")
async def effective_config(overrides: List[str] = Query(default=[], alias="set")):
    merged = {}
    merged.update(DEFAULTS)
    merged.update(load_yaml_layer())
    merged.update(load_dotenv_layer())
    merged.update(load_os_env_layer())

    for item in overrides:
        if "=" in item:
            k, v = item.split("=", 1)
            merged[k] = v

    result = {k: coerce(k, v) for k, v in merged.items()}
    result["api_key"] = "****"

    return result


@app.get("/")
async def root():
    return {"status": "ok"}

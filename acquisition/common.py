"""Shared HTTP and export utilities for the acquisition commands."""

import csv
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def run_id():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def configure_logging(name, file_logging=True):
    handlers = [logging.StreamHandler()]
    if file_logging:
        log_dir = ROOT / "logs"
        log_dir.mkdir(exist_ok=True)
        handlers.append(logging.FileHandler(log_dir / f"{name}.log", encoding="utf-8"))
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=handlers,
    )


def session(user_agent, retries=2):
    client = requests.Session()
    client.headers["User-Agent"] = user_agent
    # Never retry an access denial or rate-limit response automatically.
    retry = Retry(total=retries, backoff_factor=2, status_forcelist=(500, 502, 503, 504),
                  allowed_methods={"GET"}, respect_retry_after_header=False, raise_on_status=False)
    client.mount("https://", HTTPAdapter(max_retries=retry))
    return client


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

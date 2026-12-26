"""Dateien lesen/schreiben und Live-Preise bei SerpApi abfragen."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

from . import config, core

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
HISTORY = DATA / "history.jsonl"
DEALS = DATA / "deals.json"
SCAN = DATA / "scan.jsonl"
CANDIDATES = DATA / "candidates.json"
WATCHES = DATA / "watches.json"
WATCH_LOG = DATA / "watch_log.jsonl"
OUT = ROOT / "docs" / "index.html"


def load_history() -> list[dict]:
    if not HISTORY.exists():
        return []
    return [json.loads(line) for line in HISTORY.read_text(encoding="utf-8").splitlines() if line.strip()]


def append_history(rows: list[dict]) -> None:
    DATA.mkdir(exist_ok=True)
    with HISTORY.open("a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_deals() -> list[dict]:
    return json.loads(DEALS.read_text(encoding="utf-8")) if DEALS.exists() else []


def save_deals(deals: list[dict]) -> None:
    DATA.mkdir(exist_ok=True)
    DEALS.write_text(json.dumps(deals, ensure_ascii=False, indent=1), encoding="utf-8")


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    DATA.mkdir(exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def load_candidates() -> list[dict]:
    return json.loads(CANDIDATES.read_text(encoding="utf-8")) if CANDIDATES.exists() else []


def fetch(search: core.Search, key: str) -> dict:
    params = {
        "engine": "google_flights",
        "departure_id": search.origin or config.ORIGIN,
        "arrival_id": search.dest,
        "outbound_date": search.outbound,
        "return_date": search.inbound,
        "currency": config.CURRENCY,
        "hl": config.LANG,
        "gl": config.COUNTRY,
        "api_key": key,
    }
    url = config.SERPAPI_URL + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_watches() -> list[dict]:
    return json.loads(WATCHES.read_text(encoding="utf-8")) if WATCHES.exists() else []


def append_jsonl(path: Path, rows: list[dict]) -> None:
    DATA.mkdir(exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def latest_by(rows: list[dict], key: str) -> dict:
    """Neuester Eintrag je Schlüssel (z. B. je Preiswächter-Kennung)."""
    out = {}
    for r in rows:
        k = r.get(key)
        if k and (k not in out or r["checked_at"] >= out[k]["checked_at"]):
            out[k] = r
    return out

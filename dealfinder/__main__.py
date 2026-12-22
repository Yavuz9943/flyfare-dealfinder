"""Flyfare Deal-Finder.

Befehle:
  python -m dealfinder run      Preise abfragen, Deals finden, Übersicht bauen
  python -m dealfinder report   nur die Übersicht neu bauen
  python -m dealfinder budget   zeigt, wie viele Suchen pro Monat nötig wären
  python -m dealfinder demo     Übersicht mit Beispieldaten (ohne API-Schlüssel)

Schlüssel kommen aus Umgebungsvariablen – niemals in den Code schreiben:
  SERPAPI_KEY           Live-Preise mit Googles Preisspanne (Nachprüfung)
  TRAVELPAYOUTS_TOKEN   kostenloser Vorfilter über alle Ziele und Monate
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import config, core, report, scanner

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
HISTORY = DATA / "history.jsonl"
DEALS = DATA / "deals.json"
SCAN = DATA / "scan.jsonl"
CANDIDATES = DATA / "candidates.json"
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
        "departure_id": config.ORIGIN,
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


def keep_active(deals: list[dict], today: dt.date) -> list[dict]:
    """Nur Deals behalten, deren Abflug noch in der Zukunft liegt und die
    höchstens 7 Tage alt sind; pro Strecke+Datum nur den neuesten."""
    newest = {}
    for d in deals:
        if d["outbound"] <= today.isoformat():
            continue
        if (today - dt.date.fromisoformat(d["checked_at"][:10])).days > 7:
            continue
        k = (d["dest"], d["outbound"], d["inbound"])
        if k not in newest or d["checked_at"] > newest[k]["checked_at"]:
            newest[k] = d
    return sorted(newest.values(), key=lambda d: -d["discount"])


def cmd_run() -> int:
    key = os.environ.get("SERPAPI_KEY")
    token = os.environ.get("TRAVELPAYOUTS_TOKEN")
    if not key and not token:
        print("Fehler: weder SERPAPI_KEY noch TRAVELPAYOUTS_TOKEN ist gesetzt.")
        return 1
    limit = int(os.environ.get("MAX_SEARCHES", config.MAX_SEARCHES_PER_RUN))
    today = dt.date.today()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    # 1. Kostenloser Scan über alle Ziele und Monate
    cands = []
    if token:
        scan_hist = scanner.trim(load_jsonl(SCAN), today)
        rows, scan_errors = scanner.scan(token, today, now)
        cands = scanner.candidates(rows, scan_hist)
        write_jsonl(SCAN, scan_hist + rows)
        CANDIDATES.write_text(json.dumps(cands[:30], ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Scan: {len(rows)} Monatsbestpreise, {len(cands)} Kandidaten, {scan_errors} Fehler.")

    # 2. Live-Prüfung mit SerpApi: erst die Kandidaten, dann die normale Runde
    history = load_history()
    new_rows, new_deals, errors = [], [], 0
    if key:
        seen, searches = set(), []
        for s in [core.Search(c["dest"], c["outbound"], c["inbound"]) for c in cands] + core.plan_searches(today):
            k = (s.dest, s.outbound, s.inbound)
            if k not in seen:
                seen.add(k)
                searches.append(s)
        searches = searches[:limit]
        print(f"{len(searches)} Live-Prüfungen (Grenze {limit}).")
        for s in searches:
            try:
                data = fetch(s, key)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
                errors += 1
                print(f"  {s.dest}: Fehler – {e}")
                continue
            if data.get("error"):
                errors += 1
                print(f"  {s.dest}: SerpApi meldet – {data['error']}")
                continue
            row = core.parse_response(data, s, now).to_dict()
            new_rows.append(row)
            deal = core.evaluate(row, history + new_rows)
            mark = f"DEAL −{deal['discount']:.0%}" if deal else ""
            print(f"  {s.dest} {s.outbound}–{s.inbound}: {row['price']} € {mark}")
            if deal:
                new_deals.append(deal)
        append_history(new_rows)

    save_deals(keep_active(load_deals() + new_deals, today))
    report.build(OUT, load_deals(), load_history(), now, demo=False, candidates=load_candidates())
    print(f"Fertig: {len(new_rows)} Live-Preise, {len(new_deals)} neue Deals, {errors} Fehler.")
    return 0


def cmd_report() -> int:
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    report.build(OUT, load_deals(), load_history(), now, demo=False, candidates=load_candidates())
    print(f"Übersicht gebaut: {OUT}")
    return 0


def cmd_budget() -> int:
    total = core.monthly_budget()
    print(f"Alle {len(config.DESTINATIONS)} Ziele nach Stufenplan: ca. {total} Suchen in 30 Tagen.")
    print(f"Mit Grenze {config.MAX_SEARCHES_PER_RUN}/Lauf und 2 Läufen am Tag: ca. {config.MAX_SEARCHES_PER_RUN * 60} Suchen.")
    print(f"Kostenloser Scan: {len(config.DESTINATIONS) * config.SCAN_MONTHS_AHEAD} Abfragen pro Lauf (Travelpayouts).")
    return 0


def cmd_demo() -> int:
    from . import demo
    deals, history, cands = demo.sample()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    out = ROOT / "docs" / "demo.html"
    report.build(out, deals, history, now, demo=True, candidates=cands)
    print(f"Demo-Übersicht gebaut: {out}")
    return 0


def main(argv: list[str]) -> int:
    cmds = {"run": cmd_run, "report": cmd_report, "budget": cmd_budget, "demo": cmd_demo}
    if len(argv) < 2 or argv[1] not in cmds:
        print(__doc__)
        return 2
    return cmds[argv[1]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv))

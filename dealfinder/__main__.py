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

from . import config, core, report, scanner, season, watch
from .store import (CANDIDATES, OUT, ROOT, SCAN, WATCH_LOG, append_history, append_jsonl, fetch,
                    latest_by, load_candidates, load_deals, load_history, load_jsonl, load_watches,
                    save_deals, write_jsonl)


def keep_active(deals: list[dict], today: dt.date) -> list[dict]:
    """Nur Deals behalten, deren Abflug noch in der Zukunft liegt und die
    höchstens 7 Tage alt sind; pro Strecke+Datum nur den neuesten."""
    newest = {}
    for d in deals:
        if "tier" not in d:  # nach alter Regel bewertet
            continue
        if d["outbound"] <= today.isoformat():
            continue
        if (today - dt.date.fromisoformat(d["checked_at"][:10])).days > 7:
            continue
        k = (d["dest"], d["outbound"], d["inbound"])
        if k not in newest or d["checked_at"] > newest[k]["checked_at"]:
            newest[k] = d
    return sorted(newest.values(), key=lambda d: (core.TIER_ORDER.get(d.get("tier"), 3), -d["discount"]))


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
    scan_hist = scanner.trim(load_jsonl(SCAN), today)
    if token:
        rows, scan_errors = scanner.scan(token, today, now)
        cands = scanner.candidates(rows, scan_hist)
        scan_hist = scanner.trim(scan_hist + rows, today)
        write_jsonl(SCAN, scan_hist)
        CANDIDATES.write_text(json.dumps(cands[:30], ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Scan: {len(rows)} Monatsbestpreise, {len(cands)} Kandidaten, {scan_errors} Fehler.")

    prof = season.profile(scan_hist)

    # 2. Live-Prüfung mit SerpApi: erst die Kandidaten, dann die normale Runde
    history = load_history()
    new_rows, new_deals, errors = [], [], 0
    if key:
        run = 0 if dt.datetime.now(dt.timezone.utc).hour < 12 else 1   # Morgen- oder Abendlauf
        # a) Preiswächter zuerst: jede Kundenreise einmal am Tag
        watches = watch.for_run(watch.due(load_watches(), today), limit, run)
        errors += check_watches(watches, key, today, now)
        budget = limit - len(watches)
        # b) Rest: Hälfte für Scan-Kandidaten, dann Rotation über alle Ziele
        picks = []
        if budget > 0:
            picks = [core.Search(c["dest"], c["outbound"], c["inbound"]) for c in cands][:max(1, budget // 2)]
            picks += core.plan_searches(today, budget, run)
        limit = budget
        seen, searches = set(), []
        for s in picks:
            k = (s.dest, s.outbound, s.inbound)
            if k not in seen:
                seen.add(k)
                searches.append(s)
        searches = searches[:max(limit, 0)]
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
            deal = core.evaluate(row, history + new_rows, season.season_of(s.dest, s.outbound, prof))
            mark = f"{deal['tier']} −{deal['discount']:.0%}" if deal else ""
            print(f"  {s.dest} {s.outbound}–{s.inbound}: {row['price']} € {mark}")
            if deal:
                new_deals.append(deal)
        append_history(new_rows)

    save_deals(keep_active(load_deals() + new_deals, today))
    report.build(OUT, load_deals(), load_history(), now, demo=False, candidates=load_candidates(),
                 season_prof=prof, watches=watch_status(today))
    print(f"Fertig: {len(new_rows)} Live-Preise, {len(new_deals)} neue Deals, {errors} Fehler.")
    return 0


def check_watches(watches: list[dict], key: str, today: dt.date, now: str) -> int:
    """Kundenreisen live prüfen, Empfehlung + fertige WhatsApp-Nachricht speichern."""
    if not watches:
        return 0
    prev = latest_by(load_jsonl(WATCH_LOG), "watch_id")
    rows, errors = [], 0
    for w in watches:
        try:
            data = fetch(watch.to_search(w), key)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            print(f"  Preiswächter {w['id']}: Fehler – {e}")
            errors += 1
            continue
        if data.get("error"):
            print(f"  Preiswächter {w['id']}: SerpApi meldet – {data['error']}")
            errors += 1
            continue
        row = core.parse_response(data, watch.to_search(w), now).to_dict()
        adv = watch.advise(w, row, prev.get(w["id"]), today)
        rows.append({**row, "watch_id": w["id"], "persons": w.get("persons", 1), **adv,
                     "message": watch.message(w, row, adv)})
        print(f"  Preiswächter {w['id']} {w['dest']}: {row['price']} € → {adv['rec']}" + (" (MELDEN)" if adv["alert"] else ""))
    append_jsonl(WATCH_LOG, rows)
    return errors


def watch_status(today: dt.date) -> list[dict]:
    """Neuester Stand je aktiver Kundenreise (für die Übersicht)."""
    active = {w["id"] for w in watch.due(load_watches(), today)}
    latest = latest_by(load_jsonl(WATCH_LOG), "watch_id")
    return [latest[i] for i in sorted(active) if i in latest]


def cmd_report() -> int:
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    prof = season.profile(load_jsonl(SCAN))
    report.build(OUT, load_deals(), load_history(), now, demo=False, candidates=load_candidates(),
                 season_prof=prof, watches=watch_status(dt.date.today()))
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
    deals, history, cands, prof = demo.sample()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    out = ROOT / "docs" / "demo.html"
    report.build(out, deals, history, now, demo=True, candidates=cands, season_prof=prof)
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

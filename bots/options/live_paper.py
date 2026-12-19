#!/usr/bin/env python3
"""Paper step for the SPY RSI(2) call debit spread. Safe to run several times a day.

Paper only. Yahoo Finance public bars and option chain. No broker, no API key, no order.
"""
import argparse
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bots.options.engine import apply_live, fetch_spot_and_chain, fresh_state
from bots.paper_http import append_jsonl, checkpoint, iso_now, read_json, write_json
from bots.stocks.engine import completed_frames, fetch_history, latest_irx

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
STATE = os.path.join(DATA, "options_state.json")
LOG = os.path.join(DATA, "options_log.jsonl")
EQUITY = os.path.join(DATA, "options_equity.csv")


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Paper-only SPY debit_rsi2 options book")
    parser.add_argument("--dry-run", action="store_true", help="Fetch and decide, print JSON, write nothing")
    return parser.parse_args(argv)


def append_equity(path, row):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    new_file = not os.path.exists(path)
    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(row.keys()))
        if new_file:
            writer.writeheader()
        writer.writerow(row)
        f.flush()
        os.fsync(f.fileno())


def json_safe(obj):
    def default(value):
        if hasattr(value, "item"):
            try:
                return value.item()
            except Exception:
                pass
        return str(value)

    return json.loads(json.dumps(obj, default=default))


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    print(f"options paper {iso_now()} dry_run={args.dry_run}", flush=True)
    frames = fetch_history(("SPY", "^IRX"))
    spy = completed_frames({"SPY": frames["SPY"]})["SPY"]
    irx_pct = latest_irx(frames)
    print(f"  SPY completed bars {len(spy)} last {spy.index[-1].date()} IRX {irx_pct}", flush=True)
    chain = fetch_spot_and_chain()
    print(
        f"  spot {chain.get('spot')} expiry {chain.get('expiry')} dte {chain.get('dte')} "
        f"calls {0 if chain.get('calls') is None else len(chain['calls'])}",
        flush=True,
    )

    state = read_json(STATE) or fresh_state()
    if state.get("arm") != "debit_rsi2":
        state = fresh_state()
    report = apply_live(state, frames["SPY"], irx_pct, chain)
    state["last_run_at"] = iso_now()
    state["paper_only"] = True
    state["last_spot"] = report["spot"]
    state["irx_pct"] = irx_pct

    payload = {
        "paper_only": True,
        "dry_run": bool(args.dry_run),
        "generated_at": iso_now(),
        "arm": "debit_rsi2",
        "now_et": report["now_et"],
        "window": report["window"],
        "after_close": report["after_close"],
        "spot": report["spot"],
        "irx_pct": irx_pct,
        "bar_date": report["bar_date"],
        "signal": report["signal"],
        "pending": report["pending"],
        "preview": report["preview"],
        "events": report["events"],
        "notes": report["notes"],
        "equity_usd": report["equity_usd"],
        "cash": report["cash"],
        "position": report["position"],
    }
    print(
        f"window {report['window']} equity {report['equity_usd']} cash {report['cash']} "
        f"pending {report['pending']} notes {report['notes']}",
        flush=True,
    )
    if args.dry_run:
        print(json.dumps(json_safe(payload), indent=2), flush=True)
        return 0

    write_json(STATE, json_safe(state))
    append_jsonl(LOG, {
        "logged_at": iso_now(),
        "event": "run",
        "window": report["window"],
        "bar_date": report["bar_date"],
        "equity_usd": report["equity_usd"],
        "cash": report["cash"],
        "pending": report["pending"],
        "notes": report["notes"],
        "events": report["events"],
        "preview": report["preview"],
        "position": report["position"],
    })
    for event in report["events"]:
        append_jsonl(LOG, {"logged_at": iso_now(), "event": event.get("side") or "event", **event})
    append_equity(EQUITY, {
        "logged_at": iso_now(),
        "bar_date": report["bar_date"],
        "equity_usd": report["equity_usd"],
        "cash": report["cash"],
        "spot": report["spot"],
        "in_position": bool(report["position"]),
    })
    checkpoint()
    return 0


if __name__ == "__main__":
    sys.exit(main())

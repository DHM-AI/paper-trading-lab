#!/usr/bin/env python3
"""Daily paper step for the US ETF books. Safe to re-run on the same bar.

Paper only. Yahoo Finance public bars. No broker, no API key, no order.
"""
import argparse
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bots.paper_http import append_jsonl, checkpoint, iso_now, read_json, write_json
from bots.stocks.engine import ARMS, apply_live, fetch_history, fresh_state

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
STATE = os.path.join(DATA, "stocks_state.json")
LOG = os.path.join(DATA, "stocks_log.jsonl")
EQUITY = os.path.join(DATA, "stocks_equity.csv")
TICKERS = ("SPY", "QQQ", "IWM", "^IRX")


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Paper-only US ETF RSI(2) books")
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
    return json.loads(json.dumps(obj, default=str))


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    print(f"stocks paper {iso_now()} dry_run={args.dry_run}", flush=True)
    frames = fetch_history(TICKERS)
    for ticker, frame in frames.items():
        print(f"  {ticker} bars {len(frame)} last {frame.index[-1].date()}", flush=True)

    state = read_json(STATE) or fresh_state()
    if not state.get("arms"):
        state = fresh_state()
    report = apply_live(state, frames)
    state["last_run_at"] = iso_now()
    state["paper_only"] = True
    state["signals"] = report["signals"]
    state["latest_bar"] = report["latest_bar"]

    payload = {
        "paper_only": True,
        "dry_run": bool(args.dry_run),
        "generated_at": iso_now(),
        "latest_bar": report["latest_bar"],
        "already_processed": report["already_processed"],
        "bars_processed": report["bars_processed"],
        "irx_pct": report["irx_pct"],
        "signals": report["signals"],
        "events": report["events"],
        "equity_usd": report["equity_usd"],
        "arms": {
            name: {
                "equity_usd": state["arms"][name]["equity_usd"],
                "net_pct": state["arms"][name].get("net_pct"),
                "trades": state["arms"][name].get("trades"),
                "fees_usd": state["arms"][name].get("fees_usd"),
                "positions": state["arms"][name].get("positions"),
            }
            for name in ARMS
        },
    }
    print(
        f"bar {report['latest_bar']} processed {report['bars_processed'] or 'none'} "
        f"equity rsi2_spy {report['equity_usd']['rsi2_spy']} "
        f"rsi2_3etf {report['equity_usd']['rsi2_3etf']} "
        f"spy_bh {report['equity_usd']['spy_bh']}",
        flush=True,
    )
    if args.dry_run:
        print(json.dumps(json_safe(payload), indent=2), flush=True)
        return 0

    write_json(STATE, state)
    log_row = {
        "logged_at": iso_now(),
        "event": "run",
        "latest_bar": report["latest_bar"],
        "bars_processed": report["bars_processed"],
        "already_processed": report["already_processed"],
        "irx_pct": report["irx_pct"],
        "equity_usd": report["equity_usd"],
        "signals": report["signals"],
        "events": report["events"],
    }
    append_jsonl(LOG, log_row)
    for event in report["events"]:
        append_jsonl(LOG, {"logged_at": iso_now(), "event": "fill", **event})
    append_equity(EQUITY, {
        "logged_at": iso_now(),
        "bar_date": report["latest_bar"],
        "rsi2_spy": report["equity_usd"]["rsi2_spy"],
        "rsi2_3etf": report["equity_usd"]["rsi2_3etf"],
        "spy_bh": report["equity_usd"]["spy_bh"],
        "irx_pct": report["irx_pct"],
    })
    checkpoint()
    return 0


if __name__ == "__main__":
    sys.exit(main())

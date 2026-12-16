#!/usr/bin/env python3
"""One daily paper decision for the trend books. Safe to run every hour.

The decision for a UTC date is taken once, after 00:05. A later hour the same
day only refreshes the heartbeat. Missed dates are replayed in order.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from datetime import datetime, timedelta, timezone

from bots.paper_http import checkpoint, get_json, iso_now, read_json, write_json, append_jsonl
from bots.trend.engine import COINS, COINBASE, apply_live, fetch_books, fresh_state

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
STATE = os.path.join(DATA, "state.json")
EQUITY = os.path.join(DATA, "equity.jsonl")


def spot_quotes():
    out = {}
    for coin in COINS:
        try:
            payload = get_json(f"{COINBASE}/products/{coin}-USD/ticker")
            out[coin] = float(payload["price"])
        except Exception as exc:
            print(f"spot {coin} skipped: {exc}", flush=True)
    return out


def main():
    now = datetime.now(timezone.utc)
    state = read_json(STATE) or fresh_state()
    if not state.get("books"):
        state = fresh_state()
    start = now.date() - timedelta(days=800)
    print(f"trend paper {iso_now()} decision due through {now.date().isoformat()}", flush=True)
    series = fetch_books(now.timestamp(), start=start)
    before = state.get("last_decision_date")
    n_before = len(state.get("equity") or [])
    changed = apply_live(state, series, now)
    state["last_run_at"] = iso_now()
    state["spot_usd"] = spot_quotes()
    write_json(STATE, state)
    for row in (state.get("equity") or [])[n_before:]:
        append_jsonl(EQUITY, row)
    eq = state.get("equity_usd") or {}
    print(
        f"decision {state.get('last_decision_date')} changed {changed} "
        f"equity A {eq.get('A')} B {eq.get('B')} buy_and_hold {eq.get('buy_and_hold')} "
        f"positions A {((state.get('positions') or {}).get('A'))}",
        flush=True,
    )
    if before == state.get("last_decision_date") and not changed:
        print("already decided this session", flush=True)
    checkpoint()
    return 0


if __name__ == "__main__":
    sys.exit(main())

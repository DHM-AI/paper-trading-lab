#!/usr/bin/env python3
"""Write data/trend/backtest.json for 2022-01-01 through the latest daily decision.

Paper only. Coinbase public daily candles. No API key.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
from datetime import datetime, timezone

from bots.paper_http import iso_now, read_json, write_json
from bots.trend.engine import build_backtest, fetch_books


def main(argv=None):
    parser = argparse.ArgumentParser(description="Paper backtest of the BTC/ETH/SOL trend books")
    parser.add_argument("--out", default=os.path.join(ROOT, "bots", "trend", "data", "backtest.json"))
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)
    print(f"fetching Coinbase daily candles for a backtest through {now.date().isoformat()}", flush=True)
    series = fetch_books(now.timestamp())
    for coin, rows in series.items():
        print(f"  {coin} candles {len(rows)} last {rows[-1][0]}", flush=True)
    report = build_backtest(series, now_ts=now.timestamp())
    report["generated_at"] = iso_now()
    previous = read_json(args.out) or {}
    prev = dict(previous)
    prev.pop("generated_at", None)
    cur = dict(report)
    cur.pop("generated_at", None)
    if previous and prev == cur:
        print(f"backtest unchanged, keeping {args.out}", flush=True)
        return 0
    write_json(args.out, report)
    for name, arm in report["arms"].items():
        hold = arm["buy_and_hold"]
        print(
            f"arm {name} cagr {arm['cagr_pct']}% max_dd {arm['max_drawdown_pct']}% "
            f"trades {arm['trades']} end ${arm['end_equity_usd']} | "
            f"buy-and-hold cagr {hold['cagr_pct']}% max_dd {hold['max_drawdown_pct']}% "
            f"end ${hold['end_equity_usd']}",
            flush=True,
        )
    print(f"wrote {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

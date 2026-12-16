#!/usr/bin/env python3
"""Log current annualized funding and extend the paper carry backfill.

Public funding history only. OKX, then Binance USDM, then Bybit.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bots.paper_http import checkpoint, iso_now, read_json, write_json
from bots.carry.engine import build_result, fetch_history

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FUNDING = os.path.join(DATA, "funding.json")
RESULT = os.path.join(DATA, "result.json")


def main():
    print(f"carry paper {iso_now()}", flush=True)
    stored = read_json(FUNDING) or {}
    source, by_coin, quotes, errors, complete = fetch_history(stored)
    write_json(FUNDING, {
        "paper_only": True,
        "source": source,
        "complete": complete,
        "coins": by_coin,
    })
    result = build_result(source, by_coin, quotes, errors)
    result["generated_at"] = iso_now()
    result["history_complete"] = complete
    write_json(RESULT, result)
    print(
        f"source {source} events {result['events']} {result['first_time']} -> {result['last_time']} "
        f"equity ${result['equity_usd']} pnl ${result['pnl_usd']} "
        f"funding ${result['funding_usd']} fees ${result['fees_usd']} trades {result['trades']}",
        flush=True,
    )
    for coin, row in result["coins"].items():
        print(
            f"  {coin} latest {row['annualized_latest']} 7d {row['annualized_7d']} "
            f"in_position {row['in_position']} equity ${row['equity_usd']} trades {row['trades']}",
            flush=True,
        )
    checkpoint()
    return 0


if __name__ == "__main__":
    sys.exit(main())

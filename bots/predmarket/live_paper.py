#!/usr/bin/env python3
"""Log short-term crypto up/down books once a minute, then score two paper rules.

No wallet, no key, no order. Polymarket public Gamma/CLOB, Kalshi public
markets when they answer, Coinbase public spot.
"""
import argparse, os, signal, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bots.paper_http import append_jsonl, checkpoint, iso_now, read_json, read_jsonl, write_json
from bots.predmarket.engine import (
    coinbase_spot,
    discover_kalshi,
    discover_polymarket,
    evaluate_rules,
    kalshi_series_list,
    polymarket_winner,
    quote_polymarket,
    resolve_kalshi,
    resolve_polymarket,
    snapshot_row,
)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SNAPSHOTS = os.path.join(DATA, "snapshots.jsonl")
RESOLUTIONS = os.path.join(DATA, "resolutions.jsonl")
RULES = os.path.join(DATA, "rules.json")
STATE = os.path.join(DATA, "state.json")


def parse_minutes(argv):
    parser = argparse.ArgumentParser(description="Paper-only prediction-market logger")
    parser.add_argument("--minutes", type=float, default=60.0)
    args = parser.parse_args(argv)
    if args.minutes != args.minutes or args.minutes <= 0:
        raise SystemExit("minutes must be a positive number")
    return float(args.minutes)


def load_state():
    state = read_json(STATE) or {}
    state.setdefault("markets", {})
    state.setdefault("snapshots", 0)
    state.setdefault("kalshi_errors", [])
    resolutions = {}
    for row in read_jsonl(RESOLUTIONS):
        if row.get("market_id") and row.get("winner"):
            resolutions[row["market_id"]] = row
    return state, resolutions


def remember(state, market, now):
    mid = market["market_id"]
    prev = state["markets"].get(mid) or {}
    state["markets"][mid] = {
        "market_id": mid,
        "venue": market["venue"],
        "asset": market["asset"],
        "window": market["window"],
        "question": market.get("question"),
        "end_ts": market.get("end_ts"),
        "first_seen": prev.get("first_seen") or iso_now(),
        "last_seen": iso_now(),
    }


def record_resolution(resolutions, market_id, winner, venue):
    if not winner or market_id in resolutions:
        return False
    row = {"market_id": market_id, "winner": winner, "venue": venue, "resolved_at": iso_now()}
    append_jsonl(RESOLUTIONS, row)
    resolutions[market_id] = row
    print(f"resolved {market_id} {winner}", flush=True)
    return True


def write_rules(state, resolutions):
    snapshots = read_jsonl(SNAPSHOTS)
    report = evaluate_rules(snapshots, resolutions)
    report["generated_at"] = iso_now()
    report["snapshots"] = state.get("snapshots") or len(snapshots)
    report["markets_found"] = len(state.get("markets") or {})
    report["markets"] = list((state.get("markets") or {}).values())
    report["kalshi_errors"] = state.get("kalshi_errors") or []
    write_json(RULES, report)
    return report


def sample(state, resolutions, series, spots):
    now = time.time()
    wrote = 0
    for asset, product in (("BTC", "BTC-USD"), ("ETH", "ETH-USD")):
        try:
            spots[asset] = coinbase_spot(product)
        except Exception as exc:
            print(f"spot {asset} {exc}", flush=True)
    try:
        markets = discover_polymarket(now)
    except Exception as exc:
        markets = []
        print(f"polymarket discover {exc}", flush=True)
    kalshi, errors = discover_kalshi(series, now)
    state["kalshi_errors"] = [str(e)[:180] for e in errors]
    if errors and not kalshi:
        print("kalshi " + "; ".join(state["kalshi_errors"]), flush=True)
    for market in markets:
        remember(state, market, now)
        winner = resolve_polymarket(market)
        if winner:
            record_resolution(resolutions, market["market_id"], winner, "polymarket")
            continue
        if market["end_ts"] < now - 15:
            continue
        try:
            outcomes = quote_polymarket(market)
        except Exception as exc:
            print(f"quote {market['market_id']} {exc}", flush=True)
            outcomes = {}
        if not outcomes:
            continue
        row = snapshot_row(market, outcomes, spots.get(market["asset"]), now)
        append_jsonl(SNAPSHOTS, row)
        state["snapshots"] += 1
        wrote += 1
    for market in kalshi:
        remember(state, market, now)
        if market["end_ts"] < now - 15:
            continue
        row = snapshot_row(market, market.get("outcomes_quote") or {}, spots.get(market["asset"]), now)
        append_jsonl(SNAPSHOTS, row)
        state["snapshots"] += 1
        wrote += 1
    # The list query drops a market after it closes. Keep asking the slug URL
    # for every ended Polymarket market we logged in the last day.
    for mid, meta in list(state["markets"].items()):
        if meta.get("venue") != "polymarket" or mid in resolutions:
            continue
        end = meta.get("end_ts") or 0
        if end and now - 24 * 3600 <= end <= now - 30:
            winner = polymarket_winner(mid, now=now)
            if winner:
                record_resolution(resolutions, mid, winner, "polymarket")
    wanted = {
        mid for mid, meta in state["markets"].items()
        if meta.get("venue") == "kalshi" and mid not in resolutions
    }
    if wanted:
        for mid, winner in resolve_kalshi(series, wanted).items():
            record_resolution(resolutions, mid, winner, "kalshi")
    return wrote


def main(argv=None):
    minutes = parse_minutes(sys.argv[1:] if argv is None else argv)
    end = time.time() + minutes * 60
    state, resolutions = load_state()
    stop = {"v": False}

    def handle(sig, _frame):
        stop["v"] = True
        print("stop requested", sig, flush=True)

    signal.signal(signal.SIGTERM, handle)
    signal.signal(signal.SIGINT, handle)
    print(f"PAPER predmarket {minutes} min; snapshots {state['snapshots']} markets {len(state['markets'])}", flush=True)
    try:
        series = kalshi_series_list()
    except Exception as exc:
        series = [("KXBTC15M", "BTC", "15m"), ("KXETH15M", "ETH", "15m")]
        print(f"kalshi series fallback: {exc}", flush=True)
    print("kalshi series " + ", ".join(s[0] for s in series), flush=True)
    interval = float(os.environ.get("CHECKPOINT_SEC", "1800"))
    next_ckpt = time.time() + interval
    first = True
    spots = {}
    while time.time() < end and not stop["v"]:
        started = time.time()
        try:
            n = sample(state, resolutions, series, spots)
            print(f"sample +{n} total {state['snapshots']} markets {len(state['markets'])}", flush=True)
        except Exception as exc:
            print(f"sample failed {exc}", flush=True)
        write_json(STATE, state)
        if first or time.time() >= next_ckpt:
            try:
                report = write_rules(state, resolutions)
                rules = report.get("rules") or {}
                print(
                    "rules "
                    + " ".join(
                        f"{name} n={row.get('sample_size')} hit={row.get('hit_rate')} pnl={row.get('avg_pnl_per_usd')}"
                        for name, row in rules.items()
                    ),
                    flush=True,
                )
            except Exception as exc:
                print(f"rules failed {exc}", flush=True)
            checkpoint()
            next_ckpt = time.time() + interval
            first = False
        remain = 60 - (time.time() - started)
        while remain > 0 and time.time() < end and not stop["v"]:
            time.sleep(min(1.0, remain))
            remain = 60 - (time.time() - started)
    write_json(STATE, state)
    try:
        write_rules(state, resolutions)
    except Exception as exc:
        print(f"final rules failed {exc}", flush=True)
    checkpoint()
    print("run complete", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

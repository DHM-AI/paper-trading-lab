"""Paper funding-carry on BTC, ETH, and SOL perpetuals.

Public funding history only. No API key, no position on an exchange.
The book is long $100 of spot and short $100 of perp when the trailing
7-day realized funding, annualized, is above 10%. It exits when that
average falls below 3%. Positive funding is received by the short.
Each entry and each exit pays 0.1% on the spot leg and 0.1% on the perp leg.
Notional stays $100. Funding does not resize the position.
"""
import time
from datetime import datetime, timezone

from bots.paper_http import HttpError, get_json

COINS = ("BTC", "ETH", "SOL")
NOTIONAL = 100.0
FEE_PER_LEG = 0.001
LEGS = 2
ENTER_ANN = 0.10
EXIT_ANN = 0.03
WINDOW_SEC = 7 * 86400
MIN_SPAN_SEC = int(6.5 * 86400)

OKX = {
    "BTC": "BTC-USDT-SWAP",
    "ETH": "ETH-USDT-SWAP",
    "SOL": "SOL-USDT-SWAP",
}
BINANCE = {c: f"{c}USDT" for c in COINS}
BYBIT = {c: f"{c}USDT" for c in COINS}


def iso(ts):
    return datetime.fromtimestamp(int(ts), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def side_fee():
    return NOTIONAL * FEE_PER_LEG * LEGS


def interval_hours(events):
    if len(events) < 2:
        return 8.0
    gap = events[-1]["t"] - events[-2]["t"]
    if gap <= 0:
        return 8.0
    return gap / 3600.0


def annualize_period(rate, hours):
    if hours <= 0:
        return None
    return rate * (24.0 / hours) * 365.0


def trailing_annualized(hist, t):
    """Sum of settled funding rates in the trailing 7 days, annualized on their span.

    A rate is the fraction of notional paid at that settlement. The span runs from
    the oldest settlement inside the window to this one. Entries before 6.5 days
    of coverage are ignored so a short sample cannot flip the book.
    """
    cutoff = t - WINDOW_SEC
    window = [(tt, rate) for tt, rate in hist if tt >= cutoff]
    if len(window) < 2:
        return None
    span = window[-1][0] - window[0][0]
    if span < MIN_SPAN_SEC:
        return None
    total = sum(rate for _tt, rate in window)
    return total / (span / 86400.0) * 365.0


def simulate_coin(events):
    events = sorted(events, key=lambda e: e["t"])
    dedup = []
    seen = set()
    for ev in events:
        t = int(ev["t"])
        if t in seen:
            continue
        seen.add(t)
        dedup.append({"t": t, "rate": float(ev["rate"])})
    equity = NOTIONAL
    in_pos = False
    trades = 0
    fees = 0.0
    funding = 0.0
    fee = side_fee()
    hist = []
    last_ann = None
    for ev in dedup:
        t, rate = ev["t"], ev["rate"]
        if in_pos:
            pnl = NOTIONAL * rate
            funding += pnl
            equity += pnl
        hist.append((t, rate))
        ann = trailing_annualized(hist, t)
        if ann is None:
            continue
        last_ann = ann
        if in_pos and ann < EXIT_ANN:
            equity -= fee
            fees += fee
            in_pos = False
            trades += 1
        elif (not in_pos) and ann > ENTER_ANN:
            equity -= fee
            fees += fee
            in_pos = True
            trades += 1
    hours = interval_hours(dedup)
    latest = dedup[-1] if dedup else None
    return {
        "events": len(dedup),
        "first_time": iso(dedup[0]["t"]) if dedup else None,
        "last_time": iso(dedup[-1]["t"]) if dedup else None,
        "latest_rate": None if latest is None else latest["rate"],
        "interval_hours": round(hours, 4),
        "annualized_latest": None if latest is None else round(annualize_period(latest["rate"], hours), 6),
        "annualized_7d": None if last_ann is None else round(last_ann, 6),
        "in_position": in_pos,
        "equity_usd": round(equity, 4),
        "pnl_usd": round(equity - NOTIONAL, 4),
        "funding_usd": round(funding, 4),
        "fees_usd": round(fees, 4),
        "trades": trades,
        "start_usd": NOTIONAL,
    }


def simulate_all(by_coin):
    coins = {}
    for coin in COINS:
        coins[coin] = simulate_coin(by_coin.get(coin) or [])
    equity = round(sum(c["equity_usd"] for c in coins.values()), 4)
    start = NOTIONAL * len(COINS)
    firsts = [c["first_time"] for c in coins.values() if c["first_time"]]
    lasts = [c["last_time"] for c in coins.values() if c["last_time"]]
    return {
        "start_usd": start,
        "equity_usd": equity,
        "pnl_usd": round(equity - start, 4),
        "funding_usd": round(sum(c["funding_usd"] for c in coins.values()), 4),
        "fees_usd": round(sum(c["fees_usd"] for c in coins.values()), 4),
        "trades": sum(c["trades"] for c in coins.values()),
        "events": sum(c["events"] for c in coins.values()),
        "first_time": min(firsts) if firsts else None,
        "last_time": max(lasts) if lasts else None,
        "coins": coins,
    }


def _okx_pages(inst, known, get, sleep, complete=False):
    """Walk newest to oldest. A finished history stops at the first fully known page."""
    rows = []
    after = None
    for _page in range(5000):
        url = f"https://www.okx.com/api/v5/public/funding-rate-history?instId={inst}&limit=100"
        if after:
            url += f"&after={after}"
        payload = get(url)
        if str(payload.get("code")) not in ("0", "0.0"):
            raise HttpError(f"okx {inst}: {payload.get('msg') or payload.get('code')}")
        data = payload.get("data") or []
        if not data:
            return rows, True
        fresh = 0
        oldest_ms = None
        for item in data:
            ms = int(item["fundingTime"])
            t = ms // 1000
            rate = float(item.get("realizedRate") or item["fundingRate"])
            oldest_ms = ms if oldest_ms is None else min(oldest_ms, ms)
            if t in known:
                continue
            known.add(t)
            rows.append({"t": t, "rate": rate})
            fresh += 1
        if len(data) < 100:
            return rows, True
        if complete and fresh == 0:
            return rows, True
        if after is not None and oldest_ms >= int(after):
            return rows, True
        after = str(oldest_ms)
        sleep(0.12)
    return rows, False


def _okx_predicted(inst, get):
    payload = get(f"https://www.okx.com/api/v5/public/funding-rate?instId={inst}")
    if str(payload.get("code")) not in ("0", "0.0"):
        raise HttpError(f"okx predicted {inst}")
    item = (payload.get("data") or [None])[0]
    if not item:
        return None
    funding_ms = int(item.get("fundingTime") or 0)
    next_ms = int(item.get("nextFundingTime") or 0)
    hours = (next_ms - funding_ms) / 3600000.0 if next_ms > funding_ms else None
    rate = float(item["fundingRate"])
    return {
        "predicted_rate": rate,
        "predicted_time": iso(funding_ms // 1000) if funding_ms else None,
        "predicted_annualized": None if not hours else round(annualize_period(rate, hours), 6),
    }


def _binance_pages(symbol, known, get, sleep, complete=False):
    rows = []
    start = (max(known) * 1000 + 1) if complete and known else 0
    for _page in range(5000):
        url = f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={symbol}&limit=1000"
        if start:
            url += f"&startTime={start}"
        data = get(url)
        if isinstance(data, dict):
            raise HttpError(f"binance {symbol}: {str(data)[:160]}")
        if not data:
            return rows, True
        for item in data:
            t = int(item["fundingTime"]) // 1000
            if t in known:
                continue
            known.add(t)
            rows.append({"t": t, "rate": float(item["fundingRate"])})
        last_ms = int(data[-1]["fundingTime"])
        if len(data) < 1000:
            return rows, True
        nxt = last_ms + 1
        if nxt <= start:
            return rows, True
        start = nxt
        sleep(0.12)
    return rows, False


def _binance_predicted(symbol, get):
    item = get(f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={symbol}")
    rate = float(item["lastFundingRate"])
    return {
        "predicted_rate": rate,
        "predicted_time": iso(int(item["nextFundingTime"]) // 1000),
        "predicted_annualized": round(annualize_period(rate, 8.0), 6),
    }


def _bybit_pages(symbol, known, get, sleep, complete=False):
    rows = []
    end = None
    for _page in range(5000):
        url = f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={symbol}&limit=200"
        if end:
            url += f"&endTime={end}"
        payload = get(url)
        if payload.get("retCode") not in (0, "0"):
            raise HttpError(f"bybit {symbol}: {payload.get('retMsg')}")
        data = ((payload.get("result") or {}).get("list")) or []
        if not data:
            return rows, True
        fresh = 0
        oldest_ms = None
        for item in data:
            ms = int(item.get("fundingRateTimestamp") or item.get("fundingTime"))
            t = ms // 1000
            oldest_ms = ms if oldest_ms is None else min(oldest_ms, ms)
            if t in known:
                continue
            known.add(t)
            rows.append({"t": t, "rate": float(item["fundingRate"])})
            fresh += 1
        if len(data) < 200:
            return rows, True
        if complete and fresh == 0:
            return rows, True
        if end is not None and oldest_ms >= int(end):
            return rows, True
        end = str(oldest_ms - 1)
        sleep(0.12)
    return rows, False


def _bybit_predicted(symbol, get):
    payload = get(f"https://api.bybit.com/v5/market/tickers?category=linear&symbol={symbol}")
    if payload.get("retCode") not in (0, "0"):
        raise HttpError(f"bybit ticker {symbol}")
    item = ((payload.get("result") or {}).get("list") or [None])[0]
    rate = float(item["fundingRate"])
    nxt = item.get("nextFundingTime")
    return {
        "predicted_rate": rate,
        "predicted_time": iso(int(nxt) // 1000) if nxt else None,
        "predicted_annualized": round(annualize_period(rate, 8.0), 6),
    }


SOURCES = (
    ("okx", OKX, _okx_pages, _okx_predicted),
    ("binance-fapi", BINANCE, _binance_pages, _binance_predicted),
    ("bybit", BYBIT, _bybit_pages, _bybit_predicted),
)


def fetch_history(stored_doc, get=get_json, sleep=time.sleep):
    """Walk public history. OKX first, then Binance, then Bybit. One venue for all three coins.

    stored_doc is the funding file: source, complete, coins. A complete file only
    pulls settlements newer than what it already has. An interrupted backfill
    keeps walking until the venue returns a short page.
    """
    stored_doc = stored_doc or {}
    coins_stored = stored_doc.get("coins") or {}
    prev_source = stored_doc.get("source")
    already_complete = bool(stored_doc.get("complete"))
    errors = []
    for name, symbols, pager, predicted in SOURCES:
        try:
            use_stored = name == prev_source
            by_coin = {}
            quotes = {}
            done_all = True
            for coin in COINS:
                base = list(coins_stored.get(coin) or []) if use_stored else []
                known = {int(ev["t"]) for ev in base}
                fresh, done = pager(symbols[coin], known, get, sleep, already_complete and use_stored)
                by_coin[coin] = sorted(base + fresh, key=lambda ev: int(ev["t"]))
                done_all = done_all and done
                try:
                    quotes[coin] = predicted(symbols[coin], get)
                except Exception as exc:
                    quotes[coin] = {"error": str(exc)[:160]}
                print(
                    f"carry {name} {coin} events {len(by_coin[coin])} new {len(fresh)} complete {done}",
                    flush=True,
                )
            return name, by_coin, quotes, errors, done_all
        except Exception as exc:
            errors.append(f"{name}: {str(exc)[:200]}")
            print(f"carry source {name} failed: {exc}", flush=True)
    raise HttpError("no public funding history; " + " | ".join(errors))


def build_result(source, by_coin, quotes, errors=None):
    sim = simulate_all(by_coin)
    for coin, quote in (quotes or {}).items():
        sim["coins"][coin]["predicted"] = quote
    return {
        "paper_only": True,
        "source": source,
        "notional_usd": NOTIONAL,
        "fee_per_leg": FEE_PER_LEG,
        "legs": LEGS,
        "enter_annualized_above": ENTER_ANN,
        "exit_annualized_below": EXIT_ANN,
        "rule": (
            "Long spot and short perp, $100 notional per coin, when the trailing 7-day "
            "realized funding annualized is above 10%. Exit below 3%. "
            "Positive funding is paid to the short. 0.1% per leg per side."
        ),
        "fallbacks_failed": errors or [],
        **sim,
    }

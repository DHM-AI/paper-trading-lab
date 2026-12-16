"""Read-only logger for short-term BTC/ETH up-down markets.

Polymarket Gamma and CLOB public endpoints, plus Kalshi's public market
data when it answers without auth. Coinbase spot is logged beside the book.
Nothing is signed and no order is sent.

Paper rules, scored after resolution on Polymarket only (the fee rate is on
the market payload). Kalshi quotes are logged and not scored.
"""
import time
from datetime import datetime, timezone

from bots.paper_http import get_json

GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
COINBASE = "https://api.exchange.coinbase.com"

# Category fallback if a market omits feeSchedule. Docs checked 2026-12-16:
# https://docs.polymarket.com/trading/fees
# fee = shares * rate * (price * (1 - price)) ** exponent
# BTC 5m/15m rate 0.05 is 1.25c per share at 50c. Other crypto is 0.01.
# The previous crypto rate of 0.07 was 1.75c per share at 50c.
FEE_FALLBACK = {
    ("BTC", "15m"): (0.05, 1),
    ("ETH", "15m"): (0.01, 1),
    ("BTC", "1h"): (0.01, 1),
    ("ETH", "1h"): (0.01, 1),
}

KALSHI_SERIES = (
    ("KXBTC15M", "BTC", "15m"),
    ("KXETH15M", "ETH", "15m"),
)
KALSHI_HOURLY_CANDIDATES = (
    ("KXBTC1H", "BTC", "1h"),
    ("KXETH1H", "ETH", "1h"),
    ("KXBTCH", "BTC", "1h"),
    ("KXETHH", "ETH", "1h"),
)


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_list(value):
    if isinstance(value, list):
        return value
    if isinstance(value, str) and value:
        import json
        try:
            parsed = json.loads(value)
        except Exception:
            return []
        return parsed if isinstance(parsed, list) else []
    return []


def taker_fee(shares, price, rate, exponent=1):
    """USDC fee before the 5-decimal rounding Polymarket applies at match time."""
    return shares * rate * (price * (1.0 - price)) ** exponent


def cost_per_share(price, rate, exponent=1):
    return price + taker_fee(1.0, price, rate, exponent)


def pnl_per_dollar(price, rate, exponent, won):
    """PnL on $1 spent buying at `price` and holding to a $1 or $0 payout."""
    if price is None or rate is None or price <= 0 or price >= 1:
        return None
    unit = cost_per_share(price, rate, exponent)
    if unit <= 0:
        return None
    shares = 1.0 / unit
    payout = shares if won else 0.0
    return payout - 1.0


def book_top(book):
    bids, asks = [], []
    for level in book.get("bids") or []:
        try:
            px, sz = float(level["price"]), float(level.get("size") or 0)
        except (KeyError, TypeError, ValueError):
            continue
        if sz > 0:
            bids.append(px)
    for level in book.get("asks") or []:
        try:
            px, sz = float(level["price"]), float(level.get("size") or 0)
        except (KeyError, TypeError, ValueError):
            continue
        if sz > 0:
            asks.append(px)
    bid = max(bids) if bids else None
    ask = min(asks) if asks else None
    if bid is not None and ask is not None:
        mid = (bid + ask) / 2.0
    else:
        mid = bid if bid is not None else ask
    return bid, ask, mid


def fee_of(market, asset, window):
    sched = market.get("feeSchedule") or {}
    if isinstance(sched, dict) and sched.get("rate") is not None:
        try:
            rate = float(sched["rate"])
            exponent = float(sched.get("exponent") if sched.get("exponent") is not None else 1)
            return rate, exponent
        except (TypeError, ValueError):
            pass
    return FEE_FALLBACK.get((asset, window), (0.01, 1))


def _align(now, step):
    return int(now // step) * step


def fetch_gamma_market(slug, get=get_json):
    """The list query drops some markets after they close. The slug URL still has them."""
    try:
        payload = get(f"{GAMMA}/markets?slug={slug}")
    except Exception:
        payload = None
    if isinstance(payload, list) and payload:
        return payload[0]
    if isinstance(payload, dict) and payload.get("slug"):
        return payload
    try:
        payload = get(f"{GAMMA}/markets/slug/{slug}")
    except Exception:
        return None
    if isinstance(payload, dict) and payload.get("slug"):
        return payload
    return None


def discover_polymarket(now, get=get_json):
    found = []
    for asset in ("btc", "eth"):
        for window, step in (("15m", 900), ("1h", 3600)):
            base = _align(now, step)
            for off in (-1, 0, 1):
                ts = base + off * step
                slug = f"{asset}-updown-{window}-{ts}"
                market = fetch_gamma_market(slug, get)
                if not market:
                    continue
                end = _parse_iso(market.get("endDate"))
                if end is None:
                    continue
                # Keep the live window and the one that just ended (for the outcome).
                if end < now - 20 * 60 and off < 0:
                    continue
                outcomes = [str(x) for x in parse_list(market.get("outcomes"))]
                tokens = [str(x) for x in parse_list(market.get("clobTokenIds"))]
                rate, exponent = fee_of(market, asset.upper(), window)
                found.append({
                    "venue": "polymarket",
                    "market_id": slug,
                    "asset": asset.upper(),
                    "window": window,
                    "question": market.get("question") or slug,
                    "end_ts": end,
                    "closed": bool(market.get("closed")),
                    "fee_rate": rate,
                    "fee_exponent": exponent,
                    "fee_type": market.get("feeType"),
                    "tokens": list(zip(outcomes, tokens)),
                    "raw_prices": parse_list(market.get("outcomePrices")),
                    "raw_outcomes": outcomes,
                })
    return found


def quote_polymarket(market, get=get_json):
    outcomes = {}
    for name, token in market.get("tokens") or []:
        try:
            book = get(f"{CLOB}/book?token_id={token}")
            bid, ask, mid = book_top(book if isinstance(book, dict) else {})
        except Exception:
            bid = ask = mid = None
        outcomes[name] = {"bid": bid, "ask": ask, "mid": mid}
    return outcomes


def resolve_polymarket(market, now=None):
    """Winner only after the window has ended, or the market is marked closed.

    A live book can already print 0.99 with time still left. That is not the outcome.
    """
    now = time.time() if now is None else now
    end_ts = market.get("end_ts")
    ended = bool(market.get("closed")) or (end_ts is not None and end_ts <= now - 30)
    if not ended:
        return None
    outcomes = market.get("raw_outcomes") or []
    try:
        prices = [float(x) for x in (market.get("raw_prices") or [])]
    except (TypeError, ValueError):
        return None
    if len(prices) < 2 or len(prices) != len(outcomes):
        return None
    if max(prices) >= 0.99 and min(prices) <= 0.01:
        return outcomes[prices.index(max(prices))]
    return None


def polymarket_winner(slug, get=get_json, now=None):
    market = fetch_gamma_market(slug, get)
    if not market:
        return None
    end = _parse_iso(market.get("endDate"))
    return resolve_polymarket({
        "closed": bool(market.get("closed")),
        "end_ts": end,
        "raw_outcomes": [str(x) for x in parse_list(market.get("outcomes"))],
        "raw_prices": parse_list(market.get("outcomePrices")),
    }, now=now)


def _kalshi_float(value):
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _kalshi_market(item, asset, window):
    end = _parse_iso(item.get("close_time") or item.get("expiration_time"))
    if end is None:
        return None
    yes_bid = _kalshi_float(item.get("yes_bid_dollars"))
    yes_ask = _kalshi_float(item.get("yes_ask_dollars"))
    no_bid = _kalshi_float(item.get("no_bid_dollars"))
    no_ask = _kalshi_float(item.get("no_ask_dollars"))
    def mid(bid, ask):
        if bid is not None and ask is not None:
            return (bid + ask) / 2.0
        return bid if bid is not None else ask
    return {
        "venue": "kalshi",
        "market_id": item.get("ticker"),
        "asset": asset,
        "window": window,
        "question": item.get("title") or item.get("ticker"),
        "end_ts": end,
        "closed": (item.get("status") or "").lower() in ("settled", "finalized", "determined", "closed"),
        "fee_rate": None,
        "fee_exponent": None,
        "result": (item.get("result") or "").lower(),
        "outcomes_quote": {
            "Up": {"bid": yes_bid, "ask": yes_ask, "mid": mid(yes_bid, yes_ask)},
            "Down": {"bid": no_bid, "ask": no_ask, "mid": mid(no_bid, no_ask)},
        },
    }


def kalshi_series_list(get=get_json):
    """15-minute series that answered, plus any hourly candidate that has an open market."""
    series = list(KALSHI_SERIES)
    for ticker, asset, window in KALSHI_HOURLY_CANDIDATES:
        try:
            payload = get(f"{KALSHI}/markets?series_ticker={ticker}&status=open&limit=1")
        except Exception:
            continue
        if (payload or {}).get("markets"):
            series.append((ticker, asset, window))
    return series


def discover_kalshi(series, now, get=get_json):
    found = []
    errors = []
    for ticker, asset, window in series:
        try:
            payload = get(f"{KALSHI}/markets?series_ticker={ticker}&status=open&limit=20")
        except Exception as exc:
            errors.append(f"{ticker}: {exc}")
            continue
        for item in (payload or {}).get("markets") or []:
            market = _kalshi_market(item, asset, window)
            if market is None or not market["market_id"]:
                continue
            if market["end_ts"] < now - 20 * 60:
                continue
            found.append(market)
    return found, errors


def resolve_kalshi(series, wanted, get=get_json):
    """wanted is a set of tickers we have logged and not resolved."""
    winners = {}
    if not wanted:
        return winners
    for ticker, _asset, _window in series:
        try:
            payload = get(f"{KALSHI}/markets?series_ticker={ticker}&status=settled&limit=25")
        except Exception:
            continue
        for item in (payload or {}).get("markets") or []:
            mid = item.get("ticker")
            if mid not in wanted:
                continue
            result = (item.get("result") or "").lower()
            if result == "yes":
                winners[mid] = "Up"
            elif result == "no":
                winners[mid] = "Down"
    return winners


def coinbase_spot(product, get=get_json):
    payload = get(f"{COINBASE}/products/{product}/ticker")
    return float(payload["price"])


def _parse_iso(value):
    if not value or not isinstance(value, str):
        return None
    text = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(text).timestamp()
    except ValueError:
        return None


def snapshot_row(market, outcomes, spot, now):
    return {
        "ts": int(now),
        "logged_at": iso(now),
        "venue": market["venue"],
        "market_id": market["market_id"],
        "asset": market["asset"],
        "window": market["window"],
        "question": market.get("question"),
        "end_ts": market.get("end_ts"),
        "seconds_to_close": None if market.get("end_ts") is None else round(market["end_ts"] - now, 1),
        "fee_rate": market.get("fee_rate"),
        "fee_exponent": market.get("fee_exponent"),
        "outcomes": outcomes,
        "spot": spot,
        "spot_source": "coinbase" if spot is not None else None,
    }


def spot_asof(samples, ts, lookback=300):
    """Latest spot at or before ts - lookback. samples are sorted (ts, price)."""
    target = ts - lookback
    best = None
    for sample_ts, px in samples:
        if sample_ts <= target:
            best = px
        else:
            break
    return best


def _side_quote(outcomes, name):
    quote = (outcomes or {}).get(name) or {}
    return quote.get("mid"), quote.get("ask")


def evaluate_rules(snapshots, resolutions):
    """Score two taker rules. Markets without a fee_rate (Kalshi) are not scored."""
    by_market = {}
    spots = {}
    for row in snapshots:
        by_market.setdefault(row.get("market_id"), []).append(row)
        asset = row.get("asset")
        if asset and row.get("spot") is not None and row.get("ts") is not None:
            spots.setdefault(asset, []).append((int(row["ts"]), float(row["spot"])))
    for asset in spots:
        spots[asset].sort()

    trades = {"favorite_2m": [], "spot_momentum": []}
    for market_id, rows in by_market.items():
        rows.sort(key=lambda r: r.get("ts") or 0)
        winner = (resolutions.get(market_id) or {}).get("winner")
        for row in rows:
            if row.get("fee_rate") is None:
                continue
            ttc = row.get("seconds_to_close")
            if ttc is None or ttc < 0 or ttc >= 120:
                continue
            cands = []
            for name, quote in (row.get("outcomes") or {}).items():
                mid = quote.get("mid")
                ask = quote.get("ask")
                if mid is None or ask is None:
                    continue
                if mid > 0.85 and 0 < ask < 1:
                    cands.append(name)
            if len(cands) != 1:
                continue
            side = cands[0]
            _mid, ask = _side_quote(row.get("outcomes"), side)
            trades["favorite_2m"].append(_trade(row, side, ask, winner))
            break
        samples = spots.get(rows[0].get("asset") if rows else None) or []
        for row in rows:
            if row.get("fee_rate") is None or row.get("spot") is None or row.get("ts") is None:
                continue
            old = spot_asof(samples, int(row["ts"]))
            if old is None or old <= 0:
                continue
            ret = float(row["spot"]) / old - 1.0
            if ret > 0:
                side = "Up"
            elif ret < 0:
                side = "Down"
            else:
                continue
            mid, ask = _side_quote(row.get("outcomes"), side)
            if mid is None or ask is None:
                continue
            if mid < 0.60 and 0 < ask < 0.60:
                trades["spot_momentum"].append(_trade(row, side, ask, winner))
                break
    return {
        "paper_only": True,
        "fee_formula": "shares * rate * (price * (1 - price)) ** exponent",
        "fee_note": (
            "Rate and exponent come from each Polymarket market's feeSchedule. "
            "BTC 15-minute markets were rate 0.05 on 2026-12-16 (1.25c per share at 50c). "
            "Other crypto up/down markets were rate 0.01. "
            "An older crypto schedule used rate 0.07, which is 1.75c per share at 50c. "
            "Kalshi quotes are logged and not scored."
        ),
        "definitions": {
            "favorite_2m": "Buy the only side whose mid is above 0.85 when under 2 minutes remain. Fill at the ask. One entry per market. Hold to resolution.",
            "spot_momentum": "Buy the side the prior 5 minutes of Coinbase spot favors when that side's mid and ask are both below 0.60. Fill at the ask. One entry per market. Hold to resolution.",
            "pnl_per_usd": "Profit on $1 spent, after the taker fee, if the bought side pays $1 or $0.",
        },
        "rules": {name: _summarize(rows) for name, rows in trades.items()},
        "trades": trades,
    }


def _trade(row, side, ask, winner):
    exponent = row.get("fee_exponent") if row.get("fee_exponent") is not None else 1
    won = None if winner is None else winner == side
    pnl = None if won is None else pnl_per_dollar(ask, row.get("fee_rate"), exponent, won)
    return {
        "market_id": row.get("market_id"),
        "venue": row.get("venue"),
        "asset": row.get("asset"),
        "window": row.get("window"),
        "question": row.get("question"),
        "ts": row.get("ts"),
        "logged_at": row.get("logged_at"),
        "side": side,
        "ask": ask,
        "fee_rate": row.get("fee_rate"),
        "fee_exponent": exponent,
        "seconds_to_close": row.get("seconds_to_close"),
        "spot": row.get("spot"),
        "winner": winner,
        "won": won,
        "pnl_per_usd": None if pnl is None else round(pnl, 6),
    }


def _summarize(trades):
    resolved = [t for t in trades if t.get("won") is not None and t.get("pnl_per_usd") is not None]
    wins = sum(1 for t in resolved if t["won"])
    n = len(resolved)
    avg = None if n == 0 else sum(t["pnl_per_usd"] for t in resolved) / n
    return {
        "sample_size": n,
        "signals": len(trades),
        "unresolved": len(trades) - n,
        "wins": wins,
        "losses": n - wins,
        "hit_rate": None if n == 0 else round(wins / n, 6),
        "hit_rate_pct": None if n == 0 else round(100.0 * wins / n, 4),
        "avg_pnl_per_usd": None if avg is None else round(avg, 6),
    }

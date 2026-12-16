"""BTC/ETH/SOL paper trend books. Daily Coinbase closes only. No orders.

Arm A: hold a coin when its last completed daily close is above its 200-day SMA.
Arm B: on Mondays, hold a coin when its 28-day return is above 0.
Each coin is a third of a $100 book. Cash otherwise. 0.6% per side.
Buy-and-hold buys each coin on the first day it has a price and never sells.
Open positions are marked to the last close. The exit fee is not charged until a sale.
"""
import time
from datetime import date, datetime, time as dtime, timedelta, timezone

from bots.paper_http import HttpError, get_json

COINS = ("BTC", "ETH", "SOL")
FEE_PER_SIDE = 0.006
START_USD = 100.0
SMA_DAYS = 200
MOM_DAYS = 28
BACKTEST_START = date(2022, 1, 1)
FETCH_START = date(2021, 5, 1)
COINBASE = "https://api.exchange.coinbase.com"


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def day_stamp(d):
    return datetime.combine(d, dtime(0, 0), tzinfo=timezone.utc).timestamp()


def latest_decision_date(now):
    """The session date whose 00:05 UTC decision is already due."""
    if now.hour == 0 and now.minute < 5:
        return now.date() - timedelta(days=1)
    return now.date()


def fetch_daily_closes(product, start_ts, end_ts, get=get_json, sleep=time.sleep):
    """Coinbase daily candles as (open_unix, close) oldest first. In-progress day included."""
    out = {}
    cursor = int(start_ts)
    end_ts = int(end_ts)
    while cursor < end_ts:
        chunk_end = min(end_ts, cursor + 250 * 86400)
        url = (
            f"{COINBASE}/products/{product}/candles"
            f"?granularity=86400&start={cursor}&end={chunk_end}"
        )
        try:
            rows = get(url)
        except HttpError:
            raise
        except Exception as exc:
            # A window before the product listed is not fatal.
            print(f"candles {product} {cursor} skipped: {exc}", flush=True)
            rows = []
        if isinstance(rows, dict):
            raise HttpError(f"coinbase {product}: {str(rows)[:180]}")
        for row in rows or []:
            if not row or len(row) < 5:
                continue
            out[int(row[0])] = float(row[4])
        if chunk_end <= cursor:
            break
        cursor = chunk_end
        sleep(0.15)
    return sorted(out.items())


def completed_closes(rows, now_ts):
    return [(ts, px) for ts, px in rows if ts + 86400 <= now_ts + 1]


def fetch_books(now_ts=None, get=get_json, sleep=time.sleep, start=FETCH_START):
    now_ts = time.time() if now_ts is None else now_ts
    start_ts = day_stamp(start)
    series = {}
    for coin in COINS:
        rows = fetch_daily_closes(f"{coin}-USD", start_ts, now_ts + 86400, get=get, sleep=sleep)
        series[coin] = completed_closes(rows, now_ts)
        if len(series[coin]) < SMA_DAYS:
            raise HttpError(f"{coin} returned {len(series[coin])} completed daily candles")
    return series


def decision_index(rows, decision_day):
    """Last candle that had closed by decision_day 00:05 UTC."""
    cutoff = datetime.combine(decision_day, dtime(0, 5), tzinfo=timezone.utc).timestamp()
    idx = None
    for i, (ts, _px) in enumerate(rows):
        if ts + 86400 <= cutoff + 1:
            idx = i
        else:
            break
    return idx


def sma_long(rows, idx, n=SMA_DAYS):
    if idx is None or idx < n - 1:
        return None
    window = [rows[i][1] for i in range(idx - (n - 1), idx + 1)]
    avg = sum(window) / float(n)
    return rows[idx][1] > avg


def mom_long(rows, idx, n=MOM_DAYS):
    if idx is None or idx < n:
        return None
    prev = rows[idx - n][1]
    if prev <= 0:
        return None
    return (rows[idx][1] / prev - 1) > 0


def new_book(coins, start_usd=START_USD):
    cash = start_usd / float(len(coins))
    return {
        "sleeves": {c: {"cash": cash, "units": 0.0} for c in coins},
        "trades": 0,
        "fees_usd": 0.0,
    }


def mark(book, prices):
    total = 0.0
    for coin, sleeve in book["sleeves"].items():
        px = prices.get(coin)
        if px is None:
            total += sleeve["cash"]
        else:
            total += sleeve["cash"] + sleeve["units"] * px
    return total


def rebalance(book, targets, prices, fee=FEE_PER_SIDE):
    """targets[coin] is True (long), False (cash), or None (leave it)."""
    for coin, sleeve in book["sleeves"].items():
        want = targets.get(coin)
        px = prices.get(coin)
        if want is None or px is None or px <= 0:
            continue
        if want and sleeve["units"] <= 0 and sleeve["cash"] > 1e-8:
            spend = sleeve["cash"]
            fee_paid = spend * fee
            sleeve["units"] = (spend - fee_paid) / px
            sleeve["cash"] = 0.0
            book["trades"] += 1
            book["fees_usd"] += fee_paid
        elif (not want) and sleeve["units"] > 1e-12:
            gross = sleeve["units"] * px
            fee_paid = gross * fee
            sleeve["cash"] = gross - fee_paid
            sleeve["units"] = 0.0
            book["trades"] += 1
            book["fees_usd"] += fee_paid


def position_names(book):
    return {c: ("long" if sl["units"] > 1e-12 else "cash") for c, sl in book["sleeves"].items()}


def prices_on(series, decision_day):
    prices = {}
    indexes = {}
    for coin, rows in series.items():
        idx = decision_index(rows, decision_day)
        indexes[coin] = idx
        if idx is not None:
            prices[coin] = rows[idx][1]
    return indexes, prices


def step_day(books, arm_b_target, series, decision_day, sma_n=SMA_DAYS, mom_n=MOM_DAYS, fee=FEE_PER_SIDE):
    """Mark yesterday's hold at the close that just printed, then set today's target.

    Arm B's target changes only when decision_day is a Monday. Other days it is held.
    Returns the equity of each book after fees on any trade made at this close.
    """
    indexes, prices = prices_on(series, decision_day)
    arm_a = {}
    monday = decision_day.weekday() == 0
    for coin, rows in series.items():
        sig = sma_long(rows, indexes[coin], sma_n)
        arm_a[coin] = None if sig is None else bool(sig)
        if monday:
            mom = mom_long(rows, indexes[coin], mom_n)
            if mom is not None:
                arm_b_target[coin] = bool(mom)
    rebalance(books["A"], arm_a, prices, fee)
    rebalance(books["B"], arm_b_target, prices, fee)
    rebalance(books["buy_and_hold"], {c: True for c in series}, prices, fee)
    equity = {name: round(mark(book, prices), 6) for name, book in books.items()}
    close_dates = {}
    for coin, rows in series.items():
        idx = indexes[coin]
        if idx is None:
            continue
        close_dates[coin] = datetime.fromtimestamp(rows[idx][0], timezone.utc).date().isoformat()
    return equity, prices, close_dates


def daterange(start, end):
    day = start
    while day <= end:
        yield day
        day += timedelta(days=1)


def performance(start_usd, equity_rows, start_day, end_day):
    end_eq = equity_rows[-1]["equity_usd"] if equity_rows else start_usd
    days = (end_day - start_day).days
    cagr = None
    if days > 0 and start_usd > 0 and end_eq > 0:
        cagr = (end_eq / start_usd) ** (365.25 / days) - 1
    peak = float(start_usd)
    max_dd = 0.0
    for row in equity_rows:
        eq = row["equity_usd"]
        if eq > peak:
            peak = eq
        if peak > 0:
            max_dd = min(max_dd, eq / peak - 1.0)
    return {
        "cagr": None if cagr is None else round(cagr, 6),
        "cagr_pct": None if cagr is None else round(cagr * 100, 4),
        "max_drawdown": round(max_dd, 6),
        "max_drawdown_pct": round(max_dd * 100, 4),
        "end_equity_usd": round(end_eq, 4),
        "start_equity_usd": start_usd,
        "days": days,
    }


def run_period(series, start_day, end_day, sma_n=SMA_DAYS, mom_n=MOM_DAYS, fee=FEE_PER_SIDE, start_usd=START_USD):
    coins = tuple(series.keys())
    books = {
        "A": new_book(coins, start_usd),
        "B": new_book(coins, start_usd),
        "buy_and_hold": new_book(coins, start_usd),
    }
    arm_b = {c: False for c in coins}
    rows = []
    last_prices = {}
    last_close = {}
    for day in daterange(start_day, end_day):
        equity, last_prices, last_close = step_day(books, arm_b, series, day, sma_n, mom_n, fee)
        rows.append({"date": day.isoformat(), **equity})
    return books, rows, last_prices, last_close, arm_b


def book_report(book, equity_rows, start_day, end_day, start_usd, key):
    curve = [{"date": row["date"], "equity_usd": row[key]} for row in equity_rows]
    stats = performance(start_usd, curve, start_day, end_day)
    stats["trades"] = book["trades"]
    stats["fees_usd"] = round(book["fees_usd"], 4)
    stats["positions"] = position_names(book)
    return stats


def build_backtest(series, start_day=BACKTEST_START, end_day=None, now_ts=None):
    now = datetime.fromtimestamp(now_ts or time.time(), timezone.utc)
    end_day = end_day or latest_decision_date(now)
    if end_day < start_day:
        raise HttpError("backtest end is before the start")
    books, rows, prices, close_dates, _arm_b = run_period(series, start_day, end_day)
    hold = book_report(books["buy_and_hold"], rows, start_day, end_day, START_USD, "buy_and_hold")
    arms = {}
    for name in ("A", "B"):
        report = book_report(books[name], rows, start_day, end_day, START_USD, name)
        report["buy_and_hold"] = {
            "cagr": hold["cagr"],
            "cagr_pct": hold["cagr_pct"],
            "max_drawdown": hold["max_drawdown"],
            "max_drawdown_pct": hold["max_drawdown_pct"],
            "trades": hold["trades"],
            "fees_usd": hold["fees_usd"],
            "end_equity_usd": hold["end_equity_usd"],
            "positions": hold["positions"],
        }
        arms[name] = report
    priced = sorted(d for d in close_dates.values())
    return {
        "paper_only": True,
        "source": "coinbase-exchange-public-daily-candles",
        "products": [f"{c}-USD" for c in COINS],
        "fee_per_side": FEE_PER_SIDE,
        "start_usd": START_USD,
        "sleeve_usd": round(START_USD / len(COINS), 6),
        "start": start_day.isoformat(),
        "end": end_day.isoformat(),
        "priced_through": priced[-1] if priced else None,
        "marked_to_market": True,
        "exit_fee_charged_only_when_sold": True,
        "rules": {
            "A": "Each coin is one third of the book. Hold it when the last completed daily close is above its 200-day SMA, otherwise cash. Decided every day after 00:05 UTC.",
            "B": "Same sleeves. Rebalanced on Monday after 00:05 UTC. Hold a coin when its 28-day close-to-close return is above 0, otherwise cash.",
        },
        "arms": arms,
        "last_prices": {c: round(px, 6) for c, px in prices.items()},
    }


def fresh_state():
    coins = COINS
    return {
        "paper_only": True,
        "fee_per_side": FEE_PER_SIDE,
        "start_usd": START_USD,
        "last_decision_date": None,
        "last_run_at": None,
        "last_close_date": None,
        "prices": {},
        "spot_usd": {},
        "arm_b_target": {c: False for c in coins},
        "books": {
            "A": new_book(coins),
            "B": new_book(coins),
            "buy_and_hold": new_book(coins),
        },
        "equity": [],
    }


def apply_live(state, series, now):
    """Catch up one decision per missed UTC date. The first run decides only today."""
    end = latest_decision_date(now)
    if state.get("last_decision_date"):
        start = date.fromisoformat(state["last_decision_date"]) + timedelta(days=1)
    else:
        start = end
    if start > end:
        return False
    books = state["books"]
    arm_b = state["arm_b_target"]
    changed = False
    for day in daterange(start, end):
        equity, prices, close_dates = step_day(books, arm_b, series, day)
        state["equity"].append({"date": day.isoformat(), **{k: round(v, 4) for k, v in equity.items()}})
        state["last_decision_date"] = day.isoformat()
        state["prices"] = {c: round(px, 6) for c, px in prices.items()}
        if close_dates:
            state["last_close_date"] = max(close_dates.values())
        changed = True
    state["positions"] = {name: position_names(book) for name, book in books.items()}
    state["trades"] = {name: book["trades"] for name, book in books.items()}
    state["fees_usd"] = {name: round(book["fees_usd"], 4) for name, book in books.items()}
    if state["equity"]:
        last = state["equity"][-1]
        state["equity_usd"] = {k: last[k] for k in ("A", "B", "buy_and_hold")}
    return changed

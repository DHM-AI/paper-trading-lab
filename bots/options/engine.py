"""Paper-only SPY call debit spread driven by Connors RSI(2). No broker, no order.

Arm debit_rsi2 starts at $100,000. The signal is the official SPY daily close:
enter when RSI(2) < 10 and close > SMA200, exit when close > SMA5. A post-close
signal is queued as pending and filled on the next run inside the execution
window. Fills use the live Yahoo SPY chain: buy the ask, sell the bid, $0.65
per contract per leg. Marks and fills happen only on sane, fresh quotes.
"""
from __future__ import annotations

import math
import time
from datetime import date, datetime, time as dtime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

from bots.stocks.engine import (
    completed_frames,
    indicators_through,
    ny_now,
    retry_yahoo,
    rsi2_signal,
    session_complete,
)

START_USD = 100_000.0
COMMISSION = 0.65
DIV_YIELD = 0.011
TARGET_DTE = 30
MIN_DTE = 20
MAX_DTE = 45
LONG_DELTA = 0.50
SHORT_DELTA = 0.30
RISK_FRAC = 0.05
MIN_CONTRACT_CAP = 0.10
ET = ZoneInfo("America/New_York")
ARM = "debit_rsi2"


def in_execution_window(now=None):
    now_et = ny_now(now)
    if now_et.weekday() >= 5:
        return False
    t = now_et.time()
    return dtime(9, 45) <= t <= dtime(15, 45)


def after_cash_close(now=None):
    now_et = ny_now(now)
    if now_et.weekday() >= 5:
        return True
    return now_et.time() >= dtime(16, 0)


def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, pd.Timestamp):
        return value.date()
    if isinstance(value, date):
        return value
    return pd.Timestamp(value).date()


def bs_call_price(spot, strike, t, rate, div, vol):
    if t <= 0 or vol <= 0 or spot <= 0 or strike <= 0:
        return max(spot - strike, 0.0)
    sqrt_t = math.sqrt(t)
    d1 = (math.log(spot / strike) + (rate - div + 0.5 * vol * vol) * t) / (vol * sqrt_t)
    d2 = d1 - vol * sqrt_t
    return spot * math.exp(-div * t) * float(norm.cdf(d1)) - strike * math.exp(-rate * t) * float(norm.cdf(d2))


def bs_call_delta(spot, strike, t, rate, div, vol):
    if t <= 0 or vol <= 0 or spot <= 0 or strike <= 0:
        return 1.0 if spot > strike else 0.0
    sqrt_t = math.sqrt(t)
    d1 = (math.log(spot / strike) + (rate - div + 0.5 * vol * vol) * t) / (vol * sqrt_t)
    return math.exp(-div * t) * float(norm.cdf(d1))


def implied_vol_call(mid, spot, strike, t, rate, div=DIV_YIELD):
    if mid is None or mid <= 0 or t <= 0 or spot <= 0 or strike <= 0:
        return None
    intrinsic = max(spot * math.exp(-div * t) - strike * math.exp(-rate * t), 0.0)
    if mid < intrinsic - 1e-6:
        return None
    lo, hi = 1e-4, 5.0

    def objective(vol):
        return bs_call_price(spot, strike, t, rate, div, vol) - mid

    try:
        flo, fhi = objective(lo), objective(hi)
        if flo * fhi > 0:
            return None
        return float(brentq(objective, lo, hi, maxiter=100))
    except Exception:
        return None


def quote_mid(bid, ask):
    return 0.5 * (float(bid) + float(ask))


def quote_is_sane(bid, ask, last_trade, now=None):
    try:
        bid = float(bid)
        ask = float(ask)
    except (TypeError, ValueError):
        return False, "non_numeric"
    if not (bid > 0 and ask > 0 and ask >= bid):
        return False, "bid_ask"
    mid = quote_mid(bid, ask)
    if (ask - bid) > max(0.30, 0.15 * mid):
        return False, "wide_spread"
    if last_trade is None or (isinstance(last_trade, float) and math.isnan(last_trade)):
        return False, "no_last_trade"
    ts = pd.Timestamp(last_trade)
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    now_utc = ny_now(now).astimezone(timezone.utc)
    age = now_utc - ts.to_pydatetime().astimezone(timezone.utc)
    if age > timedelta(days=3) or age < timedelta(days=-1):
        return False, "stale_trade"
    return True, "ok"


def pick_expiry(expiries, today):
    today = _as_date(today)
    best = None
    for raw in expiries or []:
        exp = _as_date(raw)
        dte = (exp - today).days
        if MIN_DTE <= dte <= MAX_DTE:
            score = abs(dte - TARGET_DTE)
            if best is None or score < best[0] or (score == best[0] and dte < best[1]):
                best = (score, dte, exp)
    if not best:
        return None
    return best[2], best[1]


def _row_quote(row):
    last_trade = row.get("lastTradeDate")
    return {
        "contract": row.get("contractSymbol"),
        "strike": float(row["strike"]),
        "bid": None if pd.isna(row.get("bid")) else float(row.get("bid")),
        "ask": None if pd.isna(row.get("ask")) else float(row.get("ask")),
        "last": None if pd.isna(row.get("lastPrice")) else float(row.get("lastPrice")),
        "last_trade": None if last_trade is None or (isinstance(last_trade, float) and math.isnan(last_trade)) else str(pd.Timestamp(last_trade)),
        "yahoo_iv": None if pd.isna(row.get("impliedVolatility")) else float(row.get("impliedVolatility")),
    }


def enrich_calls(calls, spot, expiry, today, rate, now=None):
    today = _as_date(today)
    expiry = _as_date(expiry)
    dte = max((expiry - today).days, 0)
    t = max(dte, 1) / 365.0
    rows = []
    for rec in calls.to_dict("records"):
        q = _row_quote(rec)
        bid, ask = q["bid"], q["ask"]
        sane, reason = quote_is_sane(bid, ask, rec.get("lastTradeDate"), now=now)
        mid = quote_mid(bid, ask) if bid and ask and bid > 0 and ask > 0 else None
        iv = implied_vol_call(mid, spot, q["strike"], t, rate) if mid else None
        delta = bs_call_delta(spot, q["strike"], t, rate, DIV_YIELD, iv) if iv else None
        q.update({
            "mid": mid,
            "iv": iv,
            "delta": delta,
            "sane": sane,
            "sane_reason": reason,
            "dte": dte,
            "expiry": str(expiry),
        })
        rows.append(q)
    return rows


def select_spread(enriched):
    usable = [r for r in enriched if r.get("delta") is not None and r.get("sane")]
    if not usable:
        usable = [r for r in enriched if r.get("delta") is not None]
    if not usable:
        return None
    long_leg = min(usable, key=lambda r: abs(r["delta"] - LONG_DELTA))
    higher = [r for r in usable if r["strike"] > long_leg["strike"]]
    if not higher:
        return None
    short_leg = min(higher, key=lambda r: abs(r["delta"] - SHORT_DELTA))
    debit = None
    if long_leg.get("ask") and short_leg.get("bid"):
        debit = float(long_leg["ask"]) - float(short_leg["bid"])
    return {
        "expiry": long_leg["expiry"],
        "dte": long_leg["dte"],
        "long": long_leg,
        "short": short_leg,
        "debit_per_share": debit,
        "width": short_leg["strike"] - long_leg["strike"],
    }


def size_contracts(equity, debit_per_share):
    if debit_per_share is None or debit_per_share <= 0 or equity <= 0:
        return 0
    per_contract = debit_per_share * 100.0
    n = math.floor((RISK_FRAC * equity) / per_contract)
    if n < 1 and per_contract <= MIN_CONTRACT_CAP * equity:
        n = 1
    return int(max(n, 0))


def fetch_spot_and_chain(now=None):
    import yfinance as yf

    ticker = yf.Ticker("SPY")

    def _hist():
        return ticker.history(period="5d", auto_adjust=False)

    hist = retry_yahoo(_hist, label="yahoo spy spot")
    if hist is None or hist.empty:
        raise RuntimeError("no SPY spot history")
    spot = float(hist["Close"].dropna().iloc[-1])

    def _exps():
        return list(ticker.options or [])

    expiries = retry_yahoo(_exps, label="yahoo spy expiries")
    today = ny_now(now).date()
    picked = pick_expiry(expiries, today)
    if not picked:
        return {"spot": spot, "expiry": None, "dte": None, "calls": pd.DataFrame(), "expiries": expiries}
    expiry, dte = picked

    def _chain():
        return ticker.option_chain(str(expiry))

    chain = retry_yahoo(_chain, label="yahoo spy chain")
    return {
        "spot": spot,
        "expiry": str(expiry),
        "dte": dte,
        "calls": chain.calls,
        "expiries": expiries,
    }


def fetch_leg_quotes(position, now=None):
    import yfinance as yf

    ticker = yf.Ticker("SPY")
    expiry = position["expiry"]

    def _chain():
        return ticker.option_chain(str(expiry))

    chain = retry_yahoo(_chain, label="yahoo open chain")
    calls = chain.calls
    out = {}
    for side, key in (("long", "long_contract"), ("short", "short_contract")):
        symbol = position[key]
        hit = calls[calls["contractSymbol"] == symbol]
        if hit.empty:
            # Fall back to strike match.
            strike = position["long_strike"] if side == "long" else position["short_strike"]
            hit = calls[calls["strike"] == strike]
        if hit.empty:
            out[side] = None
            continue
        rec = hit.iloc[0].to_dict()
        q = _row_quote(rec)
        sane, reason = quote_is_sane(q["bid"], q["ask"], rec.get("lastTradeDate"), now=now)
        q["sane"] = sane
        q["sane_reason"] = reason
        q["mid"] = quote_mid(q["bid"], q["ask"]) if q["bid"] and q["ask"] else None
        out[side] = q
    return out


def fresh_state():
    return {
        "paper_only": True,
        "arm": ARM,
        "start_usd": START_USD,
        "cash": START_USD,
        "equity_usd": START_USD,
        "position": None,
        "pending": None,
        "preview": None,
        "last_signal_bar": None,
        "last_run_at": None,
        "last_mark": None,
        "trades": 0,
        "wins": 0,
        "losses": 0,
        "fees_usd": 0.0,
        "realized_pnl_usd": 0.0,
        "closed_trades": [],
    }


def mark_position(state, quotes, spot):
    pos = state.get("position")
    if not pos:
        state["equity_usd"] = round(float(state["cash"]), 4)
        state["last_mark"] = None
        return state["equity_usd"]
    contracts = int(pos["contracts"])
    long_q = (quotes or {}).get("long")
    short_q = (quotes or {}).get("short")
    value = None
    method = "last_mark"
    if long_q and short_q and long_q.get("mid") is not None and short_q.get("mid") is not None:
        value = (long_q["mid"] - short_q["mid"]) * 100.0 * contracts
        method = "mid"
    elif state.get("last_mark") and state["last_mark"].get("value_usd") is not None:
        value = float(state["last_mark"]["value_usd"])
    else:
        long_intr = max(spot - float(pos["long_strike"]), 0.0)
        short_intr = max(spot - float(pos["short_strike"]), 0.0)
        value = (long_intr - short_intr) * 100.0 * contracts
        method = "intrinsic"
    state["last_mark"] = {
        "value_usd": round(value, 4),
        "method": method,
        "spot": spot,
        "long": long_q,
        "short": short_q,
    }
    state["equity_usd"] = round(float(state["cash"]) + value, 4)
    return state["equity_usd"]


def _commission(contracts):
    return COMMISSION * int(contracts) * 2  # two legs


def open_spread(state, spread, contracts, bar_date, now=None):
    long_leg = spread["long"]
    short_leg = spread["short"]
    debit = float(long_leg["ask"]) - float(short_leg["bid"])
    if debit <= 0 or contracts < 1:
        return None
    fee = _commission(contracts)
    cost = debit * 100.0 * contracts + fee
    if cost > float(state["cash"]) + 1e-9:
        return None
    state["cash"] = float(state["cash"]) - cost
    state["position"] = {
        "expiry": spread["expiry"],
        "dte_at_entry": spread["dte"],
        "contracts": contracts,
        "long_contract": long_leg["contract"],
        "short_contract": short_leg["contract"],
        "long_strike": long_leg["strike"],
        "short_strike": short_leg["strike"],
        "long_delta": long_leg.get("delta"),
        "short_delta": short_leg.get("delta"),
        "entry_debit": debit,
        "entry_cost_usd": cost,
        "entry_fee_usd": fee,
        "entry_bar": str(bar_date) if bar_date else None,
        "opened_at": ny_now(now).isoformat(),
    }
    state["trades"] = int(state.get("trades") or 0) + 1
    state["fees_usd"] = float(state.get("fees_usd") or 0.0) + fee
    state["pending"] = None
    return {
        "side": "open",
        "contracts": contracts,
        "debit_per_share": debit,
        "fee_usd": fee,
        "cost_usd": cost,
        "expiry": spread["expiry"],
        "long_strike": long_leg["strike"],
        "short_strike": short_leg["strike"],
        "long_ask": long_leg["ask"],
        "short_bid": short_leg["bid"],
    }


def close_spread(state, quotes, reason, now=None):
    pos = state.get("position")
    if not pos:
        return None
    long_q = (quotes or {}).get("long") or {}
    short_q = (quotes or {}).get("short") or {}
    if long_q.get("bid") is None or short_q.get("ask") is None:
        return None
    credit = float(long_q["bid"]) - float(short_q["ask"])
    contracts = int(pos["contracts"])
    fee = _commission(contracts)
    proceeds = credit * 100.0 * contracts - fee
    # Entry already deducted debit plus the opening commission from cash.
    pnl = proceeds - float(pos["entry_cost_usd"])
    state["cash"] = float(state["cash"]) + proceeds
    state["trades"] = int(state.get("trades") or 0) + 1
    state["fees_usd"] = float(state.get("fees_usd") or 0.0) + fee
    state["realized_pnl_usd"] = float(state.get("realized_pnl_usd") or 0.0) + pnl
    if pnl > 0:
        state["wins"] = int(state.get("wins") or 0) + 1
    else:
        state["losses"] = int(state.get("losses") or 0) + 1
    closed = {
        "closed_at": ny_now(now).isoformat(),
        "reason": reason,
        "pnl_usd": round(pnl, 4),
        "credit_per_share": credit,
        "fee_usd": fee,
        "proceeds_usd": proceeds,
        **{k: pos[k] for k in ("expiry", "contracts", "long_strike", "short_strike", "entry_debit")},
    }
    state.setdefault("closed_trades", []).append(closed)
    state["closed_trades"] = state["closed_trades"][-50:]
    state["position"] = None
    state["pending"] = None
    state["last_mark"] = None
    state["equity_usd"] = round(float(state["cash"]), 4)
    return {"side": "close", "reason": reason, **closed}


def settle_expiry(state, spot, now=None):
    pos = state.get("position")
    if not pos:
        return None
    contracts = int(pos["contracts"])
    long_intr = max(float(spot) - float(pos["long_strike"]), 0.0)
    short_intr = max(float(spot) - float(pos["short_strike"]), 0.0)
    value_per_share = long_intr - short_intr
    proceeds = value_per_share * 100.0 * contracts
    pnl = proceeds - float(pos["entry_cost_usd"])
    state["cash"] = float(state["cash"]) + proceeds
    state["trades"] = int(state.get("trades") or 0) + 1
    state["realized_pnl_usd"] = float(state.get("realized_pnl_usd") or 0.0) + pnl
    if pnl > 0:
        state["wins"] = int(state.get("wins") or 0) + 1
    else:
        state["losses"] = int(state.get("losses") or 0) + 1
    closed = {
        "closed_at": ny_now(now).isoformat(),
        "reason": "expiry",
        "pnl_usd": round(pnl, 4),
        "credit_per_share": value_per_share,
        "fee_usd": 0.0,
        "proceeds_usd": proceeds,
        "spot": spot,
        **{k: pos[k] for k in ("expiry", "contracts", "long_strike", "short_strike", "entry_debit")},
    }
    state.setdefault("closed_trades", []).append(closed)
    state["closed_trades"] = state["closed_trades"][-50:]
    state["position"] = None
    state["pending"] = None
    state["last_mark"] = None
    state["equity_usd"] = round(float(state["cash"]), 4)
    return {"side": "settle", **closed}


def expiry_reached(position, now=None):
    if not position:
        return False
    now_et = ny_now(now)
    exp = _as_date(position["expiry"])
    if now_et.date() > exp:
        return True
    if now_et.date() == exp and now_et.time() >= dtime(16, 0):
        return True
    return False


def latest_completed_bar(spy_frame, now=None):
    dates = [_as_date(idx) for idx in spy_frame.index if session_complete(_as_date(idx), now)]
    if not dates:
        return None
    return max(dates)


def evaluate_signal(state, spy_frame, bar_date):
    ind = indicators_through(spy_frame, bar_date)
    in_pos = bool(state.get("position"))
    signal = rsi2_signal(ind, in_pos)
    pending = None
    if signal == "enter" and not in_pos:
        pending = {"action": "enter", "bar_date": str(bar_date), "queued_at": None}
    elif signal == "exit" and in_pos:
        pending = {"action": "exit", "bar_date": str(bar_date), "queued_at": None}
    return {
        "bar_date": str(bar_date),
        "indicators": ind,
        "signal": signal,
        "pending": pending,
        "in_position": in_pos,
    }


def build_preview(chain_info, rate, now=None):
    if not chain_info or chain_info.get("calls") is None or chain_info["calls"].empty:
        return None
    today = ny_now(now).date()
    enriched = enrich_calls(
        chain_info["calls"], chain_info["spot"], chain_info["expiry"], today, rate, now=now
    )
    spread = select_spread(enriched)
    if not spread:
        return {"spot": chain_info["spot"], "expiry": chain_info.get("expiry"), "spread": None}
    contracts = size_contracts(START_USD, spread.get("debit_per_share") or 0)
    return {
        "spot": chain_info["spot"],
        "expiry": chain_info["expiry"],
        "dte": chain_info["dte"],
        "rate": rate,
        "div_yield": DIV_YIELD,
        "spread": spread,
        "example_contracts_at_start": contracts,
        "long_sane": spread["long"].get("sane"),
        "short_sane": spread["short"].get("sane"),
    }


def apply_live(state, spy_frame, irx_pct, chain_info, now=None, fetch_open_quotes=None):
    """One options paper pass. Mutates state. Returns a report dict."""
    now = now or datetime.now(timezone.utc)
    now_et = ny_now(now)
    rate = float(irx_pct or 0.0) / 100.0
    events = []
    notes = []
    window = in_execution_window(now)
    spot = float(chain_info.get("spot") or spy_frame["Close"].iloc[-1])

    # Mark or settle an open spread first.
    quotes = None
    if state.get("position"):
        if expiry_reached(state["position"], now):
            event = settle_expiry(state, spot, now=now)
            if event:
                events.append(event)
        else:
            try:
                quotes = (fetch_open_quotes or fetch_leg_quotes)(state["position"], now=now)
            except Exception as exc:
                notes.append(f"open quotes failed: {exc}")
                quotes = None
            mark_position(state, quotes, spot)
    else:
        mark_position(state, None, spot)

    # Evaluate the latest completed daily bar once.
    completed = completed_frames({"SPY": spy_frame}, now)["SPY"]
    bar_date = latest_completed_bar(completed, now)
    signal_report = None
    if bar_date and str(bar_date) != str(state.get("last_signal_bar") or ""):
        # Only lock the signal after the cash close (or on a weekend / later date).
        if after_cash_close(now) or bar_date < now_et.date():
            signal_report = evaluate_signal(state, completed, bar_date)
            pending = signal_report.get("pending")
            if pending:
                pending["queued_at"] = now_et.isoformat()
                state["pending"] = pending
            elif not state.get("position"):
                # Flat and no entry: clear a stale enter.
                if (state.get("pending") or {}).get("action") == "enter":
                    state["pending"] = None
            state["last_signal_bar"] = str(bar_date)
            events.append({"side": "signal", **{k: signal_report[k] for k in ("bar_date", "signal")}})

    preview = build_preview(chain_info, rate, now=now)
    state["preview"] = preview

    fill = None
    pending = state.get("pending")
    if pending and window:
        if pending.get("action") == "enter" and not state.get("position"):
            spread = (preview or {}).get("spread")
            if not spread:
                notes.append("no candidate spread")
            elif not (spread["long"].get("sane") and spread["short"].get("sane")):
                notes.append("candidate quotes failed sanity")
            elif spread.get("debit_per_share") is None or spread["debit_per_share"] <= 0:
                notes.append("non-positive debit")
            else:
                contracts = size_contracts(state["equity_usd"], spread["debit_per_share"])
                if contracts < 1:
                    notes.append("size rounded to zero")
                else:
                    fill = open_spread(state, spread, contracts, pending.get("bar_date"), now=now)
                    if fill:
                        events.append(fill)
                        mark_position(
                            state,
                            {
                                "long": spread["long"],
                                "short": spread["short"],
                            },
                            spot,
                        )
                    else:
                        notes.append("open rejected")
        elif pending.get("action") == "exit" and state.get("position"):
            if quotes is None:
                try:
                    quotes = (fetch_open_quotes or fetch_leg_quotes)(state["position"], now=now)
                except Exception as exc:
                    notes.append(f"exit quotes failed: {exc}")
                    quotes = None
            long_ok = quotes and quotes.get("long") and quotes["long"].get("sane")
            short_ok = quotes and quotes.get("short") and quotes["short"].get("sane")
            if not (long_ok and short_ok):
                notes.append("exit quotes failed sanity")
            else:
                fill = close_spread(state, quotes, "rsi2_exit", now=now)
                if fill:
                    events.append(fill)
    elif pending and not window:
        notes.append("pending fill waits for the 9:45-15:45 ET window")

    if not state.get("position"):
        state["equity_usd"] = round(float(state["cash"]), 4)
    start = float(state.get("start_usd") or START_USD)
    state["net_pct"] = round((float(state["equity_usd"]) / start - 1.0) * 100.0, 4)
    return {
        "window": window,
        "after_close": after_cash_close(now),
        "spot": spot,
        "rate": rate,
        "irx_pct": irx_pct,
        "bar_date": None if not bar_date else str(bar_date),
        "signal": signal_report,
        "pending": state.get("pending"),
        "preview": preview,
        "events": events,
        "notes": notes,
        "equity_usd": state["equity_usd"],
        "cash": state["cash"],
        "position": state.get("position"),
        "now_et": now_et.isoformat(),
    }

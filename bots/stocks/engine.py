"""Paper-only US ETF books. Public Yahoo Finance bars. No broker, no order.

Three arms, each starting at $10,000:
  rsi2_spy  Connors RSI(2) on SPY
  rsi2_3etf the same rule on SPY, QQQ, and IWM, one third of equity per sleeve
  spy_bh    SPY buy-and-hold total return

Indicators use split-adjusted Close. Portfolio marks use dividend-adjusted
Adj Close. Each fill pays 5 bps. Idle cash earns the ^IRX T-bill yield.
A completed daily bar is acted on once.
"""
from __future__ import annotations

import math
import time
from datetime import date, datetime, time as dtime, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

START_USD = 10_000.0
FEE_PER_SIDE = 0.0005  # 5 bps
RSI_PERIOD = 2
RSI_ENTRY = 10.0
SMA_TREND = 200
SMA_EXIT = 5
ET = ZoneInfo("America/New_York")
SLEEVE_TICKERS = ("SPY", "QQQ", "IWM")
ARMS = ("rsi2_spy", "rsi2_3etf", "spy_bh")


def retry_yahoo(fn, tries=5, sleep=time.sleep, label="yahoo"):
    last = None
    for i in range(tries):
        try:
            return fn()
        except Exception as exc:
            last = exc
            wait = min(16.0, 1.5 * (2 ** i))
            print(f"{label} retry {i + 1}/{tries}: {exc}", flush=True)
            if i + 1 < tries:
                sleep(wait)
    raise last


def wilder_rsi(close, period=RSI_PERIOD):
    """Wilder RSI via ewm(alpha=1/period, adjust=False). RSI(2) uses alpha=1/2."""
    close = pd.Series(close, dtype="float64")
    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)
    avg_gain = gain.ewm(alpha=1.0 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    rsi = rsi.mask((avg_loss == 0.0) & (avg_gain > 0.0), 100.0)
    rsi = rsi.mask((avg_loss == 0.0) & (avg_gain == 0.0), 50.0)
    return rsi


def sma(close, n):
    return pd.Series(close, dtype="float64").rolling(n, min_periods=n).mean()


def ny_now(now=None):
    if now is None:
        return datetime.now(ET)
    if now.tzinfo is None:
        return now.replace(tzinfo=timezone.utc).astimezone(ET)
    return now.astimezone(ET)


def session_complete(bar_date, now=None):
    """True when the US cash session for bar_date is finished (16:00 ET)."""
    now_et = ny_now(now)
    if isinstance(bar_date, datetime):
        bar_date = bar_date.date()
    if isinstance(bar_date, pd.Timestamp):
        bar_date = bar_date.date()
    if bar_date < now_et.date():
        return True
    if bar_date > now_et.date():
        return False
    return now_et.time() >= dtime(16, 0)


def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, pd.Timestamp):
        return value.date()
    if isinstance(value, date):
        return value
    return pd.Timestamp(value).date()


def _flatten_download(df, ticker):
    if df is None or df.empty:
        return pd.DataFrame()
    out = df.copy()
    if isinstance(out.columns, pd.MultiIndex):
        level0 = out.columns.get_level_values(0)
        if ticker in out.columns.get_level_values(-1):
            try:
                out = out.xs(ticker, axis=1, level=-1)
            except Exception:
                out.columns = [c[0] if isinstance(c, tuple) else c for c in out.columns]
        elif ticker in level0:
            out = out[ticker]
        else:
            out.columns = [c[0] if isinstance(c, tuple) else c for c in out.columns]
    out.index = pd.to_datetime(out.index).tz_localize(None)
    return out


def fetch_history(tickers, period="2y", download=None):
    """Daily bars keyed by ticker. Each frame has Close and Adj Close."""
    import yfinance as yf

    download = download or yf.download
    tickers = list(tickers)

    def _one():
        return download(
            tickers,
            period=period,
            auto_adjust=False,
            progress=False,
            threads=False,
            group_by="column",
        )

    raw = retry_yahoo(_one, label="yahoo history")
    frames = {}
    for ticker in tickers:
        frame = _flatten_download(raw, ticker)
        if frame.empty or "Close" not in frame.columns:
            raise RuntimeError(f"no Yahoo history for {ticker}")
        if "Adj Close" not in frame.columns:
            frame["Adj Close"] = frame["Close"]
        frames[ticker] = frame[["Close", "Adj Close"]].dropna(how="all")
    return frames


def completed_frames(frames, now=None):
    out = {}
    for ticker, frame in frames.items():
        keep = [session_complete(_as_date(idx), now) for idx in frame.index]
        trimmed = frame.loc[keep]
        if trimmed.empty:
            raise RuntimeError(f"no completed daily bar for {ticker}")
        out[ticker] = trimmed
    return out


def latest_irx(frames):
    irx = frames.get("^IRX")
    if irx is None or irx.empty:
        return 0.0
    series = irx["Close"].dropna()
    if series.empty:
        return 0.0
    return float(series.iloc[-1])


def accrue_tbill(cash, irx_pct, days):
    if cash <= 0 or days <= 0 or irx_pct is None:
        return float(cash)
    rate = float(irx_pct) / 100.0
    return float(cash) * ((1.0 + rate) ** (days / 365.0))


def fresh_sleeve(cash):
    return {
        "cash": float(cash),
        "shares": 0.0,
        "in_position": False,
        "entry_date": None,
        "entry_adj": None,
        "trades": 0,
        "fees_usd": 0.0,
        "wins": 0,
        "losses": 0,
        "realized_pnl_usd": 0.0,
    }


def fresh_state():
    third = START_USD / 3.0
    return {
        "paper_only": True,
        "start_usd": START_USD,
        "fee_per_side": FEE_PER_SIDE,
        "last_bar_date": None,
        "last_run_at": None,
        "irx_pct": None,
        "arms": {
            "rsi2_spy": {
                "start_usd": START_USD,
                "sleeves": {"SPY": fresh_sleeve(START_USD)},
                "equity_usd": START_USD,
                "trades": 0,
                "fees_usd": 0.0,
            },
            "rsi2_3etf": {
                "start_usd": START_USD,
                "sleeves": {t: fresh_sleeve(third) for t in SLEEVE_TICKERS},
                "equity_usd": START_USD,
                "trades": 0,
                "fees_usd": 0.0,
            },
            "spy_bh": {
                "start_usd": START_USD,
                "sleeves": {"SPY": fresh_sleeve(START_USD)},
                "equity_usd": START_USD,
                "trades": 0,
                "fees_usd": 0.0,
                "bought": False,
            },
        },
    }


def _bar_on(frame, bar_date):
    idx = pd.Timestamp(bar_date)
    if idx not in frame.index:
        # tolerate timezone-normalized dates
        matches = frame.index[frame.index.normalize() == idx.normalize()]
        if len(matches) == 0:
            return None
        idx = matches[-1]
    row = frame.loc[idx]
    close = float(row["Close"])
    adj = float(row["Adj Close"])
    if not math.isfinite(close) or close <= 0:
        return None
    if not math.isfinite(adj) or adj <= 0:
        adj = close
    return {"close": close, "adj": adj}


def indicators_through(frame, bar_date):
    hist = frame.loc[: pd.Timestamp(bar_date)]
    close = hist["Close"].astype("float64")
    if len(close) < SMA_TREND:
        return None
    rsi = wilder_rsi(close, RSI_PERIOD)
    sma200 = sma(close, SMA_TREND)
    sma5 = sma(close, SMA_EXIT)
    last = {
        "close": float(close.iloc[-1]),
        "rsi2": None if pd.isna(rsi.iloc[-1]) else float(rsi.iloc[-1]),
        "sma200": None if pd.isna(sma200.iloc[-1]) else float(sma200.iloc[-1]),
        "sma5": None if pd.isna(sma5.iloc[-1]) else float(sma5.iloc[-1]),
    }
    return last


def rsi2_signal(ind, in_position):
    if not ind or ind["rsi2"] is None or ind["sma200"] is None or ind["sma5"] is None:
        return None
    if in_position:
        if ind["close"] > ind["sma5"]:
            return "exit"
        return "hold"
    if ind["rsi2"] < RSI_ENTRY and ind["close"] > ind["sma200"]:
        return "enter"
    return "flat"


def mark_sleeve(sleeve, adj):
    return float(sleeve["cash"]) + float(sleeve["shares"]) * float(adj)


def buy_sleeve(sleeve, adj, bar_date):
    cash = float(sleeve["cash"])
    if cash <= 0 or adj <= 0:
        return None
    fee = cash * FEE_PER_SIDE
    spend = cash - fee
    shares = spend / adj
    sleeve["cash"] = 0.0
    sleeve["shares"] = shares
    sleeve["in_position"] = True
    sleeve["entry_date"] = str(bar_date)
    sleeve["entry_adj"] = adj
    sleeve["trades"] = int(sleeve.get("trades") or 0) + 1
    sleeve["fees_usd"] = float(sleeve.get("fees_usd") or 0.0) + fee
    return {
        "side": "buy",
        "adj": adj,
        "shares": shares,
        "fee_usd": fee,
        "notional_usd": spend,
    }


def sell_sleeve(sleeve, adj, bar_date):
    shares = float(sleeve["shares"])
    if shares <= 0 or adj <= 0:
        return None
    gross = shares * adj
    fee = gross * FEE_PER_SIDE
    proceeds = gross - fee
    entry_adj = float(sleeve.get("entry_adj") or adj)
    pnl = proceeds - (shares * entry_adj)
    sleeve["cash"] = float(sleeve["cash"]) + proceeds
    sleeve["shares"] = 0.0
    sleeve["in_position"] = False
    sleeve["trades"] = int(sleeve.get("trades") or 0) + 1
    sleeve["fees_usd"] = float(sleeve.get("fees_usd") or 0.0) + fee
    sleeve["realized_pnl_usd"] = float(sleeve.get("realized_pnl_usd") or 0.0) + pnl
    if pnl > 0:
        sleeve["wins"] = int(sleeve.get("wins") or 0) + 1
    else:
        sleeve["losses"] = int(sleeve.get("losses") or 0) + 1
    sleeve["exit_date"] = str(bar_date)
    sleeve["entry_date"] = None
    sleeve["entry_adj"] = None
    return {
        "side": "sell",
        "adj": adj,
        "shares": shares,
        "fee_usd": fee,
        "notional_usd": gross,
        "pnl_usd": pnl,
    }


def _arm_totals(arm, frames, bar_date):
    equity = 0.0
    trades = 0
    fees = 0.0
    wins = 0
    losses = 0
    positions = {}
    for ticker, sleeve in arm["sleeves"].items():
        bar = _bar_on(frames[ticker], bar_date)
        adj = bar["adj"] if bar else float(sleeve.get("entry_adj") or 0.0)
        equity += mark_sleeve(sleeve, adj if adj else 0.0)
        trades += int(sleeve.get("trades") or 0)
        fees += float(sleeve.get("fees_usd") or 0.0)
        wins += int(sleeve.get("wins") or 0)
        losses += int(sleeve.get("losses") or 0)
        positions[ticker] = "long" if sleeve.get("in_position") else "cash"
    arm["equity_usd"] = round(equity, 4)
    arm["trades"] = trades
    arm["fees_usd"] = round(fees, 4)
    arm["wins"] = wins
    arm["losses"] = losses
    arm["positions"] = positions
    start = float(arm.get("start_usd") or START_USD)
    arm["net_pct"] = round((equity / start - 1.0) * 100.0, 4) if start else None
    return equity


def apply_bar(state, frames, bar_date, irx_pct, prev_bar_date=None):
    """Apply one completed daily bar. Returns a list of trade events."""
    events = []
    bar_date = _as_date(bar_date)
    days = 1
    if prev_bar_date is not None:
        days = max(1, (_as_date(bar_date) - _as_date(prev_bar_date)).days)

    for arm_name in ("rsi2_spy", "rsi2_3etf"):
        arm = state["arms"][arm_name]
        for ticker, sleeve in arm["sleeves"].items():
            sleeve["cash"] = accrue_tbill(sleeve["cash"], irx_pct, days)
            bar = _bar_on(frames[ticker], bar_date)
            if bar is None:
                continue
            ind = indicators_through(frames[ticker], bar_date)
            signal = rsi2_signal(ind, sleeve.get("in_position"))
            event = None
            if signal == "exit":
                event = sell_sleeve(sleeve, bar["adj"], bar_date)
            elif signal == "enter":
                event = buy_sleeve(sleeve, bar["adj"], bar_date)
            if event:
                event.update({
                    "arm": arm_name,
                    "ticker": ticker,
                    "bar_date": str(bar_date),
                    "close": bar["close"],
                    "rsi2": None if not ind else ind["rsi2"],
                    "sma200": None if not ind else ind["sma200"],
                    "sma5": None if not ind else ind["sma5"],
                    "signal": signal,
                })
                events.append(event)
        _arm_totals(arm, frames, bar_date)

    bh = state["arms"]["spy_bh"]
    spy_sleeve = bh["sleeves"]["SPY"]
    spy_sleeve["cash"] = accrue_tbill(spy_sleeve["cash"], irx_pct, days)
    spy_bar = _bar_on(frames["SPY"], bar_date)
    if spy_bar and not bh.get("bought"):
        event = buy_sleeve(spy_sleeve, spy_bar["adj"], bar_date)
        bh["bought"] = True
        if event:
            event.update({
                "arm": "spy_bh",
                "ticker": "SPY",
                "bar_date": str(bar_date),
                "close": spy_bar["close"],
                "signal": "buy_and_hold",
            })
            events.append(event)
    _arm_totals(bh, frames, bar_date)
    state["last_bar_date"] = str(bar_date)
    state["irx_pct"] = irx_pct
    return events


def pending_bar_dates(frames, last_bar_date, now=None):
    spy = frames["SPY"]
    dates = [_as_date(idx) for idx in spy.index if session_complete(_as_date(idx), now)]
    dates = sorted(set(dates))
    if last_bar_date:
        last = _as_date(last_bar_date)
        dates = [d for d in dates if d > last]
    elif dates:
        # First live run: act on the latest completed bar only, do not replay years.
        dates = dates[-1:]
    return dates


def snapshot_signals(frames, bar_date):
    out = {}
    for ticker in SLEEVE_TICKERS:
        if ticker not in frames:
            continue
        ind = indicators_through(frames[ticker], bar_date)
        bar = _bar_on(frames[ticker], bar_date)
        out[ticker] = {
            "close": None if not bar else bar["close"],
            "adj_close": None if not bar else bar["adj"],
            "rsi2": None if not ind else ind["rsi2"],
            "sma200": None if not ind else ind["sma200"],
            "sma5": None if not ind else ind["sma5"],
            "enter": bool(ind and rsi2_signal(ind, False) == "enter"),
            "exit": bool(ind and rsi2_signal(ind, True) == "exit"),
        }
    return out


def apply_live(state, frames, now=None):
    """Process every completed bar after last_bar_date. Idempotent on the same bar."""
    frames = completed_frames(frames, now)
    irx_pct = latest_irx(frames) if "^IRX" in frames else float(state.get("irx_pct") or 0.0)
    dates = pending_bar_dates(frames, state.get("last_bar_date"), now)
    events = []
    prev = state.get("last_bar_date")
    for bar_date in dates:
        day_irx = irx_pct
        if "^IRX" in frames:
            bar = _bar_on(frames["^IRX"], bar_date)
            if bar:
                day_irx = bar["close"]
        events.extend(apply_bar(state, frames, bar_date, day_irx, prev_bar_date=prev))
        prev = bar_date
    latest = _as_date(frames["SPY"].index[-1])
    # Refresh marks even when the bar was already processed.
    if not dates:
        for arm_name in ARMS:
            _arm_totals(state["arms"][arm_name], frames, latest)
        state["irx_pct"] = irx_pct
    signals = snapshot_signals(frames, latest)
    return {
        "changed": bool(dates),
        "bars_processed": [str(d) for d in dates],
        "latest_bar": str(latest),
        "already_processed": not dates,
        "events": events,
        "signals": signals,
        "irx_pct": irx_pct,
        "equity_usd": {name: state["arms"][name]["equity_usd"] for name in ARMS},
    }

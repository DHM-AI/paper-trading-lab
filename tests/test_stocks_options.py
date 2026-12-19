"""Paper accounting for the stocks and options books. No network."""
import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bots.options.engine import (
    bs_call_delta,
    bs_call_price,
    close_spread,
    fresh_state as options_fresh,
    implied_vol_call,
    in_execution_window,
    open_spread,
    pick_expiry,
    quote_is_sane,
    settle_expiry,
    size_contracts,
)
from bots.stocks.engine import (
    apply_bar,
    apply_live,
    fresh_state,
    rsi2_signal,
    wilder_rsi,
)

ET = ZoneInfo("America/New_York")


def _frame(closes, start="2024-01-02"):
    idx = pd.bdate_range(start, periods=len(closes))
    close = pd.Series(closes, index=idx, dtype="float64")
    return pd.DataFrame({"Close": close, "Adj Close": close})


class StocksEngineTest(unittest.TestCase):
    def test_rsi2_uses_wilder_alpha_half(self):
        close = pd.Series([10.0, 11.0, 10.5, 10.2, 10.8, 11.4, 11.0])
        rsi = wilder_rsi(close, 2)
        self.assertTrue(pd.notna(rsi.iloc[-1]))
        self.assertGreaterEqual(float(rsi.iloc[-1]), 0.0)
        self.assertLessEqual(float(rsi.iloc[-1]), 100.0)
        # A two-day collapse from a high print should push RSI(2) well below 10.
        crash = pd.Series([10.0] * 8 + [12.0, 11.2, 10.1, 8.8, 7.4])
        self.assertLess(float(wilder_rsi(crash, 2).iloc[-1]), 10.0)

    def test_enter_and_exit_rules(self):
        enter = {"close": 110.0, "rsi2": 8.0, "sma200": 100.0, "sma5": 109.0}
        self.assertEqual(rsi2_signal(enter, False), "enter")
        self.assertEqual(rsi2_signal(enter, True), "exit")  # close > sma5
        hold = {"close": 108.0, "rsi2": 40.0, "sma200": 100.0, "sma5": 109.0}
        self.assertEqual(rsi2_signal(hold, True), "hold")
        below = {"close": 90.0, "rsi2": 8.0, "sma200": 100.0, "sma5": 91.0}
        self.assertEqual(rsi2_signal(below, False), "flat")

    def test_first_bar_buys_benchmark_and_is_idempotent(self):
        # 220 rising bars so SMA200 exists, then a dip that is still above SMA200
        # with a crushed RSI(2).
        closes = [100.0 + i * 0.2 for i in range(210)]
        closes += [closes[-1] - 3.0, closes[-1] - 6.5]
        spy = _frame(closes)
        qqq = _frame([c * 1.1 for c in closes])
        iwm = _frame([c * 0.8 for c in closes])
        irx = _frame([4.0] * len(closes))
        frames = {"SPY": spy, "QQQ": qqq, "IWM": iwm, "^IRX": irx}
        state = fresh_state()
        now = datetime(2026, 12, 18, 22, 0, tzinfo=timezone.utc)
        report = apply_live(state, frames, now=now)
        self.assertTrue(report["changed"])
        self.assertEqual(state["arms"]["spy_bh"]["bought"], True)
        self.assertGreater(state["arms"]["spy_bh"]["sleeves"]["SPY"]["shares"], 0)
        # 5 bps on the buy. Idle cash may have earned one day of T-bill first.
        self.assertGreaterEqual(state["arms"]["spy_bh"]["fees_usd"], 5.0)
        self.assertLess(state["arms"]["spy_bh"]["fees_usd"], 5.01)
        last = state["last_bar_date"]
        again = apply_live(state, frames, now=now)
        self.assertTrue(again["already_processed"])
        self.assertEqual(state["last_bar_date"], last)
        self.assertEqual(again["events"], [])

    def test_apply_bar_charges_tbill_on_idle_cash(self):
        closes = [100.0 + i * 0.05 for i in range(205)]
        frames = {
            "SPY": _frame(closes),
            "QQQ": _frame(closes),
            "IWM": _frame(closes),
            "^IRX": _frame([5.0] * len(closes)),
        }
        state = fresh_state()
        bar = frames["SPY"].index[-1].date()
        apply_bar(state, frames, bar, 5.0, prev_bar_date=None)
        # RSI is not crushed, so rsi2_spy stays in cash and earns one day of 5%.
        cash = state["arms"]["rsi2_spy"]["sleeves"]["SPY"]["cash"]
        self.assertGreater(cash, 10_000.0)
        self.assertAlmostEqual(cash, 10_000.0 * ((1.05) ** (1 / 365.0)), places=6)


class OptionsEngineTest(unittest.TestCase):
    def test_quote_sanity_and_window(self):
        now = datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc)
        ok, reason = quote_is_sane(1.20, 1.30, now - timedelta(hours=2), now=now)
        self.assertTrue(ok, reason)
        wide, why = quote_is_sane(1.00, 1.50, now - timedelta(hours=2), now=now)
        self.assertFalse(wide)
        self.assertEqual(why, "wide_spread")
        stale, why = quote_is_sane(1.20, 1.30, now - timedelta(days=4), now=now)
        self.assertFalse(stale)
        self.assertEqual(why, "stale_trade")
        weekday_open = datetime(2026, 12, 18, 15, 0, tzinfo=ET)  # 10:00 ET? 15:00 ET
        self.assertTrue(in_execution_window(datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc)))  # 10:00 ET
        self.assertFalse(in_execution_window(datetime(2026, 12, 18, 21, 0, tzinfo=timezone.utc)))  # 16:00 ET
        self.assertFalse(in_execution_window(datetime(2026, 12, 19, 15, 0, tzinfo=timezone.utc)))  # Saturday
        self.assertTrue(weekday_open)

    def test_black_scholes_round_trip_and_delta(self):
        spot, strike, t, rate, div, vol = 100.0, 100.0, 30 / 365.0, 0.04, 0.011, 0.20
        price = bs_call_price(spot, strike, t, rate, div, vol)
        iv = implied_vol_call(price, spot, strike, t, rate, div)
        self.assertIsNotNone(iv)
        self.assertAlmostEqual(iv, vol, places=4)
        delta = bs_call_delta(spot, strike, t, rate, div, vol)
        self.assertGreater(delta, 0.45)
        self.assertLess(delta, 0.60)

    def test_expiry_pick_and_sizing(self):
        today = datetime(2026, 12, 18).date()
        picked = pick_expiry(["2026-12-21", "2027-01-15", "2027-01-29", "2027-03-19"], today)
        self.assertEqual(str(picked[0]), "2027-01-15")
        self.assertEqual(picked[1], 28)
        self.assertEqual(size_contracts(100_000, 4.0), 12)  # 5% / 400 = 12.5 -> 12
        self.assertEqual(size_contracts(100_000, 80.0), 1)  # 8000 <= 10% of equity
        self.assertEqual(size_contracts(100_000, 120.0), 0)  # 12000 > 10%

    def test_open_close_and_expiry_settlement(self):
        state = options_fresh()
        spread = {
            "expiry": "2027-01-15",
            "dte": 28,
            "long": {"contract": "L", "strike": 100.0, "ask": 5.0, "bid": 4.8, "delta": 0.50},
            "short": {"contract": "S", "strike": 105.0, "ask": 3.1, "bid": 3.0, "delta": 0.30},
            "debit_per_share": 2.0,
        }
        opened = open_spread(state, spread, 2, "2026-12-18")
        self.assertIsNotNone(opened)
        # debit 2 * 100 * 2 + 0.65*2*2 = 400 + 2.60
        self.assertAlmostEqual(state["cash"], 100_000 - 402.60, places=4)
        closed = close_spread(
            state,
            {"long": {"bid": 6.0, "ask": 6.2}, "short": {"bid": 3.2, "ask": 3.4}},
            "rsi2_exit",
        )
        self.assertIsNotNone(closed)
        # credit 6.0-3.4=2.6; proceeds 2.6*100*2 - 2.60 = 517.40
        self.assertAlmostEqual(closed["proceeds_usd"], 517.40, places=4)
        self.assertIsNone(state["position"])

        state = options_fresh()
        open_spread(state, spread, 1, "2026-12-18")
        settled = settle_expiry(state, 110.0)
        # width 5, proceeds 500; entry cost 2*100 + 1.30 = 201.30
        self.assertAlmostEqual(settled["proceeds_usd"], 500.0, places=4)
        self.assertIsNone(state["position"])


if __name__ == "__main__":
    unittest.main()

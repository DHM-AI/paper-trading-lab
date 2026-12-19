"""Paper accounting for the trend, carry, and prediction-market books. No network."""
import os, sys, tempfile, unittest
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bots.carry.engine import simulate_coin
from bots.predmarket.engine import evaluate_rules, pnl_per_dollar, polymarket_winner, resolve_polymarket, taker_fee
from bots.trend.engine import fresh_state, performance, run_period, sma_long, mom_long


def bars(start, prices):
    midnight = datetime(start.year, start.month, start.day, tzinfo=timezone.utc).timestamp()
    return [(int(midnight + i * 86400), float(px)) for i, px in enumerate(prices)]


class TrendTest(unittest.TestCase):
    def test_sma_is_strict(self):
        rows = [(i, 10.0) for i in range(5)]
        self.assertIs(sma_long(rows, 4, n=3), False)
        rows[-1] = (4, 11.0)
        self.assertIs(sma_long(rows, 4, n=3), True)
        self.assertIsNone(sma_long(rows, 1, n=3))

    def test_momentum_sign(self):
        rows = [(0, 10.0), (1, 10.0), (2, 13.0)]
        self.assertIs(mom_long(rows, 2, n=2), True)
        rows[2] = (2, 9.0)
        self.assertIs(mom_long(rows, 2, n=2), False)

    def test_arm_a_fees_and_arm_b_monday_only(self):
        # Bars: Dec 30 through Jan 3. Monday Jan 3 sees the Jan 2 close.
        # Tuesday Jan 4 sees the Jan 3 close, which rips, but arm B does not enter off-Monday.
        series = {"BTC": bars(date(2021, 12, 30), [20, 20, 20, 10, 30])}
        books, rows, _prices, _closes, arm_b = run_period(
            series, date(2022, 1, 3), date(2022, 1, 4), sma_n=2, mom_n=1, start_usd=100
        )
        self.assertEqual(books["B"]["trades"], 0)
        self.assertFalse(arm_b["BTC"])
        self.assertAlmostEqual(books["B"]["sleeves"]["BTC"]["cash"], 100)
        # Arm A is cash on Monday (10 is not above the 2-day average) and buys Tuesday at 30.
        self.assertEqual(books["A"]["trades"], 1)
        self.assertAlmostEqual(rows[-1]["A"], 99.4)
        self.assertAlmostEqual(books["A"]["fees_usd"], 0.6)
        # Buy and hold bought Monday at 10 and is marked at 30.
        self.assertEqual(books["buy_and_hold"]["trades"], 1)
        self.assertAlmostEqual(rows[-1]["buy_and_hold"], 298.2)

    def test_round_trip_sells_at_the_new_close(self):
        series = {"BTC": bars(date(2022, 1, 1), [10, 20, 30, 10])}
        books, rows, _p, _c, _b = run_period(
            series, date(2022, 1, 3), date(2022, 1, 5), sma_n=2, mom_n=28, start_usd=100
        )
        # Jan 3 buys at 20 (fee 0.6). Jan 4 marks 149.1. Jan 5 sells at 10.
        self.assertAlmostEqual(rows[0]["A"], 99.4)
        self.assertAlmostEqual(rows[1]["A"], 149.1)
        self.assertAlmostEqual(rows[2]["A"], 49.4018)
        self.assertEqual(books["A"]["trades"], 2)
        self.assertAlmostEqual(books["A"]["sleeves"]["BTC"]["units"], 0)

    def test_drawdown_and_cagr(self):
        stats = performance(100, [{"date": "2022-01-02", "equity_usd": 50}], date(2022, 1, 1), date(2022, 1, 2))
        self.assertAlmostEqual(stats["max_drawdown"], -0.5)
        self.assertEqual(stats["days"], 1)
        doubled = performance(
            100, [{"date": "2023-01-01", "equity_usd": 200}], date(2022, 1, 1), date(2023, 1, 1)
        )
        self.assertAlmostEqual(doubled["cagr"], 2 ** (365.25 / 365) - 1, places=6)


class CarryTest(unittest.TestCase):
    def test_enters_above_10_and_accrues_the_short(self):
        start = 1_700_000_000
        step = 8 * 3600
        # 0.0002 per 8h is about 21.9% annualized.
        events = [{"t": start + i * step, "rate": 0.0002} for i in range(120)]
        row = simulate_coin(events)
        self.assertTrue(row["in_position"])
        self.assertEqual(row["trades"], 1)
        self.assertAlmostEqual(row["fees_usd"], 0.2)
        # Entry on the first settlement with 6.5 days of span (index 20). 99 settlements pay.
        self.assertAlmostEqual(row["funding_usd"], 1.98)
        self.assertAlmostEqual(row["equity_usd"], 101.78)

    def test_exits_below_3_and_ignores_a_weak_rate(self):
        start = 1_700_000_000
        step = 8 * 3600
        high = [{"t": start + i * step, "rate": 0.0002} for i in range(120)]
        low_start = high[-1]["t"] + step
        low = [{"t": low_start + i * step, "rate": 0.00001} for i in range(40)]
        row = simulate_coin(high + low)
        self.assertFalse(row["in_position"])
        self.assertEqual(row["trades"], 2)
        self.assertAlmostEqual(row["fees_usd"], 0.4)
        quiet = [{"t": start + i * step, "rate": 0.00001} for i in range(90)]
        flat = simulate_coin(quiet)
        self.assertEqual(flat["trades"], 0)
        self.assertAlmostEqual(flat["equity_usd"], 100)
        self.assertFalse(flat["in_position"])


class PredmarketTest(unittest.TestCase):
    def test_resolution_waits_for_the_window_to_end(self):
        market = {
            "closed": False,
            "end_ts": 2_000_000,
            "raw_outcomes": ["Up", "Down"],
            "raw_prices": ["0.99", "0.01"],
        }
        self.assertIsNone(resolve_polymarket(market, now=2_000_000 - 100))
        self.assertEqual(resolve_polymarket(market, now=2_000_000 + 60), "Up")
        closed = dict(market, closed=True, end_ts=9_999_999_999)
        self.assertEqual(resolve_polymarket(closed, now=1), "Up")

    def test_closed_market_is_read_from_the_slug_url(self):
        def get(url):
            if url.endswith("/markets?slug=abc"):
                return []
            if url.endswith("/markets/slug/abc"):
                return {
                    "slug": "abc",
                    "closed": True,
                    "endDate": "2026-12-16T15:00:00Z",
                    "outcomes": "[\"Up\", \"Down\"]",
                    "outcomePrices": "[\"0\", \"1\"]",
                }
            raise AssertionError(url)
        self.assertEqual(polymarket_winner("abc", get=get, now=1_800_000_000), "Down")

    def test_fee_matches_the_published_table(self):
        # 100 shares at 50c, rate 0.05: $1.25. Rate 0.07, the older crypto schedule: $1.75.
        self.assertAlmostEqual(taker_fee(100, 0.50, 0.05), 1.25)
        self.assertAlmostEqual(taker_fee(100, 0.50, 0.07), 1.75)
        won = pnl_per_dollar(0.50, 0.05, 1, True)
        self.assertAlmostEqual(won, 1 / 0.5125 - 1)
        self.assertEqual(pnl_per_dollar(0.50, 0.05, 1, False), -1)

    def test_rules_score_resolved_polymarket_rows_only(self):
        t0 = 1_700_000_000
        snapshots = [
            self._snap("m-fav", t0, 90, 0.90, 0.91, 0.10, 0.11, spot=100, rate=0.05),
            self._snap("m-early", t0, 180, 0.90, 0.91, 0.10, 0.11, spot=100, rate=0.05),
            self._snap("m-mom", t0, 600, 0.40, 0.42, 0.58, 0.60, spot=100, rate=0.05),
            self._snap("m-mom", t0 + 300, 300, 0.40, 0.42, 0.55, 0.58, spot=110, rate=0.05),
            self._snap("m-kalshi", t0, 60, 0.90, 0.91, 0.09, 0.10, spot=100, rate=None, venue="kalshi"),
        ]
        resolutions = {
            "m-fav": {"winner": "Up"},
            "m-mom": {"winner": "Down"},
        }
        report = evaluate_rules(snapshots, resolutions)
        fav = report["rules"]["favorite_2m"]
        mom = report["rules"]["spot_momentum"]
        self.assertEqual(fav["sample_size"], 1)
        self.assertEqual(fav["wins"], 1)
        self.assertAlmostEqual(fav["hit_rate"], 1)
        self.assertAlmostEqual(fav["avg_pnl_per_usd"], pnl_per_dollar(0.91, 0.05, 1, True), places=6)
        self.assertEqual(mom["sample_size"], 1)
        self.assertEqual(mom["wins"], 0)
        self.assertAlmostEqual(mom["avg_pnl_per_usd"], -1)
        self.assertTrue(all(t["venue"] == "polymarket" for t in report["trades"]["favorite_2m"]))
        self.assertEqual(len(report["trades"]["spot_momentum"]), 1)
        self.assertEqual(report["trades"]["spot_momentum"][0]["side"], "Up")

    def _snap(self, market_id, ts, ttc, up_mid, up_ask, down_mid, down_ask, spot, rate, venue="polymarket"):
        return {
            "ts": ts,
            "market_id": market_id,
            "venue": venue,
            "asset": "BTC",
            "window": "15m",
            "question": market_id,
            "seconds_to_close": ttc,
            "fee_rate": rate,
            "fee_exponent": 1,
            "spot": spot,
            "outcomes": {
                "Up": {"bid": up_mid - 0.01, "ask": up_ask, "mid": up_mid},
                "Down": {"bid": down_mid - 0.01, "ask": down_ask, "mid": down_mid},
            },
        }


class SummaryTest(unittest.TestCase):
    def test_summary_lists_the_three_books(self):
        import scripts.write_summary as summary

        with tempfile.TemporaryDirectory() as tmp:
            backtest = {
                "start": "2022-01-01",
                "end": "2026-12-16",
                "priced_through": "2026-12-15",
                "arms": {
                    "A": {
                        "cagr_pct": 12.5, "max_drawdown_pct": -30.0, "trades": 40,
                        "end_equity_usd": 150.0, "fees_usd": 8.0,
                        "buy_and_hold": {
                            "cagr_pct": 20.0, "max_drawdown_pct": -70.0, "trades": 3, "end_equity_usd": 220.0,
                        },
                    },
                    "B": {
                        "cagr_pct": 5.0, "max_drawdown_pct": -25.0, "trades": 20,
                        "end_equity_usd": 120.0, "fees_usd": 4.0,
                        "buy_and_hold": {
                            "cagr_pct": 20.0, "max_drawdown_pct": -70.0, "trades": 3, "end_equity_usd": 220.0,
                        },
                    },
                },
            }
            carry = {
                "source": "okx", "first_time": "2024-01-01T00:00:00Z", "last_time": "2026-12-16T08:00:00Z",
                "events": 100, "equity_usd": 310.0, "start_usd": 300.0, "pnl_usd": 10.0,
                "funding_usd": 12.0, "fees_usd": 2.0, "trades": 6,
                "coins": {
                    "BTC": {
                        "annualized_latest": 0.12, "annualized_7d": 0.11, "in_position": True,
                        "equity_usd": 105.0, "funding_usd": 6.0, "fees_usd": 1.0, "trades": 2,
                    }
                },
            }
            rules = {
                "snapshots": 12, "markets_found": 2,
                "markets": [{"venue": "polymarket", "asset": "BTC", "window": "15m", "question": "Bitcoin Up or Down"}],
                "rules": {
                    "favorite_2m": {"sample_size": 4, "unresolved": 1, "hit_rate_pct": 75.0, "avg_pnl_per_usd": 0.02},
                    "spot_momentum": {"sample_size": 3, "unresolved": 0, "hit_rate_pct": 33.3333, "avg_pnl_per_usd": -0.1},
                },
                "fee_note": "fee note",
            }
            state = fresh_state()
            state["last_decision_date"] = "2026-12-16"
            state["last_close_date"] = "2026-12-15"
            state["equity_usd"] = {"A": 99.4, "B": 100.0, "buy_and_hold": 99.4}
            state["trades"] = {"A": 2, "B": 0, "buy_and_hold": 3}
            state["positions"] = {"A": {"BTC": "long"}, "B": {"BTC": "cash"}}
            paths = {}
            for name, obj in (
                ("backtest.json", backtest), ("state.json", state), ("carry.json", carry), ("rules.json", rules),
            ):
                path = os.path.join(tmp, name)
                with open(path, "w", encoding="utf-8") as fh:
                    import json
                    json.dump(obj, fh)
                paths[name] = path
            text = summary.markdown({
                "generated_at": "2026-12-16T00:00:00Z",
                "corki": summary.corki_stats(os.path.join(tmp, "missing.db"), os.path.join(ROOT, "bots", "corki", "config.json")),
                "memecoin_graduation": summary.memecoin_stats(os.path.join(tmp, "missing.jsonl"), ""),
                "trend": summary.trend_stats(paths["backtest.json"], paths["state.json"]),
                "carry": summary.carry_stats(paths["carry.json"]),
                "predmarket": summary.predmarket_stats(paths["rules.json"], ""),
            })
        self.assertIn("## Trend", text)
        self.assertIn("## Carry", text)
        self.assertIn("## Prediction markets", text)
        self.assertIn("## Stocks", text)
        self.assertIn("## Options", text)
        self.assertIn("+12.50%", text)
        self.assertIn("$150.00", text)
        self.assertIn("okx", text)
        self.assertIn("Bitcoin Up or Down", text)
        self.assertIn("+0.020000", text)


if __name__ == "__main__":
    unittest.main()

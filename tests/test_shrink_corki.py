"""The published Corki database stays under GitHub's file cap. No network."""
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.shrink_corki_db import shrink

SCHEMA = """
create table tokens(mint text primary key, pool text, name text, dex text, created_at text, first_seen text, source text);
create table snapshots(ts text, mint text, price_usd real, liq_usd real, mcap_usd real, vol_m5 real, vol_h1 real,
  buys_m5 int, sells_m5 int, buyers_m5 int, sellers_m5 int, buys_h1 int, sells_h1 int, buyers_h1 int, chg_m5 real, chg_h1 real);
create table decisions(id integer primary key, ts text, book text, mint text, name text, stage text, gate text,
  result text, reason text, score real, price_usd real, detail text);
create table trades(id integer primary key, book text, mint text, name text, entry_ts text, entry_price real,
  size_usd real, tokens_raw real, decimals int, fees_usd real, score real, exit_ts text, exit_value_usd real, exit_reason text,
  pnl_usd real, pnl_pct real, peak_pct real, status text);
create table equity(ts text, book text, balance_usd real, open_value_usd real, equity_usd real);
create table runs(id integer primary key, started text, ended text, mode text, config text, notes text);
"""

NOW = datetime(2026, 12, 17, 22, 16, tzinfo=timezone.utc)


class ShrinkCorkiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "paper.db")
        conn = sqlite3.connect(self.path)
        conn.executescript(SCHEMA)
        conn.execute(
            "insert into trades(book,mint,name,status) values('nov5','mint-trade','Coin','CLOSED')"
        )
        conn.execute(
            "insert into equity values('2026-12-13T00:00:00Z','nov5',36.15,0,36.15)"
        )
        conn.execute("insert into runs(started,mode) values('2026-12-13T00:00:00Z','PAPER')")
        rows = [
            ("2026-12-13T00:00:00Z", "old"),
            ("2026-12-16T00:00:00Z", "kept"),
        ]
        for ts, mint in rows:
            conn.execute(
                "insert into snapshots(ts,mint) values(?,?)", (ts, mint)
            )
            conn.execute(
                "insert into tokens values(?,?,?,?,?,?,?)",
                (mint, "pool", mint, "raydium", ts, ts, "new"),
            )
        conn.execute(
            "insert into tokens values('mint-trade','pool','Coin','raydium','2026-12-13T00:00:00Z','2026-12-13T00:00:00Z','new')"
        )
        conn.execute(
            "insert into decisions(ts,book,mint,result) values('2026-12-13T00:00:00Z','nov5','old','KILL')"
        )
        conn.execute(
            "insert into decisions(ts,book,mint,result) values('2026-12-13T00:00:00Z','nov5','old','BUY')"
        )
        conn.execute(
            "insert into decisions(ts,book,mint,result) values('2026-12-16T12:00:00Z','nov5','kept','KILL')"
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        self.tmp.cleanup()

    def test_keeps_the_paper_account_and_recent_scout_rows(self):
        shrink(self.path, now=NOW, keep_days=2)
        conn = sqlite3.connect(self.path)
        self.assertEqual(
            [r[0] for r in conn.execute("select mint from snapshots order by ts")],
            ["kept"],
        )
        self.assertEqual(
            conn.execute("select result from decisions order by ts, result").fetchall(),
            [("BUY",), ("KILL",)],
        )
        kept_tokens = {r[0] for r in conn.execute("select mint from tokens")}
        self.assertEqual(kept_tokens, {"kept", "mint-trade"})
        self.assertEqual(conn.execute("select count(*) from trades").fetchone()[0], 1)
        self.assertEqual(conn.execute("select count(*) from equity").fetchone()[0], 1)
        self.assertEqual(conn.execute("select count(*) from runs").fetchone()[0], 1)
        conn.close()


if __name__ == "__main__":
    unittest.main()

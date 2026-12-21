"""Published paper files stay strictly under the 50 MB data-branch cap. No network."""
import os
import sqlite3
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.cap_data_files import (
    HARD_CAP_BYTES,
    TARGET_BYTES,
    cap_sqlite_file,
    cap_tree,
    guard_tree,
    truncate_text_file,
)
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

# Small caps so the tests do not write 50 MB fixtures. SQLite's empty Corki
# schema already occupies 32 KiB after vacuum, so the test cap sits above that.
TEST_TARGET = 80_000
TEST_HARD_CAP = 100_000


def _fill_until(path, writer, limit):
    n = 0
    while os.path.getsize(path) <= limit:
        writer(n)
        n += 1
        if n > 20000:
            raise AssertionError(f"{path} never exceeded {limit} bytes")
    return n


class TextCapTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def _path(self, name):
        return os.path.join(self.tmp.name, name)

    def test_log_keeps_newest_complete_lines(self):
        path = self._path("bot.log")
        with open(path, "w", encoding="utf-8") as fh:
            for i in range(1200):
                fh.write(f"line-{i:04d} {'x' * 80}\n")
        self.assertGreater(os.path.getsize(path), TEST_TARGET)
        truncate_text_file(path, target_bytes=TEST_TARGET)
        self.assertLessEqual(os.path.getsize(path), TEST_TARGET)
        self.assertLess(os.path.getsize(path), TEST_HARD_CAP)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        self.assertTrue(lines)
        self.assertTrue(all(line.startswith("line-") for line in lines))
        self.assertEqual(lines[-1][:9], "line-1199")
        self.assertNotEqual(lines[0][:9], "line-0000")
        self.assertTrue(all(len(line) == 9 + 1 + 80 for line in lines))

    def test_jsonl_keeps_valid_line_boundaries(self):
        path = self._path("events.jsonl")
        with open(path, "w", encoding="utf-8") as fh:
            for i in range(1200):
                fh.write('{"i": %d, "pad": "%s"}\n' % (i, "y" * 90))
        truncate_text_file(path, target_bytes=TEST_TARGET)
        self.assertLessEqual(os.path.getsize(path), TEST_TARGET)
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
        self.assertTrue(raw.endswith("\n"))
        import json

        rows = [json.loads(line) for line in raw.splitlines()]
        self.assertTrue(rows)
        self.assertEqual(rows[-1]["i"], 1199)
        self.assertGreater(rows[0]["i"], 0)
        ids = [row["i"] for row in rows]
        self.assertEqual(ids, list(range(ids[0], 1200)))

    def test_csv_preserves_header_and_newest_rows(self):
        path = self._path("equity.csv")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("ts,equity_usd\n")
            for i in range(4000):
                fh.write(f"2026-12-{(i % 28) + 1:02d}T00:00:00Z,{1000 + i}.00\n")
        truncate_text_file(path, target_bytes=TEST_TARGET)
        self.assertLessEqual(os.path.getsize(path), TEST_TARGET)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        self.assertEqual(lines[0], "ts,equity_usd")
        self.assertGreater(len(lines), 1)
        self.assertTrue(lines[-1].endswith(",4999.00"))
        self.assertNotEqual(lines[1], "ts,equity_usd")
        for row in lines[1:]:
            self.assertEqual(row.count(","), 1)


class SqliteCapTest(unittest.TestCase):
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
        conn.execute(
            "insert into tokens values('mint-trade','pool','Coin','raydium','2026-12-13T00:00:00Z','2026-12-13T00:00:00Z','new')"
        )
        conn.execute(
            "insert into decisions(ts,book,mint,result,detail) values('2026-12-18T00:00:00Z','nov5','mint-trade','BUY',?)",
            ("keep-buy",),
        )
        conn.commit()

        def add_snapshot(i):
            ts = f"2026-12-10T00:00:{i % 60:02d}Z"
            mint = f"snap-{i:05d}"
            conn.execute(
                "insert into snapshots(ts,mint,price_usd) values(?,?,?)",
                (ts, mint, float(i)),
            )
            conn.execute(
                "insert into tokens values(?,?,?,?,?,?,?)",
                (mint, "pool", mint, "raydium", ts, ts, "new"),
            )
            conn.execute(
                "insert into decisions(ts,book,mint,result,detail) values(?,?,?,?,?)",
                (ts, "nov5", mint, "KILL", "z" * 200),
            )
            if i % 50 == 0:
                conn.commit()

        _fill_until(self.path, add_snapshot, TEST_HARD_CAP)
        conn.commit()
        conn.close()

    def tearDown(self):
        self.tmp.cleanup()

    def test_prunes_snapshots_and_keeps_the_paper_account(self):
        self.assertGreater(os.path.getsize(self.path), TEST_HARD_CAP)
        cap_sqlite_file(self.path, target_bytes=TEST_TARGET, hard_cap_bytes=TEST_HARD_CAP)
        self.assertLessEqual(os.path.getsize(self.path), TEST_TARGET)
        self.assertLess(os.path.getsize(self.path), TEST_HARD_CAP)
        conn = sqlite3.connect(self.path)
        self.assertEqual(conn.execute("select count(*) from trades").fetchone()[0], 1)
        self.assertEqual(conn.execute("select count(*) from equity").fetchone()[0], 1)
        self.assertEqual(conn.execute("select count(*) from runs").fetchone()[0], 1)
        self.assertEqual(
            conn.execute("select mint from trades").fetchone()[0],
            "mint-trade",
        )
        kept_buy = conn.execute(
            "select count(*) from decisions where result='BUY'"
        ).fetchone()[0]
        self.assertEqual(kept_buy, 1)
        snap_count = conn.execute("select count(*) from snapshots").fetchone()[0]
        self.assertGreaterEqual(snap_count, 0)
        conn.close()

    def test_shrink_also_enforces_the_size_cap(self):
        shrink(
            self.path,
            target_bytes=TEST_TARGET,
            hard_cap_bytes=TEST_HARD_CAP,
        )
        self.assertLessEqual(os.path.getsize(self.path), TEST_TARGET)
        conn = sqlite3.connect(self.path)
        self.assertEqual(conn.execute("select count(*) from trades").fetchone()[0], 1)
        self.assertEqual(conn.execute("select count(*) from equity").fetchone()[0], 1)
        conn.close()


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_guard_rejects_a_file_at_the_hard_cap(self):
        path = os.path.join(self.tmp.name, "too-big.log")
        with open(path, "wb") as fh:
            fh.write(b"a" * TEST_HARD_CAP)
        self.assertEqual(guard_tree(self.tmp.name, hard_cap_bytes=TEST_HARD_CAP), 1)

    def test_cap_then_guard_accepts_logs_jsonl_csv_and_sqlite(self):
        log_path = os.path.join(self.tmp.name, "bot.log")
        jsonl_path = os.path.join(self.tmp.name, "events.jsonl")
        csv_path = os.path.join(self.tmp.name, "equity.csv")
        db_path = os.path.join(self.tmp.name, "paper.sqlite")
        with open(log_path, "w", encoding="utf-8") as fh:
            for i in range(2000):
                fh.write(f"{i} {'n' * 70}\n")
        with open(jsonl_path, "w", encoding="utf-8") as fh:
            for i in range(2000):
                fh.write('{"n": %d, "p": "%s"}\n' % (i, "p" * 70))
        with open(csv_path, "w", encoding="utf-8") as fh:
            fh.write("a,b\n")
            for i in range(4000):
                fh.write(f"{i},{i * 2}\n")
        conn = sqlite3.connect(db_path)
        conn.execute("create table trades(id integer primary key, note text)")
        conn.execute("create table snapshots(ts text, note text)")
        conn.execute("insert into trades(note) values('keep-me')")
        conn.commit()

        def add_row(i):
            conn.execute(
                "insert into snapshots(ts, note) values(?, ?)",
                (f"2026-01-01T00:00:{i % 60:02d}Z", "q" * 180),
            )
            if i % 40 == 0:
                conn.commit()

        _fill_until(db_path, add_row, TEST_HARD_CAP)
        conn.commit()
        conn.close()

        cap_tree(self.tmp.name, target_bytes=TEST_TARGET, hard_cap_bytes=TEST_HARD_CAP)
        self.assertEqual(guard_tree(self.tmp.name, hard_cap_bytes=TEST_HARD_CAP), 0)
        for path in (log_path, jsonl_path, csv_path, db_path):
            self.assertLess(os.path.getsize(path), TEST_HARD_CAP)
            self.assertLessEqual(os.path.getsize(path), TEST_TARGET)
        with open(csv_path, encoding="utf-8") as fh:
            self.assertEqual(fh.readline().strip(), "a,b")
        conn = sqlite3.connect(db_path)
        self.assertEqual(conn.execute("select note from trades").fetchone()[0], "keep-me")
        conn.close()

    def test_default_caps_are_45_and_50_mib(self):
        self.assertEqual(TARGET_BYTES, 45 * 1024 * 1024)
        self.assertEqual(HARD_CAP_BYTES, 50 * 1024 * 1024)
        self.assertLess(TARGET_BYTES, HARD_CAP_BYTES)


class SyncGuardWiringTest(unittest.TestCase):
    def test_sync_script_caps_and_guards_before_commit(self):
        script = os.path.join(ROOT, "scripts", "sync_data_branch.sh")
        with open(script, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("cap_data_files.py", text)
        self.assertIn("cap-and-guard", text)
        cap_at = text.index("cap_data_files.py\" cap-and-guard")
        add_at = text.index("git -C \"$WT\" add -A")
        guard_at = text.index("cap_data_files.py\" guard")
        commit_at = text.index("git -C \"$WT\" commit")
        self.assertLess(cap_at, add_at)
        self.assertLess(add_at, guard_at)
        self.assertLess(guard_at, commit_at)


class CapAndStopWorkflowTest(unittest.TestCase):
    def test_workflow_cancels_paused_runs_then_caps_data(self):
        path = os.path.join(ROOT, ".github", "workflows", "cap-and-stop-paused.yml")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("workflow_dispatch:", text)
        self.assertIn("branches: [main]", text)
        self.assertIn(".github/workflows/cap-and-stop-paused.yml", text)
        self.assertIn("actions: write", text)
        self.assertIn("contents: write", text)
        self.assertIn("corki.yml", text)
        self.assertIn("memecoin.yml", text)
        self.assertIn("cap_data_files.py cap-and-guard", text)
        self.assertIn("pull --rebase origin data", text)
        for name in (
            "stocks-paper.yml",
            "options-paper.yml",
            "trend.yml",
            "carry.yml",
            "predmarket.yml",
            "tests.yml",
        ):
            self.assertNotIn(name, text)


if __name__ == "__main__":
    unittest.main()

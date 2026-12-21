#!/usr/bin/env python3
"""Shrink a published Corki paper.db so GitHub will accept the push.

GitHub rejects files over 100MB. Published paper files are kept strictly
under 50MB. Corki's sqlite file is mostly scout noise: pool snapshots and
KILL/SKIP decisions. Those grow about half a megabyte an hour. Trades,
equity, runs, and buy/reject rows are the paper account, so they stay.
Tokens that still have a trade stay too.

The live desk is not modified. scripts/sync_data_branch.sh runs this on the
copy that gets committed, then cap_data_files.py enforces the 50MB cap on
every file in the data snapshot.
"""
import os
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.cap_data_files import HARD_CAP_BYTES, TARGET_BYTES, cap_sqlite_file

KEEP_DAYS = 2


def shrink(path, now=None, keep_days=KEEP_DAYS, target_bytes=TARGET_BYTES, hard_cap_bytes=HARD_CAP_BYTES):
    """Drop scout rows older than keep_days, then prune until under the size cap."""
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    cutoff = (moment - timedelta(days=keep_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    conn = sqlite3.connect(path, timeout=60)
    try:
        conn.execute("delete from snapshots where ts < ?", (cutoff,))
        conn.execute(
            "delete from decisions where ts < ? and result in ('KILL', 'SKIP')",
            (cutoff,),
        )
        conn.execute(
            """
            delete from tokens
            where first_seen < ?
              and mint not in (select distinct mint from trades)
            """,
            (cutoff,),
        )
        conn.commit()
        conn.execute("vacuum")
    finally:
        conn.close()
    cap_sqlite_file(path, target_bytes=target_bytes, hard_cap_bytes=hard_cap_bytes)
    return cutoff


def main(argv):
    if len(argv) != 2:
        print("usage: shrink_corki_db.py paper.db", file=sys.stderr)
        return 2
    cutoff = shrink(argv[1])
    print(f"shrunk {argv[1]} (kept rows at or after {cutoff})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

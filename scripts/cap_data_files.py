#!/usr/bin/env python3
"""Keep every published paper-data file strictly under 50 MB.

GitHub rejects a push once any file reaches 100 MB. Corki's paper.db hit
101.1 MB on Dec 17-18, so checkpoints now prune and truncate before commit.
The live desk copies are not modified; sync_data_branch.sh runs this on the
data-branch snapshot.

Target size is 45 MB. The hard cap is 50 MB: a file at or above that size
must never be committed. SQLite pruning keeps trades, equity, and runs, and
drops oldest snapshots, then non-essential decisions, then unused tokens.
Text logs, JSONL, and CSV keep the newest complete lines (CSV keeps its
header). Other oversized files are left for the size guard to reject.
"""
from __future__ import annotations

import argparse
import os
import re
import sqlite3
import sys

MB = 1024 * 1024
TARGET_BYTES = 45 * MB
HARD_CAP_BYTES = 50 * MB

SQLITE_SUFFIXES = (".db", ".sqlite", ".sqlite3")
TEXT_SUFFIXES = (".log", ".jsonl", ".csv")
PROTECTED_TABLES = frozenset({"trades", "equity", "runs"})
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# Oldest non-essential rows first. BUY/REJECT decisions stay until later
# because Corki restore uses them for per-mint cooldowns.
CORKI_TRIM_STEPS = (
    ("snapshots", None),
    ("decisions", "result in ('KILL', 'SKIP')"),
    ("decisions", "result not in ('BUY', 'REJECT')"),
    ("tokens", "mint not in (select distinct mint from trades)"),
    ("decisions", None),
)


def file_size(path):
    return os.path.getsize(path)


def suffix(path):
    return os.path.splitext(path)[1].lower()


def is_sqlite(path):
    return suffix(path) in SQLITE_SUFFIXES


def is_truncatable_text(path):
    return suffix(path) in TEXT_SUFFIXES


def quote_ident(name):
    if not IDENT.match(name):
        raise ValueError(f"unsafe sqlite identifier: {name!r}")
    return name


def table_names(conn):
    rows = conn.execute(
        "select name from sqlite_master where type='table' and name not like 'sqlite_%'"
    ).fetchall()
    return [r[0] for r in rows if IDENT.match(r[0])]


def columns(conn, table):
    table = quote_ident(table)
    return [r[1] for r in conn.execute(f"pragma table_info({table})")]


def order_clause(conn, table):
    cols = columns(conn, table)
    if "ts" in cols:
        return "ts asc, rowid asc"
    if "first_seen" in cols:
        return "first_seen asc, rowid asc"
    if "started" in cols:
        return "started asc, rowid asc"
    return "rowid asc"


def vacuum(conn):
    conn.commit()
    conn.execute("vacuum")


def delete_oldest(conn, table, extra_where, limit):
    table = quote_ident(table)
    where = f"where {extra_where}" if extra_where else ""
    order = order_clause(conn, table)
    cur = conn.execute(
        f"delete from {table} where rowid in ("
        f"select rowid from {table} {where} order by {order} limit ?"
        f")",
        (limit,),
    )
    return cur.rowcount if cur.rowcount is not None and cur.rowcount >= 0 else 0


def count_rows(conn, table, extra_where=None):
    table = quote_ident(table)
    where = f"where {extra_where}" if extra_where else ""
    return conn.execute(f"select count(*) from {table} {where}").fetchone()[0]


def trim_steps_for(conn):
    names = set(table_names(conn))
    if {"snapshots", "decisions", "tokens", "trades"} <= names:
        return [(table, where) for table, where in CORKI_TRIM_STEPS if table in names]
    steps = []
    for table in table_names(conn):
        if table in PROTECTED_TABLES or "summary" in table.lower():
            continue
        steps.append((table, None))
    return steps


def cap_sqlite_file(path, target_bytes=TARGET_BYTES, hard_cap_bytes=HARD_CAP_BYTES):
    """Prune and vacuum a SQLite file until it is at or under target_bytes."""
    if not os.path.isfile(path):
        return file_size(path) if os.path.exists(path) else 0
    size = file_size(path)
    if size <= target_bytes:
        return size

    conn = sqlite3.connect(path, timeout=60)
    try:
        conn.execute("pragma wal_checkpoint(truncate)")
        steps = trim_steps_for(conn)
        # Drop a growing slice of the oldest eligible rows, then vacuum so
        # the on-disk size actually falls.
        while file_size(path) > target_bytes:
            progressed = False
            for table, extra_where in steps:
                remaining = count_rows(conn, table, extra_where)
                if remaining <= 0:
                    continue
                batch = max(remaining // 4, 1)
                deleted = delete_oldest(conn, table, extra_where, batch)
                if deleted:
                    progressed = True
                    vacuum(conn)
                    break
            if not progressed:
                vacuum(conn)
                break
        vacuum(conn)
    finally:
        conn.close()

    for leftover in (path + "-wal", path + "-shm"):
        if os.path.exists(leftover):
            os.remove(leftover)
    size = file_size(path)
    if size >= hard_cap_bytes:
        raise RuntimeError(
            f"{path} is {size} bytes after pruning; hard cap is < {hard_cap_bytes}"
        )
    return size


def _read_tail_lines(path, budget):
    """Return complete trailing lines whose total size is <= budget."""
    size = file_size(path)
    if size <= budget:
        with open(path, "rb") as fh:
            data = fh.read()
        return data.splitlines(keepends=True)

    with open(path, "rb") as fh:
        start = max(0, size - budget)
        fh.seek(start)
        chunk = fh.read()
    if start > 0:
        nl = chunk.find(b"\n")
        if nl < 0:
            return []
        chunk = chunk[nl + 1 :]
    lines = chunk.splitlines(keepends=True)
    while lines and sum(len(line) for line in lines) > budget:
        lines.pop(0)
    return lines


def truncate_text_file(path, target_bytes=TARGET_BYTES):
    """Keep the newest complete lines so the file is <= target_bytes."""
    if not os.path.isfile(path):
        return 0
    size = file_size(path)
    if size <= target_bytes:
        return size

    csv = suffix(path) == ".csv"
    header = b""
    if csv:
        with open(path, "rb") as fh:
            header = fh.readline()
        budget = max(target_bytes - len(header), 0)
    else:
        budget = target_bytes

    lines = _read_tail_lines(path, budget)
    if csv and lines and lines[0] == header:
        lines = lines[1:]
    body = b"".join(lines)
    if csv:
        out = header + body
    else:
        out = body
    if len(out) > target_bytes and lines:
        # Drop oldest kept lines until the rewritten file fits.
        while lines and len((header if csv else b"") + b"".join(lines)) > target_bytes:
            lines.pop(0)
        out = (header if csv else b"") + b"".join(lines)

    tmp = path + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(out)
    os.replace(tmp, path)
    return file_size(path)


def iter_files(root):
    if os.path.isfile(root):
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            yield os.path.join(dirpath, name)


def cap_path(path, target_bytes=TARGET_BYTES, hard_cap_bytes=HARD_CAP_BYTES):
    if is_sqlite(path):
        return cap_sqlite_file(path, target_bytes, hard_cap_bytes)
    if is_truncatable_text(path) and file_size(path) > target_bytes:
        return truncate_text_file(path, target_bytes)
    return file_size(path) if os.path.exists(path) else 0


def cap_tree(root, target_bytes=TARGET_BYTES, hard_cap_bytes=HARD_CAP_BYTES):
    changed = []
    for path in iter_files(root):
        before = file_size(path)
        after = cap_path(path, target_bytes, hard_cap_bytes)
        if after != before:
            changed.append((path, before, after))
    return changed


def oversized_files(root, hard_cap_bytes=HARD_CAP_BYTES):
    bad = []
    for path in iter_files(root):
        size = file_size(path)
        if size >= hard_cap_bytes:
            bad.append((path, size))
    return bad


def guard_tree(root, hard_cap_bytes=HARD_CAP_BYTES):
    bad = oversized_files(root, hard_cap_bytes)
    if not bad:
        return 0
    for path, size in bad:
        print(
            f"{path} is {size} bytes; published files must stay under {hard_cap_bytes} bytes",
            file=sys.stderr,
        )
    return 1


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("cap", "guard", "cap-and-guard"))
    parser.add_argument("path")
    parser.add_argument("--target-bytes", type=int, default=TARGET_BYTES)
    parser.add_argument("--hard-cap-bytes", type=int, default=HARD_CAP_BYTES)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.mode in ("cap", "cap-and-guard"):
        for path, before, after in cap_tree(args.path, args.target_bytes, args.hard_cap_bytes):
            print(f"capped {path}: {before} -> {after} bytes")
    if args.mode in ("guard", "cap-and-guard"):
        return guard_tree(args.path, args.hard_cap_bytes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

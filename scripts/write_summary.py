#!/usr/bin/env python3
"""Write data/SUMMARY.md and data/summary.json from the paper state files.

Corki equity is the simulated dollar balance of each book (start cash is in config.json).
Memecoin equity is a separate $100 book per arm, risking 2% per closed trade, matching the backtest.
"""
import argparse, json, os, sqlite3
from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def run_url():
    repo = os.environ.get("GITHUB_REPOSITORY")
    run_id = os.environ.get("GITHUB_RUN_ID")
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    if repo and run_id:
        return f"{server}/{repo}/actions/runs/{run_id}"
    return None

def cell(value):
    return str(value).replace("|", "/").replace("\n", " ")

def usd(value):
    if value is None:
        return "n/a"
    return f"${value:,.2f}"

def pct(value):
    if value is None:
        return "n/a"
    return f"{value:+.2f}%"

def load_json(path):
    if not path or not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def corki_stats(db_path, config_path):
    with open(config_path, encoding="utf-8") as f:
        cfg = json.load(f)
    books_cfg = cfg.get("books", {})
    out = {
        "start_usd": round(sum(float(b.get("start_usd", 0)) for b in books_cfg.values()), 2),
        "equity_usd": None,
        "net_pct": None,
        "closed_trades": 0,
        "wins": 0,
        "losses": 0,
        "open_trades": 0,
        "realized_pnl_usd": 0.0,
        "fees_usd": 0.0,
        "last_run_started": None,
        "last_run_ended": None,
        "books": {},
        "open_positions": [],
        "recent_closes": [],
    }
    con = None
    if db_path and os.path.exists(db_path):
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    for name, meta in books_cfg.items():
        start = float(meta.get("start_usd", 0))
        book = {
            "desc": meta.get("desc", ""),
            "start_usd": start,
            "equity_usd": start,
            "net_pct": 0.0,
            "closed_trades": 0,
            "wins": 0,
            "losses": 0,
            "open_trades": 0,
            "realized_pnl_usd": 0.0,
            "fees_usd": 0.0,
            "equity_ts": None,
        }
        if con is not None:
            try:
                n, pnl, wins, fees = con.execute(
                    "select count(*), coalesce(sum(pnl_usd),0), "
                    "coalesce(sum(case when pnl_usd > 0 then 1 else 0 end),0), coalesce(sum(fees_usd),0) "
                    "from trades where book=? and status='CLOSED'", (name,)).fetchone()
                opens = con.execute(
                    "select count(*) from trades where book=? and status='OPEN'", (name,)).fetchone()[0]
                eq = con.execute(
                    "select equity_usd, ts from equity where book=? order by ts desc limit 1", (name,)).fetchone()
                open_fees = con.execute(
                    "select coalesce(sum(fees_usd),0) from trades where book=? and status='OPEN'", (name,)).fetchone()[0]
            except sqlite3.Error:
                n = pnl = wins = fees = opens = open_fees = 0
                eq = None
            book["closed_trades"] = int(n or 0)
            book["wins"] = int(wins or 0)
            book["losses"] = book["closed_trades"] - book["wins"]
            book["open_trades"] = int(opens or 0)
            book["realized_pnl_usd"] = round(float(pnl or 0), 4)
            book["fees_usd"] = round(float(fees or 0), 4)
            if eq is not None and eq[0] is not None:
                book["equity_usd"] = round(float(eq[0]), 4)
                book["equity_ts"] = eq[1]
            else:
                book["equity_usd"] = round(start + float(pnl or 0) - float(open_fees or 0), 4)
            book["net_pct"] = round((book["equity_usd"] / start - 1) * 100, 4) if start else None
        out["books"][name] = book
        out["closed_trades"] += book["closed_trades"]
        out["wins"] += book["wins"]
        out["losses"] += book["losses"]
        out["open_trades"] += book["open_trades"]
        out["realized_pnl_usd"] += book["realized_pnl_usd"]
        out["fees_usd"] += book["fees_usd"]
    if con is not None:
        try:
            row = con.execute("select started, ended from runs order by id desc limit 1").fetchone()
            if row:
                out["last_run_started"], out["last_run_ended"] = row
            out["open_positions"] = [
                {"book": b, "name": n, "mint": m, "entry_ts": ts, "size_usd": sz}
                for b, n, m, ts, sz in con.execute(
                    "select book, name, mint, entry_ts, size_usd from trades where status='OPEN' order by entry_ts")
            ]
            out["recent_closes"] = [
                {"book": b, "name": n, "exit_ts": ts, "pnl_usd": pnl, "pnl_pct": pp, "exit_reason": why}
                for b, n, ts, pnl, pp, why in con.execute(
                    "select book, name, exit_ts, pnl_usd, pnl_pct, exit_reason from trades "
                    "where status='CLOSED' order by exit_ts desc limit 8")
            ]
        except sqlite3.Error:
            pass
        con.close()
    equity = sum(b["equity_usd"] for b in out["books"].values())
    out["equity_usd"] = round(equity, 4)
    out["realized_pnl_usd"] = round(out["realized_pnl_usd"], 4)
    out["fees_usd"] = round(out["fees_usd"], 4)
    out["net_pct"] = round((equity / out["start_usd"] - 1) * 100, 4) if out["start_usd"] else None
    return out

def read_events(log_path):
    events = []
    if not log_path or not os.path.exists(log_path):
        return events
    with open(log_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except Exception:
                continue
    return events

def arm_stats(exits):
    nets = [float(e["net"]) for e in exits if e.get("net") is not None]
    start = 100.0
    eq = start
    for net in nets:
        eq *= (1 + 0.02 * net)
    wins = sum(1 for n in nets if n > 0)
    return {
        "start_usd": start,
        "notional": "2% of equity per trade, sequential, same fraction as the backtest",
        "trades": len(nets),
        "wins": wins,
        "losses": len(nets) - wins,
        "mean_net_pct": round((sum(nets) / len(nets)) * 100, 4) if nets else None,
        "equity_usd": round(eq, 4),
        "net_pct": round((eq / start - 1) * 100, 4),
        "late_exits": sum(1 for e in exits if e.get("late_exit")),
    }

def memecoin_stats(log_path, seen_path):
    events = read_events(log_path)
    open_ = {}
    exits = []
    last_start = None
    last_end = None
    for e in events:
        ev = e.get("event")
        if ev == "start":
            last_start = e.get("logged_at")
        elif ev == "end":
            last_end = e.get("logged_at")
        elif ev == "entry" and e.get("mint"):
            open_[e["mint"]] = e
        elif ev == "exit" and e.get("mint"):
            open_.pop(e["mint"], None)
            exits.append(e)
    exits_sorted = sorted(exits, key=lambda e: e.get("logged_at") or "")
    arm_b = [e for e in exits_sorted if e.get("armB")]
    seen = load_json(seen_path)
    return {
        "last_run_started": last_start,
        "last_run_ended": last_end,
        "seen": len(seen) if isinstance(seen, list) else None,
        "open_trades": len(open_),
        "arms": {"A": arm_stats(exits_sorted), "B": arm_stats(arm_b)},
        "recent_exits": [
            {"symbol": e.get("symbol"), "logged_at": e.get("logged_at"), "net": e.get("net"),
             "armB": bool(e.get("armB")), "late_exit": bool(e.get("late_exit")), "hold_s": e.get("hold_s")}
            for e in exits_sorted[-8:]
        ],
    }

def markdown(summary):
    c = summary["corki"]
    m = summary["memecoin_graduation"]
    lines = [
        "# Paper trading summary",
        "",
        "Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.",
        "",
        f"Generated {summary['generated_at']} UTC.",
        "",
        "## Corki",
        "",
        "Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.",
        "",
        f"Combined equity {usd(c['equity_usd'])} from {usd(c['start_usd'])} ({pct(c['net_pct'])}). "
        f"Closed {c['closed_trades']} (wins {c['wins']}, losses {c['losses']}), open {c['open_trades']}. "
        f"Realized PnL {usd(c['realized_pnl_usd'])}. Fees {usd(c['fees_usd'])}.",
        "",
        f"Last run started {c['last_run_started'] or 'n/a'}, ended {c['last_run_ended'] or 'n/a'}.",
        "",
    ]
    if c.get("actions_run_url"):
        lines.append(f"Latest Actions run: {c['actions_run_url']}")
        lines.append("")
    lines.append("| Book | Start | Equity | Net | Closed | Wins | Losses | Open |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for name, b in c["books"].items():
        lines.append("| " + " | ".join([
            cell(name), usd(b["start_usd"]), usd(b["equity_usd"]), pct(b["net_pct"]),
            str(b["closed_trades"]), str(b["wins"]), str(b["losses"]), str(b["open_trades"]),
        ]) + " |")
    lines.append("")
    if c["open_positions"]:
        lines.append("Open paper positions:")
        lines.append("")
        for p in c["open_positions"]:
            lines.append(f"- {p['entry_ts']} {p['book']} {p['name']} size {usd(p['size_usd'])}")
        lines.append("")
    if c["recent_closes"]:
        lines.append("Recent closes:")
        lines.append("")
        for t in c["recent_closes"]:
            pnl = t["pnl_usd"]
            lines.append(f"- {t['exit_ts'] or 'n/a'} {t['book']} {t['name']} pnl {usd(pnl)} ({pct(t['pnl_pct'])}) {t['exit_reason'] or ''}")
        lines.append("")
    lines += [
        "## Memecoin graduation",
        "",
        "Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.",
        "",
        f"Last run started {m['last_run_started'] or 'n/a'}, ended {m['last_run_ended'] or 'n/a'}. "
        f"Seen mints {m['seen'] if m['seen'] is not None else 'n/a'}. Open holds {m['open_trades']}.",
        "",
    ]
    if m.get("actions_run_url"):
        lines.append(f"Latest Actions run: {m['actions_run_url']}")
        lines.append("")
    lines.append("| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for name, a in m["arms"].items():
        lines.append("| " + " | ".join([
            name, str(a["trades"]), str(a["wins"]), str(a["losses"]), pct(a["mean_net_pct"]),
            usd(a["equity_usd"]), pct(a["net_pct"]), str(a["late_exits"]),
        ]) + " |")
    lines.append("")
    if m["recent_exits"]:
        lines.append("Recent exits:")
        lines.append("")
        for e in reversed(m["recent_exits"]):
            arm = "B" if e["armB"] else "A"
            late = " late" if e["late_exit"] else ""
            lines.append(f"- {e['logged_at']} {e['symbol']} arm {arm} net {pct((e['net'] or 0) * 100)}{late}")
        lines.append("")
    lines += [
        "Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.",
        "",
    ]
    return "\n".join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corki-db", required=True)
    ap.add_argument("--corki-config", required=True)
    ap.add_argument("--memecoin-log", required=True)
    ap.add_argument("--memecoin-seen", default="")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--bot", choices=["corki", "memecoin", "all"], default="all")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    old = load_json(os.path.join(args.out_dir, "summary.json")) or {}
    corki = corki_stats(args.corki_db, args.corki_config)
    meme = memecoin_stats(args.memecoin_log, args.memecoin_seen)
    fresh = run_url()
    for key, name in (("corki", "corki"), ("memecoin_graduation", "memecoin")):
        previous = (old.get(key) or {}).get("actions_run_url")
        if args.bot == name and fresh:
            url = fresh
        elif args.bot == "all" and fresh:
            url = fresh
        else:
            url = previous
        if key == "corki":
            corki["actions_run_url"] = url
        else:
            meme["actions_run_url"] = url
    summary = {
        "generated_at": utc_now(),
        "paper_only": True,
        "corki": corki,
        "memecoin_graduation": meme,
    }
    json_path = os.path.join(args.out_dir, "summary.json")
    md_path = os.path.join(args.out_dir, "SUMMARY.md")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(markdown(summary))
    print(f"wrote {md_path} and {json_path}")

if __name__ == "__main__":
    main()

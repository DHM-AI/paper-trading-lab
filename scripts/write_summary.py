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

def trend_stats(backtest_path, state_path):
    backtest = load_json(backtest_path)
    state = load_json(state_path) or {}
    live = None
    if state:
        live = {
            "last_decision_date": state.get("last_decision_date"),
            "last_run_at": state.get("last_run_at"),
            "last_close_date": state.get("last_close_date"),
            "equity_usd": state.get("equity_usd"),
            "positions": state.get("positions"),
            "trades": state.get("trades"),
            "fees_usd": state.get("fees_usd"),
            "prices": state.get("prices"),
            "spot_usd": state.get("spot_usd"),
        }
    return {"backtest": backtest, "live": live}


def carry_stats(path):
    return load_json(path)


def predmarket_stats(rules_path, state_path):
    rules = load_json(rules_path) or {}
    state = load_json(state_path) or {}
    markets = rules.get("markets")
    if markets is None and state.get("markets"):
        markets = list(state["markets"].values()) if isinstance(state["markets"], dict) else state["markets"]
    return {
        "generated_at": rules.get("generated_at"),
        "snapshots": rules.get("snapshots") if rules.get("snapshots") is not None else state.get("snapshots"),
        "markets_found": rules.get("markets_found") if rules.get("markets_found") is not None else (len(markets) if markets else 0),
        "markets": markets or [],
        "rules": rules.get("rules") or {},
        "fee_note": rules.get("fee_note"),
        "kalshi_errors": rules.get("kalshi_errors") or state.get("kalshi_errors") or [],
    }


def num(value, digits=4):
    if value is None:
        return "n/a"
    return f"{value:+.{digits}f}"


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
    lines += trend_markdown(summary.get("trend") or {})
    lines += carry_markdown(summary.get("carry") or {})
    lines += predmarket_markdown(summary.get("predmarket") or {})
    lines += [
        "Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`, `data/trend/backtest.json`, `data/trend/state.json`, `data/carry/result.json`, `data/predmarket/snapshots.jsonl`, `data/predmarket/rules.json`.",
        "",
    ]
    return "\n".join(lines)


def trend_markdown(trend):
    bt = trend.get("backtest") or {}
    live = trend.get("live") or {}
    lines = [
        "## Trend",
        "",
        "BTC, ETH, and SOL, each a third of a $100 paper book. Arm A holds a coin when the last completed Coinbase daily close is above its 200-day average, and holds cash otherwise. It decides once a day after 00:05 UTC. Arm B decides on Mondays and holds a coin when the 28-day return is above 0. Fills pay 0.6% per side. Equity is marked at the last completed close. An open coin has not paid the exit fee yet. The buy-and-hold book buys each coin once and does not sell.",
        "",
    ]
    if not bt:
        lines.append("No backtest on this branch yet.")
        lines.append("")
    else:
        lines.append(
            f"Backtest {bt.get('start')} to {bt.get('end')}, prices through {bt.get('priced_through')}."
        )
        lines.append("")
        lines.append("| Arm | CAGR | Max drawdown | Trades | End equity | Fees | B&H CAGR | B&H max drawdown | B&H end equity | B&H trades |")
        lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for name in ("A", "B"):
            arm = (bt.get("arms") or {}).get(name) or {}
            hold = arm.get("buy_and_hold") or {}
            lines.append("| " + " | ".join([
                name,
                pct(arm.get("cagr_pct")),
                pct(arm.get("max_drawdown_pct")),
                str(arm.get("trades") if arm.get("trades") is not None else "n/a"),
                usd(arm.get("end_equity_usd")),
                usd(arm.get("fees_usd")),
                pct(hold.get("cagr_pct")),
                pct(hold.get("max_drawdown_pct")),
                usd(hold.get("end_equity_usd")),
                str(hold.get("trades") if hold.get("trades") is not None else "n/a"),
            ]) + " |")
        lines.append("")
    eq = live.get("equity_usd") or {}
    if live.get("last_decision_date"):
        lines.append(
            f"Live book decided {live.get('last_decision_date')} using the close of {live.get('last_close_date') or 'n/a'}. "
            f"Equity A {usd(eq.get('A'))}, B {usd(eq.get('B'))}, buy-and-hold {usd(eq.get('buy_and_hold'))}. "
            f"Trades A {(live.get('trades') or {}).get('A', 'n/a')}, B {(live.get('trades') or {}).get('B', 'n/a')}."
        )
        lines.append("")
        pos = live.get("positions") or {}
        if pos:
            lines.append(f"Positions A {pos.get('A')}. Positions B {pos.get('B')}.")
            lines.append("")
    else:
        lines.append("No live decision yet.")
        lines.append("")
    if trend.get("actions_run_url"):
        lines.append(f"Latest Actions run: {trend['actions_run_url']}")
        lines.append("")
    return lines


def carry_markdown(carry):
    lines = [
        "## Carry",
        "",
        "Delta-neutral paper carry on BTC, ETH, and SOL. $100 notional per coin, long spot and short the perpetual, when the trailing 7-day realized funding annualized is above 10%. Flat again when it falls below 3%. Positive funding is credited to the short. Each entry and each exit pays 0.1% on the spot leg and 0.1% on the perp leg. The figure below replays every settlement the public history returned.",
        "",
    ]
    if not carry or not carry.get("coins"):
        note = carry.get("error") if isinstance(carry, dict) else None
        lines.append("No carry result on this branch yet." + (f" {note}" if note else ""))
        lines.append("")
    else:
        lines.append(
            f"Source {carry.get('source')}. History {carry.get('first_time')} to {carry.get('last_time')} "
            f"({carry.get('events')} settlements). "
            f"Equity {usd(carry.get('equity_usd'))} from {usd(carry.get('start_usd'))} "
            f"(pnl {usd(carry.get('pnl_usd'))}). Funding {usd(carry.get('funding_usd'))}. "
            f"Fees {usd(carry.get('fees_usd'))}. Trades {carry.get('trades')}."
        )
        lines.append("")
        lines.append("| Coin | Settled ann. | Predicted ann. | 7-day ann. | In position | Equity | Funding | Fees | Trades |")
        lines.append("| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |")
        for name, row in (carry.get("coins") or {}).items():
            latest = row.get("annualized_latest")
            week = row.get("annualized_7d")
            predicted = (row.get("predicted") or {}).get("predicted_annualized")
            lines.append("| " + " | ".join([
                cell(name),
                pct(None if latest is None else round(latest * 100, 4)),
                pct(None if predicted is None else round(predicted * 100, 4)),
                pct(None if week is None else round(week * 100, 4)),
                "yes" if row.get("in_position") else "no",
                usd(row.get("equity_usd")),
                usd(row.get("funding_usd")),
                usd(row.get("fees_usd")),
                str(row.get("trades")),
            ]) + " |")
        lines.append("")
    if carry.get("actions_run_url"):
        lines.append(f"Latest Actions run: {carry['actions_run_url']}")
        lines.append("")
    return lines


def predmarket_markdown(pred):
    lines = [
        "## Prediction markets",
        "",
        "Read-only log of active BTC and ETH up/down markets on Polymarket (15-minute and 1-hour) and on Kalshi when the public API answers. Each minute records the best bid, ask, and mid, the time left, and the Coinbase spot. Two paper rules are scored after resolution on Polymarket, filled at the ask. The taker fee is shares times the market's feeSchedule rate times price times (1 minus price). Kalshi rows are logged and not scored.",
        "",
    ]
    if not pred or (not pred.get("snapshots") and not pred.get("markets")):
        lines.append("No prediction-market log on this branch yet.")
        lines.append("")
    else:
        lines.append(
            f"Snapshots {pred.get('snapshots') if pred.get('snapshots') is not None else 0}. "
            f"Markets found {pred.get('markets_found') if pred.get('markets_found') is not None else len(pred.get('markets') or [])}."
        )
        lines.append("")
        shown = list(pred.get("markets") or [])[:12]
        if shown:
            lines.append("Markets:")
            lines.append("")
            for mkt in shown:
                lines.append(
                    f"- {mkt.get('venue')} {mkt.get('asset')} {mkt.get('window')} {mkt.get('question') or mkt.get('market_id')}"
                )
            extra = len(pred.get("markets") or []) - len(shown)
            if extra > 0:
                lines.append(f"- and {extra} more")
            lines.append("")
        lines.append("| Rule | Sample | Unresolved | Hit rate | Avg PnL per $1 |")
        lines.append("| --- | ---: | ---: | ---: | ---: |")
        labels = {
            "favorite_2m": "Favorite, under 2 min, price above 0.85",
            "spot_momentum": "5-min spot momentum, price below 0.60",
        }
        for key, label in labels.items():
            row = (pred.get("rules") or {}).get(key) or {}
            lines.append("| " + " | ".join([
                label,
                str(row.get("sample_size") if row.get("sample_size") is not None else "n/a"),
                str(row.get("unresolved") if row.get("unresolved") is not None else "n/a"),
                pct(row.get("hit_rate_pct")),
                num(row.get("avg_pnl_per_usd"), 6),
            ]) + " |")
        lines.append("")
        if pred.get("fee_note"):
            lines.append(pred["fee_note"])
            lines.append("")
        if pred.get("kalshi_errors"):
            lines.append("Kalshi errors: " + "; ".join(str(e) for e in pred["kalshi_errors"][:3]))
            lines.append("")
    if pred.get("actions_run_url"):
        lines.append(f"Latest Actions run: {pred['actions_run_url']}")
        lines.append("")
    return lines

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corki-db", required=True)
    ap.add_argument("--corki-config", required=True)
    ap.add_argument("--memecoin-log", required=True)
    ap.add_argument("--memecoin-seen", default="")
    ap.add_argument("--trend-backtest", default="")
    ap.add_argument("--trend-state", default="")
    ap.add_argument("--carry-result", default="")
    ap.add_argument("--pred-rules", default="")
    ap.add_argument("--pred-state", default="")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--bot", choices=["corki", "memecoin", "trend", "carry", "predmarket", "all"], default="all")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    old = load_json(os.path.join(args.out_dir, "summary.json")) or {}
    corki = corki_stats(args.corki_db, args.corki_config)
    meme = memecoin_stats(args.memecoin_log, args.memecoin_seen)
    trend = trend_stats(args.trend_backtest, args.trend_state)
    carry = carry_stats(args.carry_result) or {}
    pred = predmarket_stats(args.pred_rules, args.pred_state)
    sections = {
        "corki": corki,
        "memecoin_graduation": meme,
        "trend": trend,
        "carry": carry,
        "predmarket": pred,
    }
    fresh = run_url()
    names = {
        "corki": "corki",
        "memecoin_graduation": "memecoin",
        "trend": "trend",
        "carry": "carry",
        "predmarket": "predmarket",
    }
    for key, name in names.items():
        previous = (old.get(key) or {}).get("actions_run_url")
        if fresh and (args.bot == name or args.bot == "all"):
            url = fresh
        else:
            url = previous
        sections[key]["actions_run_url"] = url
    summary = {
        "generated_at": utc_now(),
        "paper_only": True,
        **sections,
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

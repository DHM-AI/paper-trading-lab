#!/usr/bin/env python3
"""Summarize a paper run: scanned, kills per rule, gate rejects, trades, W/L, PnL, fees, drawdown."""
import sqlite3, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
db = sqlite3.connect(os.path.join(HERE, "data/paper.db"))
run = int(sys.argv[1]) if len(sys.argv) > 1 else db.execute("select max(id) from runs").fetchone()[0]
st, en, cfgs = db.execute("select started, coalesce(ended,'(running)'), config from runs where id=?", (run,)).fetchone()
cfg = json.loads(cfgs)
w = "ts>=?" ; a = (st,)
if en != "(running)": w += " and ts<=?"; a = (st, en)
print(f"RUN {run}  {st} -> {en} (UTC)")
print("tokens scanned (unique SOL pairs):", db.execute("select count(*) from tokens where first_seen>=?" + (" and first_seen<=?" if en != "(running)" else ""), a).fetchone()[0])
for book, b in cfg["books"].items():
    print(f"\n== BOOK {book}: {b['desc']}")
    rows = db.execute(f"select stage, gate, result, count(distinct mint) from decisions where book=? and {w} group by 1,2,3 order by 1,2", (book,) + a).fetchall()
    for r in rows: print("  ", r)
    ev = db.execute(f"select count(distinct mint) from decisions where book=? and {w}", (book,) + a).fetchone()[0]
    sig = db.execute(f"select count(distinct mint) from decisions where book=? and stage in ('gates','executor') and {w}", (book,) + a).fetchone()[0]
    passed = db.execute(f"select count(*) from decisions where book=? and result='BUY' and {w}", (book,) + a).fetchone()[0]
    tr = db.execute("select name, entry_ts, size_usd, fees_usd, pnl_usd, pnl_pct, peak_pct, exit_reason, status from trades where book=? and entry_ts>=? order by id", (book, st)).fetchall()
    closed = [t for t in tr if t[8] == "CLOSED"]; wins = [t for t in closed if t[4] > 0]
    pnl = sum(t[4] for t in closed); fees = sum(t[3] for t in tr)
    eq = db.execute(f"select equity_usd from equity where book=? and {w} order by ts", (book,) + a).fetchall()
    peak, mdd = b["start_usd"], 0.0
    for (e,) in eq: peak = max(peak, e); mdd = max(mdd, (peak - e) / peak * 100)
    print(f"  evaluated: {ev} | reached gates (signals): {sig} | passed all 7 gates (orders): {passed}")
    print(f"  trades closed: {len(closed)}  wins {len(wins)}  losses {len(closed)-len(wins)}  win rate {100*len(wins)/len(closed):.1f}%" if closed else "  trades closed: 0")
    print(f"  start USD {b['start_usd']:.2f} -> end USD {b['start_usd']+pnl:.2f}  pnl USD {pnl:.2f}  network fees USD {fees:.3f}  max drawdown {mdd:.1f}%")
    for t in tr: print("   trade:", t)

#!/usr/bin/env python3
"""Backtest / reject audit on real price history (GeckoTerminal 1-minute OHLCV).
For every token that produced a signal in a run (score passed -> reached the 7 gates), replay the dec12 exit rules
(-14% stop, trail 15% after +20%, 20-minute time stop) from the signal minute, using candle lows/highs.
Compares Bot A (no gates: buy every signal) against Bot B (only the ones that passed all 7 gates), like the article's
50-launch test, and lists 'rejected then ran' / 'rejected then died' for the weekly reject audit."""
import sqlite3, json, os, sys, time, requests
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
db = sqlite3.connect(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "data/paper.db"))
SL, ARM, TRAIL, TMAX, SLIP, FEE = -14, 20, 15, 20, 1.5, 0.035
rows = db.execute("""select d.mint, d.name, min(d.ts), group_concat(distinct d.gate), t.pool from decisions d join tokens t on t.mint=d.mint
  where d.stage in ('gates','executor') group by d.mint""").fetchall()
res = []
for mint, name, ts, gates, pool in rows:
    t0 = int(datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
    time.sleep(2.2)
    r = requests.get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/minute", params={"aggregate": 1, "limit": 200, "currency": "usd"}, timeout=15)
    if r.status_code != 200: res.append((name, gates, None, "no ohlcv")); continue
    c = sorted(r.json()["data"]["attributes"]["ohlcv_list"])  # [ts,o,h,l,c,v]
    c = [x for x in c if x[0] >= t0 - 60]
    if not c: res.append((name, gates, None, "no candles after signal")); continue
    entry = c[0][4] * (1 + SLIP / 100); peak = 0; out = None; why = "open at data end"
    for x in c[1:]:
        if x[0] - c[0][0] > TMAX * 60: out = x[1]; why = "time stop"; break
        lo = (x[3] / entry - 1) * 100; hi = (x[2] / entry - 1) * 100
        if lo <= SL: out = entry * (1 + SL / 100); why = "stop"; break
        peak = max(peak, hi)
        if peak >= ARM and (x[4] / entry - 1) * 100 <= peak - TRAIL: out = x[4]; why = "trail"; break
    if out is None: out = c[-1][4]
    pct = (out * (1 - SLIP / 100) / entry - 1) * 100
    max_up = (max(x[2] for x in c) / c[0][4] - 1) * 100; min_dn = (min(x[3] for x in c) / c[0][4] - 1) * 100
    res.append((name, gates, round(pct, 1), why, round(max_up, 0), round(min_dn, 0)))
A = [r for r in res if r[2] is not None]; B = [r for r in A if "all_gates" in (r[1] or "")]
def summ(lbl, L, size=30):
    if not L: print(lbl, "no trades"); return
    w = sum(1 for r in L if r[2] > 0); pnl = sum(size * r[2] / 100 - 2 * FEE for r in L)
    print(f"{lbl}: trades {len(L)} wins {w} losses {len(L)-w} win rate {100*w/len(L):.0f}% avg {sum(r[2] for r in L)/len(L):.1f}%/trade  flat-USD30 pnl USD {pnl:.2f}")
summ("Bot A (no gates, every signal)", A); summ("Bot B (passed 7 gates)", B)
print("\nreject audit (name, gates hit, replay %, exit, max up % after signal, max down %):")
for r in res: print("  ", r)

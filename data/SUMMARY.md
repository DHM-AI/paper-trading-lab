# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T23:14:28Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $42.11 from $80.00 (-47.36%). Closed 85 (wins 5, losses 80), open 1. Realized PnL $-37.79. Fees $3.95.

Last run started 2026-12-14T21:58:10Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49403053154

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $2.55 | -93.62% | 80 | 4 | 76 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T22:51:56Z dec12 homo / SOL size $1.00

Recent closes:

- 2026-12-14T22:51:05Z dec12 homo / SOL pnl $-0.15 (-13.96%) time stop 20m
- 2026-12-14T22:29:28Z dec12 homo / SOL pnl $-0.11 (-10.17%) time stop 20m
- 2026-12-14T22:07:53Z dec12 SI / SOL pnl $-0.33 (-27.28%) stop -14% hit (-25.4%)
- 2026-12-14T22:03:07Z dec12 LOOP / SOL pnl $-0.13 (-9.90%) time stop 20m
- 2026-12-14T21:42:38Z dec12 Idéfix / SOL pnl $-0.12 (-9.11%) time stop 20m
- 2026-12-14T21:21:05Z dec12 ORDILINK / SOL pnl $-0.12 (-8.99%) time stop 20m
- 2026-12-14T20:59:49Z dec12 #FUCKAI / SOL pnl $-0.13 (-9.07%) time stop 20m
- 2026-12-14T20:38:13Z dec12 SHOR / SOL pnl $-0.13 (-8.90%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T21:43:18, ended 2026-12-14T21:42:55. Seen mints 1336. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49400197703

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 84 | 36 | 48 | +2.58% | $103.55 | +3.55% | 0 |
| B | 8 | 6 | 2 | +30.65% | $104.96 | +4.96% | 0 |

Recent exits:

- 2026-12-14T22:41:15 Hamsey arm A net -47.98%
- 2026-12-14T22:36:25 HamX arm A net -31.78%
- 2026-12-14T22:21:17 HamX arm A net +25.27%
- 2026-12-14T22:09:11 HAMX arm A net +125.42%
- 2026-12-14T21:59:34 Rise arm A net -33.84%
- 2026-12-14T21:57:31 CLAVICULAR arm A net -50.00%
- 2026-12-14T21:33:12 PQC arm A net -38.57%
- 2026-12-14T21:24:45 entropy arm A net +9.64%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

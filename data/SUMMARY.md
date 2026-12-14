# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T21:57:49Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $42.81 from $80.00 (-46.49%). Closed 81 (wins 5, losses 76), open 1. Realized PnL $-37.07. Fees $3.77.

Last run started 2026-12-14T16:07:31Z, ended 2026-12-14T21:57:34Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49330558755

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $3.25 | -91.87% | 76 | 4 | 72 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T21:43:07Z dec12 LOOP / SOL size $1.26

Recent closes:

- 2026-12-14T21:42:38Z dec12 Idéfix / SOL pnl $-0.12 (-9.11%) time stop 20m
- 2026-12-14T21:21:05Z dec12 ORDILINK / SOL pnl $-0.12 (-8.99%) time stop 20m
- 2026-12-14T20:59:49Z dec12 #FUCKAI / SOL pnl $-0.13 (-9.07%) time stop 20m
- 2026-12-14T20:38:13Z dec12 SHOR / SOL pnl $-0.13 (-8.90%) time stop 20m
- 2026-12-14T20:16:41Z dec12 Coca-Cola / SOL pnl $-0.13 (-8.98%) time stop 20m
- 2026-12-14T19:55:09Z dec12 Akmal / SOL pnl $-0.13 (-8.65%) time stop 20m
- 2026-12-14T19:33:43Z dec12 DORAL G20 / SOL pnl $-0.13 (-8.33%) time stop 20m
- 2026-12-14T19:12:10Z dec12 NOF / SOL pnl $-0.14 (-8.47%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T21:43:18, ended 2026-12-14T21:42:55. Seen mints 1303. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49400197703

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 78 | 34 | 44 | +2.95% | $103.86 | +3.86% | 0 |
| B | 8 | 6 | 2 | +30.65% | $104.96 | +4.96% | 0 |

Recent exits:

- 2026-12-14T21:33:12 PQC arm A net -38.57%
- 2026-12-14T21:24:45 entropy arm A net +9.64%
- 2026-12-14T21:11:01 Phantom arm A net -64.44%
- 2026-12-14T20:51:30 DCAT arm A net +4.34%
- 2026-12-14T20:36:26 ANN arm A net -92.99%
- 2026-12-14T20:30:45 DRKT arm A net +66.84%
- 2026-12-14T20:19:59 Tama arm A net +141.65%
- 2026-12-14T19:56:09 Cooperinu arm A net +125.66%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

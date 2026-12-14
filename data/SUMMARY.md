# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T20:50:19Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $43.17 from $80.00 (-46.03%). Closed 78 (wins 5, losses 73), open 1. Realized PnL $-36.70. Fees $3.63.

Last run started 2026-12-14T16:07:31Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49330558755

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $3.61 | -90.96% | 73 | 4 | 69 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T20:38:51Z dec12 #FUCKAI / SOL size $1.40

Recent closes:

- 2026-12-14T20:38:13Z dec12 SHOR / SOL pnl $-0.13 (-8.90%) time stop 20m
- 2026-12-14T20:16:41Z dec12 Coca-Cola / SOL pnl $-0.13 (-8.98%) time stop 20m
- 2026-12-14T19:55:09Z dec12 Akmal / SOL pnl $-0.13 (-8.65%) time stop 20m
- 2026-12-14T19:33:43Z dec12 DORAL G20 / SOL pnl $-0.13 (-8.33%) time stop 20m
- 2026-12-14T19:12:10Z dec12 NOF / SOL pnl $-0.14 (-8.47%) time stop 20m
- 2026-12-14T18:50:35Z dec12 NUMEROLOGY / SOL pnl $-0.14 (-8.26%) time stop 20m
- 2026-12-14T18:28:53Z dec12 ORDILINK / SOL pnl $-0.14 (-7.93%) time stop 20m
- 2026-12-14T18:08:34Z dec12 TIDE / SOL pnl $-0.34 (-18.17%) stop -14% hit (-17.0%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T15:57:38, ended 2026-12-14T15:57:10. Seen mints 1274. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49328392817

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 72 | 31 | 41 | +4.79% | $106.32 | +6.32% | 0 |
| B | 8 | 6 | 2 | +30.65% | $104.96 | +4.96% | 0 |

Recent exits:

- 2026-12-14T20:19:59 Tama arm A net +141.65%
- 2026-12-14T19:56:09 Cooperinu arm A net +125.66%
- 2026-12-14T19:45:06 crack arm A net -97.79%
- 2026-12-14T19:41:05 ALON arm B net -16.01%
- 2026-12-14T19:27:54 HUMAN arm A net -50.03%
- 2026-12-14T19:24:34 PQC arm A net +81.63%
- 2026-12-14T19:19:32 Skydive arm B net +120.17%
- 2026-12-14T19:06:29 Skydive arm A net +146.44%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-13T17:00:36Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $66.67 from $80.00 (-16.67%). Closed 6 (wins 0, losses 6), open 0. Realized PnL $-13.34. Fees $0.28.

Last run started 2026-12-13T14:59:06Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764711

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $26.66 | -33.34% | 6 | 0 | 6 | 0 |
| nov5 | $40.00 | $40.00 | +0.00% | 0 | 0 | 0 | 0 |

Recent closes:

- 2026-12-13T16:32:56Z dec12 JEMO / SOL pnl $-1.83 (-17.13%) stop -14% hit (-16.9%)
- 2026-12-13T16:30:31Z dec12 MI / SOL pnl $-0.78 (-7.10%) time stop 20m
- 2026-12-13T16:08:56Z dec12 MM / SOL pnl $-0.83 (-7.38%) time stop 20m
- 2026-12-13T15:47:17Z dec12 FARMIINK / SOL pnl $-0.84 (-7.28%) time stop 20m
- 2026-12-13T15:25:41Z dec12 CANDLE / SOL pnl $-1.44 (-11.83%) time stop 20m
- 2026-12-13T15:04:02Z dec12 FARMINK / SOL pnl $-7.61 (-50.73%) stop -14% hit (-50.6%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-13T14:59:04, ended n/a. Seen mints 546. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764706

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 7 | 3 | 4 | -4.90% | $99.29 | -0.71% | 0 |
| B | 0 | 0 | 0 | n/a | $100.00 | +0.00% | 0 |

Recent exits:

- 2026-12-13T16:50:18 ORDILINK arm A net -8.46%
- 2026-12-13T16:42:49 HUMANS arm A net -1.10%
- 2026-12-13T16:40:06 HUMANS arm A net -35.34%
- 2026-12-13T16:39:26 Humans arm A net -94.87%
- 2026-12-13T16:16:13 MiaoMiao arm A net +15.58%
- 2026-12-13T16:01:38 NoV arm A net +33.01%
- 2026-12-13T15:45:08 JEMO arm A net +56.86%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

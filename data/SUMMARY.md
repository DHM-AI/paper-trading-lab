# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-15T21:22:30Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $39.82 from $80.00 (-50.23%). Closed 101 (wins 5, losses 96), open 0. Realized PnL $-40.18. Fees $4.67.

Last run started 2026-12-15T15:31:47Z, ended 2026-12-15T21:22:22Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49576991325

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $38.52 | -3.70% | 8 | 1 | 7 | 0 |

Recent closes:

- 2026-12-15T15:41:32Z nov5 LAST / SOL pnl $-0.13 (-8.52%) stop -6% hit (-7.1%)
- 2026-12-15T07:36:44Z nov5 illusion / SOL pnl $-0.78 (-24.81%) stop -6% hit (-24.1%)
- 2026-12-15T04:53:35Z nov5 2HEARTS / SOL pnl $-0.12 (-7.74%) stop -6% hit (-6.3%)
- 2026-12-15T02:55:43Z dec12 X / SOL pnl $-0.10 (-18.76%) stop -14% hit (-14.5%)
- 2026-12-15T02:38:54Z dec12 dimension9 / SOL pnl $-0.07 (-12.21%) time stop 20m
- 2026-12-15T02:17:30Z dec12 Riley / SOL pnl $-0.11 (-18.71%) stop -14% hit (-14.9%)
- 2026-12-15T02:15:05Z dec12 Coal / SOL pnl $-0.08 (-12.62%) time stop 20m
- 2026-12-15T01:53:26Z dec12 yuBot / SOL pnl $-0.09 (-13.59%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-15T20:45:34, ended 2026-12-15T20:44:58. Seen mints 1618. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49643217572

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 153 | 68 | 85 | +7.03% | $121.65 | +21.65% | 0 |
| B | 19 | 11 | 8 | +40.49% | $115.70 | +15.70% | 0 |

Recent exits:

- 2026-12-15T21:12:09 ODALL arm B net +618.97%
- 2026-12-15T21:09:02 MIND arm B net -14.35%
- 2026-12-15T21:04:10 ODALL arm B net -97.95%
- 2026-12-15T21:03:49 JokeBear arm A net -17.27%
- 2026-12-15T20:27:40 EVE42 arm B net -40.30%
- 2026-12-15T19:47:55 twompt arm A net -15.33%
- 2026-12-15T19:44:08 EPOCH arm A net -15.38%
- 2026-12-15T19:38:59 ERB arm A net -11.79%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

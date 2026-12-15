# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-15T23:17:34Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $39.99 from $80.00 (-50.01%). Closed 102 (wins 6, losses 96), open 1. Realized PnL $-39.95. Fees $4.72.

Last run started 2026-12-15T21:22:52Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49650639053

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $38.69 | -3.27% | 9 | 2 | 7 | 1 |

Open paper positions:

- 2026-12-15T22:54:18Z nov5 Anthropig / SOL size $1.55

Recent closes:

- 2026-12-15T21:51:50Z nov5 DMR / SOL pnl $0.23 (+7.40%) trailing stop (peak 16.0%, now 8.1%)
- 2026-12-15T15:41:32Z nov5 LAST / SOL pnl $-0.13 (-8.52%) stop -6% hit (-7.1%)
- 2026-12-15T07:36:44Z nov5 illusion / SOL pnl $-0.78 (-24.81%) stop -6% hit (-24.1%)
- 2026-12-15T04:53:35Z nov5 2HEARTS / SOL pnl $-0.12 (-7.74%) stop -6% hit (-6.3%)
- 2026-12-15T02:55:43Z dec12 X / SOL pnl $-0.10 (-18.76%) stop -14% hit (-14.5%)
- 2026-12-15T02:38:54Z dec12 dimension9 / SOL pnl $-0.07 (-12.21%) time stop 20m
- 2026-12-15T02:17:30Z dec12 Riley / SOL pnl $-0.11 (-18.71%) stop -14% hit (-14.9%)
- 2026-12-15T02:15:05Z dec12 Coal / SOL pnl $-0.08 (-12.62%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-15T20:45:34, ended 2026-12-15T20:44:58. Seen mints 1654. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49643217572

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 169 | 74 | 95 | +5.52% | $118.09 | +18.09% | 0 |
| B | 20 | 11 | 9 | +36.41% | $114.74 | +14.74% | 0 |

Recent exits:

- 2026-12-15T23:16:44 Bella arm B net -41.20%
- 2026-12-15T23:05:36 BAGWORK arm A net -32.15%
- 2026-12-15T22:44:08 Flipside arm A net +11.49%
- 2026-12-15T22:33:00 Meeko arm A net -44.34%
- 2026-12-15T22:32:18 Meeko arm A net -11.76%
- 2026-12-15T22:31:57 Pigger arm A net -6.30%
- 2026-12-15T22:28:49 launchoor arm A net -75.27%
- 2026-12-15T22:21:09 fork arm A net +64.50%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

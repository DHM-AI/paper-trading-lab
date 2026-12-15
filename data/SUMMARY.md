# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-15T19:10:23Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $39.82 from $80.00 (-50.23%). Closed 101 (wins 5, losses 96), open 0. Realized PnL $-40.18. Fees $4.67.

Last run started 2026-12-15T15:31:47Z, ended n/a.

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

Last run started 2026-12-15T14:59:56, ended 2026-12-15T14:59:28. Seen mints 1581. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49569912978

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 144 | 67 | 77 | +4.99% | $114.10 | +14.10% | 0 |
| B | 15 | 10 | 5 | +20.20% | $106.17 | +6.17% | 0 |

Recent exits:

- 2026-12-15T19:02:30 ZAZU arm A net +69.12%
- 2026-12-15T19:01:28 Clanker arm A net -23.65%
- 2026-12-15T18:31:25 kEEPit arm A net +24.31%
- 2026-12-15T18:19:03 Keep arm A net -54.72%
- 2026-12-15T18:10:26 WEENIEX arm A net -12.00%
- 2026-12-15T17:58:57 EVE arm A net -13.09%
- 2026-12-15T17:15:06 SMALLFRY arm A net +52.63%
- 2026-12-15T17:08:15 Solence arm A net -48.70%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

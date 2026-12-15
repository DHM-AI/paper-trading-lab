# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-15T09:39:34Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $39.95 from $80.00 (-50.06%). Closed 100 (wins 5, losses 95), open 0. Realized PnL $-40.05. Fees $4.63.

Last run started 2026-12-15T03:49:13Z, ended 2026-12-15T09:39:15Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49458008050

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $38.65 | -3.37% | 7 | 1 | 6 | 0 |

Recent closes:

- 2026-12-15T07:36:44Z nov5 illusion / SOL pnl $-0.78 (-24.81%) stop -6% hit (-24.1%)
- 2026-12-15T04:53:35Z nov5 2HEARTS / SOL pnl $-0.12 (-7.74%) stop -6% hit (-6.3%)
- 2026-12-15T02:55:43Z dec12 X / SOL pnl $-0.10 (-18.76%) stop -14% hit (-14.5%)
- 2026-12-15T02:38:54Z dec12 dimension9 / SOL pnl $-0.07 (-12.21%) time stop 20m
- 2026-12-15T02:17:30Z dec12 Riley / SOL pnl $-0.11 (-18.71%) stop -14% hit (-14.9%)
- 2026-12-15T02:15:05Z dec12 Coal / SOL pnl $-0.08 (-12.62%) time stop 20m
- 2026-12-15T01:53:26Z dec12 yuBot / SOL pnl $-0.09 (-13.59%) time stop 20m
- 2026-12-15T01:31:56Z dec12 NVIDIA / SOL pnl $-0.08 (-12.33%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-15T09:14:24, ended 2026-12-15T09:13:49. Seen mints 1487. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49505450576

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 118 | 54 | 64 | +5.90% | $113.69 | +13.69% | 0 |
| B | 12 | 8 | 4 | +24.57% | $105.99 | +5.99% | 0 |

Recent exits:

- 2026-12-15T09:12:48 SNOWHEEL arm A net -45.69%
- 2026-12-15T08:37:15 スイ arm A net -93.44%
- 2026-12-15T08:05:29 RUNEBALL arm A net -26.88%
- 2026-12-15T07:34:44 KMS arm B net -15.91%
- 2026-12-15T07:22:03 DISNEY arm A net +9.15%
- 2026-12-15T07:00:14 SHELDON arm B net -19.16%
- 2026-12-15T06:56:30 DISNEY arm A net -16.41%
- 2026-12-15T06:29:58 claude arm A net +16.98%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

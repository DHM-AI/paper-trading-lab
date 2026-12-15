# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-15T03:48:50Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $40.86 from $80.00 (-48.93%). Closed 98 (wins 5, losses 93), open 0. Realized PnL $-39.14. Fees $4.54.

Last run started 2026-12-14T21:58:10Z, ended 2026-12-15T03:48:26Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49403053154

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Recent closes:

- 2026-12-15T02:55:43Z dec12 X / SOL pnl $-0.10 (-18.76%) stop -14% hit (-14.5%)
- 2026-12-15T02:38:54Z dec12 dimension9 / SOL pnl $-0.07 (-12.21%) time stop 20m
- 2026-12-15T02:17:30Z dec12 Riley / SOL pnl $-0.11 (-18.71%) stop -14% hit (-14.9%)
- 2026-12-15T02:15:05Z dec12 Coal / SOL pnl $-0.08 (-12.62%) time stop 20m
- 2026-12-15T01:53:26Z dec12 yuBot / SOL pnl $-0.09 (-13.59%) time stop 20m
- 2026-12-15T01:31:56Z dec12 NVIDIA / SOL pnl $-0.08 (-12.33%) time stop 20m
- 2026-12-15T01:10:20Z dec12 Pulse / SOL pnl $-0.27 (-34.84%) stop -14% hit (-32.0%)
- 2026-12-15T00:59:33Z dec12 WUKONG / SOL pnl $-0.09 (-10.89%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-15T03:28:42, ended 2026-12-15T03:28:21. Seen mints 1411. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49455259488

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 102 | 47 | 55 | +7.73% | $115.87 | +15.87% | 0 |
| B | 10 | 8 | 2 | +32.99% | $106.74 | +6.74% | 0 |

Recent exits:

- 2026-12-15T03:06:34 Vibecoin arm A net -63.63%
- 2026-12-15T02:44:04 meehm arm A net +102.60%
- 2026-12-15T02:34:06 CSC arm B net +8.98%
- 2026-12-15T02:28:36 LUCI arm A net +28.78%
- 2026-12-15T01:56:49 X arm A net -43.44%
- 2026-12-15T01:50:59 Luci arm A net -77.74%
- 2026-12-15T01:50:18 X arm A net +178.83%
- 2026-12-15T01:39:28 Riley arm A net +30.65%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

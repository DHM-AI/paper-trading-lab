# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-15T02:07:53Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $41.13 from $80.00 (-48.59%). Closed 94 (wins 5, losses 89), open 1. Realized PnL $-38.79. Fees $4.36.

Last run started 2026-12-14T21:58:10Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49403053154

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.57 | -96.07% | 89 | 4 | 85 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-15T01:54:02Z dec12 Coal / SOL size $0.62

Recent closes:

- 2026-12-15T01:53:26Z dec12 yuBot / SOL pnl $-0.09 (-13.59%) time stop 20m
- 2026-12-15T01:31:56Z dec12 NVIDIA / SOL pnl $-0.08 (-12.33%) time stop 20m
- 2026-12-15T01:10:20Z dec12 Pulse / SOL pnl $-0.27 (-34.84%) stop -14% hit (-32.0%)
- 2026-12-15T00:59:33Z dec12 WUKONG / SOL pnl $-0.09 (-10.89%) time stop 20m
- 2026-12-15T00:38:58Z dec12 coin / SOL pnl $-0.09 (-10.84%) time stop 20m
- 2026-12-15T00:17:17Z dec12 Leu / SOL pnl $-0.09 (-10.47%) time stop 20m
- 2026-12-14T23:55:42Z dec12 0 / SOL pnl $-0.09 (-9.73%) time stop 20m
- 2026-12-14T23:34:16Z dec12 fomo / SOL pnl $-0.09 (-9.73%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T21:43:18, ended 2026-12-14T21:42:55. Seen mints 1380. Open holds 2.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49400197703

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 95 | 43 | 52 | +6.89% | $112.92 | +12.92% | 0 |
| B | 9 | 7 | 2 | +35.66% | $106.55 | +6.55% | 0 |

Recent exits:

- 2026-12-15T01:39:28 Riley arm A net +30.65%
- 2026-12-15T01:18:29 SwingVerse arm A net +35.68%
- 2026-12-15T01:02:36 BERD arm A net +100.52%
- 2026-12-15T00:36:37 Crypto arm A net +54.21%
- 2026-12-15T00:32:09 op arm A net -0.40%
- 2026-12-15T00:03:25 Mmx arm A net +77.32%
- 2026-12-14T23:54:29 AVENGERSCOIN arm A net -39.86%
- 2026-12-14T23:41:00 AI arm A net -1.45%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

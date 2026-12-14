# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T06:26:57Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $50.98 from $80.00 (-36.28%). Closed 31 (wins 2, losses 29), open 1. Realized PnL $-28.73. Fees $1.45.

Last run started 2026-12-14T04:26:22Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49212279216

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $11.05 | -72.37% | 27 | 1 | 26 | 1 |
| nov5 | $40.00 | $39.93 | -0.19% | 4 | 1 | 3 | 0 |

Open paper positions:

- 2026-12-14T05:55:31Z dec12 WICK / SOL size $4.25

Recent closes:

- 2026-12-14T05:55:04Z dec12 Todge / SOL pnl $-0.30 (-6.93%) time stop 20m
- 2026-12-14T05:33:29Z dec12 Claude AI / SOL pnl $-0.41 (-9.13%) time stop 20m
- 2026-12-14T05:14:22Z nov5 Snowloop / SOL pnl $0.39 (+24.61%) trailing stop (peak 34.1%, now 26.1%)
- 2026-12-14T05:11:51Z dec12 GLOOSH / SOL pnl $0.76 (+9.01%) trailing stop (peak 26.2%, now 9.3%)
- 2026-12-14T05:04:41Z dec12 Claude AI / SOL pnl $-0.20 (-4.72%) time stop 20m
- 2026-12-14T04:43:03Z dec12 E/DEC / SOL pnl $-1.09 (-23.19%) stop -14% hit (-22.7%)
- 2026-12-14T04:38:16Z nov5 SI-01 / SOL pnl $-0.15 (-9.73%) stop -6% hit (-8.2%)
- 2026-12-14T04:38:14Z nov5 WEIGHTS / SOL pnl $-0.19 (-11.98%) stop -6% hit (-10.5%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T04:26:18, ended 2026-12-13T20:44:04. Seen mints 946. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49212279101

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 23 | 10 | 13 | -1.43% | $99.23 | -0.77% | 0 |
| B | 2 | 2 | 0 | +47.55% | $101.91 | +1.91% | 0 |

Recent exits:

- 2026-12-14T06:24:46 kitchen arm A net -33.95%
- 2026-12-14T05:35:52 AMC arm B net +20.04%
- 2026-12-13T20:21:41 Network arm A net -30.98%
- 2026-12-13T20:14:35 BALLS arm A net -23.21%
- 2026-12-13T20:09:49 cutecat arm A net -76.44%
- 2026-12-13T20:03:02 ROBLOXPAD arm A net +63.07%
- 2026-12-13T19:51:50 Charizard arm A net +40.26%
- 2026-12-13T18:57:44 SWARM arm B net +75.06%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

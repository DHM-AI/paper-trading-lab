# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T05:26:37Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $51.01 from $80.00 (-36.23%). Closed 26 (wins 0, losses 26), open 2. Realized PnL $-28.97. Fees $1.21.

Last run started 2026-12-14T04:26:22Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49212279216

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $11.29 | -71.78% | 23 | 0 | 23 | 1 |
| nov5 | $40.00 | $39.72 | -0.69% | 3 | 0 | 3 | 1 |

Open paper positions:

- 2026-12-14T04:43:38Z dec12 Claude AI / SOL size $4.31
- 2026-12-14T04:50:24Z nov5 Snowloop / SOL size $1.58

Recent closes:

- 2026-12-14T04:43:03Z dec12 E/DEC / SOL pnl $-1.09 (-23.19%) stop -14% hit (-22.7%)
- 2026-12-14T04:38:16Z nov5 SI-01 / SOL pnl $-0.15 (-9.73%) stop -6% hit (-8.2%)
- 2026-12-14T04:38:14Z nov5 WEIGHTS / SOL pnl $-0.19 (-11.98%) stop -6% hit (-10.5%)
- 2026-12-14T04:38:13Z dec12 scroll / SOL pnl $-0.85 (-16.86%) stop -14% hit (-16.4%)
- 2026-12-14T04:31:02Z dec12 E/DEC / SOL pnl $-1.46 (-26.16%) stop -14% hit (-25.7%)
- 2026-12-14T04:27:25Z dec12 APIX / SOL pnl $-0.73 (-6.26%) time stop 20m
- 2026-12-13T20:40:26Z dec12 dnb / SOL pnl $-0.41 (-6.78%) time stop 20m
- 2026-12-13T20:18:53Z dec12 CYLO / SOL pnl $-0.44 (-7.11%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T04:26:18, ended 2026-12-13T20:44:04. Seen mints 915. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49212279101

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 21 | 9 | 12 | -0.91% | $99.51 | -0.49% | 0 |
| B | 1 | 1 | 0 | +75.06% | $101.50 | +1.50% | 0 |

Recent exits:

- 2026-12-13T20:21:41 Network arm A net -30.98%
- 2026-12-13T20:14:35 BALLS arm A net -23.21%
- 2026-12-13T20:09:49 cutecat arm A net -76.44%
- 2026-12-13T20:03:02 ROBLOXPAD arm A net +63.07%
- 2026-12-13T19:51:50 Charizard arm A net +40.26%
- 2026-12-13T18:57:44 SWARM arm B net +75.06%
- 2026-12-13T18:55:00 Banter arm A net -26.40%
- 2026-12-13T18:42:49 TOKEN arm A net -42.37%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

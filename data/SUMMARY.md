# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T14:44:38Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $50.13 from $80.00 (-37.34%). Closed 56 (wins 5, losses 51), open 1. Realized PnL $-29.39. Fees $2.61.

Last run started 2026-12-14T10:16:53Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49263211692

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $10.57 | -73.57% | 51 | 4 | 47 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T14:07:35Z dec12 rocketcat / SOL size $4.14

Recent closes:

- 2026-12-14T14:07:08Z dec12 Anthropic / SOL pnl $-0.30 (-7.07%) time stop 20m
- 2026-12-14T13:45:33Z dec12 Slopios / SOL pnl $-0.44 (-10.05%) time stop 20m
- 2026-12-14T13:23:55Z dec12 VEGA / SOL pnl $-0.30 (-6.66%) time stop 20m
- 2026-12-14T13:04:48Z nov5 GLOOSH / SOL pnl $-0.37 (-11.51%) stop -6% hit (-10.8%)
- 2026-12-14T13:02:22Z dec12 ACT:C / SOL pnl $-0.32 (-6.93%) time stop 20m
- 2026-12-14T12:40:39Z dec12 tradecat / SOL pnl $-0.33 (-6.81%) time stop 20m
- 2026-12-14T12:19:04Z dec12 Hotd0g / SOL pnl $-0.35 (-7.16%) time stop 20m
- 2026-12-14T11:57:25Z dec12 Black / SOL pnl $1.58 (+36.56%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T10:11:55, ended 2026-12-14T10:11:34. Seen mints 1156. Open holds 2.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49262321996

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 41 | 18 | 23 | -1.10% | $98.94 | -1.06% | 0 |
| B | 3 | 3 | 0 | +35.26% | $102.13 | +2.13% | 0 |

Recent exits:

- 2026-12-14T14:31:56 SOLANA arm A net +46.03%
- 2026-12-14T14:29:54 q-proof arm A net -35.80%
- 2026-12-14T14:15:20 HUMANS arm A net +75.19%
- 2026-12-14T14:14:14 SEALED arm A net +17.24%
- 2026-12-14T13:40:49 MOLTBUNKER arm A net -34.60%
- 2026-12-14T13:15:24 PORSCHE arm A net -9.86%
- 2026-12-14T13:15:04 XTC arm A net +16.31%
- 2026-12-14T13:00:23 MONO arm A net +1.80%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

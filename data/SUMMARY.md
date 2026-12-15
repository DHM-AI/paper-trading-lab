# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-15T00:15:16Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $41.84 from $80.00 (-47.70%). Closed 88 (wins 5, losses 83), open 1. Realized PnL $-38.07. Fees $4.09.

Last run started 2026-12-14T21:58:10Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49403053154

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $2.28 | -94.30% | 83 | 4 | 79 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T23:56:23Z dec12 Leu / SOL size $0.89

Recent closes:

- 2026-12-14T23:55:42Z dec12 0 / SOL pnl $-0.09 (-9.73%) time stop 20m
- 2026-12-14T23:34:16Z dec12 fomo / SOL pnl $-0.09 (-9.73%) time stop 20m
- 2026-12-14T23:12:45Z dec12 homo / SOL pnl $-0.10 (-9.91%) time stop 20m
- 2026-12-14T22:51:05Z dec12 homo / SOL pnl $-0.15 (-13.96%) time stop 20m
- 2026-12-14T22:29:28Z dec12 homo / SOL pnl $-0.11 (-10.17%) time stop 20m
- 2026-12-14T22:07:53Z dec12 SI / SOL pnl $-0.33 (-27.28%) stop -14% hit (-25.4%)
- 2026-12-14T22:03:07Z dec12 LOOP / SOL pnl $-0.13 (-9.90%) time stop 20m
- 2026-12-14T21:42:38Z dec12 Idéfix / SOL pnl $-0.12 (-9.11%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T21:43:18, ended 2026-12-14T21:42:55. Seen mints 1361. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49400197703

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 90 | 39 | 51 | +4.82% | $108.08 | +8.08% | 0 |
| B | 9 | 7 | 2 | +35.66% | $106.55 | +6.55% | 0 |

Recent exits:

- 2026-12-15T00:03:25 Mmx arm A net +77.32%
- 2026-12-14T23:54:29 AVENGERSCOIN arm A net -39.86%
- 2026-12-14T23:41:00 AI arm A net -1.45%
- 2026-12-14T23:28:17 ◎ arm B net +75.74%
- 2026-12-14T23:27:15 NANA arm A net +106.37%
- 2026-12-14T23:24:10 views arm A net -1.44%
- 2026-12-14T22:41:15 Hamsey arm A net -47.98%
- 2026-12-14T22:36:25 HamX arm A net -31.78%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

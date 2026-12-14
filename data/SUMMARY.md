# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T09:06:05Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $53.05 from $80.00 (-33.68%). Closed 40 (wins 3, losses 37), open 1. Realized PnL $-27.56. Fees $1.87.

Last run started 2026-12-14T04:26:22Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49212279216

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $13.13 | -67.18% | 36 | 2 | 34 | 1 |
| nov5 | $40.00 | $39.93 | -0.19% | 4 | 1 | 3 | 0 |

Open paper positions:

- 2026-12-14T08:57:04Z dec12 GCAT / SOL size $4.69

Recent closes:

- 2026-12-14T08:56:28Z dec12 NAVRE / SOL pnl $-0.33 (-6.91%) time stop 20m
- 2026-12-14T08:34:55Z dec12 BROK / SOL pnl $-0.37 (-7.52%) time stop 20m
- 2026-12-14T08:13:16Z dec12 himster / SOL pnl $-0.29 (-5.74%) time stop 20m
- 2026-12-14T07:51:37Z dec12 SPCX6900 / SOL pnl $3.34 (+43.75%) trailing stop (peak 81.6%, now 44.1%)
- 2026-12-14T07:42:01Z dec12 METARUG / SOL pnl $-0.28 (-7.08%) time stop 20m
- 2026-12-14T07:20:33Z dec12 zazu / SOL pnl $-0.27 (-6.77%) time stop 20m
- 2026-12-14T06:58:49Z dec12 BS / SOL pnl $-0.30 (-7.18%) time stop 20m
- 2026-12-14T06:37:23Z dec12 TRUMP / SOL pnl $-0.31 (-7.36%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T04:26:18, ended 2026-12-13T20:44:04. Seen mints 1031. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49212279101

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 26 | 12 | 14 | -0.48% | $99.64 | -0.36% | 0 |
| B | 3 | 3 | 0 | +35.26% | $102.13 | +2.13% | 0 |

Recent exits:

- 2026-12-14T08:09:09 GCAT arm A net -8.72%
- 2026-12-14T07:01:28 RUNE arm A net +18.49%
- 2026-12-14T06:30:22 illusion arm B net +10.69%
- 2026-12-14T06:24:46 kitchen arm A net -33.95%
- 2026-12-14T05:35:52 AMC arm B net +20.04%
- 2026-12-13T20:21:41 Network arm A net -30.98%
- 2026-12-13T20:14:35 BALLS arm A net -23.21%
- 2026-12-13T20:09:49 cutecat arm A net -76.44%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

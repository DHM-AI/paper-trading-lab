# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T10:16:38Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $52.72 from $80.00 (-34.09%). Closed 44 (wins 4, losses 40), open 1. Realized PnL $-26.93. Fees $2.06.

Last run started 2026-12-14T04:26:22Z, ended 2026-12-14T10:16:29Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49212279216

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $12.80 | -68.00% | 40 | 3 | 37 | 1 |
| nov5 | $40.00 | $39.93 | -0.19% | 4 | 1 | 3 | 0 |

Open paper positions:

- 2026-12-14T10:08:58Z dec12 もへうさ / SOL size $4.93

Recent closes:

- 2026-12-14T10:08:30Z dec12 Banana / SOL pnl $-0.33 (-6.61%) time stop 20m
- 2026-12-14T09:46:55Z dec12 DAUNTLESS / SOL pnl $-0.98 (-18.12%) stop -14% hit (-17.7%)
- 2026-12-14T09:39:37Z dec12 SH / SOL pnl $-0.39 (-7.05%) time stop 20m
- 2026-12-14T09:18:02Z dec12 GCAT / SOL pnl $2.34 (+49.75%) time stop 20m
- 2026-12-14T08:56:28Z dec12 NAVRE / SOL pnl $-0.33 (-6.91%) time stop 20m
- 2026-12-14T08:34:55Z dec12 BROK / SOL pnl $-0.37 (-7.52%) time stop 20m
- 2026-12-14T08:13:16Z dec12 himster / SOL pnl $-0.29 (-5.74%) time stop 20m
- 2026-12-14T07:51:37Z dec12 SPCX6900 / SOL pnl $3.34 (+43.75%) trailing stop (peak 81.6%, now 44.1%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T10:11:55, ended 2026-12-14T10:11:34. Seen mints 1063. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49262321996

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 28 | 12 | 16 | -2.93% | $98.25 | -1.75% | 0 |
| B | 3 | 3 | 0 | +35.26% | $102.13 | +2.13% | 0 |

Recent exits:

- 2026-12-14T10:09:31 CHROME arm A net -17.65%
- 2026-12-14T09:09:29 JEPA arm A net -52.01%
- 2026-12-14T08:09:09 GCAT arm A net -8.72%
- 2026-12-14T07:01:28 RUNE arm A net +18.49%
- 2026-12-14T06:30:22 illusion arm B net +10.69%
- 2026-12-14T06:24:46 kitchen arm A net -33.95%
- 2026-12-14T05:35:52 AMC arm B net +20.04%
- 2026-12-13T20:21:41 Network arm A net -30.98%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

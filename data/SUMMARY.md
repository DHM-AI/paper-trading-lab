# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T19:29:21Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $43.69 from $80.00 (-45.38%). Closed 74 (wins 5, losses 69), open 1. Realized PnL $-36.17. Fees $3.45.

Last run started 2026-12-14T16:07:31Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49330558755

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $4.13 | -89.66% | 69 | 4 | 65 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T19:12:33Z dec12 DORAL G20 / SOL size $1.60

Recent closes:

- 2026-12-14T19:12:10Z dec12 NOF / SOL pnl $-0.14 (-8.47%) time stop 20m
- 2026-12-14T18:50:35Z dec12 NUMEROLOGY / SOL pnl $-0.14 (-8.26%) time stop 20m
- 2026-12-14T18:28:53Z dec12 ORDILINK / SOL pnl $-0.14 (-7.93%) time stop 20m
- 2026-12-14T18:08:34Z dec12 TIDE / SOL pnl $-0.34 (-18.17%) stop -14% hit (-17.0%)
- 2026-12-14T18:06:09Z dec12 STEVE / SOL pnl $-0.17 (-8.68%) time stop 20m
- 2026-12-14T17:44:28Z dec12 GREEN / SOL pnl $-0.37 (-17.86%) stop -14% hit (-16.8%)
- 2026-12-14T17:39:46Z dec12 Colossus / SOL pnl $-0.12 (-5.61%) time stop 20m
- 2026-12-14T17:17:35Z dec12 DIMENSION9 / SOL pnl $-0.17 (-7.79%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T15:57:38, ended 2026-12-14T15:57:10. Seen mints 1248. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49328392817

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 68 | 29 | 39 | +2.82% | $103.20 | +3.20% | 0 |
| B | 7 | 6 | 1 | +37.31% | $105.30 | +5.30% | 0 |

Recent exits:

- 2026-12-14T19:27:54 HUMAN arm A net -50.03%
- 2026-12-14T19:24:34 PQC arm A net +81.63%
- 2026-12-14T19:19:32 Skydive arm B net +120.17%
- 2026-12-14T19:06:29 Skydive arm A net +146.44%
- 2026-12-14T18:57:41 NOAH arm B net -69.40%
- 2026-12-14T18:56:01 Inscrybe arm A net -17.05%
- 2026-12-14T18:45:18 ZZZZ arm A net -48.96%
- 2026-12-14T18:31:34 ABTC arm A net +29.85%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

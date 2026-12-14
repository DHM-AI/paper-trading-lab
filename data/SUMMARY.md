# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T18:13:25Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $44.11 from $80.00 (-44.87%). Closed 71 (wins 5, losses 66), open 1. Realized PnL $-35.75. Fees $3.31.

Last run started 2026-12-14T16:07:31Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49330558755

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $4.55 | -88.63% | 66 | 4 | 62 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T18:08:51Z dec12 ORDILINK / SOL size $1.76

Recent closes:

- 2026-12-14T18:08:34Z dec12 TIDE / SOL pnl $-0.34 (-18.17%) stop -14% hit (-17.0%)
- 2026-12-14T18:06:09Z dec12 STEVE / SOL pnl $-0.17 (-8.68%) time stop 20m
- 2026-12-14T17:44:28Z dec12 GREEN / SOL pnl $-0.37 (-17.86%) stop -14% hit (-16.8%)
- 2026-12-14T17:39:46Z dec12 Colossus / SOL pnl $-0.12 (-5.61%) time stop 20m
- 2026-12-14T17:17:35Z dec12 DIMENSION9 / SOL pnl $-0.17 (-7.79%) time stop 20m
- 2026-12-14T16:55:58Z dec12 POE2 / SOL pnl $-0.20 (-8.88%) time stop 20m
- 2026-12-14T16:34:21Z dec12 DIMENSION9 / SOL pnl $-0.24 (-10.19%) time stop 20m
- 2026-12-14T16:10:13Z dec12 TREZUR / SOL pnl $-0.48 (-18.94%) stop -14% hit (-18.0%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T15:57:38, ended 2026-12-14T15:57:10. Seen mints 1215. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49328392817

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 58 | 25 | 33 | +3.06% | $103.06 | +3.06% | 0 |
| B | 5 | 5 | 0 | +42.08% | $104.27 | +4.27% | 0 |

Recent exits:

- 2026-12-14T17:16:19 OCAT arm A net +333.54%
- 2026-12-14T17:10:37 SANTA arm A net -93.98%
- 2026-12-14T16:50:23 ORDINAL arm A net -93.40%
- 2026-12-14T16:33:59 BRIT arm A net +113.23%
- 2026-12-14T16:30:18 GOLDITREE arm A net -38.28%
- 2026-12-14T16:23:13 Node² arm A net -37.42%
- 2026-12-14T16:19:53 Bobcoin arm B net +42.21%
- 2026-12-14T15:45:58 Steve arm A net +113.39%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

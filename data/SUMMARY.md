# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T17:42:04Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $44.83 from $80.00 (-43.97%). Closed 68 (wins 5, losses 63), open 1. Realized PnL $-34.87. Fees $3.17.

Last run started 2026-12-14T16:07:31Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49330558755

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $5.27 | -86.83% | 63 | 4 | 59 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T17:40:15Z dec12 GREEN / SOL size $2.09

Recent closes:

- 2026-12-14T17:39:46Z dec12 Colossus / SOL pnl $-0.12 (-5.61%) time stop 20m
- 2026-12-14T17:17:35Z dec12 DIMENSION9 / SOL pnl $-0.17 (-7.79%) time stop 20m
- 2026-12-14T16:55:58Z dec12 POE2 / SOL pnl $-0.20 (-8.88%) time stop 20m
- 2026-12-14T16:34:21Z dec12 DIMENSION9 / SOL pnl $-0.24 (-10.19%) time stop 20m
- 2026-12-14T16:10:13Z dec12 TREZUR / SOL pnl $-0.48 (-18.94%) stop -14% hit (-18.0%)
- 2026-12-14T16:07:05Z dec12 N&amp;S / SOL pnl $-0.21 (-7.90%) time stop 20m
- 2026-12-14T15:44:18Z dec12 Vague / SOL pnl $-1.15 (-37.58%) stop -14% hit (-36.8%)
- 2026-12-14T15:37:11Z dec12 NIXY / SOL pnl $-1.26 (-35.64%) stop -14% hit (-35.0%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T15:57:38, ended 2026-12-14T15:57:10. Seen mints 1209. Open holds 0.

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

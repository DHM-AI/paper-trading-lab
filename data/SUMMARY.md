# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T16:58:12Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $45.44 from $80.00 (-43.20%). Closed 65 (wins 5, losses 60), open 1. Realized PnL $-34.37. Fees $3.03.

Last run started 2026-12-14T16:07:31Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49330558755

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $5.89 | -85.29% | 60 | 4 | 56 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T16:34:57Z dec12 POE2 / SOL size $2.28

Recent closes:

- 2026-12-14T16:34:21Z dec12 DIMENSION9 / SOL pnl $-0.24 (-10.19%) time stop 20m
- 2026-12-14T16:10:13Z dec12 TREZUR / SOL pnl $-0.48 (-18.94%) stop -14% hit (-18.0%)
- 2026-12-14T16:07:05Z dec12 N&amp;S / SOL pnl $-0.21 (-7.90%) time stop 20m
- 2026-12-14T15:44:18Z dec12 Vague / SOL pnl $-1.15 (-37.58%) stop -14% hit (-36.8%)
- 2026-12-14T15:37:11Z dec12 NIXY / SOL pnl $-1.26 (-35.64%) stop -14% hit (-35.0%)
- 2026-12-14T15:32:16Z dec12 AGENCY / SOL pnl $-0.26 (-7.22%) time stop 20m
- 2026-12-14T15:10:46Z dec12 MetaMask / SOL pnl $-0.25 (-6.77%) time stop 20m
- 2026-12-14T14:49:08Z dec12 Rosa / SOL pnl $-0.65 (-16.42%) stop -14% hit (-15.8%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T15:57:38, ended 2026-12-14T15:57:10. Seen mints 1205. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49328392817

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 56 | 24 | 32 | -1.11% | $98.46 | -1.54% | 0 |
| B | 5 | 5 | 0 | +42.08% | $104.27 | +4.27% | 0 |

Recent exits:

- 2026-12-14T16:50:23 ORDINAL arm A net -93.40%
- 2026-12-14T16:33:59 BRIT arm A net +113.23%
- 2026-12-14T16:30:18 GOLDITREE arm A net -38.28%
- 2026-12-14T16:23:13 Node² arm A net -37.42%
- 2026-12-14T16:19:53 Bobcoin arm B net +42.21%
- 2026-12-14T15:45:58 Steve arm A net +113.39%
- 2026-12-14T15:44:26 STEVE arm A net -67.18%
- 2026-12-14T15:43:45 STEVE arm A net -51.00%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T16:02:23Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $46.35 from $80.00 (-42.06%). Closed 62 (wins 5, losses 57), open 1. Realized PnL $-33.44. Fees $2.89.

Last run started 2026-12-14T10:16:53Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49263211692

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $6.79 | -83.02% | 57 | 4 | 53 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T15:45:04Z dec12 N&amp;S / SOL size $2.62

Recent closes:

- 2026-12-14T15:44:18Z dec12 Vague / SOL pnl $-1.15 (-37.58%) stop -14% hit (-36.8%)
- 2026-12-14T15:37:11Z dec12 NIXY / SOL pnl $-1.26 (-35.64%) stop -14% hit (-35.0%)
- 2026-12-14T15:32:16Z dec12 AGENCY / SOL pnl $-0.26 (-7.22%) time stop 20m
- 2026-12-14T15:10:46Z dec12 MetaMask / SOL pnl $-0.25 (-6.77%) time stop 20m
- 2026-12-14T14:49:08Z dec12 Rosa / SOL pnl $-0.65 (-16.42%) stop -14% hit (-15.8%)
- 2026-12-14T14:28:14Z dec12 rocketcat / SOL pnl $-0.48 (-11.55%) time stop 20m
- 2026-12-14T14:07:08Z dec12 Anthropic / SOL pnl $-0.30 (-7.07%) time stop 20m
- 2026-12-14T13:45:33Z dec12 Slopios / SOL pnl $-0.44 (-10.05%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T15:57:38, ended 2026-12-14T15:57:10. Seen mints 1186. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49328392817

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 51 | 22 | 29 | -0.95% | $98.78 | -1.22% | 0 |
| B | 4 | 4 | 0 | +42.05% | $103.40 | +3.40% | 0 |

Recent exits:

- 2026-12-14T15:45:58 Steve arm A net +113.39%
- 2026-12-14T15:44:26 STEVE arm A net -67.18%
- 2026-12-14T15:43:45 STEVE arm A net -51.00%
- 2026-12-14T15:37:59 STEVE arm A net +115.10%
- 2026-12-14T15:28:10 BDOG arm A net -36.46%
- 2026-12-14T15:24:45 BDOG arm A net +14.62%
- 2026-12-14T15:09:26 BDOG arm B net +62.41%
- 2026-12-14T14:57:14 Vague arm A net -15.17%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

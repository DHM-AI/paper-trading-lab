# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T15:57:44Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $48.96 from $80.00 (-38.80%). Closed 59 (wins 5, losses 54), open 1. Realized PnL $-30.78. Fees $2.75.

Last run started 2026-12-14T10:16:53Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49263211692

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $9.40 | -76.50% | 54 | 4 | 50 | 1 |
| nov5 | $40.00 | $39.56 | -1.10% | 5 | 1 | 4 | 0 |

Open paper positions:

- 2026-12-14T15:11:29Z dec12 AGENCY / SOL size $3.62

Recent closes:

- 2026-12-14T15:10:46Z dec12 MetaMask / SOL pnl $-0.25 (-6.77%) time stop 20m
- 2026-12-14T14:49:08Z dec12 Rosa / SOL pnl $-0.65 (-16.42%) stop -14% hit (-15.8%)
- 2026-12-14T14:28:14Z dec12 rocketcat / SOL pnl $-0.48 (-11.55%) time stop 20m
- 2026-12-14T14:07:08Z dec12 Anthropic / SOL pnl $-0.30 (-7.07%) time stop 20m
- 2026-12-14T13:45:33Z dec12 Slopios / SOL pnl $-0.44 (-10.05%) time stop 20m
- 2026-12-14T13:23:55Z dec12 VEGA / SOL pnl $-0.30 (-6.66%) time stop 20m
- 2026-12-14T13:04:48Z nov5 GLOOSH / SOL pnl $-0.37 (-11.51%) stop -6% hit (-10.8%)
- 2026-12-14T13:02:22Z dec12 ACT:C / SOL pnl $-0.32 (-6.93%) time stop 20m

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

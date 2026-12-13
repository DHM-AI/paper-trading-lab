# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-13T20:50:13Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $54.71 from $80.00 (-31.62%). Closed 20 (wins 0, losses 20), open 1. Realized PnL $-24.49. Fees $0.93.

Last run started 2026-12-13T14:59:06Z, ended 2026-12-13T20:50:08Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764711

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $14.83 | -62.93% | 19 | 0 | 19 | 1 |
| nov5 | $40.00 | $39.88 | -0.31% | 1 | 0 | 1 | 0 |

Open paper positions:

- 2026-12-13T20:41:18Z dec12 APIX / SOL size $11.73

Recent closes:

- 2026-12-13T20:40:26Z dec12 dnb / SOL pnl $-0.41 (-6.78%) time stop 20m
- 2026-12-13T20:18:53Z dec12 CYLO / SOL pnl $-0.44 (-7.11%) time stop 20m
- 2026-12-13T19:57:21Z dec12 BASKET / SOL pnl $-1.13 (-17.08%) stop -14% hit (-16.7%)
- 2026-12-13T19:38:08Z dec12 Uncensored / SOL pnl $-2.02 (-27.49%) stop -14% hit (-27.2%)
- 2026-12-13T19:35:38Z dec12 BJ / SOL pnl $-0.52 (-6.82%) time stop 20m
- 2026-12-13T19:14:08Z dec12 Open AI / SOL pnl $-0.52 (-6.65%) time stop 20m
- 2026-12-13T18:52:35Z dec12 PRESENT / SOL pnl $-0.54 (-6.78%) time stop 20m
- 2026-12-13T18:30:55Z dec12 shrincs / SOL pnl $-0.56 (-6.83%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-13T14:59:04, ended 2026-12-13T20:44:04. Seen mints 854. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764706

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 21 | 9 | 12 | -0.91% | $99.51 | -0.49% | 0 |
| B | 1 | 1 | 0 | +75.06% | $101.50 | +1.50% | 0 |

Recent exits:

- 2026-12-13T20:21:41 Network arm A net -30.98%
- 2026-12-13T20:14:35 BALLS arm A net -23.21%
- 2026-12-13T20:09:49 cutecat arm A net -76.44%
- 2026-12-13T20:03:02 ROBLOXPAD arm A net +63.07%
- 2026-12-13T19:51:50 Charizard arm A net +40.26%
- 2026-12-13T18:57:44 SWARM arm B net +75.06%
- 2026-12-13T18:55:00 Banter arm A net -26.40%
- 2026-12-13T18:42:49 TOKEN arm A net -42.37%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

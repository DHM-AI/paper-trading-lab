# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-13T15:59:55Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $70.08 from $80.00 (-12.41%). Closed 2 (wins 0, losses 2), open 1. Realized PnL $-9.05. Fees $0.09.

Last run started 2026-12-13T14:59:06Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764711

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $30.07 | -24.81% | 2 | 0 | 2 | 1 |
| nov5 | $40.00 | $40.00 | +0.00% | 0 | 0 | 0 | 0 |

Open paper positions:

- 2026-12-13T15:26:11Z dec12 FARMIINK / SOL size $11.61

Recent closes:

- 2026-12-13T15:25:41Z dec12 CANDLE / SOL pnl $-1.44 (-11.83%) time stop 20m
- 2026-12-13T15:04:02Z dec12 FARMINK / SOL pnl $-7.61 (-50.73%) stop -14% hit (-50.6%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-13T14:59:04, ended n/a. Seen mints 415. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764706

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1 | 1 | 0 | +56.86% | $101.14 | +1.14% | 0 |
| B | 0 | 0 | 0 | n/a | $100.00 | +0.00% | 0 |

Recent exits:

- 2026-12-13T15:45:08 JEMO arm A net +56.86%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

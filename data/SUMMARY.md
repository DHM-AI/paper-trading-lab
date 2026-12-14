# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-14T12:21:44Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $52.34 from $80.00 (-34.57%). Closed 50 (wins 5, losses 45), open 1. Realized PnL $-27.33. Fees $2.33.

Last run started 2026-12-14T10:16:53Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49263211692

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $12.41 | -68.96% | 46 | 4 | 42 | 1 |
| nov5 | $40.00 | $39.93 | -0.19% | 4 | 1 | 3 | 0 |

Open paper positions:

- 2026-12-14T12:19:32Z dec12 tradecat / SOL size $4.78

Recent closes:

- 2026-12-14T12:19:04Z dec12 Hotd0g / SOL pnl $-0.35 (-7.16%) time stop 20m
- 2026-12-14T11:57:25Z dec12 Black / SOL pnl $1.58 (+36.56%) time stop 20m
- 2026-12-14T11:35:50Z dec12 FIGHT / SOL pnl $-0.31 (-7.02%) time stop 20m
- 2026-12-14T11:14:04Z dec12 $OWL / SOL pnl $-0.32 (-7.01%) time stop 20m
- 2026-12-14T10:52:32Z dec12 POPVAX / SOL pnl $-0.65 (-13.51%) time stop 20m
- 2026-12-14T10:30:53Z dec12 もへうさ / SOL pnl $-0.35 (-7.13%) time stop 20m
- 2026-12-14T10:08:30Z dec12 Banana / SOL pnl $-0.33 (-6.61%) time stop 20m
- 2026-12-14T09:46:55Z dec12 DAUNTLESS / SOL pnl $-0.98 (-18.12%) stop -14% hit (-17.7%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-14T10:11:55, ended 2026-12-14T10:11:34. Seen mints 1107. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49262321996

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 31 | 12 | 19 | -4.96% | $96.85 | -3.15% | 0 |
| B | 3 | 3 | 0 | +35.26% | $102.13 | +2.13% | 0 |

Recent exits:

- 2026-12-14T12:02:51 ACT:C arm A net -16.33%
- 2026-12-14T11:07:18 RUNNER arm A net -8.80%
- 2026-12-14T10:56:05 Neo arm A net -46.61%
- 2026-12-14T10:09:31 CHROME arm A net -17.65%
- 2026-12-14T09:09:29 JEPA arm A net -52.01%
- 2026-12-14T08:09:09 GCAT arm A net -8.72%
- 2026-12-14T07:01:28 RUNE arm A net +18.49%
- 2026-12-14T06:30:22 illusion arm B net +10.69%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

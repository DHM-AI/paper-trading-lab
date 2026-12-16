# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-16T03:13:31Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $39.73 from $80.00 (-50.33%). Closed 104 (wins 6, losses 98), open 0. Realized PnL $-40.27. Fees $4.81.

Last run started 2026-12-15T21:22:52Z, ended 2026-12-16T03:13:30Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49650639053

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $38.44 | -3.91% | 11 | 2 | 9 | 0 |

Recent closes:

- 2026-12-16T00:54:19Z nov5 BitBalls / SOL pnl $-0.12 (-7.89%) stop -6% hit (-6.4%)
- 2026-12-15T22:59:10Z nov5 Anthropig / SOL pnl $-0.19 (-12.41%) stop -6% hit (-11.0%)
- 2026-12-15T21:51:50Z nov5 DMR / SOL pnl $0.23 (+7.40%) trailing stop (peak 16.0%, now 8.1%)
- 2026-12-15T15:41:32Z nov5 LAST / SOL pnl $-0.13 (-8.52%) stop -6% hit (-7.1%)
- 2026-12-15T07:36:44Z nov5 illusion / SOL pnl $-0.78 (-24.81%) stop -6% hit (-24.1%)
- 2026-12-15T04:53:35Z nov5 2HEARTS / SOL pnl $-0.12 (-7.74%) stop -6% hit (-6.3%)
- 2026-12-15T02:55:43Z dec12 X / SOL pnl $-0.10 (-18.76%) stop -14% hit (-14.5%)
- 2026-12-15T02:38:54Z dec12 dimension9 / SOL pnl $-0.07 (-12.21%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-16T02:31:37, ended 2026-12-16T02:30:52. Seen mints 1709. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49702239882

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 192 | 81 | 111 | +2.86% | $109.18 | +9.18% | 0 |
| B | 21 | 12 | 9 | +35.04% | $114.92 | +14.92% | 0 |

Recent exits:

- 2026-12-16T03:01:57 мeмє arm A net -34.76%
- 2026-12-16T02:26:42 MIMI arm A net -29.95%
- 2026-12-16T02:20:00 MIMI arm A net -81.58%
- 2026-12-16T02:19:39 CATE arm A net -85.81%
- 2026-12-16T02:17:54 MIMI arm A net -3.43%
- 2026-12-16T02:05:02 HIM arm A net -47.18%
- 2026-12-16T02:03:18 Cryptillion arm A net -94.41%
- 2026-12-16T01:47:54 RANKD arm A net +59.87%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

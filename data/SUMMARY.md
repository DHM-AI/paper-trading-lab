# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-16T15:34:15Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $39.49 from $80.00 (-50.64%). Closed 105 (wins 6, losses 99), open 1. Realized PnL $-40.47. Fees $4.85.

Last run started 2026-12-16T14:56:21Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49825838586

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $38.19 | -4.53% | 12 | 2 | 10 | 1 |

Open paper positions:

- 2026-12-16T14:57:06Z nov5 ULTIMA / SOL size $1.53

Recent closes:

- 2026-12-16T08:59:37Z nov5 Achi / SOL pnl $-0.20 (-13.01%) stop -6% hit (-11.5%)
- 2026-12-16T00:54:19Z nov5 BitBalls / SOL pnl $-0.12 (-7.89%) stop -6% hit (-6.4%)
- 2026-12-15T22:59:10Z nov5 Anthropig / SOL pnl $-0.19 (-12.41%) stop -6% hit (-11.0%)
- 2026-12-15T21:51:50Z nov5 DMR / SOL pnl $0.23 (+7.40%) trailing stop (peak 16.0%, now 8.1%)
- 2026-12-15T15:41:32Z nov5 LAST / SOL pnl $-0.13 (-8.52%) stop -6% hit (-7.1%)
- 2026-12-15T07:36:44Z nov5 illusion / SOL pnl $-0.78 (-24.81%) stop -6% hit (-24.1%)
- 2026-12-15T04:53:35Z nov5 2HEARTS / SOL pnl $-0.12 (-7.74%) stop -6% hit (-6.3%)
- 2026-12-15T02:55:43Z dec12 X / SOL pnl $-0.10 (-18.76%) stop -14% hit (-14.5%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-16T14:03:23, ended 2026-12-16T14:02:34. Seen mints 1814. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49814601507

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 214 | 91 | 123 | +1.48% | $104.14 | +4.14% | 0 |
| B | 24 | 13 | 11 | +28.47% | $113.71 | +13.71% | 0 |

Recent exits:

- 2026-12-16T15:29:21 MAX arm A net +32.55%
- 2026-12-16T15:13:49 GROTLINGS arm B net +20.17%
- 2026-12-16T15:11:08 BLOCKFLY arm A net +5.84%
- 2026-12-16T14:50:33 Electrician arm A net -95.67%
- 2026-12-16T13:37:15 Wif arm A net +0.96%
- 2026-12-16T12:33:30 PUMPGPT arm A net -1.75%
- 2026-12-16T12:07:25 Maxing arm B net -71.30%
- 2026-12-16T12:03:40 Xingxing arm A net -86.64%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

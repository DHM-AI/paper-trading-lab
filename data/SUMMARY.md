# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-16T20:46:40Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $39.67 from $80.00 (-50.42%). Closed 105 (wins 6, losses 99), open 1. Realized PnL $-40.47. Fees $4.85.

Last run started 2026-12-16T14:56:21Z, ended 2026-12-16T20:46:38Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49825838586

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $38.37 | -4.08% | 12 | 2 | 10 | 1 |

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

Last run started 2026-12-16T19:49:19, ended 2026-12-16T19:48:34. Seen mints 1863. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49889035658

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 239 | 102 | 137 | +1.56% | $105.11 | +5.11% | 0 |
| B | 27 | 15 | 12 | +30.63% | $116.97 | +16.97% | 0 |

Recent exits:

- 2026-12-16T20:08:41 CITEY arm A net -35.31%
- 2026-12-16T19:48:14 LOOT arm A net +63.37%
- 2026-12-16T19:44:32 BEANIE arm A net +97.09%
- 2026-12-16T19:42:31 Spread arm A net -42.47%
- 2026-12-16T19:35:21 REPO arm A net -42.09%
- 2026-12-16T19:26:14 Moneycoin arm A net -30.90%
- 2026-12-16T19:25:54 ORDERS arm A net +74.59%
- 2026-12-16T19:13:46 deg arm A net +30.53%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

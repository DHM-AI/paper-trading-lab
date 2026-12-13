# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-13T18:31:35Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $61.64 from $80.00 (-22.95%). Closed 11 (wins 0, losses 11), open 1. Realized PnL $-17.62. Fees $0.51.

Last run started 2026-12-13T14:59:06Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764711

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $21.76 | -45.59% | 10 | 0 | 10 | 1 |
| nov5 | $40.00 | $39.88 | -0.31% | 1 | 0 | 1 | 0 |

Open paper positions:

- 2026-12-13T17:48:22Z dec12 GRINCHGUY / SOL size $8.44

Recent closes:

- 2026-12-13T17:52:34Z nov5 BEAT / SOL pnl $-0.12 (-7.71%) stop -6% hit (-6.3%)
- 2026-12-13T17:47:40Z dec12 uma / SOL pnl $-0.25 (-2.94%) time stop 20m
- 2026-12-13T17:26:08Z dec12 POD / SOL pnl $-0.57 (-6.50%) time stop 20m
- 2026-12-13T17:04:26Z dec12 MiaoMiao / SOL pnl $-2.63 (-27.06%) stop -14% hit (-26.8%)
- 2026-12-13T16:54:59Z dec12 $QZRX / SOL pnl $-0.70 (-7.04%) time stop 20m
- 2026-12-13T16:32:56Z dec12 JEMO / SOL pnl $-1.83 (-17.13%) stop -14% hit (-16.9%)
- 2026-12-13T16:30:31Z dec12 MI / SOL pnl $-0.78 (-7.10%) time stop 20m
- 2026-12-13T16:08:56Z dec12 MM / SOL pnl $-0.83 (-7.38%) time stop 20m

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-13T14:59:04, ended n/a. Seen mints 723. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764706

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 12 | 5 | 7 | -3.45% | $99.11 | -0.89% | 0 |
| B | 0 | 0 | 0 | n/a | $100.00 | +0.00% | 0 |

Recent exits:

- 2026-12-13T17:57:27 SERBS arm A net +90.27%
- 2026-12-13T17:41:48 Crocothy arm A net -41.71%
- 2026-12-13T17:33:00 Housecoin arm A net -47.31%
- 2026-12-13T17:14:31 UNKNOWN arm A net +41.27%
- 2026-12-13T17:13:51 juan arm A net -49.63%
- 2026-12-13T16:50:18 ORDILINK arm A net -8.46%
- 2026-12-13T16:42:49 HUMANS arm A net -1.10%
- 2026-12-13T16:40:06 HUMANS arm A net -35.34%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

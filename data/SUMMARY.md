# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-13T19:01:56Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $60.56 from $80.00 (-24.30%). Closed 13 (wins 0, losses 13), open 1. Realized PnL $-18.92. Fees $0.61.

Last run started 2026-12-13T14:59:06Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764711

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $20.68 | -48.30% | 12 | 0 | 12 | 1 |
| nov5 | $40.00 | $39.88 | -0.31% | 1 | 0 | 1 | 0 |

Open paper positions:

- 2026-12-13T18:31:29Z dec12 PRESENT / SOL size $7.95

Recent closes:

- 2026-12-13T18:30:55Z dec12 shrincs / SOL pnl $-0.56 (-6.83%) time stop 20m
- 2026-12-13T18:09:18Z dec12 GRINCHGUY / SOL pnl $-0.74 (-8.80%) time stop 20m
- 2026-12-13T17:52:34Z nov5 BEAT / SOL pnl $-0.12 (-7.71%) stop -6% hit (-6.3%)
- 2026-12-13T17:47:40Z dec12 uma / SOL pnl $-0.25 (-2.94%) time stop 20m
- 2026-12-13T17:26:08Z dec12 POD / SOL pnl $-0.57 (-6.50%) time stop 20m
- 2026-12-13T17:04:26Z dec12 MiaoMiao / SOL pnl $-2.63 (-27.06%) stop -14% hit (-26.8%)
- 2026-12-13T16:54:59Z dec12 $QZRX / SOL pnl $-0.70 (-7.04%) time stop 20m
- 2026-12-13T16:32:56Z dec12 JEMO / SOL pnl $-1.83 (-17.13%) stop -14% hit (-16.9%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-13T14:59:04, ended n/a. Seen mints 770. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/49124764706

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 16 | 7 | 9 | +0.52% | $100.08 | +0.08% | 0 |
| B | 1 | 1 | 0 | +75.06% | $101.50 | +1.50% | 0 |

Recent exits:

- 2026-12-13T18:57:44 SWARM arm B net +75.06%
- 2026-12-13T18:55:00 Banter arm A net -26.40%
- 2026-12-13T18:42:49 TOKEN arm A net -42.37%
- 2026-12-13T18:34:40 MARO arm A net +43.40%
- 2026-12-13T17:57:27 SERBS arm A net +90.27%
- 2026-12-13T17:41:48 Crocothy arm A net -41.71%
- 2026-12-13T17:33:00 Housecoin arm A net -47.31%
- 2026-12-13T17:14:31 UNKNOWN arm A net +41.27%

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`.

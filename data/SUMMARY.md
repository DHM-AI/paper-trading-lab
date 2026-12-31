# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-31T21:17:34Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $35.72 from $80.00 (-55.34%). Closed 128 (wins 7, losses 121), open 1. Realized PnL $-46.11. Fees $5.94.

Last run started 2026-12-21T12:57:21Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50805450739

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $34.43 | -13.93% | 35 | 3 | 32 | 1 |

Open paper positions:

- 2026-12-18T16:02:27Z nov5 USFF / SOL size $1.44

Recent closes:

- 2026-12-21T10:25:05Z nov5 BANTHROPIC / SOL pnl $-0.15 (-11.67%) stop -6% hit (-9.8%)
- 2026-12-21T07:46:45Z nov5 SPEPE / SOL pnl $0.12 (+9.73%) trailing stop (peak 28.6%, now 11.7%)
- 2026-12-21T06:24:36Z nov5 SOLC / SOL pnl $-0.26 (-20.90%) stop -6% hit (-19.0%)
- 2026-12-21T02:04:44Z nov5 Dariowa / SOL pnl $-0.16 (-12.84%) stop -6% hit (-11.0%)
- 2026-12-21T01:01:19Z nov5 SCLAUDE / SOL pnl $-0.33 (-25.69%) stop -6% hit (-23.8%)
- 2026-12-20T13:39:29Z nov5 OS / SOL pnl $-0.11 (-8.94%) stop -6% hit (-7.0%)
- 2026-12-20T12:20:30Z nov5 e/opt / SOL pnl $-0.16 (-12.09%) stop -6% hit (-10.2%)
- 2026-12-20T03:29:54Z nov5 Claudn't / SOL pnl $-0.29 (-22.39%) stop -6% hit (-20.5%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-21T09:40:55, ended 2026-12-21T09:39:05. Seen mints 2787. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50772058211

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 694 | 271 | 423 | -4.15% | $52.87 | -47.13% | 0 |
| B | 82 | 39 | 43 | +20.79% | $137.95 | +37.95% | 0 |

Recent exits:

- 2026-12-21T14:22:26 ADA arm A net +11.90%
- 2026-12-21T13:55:01 AUTON arm A net +17.55%
- 2026-12-21T13:24:30 MTRA arm A net -35.18%
- 2026-12-21T13:04:52 ROBODATA arm A net -100.00%
- 2026-12-21T13:04:52 Goonman arm A net -9.35%
- 2026-12-21T13:01:07 Patience arm A net +8.66%
- 2026-12-21T12:42:31 Pochi arm B net +22.38%
- 2026-12-21T12:36:43 ASSEMBLY arm A net -49.31%

## Trend

BTC, ETH, and SOL, each a third of a $100 paper book. Arm A holds a coin when the last completed Coinbase daily close is above its 200-day average, and holds cash otherwise. It decides once a day after 00:05 UTC. Arm B decides on Mondays and holds a coin when the 28-day return is above 0. Fills pay 0.6% per side. Equity is marked at the last completed close. An open coin has not paid the exit fee yet. The buy-and-hold book buys each coin once and does not sell.

Backtest 2022-01-01 to 2026-12-31, prices through 2026-12-30.

| Arm | CAGR | Max drawdown | Trades | End equity | Fees | B&H CAGR | B&H max drawdown | B&H end equity | B&H trades |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | +13.83% | -41.01% | 108 | $191.03 | $37.73 | -9.14% | -77.14% | $61.95 | 3 |
| B | +20.59% | -45.31% | 166 | $254.89 | $60.62 | -9.14% | -77.14% | $61.95 | 3 |

Live book decided 2026-12-31 using the close of 2026-12-30. Equity A $100.00, B $100.00, buy-and-hold $112.18. Trades A 0, B 0.

Positions A {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}. Positions B {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/53020118473

## Carry

Delta-neutral paper carry on BTC, ETH, and SOL. $100 notional per coin, long spot and short the perpetual, when the trailing 7-day realized funding annualized is above 10%. Flat again when it falls below 3%. Positive funding is credited to the short. Each entry and each exit pays 0.1% on the spot leg and 0.1% on the perp leg. The figure below replays every settlement the public history returned.

Source okx. History 2026-09-15T08:00:00Z to 2026-12-31T16:00:00Z (968 settlements). Equity $299.87 from $300.00 (pnl $-0.13). Funding $0.27. Fees $0.40. Trades 2.

| Coin | Settled ann. | Predicted ann. | 7-day ann. | In position | Equity | Funding | Fees | Trades |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| BTC | +10.95% | +10.95% | +3.59% | no | $99.87 | $0.27 | $0.40 | 2 |
| ETH | +4.86% | +4.99% | +2.52% | no | $100.00 | $0.00 | $0.00 | 0 |
| SOL | +10.95% | +10.95% | +3.89% | no | $100.00 | $0.00 | $0.00 | 0 |

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/52998730286

## Prediction markets

Read-only log of active BTC and ETH up/down markets on Polymarket (15-minute and 1-hour) and on Kalshi when the public API answers. Each minute records the best bid, ask, and mid, the time left, and the Coinbase spot. Two paper rules are scored after resolution on Polymarket, filled at the ask. The taker fee is shares times the market's feeSchedule rate times price times (1 minus price). Kalshi rows are logged and not scored.

Snapshots 218308. Markets found 6558.

Markets:

- polymarket BTC 15m Bitcoin Up or Down - December 16, 9:45AM-10:00AM ET
- polymarket BTC 15m Bitcoin Up or Down - December 16, 10:00AM-10:15AM ET
- polymarket BTC 1h Bitcoin Up or Down - December 16, 9:00AM-10:00AM ET
- polymarket BTC 1h Bitcoin Up or Down - December 16, 10:00AM-11:00AM ET
- polymarket ETH 15m Ethereum Up or Down - December 16, 9:45AM-10:00AM ET
- polymarket ETH 15m Ethereum Up or Down - December 16, 10:00AM-10:15AM ET
- polymarket ETH 1h Ethereum Up or Down - December 16, 9:00AM-10:00AM ET
- polymarket ETH 1h Ethereum Up or Down - December 16, 10:00AM-11:00AM ET
- kalshi BTC 15m BTC price up in next 15 mins?
- kalshi ETH 15m ETH price up in next 15 mins?
- polymarket BTC 15m Bitcoin Up or Down - December 16, 10:15AM-10:30AM ET
- polymarket BTC 1h Bitcoin Up or Down - December 16, 11:00AM-12:00PM ET
- and 6546 more

| Rule | Sample | Unresolved | Hit rate | Avg PnL per $1 |
| --- | ---: | ---: | ---: | ---: |
| Favorite, under 2 min, price above 0.85 | 1074 | 0 | +96.65% | -0.010915 |
| 5-min spot momentum, price below 0.60 | 1895 | 8 | +50.92% | -0.006034 |

Rate and exponent come from each Polymarket market's feeSchedule. BTC 15-minute markets were rate 0.05 on 2026-12-16 (1.25c per share at 50c). Other crypto up/down markets were rate 0.01. An older crypto schedule used rate 0.07, which is 1.75c per share at 50c. Kalshi quotes are logged and not scored.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/53023021090

## Stocks

Three $10,000 paper books on public Yahoo Finance daily bars. `rsi2_spy` buys SPY at the close when Wilder RSI(2) is below 10 and the close is above the 200-day average, and sells at the close when the close is above the 5-day average. `rsi2_3etf` runs the same rule on SPY, QQQ, and IWM, one third of equity per sleeve. `spy_bh` buys SPY once and holds. Indicators use split-adjusted Close. Marks use dividend-adjusted Adj Close. Each fill pays 5 bps. Idle cash earns the ^IRX T-bill yield. A completed daily bar is acted on once.

Last run 2026-12-31T03:53:18Z using the close of 2026-12-30. ^IRX 4.302999973297119.

| Arm | Start | Equity | Net | Trades | Wins | Losses | Fees | Positions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| rsi2_spy | $10,000.00 | $10,015.05 | +0.15% | 0 | 0 | 0 | $0.00 | {'SPY': 'cash'} |
| rsi2_3etf | $10,000.00 | $10,015.05 | +0.15% | 0 | 0 | 0 | $0.00 | {'SPY': 'cash', 'QQQ': 'cash', 'IWM': 'cash'} |
| spy_bh | $10,000.00 | $10,026.66 | +0.27% | 1 | 0 | 0 | $5.00 | {'SPY': 'long'} |

Latest RSI(2) readings:

- SPY close 729.6099853515625 RSI(2) 13.64 SMA200 738.0733993530273 SMA5 735.8260009765625 enter False exit False
- QQQ close 669.6300048828125 RSI(2) 12.94 SMA200 689.7109503173829 SMA5 676.2239990234375 enter False exit False
- IWM close 262.45001220703125 RSI(2) 5.83 SMA200 280.64665115356445 SMA5 266.21599731445315 enter False exit False

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/52896914680

## Options

One $100,000 paper book, `debit_rsi2`. The signal is Connors RSI(2) on the official SPY daily close: enter when RSI(2) is below 10 and the close is above the 200-day average, exit when the close is above the 5-day average. A post-close signal is queued and filled on the next run inside 9:45–15:45 America/New_York. The spread buys the SPY call nearest 0.50 delta and sells a higher-strike call nearest 0.30 delta, 20–45 DTE nearest 30. Fills pay the full quoted bid/ask plus $0.65 per contract per leg. Size is 5% of equity, or one contract if that debit is at most 10% of equity. Outside the window the job only marks, evaluates the close, and logs a preview.

Last run 2026-12-31T21:17:19Z using the close of 2026-12-31. Equity $100,000.00 from $100,000.00 (+0.00%). Cash $100,000.00. Trades 0 (wins 0, losses 0). Fees $0.00.

No open spread.

Preview 2027-01-29 (29 DTE) 726.0/739.0 debit 6.620000000000001 at spot 723.3800048828125.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/53039551965

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`, `data/trend/backtest.json`, `data/trend/state.json`, `data/carry/result.json`, `data/predmarket/snapshots.jsonl`, `data/predmarket/rules.json`, `data/stocks/stocks_state.json`, `data/stocks/stocks_log.jsonl`, `data/stocks/stocks_equity.csv`, `data/options/options_state.json`, `data/options/options_log.jsonl`, `data/options/options_equity.csv`.

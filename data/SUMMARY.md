# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-19T17:58:51Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $36.57 from $80.00 (-54.28%). Closed 116 (wins 6, losses 110), open 1. Realized PnL $-44.12. Fees $5.36.

Last run started 2026-12-19T14:02:38Z, ended n/a.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50496269228

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $35.27 | -11.81% | 23 | 2 | 21 | 1 |

Open paper positions:

- 2026-12-18T16:02:27Z nov5 USFF / SOL size $1.44

Recent closes:

- 2026-12-19T13:43:27Z nov5 RATTLE / SOL pnl $-0.18 (-13.64%) stop -6% hit (-11.8%)
- 2026-12-19T11:06:18Z nov5 SANTAMUS / SOL pnl $-0.16 (-11.66%) stop -6% hit (-9.8%)
- 2026-12-19T10:25:28Z nov5 CLAV / SOL pnl $-0.12 (-8.59%) stop -6% hit (-6.8%)
- 2026-12-19T03:01:31Z nov5 tip / SOL pnl $-0.17 (-12.57%) stop -6% hit (-10.8%)
- 2026-12-18T19:02:24Z nov5 SI / SOL pnl $-0.25 (-9.25%) stop -6% hit (-8.4%)
- 2026-12-18T16:13:18Z nov5 CHADMAS / SOL pnl $-0.44 (-31.92%) stop -6% hit (-30.3%)
- 2026-12-18T15:03:44Z nov5 ABTC / SOL pnl $-0.12 (-8.13%) stop -6% hit (-6.6%)
- 2026-12-18T14:44:29Z nov5 pixel / SOL pnl $-0.13 (-9.12%) stop -6% hit (-7.6%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-19T17:07:14, ended 2026-12-19T17:05:48. Seen mints 2489. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50515043619

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 529 | 203 | 326 | -4.40% | $59.68 | -40.32% | 0 |
| B | 61 | 30 | 31 | +27.70% | $137.57 | +37.57% | 0 |

Recent exits:

- 2026-12-19T16:46:43 SQUATTERCOIN arm A net +21.16%
- 2026-12-19T16:36:04 FIX6900 arm A net -5.84%
- 2026-12-19T16:09:51 ANY arm B net +25.43%
- 2026-12-19T15:25:06 NR arm A net +8.46%
- 2026-12-19T14:48:45 Banthropic arm A net -12.69%
- 2026-12-19T14:36:22 PQAI arm A net -8.79%
- 2026-12-19T14:30:52 BOB arm B net -23.43%
- 2026-12-19T14:17:37 PQAI arm A net +50.14%

## Trend

BTC, ETH, and SOL, each a third of a $100 paper book. Arm A holds a coin when the last completed Coinbase daily close is above its 200-day average, and holds cash otherwise. It decides once a day after 00:05 UTC. Arm B decides on Mondays and holds a coin when the 28-day return is above 0. Fills pay 0.6% per side. Equity is marked at the last completed close. An open coin has not paid the exit fee yet. The buy-and-hold book buys each coin once and does not sell.

Backtest 2022-01-01 to 2026-12-19, prices through 2026-12-18.

| Arm | CAGR | Max drawdown | Trades | End equity | Fees | B&H CAGR | B&H max drawdown | B&H end equity | B&H trades |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | +13.93% | -41.01% | 108 | $191.03 | $37.73 | -10.50% | -77.14% | $57.67 | 3 |
| B | +20.74% | -45.31% | 166 | $254.89 | $60.62 | -10.50% | -77.14% | $57.67 | 3 |

Live book decided 2026-12-19 using the close of 2026-12-18. Equity A $100.00, B $100.00, buy-and-hold $105.48. Trades A 0, B 0.

Positions A {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}. Positions B {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50492070025

## Carry

Delta-neutral paper carry on BTC, ETH, and SOL. $100 notional per coin, long spot and short the perpetual, when the trailing 7-day realized funding annualized is above 10%. Flat again when it falls below 3%. Positive funding is credited to the short. Each entry and each exit pays 0.1% on the spot leg and 0.1% on the perp leg. The figure below replays every settlement the public history returned.

Source okx. History 2026-09-15T08:00:00Z to 2026-12-19T08:00:00Z (857 settlements). Equity $299.87 from $300.00 (pnl $-0.13). Funding $0.27. Fees $0.40. Trades 2.

| Coin | Settled ann. | Predicted ann. | 7-day ann. | In position | Equity | Funding | Fees | Trades |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| BTC | +5.91% | +5.77% | +2.63% | no | $99.87 | $0.27 | $0.40 | 2 |
| ETH | +7.47% | +10.95% | +1.55% | no | $100.00 | $0.00 | $0.00 | 0 |
| SOL | +10.95% | +10.20% | +3.83% | no | $100.00 | $0.00 | $0.00 | 0 |

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50496722699

## Prediction markets

Read-only log of active BTC and ETH up/down markets on Polymarket (15-minute and 1-hour) and on Kalshi when the public API answers. Each minute records the best bid, ask, and mid, the time left, and the Coinbase spot. Two paper rules are scored after resolution on Polymarket, filled at the ask. The taker fee is shares times the market's feeSchedule rate times price times (1 minus price). Kalshi rows are logged and not scored.

Snapshots 44535. Markets found 1344.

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
- and 1332 more

| Rule | Sample | Unresolved | Hit rate | Avg PnL per $1 |
| --- | ---: | ---: | ---: | ---: |
| Favorite, under 2 min, price above 0.85 | 353 | 2 | +96.88% | -0.000177 |
| 5-min spot momentum, price below 0.60 | 736 | 2 | +49.46% | -0.035747 |

Rate and exponent come from each Polymarket market's feeSchedule. BTC 15-minute markets were rate 0.05 on 2026-12-16 (1.25c per share at 50c). Other crypto up/down markets were rate 0.01. An older crypto schedule used rate 0.07, which is 1.75c per share at 50c. Kalshi quotes are logged and not scored.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50487009224

## Stocks

Three $10,000 paper books on public Yahoo Finance daily bars. `rsi2_spy` buys SPY at the close when Wilder RSI(2) is below 10 and the close is above the 200-day average, and sells at the close when the close is above the 5-day average. `rsi2_3etf` runs the same rule on SPY, QQQ, and IWM, one third of equity per sleeve. `spy_bh` buys SPY once and holds. Indicators use split-adjusted Close. Marks use dividend-adjusted Adj Close. Each fill pays 5 bps. Idle cash earns the ^IRX T-bill yield. A completed daily bar is acted on once.

Last run 2026-12-19T17:58:22Z using the close of 2026-12-18. ^IRX 4.289999961853027.

| Arm | Start | Equity | Net | Trades | Wins | Losses | Fees | Positions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| rsi2_spy | $10,000.00 | $10,001.15 | +0.01% | 0 | 0 | 0 | $0.00 | {'SPY': 'cash'} |
| rsi2_3etf | $10,000.00 | $10,001.15 | +0.01% | 0 | 0 | 0 | $0.00 | {'SPY': 'cash', 'QQQ': 'cash', 'IWM': 'cash'} |
| spy_bh | $10,000.00 | $9,996.15 | -0.04% | 1 | 0 | 0 | $5.00 | {'SPY': 'long'} |

Latest RSI(2) readings:

- SPY close 727.3900146484375 RSI(2) 91.74 SMA200 735.8845495605469 SMA5 705.7360107421875 enter False exit True
- QQQ close 677.9000244140625 RSI(2) 94.70 SMA200 687.1411004638671 SMA5 648.51201171875 enter False exit True
- IWM close 266.80999755859375 RSI(2) 86.66 SMA200 280.09360130310057 SMA5 261.5520080566406 enter False exit True

## Options

One $100,000 paper book, `debit_rsi2`. The signal is Connors RSI(2) on the official SPY daily close: enter when RSI(2) is below 10 and the close is above the 200-day average, exit when the close is above the 5-day average. A post-close signal is queued and filled on the next run inside 9:45–15:45 America/New_York. The spread buys the SPY call nearest 0.50 delta and sells a higher-strike call nearest 0.30 delta, 20–45 DTE nearest 30. Fills pay the full quoted bid/ask plus $0.65 per contract per leg. Size is 5% of equity, or one contract if that debit is at most 10% of equity. Outside the window the job only marks, evaluates the close, and logs a preview.

Last run 2026-12-19T17:58:44Z using the close of 2026-12-18. Equity $100,000.00 from $100,000.00 (+0.00%). Cash $100,000.00. Trades 0 (wins 0, losses 0). Fees $0.00.

No open spread.

Preview 2027-01-15 (27 DTE) 730.0/743.0 debit 6.420000000000001 at spot 727.3900146484375.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50520394957

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`, `data/trend/backtest.json`, `data/trend/state.json`, `data/carry/result.json`, `data/predmarket/snapshots.jsonl`, `data/predmarket/rules.json`, `data/stocks/stocks_state.json`, `data/stocks/stocks_log.jsonl`, `data/stocks/stocks_equity.csv`, `data/options/options_state.json`, `data/options/options_log.jsonl`, `data/options/options_equity.csv`.

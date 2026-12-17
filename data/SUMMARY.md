# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-17T20:14:10Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $37.45 from $80.00 (-53.19%). Closed 108 (wins 6, losses 102), open 0. Realized PnL $-42.55. Fees $4.98.

Last run started 2026-12-17T14:22:32Z, ended 2026-12-17T20:13:48Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50074597276

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $36.15 | -9.63% | 15 | 2 | 13 | 0 |

Recent closes:

- 2026-12-17T00:55:53Z nov5 ULTIMA / SOL pnl $-1.57 (-102.86%) stop -6% hit (-101.4%)
- 2026-12-16T23:10:53Z nov5 BROKBTC / SOL pnl $-0.13 (-9.01%) stop -6% hit (-7.5%)
- 2026-12-16T20:57:06Z nov5 PUMPDOG / SOL pnl $-0.38 (-26.12%) stop -6% hit (-24.6%)
- 2026-12-16T08:59:37Z nov5 Achi / SOL pnl $-0.20 (-13.01%) stop -6% hit (-11.5%)
- 2026-12-16T00:54:19Z nov5 BitBalls / SOL pnl $-0.12 (-7.89%) stop -6% hit (-6.4%)
- 2026-12-15T22:59:10Z nov5 Anthropig / SOL pnl $-0.19 (-12.41%) stop -6% hit (-11.0%)
- 2026-12-15T21:51:50Z nov5 DMR / SOL pnl $0.23 (+7.40%) trailing stop (peak 16.0%, now 8.1%)
- 2026-12-15T15:41:32Z nov5 LAST / SOL pnl $-0.13 (-8.52%) stop -6% hit (-7.1%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-17T18:53:44, ended 2026-12-17T18:52:41. Seen mints 2101. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50131313477

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 352 | 139 | 213 | -3.44% | $76.00 | -24.00% | 0 |
| B | 37 | 19 | 18 | +23.75% | $118.12 | +18.12% | 0 |

Recent exits:

- 2026-12-17T19:52:11 Nikumaru arm B net -44.66%
- 2026-12-17T19:42:51 NEKO arm A net -85.39%
- 2026-12-17T19:35:15 NEMOCHONK arm B net -29.50%
- 2026-12-17T19:06:21 AssCoin arm A net -38.30%
- 2026-12-17T19:04:37 AssCoin arm A net +97.68%
- 2026-12-17T18:36:55 Sol arm A net -39.47%
- 2026-12-17T18:30:23 Dog arm A net +15.12%
- 2026-12-17T18:27:38 DMM arm A net +56.02%

## Trend

BTC, ETH, and SOL, each a third of a $100 paper book. Arm A holds a coin when the last completed Coinbase daily close is above its 200-day average, and holds cash otherwise. It decides once a day after 00:05 UTC. Arm B decides on Mondays and holds a coin when the 28-day return is above 0. Fills pay 0.6% per side. Equity is marked at the last completed close. An open coin has not paid the exit fee yet. The buy-and-hold book buys each coin once and does not sell.

Backtest 2022-01-01 to 2026-12-17, prices through 2026-12-16.

| Arm | CAGR | Max drawdown | Trades | End equity | Fees | B&H CAGR | B&H max drawdown | B&H end equity | B&H trades |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | +13.94% | -41.01% | 108 | $191.03 | $37.73 | -11.57% | -77.14% | $54.34 | 3 |
| B | +20.77% | -45.31% | 166 | $254.89 | $60.62 | -11.57% | -77.14% | $54.34 | 3 |

Live book decided 2026-12-17 using the close of 2026-12-16. Equity A $100.00, B $100.00, buy-and-hold $98.31. Trades A 0, B 0.

Positions A {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}. Positions B {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50111093707

## Carry

Delta-neutral paper carry on BTC, ETH, and SOL. $100 notional per coin, long spot and short the perpetual, when the trailing 7-day realized funding annualized is above 10%. Flat again when it falls below 3%. Positive funding is credited to the short. Each entry and each exit pays 0.1% on the spot leg and 0.1% on the perp leg. The figure below replays every settlement the public history returned.

Source okx. History 2026-09-15T08:00:00Z to 2026-12-17T16:00:00Z (842 settlements). Equity $299.87 from $300.00 (pnl $-0.13). Funding $0.27. Fees $0.40. Trades 2.

| Coin | Settled ann. | Predicted ann. | 7-day ann. | In position | Equity | Funding | Fees | Trades |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| BTC | +6.46% | +6.29% | +1.38% | no | $99.87 | $0.27 | $0.40 | 2 |
| ETH | +10.95% | +10.95% | +1.38% | no | $100.00 | $0.00 | $0.00 | 0 |
| SOL | +8.30% | +8.43% | +2.91% | no | $100.00 | $0.00 | $0.00 | 0 |

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50101724513

## Prediction markets

Read-only log of active BTC and ETH up/down markets on Polymarket (15-minute and 1-hour) and on Kalshi when the public API answers. Each minute records the best bid, ask, and mid, the time left, and the Coinbase spot. Two paper rules are scored after resolution on Polymarket, filled at the ask. The taker fee is shares times the market's feeSchedule rate times price times (1 minus price). Kalshi rows are logged and not scored.

Snapshots 16950. Markets found 516.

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
- and 504 more

| Rule | Sample | Unresolved | Hit rate | Avg PnL per $1 |
| --- | ---: | ---: | ---: | ---: |
| Favorite, under 2 min, price above 0.85 | 107 | 0 | +96.26% | -0.007464 |
| 5-min spot momentum, price below 0.60 | 286 | 8 | +45.45% | -0.111956 |

Rate and exponent come from each Polymarket market's feeSchedule. BTC 15-minute markets were rate 0.05 on 2026-12-16 (1.25c per share at 50c). Other crypto up/down markets were rate 0.01. An older crypto schedule used rate 0.07, which is 1.75c per share at 50c. Kalshi quotes are logged and not scored.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50142531985

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`, `data/trend/backtest.json`, `data/trend/state.json`, `data/carry/result.json`, `data/predmarket/snapshots.jsonl`, `data/predmarket/rules.json`.

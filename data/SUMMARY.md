# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-19T08:08:42Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $36.83 from $80.00 (-53.96%). Closed 113 (wins 6, losses 107), open 1. Realized PnL $-43.66. Fees $5.21.

Last run started 2026-12-19T02:17:56Z, ended 2026-12-19T08:08:40Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50430628003

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $35.53 | -11.16% | 20 | 2 | 18 | 1 |

Open paper positions:

- 2026-12-18T16:02:27Z nov5 USFF / SOL size $1.44

Recent closes:

- 2026-12-19T03:01:31Z nov5 tip / SOL pnl $-0.17 (-12.57%) stop -6% hit (-10.8%)
- 2026-12-18T19:02:24Z nov5 SI / SOL pnl $-0.25 (-9.25%) stop -6% hit (-8.4%)
- 2026-12-18T16:13:18Z nov5 CHADMAS / SOL pnl $-0.44 (-31.92%) stop -6% hit (-30.3%)
- 2026-12-18T15:03:44Z nov5 ABTC / SOL pnl $-0.12 (-8.13%) stop -6% hit (-6.6%)
- 2026-12-18T14:44:29Z nov5 pixel / SOL pnl $-0.13 (-9.12%) stop -6% hit (-7.6%)
- 2026-12-17T00:55:53Z nov5 ULTIMA / SOL pnl $-1.57 (-102.86%) stop -6% hit (-101.4%)
- 2026-12-16T23:10:53Z nov5 BROKBTC / SOL pnl $-0.13 (-9.01%) stop -6% hit (-7.5%)
- 2026-12-16T20:57:06Z nov5 PUMPDOG / SOL pnl $-0.38 (-26.12%) stop -6% hit (-24.6%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-19T05:34:15, ended 2026-12-19T05:33:12. Seen mints 2427. Open holds 0.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50449477955

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 507 | 193 | 314 | -5.13% | $56.55 | -43.45% | 0 |
| B | 58 | 28 | 30 | +28.19% | $136.10 | +36.10% | 0 |

Recent exits:

- 2026-12-19T07:53:05 Q48 arm A net +17.91%
- 2026-12-19T07:15:45 TOGI arm A net -13.84%
- 2026-12-19T06:37:03 CLAV arm B net +69.94%
- 2026-12-19T06:27:42 CATEMAS arm A net -72.03%
- 2026-12-19T06:00:39 kling4.5 arm A net +15.72%
- 2026-12-19T05:59:37 ABCDEFGHIJKLMNOPQRSTUVWXYZ arm A net +35.74%
- 2026-12-19T05:42:35 ABCDEFGHIJKLMNOPQRSTUVWXYZ arm A net +60.37%
- 2026-12-19T05:40:52 ABCDEFGHIJ arm A net -62.51%

## Trend

BTC, ETH, and SOL, each a third of a $100 paper book. Arm A holds a coin when the last completed Coinbase daily close is above its 200-day average, and holds cash otherwise. It decides once a day after 00:05 UTC. Arm B decides on Mondays and holds a coin when the 28-day return is above 0. Fills pay 0.6% per side. Equity is marked at the last completed close. An open coin has not paid the exit fee yet. The buy-and-hold book buys each coin once and does not sell.

Backtest 2022-01-01 to 2026-12-19, prices through 2026-12-18.

| Arm | CAGR | Max drawdown | Trades | End equity | Fees | B&H CAGR | B&H max drawdown | B&H end equity | B&H trades |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | +13.93% | -41.01% | 108 | $191.03 | $37.73 | -10.50% | -77.14% | $57.67 | 3 |
| B | +20.74% | -45.31% | 166 | $254.89 | $60.62 | -10.50% | -77.14% | $57.67 | 3 |

Live book decided 2026-12-19 using the close of 2026-12-18. Equity A $100.00, B $100.00, buy-and-hold $105.48. Trades A 0, B 0.

Positions A {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}. Positions B {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50453564570

## Carry

Delta-neutral paper carry on BTC, ETH, and SOL. $100 notional per coin, long spot and short the perpetual, when the trailing 7-day realized funding annualized is above 10%. Flat again when it falls below 3%. Positive funding is credited to the short. Each entry and each exit pays 0.1% on the spot leg and 0.1% on the perp leg. The figure below replays every settlement the public history returned.

Source okx. History 2026-09-15T08:00:00Z to 2026-12-19T00:00:00Z (854 settlements). Equity $299.87 from $300.00 (pnl $-0.13). Funding $0.27. Fees $0.40. Trades 2.

| Coin | Settled ann. | Predicted ann. | 7-day ann. | In position | Equity | Funding | Fees | Trades |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| BTC | +6.16% | +5.93% | +2.03% | no | $99.87 | $0.27 | $0.40 | 2 |
| ETH | +2.66% | +7.60% | +1.27% | no | $100.00 | $0.00 | $0.00 | 0 |
| SOL | +10.46% | +10.95% | +3.78% | no | $100.00 | $0.00 | $0.00 | 0 |

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50461879324

## Prediction markets

Read-only log of active BTC and ETH up/down markets on Polymarket (15-minute and 1-hour) and on Kalshi when the public API answers. Each minute records the best bid, ask, and mid, the time left, and the Coinbase spot. Two paper rules are scored after resolution on Polymarket, filled at the ask. The taker fee is shares times the market's feeSchedule rate times price times (1 minus price). Kalshi rows are logged and not scored.

Snapshots 38530. Markets found 1164.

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
- and 1152 more

| Rule | Sample | Unresolved | Hit rate | Avg PnL per $1 |
| --- | ---: | ---: | ---: | ---: |
| Favorite, under 2 min, price above 0.85 | 284 | 1 | +96.13% | -0.006636 |
| 5-min spot momentum, price below 0.60 | 646 | 8 | +48.30% | -0.057508 |

Rate and exponent come from each Polymarket market's feeSchedule. BTC 15-minute markets were rate 0.05 on 2026-12-16 (1.25c per share at 50c). Other crypto up/down markets were rate 0.01. An older crypto schedule used rate 0.07, which is 1.75c per share at 50c. Kalshi quotes are logged and not scored.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50448516525

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`, `data/trend/backtest.json`, `data/trend/state.json`, `data/carry/result.json`, `data/predmarket/snapshots.jsonl`, `data/predmarket/rules.json`.

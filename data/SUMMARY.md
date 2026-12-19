# Paper trading summary

Paper only. These numbers are simulated fills from public prices. No order was sent, no wallet was used, and nothing here is a recommendation to trade.

Generated 2026-12-19T02:17:04Z UTC.

## Corki

Two books share one SQLite file. Equity is cash plus the last marked value of open paper positions. Net % is equity versus that book's starting cash. When the timer ends, open positions stay in the database and the next run continues them.

Combined equity $36.85 from $80.00 (-53.94%). Closed 112 (wins 6, losses 106), open 1. Realized PnL $-43.49. Fees $5.16.

Last run started 2026-12-18T20:26:29Z, ended 2026-12-19T02:16:50Z.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50381468803

| Book | Start | Equity | Net | Closed | Wins | Losses | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dec12 | $40.00 | $1.30 | -96.76% | 93 | 4 | 89 | 0 |
| nov5 | $40.00 | $35.55 | -11.11% | 19 | 2 | 17 | 1 |

Open paper positions:

- 2026-12-18T16:02:27Z nov5 USFF / SOL size $1.44

Recent closes:

- 2026-12-18T19:02:24Z nov5 SI / SOL pnl $-0.25 (-9.25%) stop -6% hit (-8.4%)
- 2026-12-18T16:13:18Z nov5 CHADMAS / SOL pnl $-0.44 (-31.92%) stop -6% hit (-30.3%)
- 2026-12-18T15:03:44Z nov5 ABTC / SOL pnl $-0.12 (-8.13%) stop -6% hit (-6.6%)
- 2026-12-18T14:44:29Z nov5 pixel / SOL pnl $-0.13 (-9.12%) stop -6% hit (-7.6%)
- 2026-12-17T00:55:53Z nov5 ULTIMA / SOL pnl $-1.57 (-102.86%) stop -6% hit (-101.4%)
- 2026-12-16T23:10:53Z nov5 BROKBTC / SOL pnl $-0.13 (-9.01%) stop -6% hit (-7.5%)
- 2026-12-16T20:57:06Z nov5 PUMPDOG / SOL pnl $-0.38 (-26.12%) stop -6% hit (-24.6%)
- 2026-12-16T08:59:37Z nov5 Achi / SOL pnl $-0.20 (-13.01%) stop -6% hit (-11.5%)

## Memecoin graduation

Arm A is every graduation the Jupiter lists showed. Arm B keeps only those with 5-minute buy volume / sell volume above 1.5. Each arm is its own $100 paper book, and each closed trade risks 2% of that book's equity (the backtest fraction). Mean net is the average logged return after the 1.5% round-trip cost. `late_exit` means the 5-minute timer elapsed while this process was not running, so that fill is not a clean 5-minute test.

Last run started 2026-12-18T23:47:54, ended 2026-12-18T23:47:00. Seen mints 2367. Open holds 1.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50413014633

| Arm | Trades | Wins | Losses | Mean net | Equity | Net | Late exits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 486 | 185 | 301 | -5.15% | $57.71 | -42.29% | 0 |
| B | 55 | 26 | 29 | +27.46% | $132.77 | +32.77% | 0 |

Recent exits:

- 2026-12-19T01:41:45 RATTLESNAKE arm A net -30.76%
- 2026-12-19T01:35:33 SC arm B net +66.25%
- 2026-12-19T01:22:46 Clavicular arm A net -8.10%
- 2026-12-19T01:18:58 Sumida arm A net +45.20%
- 2026-12-19T01:10:56 Tuffy arm A net -60.02%
- 2026-12-19T01:04:21 NEURON arm A net -82.80%
- 2026-12-19T00:53:18 ORICA arm B net -73.80%
- 2026-12-19T00:44:56 Shonen arm A net -37.51%

## Trend

BTC, ETH, and SOL, each a third of a $100 paper book. Arm A holds a coin when the last completed Coinbase daily close is above its 200-day average, and holds cash otherwise. It decides once a day after 00:05 UTC. Arm B decides on Mondays and holds a coin when the 28-day return is above 0. Fills pay 0.6% per side. Equity is marked at the last completed close. An open coin has not paid the exit fee yet. The buy-and-hold book buys each coin once and does not sell.

Backtest 2022-01-01 to 2026-12-19, prices through 2026-12-18.

| Arm | CAGR | Max drawdown | Trades | End equity | Fees | B&H CAGR | B&H max drawdown | B&H end equity | B&H trades |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | +13.93% | -41.01% | 108 | $191.03 | $37.73 | -10.50% | -77.14% | $57.67 | 3 |
| B | +20.74% | -45.31% | 166 | $254.89 | $60.62 | -10.50% | -77.14% | $57.67 | 3 |

Live book decided 2026-12-19 using the close of 2026-12-18. Equity A $100.00, B $100.00, buy-and-hold $105.48. Trades A 0, B 0.

Positions A {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}. Positions B {'BTC': 'cash', 'ETH': 'cash', 'SOL': 'cash'}.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50419009432

## Carry

Delta-neutral paper carry on BTC, ETH, and SOL. $100 notional per coin, long spot and short the perpetual, when the trailing 7-day realized funding annualized is above 10%. Flat again when it falls below 3%. Positive funding is credited to the short. Each entry and each exit pays 0.1% on the spot leg and 0.1% on the perp leg. The figure below replays every settlement the public history returned.

Source okx. History 2026-09-15T08:00:00Z to 2026-12-19T00:00:00Z (854 settlements). Equity $299.87 from $300.00 (pnl $-0.13). Funding $0.27. Fees $0.40. Trades 2.

| Coin | Settled ann. | Predicted ann. | 7-day ann. | In position | Equity | Funding | Fees | Trades |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| BTC | +6.16% | +6.88% | +2.03% | no | $99.87 | $0.27 | $0.40 | 2 |
| ETH | +2.66% | +9.14% | +1.27% | no | $100.00 | $0.00 | $0.00 | 0 |
| SOL | +10.46% | +10.95% | +3.78% | no | $100.00 | $0.00 | $0.00 | 0 |

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50429401654

## Prediction markets

Read-only log of active BTC and ETH up/down markets on Polymarket (15-minute and 1-hour) and on Kalshi when the public API answers. Each minute records the best bid, ask, and mid, the time left, and the Coinbase spot. Two paper rules are scored after resolution on Polymarket, filled at the ask. The taker fee is shares times the market's feeSchedule rate times price times (1 minus price). Kalshi rows are logged and not scored.

Snapshots 35066. Markets found 1062.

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
- and 1050 more

| Rule | Sample | Unresolved | Hit rate | Avg PnL per $1 |
| --- | ---: | ---: | ---: | ---: |
| Favorite, under 2 min, price above 0.85 | 258 | 0 | +95.74% | -0.012083 |
| 5-min spot momentum, price below 0.60 | 590 | 8 | +48.98% | -0.043936 |

Rate and exponent come from each Polymarket market's feeSchedule. BTC 15-minute markets were rate 0.05 on 2026-12-16 (1.25c per share at 50c). Other crypto up/down markets were rate 0.01. An older crypto schedule used rate 0.07, which is 1.75c per share at 50c. Kalshi quotes are logged and not scored.

Latest Actions run: https://github.com/DHM-AI/paper-trading-lab/actions/runs/50398404809

Files on this branch: `data/corki/paper.db`, `data/corki/bot.log`, `data/memecoin/live_paper_log.jsonl`, `data/memecoin/seen.json`, `data/memecoin/bot.log`, `data/trend/backtest.json`, `data/trend/state.json`, `data/carry/result.json`, `data/predmarket/snapshots.jsonl`, `data/predmarket/rules.json`.

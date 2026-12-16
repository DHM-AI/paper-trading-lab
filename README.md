# Paper trading lab

Five paper books run on GitHub Actions. They do not place orders, hold a wallet, sign anything, or use an API key. Prices come from public endpoints that do not need a key: Jupiter's lite API, GeckoTerminal, RugCheck, the public Solana RPC, Coinbase Exchange candles, OKX funding history (Binance or Bybit if OKX does not answer), and the Polymarket and Kalshi public market APIs. Nothing in this repo is a recommendation to trade.

The machines these bots used to run on would sleep, which froze the paper books and made the results useless. Here each bot is a workflow that runs for just under six hours, writes its state to the `data` branch, and the next run picks that state up. GitHub's job limit is six hours, so a run stops itself around 5h50m (Corki) or 5h45m plus the last 5-minute holds (memecoin graduation) and the following cron starts the next one. There is a gap of about ten minutes between runs, plus whatever delay GitHub adds to the schedule.

## Where the results are

State is committed to the **`data` branch**, not `main`. `main` only has the code.

After the first run, read:

- [data/SUMMARY.md](https://github.com/DHM-AI/paper-trading-lab/blob/data/data/SUMMARY.md) for the human summary (equity, trades, wins, losses, net %, last run)
- [data/summary.json](https://github.com/DHM-AI/paper-trading-lab/blob/data/data/summary.json) for the same numbers in JSON
- `data/corki/paper.db` for the Corki SQLite file (tables `runs`, `tokens`, `snapshots`, `decisions`, `trades`, `equity`)
- `data/corki/bot.log` for the Corki text log
- `data/memecoin/live_paper_log.jsonl` for every graduation entry and exit
- `data/memecoin/seen.json` for mints already considered
- `data/memecoin/bot.log` for the graduation text log
- `data/trend/backtest.json` for the 2022-01-01 daily trend backtest, and `data/trend/state.json` for the live $100 book
- `data/carry/result.json` for current annualized funding and the replay of the public funding history
- `data/predmarket/snapshots.jsonl` for each minute of up/down books, and `data/predmarket/rules.json` for the two paper rules

`SUMMARY.md` is rewritten at every checkpoint (about every 30 minutes for the long jobs, and at the end of every short job) and again when the job exits.

### Corki equity

Corki runs two books from the same feed. Starting cash and rules are in [bots/corki/config.json](bots/corki/config.json) and are not overridden here.

| Book | Start | What it trades |
| --- | ---: | --- |
| dec12 | $40 | New SOL pools, age 2–60 minutes, score above 65, one position, 75% of cash, stop −14%, trail 15 points after +20%, 20-minute time stop |
| nov5 | $40 | Trending pools, age 30 minutes–72 hours, mcap $300k–$20M, score at least 70, 8% of cash, up to 5 positions, stop −6%, trail 6 points after +12%, no time stop |

Equity is cash plus the last marked value of open paper positions. Net % is that equity divided by the book's starting cash. Wins are closed trades with a positive PnL. When the timer ends, open positions stay in `paper.db`. The next job restores cash, those positions (including the peak used by the trailing stop), and the per-coin cooldowns. `--flatten-at-end` is the single-session switch that sells everything when the timer ends.

`python3 bots/corki/report.py` prints one session (the latest `runs` row) after you have a local `bots/corki/data/paper.db`. `replay.py` replays gate signals against GeckoTerminal 1-minute candles. That is a separate audit, not the live paper book.

### Memecoin graduation equity

The live rule is in [bots/memecoin_graduation/live_paper.py](bots/memecoin_graduation/live_paper.py): first time a graduated mint shows up on Jupiter's recent/top lists, buy the paper print, sell five minutes later, charge 1.5% round trip. A missing exit price is booked as a total loss. Arm A keeps every graduation. Arm B keeps the trade only when 5-minute buy volume / sell volume is above 1.5.

The live script records a return, not a dollar size. The summary turns that into a $100 book per arm, risking 2% of equity on each closed trade, which is the fraction used in the backtest. Mean net % is the average logged return. Read [bots/memecoin_graduation/README.md](bots/memecoin_graduation/README.md) before treating Arm B as an edge: on the historical test it was one positive cell out of 49, and the median trade was negative.

Exits more than 90 seconds late are flagged `late_exit`. That happens when a job died during the five-minute hold. Those rows are still in the log, and they are not a clean five-minute fill.

### Trend

[bots/trend](bots/trend) paper-trades BTC, ETH, and SOL on Coinbase daily candles. Each coin is a third of a $100 book. Arm A holds the coin when the last completed close is above its 200-day average. Arm B, on Mondays, holds the coin when the 28-day return is above 0. Otherwise the sleeve is cash. A trade pays 0.6% per side. The same script writes the backtest from 2022-01-01 through the latest completed day, with CAGR, max drawdown, trade count, and a buy-and-hold sleeve. The workflow is hourly and the book acts once per UTC day, after 00:05. A later hour the same day catches a missed run.

### Carry

[bots/carry](bots/carry) watches public perpetual funding for BTC, ETH, and SOL. It prefers OKX. If that host does not answer, it tries Binance USDM futures and then Bybit. The paper rule is long $100 of spot and short $100 of perp when the trailing 7-day realized funding, annualized, is above 10%, and flat when it falls below 3%. Positive funding is credited to the short. Entering or leaving pays 0.1% on each leg. Each run logs the latest annualized rate and replays every settlement the venue still serves.

### Prediction markets

[bots/predmarket](bots/predmarket) logs active 15-minute and 1-hour BTC and ETH up/down markets on Polymarket, and Kalshi's public 15-minute markets when that API answers without a key. Once a minute it records the best bid, ask, and mid, the time left, and the Coinbase spot. After a market resolves it stores the outcome. Two rules are then scored on the Polymarket rows, filled at the ask, with that market's taker fee (`shares * rate * price * (1 - price)` from `feeSchedule`). One buys the side priced above 0.85 with under two minutes left. The other buys the side the last five minutes of Coinbase spot favors when that side is priced below 0.60. Kalshi quotes are logged and not scored. The job runs about 5h45m and then queues the next one, same as the memecoin job.

## How a run stays under six hours

| Workflow | Backup cron (UTC) | Default length | Concurrency group |
| --- | --- | --- | --- |
| [Corki paper](.github/workflows/corki.yml) | minute 17, every 6 hours | 350 min | `corki-paper` |
| [Memecoin graduation paper](.github/workflows/memecoin.yml) | minute 17, every 6 hours | 345 min scan, then up to 5 min to finish holds | `memecoin-paper` |
| [Trend paper](.github/workflows/trend.yml) | minute 17, every hour | one daily decision, a few minutes | `trend-paper` |
| [Carry paper](.github/workflows/carry.yml) | minute 17, every hour | one funding pass, a few minutes | `carry-paper` |
| [Prediction market paper](.github/workflows/predmarket.yml) | minute 17, every 6 hours | 345 min | `predmarket-paper` |

The cron is only a backup for the three long jobs. GitHub created no `schedule` runs for the first copy of the Corki and memecoin workflows. Those two, and the prediction-market logger, ask GitHub to queue the next run when the paper step finishes a normal session, or any session that lasted at least 30 minutes. That request uses the job's `GITHUB_TOKEN` (`actions: write`). A commit made with that token, including every commit on the `data` branch, does not start `on.push` workflows, so the paper books cannot loop by saving state. The concurrency group holds the queued run until the current one exits. Trend and carry are short hourly jobs. They do not queue a follow-up, because a dispatch at the end would start the next pass immediately.

Pushing a change to a workflow file on `main` also starts that bot. The Actions button can start one too. The minutes field on the long jobs is capped so a manual run stays under the 6-hour job limit. `cancel-in-progress` is false.

The jobs request `contents: write` and push checkpoints to `data` with the built-in `GITHUB_TOKEN`.

## Run a short copy locally

```bash
pip install -r bots/corki/requirements.txt
python3 bots/corki/bot.py --minutes 5
python3 bots/memecoin_graduation/live_paper.py --minutes 5
python3 bots/trend/backtest.py
python3 bots/trend/live_paper.py
python3 bots/carry/live_paper.py
python3 bots/predmarket/live_paper.py --minutes 2
python3 -m unittest discover -s tests -v
```

Local `data/` directories are gitignored. To publish them the way Actions does, `scripts/sync_data_branch.sh` restores and commits the `data` branch. The historical graduation backtest needs `memelaunch_v1.csv.gz`, which is not in this repo; the live bot does not use it.

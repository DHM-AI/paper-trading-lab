# Paper trading lab

Two bots paper-trade Solana memecoins on GitHub Actions. They do not place orders, hold a wallet, or use an API key. Prices and pool data come from public endpoints that do not need a key: Jupiter's lite API, GeckoTerminal, RugCheck, and the public Solana RPC. Nothing in this repo is a recommendation to trade.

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

`SUMMARY.md` is rewritten at every checkpoint (about every 30 minutes) and again when the job exits.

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

## How a run stays under six hours

| Workflow | Backup cron (UTC) | Default length | Concurrency group |
| --- | --- | --- | --- |
| [Corki paper](.github/workflows/corki.yml) | minute 17, every 6 hours | 350 min | `corki-paper` |
| [Memecoin graduation paper](.github/workflows/memecoin.yml) | minute 17, every 6 hours | 345 min scan, then up to 5 min to finish holds | `memecoin-paper` |

The cron is only a backup. GitHub created no `schedule` runs for the first copy of these workflows. Each job asks GitHub to queue the next run when the paper step finishes a normal session, or any session that lasted at least 30 minutes. That request uses the job's `GITHUB_TOKEN` (`actions: write`). A commit made with that token, including every commit on the `data` branch, does not start `on.push` workflows, so the paper books cannot loop by saving state. The concurrency group holds the queued run until the current one exits.

Pushing a change to a workflow file on `main` also starts that bot. The Actions button can start one too. The minutes field is capped so a manual run stays under the 6-hour job limit. `cancel-in-progress` is false.

Both jobs request `contents: write` and push checkpoints to `data` with the built-in `GITHUB_TOKEN`.

## Run a short copy locally

```bash
pip install -r bots/corki/requirements.txt
python3 bots/corki/bot.py --minutes 5
python3 bots/memecoin_graduation/live_paper.py --minutes 5
```

Local `data/` directories are gitignored. To publish them the way Actions does, `scripts/sync_data_branch.sh` restores and commits the `data` branch. The historical graduation backtest needs `memelaunch_v1.csv.gz`, which is not in this repo; the live bot does not use it.

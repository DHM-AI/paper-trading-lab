# Memecoin post-graduation rules (pump.fun / Solana)

Paper only. No wallet, no orders, no API keys.

Data: tekun/memelaunch v1 (5,417 graduations, Oct 16 to Nov 30, 2026; 5,193 usable). Entry = first price seen (~30 s after graduation).
Exits: 5 m / 15 m / 1 h time exits, or take-profit +20/50/100/200% else exit at 1 h (exact from the first-hour max; no stop).
Costs 1.5% round trip (stress 3%). Filters chosen on the first 60% (Oct 16 to Nov 7) and tested on the last 40% (Nov 7 to 30).

The historical file is not in this repo. Put `memelaunch_v1.csv.gz` at `data/memelaunch_v1.csv.gz` (or set `MEMELAUNCH_CSV`) and run:

```bash
pip install -r requirements-backtest.txt
python3 backtest.py
```

Key test-set results (mean net per trade, win rate, n):

- Buy every graduation: 5 m -0.85% (41.9%, n=1,934); 15 m -12.8%; 1 h -34.2% (15.7% win); TP+50% -21.4%; TP+100% -25.7%
- Corki-style safety gates (mint/freeze off, top holders <30%, liq >= $10k): 5 m -2.2%; 1 h -17.3%; TP+50% -19.3%. The gates cut losses but are still negative.
- Best rule on train: buy/sell volume ratio over the prior 5 min > 1.5, exit at 5 min. Train +5.4% (n=230); **test +9.6% mean, median -1.1%, 49.2% win, n=183**; stress +8.0%; bankroll at 2% per trade +40% on the test set. This is 1 hit out of 49 filter/exit combinations, the mean is driven by a few big winners (the median is negative), and price data comes from the Jupiter API at 20 s sampling. Fills in a crashing pool can be much worse. Treat it as a hypothesis, not an edge.
- 1-hour holds and every take-profit rule lost on both train and test for every filter. 15-minute results were mixed (negative on train, some positive on test).

Live paper forward test: `live_paper.py` can run on GitHub Actions for about 5h45m and appends to `live_paper_log.jsonl` on the `data` branch. The workflow is paused and starts only from a manual `workflow_dispatch`.

- Arm A = every graduation the feed showed.
- Arm B = 5-minute buy volume / sell volume > 1.5.
- Entry is the first time the mint shows up with `graduatedAt` within 10 minutes. Exit is 5 minutes later. Round-trip cost is 1.5%. A missing exit price is booked as a total loss.
- It only sees graduations that show up in Jupiter's top, trending, or recent lists, so coverage is partial.
- The seen set and any hold that has not exited yet are restored on the next run. An exit more than 90 seconds after the 5-minute mark is marked `late_exit` (the process was not awake at the 5-minute point, so that fill is not a clean 5-minute test).

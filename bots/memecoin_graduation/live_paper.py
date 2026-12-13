#!/usr/bin/env python3
"""Live PAPER forward test of the only memecoin rule that was positive in both backtest splits:
  buy at first sight after pump.fun/launchpad graduation (age <= 120 s), exit after 5 minutes.
  Arm A = all graduations seen; Arm B = only if 5m buy volume / sell volume > 1.5.
No wallet, no keys, no transactions. Prices from Jupiter public price API. Cost 1.5% round trip applied.
Usage: python3 live_paper.py <minutes>
       python3 live_paper.py --minutes <minutes>
State (log + seen set) is stored next to this file under data/ so a later process can resume it."""
import argparse, json, os, signal, subprocess, time, sys, urllib.request, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "live_paper_log.jsonl")
SEEN_PATH = os.path.join(HERE, "data", "seen.json")
H = {"User-Agent": "paper-test/1.0"}

def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=15) as r:
        return json.load(r)

def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

def log_event(o, path=OUT):
    o = dict(o)
    o["logged_at"] = dt.datetime.now().isoformat(timespec="seconds")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(o) + "\n")
        f.flush()
        os.fsync(f.fileno())

def save_seen(seen, path=SEEN_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

def load_state(log_path=OUT, seen_path=SEEN_PATH):
    """Replay the log so a new process keeps the same seen set and any hold that has not exited."""
    seen = set()
    if os.path.exists(seen_path):
        try:
            seen = set(json.load(open(seen_path, encoding="utf-8")))
        except Exception:
            seen = set()
    open_ = {}
    if os.path.exists(log_path):
        with open(log_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                ev, m = o.get("event"), o.get("mint")
                if ev == "entry" and m:
                    open_[m] = {k: v for k, v in o.items() if k not in ("event", "logged_at")}
                    seen.add(m)
                elif ev == "exit" and m:
                    open_.pop(m, None)
                    seen.add(m)
    return seen, open_

def parse_minutes(argv):
    ap = argparse.ArgumentParser(description="Paper-only post-graduation forward test")
    ap.add_argument("minutes_pos", nargs="?", type=float)
    ap.add_argument("--minutes", type=float, help="minutes to keep scanning; open holds drain after this")
    a = ap.parse_args(argv)
    if a.minutes is not None:
        return float(a.minutes)
    if a.minutes_pos is not None:
        return float(a.minutes_pos)
    return 60.0

def checkpoint(seen):
    save_seen(seen)
    hook = os.environ.get("CHECKPOINT_HOOK", "").strip()
    if not hook:
        return
    try:
        r = subprocess.run(hook, shell=True, timeout=180, capture_output=True, text=True)
        print(dt.datetime.now().isoformat(timespec="seconds"), "checkpoint", r.returncode, flush=True)
        if r.returncode != 0:
            print((r.stderr or r.stdout or "")[-400:], flush=True)
    except Exception as e:
        print("checkpoint failed", e, flush=True)

def wait_s(seconds, stop):
    until = time.time() + seconds
    while time.time() < until:
        if stop["v"]:
            return
        time.sleep(1)

def main(argv=None):
    mins = parse_minutes(sys.argv[1:] if argv is None else argv)
    end = time.time() + mins * 60
    seen, open_ = load_state()
    stop = {"v": False}

    def handle(sig, frame):
        stop["v"] = True
        try:
            save_seen(seen)
        except Exception:
            pass
        print("stop requested", sig, flush=True)

    signal.signal(signal.SIGTERM, handle)
    signal.signal(signal.SIGINT, handle)
    log_event({"event": "start", "minutes": mins, "resumed_open": len(open_), "seen": len(seen)})
    print(f"PAPER graduation run {mins} min; resumed_open={len(open_)} seen={len(seen)}", flush=True)
    checkpoint(seen)
    interval = float(os.environ.get("CHECKPOINT_SEC", "1800"))
    next_ckpt = time.time() + interval
    last_hb = time.time()
    while (time.time() < end or open_) and not stop["v"]:
        now = time.time()
        if time.time() < end:
            toks = {}
            for cat in ["toptraded", "toptrending", "toporganicscore"]:
                try:
                    for x in get(f"https://lite-api.jup.ag/tokens/v2/{cat}/5m?limit=100"):
                        toks[x["id"]] = x
                except Exception:
                    pass
            try:
                for x in get("https://lite-api.jup.ag/tokens/v2/recent"):
                    toks[x["id"]] = x
            except Exception:
                pass
            for m, x in toks.items():
                g = x.get("graduatedAt")
                if not g or m in seen:
                    continue
                age = now - ts(g)
                if age > 600:
                    seen.add(m)
                    continue
                seen.add(m)
                s = x.get("stats5m", {}) or {}
                bv, sv = s.get("buyVolume") or 0, s.get("sellVolume") or 0
                ratio = bv / sv if sv else None
                p = x.get("usdPrice")
                if not p:
                    continue
                open_[m] = dict(mint=m, symbol=x.get("symbol"), entry=p, entry_t=now, age_s=round(age),
                                bsr=ratio, armB=bool(ratio and ratio > 1.5), liq=x.get("liquidity"))
                log_event({"event": "entry", **open_[m]})
                print(f"ENTRY {open_[m].get('symbol')} age_s={open_[m]['age_s']} armB={open_[m]['armB']}", flush=True)
        for m in list(open_):
            o = open_[m]
            if now - o["entry_t"] >= 300:
                try:
                    q = get(f"https://lite-api.jup.ag/price/v3?ids={m}").get(m) or {}
                    px = q.get("usdPrice")
                except Exception:
                    px = None
                ret = (px / o["entry"] - 1) if px else -1.0  # no price = treat as dead (conservative)
                net = (1 + ret) * (1 - 0.015) - 1
                hold = now - o["entry_t"]
                log_event({"event": "exit", **o, "exit": px, "ret": round(ret, 4), "net": round(net, 4),
                           "hold_s": round(hold), "late_exit": hold > 390})
                print(f"EXIT {o.get('symbol')} net={net:.4f} hold_s={hold:.0f}", flush=True)
                del open_[m]
        save_seen(seen)
        if time.time() - last_hb >= 300:
            last_hb = time.time()
            print(f"heartbeat open={len(open_)} seen={len(seen)}", flush=True)
        if time.time() >= next_ckpt:
            checkpoint(seen)
            next_ckpt = time.time() + interval
        wait_s(20, stop)
    save_seen(seen)
    log_event({"event": "end", "open": len(open_)})
    checkpoint(seen)
    print("run complete", flush=True)

if __name__ == "__main__":
    main()

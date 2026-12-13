#!/usr/bin/env python3
"""Corki 7-gate memecoin desk - PAPER MODE ONLY. No wallet, no keys, no signing.
Public read-only data: GeckoTerminal (pools), RugCheck (holders/LP/creator), Solana public RPC (authorities,
Token-2022 extensions), Jupiter quote API (executable quotes for sell-sim, impact, exits)."""
import json, os, sys, time, sqlite3, traceback, argparse, signal, subprocess
from datetime import datetime, timezone
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
S = requests.Session(); S.headers.update({"User-Agent": "corki-paper-desk/1.0", "Accept": "application/json"})
def now(): return time.time()
def iso(ts=None): return datetime.fromtimestamp(ts or now(), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def log(*a): print(iso(), *a, flush=True)

class RateLimiter:
    def __init__(self, per_min): self.gap = 60.0 / per_min; self.last = 0
    def wait(self):
        d = self.last + self.gap - now()
        if d > 0: time.sleep(d)
        self.last = now()
RL = {"gt": RateLimiter(25), "jup": RateLimiter(50), "rug": RateLimiter(30), "rpc": RateLimiter(60)}

def get(kind, url, params=None, tries=3):
    err = None
    for i in range(tries):
        RL[kind].wait()
        try:
            r = S.get(url, params=params, timeout=12)
            if r.status_code == 429: err = "429"; time.sleep(5 * (i + 1)); continue
            if r.status_code >= 400: return None, f"http {r.status_code}"
            return r.json(), None
        except Exception as e:
            err = str(e)[:120]; time.sleep(1.5)
    return None, err or "failed"

def rpc(cfg, method, params):
    RL["rpc"].wait()
    try:
        j = S.post(cfg["rpc_url"], json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=12).json()
        if "error" in j: return None, str(j["error"])[:120]
        return j.get("result"), None
    except Exception as e: return None, str(e)[:120]

SCHEMA = """
create table if not exists runs(id integer primary key, started text, ended text, mode text, config text, notes text);
create table if not exists tokens(mint text primary key, pool text, name text, dex text, created_at text, first_seen text, source text);
create table if not exists snapshots(ts text, mint text, price_usd real, liq_usd real, mcap_usd real, vol_m5 real, vol_h1 real,
  buys_m5 int, sells_m5 int, buyers_m5 int, sellers_m5 int, buys_h1 int, sells_h1 int, buyers_h1 int, chg_m5 real, chg_h1 real);
create table if not exists decisions(id integer primary key, ts text, book text, mint text, name text, stage text, gate text,
  result text, reason text, score real, price_usd real, detail text);
create table if not exists trades(id integer primary key, book text, mint text, name text, entry_ts text, entry_price real,
  size_usd real, tokens_raw real, decimals int, fees_usd real, score real, exit_ts text, exit_value_usd real, exit_reason text,
  pnl_usd real, pnl_pct real, peak_pct real, status text);
create table if not exists equity(ts text, book text, balance_usd real, open_value_usd real, equity_usd real);
"""
class DB:
    def __init__(self, path):
        self.path = path
        d = os.path.dirname(path)
        if d: os.makedirs(d, exist_ok=True)
        self.c = sqlite3.connect(path, timeout=30); self.c.executescript(SCHEMA); self.c.commit()
    def x(self, q, a=()):
        cur = self.c.execute(q, a); self.c.commit(); return cur

def f(x, d=0.0):
    try: return float(x) if x is not None else d
    except Exception: return d

def parse_pool(p):
    a = p["attributes"]; rel = p.get("relationships", {})
    base = rel.get("base_token", {}).get("data", {}).get("id", "").split("_", 1)[-1]
    quote = rel.get("quote_token", {}).get("data", {}).get("id", "").split("_", 1)[-1]
    tx = a.get("transactions", {}) or {}; vol = a.get("volume_usd", {}) or {}; ch = a.get("price_change_percentage", {}) or {}
    m5 = tx.get("m5", {}) or {}; h1 = tx.get("h1", {}) or {}
    return {"pool": a.get("address"), "mint": base, "quote": quote, "name": a.get("name", ""),
        "dex": rel.get("dex", {}).get("data", {}).get("id", ""), "created_at": a.get("pool_created_at"),
        "price_usd": f(a.get("base_token_price_usd")), "liq_usd": f(a.get("reserve_in_usd")),
        "mcap_usd": f(a.get("market_cap_usd")) or f(a.get("fdv_usd")), "vol_m5": f(vol.get("m5")), "vol_h1": f(vol.get("h1")),
        "buys_m5": int(f(m5.get("buys"))), "sells_m5": int(f(m5.get("sells"))), "buyers_m5": int(f(m5.get("buyers"))),
        "sellers_m5": int(f(m5.get("sellers"))), "buys_h1": int(f(h1.get("buys"))), "sells_h1": int(f(h1.get("sells"))),
        "buyers_h1": int(f(h1.get("buyers"))), "chg_m5": f(ch.get("m5")), "chg_h1": f(ch.get("h1")), "fetched": now()}

def age_min(p):
    try: return (now() - datetime.strptime(p["created_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()) / 60
    except Exception: return 1e9

def sol_price(cfg):
    j, e = get("jup", cfg["jup_price_url"], {"ids": cfg["sol_mint"]})
    return f(j[cfg["sol_mint"]].get("usdPrice")) if j and cfg["sol_mint"] in j else None

def jup_quote(cfg, inp, out, amount, slip_bps=300):
    j, e = get("jup", cfg["jup_quote_url"], {"inputMint": inp, "outputMint": out, "amount": str(int(amount)),
        "slippageBps": slip_bps, "restrictIntermediateTokens": "true"}, tries=2)
    if not j or "outAmount" not in j: return None, e or (str(j)[:120] if j else "no route")
    return j, None

def clamp(x, lo=0, hi=100): return max(lo, min(hi, x))
def ring_score(p, prev):
    """Analyst modules from the posts, built on free data. X buzz + smart-wallet modules have no free source: omitted."""
    mods = {}; m = p["chg_m5"]
    mods["momentum"] = clamp(50 + m * 2.5) if m < 60 else clamp(100 - (m - 60))
    mods["unique_buyers"] = clamp(p["buyers_m5"] * 2.5)
    tot = p["buys_m5"] + p["sells_m5"]; mods["buy_sell"] = clamp(100 * p["buys_m5"] / tot) if tot else 0
    mods["holder_growth"] = clamp(50 + (p["buyers_h1"] - prev["buyers_h1"]) * 2) if prev else clamp(p["buyers_h1"] / 4)
    r = p["liq_usd"] / p["mcap_usd"] if p["mcap_usd"] else 0; mods["liq_mcap"] = clamp(r * 400)
    tr = (p["buyers_m5"] + p["sellers_m5"]) / tot if tot else 0; mods["real_volume"] = clamp(tr * 110)
    return round(sum(mods.values()) / len(mods), 1), mods

DANGER_EXT = {"transferHook", "permanentDelegate", "nonTransferable", "pausableConfig", "defaultAccountState"}
class GateFail(Exception):
    def __init__(self, gate, reason): self.gate, self.reason = gate, reason

def run_gates(cfg, bcfg, p, signal_price, size_usd, solusd):
    G = cfg["gates"]; res = {}; t0 = now(); info = {}
    # Gate 1 Authority: fresh RPC read; unknown = live
    r, e = rpc(cfg, "getAccountInfo", [p["mint"], {"encoding": "jsonParsed"}])
    if e or not r or not r.get("value"): raise GateFail("1_authority", f"cannot read mint ({e}) -> fail closed")
    pdata = r["value"]["data"]
    if not isinstance(pdata, dict): raise GateFail("1_authority", "mint not parseable -> unknown = live")
    mi = pdata["parsed"]["info"]; info["decimals"] = mi.get("decimals")
    if mi.get("mintAuthority") is not None: raise GateFail("1_authority", "mint authority live")
    if mi.get("freezeAuthority") is not None: raise GateFail("1_authority", "freeze authority live")
    exts = {x.get("extension"): x.get("state", {}) for x in (mi.get("extensions") or [])}
    res["1_authority"] = now()
    # Gate 2 Sell simulation: executable buy quote then sell-100% quote; Token-2022 tax/hook checks
    bad = DANGER_EXT & set(exts)
    if bad: raise GateFail("2_sell_sim", f"token-2022 dangerous extension {sorted(bad)}")
    if "transferFeeConfig" in exts:
        st = exts["transferFeeConfig"]; fee_bps = f((st.get("newerTransferFee") or {}).get("transferFeeBasisPoints"))
        if st.get("transferFeeConfigAuthority") is not None: raise GateFail("2_sell_sim", "transfer fee changeable (mutable tax)")
        if fee_bps / 100 >= G["max_tax_pct"]: raise GateFail("2_sell_sim", f"transfer fee {fee_bps/100}%")
    lam = size_usd / solusd * 1e9
    qb, e = jup_quote(cfg, cfg["sol_mint"], p["mint"], lam)
    if not qb: raise GateFail("2_sell_sim", f"buy quote failed: {e}")
    qs, e = jup_quote(cfg, p["mint"], cfg["sol_mint"], int(qb["outAmount"]))
    if not qs: time.sleep(2); qs, e = jup_quote(cfg, p["mint"], cfg["sol_mint"], int(qb["outAmount"]))
    if not qs: raise GateFail("2_sell_sim", f"sell quote failed (cannot sell): {e}")
    rt = int(qs["outAmount"]) / lam; ib = abs(f(qb.get("priceImpactPct"))) * 100; isell = abs(f(qs.get("priceImpactPct"))) * 100
    tax = (1 - rt) * 100 - ib - isell; info["roundtrip_pct"] = round((rt - 1) * 100, 2)
    if tax > G["max_tax_pct"]: raise GateFail("2_sell_sim", f"round trip {info['roundtrip_pct']}% -> implied tax {tax:.1f}%")
    res["2_sell_sim"] = now()
    rep, e = get("rug", f"{cfg['rugcheck_base']}/tokens/{p['mint']}/report", tries=2)
    if not rep: raise GateFail("3_liquidity", f"rugcheck report unavailable ({e}) -> fail closed")
    t_rep = now()
    # Gate 3 Liquidity
    mk = rep.get("markets") or []
    if not mk: raise GateFail("3_liquidity", "no market/LP data -> fail closed")
    locked = max(f((m.get("lp") or {}).get("lpLockedPct")) for m in mk)
    if locked < G["lp_min_locked_pct"]: raise GateFail("3_liquidity", f"LP locked/burned only {locked:.0f}%")
    pool_liq = max(p["liq_usd"], f(rep.get("totalMarketLiquidity")))
    if size_usd > pool_liq * G["max_order_pct_of_pool"] / 100:
        raise GateFail("3_liquidity", f"order USD {size_usd:.2f} > {G['max_order_pct_of_pool']}% of pool USD {pool_liq:,.0f}")
    res["3_liquidity"] = t_rep
    # Gate 4 Holders: drop pool/burn/locker accounts; insider cluster counts as one holder
    if not rep.get("topHolders"): raise GateFail("4_holders", "no holder data -> fail closed (empty is not zero)")
    known = rep.get("knownAccounts") or {}
    excl = set(k for k, v in known.items() if (v or {}).get("type") in ("AMM", "LOCKER", "BURN", "POOL"))
    for m in mk:
        for k in ("liquidityA", "liquidityB", "liquidityAAccount", "liquidityBAccount", "pubkey"):
            v = m.get(k)
            if isinstance(v, str): excl.add(v)
            elif isinstance(v, dict) and isinstance(v.get("pubkey"), str): excl.add(v["pubkey"])
    hs = [h for h in rep["topHolders"] if h.get("owner") not in excl and h.get("address") not in excl]
    insider = sum(f(h.get("pct")) for h in hs if h.get("insider"))
    units = sorted(([insider] if insider > 0 else []) + [f(h.get("pct")) for h in hs if not h.get("insider")], reverse=True)
    top10 = sum(units[:10]); info["real_top10_pct"] = round(top10, 1); info["insider_pct"] = round(insider, 1)
    cap = min(G["max_real_top10_pct"], bcfg.get("max_top10_pct", 100))
    if top10 >= cap: raise GateFail("4_holders", f"real top-10 {top10:.1f}% >= {cap}% (cluster {insider:.1f}%)")
    if bcfg.get("max_bundle_pct") is not None and insider > bcfg["max_bundle_pct"]:
        raise GateFail("4_holders", f"bundled/insider supply {insider:.1f}% > {bcfg['max_bundle_pct']}%")
    res["4_holders"] = t_rep
    # Gate 5 Creator history
    supply = f((rep.get("token") or {}).get("supply"))
    dev_pct = 100 * f(rep.get("creatorBalance")) / supply if supply else 0; info["dev_pct"] = round(dev_pct, 2)
    if bcfg.get("max_dev_pct") is not None and dev_pct > bcfg["max_dev_pct"]: raise GateFail("5_creator", f"dev holds {dev_pct:.1f}%")
    if rep.get("rugged"): raise GateFail("5_creator", "rugcheck marks token rugged")
    ct = rep.get("creatorTokens") or []; half = False
    if ct:
        last10 = sorted(ct, key=lambda x: x.get("createdAt", ""), reverse=True)[:10]
        dead = sum(1 for x in last10 if f(x.get("marketCap")) < 1000)
        info["creator_launches"] = len(ct); info["creator_dead_last10"] = dead
        if dead >= G["creator_max_rugs_in_last10"]: raise GateFail("5_creator", f"creator: {dead} dead/rugged of last {len(last10)} launches")
    else:
        half = True; info["creator_history"] = "none -> half size"
    res["5_creator"] = t_rep
    # Gate 6 Impact & chase on the FINAL quote
    final = size_usd / 2 if half else size_usd
    qf, e = jup_quote(cfg, cfg["sol_mint"], p["mint"], final / solusd * 1e9)
    if not qf: raise GateFail("6_impact_chase", f"final quote failed: {e}")
    d = info["decimals"] or 0; toks = int(qf["outAmount"]) / 10 ** d
    qprice = final / toks if toks else 1e9
    chase = (qprice / signal_price - 1) * 100 if signal_price else 999; imp = abs(f(qf.get("priceImpactPct"))) * 100
    info["chase_pct"] = round(chase, 2); info["impact_pct"] = round(imp, 2)
    if chase > G["max_chase_pct"]: raise GateFail("6_impact_chase", f"chase {chase:.1f}% > {G['max_chase_pct']}%")
    if imp > G["max_impact_pct"]: raise GateFail("6_impact_chase", f"impact {imp:.2f}% > {G['max_impact_pct']}%")
    res["6_impact_chase"] = now()
    # Gate 7 Freshness
    t = now(); ages = {k: round(t - v, 1) for k, v in res.items()}; info["ages_s"] = ages
    stale = {k: v for k, v in ages.items() if v > G["max_data_age_sec"]}
    if stale: raise GateFail("7_freshness", f"stale gate data {stale}")
    return {"size_usd": final, "tokens_raw": int(qf["outAmount"]), "decimals": d, "qprice": qprice, "info": info, "gate_ms": round((t - t0) * 1000)}

class Book:
    def __init__(self, name, bcfg, cfg):
        self.n, self.b, self.cfg = name, bcfg, cfg
        self.balance = bcfg["start_usd"]; self.open = {}; self.entered = {}; self.peak_equity = self.balance; self.max_dd = 0.0
    def cost_usd(self, solusd):
        c = self.cfg["costs"]; return (c["base_fee_sol"] + c["priority_fee_sol"] + c["jito_tip_sol"]) * solusd

def extra_slip(cfg, a):
    c = cfg["costs"]; return (c["extra_slippage_fresh_pct"] if a < 60 else c["extra_slippage_older_pct"]) / 100

def epoch(s):
    try: return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
    except Exception: return None

def db_path_for(cfg):
    p = cfg["db_path"]
    return p if os.path.isabs(p) else os.path.join(HERE, p)

class Desk:
    def __init__(self, cfg, minutes):
        self.cfg = cfg; self.minutes = minutes
        path = db_path_for(cfg)
        self._resumed = os.path.exists(path)
        self.db = DB(path)
        self.watch = {}; self.prev = {}; self.seen = set(); self.pf_logged = set(); self.sc_logged = {}
        self.last = {"new": 0, "trend": 0, "refresh": 0, "mon": 0, "eq": 0, "sol": 0}; self.solusd = None
        self.books = {k: Book(k, v, cfg) for k, v in cfg["books"].items() if v.get("enabled")}
        self._restore()
        self.run_id = self.db.x("insert into runs(started,mode,config) values(?,?,?)", (iso(), "PAPER", json.dumps(cfg))).lastrowid
        self.scanned = 0
        self._stop = False
        self.deadline = float("inf")

    def expired(self):
        return self._stop or now() >= self.deadline

    def _restore(self):
        """Rebuild cash, open paper positions, and cooldowns from paper.db so a new process continues the same account."""
        for (m,) in self.db.c.execute("select mint from tokens"):
            self.seen.add(m)
        for bk in self.books.values():
            realized = self.db.c.execute("select coalesce(sum(pnl_usd),0) from trades where book=? and status='CLOSED'", (bk.n,)).fetchone()[0]
            opens = self.db.c.execute(
                "select id,mint,name,entry_ts,size_usd,tokens_raw,fees_usd,peak_pct from trades where book=? and status='OPEN'",
                (bk.n,)).fetchall()
            open_cost = 0.0
            for tid, mint, name, entry_ts, size, tokens, fees, peak in opens:
                size = size or 0.0; fees = fees or 0.0
                open_cost += size + fees
                created = self.db.c.execute("select created_at from tokens where mint=?", (mint,)).fetchone()
                entry_e = epoch(entry_ts) or now()
                age = 120.0
                if created and created[0] and epoch(created[0]) is not None:
                    age = (entry_e - epoch(created[0])) / 60
                bk.open[mint] = {"id": tid, "size": size, "tokens": tokens or 0.0, "fees": fees,
                    "peak": peak or 0.0, "t": entry_e, "name": name, "age": age, "fails": 0}
            bk.balance = bk.b["start_usd"] + (realized or 0) - open_cost
            for mint, ts in self.db.c.execute(
                "select mint, max(ts) from decisions where book=? and result in ('BUY','REJECT') group by mint", (bk.n,)):
                e = epoch(ts)
                if e is not None: bk.entered[mint] = e
            eqs = self.db.c.execute("select equity_usd from equity where book=? order by ts", (bk.n,)).fetchall()
            peak, mdd = bk.b["start_usd"], 0.0
            for (e,) in eqs:
                if e is None: continue
                peak = max(peak, e)
                if peak: mdd = max(mdd, (peak - e) / peak * 100)
            bk.peak_equity = max(peak, bk.balance)
            bk.max_dd = mdd
            if self._resumed:
                log(f"restored {bk.n} balance USD {bk.balance:.2f} open {len(bk.open)} entered {len(bk.entered)}")

    def checkpoint(self, push=True):
        """Consistent SQLite snapshot, then optional git hook (Actions commits the data branch)."""
        try: self.equity(force=True)
        except Exception: log("checkpoint equity failed", traceback.format_exc()[-300:])
        dest_dir = os.path.dirname(self.db.path) or "."
        snap = os.path.join(dest_dir, "paper.snapshot.db")
        tmp = snap + ".tmp"
        try:
            if os.path.exists(tmp): os.remove(tmp)
            b = sqlite3.connect(tmp)
            try: self.db.c.backup(b)
            finally: b.close()
            os.replace(tmp, snap)
            with open(os.path.join(dest_dir, "checkpoint.json"), "w", encoding="utf-8") as fh:
                json.dump({"ts": iso(), "run_id": self.run_id, "scanned": self.scanned,
                    "balances": {k: round(bk.balance, 4) for k, bk in self.books.items()}}, fh)
            log("checkpoint snapshot", snap)
        except Exception:
            log("checkpoint snapshot failed", traceback.format_exc()[-300:])
            return
        if not push: return
        hook = os.environ.get("CHECKPOINT_HOOK", "").strip()
        if not hook: return
        try:
            r = subprocess.run(hook, shell=True, timeout=180, capture_output=True, text=True)
            log("checkpoint hook", r.returncode)
            if r.returncode != 0:
                log("checkpoint hook output", (r.stderr or r.stdout or "")[-400:])
        except Exception as e:
            log("checkpoint hook failed", str(e)[:200])

    def decide(self, book, p, stage, gate, result, reason, score=None, detail=None):
        self.db.x("insert into decisions(ts,book,mint,name,stage,gate,result,reason,score,price_usd,detail) values(?,?,?,?,?,?,?,?,?,?,?)",
            (iso(), book, p["mint"], p["name"], stage, gate, result, reason, score, p.get("price_usd"), json.dumps(detail) if detail else None))

    def ingest(self, pools, source):
        for raw in pools:
            p = parse_pool(raw)
            if p["quote"] != self.cfg["sol_mint"] or not p["mint"]: continue
            if p["mint"] not in self.seen:
                self.seen.add(p["mint"]); self.scanned += 1
                self.db.x("insert or ignore into tokens values(?,?,?,?,?,?,?)", (p["mint"], p["pool"], p["name"], p["dex"], p["created_at"], iso(), source))
            old = self.watch.get(p["mint"]); p["source"] = old["source"] if old and old["source"] == "new" else source
            if old: self.prev[p["mint"]] = old
            self.watch[p["mint"]] = p

    def poll_sources(self):
        if self.expired(): return
        t = now(); c = self.cfg
        if t - self.last["new"] >= c["poll_new_pools_sec"]:
            self.last["new"] = t
            for pg in range(1, c["new_pool_pages"] + 1):
                if self.expired(): return
                j, e = get("gt", f"{c['gt_base']}/networks/solana/new_pools", {"page": pg})
                if j: self.ingest(j.get("data", []), "new")
                else: log("new_pools err", e)
            self.evaluate()
        if t - self.last["trend"] >= c["poll_trending_sec"]:
            self.last["trend"] = t
            for pg in range(1, c["trending_pages"] + 1):
                if self.expired(): return
                for path, prm in (("trending_pools", {"page": pg, "duration": "1h"}), ("pools", {"page": pg, "sort": "h24_volume_usd_desc"})):
                    j, e = get("gt", f"{c['gt_base']}/networks/solana/{path}", prm)
                    if j: self.ingest(j.get("data", []), "trending")
                    else: log(path, "err", e)
            self.evaluate()

    def refresh_watch(self):
        if self.expired(): return
        t = now(); c = self.cfg
        if t - self.last["refresh"] < c["refresh_watch_sec"]: return
        self.last["refresh"] = t
        for m in list(self.watch):
            p = self.watch[m]
            if p["source"] == "new" and age_min(p) > c["watch_max_age_min"] and not any(m in b.open for b in self.books.values()): del self.watch[m]
        items = sorted(self.watch.values(), key=lambda p: -p["fetched"])[: c["watch_max"]]
        pools = [p["pool"] for p in items]
        for i in range(0, len(pools), 30):
            j, e = get("gt", f"{c['gt_base']}/networks/solana/pools/multi/{','.join(pools[i:i+30])}")
            if not j: continue
            for raw in j.get("data", []):
                p = parse_pool(raw); old = self.watch.get(p["mint"])
                if not old: continue
                p["source"] = old["source"]; self.prev[p["mint"]] = old; self.watch[p["mint"]] = p
                self.db.x("insert into snapshots values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (iso(), p["mint"], p["price_usd"], p["liq_usd"], p["mcap_usd"],
                    p["vol_m5"], p["vol_h1"], p["buys_m5"], p["sells_m5"], p["buyers_m5"], p["sellers_m5"], p["buys_h1"], p["sells_h1"], p["buyers_h1"], p["chg_m5"], p["chg_h1"]))
        self.evaluate()

    def prefilter(self, bk, p):
        b = bk.b; a = age_min(p)
        if b["source"] == "new" and p["source"] != "new": return "source"
        if not (b["min_age_min"] <= a <= b["max_age_min"]): return f"age {a:.0f}m outside {b['min_age_min']}-{b['max_age_min']}m"
        if p["liq_usd"] < b["min_liq_usd"]: return f"liquidity USD {p['liq_usd']:,.0f} < {b['min_liq_usd']:,}"
        if b.get("min_mcap_usd") and not (b["min_mcap_usd"] <= p["mcap_usd"] <= b["max_mcap_usd"]): return f"mcap USD {p['mcap_usd']:,.0f} outside range"
        if b.get("min_vol_1h_usd") and p["vol_h1"] < b["min_vol_1h_usd"]: return f"1h volume USD {p['vol_h1']:,.0f} < {b['min_vol_1h_usd']:,}"
        if b.get("max_1h_change_pct") and p["chg_h1"] >= b["max_1h_change_pct"]: return f"already +{p['chg_h1']:.0f}% in 1h"
        return None

    def evaluate(self):
        if not self.solusd or self.expired(): return
        for p in list(self.watch.values()):
            if self.expired(): return
            for bk in self.books.values():
                key = (bk.n, p["mint"])
                if p["mint"] in bk.open: continue
                le = bk.entered.get(p["mint"])
                if le and (bk.b["one_entry_per_coin"] or now() - le < max(bk.b["reentry_cooldown_min"], 3) * 60): continue
                pf = self.prefilter(bk, p)
                if pf == "source": continue
                if pf:
                    if key not in self.pf_logged: self.pf_logged.add(key); self.decide(bk.n, p, "scout_filter", "prefilter", "KILL", pf)
                    continue
                score, mods = ring_score(p, self.prev.get(p["mint"]))
                thr = bk.b["score_threshold"]; ok = score > thr if bk.b["score_strict_gt"] else score >= thr
                if not ok:
                    if self.sc_logged.get(key) != int(score // 10):
                        self.sc_logged[key] = int(score // 10); self.decide(bk.n, p, "analyst", "score", "KILL", f"score {score} below {thr}", score, mods)
                    continue
                if len(bk.open) >= bk.b["max_positions"]:
                    if self.sc_logged.get(key) != "busy": self.sc_logged[key] = "busy"; self.decide(bk.n, p, "risk", "max_positions", "SKIP", "position cap reached", score)
                    continue
                size = bk.balance * bk.b["size_pct_of_balance"] / 100
                if size < 1: continue
                if self.expired(): return
                try:
                    g = run_gates(self.cfg, bk.b, p, p["price_usd"], size, self.solusd)
                except GateFail as gf:
                    self.decide(bk.n, p, "gates", gf.gate, "REJECT", gf.reason, score, mods); bk.entered[p["mint"]] = now(); continue
                except Exception as e:
                    self.decide(bk.n, p, "gates", "error", "REJECT", f"exception -> fail closed: {str(e)[:150]}", score); bk.entered[p["mint"]] = now(); continue
                self.open_trade(bk, p, g, score, mods)

    def open_trade(self, bk, p, g, score, mods):
        slip = extra_slip(self.cfg, age_min(p)); fee = bk.cost_usd(self.solusd); size = g["size_usd"]; tokens = g["tokens_raw"] * (1 - slip)
        bk.balance -= size + fee
        tid = self.db.x("insert into trades(book,mint,name,entry_ts,entry_price,size_usd,tokens_raw,decimals,fees_usd,score,peak_pct,status) values(?,?,?,?,?,?,?,?,?,?,?,?)",
            (bk.n, p["mint"], p["name"], iso(), g["qprice"], size, tokens, g["decimals"], fee, score, 0, "OPEN")).lastrowid
        bk.open[p["mint"]] = {"id": tid, "size": size, "tokens": tokens, "fees": fee, "peak": 0.0, "t": now(), "name": p["name"], "age": age_min(p), "fails": 0}
        bk.entered[p["mint"]] = now()
        self.decide(bk.n, p, "executor", "all_gates", "BUY", f"paper buy USD {size:.2f} score {score} gates {g['gate_ms']}ms", score, {"info": g["info"], "mods": mods})
        log(f"[{bk.n}] BUY {p['name']} USD {size:.2f} score={score} info={g['info']}")

    def value(self, pos, mint):
        q, e = jup_quote(self.cfg, mint, self.cfg["sol_mint"], pos["tokens"], 500)
        return int(q["outAmount"]) / 1e9 * self.solusd if q else None

    def monitor(self):
        if now() - self.last["mon"] < self.cfg["monitor_sec"]: return
        self.last["mon"] = now()
        for bk in self.books.values():
            for mint, pos in list(bk.open.items()):
                v = self.value(pos, mint)
                if v is None:
                    pos["fails"] += 1
                    if pos["fails"] >= 8: self.close(bk, mint, 0.0, "no sell route for 2 min (rug/honeypot) -> 0")
                    continue
                pos["fails"] = 0
                net = v * (1 - extra_slip(self.cfg, pos["age"])) - bk.cost_usd(self.solusd)
                pct = (net / pos["size"] - 1) * 100
                if pct > pos["peak"]:
                    pos["peak"] = pct
                    self.db.x("update trades set peak_pct=? where id=?", (pos["peak"], pos["id"]))
                pos["last"] = net
                b = bk.b; reason = None
                if pct <= b["stop_pct"]: reason = f"stop {b['stop_pct']}% hit ({pct:.1f}%)"
                elif pos["peak"] >= b["trail_arm_pct"] and pct <= pos["peak"] - b["trail_dist_pct"]: reason = f"trailing stop (peak {pos['peak']:.1f}%, now {pct:.1f}%)"
                elif b.get("time_stop_min") and now() - pos["t"] >= b["time_stop_min"] * 60: reason = f"time stop {b['time_stop_min']}m"
                if reason: self.close(bk, mint, net, reason)

    def close(self, bk, mint, net, reason):
        pos = bk.open.pop(mint); exit_fee = bk.cost_usd(self.solusd)
        bk.balance += net
        pnl = net - pos["size"] - pos["fees"]; pct = pnl / pos["size"] * 100
        self.db.x("update trades set exit_ts=?,exit_value_usd=?,exit_reason=?,pnl_usd=?,pnl_pct=?,peak_pct=?,status='CLOSED',fees_usd=fees_usd+? where id=?",
            (iso(), net, reason, pnl, pct, pos["peak"], exit_fee, pos["id"]))
        bk.entered[mint] = now()
        log(f"[{bk.n}] SELL {pos['name']} pnl USD {pnl:.2f} ({pct:.1f}%) {reason} bal={bk.balance:.2f}")

    def equity(self, force=False):
        if not force and now() - self.last["eq"] < 60: return
        self.last["eq"] = now()
        for bk in self.books.values():
            ov = sum(p.get("last", p["size"]) for p in bk.open.values()); eq = bk.balance + ov
            bk.peak_equity = max(bk.peak_equity, eq); bk.max_dd = max(bk.max_dd, (bk.peak_equity - eq) / bk.peak_equity * 100)
            self.db.x("insert into equity values(?,?,?,?,?)", (iso(), bk.n, bk.balance, ov, eq))

    def _finish_run(self, flatten):
        try: self.equity(force=True)
        except Exception: log("final equity failed", traceback.format_exc()[-300:])
        try:
            self.db.x("update runs set ended=?, notes=? where id=?", (iso(), json.dumps({
                "scanned": self.scanned, "resumed": self._resumed, "flatten": bool(flatten),
                "max_dd": {k: b.max_dd for k, b in self.books.items()},
                "open_at_end": {k: list(b.open) for k, b in self.books.items()},
            }), self.run_id))
        except Exception: log("final run row failed", traceback.format_exc()[-300:])
        self.checkpoint(push=True)
        try: self.db.c.close()
        except Exception: pass

    def run(self, flatten=False):
        def handle(sig, frame):
            self._stop = True
            log("stop requested", sig)
        signal.signal(signal.SIGTERM, handle)
        signal.signal(signal.SIGINT, handle)
        end = now() + self.minutes * 60
        self.deadline = end
        interval = float(os.environ.get("CHECKPOINT_SEC", "1800"))
        next_ckpt = now() + interval
        log(f"PAPER run {self.run_id} for {self.minutes} min; books={list(self.books)}; resumed={self._resumed}; flatten={flatten}")
        self.last["hb"] = now()
        self.checkpoint(push=True)
        try:
            while now() < end and not self._stop:
                try:
                    if now() - self.last["sol"] > 120:
                        s = sol_price(self.cfg)
                        if s: self.solusd = s; self.last["sol"] = now()
                    self.poll_sources(); self.refresh_watch(); self.monitor(); self.equity()
                    if now() - self.last.get("hb", 0) >= 300:
                        self.last["hb"] = now()
                        log("heartbeat", {k: round(b.balance, 2) for k, b in self.books.items()},
                            "open", {k: len(b.open) for k, b in self.books.items()})
                except Exception: log("loop error", traceback.format_exc()[-500:])
                if now() >= next_ckpt:
                    self.checkpoint(push=True)
                    next_ckpt = now() + interval
                time.sleep(1)
            if flatten and self.solusd:
                for bk in self.books.values():
                    for mint, pos in list(bk.open.items()):
                        v = self.value(pos, mint)
                        net = (v * (1 - extra_slip(self.cfg, pos["age"])) - bk.cost_usd(self.solusd)) if v is not None else 0.0
                        self.close(bk, mint, net, "end of run (exit at executable quote)")
            elif flatten and not self.solusd:
                log("flatten skipped; no SOL price")
        finally:
            self._finish_run(flatten)
        log("run complete; scanned", self.scanned)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, help="wall-clock minutes for this process (Actions uses ~350)")
    ap.add_argument("--config", default=os.path.join(HERE, "config.json"))
    ap.add_argument("--flatten-at-end", action="store_true",
                    help="sell every open paper position when the timer ends (a single session). Off by default so the next run resumes the same positions.")
    a = ap.parse_args(); cfg = json.load(open(a.config))
    Desk(cfg, a.minutes or cfg["run_minutes"]).run(flatten=a.flatten_at_end)

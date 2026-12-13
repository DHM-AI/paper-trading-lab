#!/usr/bin/env python3
"""Memecoin post-graduation strategies on the open memelaunch_v1 dataset (tekun/memelaunch, 5,417 graduations, Oct 16-Nov 30 2026).
Entry = first price seen after graduation (median ~30 s late). Exits computable exactly from the data:
  - time exit at 5m / 15m / 1h
  - take-profit at +X% (if first-hour max >= X) else exit at 1h  (no stop; exact given 20 s sampling)
Costs per round trip: base 1.5% (PumpSwap fees ~0.3%/side + priority/Jito + slippage on small size), stress 3%.
Filters (incl. Corki-style safety gates) are chosen on the first 60% of graduations by time and tested on the last 40%."""
import json, os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.environ.get("MEMELAUNCH_CSV", os.path.join(HERE, "data", "memelaunch_v1.csv.gz"))
if not os.path.exists(CSV):
    sys.exit(f"dataset not found: {CSV}\nPlace memelaunch_v1.csv.gz there or set MEMELAUNCH_CSV. The live paper bot does not need this file.")
df=pd.read_csv(CSV)
df=df.sort_values("grad_ts").reset_index(drop=True)
print("rows",len(df), "with ret_1h", df.ret_1h.notna().sum())
d=df[df.ret_1h.notna()&df.max_ret_1h.notna()].copy()
cut=int(len(d)*0.6); tr=d.iloc[:cut]; te=d.iloc[cut:]
def outcome(x, rule, cost):
    if not rule.startswith("tp"):  r=x[{"t5":"ret_5m","t15":"ret_15m","t60":"ret_1h"}[rule]]
    else:
        X=float(rule[2:])
        r=np.where(x.max_ret_1h>=X, X, x.ret_1h)
    r=pd.Series(r,index=x.index).dropna()
    net=(1+r)*(1-cost)-1
    return net
def summ(net):
    if len(net)==0: return dict(n=0)
    eq_frac=0.02  # 2% of bankroll per trade, sequential
    eq=np.cumprod(1+eq_frac*net.values)
    dd=(eq/np.maximum.accumulate(eq)-1).min()
    return dict(n=int(len(net)),win_rate=round(float((net>0).mean()),3),mean=round(float(net.mean()),4),median=round(float(net.median()),4),
                bankroll_ret_2pct_per_trade=round(float(eq[-1]-1),4),maxdd=round(float(dd),4))
rules=["t5","t15","t60","tp0.2","tp0.5","tp1.0","tp2.0"]
filters={
 "all": lambda x: x.index==x.index,
 "corki_gates(mint_off,freeze_off,top_holders<30,dev_pct<5 or nan,liq>=10k)": lambda x:(x.mint_off==1)&(x.freeze_off==1)&(x.top_holders<30)&((x.dev_pct<5)|x.dev_pct.isna())&(x.liq>=10000),
 "organic_high": lambda x: x.organic_label=="high",
 "low_hype(traders5m below train median)": lambda x: x.traders5m < tr.traders5m.median(),
 "has_twitter_profile": lambda x:(x.has_twitter==1)&(x.twitter_is_status_link!=1),
 "slow_grad(time_to_grad>1h)": lambda x: x.time_to_grad_s>3600,
 "chg5m<0 (dip at grad)": lambda x: x.chg5m<0,
 "buy_sell_ratio5m>1.5": lambda x: x.buy_sell_ratio5m>1.5,
}
out={"dataset":dict(rows=int(len(df)),usable=int(len(d)),train=[str(pd.to_datetime(tr.grad_ts.iloc[0],unit='s')),str(pd.to_datetime(tr.grad_ts.iloc[-1],unit='s'))],test=[str(pd.to_datetime(te.grad_ts.iloc[0],unit='s')),str(pd.to_datetime(te.grad_ts.iloc[-1],unit='s'))])}
best=None
for fn,f in filters.items():
    for rule in rules:
        a=summ(outcome(tr[f(tr)],rule,0.015)); b=summ(outcome(te[f(te)],rule,0.015)); s=summ(outcome(te[f(te)],rule,0.03))
        out[f"{fn} | {rule}"]=dict(train=a,test_base=b,test_stress=s)
        if a.get("n",0)>=100 and (best is None or a["mean"]>best[0]): best=(a["mean"],fn,rule)
out["best_on_train"]=dict(rule=best[1]+" | "+best[2],train_mean=best[0],test=out[best[1]+" | "+best[2]]["test_base"])
# quintile scan of numeric features on train (data-mined; reported for honesty)
feats=["liq","mcap","holders","organic","top_holders","traders5m","net_buyers5m","chg5m","buy_sell_ratio5m","organic_share5m","time_to_grad_s","vol5m","lag_s"]
scan=[]
for ft in feats:
    x=tr[[ft,"ret_15m"]].dropna()
    if len(x)<200: continue
    q=pd.qcut(x[ft],5,labels=False,duplicates="drop")
    for k in sorted(q.unique()):
        lo,hi=x[ft][q==k].min(),x[ft][q==k].max()
        trn=summ(outcome(tr[(tr[ft]>=lo)&(tr[ft]<=hi)],"tp0.5",0.015)); tst=summ(outcome(te[(te[ft]>=lo)&(te[ft]<=hi)],"tp0.5",0.015))
        scan.append(dict(feature=ft,q=int(k),lo=float(lo),hi=float(hi),train_mean=trn.get("mean"),test_mean=tst.get("mean"),test_n=tst.get("n"),test_win=tst.get("win_rate")))
scan=sorted(scan,key=lambda r:-(r["train_mean"] or -9))
out["quintile_scan_top5_by_train(tp0.5)"]=scan[:5]
json.dump(out,open(os.path.join(HERE,"results.json"),"w"),indent=1,default=str)
print(json.dumps(out["dataset"]))
for k,v in out.items():
    if "|" in k: print(k, "TRAIN",v["train"].get("n"),v["train"].get("mean"),v["train"].get("win_rate"),"TEST",v["test_base"].get("n"),v["test_base"].get("mean"),v["test_base"].get("win_rate"),v["test_base"].get("bankroll_ret_2pct_per_trade"),"STRESS",v["test_stress"].get("mean"))
print("BEST",out["best_on_train"]); print(json.dumps(scan[:5],indent=0))

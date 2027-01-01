"""Prova 329: aste ufficiali e prezzo del minuto 15:44 (12:44 nei giorni corti). Solo lettura dei dati, al massimo 40 richieste al minuto, si può riprendere.
Uso: python3 -m stock.ricerca.prova_329.scarica"""
import re, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_aste import scegli

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati"); C = D / "p329"
BASE = "https://data.alpaca.markets/v2/stocks/"
CORTE = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"}
ultima = [0.0]; conta = {"richieste": 0, "simboli_rifiutati": []}


def chiedi(percorso, par):
    sim = par["symbols"].split(",")
    for k in range(60):
        time.sleep(max(0, ultima[0] + 1.55 - time.time())); ultima[0] = time.time(); conta["richieste"] += 1
        try: r = requests.get(BASE + percorso, params=par, timeout=90)
        except requests.RequestException: time.sleep(min(3 + 2 * k, 30)); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(min(5 + 3 * k, 45)); continue
        m = re.search(r"invalid symbol: ([^\"}]+)", r.text)
        if r.status_code == 400 and m and m.group(1).strip() in sim:
            sim.remove(m.group(1).strip()); conta["simboli_rifiutati"].append(m.group(1).strip()); par["symbols"] = ",".join(sim); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def giorni_borsa():
    d = pd.to_datetime(pd.read_csv(D / "SPY.csv", usecols=["Date"]).Date)
    return d[(d >= "2016-01-01") & (d <= "2024-12-31")].reset_index(drop=True)


def aste(mese, sim, da, a):
    dest = C / "aste" / f"{mese}.parquet"
    if dest.exists(): return
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(sim), start=da, end=a + "T23:59:00Z", limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("auctions", p)
        for s, L in (j.get("auctions") or {}).items():
            for r in L: R.append((s, r["d"], scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
        tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"]); d["g"] = pd.to_datetime(d.g); d.to_parquet(dest, index=False)


def minuto(g, sim):
    ora = "12:44" if str(g.date()) in CORTE else "15:44"
    t = pd.Timestamp(f"{g.date()} {ora}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(sim), timeframe="1Min", start=t, end=t, limit=10000, adjustment="raw", feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("bars", p)
        for s, L in (j.get("bars") or {}).items():
            for r in L: R.append((s, g, r["c"]))
        tok = j.get("next_page_token")
        if not tok: break
    return R


def main():
    (C / "aste").mkdir(parents=True, exist_ok=True); (C / "minuto").mkdir(exist_ok=True)
    gg = giorni_borsa(); dopo = dict(zip(gg[:-1], gg[1:]))
    u = pd.read_parquet(C / "u1.parquet", columns=["data", "simbolo"]); v = pd.read_parquet(C / "u2.parquet", columns=["data", "simbolo"])
    tutti = pd.concat([u, v]); tutti = tutti[tutti.data.isin(dopo)]
    for mese, x in tutti.groupby(tutti.data.dt.to_period("M")):
        aste(str(mese), sorted(x.simbolo.unique()), str(x.data.min().date()), str(dopo[x.data.max()].date()))
    print("aste fatte, richieste", conta["richieste"], flush=True)
    v = v[v.data.isin(dopo)]
    for mese, x in v.groupby(v.data.dt.to_period("M")):
        dest = C / "minuto" / f"{mese}.parquet"
        if dest.exists(): continue
        R = []
        for g, y in x.groupby("data"): R += minuto(g, sorted(y.simbolo.unique()))
        pd.DataFrame(R, columns=["sim", "g", "p"]).to_parquet(dest, index=False)
        print(mese, "richieste", conta["richieste"], flush=True)
    print("fine, richieste", conta["richieste"], "simboli rifiutati", sorted(set(conta["simboli_rifiutati"])), flush=True)


if __name__ == "__main__":
    main()

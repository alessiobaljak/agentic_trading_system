"""Prova 297: aste di chiusura dei giorni di entrata e uscita. Prima quelle già in casa, poi quelle mancanti da Alpaca (al massimo 15 richieste al minuto).
Uso: python3 -m stock.ricerca.prova_297.aste297 (scrive dati/p297/aste.parquet; riprende da dove era)"""
import glob, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.scarica_aste import scegli

R = Path("/home/user/agentic_trading_system/stock/ricerca"); D = R / "dati/p297"
URL = "https://data.alpaca.markets/v2/stocks/auctions"; PASSO = 4.2
ultimo = [0.0]


def chiedi(par):
    for k in range(60):
        time.sleep(max(0, PASSO - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        try: r = requests.get(URL, params=par, timeout=90)
        except requests.RequestException: time.sleep(10); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(10); continue
        return {"errore": r.status_code}
    raise RuntimeError("troppi tentativi")


def servono():
    from stock.ricerca.prova_297.casi import calendario
    d = pd.read_parquet(D / "casi.parquet"); K = calendario().index; K = K[K >= "2016-01-01"]
    x = pd.concat([pd.DataFrame(dict(sim=d.simbolo, g=K[np.minimum(d.i + s, len(K) - 1)])) for s in (-1, 3, 13)]).drop_duplicates()
    return x


def in_casa(x):
    F = [f for c in ("aste500", "aste500c", "aste1500", "aste1500c", "aste1500x") for f in glob.glob(str(R / "dati" / c / "*.parquet"))]
    s = set(x.sim)
    a = pd.concat([q[q.sim.isin(s)] for q in (pd.read_parquet(f, columns=["sim", "g", "ch"]) for f in F)])
    a = a[a.g <= "2024-12-31"].dropna().drop_duplicates(["sim", "g"])
    return x.merge(a, on=["sim", "g"], how="left")


def blocco(sim, i, f, voluti):
    righe, tok, n = [], None, 0
    while True:
        p = dict(symbols=",".join(sim), start=i, end=f + "T23:59:00Z", limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi(p); n += 1
        if "errore" in j:
            if len(sim) == 1: return righe, n
            m = len(sim) // 2; a, na = blocco(sim[:m], i, f, voluti); b, nb = blocco(sim[m:], i, f, voluti); return a + b, n + na + nb
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                if (s, r["d"]) in voluti: righe.append((s, r["d"], scegli([z for z in (r.get("c") or []) if z["t"][:10] == r["d"]])[0]))
        tok = j.get("next_page_token")
        if not tok: return righe, n


if __name__ == "__main__":
    x = in_casa(servono()); manca = x[x.ch.isna()]
    print("servono", len(x), "in casa", int(x.ch.notna().sum()), "mancano", len(manca), "simboli", manca.sim.nunique(), flush=True)
    voluti = set(zip(manca.sim, manca.g.dt.strftime("%Y-%m-%d"))); sim = sorted(manca.sim[manca.sim.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")].unique())
    tot, t0 = 0, time.time()
    for k in range(0, len(sim), 40):
        f = D / f"aste_{k:05d}.parquet"
        if f.exists(): continue
        g = sim[k:k + 40]; q = manca[manca.sim.isin(g)]
        righe, n = blocco(g, str(q.g.min().date()), str(q.g.max().date()), voluti); tot += n
        pd.DataFrame(righe, columns=["sim", "g", "ch"]).to_parquet(f, index=False)
        print(k, len(sim), "richieste", tot, "secondi", round(time.time() - t0), flush=True)
    nuove = pd.concat([pd.read_parquet(f) for f in D.glob("aste_*.parquet")]); nuove["g"] = pd.to_datetime(nuove.g)
    a = pd.concat([x[x.ch.notna()], nuove.dropna()]).drop_duplicates(["sim", "g"]); a.to_parquet(D / "aste.parquet", index=False)
    for f in D.glob("aste_*.parquet"): f.unlink()
    print("FINITO", len(a), "su", len(x))

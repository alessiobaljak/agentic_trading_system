"""Prova 302: aste di chiusura dei giorni di entrata e di uscita (Alpaca, /v2/stocks/auctions), una richiesta per settimana, al massimo 14 al minuto; e IWM da Yahoo.
Le chiavi le legge l'ambiente di `scarica_opzioni`; non si stampano. Solo GET. Niente dopo il 31/12/2024. Uso: python3 -m stock.ricerca.prova_302.aste"""
import glob, os, sys, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.prova_302.prepara import sedute

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p302"
ULTIMA = [0.0]


def servono():
    K = sedute()
    E = pd.read_parquet(C / "eventi.parquet", columns=["col", "simbolo", "i", "iu"])
    E = E[E.iu >= 0]
    u = E[E.iu < len(K)]
    P = pd.DataFrame(dict(col=pd.concat([E.col, u.col]), simbolo=pd.concat([E.simbolo, u.simbolo]), g=K[pd.concat([E.i, u.iu]).to_numpy()]))
    return P.drop_duplicates(["col", "g"])


def in_casa():
    L = [pd.read_parquet(f, columns=["sim", "g", "ch"]) for c in ("aste500", "aste1500", "aste1500x") for f in glob.glob(str(D / c / "*.parquet"))]
    d = pd.concat(L).dropna()
    d["g"] = pd.to_datetime(d.g)
    return d[d.g <= "2024-12-31"].drop_duplicates(["sim", "g"], keep="last")


def richiesta(simboli, i, f):
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(simboli), start=i, end=f + "T23:59:00Z", limit=10000, feed="sip")
        if tok:
            p["page_token"] = tok
        time.sleep(max(0.0, 4.3 - (time.time() - ULTIMA[0]))); ULTIMA[0] = time.time()
        try:
            j = chiedi("v2/stocks/auctions", p)
        except RuntimeError as e:
            if not str(e).startswith("400"):
                raise
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return richiesta(simboli[:m], i, f) + richiesta(simboli[m:], i, f)
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                ch = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
                if ch:
                    R.append((s, r["d"], ch))
        tok = j.get("next_page_token")
        if not tok:
            return R


def iwm():
    f = C / "IWM.csv"
    if f.exists():
        return
    r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/IWM", params=dict(period1=1448928000, period2=1735689600, interval="1d", events="div,split"),
                     headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
    r.raise_for_status()
    j = r.json()["chart"]["result"][0]
    d = pd.DataFrame(dict(Date=pd.to_datetime(j["timestamp"], unit="s").strftime("%Y-%m-%d"), Close=j["indicators"]["quote"][0]["close"], Adj=j["indicators"]["adjclose"][0]["adjclose"]))
    d[d.Date <= "2024-12-31"].to_csv(f, index=False)


def main():
    iwm()
    P = servono()
    V = in_casa()
    P = P.merge(V[["sim", "g"]].rename(columns={"sim": "simbolo"}).assign(ho=True), on=["simbolo", "g"], how="left")
    m = P[P.ho.isna()]
    print("coppie", len(P), "in casa", int(P.ho.notna().sum()), "da chiedere", len(m), flush=True)
    d = C / "aste"; d.mkdir(exist_ok=True)
    W = list(m.groupby(m.g.dt.to_period("W")))
    t0 = time.time()
    for n, (w, x) in enumerate(W):
        f = d / f"{w.start_time:%Y%m%d}.parquet"
        if f.exists():
            continue
        giorni = set(x.g.dt.strftime("%Y-%m-%d")); S = sorted(set(x.simbolo))
        R = []
        for k in range(0, len(S), 200):
            R += richiesta(S[k:k + 200], min(giorni), max(giorni))
        vuole = set(zip(x.simbolo, x.g.dt.strftime("%Y-%m-%d")))
        pd.DataFrame([r for r in R if (r[0], r[1]) in vuole], columns=["sim", "g", "ch"]).to_parquet(f, index=False)
        if n % 50 == 0:
            print(n, len(W), round(time.time() - t0), flush=True)
    print("fatto", len(W), round(time.time() - t0))


if __name__ == "__main__":
    main()

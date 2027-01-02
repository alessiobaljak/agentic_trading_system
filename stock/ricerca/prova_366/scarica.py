"""Prova 366: scarico da Alpaca in sola lettura (giornaliere, aste, minuti). Riprende da dove si era fermato.
Uso: python3 scarica.py giornaliere | aste | minuti. Una richiesta ogni 1,5 secondi (sotto 60 al minuto)."""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/dati/p366/tmp")
sys.path.insert(0, "/home/user/agentic_trading_system")
from candidati import D, FONDO, T  # noqa: E402

BASE = "https://data.alpaca.markets/v2/stocks/"
ULT = [0.0]
NREQ = [0]
ATTESE = [0]
# nomi "da fondo" che sono in realta societa (letti a mano, simbolo riusato o parola Bear/Units/Invesco): vedi AMBIGUITA.md
SOCIETA = {"ACOR", "ARLP", "BBW", "COOL", "EYEG", "HLTH", "IVR", "NBLX", "OMP", "PAA", "PAGP", "RLX", "SDC", "SONN"}
FONDI_SENZA_NOME = {"UWTI", "DWTI"}


def chiedi(strada, par):
    for k in range(30):
        time.sleep(max(0, 1.5 - (time.time() - ULT[0])))
        ULT[0] = time.time()
        NREQ[0] += 1
        try:
            r = requests.get(BASE + strada, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(15)
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:
            ATTESE[0] += 1
            dopo = r.headers.get("Retry-After")
            fino = r.headers.get("X-RateLimit-Reset")
            att = float(dopo) if dopo else (float(fino) - time.time() if fino else 60)
            time.sleep(max(att, 5) + 1)
            continue
        if r.status_code >= 500:
            time.sleep(10 + 5 * k)
            continue
        raise ValueError(f"{r.status_code} {r.text[:150]}")
    raise RuntimeError("troppi tentativi")


def pagine(strada, par, chiave):
    tok = None
    while True:
        p = dict(par)
        if tok:
            p["page_token"] = tok
        j = chiedi(strada, p)
        yield from (j.get(chiave) or {}).items()
        tok = j.get("next_page_token")
        if not tok:
            return


def sedute():
    s = pd.to_datetime(pd.read_csv(D / "SPY.csv").Date)
    return pd.DatetimeIndex(s[(s >= "2015-12-01") & (s <= "2024-12-31")])


def societa():
    """candidati di casa senza fondi, con la seduta T (la prima di borsa dopo T-1)."""
    q = pd.read_parquet(T / "cand_casa.parquet")
    fondo = (q.nome.str.contains(FONDO) & ~q.simbolo.isin(SOCIETA)) | q.simbolo.isin(FONDI_SENZA_NOME)
    q = q[~fondo].copy()
    s = sedute()
    i = s.searchsorted(q.data, side="right")
    q = q[i < len(s)].copy()
    q["T"] = s[i[i < len(s)]]
    return q


def giornaliere():
    q = societa()
    for anno, g in q.groupby(q["T"].dt.year):
        for adj in ("raw", "split"):
            f = T / f"g_{adj}_{anno}.parquet"
            if f.exists():
                continue
            S = sorted(g.simbolo.unique())
            R = []
            for i in range(0, len(S), 100):
                par = dict(symbols=",".join(S[i:i + 100]), timeframe="1Day", start=f"{max(anno - 1, 2015)}-12-01",
                           end=f"{anno}-12-31", limit=10000, adjustment=adj, feed="sip")
                for s, L in pagine("bars", par, "bars"):
                    R += [(s, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in L]
            d = pd.DataFrame(R, columns=["sim", "data", "o", "h", "l", "c", "v"])
            d["data"] = pd.to_datetime(d.data)
            d.to_parquet(f)
            print(anno, adj, len(S), "simboli", len(d), "barre", "richieste", NREQ[0], "attese 429", ATTESE[0], flush=True)


def aste():
    c = pd.read_parquet(T / "casi.parquet")
    for mese, g in c.groupby(c["T"].dt.to_period("M")):
        f = T / f"a_{mese}.parquet"
        if f.exists():
            continue
        S = sorted(g.sim.unique())
        R = []
        for i in range(0, len(S), 100):
            par = dict(symbols=",".join(S[i:i + 100]), start=f"{mese}-01", end=f"{mese.end_time.date()}T23:59:00Z", limit=10000, feed="sip")
            for s, L in pagine("auctions", par, "auctions"):
                for r in L:
                    ch = [x for x in (r.get("c") or []) if x.get("p", 0) > 0 and x["t"][:10] == r["d"]]
                    uff = [x for x in ch if x.get("c") in ("6", "M")]
                    if uff:
                        x = max(uff, key=lambda z: z.get("s", 0))
                        R.append((s, r["d"], x["p"], x.get("s", 0)))
        d = pd.DataFrame(R, columns=["sim", "data", "ch", "n"])
        d["data"] = pd.to_datetime(d.data)
        d.to_parquet(f)
    print("aste finite, richieste", NREQ[0], "attese 429", ATTESE[0])


def minuti():
    c = pd.read_parquet(T / "casi.parquet")
    giorni = sorted(c["T"].unique())
    mesi = sorted({pd.Timestamp(g).to_period("M") for g in giorni})
    for n, mese in enumerate(mesi):
        f = T / f"m_{mese}.parquet"
        if f.exists():
            continue
        R = []
        for g, x in c[c["T"].dt.to_period("M") == mese].groupby("T"):
            a = pd.Timestamp(f"{g.date()} 09:30", tz="America/New_York")
            b = pd.Timestamp(f"{g.date()} 15:59", tz="America/New_York")
            S = sorted(x.sim.unique())
            for i in range(0, len(S), 100):
                par = dict(symbols=",".join(S[i:i + 100]), timeframe="1Min", start=a.isoformat(), end=b.isoformat(),
                           limit=10000, adjustment="raw", feed="sip")
                for s, L in pagine("bars", par, "bars"):
                    R += [(s, g, b_["t"], b_["o"], b_["h"], b_["l"], b_["c"], b_["v"]) for b_ in L]
        d = pd.DataFrame(R, columns=["sim", "data", "t", "o", "h", "l", "c", "v"])
        t = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York")
        d["min"] = (t.dt.hour * 60 + t.dt.minute).astype("int16")
        d = d.drop(columns="t")
        d.to_parquet(f)
        if n % 6 == 0:
            print(mese, "richieste", NREQ[0], "attese 429", ATTESE[0], flush=True)
    print("minuti finiti, richieste", NREQ[0], "attese 429", ATTESE[0])


if __name__ == "__main__":
    {"giornaliere": giornaliere, "aste": aste, "minuti": minuti}[sys.argv[1]]()

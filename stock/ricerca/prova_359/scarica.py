"""Prova 359: scarica da Alpaca (sola lettura, una richiesta ogni 2,5 secondi) barre grezze, aste e IWM.
python3 scarica.py casi | bacino"""
import sys, time
import pandas as pd, requests
from base import P, FINE, CONTA, barre, casi, bacino, giorni_spy

URL = "https://data.alpaca.markets/v2/stocks/"
ULTIMA = [0.0]
NON = set()


def chiedi(dove, par):
    for k in range(40):
        time.sleep(max(0, 2.5 - (time.time() - ULTIMA[0])))
        ULTIMA[0] = time.time()
        try:
            r = requests.get(URL + dove, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10)
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 + k)
            continue
        if r.status_code == 400 and "invalid symbol" in r.text:
            brutto = r.json()["message"].split(":")[-1].strip()
            NON.add(brutto)
            par["symbols"] = ",".join(s for s in par["symbols"].split(",") if s != brutto)
            continue
        raise ValueError(f"{r.status_code} {r.text[:150]}")
    raise RuntimeError("troppi tentativi")


def righe(dove, chiave, par):
    tok = None
    while True:
        j = chiedi(dove, dict(par, **({"page_token": tok} if tok else {})))
        for s, L in (j.get(chiave) or {}).items():
            yield s, L
        tok = j.get("next_page_token")
        if not tok:
            return


def giornaliere(simboli, da, a, adj="raw", **altro):
    par = dict(symbols=",".join(simboli), timeframe="1Day", start=str(da.date()), end=str(a.date()), limit=10000, adjustment=adj, feed="sip", **altro)
    return [(s, x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]) for s, L in righe("bars", "bars", par) for x in L]


def salva(R, f):
    d = pd.DataFrame(R, columns=["simbolo", "data", "o", "h", "l", "c", "v"])
    d["data"] = pd.to_datetime(d.data)
    d.drop_duplicates(["simbolo", "data"]).to_parquet(P / f, index=False)


def per_casi():
    b = barre()
    z = casi(b)
    giorni = giorni_spy().index
    for adj in ("raw", "all"):
        salva(giornaliere(["IWM"], pd.Timestamp("2015-12-01"), FINE, adj), f"iwm_{adj}.parquet")
    R, A = [], []
    rank = {e: r for e, r, i, en in CONTA.finestre()}
    for e, x in z.groupby("effettiva"):
        S = list(x.simbolo)
        k = giorni.searchsorted(e, side="right") - 1
        fine = giorni[min(k + 10, len(giorni) - 1)]
        R += [(*r, str(e.date())) for r in giornaliere(S, rank[e] - pd.Timedelta(10, "D"), fine)]
        entra = giorni[giorni.searchsorted(e - pd.Timedelta(14, "D"), side="right") - 1]
        for g in (entra, e, giorni[k + 5]):
            par = dict(symbols=",".join(S), start=str(g.date()), end=str(g.date()), limit=10000, feed="sip")
            for s, L in righe("auctions", "auctions", par):
                for x_ in L:
                    ch = [c for c in x_.get("c", []) if c.get("c") in ("6", "M")]
                    uff = [c for c in x_.get("c", []) if c.get("c") == "6"] or ch
                    if uff:
                        A.append((s, x_["d"], max(uff, key=lambda c: c.get("s", 0))["p"]))
    d = pd.DataFrame(R, columns=["simbolo", "data", "o", "h", "l", "c", "v", "finestra"])
    d["data"] = pd.to_datetime(d.data)
    d.to_parquet(P / "casi_barre.parquet", index=False)
    pd.DataFrame(A, columns=["simbolo", "data", "prezzo"]).to_csv(P / "aste.csv", index=False)
    print("casi", len(d), "aste", len(A), "simboli rifiutati", sorted(NON))


def mancanti():
    """I casi senza barra di Alpaca (nome cambiato): si richiedono con la data di riferimento (`asof`)."""
    r = pd.read_csv(P / "controllo_prezzi.csv", parse_dates=["E"])
    m = r[r.alpaca.isna() & r.casa.notna()][["simbolo", "E"]].drop_duplicates()
    d = pd.read_parquet(P / "casi_barre.parquet")
    giorni = giorni_spy().index
    rank = {e: k for e, k, i, en in CONTA.finestre()}
    for x in m.itertuples():
        k = giorni.searchsorted(x.E, side="right") - 1
        R = giornaliere([x.simbolo], rank[x.E] - pd.Timedelta(10, "D"), giorni[min(k + 10, len(giorni) - 1)], asof=str(x.E.date()))
        n = pd.DataFrame(R, columns=["simbolo", "data", "o", "h", "l", "c", "v"]).assign(finestra=str(x.E.date()))
        n["data"] = pd.to_datetime(n.data)
        d = pd.concat([d, n]).drop_duplicates(["finestra", "simbolo", "data"])
        print(x.simbolo, str(x.E.date()), len(n))
    d.to_parquet(P / "casi_barre.parquet", index=False)


def per_bacino():
    b = barre()
    z = casi(b)
    pool, _ = bacino(b, z)
    giorni = giorni_spy().index
    (P / "bacino").mkdir(exist_ok=True)
    for e, u in pool.items():
        f = f"bacino/{e.date()}.parquet"
        if (P / f).exists():
            continue
        k = giorni.searchsorted(e, side="right") - 1
        S = sorted(set(u.simbolo))
        R = []
        for i in range(0, len(S), 200):
            R += giornaliere(S[i:i + 200], giorni[k - 2], giorni[k])
        salva(R, f)
        print(e.date(), len(u), len(R), flush=True)
    print("COMPLETO, rifiutati", len(NON))


if __name__ == "__main__":
    {"casi": per_casi, "bacino": per_bacino, "mancanti": mancanti}[sys.argv[1]]()

"""Prova 296: aste di apertura (condizione O) e di chiusura (condizione 6) dei titoli che pagano cedole e di SPY, 2016-2024. Ripartibile.
Uso: python3 -m stock.ricerca.prova_296.aste            (tutti)
     python3 -m stock.ricerca.prova_296.aste ripesca    (le serie con poche aste giuste: di nuovo col simbolo di allora, asof)"""
import sys
import numpy as np, pandas as pd

from stock.ricerca.prova_296.dati import D, R, chiedi

A = D / "aste"


def scegli(L, codice, giorno=None):
    L = [x for x in (L or []) if x.get("p", 0) > 0 and x.get("c") == codice and (giorno is None or x["t"][:10] == giorno)]
    if not L: return np.nan, 0
    x = max(L, key=lambda z: z.get("s", 0)); return x["p"], x.get("s", 0)


def scarica(simboli, asof=None):
    righe, tok = {}, None
    while True:
        p = dict(symbols=",".join(simboli), start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, feed="sip")
        if asof: p["asof"] = asof
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/auctions", p)
        for s, L in (j.get("auctions") or {}).items():
            for x in L:                                        # un giorno può stare a cavallo di due pagine: si uniscono i pezzi
                v = righe.setdefault((s, x["d"]), ([], []))
                v[0].extend(x.get("o") or []); v[1].extend(x.get("c") or [])
        tok = j.get("next_page_token")
        if not tok: break
    out = [(s, d, *scegli(o, "O"), *scegli(c, "6", d)) for (s, d), (o, c) in righe.items()]
    d = pd.DataFrame(out, columns=["sim", "g", "ap", "ap_n", "ch", "ch_n"]); d["g"] = pd.to_datetime(d.g)
    return d.astype({"ap": "float32", "ch": "float32", "ap_n": "int64", "ch_n": "int64"})


def tutti():
    A.mkdir(exist_ok=True)
    S = ["SPY"] + sorted(set(pd.read_csv(D / "serie.csv", keep_default_na=False).simbolo) - {"SPY"})
    for k in range(0, len(S), 10):
        f = A / f"b_{k:05d}.parquet"
        if f.exists(): continue
        scarica(S[k:k + 10]).to_parquet(f, index=False, compression="zstd")
        if k % 100 == 0: print(k, len(S), flush=True)
    print("fatto")


def giuste(a, u):
    """Quota dei giorni della serie in cui la chiusura d'asta è entro il 10% della barra."""
    from stock.ricerca.serie_complete import barre
    b = barre(["col", "simbolo", "data", "c_r"]); b = b[b.col.isin(set(u.col))]
    m = b.merge(a[["sim", "g", "ch"]].rename(columns={"sim": "simbolo", "g": "data"}), on=["simbolo", "data"], how="left")
    m["ok"] = (m.ch / m.c_r - 1).abs() <= 0.10
    return m.groupby("col").agg(quota=("ok", "mean"), simbolo=("simbolo", "first"), fine=("data", "max"))


def ripesca():
    a = pd.concat([pd.read_parquet(f) for f in sorted(A.glob("b_*.parquet"))])
    u = pd.read_csv(D / "serie.csv", keep_default_na=False)
    q = giuste(a, u); poche = q[q.quota < 0.80]
    print("serie con poche aste giuste", len(poche), "su", len(q))
    for i, r in enumerate(poche.itertuples()):
        col = r.Index; f = A / f"r_{col.replace('/', '_')}.parquet"
        if f.exists(): continue
        d = scarica([r.simbolo], asof=str(r.fine.date())); d["col"] = col
        d.to_parquet(f, index=False, compression="zstd")
        if i % 25 == 0: print(i, len(poche), flush=True)
    print("fatto")


if __name__ == "__main__":
    ripesca() if sys.argv[1:] == ["ripesca"] else tutti()

"""Aste di chiusura che servono: quelle in casa (aste500, aste1500) più le mancanti per le scelte delle versioni, scaricate un giorno per volta (al massimo 19 richieste al minuto)."""
import glob, time
import numpy as np, pandas as pd, requests
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_291.dati import C, D

ULTIMA = [0.0]


def chiedi(par):
    for k in range(60):
        attesa = 3.2 - (time.time() - ULTIMA[0])
        if attesa > 0:
            time.sleep(attesa)
        ULTIMA[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/auctions", params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 + k); continue
        raise ValueError(f"{r.status_code} {r.text[:120]}")
    raise RuntimeError("troppi tentativi")


def scarica(giorno, simboli, asof):
    R, tok = [], None
    par = dict(symbols=",".join(simboli), start=f"{giorno:%Y-%m-%d}", end=f"{giorno:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip")
    if asof:
        par["asof"] = f"{giorno:%Y-%m-%d}"
    while True:
        try:
            j = chiedi({**par, **({"page_token": tok} if tok else {})})
        except ValueError:
            if len(simboli) == 1:
                return {}
            m = len(simboli) // 2
            return {**scarica(giorno, simboli[:m], asof), **scarica(giorno, simboli[m:], asof)}
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                if r["d"] == f"{giorno:%Y-%m-%d}":
                    p = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
                    if p:
                        R.append((s, p))
        tok = j.get("next_page_token")
        if not tok:
            return dict(R)


def in_casa():
    L = [pd.read_parquet(f, columns=["sim", "g", "ch"]) for c in ("aste500", "aste1500") for f in glob.glob(str(D / c / "*.parquet"))]
    d = pd.concat(L).dropna()
    return d[d.g <= "2024-12-31"].drop_duplicates(["sim", "g"], keep="last")


def pannello(giorni, cols, simboli, barra, servono):
    """barra: chiusure grezze (giorni x col, NaN dove non c'è la barra). servono: {giorno: colonne} per cui si scarica se manca.
    Rende (matrice grezza dei prezzi di rebalance: asta se entro il 10% della barra, altrimenti barra), conteggi sui soli `servono`."""
    f = C / "aste_scaricate.parquet"
    note = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["g", "sim", "ch"])
    casa = in_casa()
    tutte = pd.concat([casa, note.dropna()]).drop_duplicates(["sim", "g"], keep="last")
    tutte["g"] = pd.to_datetime(tutte.g)
    tab = tutte[tutte.g.isin(giorni)].pivot(index="g", columns="sim", values="ch").reindex(index=giorni)
    A = tab.reindex(columns=[simboli[c] for c in cols]); A.columns = cols
    b = barra.reindex(index=giorni, columns=cols)
    buona = (A / b - 1).abs() <= 0.10
    chiesti = {(pd.Timestamp(g), s) for g, s in zip(note.g, note.sim)}
    nuove, t0 = [], time.time()
    for n, (g, cc) in enumerate(sorted(servono.items())):
        mancano = sorted({simboli[c] for c in cc if not buona.at[g, c] and b.at[g, c] > 0 and (g, simboli[c]) not in chiesti})
        if not mancano:
            continue
        R = {}
        for asof in (False, True):
            resta = [s for s in mancano if s not in R]
            for i in range(0, len(resta), 100):
                R.update(scarica(g, resta[i:i + 100], asof))
        nuove += [(g, s, R.get(s, np.nan)) for s in mancano]
        if n % 10 == 0:
            pd.concat([note, pd.DataFrame(nuove, columns=note.columns)]).to_parquet(f)
            print("aste", n, len(servono), "richieste in", round(time.time() - t0), "s", flush=True)
    if nuove:
        pd.concat([note, pd.DataFrame(nuove, columns=note.columns)]).to_parquet(f)
        N = pd.DataFrame(nuove, columns=["g", "sim", "ch"]).dropna()
        if len(N):
            T = N.pivot_table(index="g", columns="sim", values="ch").reindex(index=giorni, columns=[simboli[c] for c in cols]); T.columns = cols
            A = A.where(buona, T)
            buona = (A / b - 1).abs() <= 0.10
    conta = dict(titoli_giorno=sum(1 for g, cc in servono.items() for c in cc if b.at[g, c] > 0), con_asta=sum(1 for g, cc in servono.items() for c in cc if buona.at[g, c]))
    return A.where(buona, b), conta

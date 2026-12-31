"""Prova 294: aste di chiusura dei giorni di cambio. Prima quelle già in casa, le mancanti si scaricano (una richiesta ogni 4,2 secondi: 15 al minuto).
Uso: python3 -m stock.ricerca.prova_294.aste"""
import time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_291.aste import in_casa
from stock.ricerca.prova_294.dati import C, D, calendario

ULTIMA = [0.0]


def chiedi(par):
    for k in range(40):
        time.sleep(max(0.0, 4.2 - (time.time() - ULTIMA[0])))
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


def scarica(g, simboli, asof):
    R, tok = {}, None
    par = dict(symbols=",".join(simboli), start=f"{g:%Y-%m-%d}", end=f"{g:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip")
    if asof:
        par["asof"] = f"{g:%Y-%m-%d}"
    while True:
        try:
            j = chiedi({**par, **({"page_token": tok} if tok else {})})
        except ValueError:
            if len(simboli) == 1:
                return {}
            m = len(simboli) // 2
            return {**scarica(g, simboli[:m], asof), **scarica(g, simboli[m:], asof)}
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                if r["d"] == f"{g:%Y-%m-%d}":
                    p = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
                    if p:
                        R[s] = p
        tok = j.get("next_page_token")
        if not tok:
            return R


def servono():
    """{giorno di cambio: [(col, simbolo)]}: le collegate con valore di borsa del mese del segnale e di quello prima."""
    U = pd.read_parquet(C / "universo.parquet")
    U = U[(U.n_coll_tutte > 0) & U.valore.notna()]
    K = calendario().index
    out, prima = {}, set()
    for g, x in U.groupby("g"):
        e = K[K > g][0]
        ora = set(zip(x.col, x.simbolo.str.split("~").str[0]))
        out[e] = sorted(ora | prima); prima = ora
    return out


def note():
    f = C / "aste.parquet"
    return pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["g", "sim", "ch"])


def main():
    N = note()
    casa = in_casa(); casa["g"] = pd.to_datetime(casa.g)
    vecchie = C.parent / "p291/aste_scaricate.parquet"
    if vecchie.exists():
        casa = pd.concat([casa, pd.read_parquet(vecchie).dropna()[["sim", "g", "ch"]]])
    ho = set(zip(pd.to_datetime(casa.g), casa.sim)) | set(zip(pd.to_datetime(N.g), N.sim))
    S = servono(); t0 = time.time()
    for n, (g, cc) in enumerate(sorted(S.items())):
        mancano = sorted({s for _, s in cc if (g, s) not in ho})
        R = {}
        for asof in (False, True):
            resta = [s for s in mancano if s not in R]
            for i in range(0, len(resta), 200):
                R.update(scarica(g, resta[i:i + 200], asof))
        if mancano:
            N = pd.concat([N, pd.DataFrame(dict(g=g, sim=mancano, ch=[R.get(s, float("nan")) for s in mancano]))], ignore_index=True)
        if n % 8 == 0 or n == len(S) - 1:
            N.to_parquet(C / "aste.parquet", index=False)
            print("aste", n + 1, len(S), "mancanti", len(mancano), "trovate", len(R), "secondi", round(time.time() - t0), flush=True)
    N.to_parquet(C / "aste.parquet", index=False)


if __name__ == "__main__":
    main()

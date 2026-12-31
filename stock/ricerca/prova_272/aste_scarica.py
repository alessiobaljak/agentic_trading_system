"""Aste d'apertura che servono: quelle già in casa (aste500, aste1500) più quelle mancanti, scaricate un giorno per volta.
Uso: python3 -m stock.ricerca.prova_272.aste_scarica"""
import os, sys, glob, time
import numpy as np, pandas as pd
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_272.completa import chiedi, C, D
from stock.ricerca.prova_272.dati import tavole

_V = None


def vecchie():
    global _V
    if _V is None:
        L = [pd.read_parquet(f, columns=["sim", "g", "ap"]) for c in ("aste500", "aste1500") for f in glob.glob(str(D / c / "*.parquet"))]
        d = pd.concat(L).dropna()
        d = d[d.g <= "2024-12-31"].drop_duplicates(["sim", "g"], keep="last")
        _V = d.set_index(["g", "sim"]).ap
    return _V


def scarica(giorno, simboli, asof):
    R, tok = [], None
    par = dict(symbols=",".join(simboli), start=f"{giorno:%Y-%m-%d}", end=f"{giorno:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip")
    if asof:
        par["asof"] = f"{giorno:%Y-%m-%d}"
    while True:
        try:
            j = chiedi("auctions", {**par, **({"page_token": tok} if tok else {})})
        except ValueError:
            if len(simboli) == 1:
                return {}
            m = len(simboli) // 2
            return {**scarica(giorno, simboli[:m], asof), **scarica(giorno, simboli[m:], asof)}
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                if r["d"] == f"{giorno:%Y-%m-%d}":
                    p = scegli(r.get("o"))[0]
                    if p:
                        R.append((s, p))
        tok = j.get("next_page_token")
        if not tok:
            return dict(R)


def prezzi(servono, T, nome):
    """servono: {giorno: [colonne]}. Rende {(giorno, col): (asta grezza o nan, apertura grezza della barra, fonte)}; l'asta vale solo se è entro il 10% della barra."""
    f = C / "aste_272.parquet"
    nuove = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["g", "col", "ap"])
    note = {(g, c): p for g, c, p in nuove[["g", "col", "ap"]].itertuples(index=False)}
    V = vecchie(); esito = {}; t0 = time.time()
    barra = T["o_a"] * T["c_r"] / T["c_a"]
    for n, (g, cols) in enumerate(sorted(servono.items())):
        b = barra.loc[g]
        ok = lambda p, c: p is not None and p > 0 and abs(p / b[c] - 1) <= 0.10
        mancano = []
        for c in cols:
            if not b[c] > 0:
                continue
            p = note.get((g, c))
            if p is None:
                q = V.get((g, nome[c]))
                if ok(q, c):
                    esito[g, c] = (float(q), float(b[c]), "casa"); continue
                mancano.append(c)
            else:
                esito[g, c] = (float(p), float(b[c]), "scaricata") if ok(p, c) else (np.nan, float(b[c]), "nessuna")
        for asof in (False, True):
            if not mancano:
                break
            sims = sorted({nome[c] for c in mancano})
            R = {}
            for i in range(0, len(sims), 100):
                R.update(scarica(g, sims[i:i + 100], asof))
            resta = []
            for c in mancano:
                p = R.get(nome[c])
                if ok(p, c):
                    esito[g, c] = (float(p), float(b[c]), "scaricata"); note[g, c] = float(p)
                else:
                    resta.append(c)
            mancano = resta
        for c in mancano:
            esito[g, c] = (np.nan, float(b[c]), "nessuna"); note[g, c] = np.nan
        if n % 8 == 0 or n == len(servono) - 1:
            pd.DataFrame([(a, b_, p) for (a, b_), p in note.items()], columns=["g", "col", "ap"]).to_parquet(f)
            print("aste", n + 1, len(servono), round(time.time() - t0), flush=True)
    return esito


def main():
    T, nome, cal = tavole()
    U = pd.read_parquet(C / "universo.parquet")
    K = T["c_a"].index
    mesi = sorted(U.mese.unique())
    gruppi = {m: list(U[U.mese == m].col) for m in mesi}
    servono, prima = {}, []
    for m in mesi:
        g = K[K.to_period("M") == pd.Period(m, "M") + 1][0]
        servono[g] = sorted(set(gruppi[m]) | set(prima)); prima = gruppi[m]
    print("giorni", len(servono), "| titoli-giorno", sum(map(len, servono.values())))
    E = prezzi(servono, T, nome)
    from collections import Counter
    print(Counter(v[2] for v in E.values()))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)

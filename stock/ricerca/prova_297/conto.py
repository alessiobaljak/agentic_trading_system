"""Prova 297: il conto giorno per giorno. simula(P, casi, versione) rende la serie dei rendimenti e i conteggi."""
import numpy as np
from stock.ricerca.contanti import contanti_giornalieri

CONTO0, PESO, POSTI = 10000.0, 0.08, 12
GAMBE = {1: [(-1, -1, 3)], 2: [(+1, 3, 13)], 3: [(-1, -1, 3), (+1, 3, 13)]}      # (verso, seduta d'entrata, seduta d'uscita) rispetto a D


def avanti(a):
    a = a.copy()
    for t in range(1, len(a)):
        m = np.isnan(a[t]); a[t, m] = a[t - 1, m]
    return a


def simula(P, casi, versione, aste=None, scarto=False, prestito=0.03, lotti=False):
    K, T = P.K, len(P.K)
    if not hasattr(P, "segno"):
        P.segno = avanti(P.c); P.cont = contanti_giornalieri(K).to_numpy()
    M, c, cr = P.segno, P.c, P.cr
    giorni = np.r_[1, np.diff(K.values).astype("timedelta64[D]").astype(int)]

    def fill(t, k, sim):                               # prezzo eseguito: (corretto, grezzo)
        if np.isnan(c[t, k]): return None
        r = cr[t, k]; a = None if aste is None else aste.get((sim, K[t]))
        if aste is not None:
            if a is None or not a > 0: P.n_barra += 1
            elif abs(a / r - 1) > 0.05: P.n_lontane += 1
            else: P.n_asta += 1; return c[t, k] * a / r, a
        return c[t, k], r

    entrate = {}
    for x in casi.itertuples():
        for verso, a, b in GAMBE[versione]:
            e = x.i + a
            if 0 <= e < T: entrate.setdefault(e, []).append((verso, min(x.i + b, T - 1), x.k, x.grandezza, x.top100, P.sim.iat[x.k]))
    P.n_barra = P.n_asta = P.n_lontane = 0
    eq, pos, spy_u = CONTO0, [], 0.0
    E = np.empty(T); conta = dict(operazioni=0, comprate=0, vendute=0, posti_pieni=0, zero_quote=0, senza_prezzo=0, spese_scambi=0.0, spese_prestito=0.0, spese_debito=0.0, interessi=0.0, chiusure_margine=0, max_lordo=0.0)
    spy, spyr = P.spy_a, P.spy_r

    def spese(valore, quote, vendita, sp):
        f = 0.0043 * quote + (20.60e-6 * valore + min(0.000166 * quote, 8.30) if vendita else 0.0) + (sp * valore if scarto else 0.0)
        conta["spese_scambi"] += f
        return f

    for t in range(T):
        if t:
            lunghi = sum(p["u"] * M[t - 1, p["k"]] for p in pos if p["v"] > 0) + max(spy_u, 0) * spy[t - 1]
            corti = sum(p["u"] * M[t - 1, p["k"]] for p in pos if p["v"] < 0)
            if lotti: corti_p = sum(np.ceil(p["q"] / 100) * 100 * p["u"] * M[t - 1, p["k"]] / p["q"] for p in pos if p["v"] < 0)
            else: corti_p = corti
            inte = P.cont[t] * max(0.0, eq - lunghi)
            pre = prestito * giorni[t] / 360 * (corti_p + max(-spy_u, 0) * spy[t - 1])
            deb = 0.0675 * giorni[t] / 360 * max(0.0, lunghi - eq)
            conta["interessi"] += inte; conta["spese_prestito"] += pre; conta["spese_debito"] += deb
            eq += inte - pre - deb + sum(p["v"] * p["u"] * (M[t, p["k"]] - M[t - 1, p["k"]]) for p in pos) + spy_u * (spy[t] - spy[t - 1])
        cambiato = False
        resta = []
        for p in pos:
            if t >= p["x"]:
                f = fill(t, p["k"], p["s"]); pa, raw = f if f else (M[t, p["k"]], cr[p["e"], p["k"]])
                eq += p["v"] * p["u"] * (pa - M[t, p["k"]])
                eq -= spese(p["u"] * pa, p["q"], p["v"] > 0, 0.0002 if p["top"] else 0.0005); cambiato = True
            else: resta.append(p)
        pos = resta
        base = eq
        for verso, x, k, gr, top, s in sorted(entrate.get(t, []), key=lambda z: -z[3]):
            if x <= t: continue
            if sum(p["v"] == verso for p in pos) >= POSTI: conta["posti_pieni"] += 1; continue
            f = fill(t, k, s)
            if not f: conta["senza_prezzo"] += 1; continue
            pa, raw = f; N = PESO * base; q = N / raw
            if verso < 0:
                q = np.floor(q)
                if q < 1: conta["zero_quote"] += 1; continue
                N = q * raw
            u = N / pa
            eq += verso * u * (M[t, k] - pa) - spese(N, q, verso < 0, 0.0002 if top else 0.0005)
            pos.append(dict(v=verso, x=x, e=t, k=k, u=u, q=q, top=top, s=s, h=-verso * N / spy[t]))
            conta["operazioni"] += 1; conta["comprate" if verso > 0 else "vendute"] += 1; cambiato = True
        if cambiato or t == T - 1:
            voluto = 0.0 if t == T - 1 and not pos else sum(p["h"] for p in pos)
            if voluto < 0: voluto = -np.floor(-voluto * spy[t] / spyr[t]) * spyr[t] / spy[t]
            d = voluto - spy_u
            if abs(d) > 1e-12: eq -= spese(abs(d) * spy[t], abs(d) * spy[t] / spyr[t], d < 0, 0.0002); spy_u = voluto
        # margine
        lv = sum(p["u"] * M[t, p["k"]] for p in pos if p["v"] > 0); sv = 0.0; req = 0.25 * lv + 0.30 * abs(spy_u) * spy[t]
        for p in pos:
            if p["v"] < 0:
                val = p["u"] * M[t, p["k"]]; sv += val; prezzo = val / p["q"]
                req += max(0.30 * val, 5 * p["q"]) if prezzo >= 5 else max(val, 2.5 * p["q"])
        conta["max_lordo"] = max(conta["max_lordo"], (lv + sv + abs(spy_u) * spy[t]) / eq)
        if pos and eq < req:
            for p in pos: eq -= spese(p["u"] * M[t, p["k"]], p["q"], p["v"] > 0, 0.0005)
            pos, spy_u = [], 0.0; conta["chiusure_margine"] += 1
        E[t] = eq; assert eq > 0
    conta["finale"] = eq; conta.update(aste=P.n_asta, barra=P.n_barra, lontane=P.n_lontane)
    import pandas as pd
    s = pd.Series(np.r_[E[0] / CONTO0 - 1, E[1:] / E[:-1] - 1], index=K)
    return s, conta

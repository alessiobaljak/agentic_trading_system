"""Tre operazioni a caso (seme 43) rifatte a mano, senza il motore, e confrontate con lui. I prezzi restano in dati/p043.
python3 -m forex.ricerca.prova_043.controllo_mano"""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_043 import motore as m


def a_mano(D, valuta, lato, d0, d1):
    """lato = +1 se si compra la valuta contro dollaro. Entrata il primo giorno del mese (per 3), uscita l'ultimo (per 1)."""
    c = pd.read_csv(m.DATI / "cambi_bce.csv", index_col=0, parse_dates=True)
    px = lambda d: float(c.loc[:d, "USD"].iloc[-1] if valuta == "EUR" else c.loc[:d, "USD"].iloc[-1] / c.loc[:d, valuta].iloc[-1])
    b = pd.read_csv(m.DATI / "tassi_bri.csv", index_col=0, parse_dates=True); e = pd.read_csv(m.DATI / "tassi_euro.csv", index_col=0, parse_dates=True)
    def tasso(v, d):
        ieri = d - pd.Timedelta(days=1)
        if v == "EUR":
            s = e["DFR"] if ieri > pd.Timestamp("2008-10-31") else e["MRR_FR"].fillna(e["MRR_MBR"])
        elif v == "JPY":
            s = b["JPY"].dropna()
            return 0.0 if len(s.loc[ieri - pd.Timedelta(days=5):ieri]) == 0 else float(s.loc[:ieri].iloc[-1]) / 100
        else: s = b[v]
        return float(s.loc[:ieri].dropna().iloc[-1]) / 100
    p = m.PAIR[valuta]
    tutti = pd.bdate_range("2016-01-01", "2024-12-31")
    ore = pd.DatetimeIndex([pd.Timestamp(g.year, g.month, g.day, 8, 30, tz="America/New_York") for g in tutti])
    media = float((spese.differenza(p, ore) - 0.00007).sum() / len(ore))
    scarto = 0.00002 if valuta in "EUR GBP JPY CHF AUD NZD CAD NOK SEK".split() else 0.0001
    p0, p1 = px(d0), px(d1); soldi = 0.375 * 10000; q = soldi / p0
    costo_diff = soldi * (2 * media * 3 + 0.00007) / 2 + q * p1 * (2 * media + 0.00007) / 2
    costo_scarto = soldi * scarto * 3 + q * p1 * scarto
    marg = {"CZK": .02, "HUF": .02, "ZAR": .02, "MXN": .02, "PLN": .02}.get(valuta, .0075)
    inc = pag = 0.0; prime = []
    for d in pd.bdate_range(d0, d1 - pd.Timedelta(days=1)):
        if (d.month, d.day) in ((12, 25), (1, 1)): continue
        n = 3 if d.dayofweek == (3 if valuta == "CAD" else 2) else 1
        r, rusd = tasso(valuta, d), tasso("USD", d)
        x = q * px(d) * (lato * (r - rusd) - marg) / 360 * n
        inc += max(x, 0); pag += min(x, 0)
        if len(prime) < 3 or (n == 3 and len(prime) < 4): prime.append((str(d.date()), n, px(d), r, rusd, x))
    return dict(prezzo=lato * q * (p1 - p0), int_incassati=inc, int_pagati=pag, differenza=-costo_diff, scarto=-costo_scarto), dict(p0=p0, p1=p1, media_mercato=media, q=q, notti=prime)


def main():
    D = m.Dati(); rng = np.random.default_rng(43); br = m.freno(D, m.C15)
    bce = D.cal.intersection(D.bce); mesi = sorted({(d.year, d.month) for d in bce}); presi = []; scartati = 0
    while len(presi) < 3:
        a, mm = mesi[rng.integers(len(mesi))]; g = bce[(bce.year == a) & (bce.month == mm)]
        if br.loc[br.index.isin(g), "chiuso"].any(): scartati += 1; continue
        lista = m.composizione(D, g[0], m.C15, 4)[0]
        v = list(lista)[rng.integers(len(lista))]; lato = lista[v]
        # le tre insieme devono avere un acquisto, una vendita, un cambio col dollaro davanti e uno col dollaro dietro
        if len(presi) == 2 and (len({x[1] for x in presi} | {lato}) < 2 or len({x[0] in m.DIRETTE for x in presi} | {v in m.DIRETTE}) < 2): continue
        presi.append((v, lato, g[0], g[-1]))
    righe = []
    for v, lato, d0, d1 in presi:
        mano, det = a_mano(D, v, lato, d0, d1)
        R = m.simula(D, da=d0, a=d1, con_freno=False)
        r = R["episodi"].set_index("coppia").loc[m.PAIR[v]]
        diff = max(abs(mano[x] - r[x] * r["conto"]) for x in m.VOCI)
        print(v, "comprata" if lato > 0 else "venduta", d0.date(), d1.date(), "scarto massimo dal motore $ %.6f" % diff)
        righe.append(f"{v} lato {lato} entrata {d0.date()} uscita {d1.date()} ora 14:15 Francoforte\n  {det}\n  a mano   { {k: round(x, 4) for k, x in mano.items()} }\n  motore   { {x: round(float(r[x] * r['conto']), 4) for x in m.VOCI} }\n")
    (m.DATI / "controllo_mano.txt").write_text("\n".join(righe))


if __name__ == "__main__":
    main()

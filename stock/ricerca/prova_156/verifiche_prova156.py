"""Verifiche automatiche della prova 156.

    PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_156.verifiche_prova156
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_156 import prova as P

LIMITE = pd.Timestamp("2024-12-31")


def nessun_dato_dal_2025(D):
    n = 0
    for f in list(P.DATI.glob("nav_*.csv")) + list(P.DATI.glob("yahoo_*.csv")) + [P.RIS / "serie_2016_2024.csv"]:
        assert pd.read_csv(f, index_col=0, parse_dates=True).index.max() <= LIMITE, f.name
        n += 1
    for f in P.DATI.glob("alpaca_*.csv.gz"):
        ora = pd.to_datetime(pd.read_csv(f, index_col=0).index, utc=True)
        assert ora.max().tz_localize(None).normalize() <= LIMITE, f.name
        n += 1
    assert all(g <= "2024-12-31" for x in json.loads((P.DATI / "splits.json").read_text()).values() for g in x)
    assert D["cal"].max() <= LIMITE
    print("   file controllati:", n)


def nessuno_sguardo_avanti(D):
    """Si stravolgono prezzi e valori dopo una data X: segnali fino a X ed entrate/uscite fino a X+1 non devono cambiare."""
    originale = P.leggi
    rng = np.random.default_rng(1)
    for X in ("2016-06-15", "2018-12-26", "2020-03-18", "2022-09-30", "2024-05-10"):
        x = pd.Timestamp(X)

        def sporco(nome, x=x):
            d = originale(nome).copy()
            dopo = d.index > x
            for c in d.columns:
                d[c] = d[c].astype(float)
                d.loc[dopo, c] = d.loc[dopo, c] * rng.uniform(0.7, 1.3, dopo.sum())
            return d

        P.leggi = sporco
        try:
            E = P.carica()
        finally:
            P.leggi = originale
        i = int(D["cal"].searchsorted(x, side="right")) - 1
        assert np.allclose(E["s"][: i + 1], D["s"][: i + 1], equal_nan=True), X
        for v in P.VAR:
            a, b = P.eventi(D, v), P.eventi(E, v)
            entrate = lambda ev: sorted((j, e) for j, e, _ in ev if e <= i + 1)
            uscite = lambda ev: sorted((j, e, u) for j, e, u in ev if u <= i + 1 and u < len(D["cal"]) - 1)
            assert entrate(a) == entrate(b), (v, X, "entrate")
            assert uscite(a) == uscite(b), (v, X, "uscite")


def regole_dei_posti(D):
    for v, p in P.VAR.items():
        ev = P.eventi(D, v)
        T = len(D["cal"])
        n = np.zeros(T, int)
        for j, e, u in ev:
            assert e < u or e == T - 1
            if not p.get("settimanale"):
                assert u - e <= P.TENUTA
                assert D["s"][e - 1, j] * p["verso"] <= -p["soglia"] + 1e-12
            n[e:u] += 1
        assert n.max() <= p["posti"], (v, n.max())
        for j in range(P.NF):
            suoi = sorted((e, u) for k, e, u in ev if k == j)
            assert all(a[1] <= b[0] for a, b in zip(suoi, suoi[1:])), (v, P.FONDI[j])


def conto_a_mano(D):
    """Segnale e una sola operazione rifatti leggendo i file da capo, senza le funzioni del programma."""
    ev = [e for e in P.eventi(D, "V1") if D["cal"][e[1]] >= pd.Timestamp("2019-06-01")]
    j, e, u = ev[0]
    f, c = P.FONDI[j], P.COPPIE[P.FONDI[j]]

    def csv(nome):
        return pd.read_csv(P.DATI / nome, index_col=0, parse_dates=True)

    yf_, yc, spy, nav = csv(f"yahoo_{f}.csv"), csv(f"yahoo_{c}.csv"), csv("yahoo_SPY.csv"), csv(f"nav_{f}.csv")["nav"].dropna()
    for g, r in json.loads((P.DATI / "splits.json").read_text())[f].items():
        nav[nav.index < g] /= r
    d = (yf_["Close"] / nav).dropna() - 1
    t = D["cal"][e - 1]
    k = d.index.get_loc(t)
    s = d.iloc[k] - np.median(d.iloc[k - 60:k])
    assert abs(s - D["s"][e - 1, j]) < 1e-12 and s <= -0.005
    giorni = D["cal"][e - 1: u + 2]
    a_spy, a_f, a_c = (x["AdjClose"].reindex(giorni) for x in (spy, yf_, yc))
    for senza in (True, False):
        conto = P.simula(D, [(j, e, u)], dal=e, senza_costi=senza)
        qs = 1.0 / a_spy.iloc[0]
        qf = qc = 0.0
        valore, debiti = 1.0, [0.0, 0.0]
        for i in range(1, len(giorni)):
            gg = (giorni[i] - giorni[i - 1]).days
            corto = -qc * a_c.iloc[i - 1]
            v = valore + qs * (a_spy.iloc[i] - a_spy.iloc[i - 1]) + qf * (a_f.iloc[i] - a_f.iloc[i - 1]) + qc * (a_c.iloc[i] - a_c.iloc[i - 1])
            if not senza:
                v -= debiti[0] * 0.0675 / 360 * gg + corto * 0.005 / 360 * gg
            if i == 1:                                   # entrata: fondo comprato, coppia venduta, SPY riportato al 100%
                nqf, nqc, nqs = 0.10 * v / a_f.iloc[i], -0.10 * v / a_c.iloc[i], v / a_spy.iloc[i]
            elif giorni[i] == D["cal"][u]:               # uscita
                nqf, nqc, nqs = 0.0, 0.0, v / a_spy.iloc[i]
            else:
                nqf, nqc, nqs = qf, qc, qs
            if not senza:
                df, dc, ds = (nqf - qf) * a_f.iloc[i], (nqc - qc) * a_c.iloc[i], (nqs - qs) * a_spy.iloc[i]
                v -= abs(df) * 0.0005 + (abs(dc) + abs(ds)) * 0.0002 + 0.0000206 * sum(max(-z, 0) for z in (df, dc, ds))
            qf, qc, qs = nqf, nqc, nqs
            debiti = [debiti[1], max(0.0, qf * a_f.iloc[i] + qs * a_spy.iloc[i] - v)]
            assert abs((v / valore - 1) - conto["netto"].loc[giorni[i]]) < 1e-12, (senza, giorni[i], v / valore - 1, conto["netto"].loc[giorni[i]])
            valore = v
    print(f"   operazione rifatta: {f}/{c} segnale {t.date()} (s {s:+.4f}), entrata {D['cal'][e].date()}, uscita {D['cal'][u].date()}")


def senza_eventi_e_lo_spy(D):
    x = P.simula(D, [], senza_costi=True)["netto"]
    assert np.allclose(x, D["spy"].reindex(x.index), atol=1e-13)


def quanto_scarto_resta(D):
    """Solo descrittivo (nessun rendimento): lo scarto `s` la sera del segnale, quella dell'entrata e quella dell'uscita."""
    ev = [e for e in P.eventi(D, "V1") if D["cal"][e[1]] >= pd.Timestamp("2016-01-01")]
    m = lambda f: float(np.nanmean([D["s"][f(e, u), j] for j, e, u in ev]))
    out = {"s_al_segnale": m(lambda e, u: e - 1), "s_all_entrata": m(lambda e, u: e), "s_all_uscita": m(lambda e, u: u)}
    (P.RIS / "scarto_medio.json").write_text(json.dumps(out, indent=1))
    print("  ", {k: round(v, 5) for k, v in out.items()})


def main():
    D = P.carica()
    for f in (nessun_dato_dal_2025, nessuno_sguardo_avanti, regole_dei_posti, senza_eventi_e_lo_spy, conto_a_mano, quanto_scarto_resta):
        f(D)
        print("passa:", f.__name__)


if __name__ == "__main__":
    main()

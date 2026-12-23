"""Verifiche della prova 153. Lancio: python3 -W ignore -m stock.ricerca.prova_153.verifiche_prova153"""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_088 import prova as P88
from stock.ricerca.prova_153 import prova as P


def cal_finto(n=80, da="2020-01-02"):
    return pd.bdate_range(da, periods=n)


def serie(cal, spy=0.0, tit=0.0):
    z = lambda v: pd.Series([np.nan] + [v] * (len(cal) - 1), index=cal)
    return {"SPY": z(spy), "IEF": z(tit), "TLT": z(tit), "TYD": z(tit)}


def t_finestre():
    cal, *_ = P.carica()
    per = cal.to_period("M")
    for a, b in P.finestre("V1", cal):
        assert b - a == 3 and per[b] != (per[b + 1] if b + 1 < len(cal) else None)
    assert all(b - a == 5 for a, b in P.finestre("V5", cal))
    assert P.finestre("V6", cal)[0][0] - P.finestre("V1", cal)[0][0] == 10
    assert P.finestre("V1", cal) == P88.finestre("V3", cal) and P.finestre("V5", cal) == P88.finestre("V1", cal)


def t_interessi_giorni_di_calendario():
    """Prezzi fermi, costi zero: l'interesse e' 1 * 6,75% / 360 per ogni giorno di calendario fra apertura e chiusura."""
    cal = cal_finto()
    zero = {s: 0.0 for s in P.COSTO}
    sec, P.SEC = P.SEC, 0.0
    try:
        d = P.simula("V1", cal, serie(cal), fin=[(3, 8)], costo=zero, inizio=0)
    finally:
        P.SEC = sec
    giorni = (cal[8] - cal[3]).days
    atteso = (1 + 0.0675 / 360 * (cal[4] - cal[3]).days)
    assert d["giorni_debito"].sum() == giorni
    debito = 1.0
    for i in range(4, 9):
        debito *= 1 + 0.0675 / 360 * (cal[i] - cal[i - 1]).days
    assert abs((1 + d["x"]).prod() - (1 - (debito - 1))) < 1e-12 and atteso > 1
    assert (d["x"].iloc[8:] == 0).all() and (d["x"].iloc[:3] == 0).all()


def t_costi_e_pesi():
    cal = cal_finto()
    d = P.simula("V1", cal, serie(cal), fin=[(3, 6)], tasso=0.0, inizio=0)
    assert abs(d["leva"].iloc[2] - 2.0) < 1e-12 and abs(d["leva"].iloc[5] - 1.0) < 1e-12
    e1 = 1 / (1 + 0.0002)
    assert abs(d["x"].iloc[2] - (e1 - 1)) < 1e-7   # piu' il costo minimo sullo SPY rimesso al 100%
    assert abs((1 + d["x"]).prod() - e1 * (1 - e1 / e1 * (0.0002 + P.SEC))) < 1e-7
    d3 = P.simula("V3", cal, serie(cal), fin=[(3, 6)], tasso=0.5, inizio=0)
    assert d3["interessi"].abs().sum() < 1e-12 and abs(d3["leva"].max() - 1) < 1e-12


def t_senza_finestre_e_spy():
    cal, r, _, _ = P.carica()
    d = P.simula("V1", cal, r, fin=[])
    assert float((d["x"] - d["spy"]).abs().max()) < 1e-12


def t_quote_ferme():
    """Titolo +1% al giorno, SPY fermo, niente costi ne' debito: il guadagno e' composto sul titolo (quote non ritoccate)."""
    cal = cal_finto()
    sec, P.SEC = P.SEC, 0.0
    try:
        d = P.simula("V1", cal, serie(cal, 0.0, 0.01), fin=[(3, 6)], tasso=0.0, costo={s: 0.0 for s in P.COSTO}, inizio=0)
    finally:
        P.SEC = sec
    assert abs((1 + d["x"]).prod() - 1.01 ** 3) < 1e-12


def t_conto_contro_calcolo_diretto():
    """V1 senza costi ne' debito, una finestra vera: conto = SPY + IEF comprati alla chiusura di T-3."""
    cal, r, _, y = P.carica()
    a, b = [f for f in P.finestre("V1", cal) if cal[f[1]] == pd.Timestamp("2020-02-28")][0]
    sec, P.SEC = P.SEC, 0.0
    try:
        d = P.simula("V1", cal, r, fin=[(a, b)], tasso=0.0, costo={s: 0.0 for s in P.COSTO}, inizio=a - 1)
    finally:
        P.SEC = sec
    s, i = y["SPY"]["AdjClose"].reindex(cal), y["IEF"]["AdjClose"]
    atteso = (s.iloc[b] / s.iloc[a] + i.iloc[b] / i.iloc[a] - 1) * s.iloc[a] / s.iloc[a - 1]
    assert abs((1 + d["x"].iloc[: b - a + 1]).prod() - atteso) < 1e-10


def t_periodo_chiuso():
    cal, r, c, y = P.carica()
    assert max(d.index.max() for d in y.values()) <= vault.FINE_SVILUPPO and c.index.max() <= vault.FINE_SVILUPPO
    for f in list(P.DATI.glob("*.csv")) + list(P.RIS.glob("*.csv")):
        d = pd.read_csv(f)
        col = "data" if "data" in d.columns else d.columns[0]
        if f.name.startswith("controllo"):
            continue
        assert pd.to_datetime(d[col]).max() <= vault.FINE_SVILUPPO, f.name


def t_ora_1540_neutra():
    """Con rapporti 15:40/chiusura tutti 1 il risultato e' identico."""
    cal, r, _, _ = P.carica()
    uno = {(i, s): 1.0 for i in range(len(cal)) for s in P.COSTO}
    a, b = P.simula("V1", cal, r), P.simula("V1", cal, r, ora=uno)
    assert float((a["x"] - b["x"]).abs().max()) < 1e-12


if __name__ == "__main__":
    prove = [v for k, v in sorted(globals().items()) if k.startswith("t_")]
    fallite = 0
    for f in prove:
        try:
            f(); print("ok  ", f.__name__)
        except Exception as e:
            fallite += 1; print("ERR ", f.__name__, repr(e))
    print(f"{len(prove) - fallite}/{len(prove)} passate")

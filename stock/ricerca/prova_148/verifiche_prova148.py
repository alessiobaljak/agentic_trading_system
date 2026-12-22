"""Verifiche della prova 148 sui conti (dati finti) e sui file prodotti. Lancio:
python3 -B -W ignore -m stock.ricerca.prova_148.verifiche_prova148"""
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_148 import prova as P
from stock.ricerca.prova_148.lega import classe, una_per_252

QUI = Path(__file__).resolve().parent
CAL = pd.bdate_range("2016-01-04", periods=400)
ZERO = np.zeros(400)


def finti(prezzo=100.0):
    idx = pd.DatetimeIndex([CAL[0] - pd.Timedelta(days=4)]).append(CAL)
    return {s: pd.DataFrame({"o": prezzo, "c": prezzo}, index=idx) for s in ("SPY", "SSO", "AGG")}


def ev(nome, quando, o=10.0, c=10.0, fino=None):
    idx = CAL if fino is None else CAL[:fino]
    return P.evento(nome, nome, pd.Timestamp(quando), pd.DataFrame({"o": o, "c": c}, index=idx), CAL)


def test_ingresso_dopo_accettazione_e_tenuta():
    e = ev("A", CAL[10] + pd.Timedelta(hours=8))
    assert e["e"] == 11                                   # anche se accettato prima dell'apertura
    x, d = P.conto(CAL, finti(), [e], ZERO, None, 1.0, 126, False, 0)
    assert d["operazioni"][0][2:4] == (11, 137)
    costo = P.TETTO * (2 * (P.COMMISSIONE + P.SCARTO) + P.SEC)
    assert abs(np.prod(1 + x) - (1 - costo)) < 1e-6 and d["pesi_max"] == P.TETTO


def test_peso_con_molti_eventi():
    evs = [ev(f"E{i}", CAL[5]) for i in range(20)]
    _, d = P.conto(CAL, finti(), evs, ZERO, None, 0.5, 126, False, 0)
    assert abs(d["pesi_max"] - 0.025) < 1e-12 and d["peso_eventi"].max() < 0.5005


def test_fondo_sparito():
    e = ev("A", CAL[10], fino=50)
    assert e["sparito"] and e["fine"] == 49
    _, d = P.conto(CAL, finti(), [e], ZERO, None, 1.0, 126, False, 0)
    assert d["operazioni"][0][3] == 49 and d["operazioni"][0][6] == "sparito"


def test_guadagno_della_posizione():
    o = pd.Series(10.0, index=CAL)
    c = pd.Series(10.0, index=CAL)
    o.iloc[137:] = 12.0
    c.iloc[137:] = 12.0
    c.iloc[136] = 10.0
    e = P.evento("A", "A", CAL[10], pd.DataFrame({"o": o, "c": c}), CAL)
    x, d = P.conto(CAL, finti(), [e], ZERO, None, 1.0, 126, False, 0)
    assert abs((np.prod(1 + x) - 1) - 0.05 * 0.2) < 0.0004 and abs(x.iloc[137] - 0.05 * 0.2) < 2e-4


def test_corti_e_debito():
    e = ev("A", CAL[10])
    e["beta"] = (1.0, 0.0)
    _, d = P.conto(CAL, finti(), [e], ZERO, None, 1.0, 126, True, 0)
    assert abs(d["prestito"] - 0.05 * 0.03 * (CAL[137] - CAL[11]).days / 360) < 2e-5 and d["debito"] == 0
    evs = [ev(f"E{i}", CAL[5]) for i in range(20)]
    _, d = P.conto(CAL, finti(), evs, ZERO, ("SPY", 1.0), 0.5, 126, False, 0)
    assert 0.0675 * 0.5 * (CAL[131] - CAL[6]).days / 360 * 0.9 < d["debito"] < 0.0675 * 0.52 * 200 / 360


def test_interessi_sui_contanti():
    x, _ = P.conto(CAL, finti(), [], np.full(400, 0.0001), None, 1.0, 126, False, 0)
    assert np.allclose(x, 0.0001)


def test_classe_e_una_per_252():
    assert classe("Preferred Income Fund (Name of Issuer) Common Shares") == "comune"
    assert classe("X Fund (Name of Issuer) Auction Rate Preferred") == "non comune"
    t = pd.DataFrame({"cik": [1, 1, 1], "quando": [CAL[0], CAL[100], CAL[260]]})
    assert list(una_per_252(t, CAL).index) == [0, 2]


def test_file_prodotti():
    s = pd.read_csv(QUI / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(s)
    t = pd.read_csv(QUI / "dati" / "eventi_controllati.csv", parse_dates=["quando"])
    op = pd.read_csv(QUI / "risultati" / "operazioni_V1.csv", parse_dates=["entrata", "uscita"]).merge(t[["accesso", "quando", "cik"]])
    assert (op.entrata > op.quando.dt.normalize()).all() and op.entrata.max() <= vault.FINE_SVILUPPO
    for _, g in op.sort_values("entrata").groupby("cik"):
        assert (g.entrata.diff().dropna().dt.days >= 350).all()
    assert len(pd.read_csv(QUI / "varianti.csv")) >= 6


if __name__ == "__main__":
    fatte = 0
    for nome, f in list(globals().items()):
        if nome.startswith("test_"):
            if nome == "test_file_prodotti" and not (QUI / "risultati" / "tabella.csv").exists():
                print("saltata (prima del calcolo):", nome)
                continue
            f()
            fatte += 1
    print("verifiche superate:", fatte)

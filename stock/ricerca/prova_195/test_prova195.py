"""Prova 195: tre controlli brevi. python3 -m pytest stock/ricerca/prova_195/test_prova195.py -q"""
import numpy as np, pandas as pd
from stock.ricerca.prova_195 import dati as A, prova as P


def _societa(extra=()):
    R = []
    for k in range(24):                                  # 24 trimestri da marzo 2011, quello di giugno il più forte
        m = 2011 * 12 + 2 + 3 * k; R.append((A.fine_mese(m) + np.timedelta64(40, "D"), m, 1, 0, 100.0 + k + (500 if m % 12 == 5 else 0)))
    R += list(extra); x = pd.DataFrame(R, columns=["accettato", "mese", "qtrs", "pref", "value"]); x["accettato"] = pd.to_datetime(x.accettato); x = x.sort_values("accettato", kind="stable")
    return A.Societa(x.assign(tag="NetIncomeLoss", dk=False, fine=x.accettato))


def _punti(soc, T):
    s = soc.serie(T); return A.punteggio(s, A.trimestre(s, np.datetime64("2016-07-25")))


def test_valore_accettato_dopo_la_decisione_non_cambia_il_punteggio():
    T = pd.Timestamp("2017-07-10 16:00"); prima = _punti(_societa(), T)
    dopo = _punti(_societa([(np.datetime64("2017-07-11"), 2016 * 12 + 5, 1, 0, -1e9), (np.datetime64("2017-07-10T16:01"), 2014 * 12 + 5, 1, 0, -1e9)]), T)
    assert prima == 18.0 and dopo == prima
    assert _punti(_societa([(np.datetime64("2017-07-10T15:00"), 2014 * 12 + 5, 1, 0, -1e9)]), T) != prima       # prima della decisione invece conta


def test_quarto_trimestre_anno_meno_tre():
    x = pd.DataFrame(dict(accettato=pd.to_datetime(["2015-05-01", "2015-08-01", "2015-11-01", "2016-02-20"]), mese=[2015 * 12 + 2, 2015 * 12 + 5, 2015 * 12 + 8, 2015 * 12 + 11],
                          qtrs=[1, 1, 1, 4], pref=[0, 0, 0, 0], value=[1.0, 2.0, 3.0, 10.0], tag="NetIncomeLoss", dk=[False, False, False, True], fine=pd.Timestamp("2015-12-31")))
    assert A.Societa(x).serie(pd.Timestamp("2016-03-01"))[2015 * 12 + 11] == 4.0


def test_conto_posti_e_uscita():
    n = 10; P_ = np.ones((n, 25)) * 10.0; P_[5:, :] = 11.0; B = np.ones((n, 25), bool); S = np.ones(n) * 100.0
    L = [dict(e=2, x=6, col=c, ordine=float(c)) for c in range(25)]
    r, a, o = P.simula(L, P_, B, S, 0)
    assert a[2] == 20 and a[5] == 20 and a[6] == 0 and {x["col"] for x in o} == set(range(5, 25))
    assert abs(np.prod(1 + r) - 1.1) < 0.005

"""Prove del codice della prova 26 (nessun dato scaricato). Lancio: python3 -m pytest stock/ricerca/prova_026/test_prova26.py -q"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_026 import segnali26 as sg
from stock.ricerca.prova_026.griglia import griglia


def sub(*acc):
    return [["8-K", "2.02,9.01", a[:10], a, "x"] for a in acc]


def test_griglia():
    g = griglia()
    assert len(g) == 31 and len({v["nome"] for v in g}) == 31


def test_pulizia_venerdi_e_sera():
    # 2024-03-15 e' venerdi'; 21:00 UTC = 17:00 New York (ora legale): sera, reazione lunedi' 18
    lst = sg.comunicati(sub("2024-03-15T21:00:00.000Z", "2024-03-20T12:00:00.000Z", "2024-04-30T12:00:00.000Z"))
    assert lst[0]["venerdi"] and lst[0]["sera"] and str(lst[0]["g"]) == "2024-03-18"
    assert len(lst) == 2          # il secondo e' a meno di 20 giorni dal primo: scartato
    assert not lst[1]["venerdi"]


def test_8ka_esclusi():
    s = sub("2024-03-15T12:00:00.000Z") + [["8-K/A", "2.02", "2024-03-20", "2024-03-20T12:00:00.000Z", "y"]]
    assert len(sg.comunicati(s)) == 1


def test_ritardo_anno():
    lst = sg.comunicati(sub("2022-02-02T12:00:00.000Z", "2023-02-02T12:00:00.000Z", "2024-02-20T12:00:00.000Z"))
    assert sg.ritardo_anno(lst, 1) == 1.0       # 365 - 364
    assert sg.ritardo_anno(lst, 2) == 19.0      # 383 - 364
    assert sg.ritardo_anno(lst, 0) is None


def test_ritardo_media():
    lst = sg.comunicati(sub("2020-02-04T12:00:00.000Z", "2021-02-04T12:00:00.000Z", "2022-02-04T12:00:00.000Z", "2023-02-14T12:00:00.000Z"))
    assert sg.ritardo_media(lst, 3) == 10.0
    assert sg.ritardo_media(lst, 2) is None


def test_gamba_spy_identica_alla_22():
    from stock.ricerca.prova_022.prova import gamba_spy as g22
    from stock.ricerca.prova_026.prova import gamba_spy as g26

    class P:
        pass
    p = P()
    n = 60
    p.date = pd.bdate_range("2020-01-01", periods=n)
    p.spy = 100 + np.cumsum(np.random.default_rng(1).normal(size=n))
    d = p.date.to_numpy("datetime64[D]").astype(np.int64)
    p.giorni_di_calendario = np.concatenate([[1], np.diff(d)]).astype(float)
    att = np.zeros(n, bool)
    att[10:40] = True
    for H in (1, 5):
        a, b = g22(att, H, p, 10), g26(att, H, p, 10, -1)
        for k in a:
            assert np.allclose(a[k].to_numpy(), b[k].to_numpy())

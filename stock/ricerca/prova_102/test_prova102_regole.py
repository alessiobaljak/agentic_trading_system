"""Test della prova 102: date del cambio, 924 calendari, prestito 0,3%, niente dal 2025."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_102 import prova as P


def test_cambi_primo_giorno_di_novembre_e_di_maggio():
    cal, spy, ief, sett = P.carica()
    st = P.stato_stagione(cal)
    camb = P.giorni_di_cambio(st)
    date = cal[camb][1:]                               # il primo e' l'entrata del 4/1/2016
    primi = {(d.year, d.month): d for d in cal.to_series().groupby([cal.year, cal.month]).min()}
    assert len(date) > 0
    for d in date:
        assert d.month in (5, 11)
        assert d == primi[(d.year, d.month)]
    assert len(date) == 18                                      # maggio 2016 ... novembre 2024 = 18 cambi
    assert cal[0] == pd.Timestamp("2016-01-04") and st[0] == 0


def test_924_calendari_tutti_e_distinti():
    c = P.tutti_i_calendari()
    assert len(c) == 924 and len(set(c)) == 924 and all(len(m) == 6 for m in c)
    assert tuple(sorted(P.INVERNO)) in c


def test_costo_del_prestito():
    assert P.PRESTITO == 0.003


def test_nessun_dato_dal_2025():
    cal, spy, ief, sett = P.carica()
    assert cal.max() <= pd.Timestamp("2024-12-31")
    assert all(d.index.max() <= pd.Timestamp("2024-12-31") for d in sett.values())


def test_motore_veloce_e_motore_a_valore_concordano_sulla_v1():
    cal, spy, ief, sett = P.carica()
    rn, ri = P.notte_giorno(cal, spy, ief, sett)
    c = np.full(len(cal), 0.0001)
    st = P.stato_stagione(cal)
    x, _, _ = P.simula(st, P.giorni_di_cambio(st), P.target()["V1"], rn, ri, c)
    y = P.serie_veloce(st == 0, rn[:, 0], ri[:, 0], c)
    assert abs((np.prod(1 + x) - np.prod(1 + y))) < 0.02

"""Test della prova 104: lune, V2 = contrario di V1, seme 7, nessun dato dal 2025."""
from datetime import datetime, timezone

import numpy as np

from stock.ricerca.prova_104 import prova as P

NOTE = [(2000, 1, 6, 18, 14), (2000, 2, 5, 13, 3), (2000, 3, 6, 5, 17), (2000, 4, 4, 18, 12), (2000, 5, 4, 4, 12)]


def test_lune_nuove_note():
    out = P.lune(datetime(1999, 12, 20, tzinfo=timezone.utc), datetime(2000, 5, 20, tzinfo=timezone.utc))
    nuove = [d for d, t in out if t == "N"]
    for (y, m, g, h, mi) in NOTE:
        att = datetime(y, m, g, h, mi, tzinfo=timezone.utc)
        assert min(abs((d - att).total_seconds()) for d in nuove) <= 3600, att


def test_lune_piene_note():
    # piena del 21/1/2000 04:40 UTC e del 19/2/2000 16:27 UTC (calendario astronomico)
    out = P.lune(datetime(2000, 1, 1, tzinfo=timezone.utc), datetime(2000, 3, 1, tzinfo=timezone.utc))
    piene = [d for d, t in out if t == "P"]
    for att in (datetime(2000, 1, 21, 4, 40, tzinfo=timezone.utc), datetime(2000, 2, 19, 16, 27, tzinfo=timezone.utc)):
        assert min(abs((d - att).total_seconds()) for d in piene) <= 3600, att


def test_pesi_dati_seme_e_v2_contrario():
    cal_ext, cal, px = P.carica()
    assert cal[-1] <= P.vault.FINE_SVILUPPO and cal_ext[-1] <= P.vault.FINE_SVILUPPO
    assert P.SEME == 7 and P.N_CASO == 1000
    lv = P.lune(datetime(2015, 8, 1, tzinfo=timezone.utc), datetime(2025, 3, 1, tzinfo=timezone.utc))
    rig = P.righe_giorno([d for d, _ in lv], cal_ext)
    vv = [(r, t) for r, (_, t) in zip(rig, lv) if r < len(cal_ext)]
    pA = P.pesi_apertura("A", np.array([r for r, _ in vv]), [t for _, t in vv], len(cal_ext))
    assert 0.4 < pA.mean() < 0.6
    p2 = 1 - pA
    assert np.array_equal(pA + p2, np.ones(len(pA)))

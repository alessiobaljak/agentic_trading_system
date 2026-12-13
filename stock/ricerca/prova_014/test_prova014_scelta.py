import numpy as np

from stock.ricerca.prova_014.prova import scegli, MIN_TITOLI


def test_scelta_e_parita_alfabetica():
    n = 150
    seg = np.zeros(n)             # tutti uguali: parità, vincono i primi in ordine alfabetico (indici bassi)
    lun, cor = scegli(seg, np.ones(n, bool), 50)
    assert list(lun) == list(range(50)) and list(cor) == list(range(50))
    seg = np.arange(n, dtype=float)
    lun, cor = scegli(seg, np.ones(n, bool), 25)
    assert set(lun) == set(range(n - 25, n)) and set(cor) == set(range(25))


def test_pochi_titoli_o_non_validi():
    seg = np.arange(MIN_TITOLI - 1, dtype=float)
    assert scegli(seg, np.ones(len(seg), bool), 50) is None
    seg = np.arange(200, dtype=float)
    valido = np.ones(200, bool)
    valido[150:] = False
    seg[0] = np.nan
    lun, cor = scegli(seg, valido, 50)
    assert 0 not in set(lun) | set(cor) and max(lun) < 150

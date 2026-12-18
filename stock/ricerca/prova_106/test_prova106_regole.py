"""Test della prova 106: D usa solo dati fino alla chiusura del segnale, V3 contrario di V1, seme 7, nessun dato dal 2025, ordine all'apertura dopo."""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_106 import prova as P


def _cal():
    return pd.bdate_range("2014-01-01", "2016-06-30")


def test_D_usa_solo_i_dati_fino_alla_chiusura_del_segnale():
    cal = _cal()
    g = np.random.default_rng(1)
    r, s = 100 * np.cumprod(1 + g.normal(0, .01, len(cal))), 100 * np.cumprod(1 + g.normal(0, .01, len(cal)))
    i0 = [i for i in P.ultimi_di_mese(cal, "2015-12", "2015-12")][0]
    a = P.differenza(r, s, cal, i0, 12)
    r2, s2 = r.copy(), s.copy()
    r2[i0 + 1:] = 1e6
    s2[i0 + 1:] = 1e-3
    assert P.differenza(r2, s2, cal, i0, 12) == a
    assert P.sopra_media(s, i0) == P.sopra_media(s2, i0)


def test_V3_e_il_contrario_della_V1():
    for D in (-0.05, 0.0, 0.03):
        a, b = P.peso_tendenza(D), P.peso_tendenza(D, contrario=True)
        assert a != b and a[0] == b[1] and a[1] == b[0]


def test_ordine_all_apertura_dopo():
    pos = P.posizioni(10, {3: (1.0, 0.0)}, iniziale=(0.0, 1.0))
    assert pos[3, 1] == 1.0 and pos[4, 0] == 1.0


def test_il_corto_paga_il_prestito_e_i_costi_solo_se_cambia():
    n = 5
    pos = np.tile([1.0, -1.0], (n, 1))
    z = np.zeros((n, 2))
    x, costo, ordini = P.serie_conto(pos, z, z, np.zeros(n), np.array([1.0, -1.0]))
    assert np.allclose(costo, 0) and not ordini.any()
    assert np.allclose(x, -P.PRESTITO / P.GIORNI)
    x0, _, _ = P.serie_conto(pos, z, z, np.zeros(n), np.array([1.0, -1.0]), prestito=0.0)
    assert np.allclose(x0, 0)


def test_seme_e_periodo_chiuso():
    assert P.SEME == 7 and P.FINE == "2024-12-31"
    spy, tot, ap, cl = P.carica()
    assert spy.index.max() <= vault.FINE_SVILUPPO and tot.index.max() <= vault.FINE_SVILUPPO

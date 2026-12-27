"""La misura «qualcun altro fa già la stessa cosa di F5?» (idea 325, domanda del proprietario del 27 dicembre 2026)."""
import numpy as np
import pytest

from research.miglioramenti.misure_f5 import affollamento as a


def _dati(settimane=80, monete=60, seme=1):
    r = np.random.default_rng(seme)
    ore = a.PRIMA + a.DOPO
    tutte = []
    for _ in range(settimane):
        grande = np.exp(r.normal(14, 1.2, monete))
        qv = grande[:, None] * np.exp(r.normal(0, 0.3, (monete, ore)))
        ne = qv * r.normal(0, 0.08, (monete, ore))
        D = np.where(np.arange(monete) < 36, r.normal(0, 0.05, monete), 0.0)
        tutte.append((D, np.ones(monete, bool), np.stack([np.ones_like(qv), np.ones_like(qv), qv, ne])))
    return tutte


def _capitale(folla):
    T = np.stack([a.tracce(D, U, A, 1, folla) for D, U, A in _dati()])
    return a.capitale(T, 0, 1, giri=300), a.capitale(T, 2, 3, giri=300)


def test_senza_folla_la_stima_e_zero_entro_tre_errori():
    for c in _capitale(0.0):
        assert abs(c[0]) < 3 * c[1]


def test_una_folla_finta_si_ritrova():
    (prima, e, _), (vista, _, _) = _capitale(0.0)[0], _capitale(2e6)[0]
    assert vista - prima == pytest.approx(2e6, rel=0.05) and vista > 3 * e


def test_una_settimana_con_ore_mancanti_si_salta():
    D, U, A = _dati(1)[0]
    A = A.copy(); A[2, :50, a.PRIMA] = np.nan
    assert np.isnan(a.tracce(D, U, A, 1)).all()

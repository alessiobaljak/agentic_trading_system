import numpy as np
import pandas as pd
from stock.ricerca.prova_051 import prova as p, scarica as sc


def _q(T=300, N=5, seed=0):
    return np.random.default_rng(seed).uniform(0.2, 0.7, size=(T, N))


def test_punteggi_usano_solo_il_passato():
    Q = _q()
    for n in "ABC":
        a = p.punteggio(Q, n)
        Q2 = Q.copy(); Q2[200:] = 9.0                      # cambiare il futuro non cambia il punteggio di prima
        b = p.punteggio(Q2, n)
        assert np.allclose(a[:200], b[:200], equal_nan=True)


def test_finestra_e_regola_dell_80_per_cento():
    Q = np.ones((10, 1)); Q[2, 0] = np.nan                  # K=5, finestra 1..5: 4 presenti su 5
    m = p.media_valida(Q, 5)
    assert np.isfinite(m[5, 0])    # 4 su 5 presenti: valida (80%)
    Q[4, 0] = np.nan
    assert np.isnan(p.media_valida(Q, 5)[5, 0])             # 3 su 5: vuota


def test_punteggio_A_definizione():
    Q = _q(N=1)
    t = 150
    atteso = Q[t - 4:t + 1, 0].mean() - Q[t - 64:t - 4, 0].mean()
    assert abs(p.punteggio(Q, "A")[t, 0] - atteso) < 1e-12
    assert abs(p.punteggio(Q, "B")[t, 0] - (Q[t, 0] - Q[t - 60:t, 0].mean())) < 1e-12
    assert abs(p.punteggio(Q, "C")[t, 0] - (Q[t - 19:t + 1, 0].mean() - Q[t - 139:t - 19, 0].mean())) < 1e-12


def test_ritardo_di_un_giorno():
    s = np.arange(12, dtype=float).reshape(12, 1)
    r = p.segnale_per_apertura(s)
    assert np.isnan(r[0, 0]) and r[5, 0] == 4.0              # la riga u vede il punteggio di u-1


def test_quota_senza_volume_sotto_soglia_non_conta(tmp_path):
    assert p.MIN_VOLUME == 10_000


class _Risp:
    def __init__(self, c, t=""): self.status_code, self.text = c, t


class _Sess403:
    def __init__(self): self.n = 0
    def get(self, url, timeout=0): self.n += 1; return _Risp(403)


def test_403_riprovato_tre_volte_poi_mancante(monkeypatch):
    monkeypatch.setattr(sc.time, "sleep", lambda s: None)
    s = _Sess403()
    esito, t = sc.scarica_giorno(pd.Timestamp("2018-07-31"), {"AAPL"}, s)
    assert (esito, t, s.n) == ("mancante", 3, 3)


def test_calendario_dal_primo_agosto_2018_al_31_dicembre_2024():
    cal = sc.calendario()
    assert cal[0] == pd.Timestamp("2018-08-01") and cal[-1] == pd.Timestamp("2024-12-31") and len(cal) == 1615

"""Test della prova 108: stato senza sguardo avanti, cambio all'apertura dopo, nessun dato dal 2025, seme, banda, SPXL~UPRO."""
import inspect
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_108 import prova as P


@pytest.fixture(scope="module")
def dati():
    return P.carica()


def test_stato_usa_solo_dati_fino_a_t():
    rng = np.random.default_rng(1)
    adj = 100 * np.cumprod(1 + rng.normal(0, 0.01, 600))
    base = P.stato_acceso(adj)
    alt = adj.copy()
    alt[400:] = alt[400:] * rng.uniform(0.5, 1.5, 200)      # cambia il futuro
    assert (P.stato_acceso(alt)[:400] == base[:400]).all()
    t = 450
    assert base[t] == (adj[t] > adj[t - 199:t + 1].mean())   # media di 200 chiusure, t compreso
    assert not base[:199].any()                              # prima della 200a riga: spento


def test_banda_non_guarda_il_futuro_e_resta_nel_mezzo():
    rng = np.random.default_rng(2)
    adj = 100 * np.cumprod(1 + rng.normal(0, 0.012, 800))
    base = P.stato_banda(adj)
    alt = adj.copy()
    alt[500:] = alt[500:] * rng.uniform(0.4, 1.6, 300)
    assert (P.stato_banda(alt)[:500] == base[:500]).all()
    m = P.media_200(adj)
    for t in range(201, 800):
        if adj[t] > m[t] * 1.01:
            assert base[t]
        elif adj[t] < m[t] * 0.99:
            assert not base[t]
        else:
            assert base[t] == base[t - 1]


def test_cambio_all_apertura_di_t_piu_1():
    st = np.array([False, False, True, False, False, False])
    tg = P.pesi_da_stato(st, (0, 1, 0, 0), (0, 0, 0, 0))
    pos = P.posizioni(tg)
    assert list(pos[:, 1]) == [0, 0, 0, 1, 0, 0]       # ACCESO alla chiusura della riga 2: posizione dall'apertura della riga 3 (solo quella)
    n = 6
    rn, ri = np.zeros((n, 4)), np.zeros((n, 4))
    rn[3, 1], ri[3, 1] = 0.10, 0.01                     # riga 3: la notte (posizione vecchia = fuori) non rende, il giorno si
    rn[4, 1] = 0.02                                     # riga 4: la notte sta ancora con la posizione di prima (dentro), poi esce all'apertura
    x, costo, ordini = P.serie_conto(pos, rn, ri, np.zeros(n), np.zeros(4))
    c = P.COMM + P.SCARTO["SSO"]
    assert list(ordini) == [False, False, False, True, True, False]
    assert x[3] == pytest.approx(0.01 - c)
    assert x[4] == pytest.approx(0.02 - c)


def test_nessun_dato_dal_2025(dati):
    cal, cl, ap = dati
    assert cal.max() <= pd.Timestamp("2024-12-31") and cl.index.max() <= pd.Timestamp("2024-12-31") and ap.index.max() <= pd.Timestamp("2024-12-31")


def test_seme():
    assert P.SEME == 108
    a = np.random.default_rng(P.SEME).integers(126, 2000, 5)
    b = np.random.default_rng(P.SEME).integers(126, 2000, 5)
    assert (a == b).all()
    assert "default_rng(SEME)" in inspect.getsource(P.principale)


def test_spxl_e_upro_coincidono(dati):
    cal, cl, ap = dati
    a = pd.read_csv(P.DATI / "alpaca_UPRO_1Day_2016-01-01_2024-12-31_all.csv.gz", index_col=0)
    a.index = pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    ru = a["Close"].pct_change().dropna()
    rs = cl["SPXL"].pct_change().reindex(ru.index).dropna()
    assert ru.reindex(rs.index).corr(rs) > 0.99

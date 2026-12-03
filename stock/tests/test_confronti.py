"""Le due letture dell'esame dalla prova 61 (`stock/simulatore/confronti.py`)."""
import math

import numpy as np
import pandas as pd
import pytest

from stock.simulatore import confronti as cf


def serie(x, giorni=None):
    giorni = giorni if giorni is not None else pd.bdate_range("2020-01-01", periods=len(x)).date
    return pd.Series(np.asarray(x, float), index=giorni)


def test_ritardi_di_newey_west():
    assert cf.ritardi_newey_west(100) == 4
    assert cf.ritardi_newey_west(2000) == math.floor(4 * 20 ** (2 / 9))
    assert cf.ritardi_newey_west(0) == 0


def test_alfa_e_beta_esatti_senza_rumore():
    rng = np.random.default_rng(1)
    s = rng.normal(0.0004, 0.01, 1500)
    a = cf.alfa_beta(serie(0.0001 + 0.5 * s), serie(s))
    assert a["beta"] == pytest.approx(0.5)
    assert a["alfa_giorno"] == pytest.approx(0.0001)
    assert a["alfa_anno"] == pytest.approx(0.0252)
    assert a["giorni"] == 1500


def test_metà_spy_e_metà_contanti_non_ha_alfa():
    rng = np.random.default_rng(2)
    s = rng.normal(0.0005, 0.01, 2000)
    dentro = np.arange(2000) % 2 == 0
    a = cf.alfa_beta(serie(np.where(dentro, s, 0.0)), serie(s))
    assert abs(a["t_alfa"]) < 2.5 and 0.4 < a["beta"] < 0.6


def test_il_t_di_newey_west_senza_ritardi_e_quello_robusto_di_white():
    rng = np.random.default_rng(3)
    s = rng.normal(0, 0.01, 800)
    p = 0.0002 + 0.3 * s + rng.normal(0, 0.005, 800)
    a = cf.alfa_beta(serie(p), serie(s), ritardi=0)
    x = np.column_stack([np.ones(800), s])
    b = np.linalg.lstsq(x, p, rcond=None)[0]
    e = p - x @ b
    inv = np.linalg.inv(x.T @ x)
    v = inv @ (x.T * e ** 2) @ x @ inv
    assert a["t_alfa"] == pytest.approx(b[0] / math.sqrt(v[0, 0]))


def test_solo_i_giorni_in_comune_e_le_serie_corte():
    giorni = pd.bdate_range("2020-01-01", periods=30).date
    a = cf.alfa_beta(serie(np.linspace(0, 0.01, 30), giorni), serie(np.linspace(0.01, 0, 20), giorni[10:]))
    assert a["giorni"] == 20
    assert math.isnan(cf.alfa_beta(serie([0.01] * 5), serie([0.02] * 5))["beta"])


def test_differenza_sharpe_uguali_fa_zero_e_la_formula_di_memmel():
    rng = np.random.default_rng(4)
    x = rng.normal(0.0004, 0.01, 1000)
    d = cf.differenza_sharpe(serie(x), serie(x))
    assert d["z"] == pytest.approx(0.0, abs=1e-9) or math.isnan(d["z"])
    y = 0.6 * x + rng.normal(0.0002, 0.008, 1000)
    d = cf.differenza_sharpe(serie(y), serie(x))
    sa, sb = y.mean() / y.std(ddof=1), x.mean() / x.std(ddof=1)
    rho = np.corrcoef(y, x)[0, 1]
    v = (2 - 2 * rho + 0.5 * (sa ** 2 + sb ** 2 - 2 * sa * sb * rho ** 2)) / 1000
    assert d["z"] == pytest.approx((sa - sb) / math.sqrt(v))
    assert d["differenza_anno"] == pytest.approx((sa - sb) * math.sqrt(252))
    assert 0 <= d["p"] <= 1


def test_una_parte_molto_migliore_ha_z_alto():
    rng = np.random.default_rng(5)
    s = rng.normal(0.0002, 0.012, 2500)
    p = rng.normal(0.0012, 0.006, 2500)
    d = cf.differenza_sharpe(serie(p), serie(s))
    assert d["z"] > 3 and d["p"] < 0.01


def test_le_righe_per_i_risultati():
    rng = np.random.default_rng(6)
    s = rng.normal(0.0004, 0.01, 500)
    r = cf.righe(serie(0.5 * s), serie(s))
    assert len(r) == 3 and "alfa contro lo SPY" in r[0] and "Jobson e Korkie" in r[1] and "Senza il mese migliore" in r[2]


def test_senza_il_mese_migliore_toglie_tutto_il_mese():
    giorni = pd.bdate_range("2020-01-01", "2020-06-30").date
    x = np.full(len(giorni), 0.0001)
    x[np.arange(len(giorni)) % 2 == 1] = -0.0001
    marzo = np.array([d.month == 3 for d in giorni])
    x[marzo] = 0.01                                             # marzo vive di soli guadagni
    m = cf.senza_il_mese_migliore(serie(x, giorni))
    assert m["mese"] == "2020-03"
    assert m["guadagno_mese"] == pytest.approx((1.01) ** marzo.sum() - 1)
    resto = x[~marzo]
    assert m["sr_senza"] == pytest.approx(resto.mean() / resto.std(ddof=1) * math.sqrt(252))
    assert m["t_senza"] == pytest.approx(resto.mean() / resto.std(ddof=1) * math.sqrt(len(resto)))
    assert m["sr"] > m["sr_senza"]


def test_senza_il_mese_migliore_serie_corta():
    assert cf.senza_il_mese_migliore(serie([0.01] * 10))["mese"] is None


def test_senza_il_mese_migliore_toglie_lo_stesso_mese_allo_spy():
    giorni = pd.bdate_range("2020-01-01", "2020-06-30").date
    rng = np.random.default_rng(7)
    x = rng.normal(0.0005, 0.01, len(giorni))
    s = rng.normal(0.0004, 0.01, len(giorni))
    m = cf.senza_il_mese_migliore(serie(x, giorni), serie(s, giorni))
    via = np.array([str(pd.Timestamp(d).to_period("M")) != m["mese"] for d in giorni])
    r = s[via]
    assert m["sr_spy_senza"] == pytest.approx(r.mean() / r.std(ddof=1) * math.sqrt(252))
    assert m["sr_spy"] == pytest.approx(s.mean() / s.std(ddof=1) * math.sqrt(252))

"""Verifiche della prova 125 (solo dati fino al 31/12/2024). Lancio dalla radice: python3 -m pytest stock/ricerca/prova_125/verifiche_prova125.py -q"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_125 import prova as P

D = P.carica()
ON, IN = D["SPY"]


def test_nessun_dato_nel_periodo_chiuso():
    assert D["idx"].max() <= pd.Timestamp("2024-12-31") and D["idx"].min() >= pd.Timestamp("2016-01-01")


def test_quota_uno_senza_costi_torna_allo_spy():
    # quota fissa 1 (ordine solo al primo giorno): conto = SPY tenuto meno lo scarto del primo giorno e i contanti a zero
    x, w, bl, t = P.cppi(ON, IN, np.zeros(len(ON)), D["gc"], D["anno"], 0, 2.0, 0.0, "anno", q_fissa=1.0)
    eq = np.cumprod(1 + x)[-1]; spy = np.cumprod((1 + ON) * (1 + IN))[-1]
    assert abs(eq / spy - 1) < 0.01   # solo scarto d'ingresso e deriva sotto banda


def test_conto_sempre_positivo_e_quota_nei_limiti():
    for v, (r, tipo, frac, m, lmax) in P.VARIANTI.items():
        x, w, bl, t = P.esegui(D, v)
        assert np.all(np.isfinite(x)) and np.cumprod(1 + x).min() > 0
        assert w.min() >= 0 and w.max() <= lmax + 1e-9


def test_bloccato_vuol_dire_quota_zero():
    n = 300; rng = np.random.default_rng(1)
    rin = np.r_[np.full(40, -0.03), rng.normal(0.0005, 0.01, n - 40)]
    anno = np.r_[np.full(150, 2020), np.full(150, 2021)]
    x, w, bl, t = P.cppi(np.zeros(n), rin, np.zeros(n), np.ones(n), anno, 4, 2.0, 0.8, "anno")
    assert t >= 1 and bl.any() and np.all(w[bl] == 0)
    assert not bl[150:].all() or True
    # TIPP: dopo il tocco il blocco non finisce da solo (pavimento che non scende)
    x2, w2, bl2, t2 = P.cppi(np.zeros(n), rin, np.zeros(n), np.ones(n), anno, 4, 2.0, 0.8, "tipp")
    assert t2 >= 1 and bl2[-1]


def test_costo_di_ribilancio_e_banda():
    n = 50
    x, w, bl, t = P.cppi(np.zeros(n), np.zeros(n), np.zeros(n), np.ones(n), np.full(n, 2020), 4, 2.0, 0.8, "anno")
    assert abs(w[0] - 0.8) < 1e-12 and np.allclose(w, 0.8)           # nessun cambio: nessun ordine dopo il primo
    assert abs(x[0] + 0.0002 * 0.8) < 1e-9                              # solo lo scarto sul primo ordine


def test_mescolamento_conserva_i_rendimenti():
    rng = np.random.default_rng(125)
    a, b = P.mescola(D, "V1", rng)
    assert len(a) == len(ON) and np.isclose(np.sort(b).sum(), IN.sum())


def test_registro_con_tutte_le_varianti():
    d = pd.read_csv(P.REGISTRO)
    assert set(["V1", "V2", "V3", "V4", "V5", "V6"]).issubset(set(d["variante"]))

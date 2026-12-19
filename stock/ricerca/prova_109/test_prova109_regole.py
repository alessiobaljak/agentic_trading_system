"""Prova 109: i controlli chiesti dalle regole (D e filtro solo con dati fino a D+1; nessuna entrata prima di D+1; seme 109; niente dal 2025; il tetto non guarda i risultati)."""
import copy
import numpy as np
import pandas as pd
import pytest
from stock.ricerca.prova_109 import prova as P


@pytest.fixture(scope="module")
def d():
    return P.carica()


@pytest.fixture(scope="module")
def ev(d):
    return P.eventi_validi(d)


def test_filtro_usa_solo_dati_fino_a_D_piu_1(d, ev):
    v = ev[ev["ok"]].head(60)
    for r in v.itertuples():
        Craw, doll, val = d.Craw.copy(), d.dollari.copy(), d.valido.copy()
        Craw[r.i1 + 1:, :] = np.nan; doll[r.i1 + 1:, :] = np.nan; val[r.i1 + 1:, :] = False
        assert P.filtro_entrata(Craw, doll, val, r.s, r.i1)[:2] == P.filtro_entrata(d.Craw, d.dollari, d.valido, r.s, r.i1)[:2]
        assert P.filtro_entrata(Craw, doll, val, r.s, r.i1)[3] == d.Craw[r.i1, r.s]


def test_nessuna_entrata_prima_di_D_piu_1(d, ev):
    v = ev[ev["ok"]]
    assert (d.cal[v["i1"].to_numpy()] > pd.DatetimeIndex(v["D"])).all()
    assert (v["i1"] == v["p"] + 1).all()
    sc, _ = P.seleziona(d, P.cand_da(ev, d), 63)
    assert all(d.cal[e["i1"]] > pd.Timestamp(e["D"]) for e in sc)


def test_seme_109_riproducibile(d, ev):
    assert P.SEME == 109
    base = P.cand_da(ev, d)
    a, _ = P.cand_controllo(d, base, 63, P.SEME)
    b, _ = P.cand_controllo(d, base, 63, P.SEME)
    assert [(c["symbol"], c["i1"]) for c in a] == [(c["symbol"], c["i1"]) for c in b]
    orig = {(z["symbol"], z["D"]): z["i1"] for z in base}
    assert all(250 <= abs(c["i1"] - orig[(c["symbol"], c["D"])]) <= 750 for c in a)


def test_nessun_dato_dal_2025(d):
    lim = pd.Timestamp("2024-12-31")
    assert d.cal.max() <= lim and d.eventi_tutti["ex_date"].max() <= lim


def test_tetto_non_guarda_i_risultati(d, ev):
    base = P.cand_da(ev, d)
    a, _ = P.seleziona(d, base, 63)
    d2 = copy.copy(d)
    d2.Pf = np.random.default_rng(1).random(d.Pf.shape) + 1; d2.Csplit = d2.Pf.copy(); d2.Craw = d2.Pf.copy()
    b, _ = P.seleziona(d2, base, 63)
    assert [(c["symbol"], c["i1"]) for c in a] == [(c["symbol"], c["i1"]) for c in b]
    for t in range(d.T):
        assert sum(1 for e in a if e["i1"] <= t < e["ex"]) <= P.TETTO


def test_conto_corto_che_scende_guadagna():
    class F: pass
    f = F(); T = 400
    f.cal = pd.bdate_range("2015-06-01", periods=T); f.T = T; f.T0 = int(f.cal.searchsorted(pd.Timestamp("2016-01-01")))
    f.col = {"X": 0, "SPY": 1}
    f.Pf = np.ones((T, 2)); f.Pf[f.T0 + 11:, 0] = 0.9           # il titolo cala del 10% dopo l'entrata
    sc = [dict(s=0, i1=f.T0 + 10, ex=f.T0 + 20, dv=6e6, symbol="X", D=f.cal[f.T0 + 9], anno=2016)]
    x, evo = P.simula(f, sc, "SPY", cont=np.zeros(T - f.T0))
    e = evo[0]
    assert 0.0045 < e["pnl"] < 0.0050          # 5% x 10% = 0,5%, meno il prestito (20% l'anno per 10 giorni su 5%)
    assert 0 < e["costo"] < 0.0015

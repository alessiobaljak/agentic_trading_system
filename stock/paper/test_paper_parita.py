"""Paper 60-61: le quote e i rendimenti del motore del paper sono quelli di prova.py, sui dati di sviluppo (2016-2024, mai il periodo chiuso)."""
import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.ricerca import vault
from stock.ricerca.prova_060 import prova as P60
from stock.ricerca.prova_061 import prova as P61


@pytest.fixture(scope="module")
def d60():
    try:
        return P60.carica()
    except FileNotFoundError:
        pytest.skip("dati della prova 60 assenti (stock/ricerca/dati/)")


@pytest.fixture(scope="module")
def d61():
    try:
        return P61.carica()
    except FileNotFoundError:
        pytest.skip("dati della prova 61 assenti (stock/ricerca/dati/)")


@pytest.mark.parametrize("v", [1, 5])
def test_parita_prova60(d60, v):
    spy = d60["SPY"]
    assert spy.index[-1] <= vault.FINE_SVILUPPO
    rif = P60.conto(P60.VARIANTI[v], spy, d60["DFF"], d60["DTB3"])
    dec = pd.Timestamp("2016-01-08")                      # prima decisione della prova (primo ultimo-giorno-di-settimana dal 2016)
    q, _, mio = A.linea_60(spy, d60["DFF"], d60["DTB3"], P60.VARIANTI[v], dec)
    assert mio.index[0] == rif.index[0]
    c = rif.index.intersection(mio.index)
    assert len(c) == len(rif) == len(mio)
    assert np.allclose(mio.loc[c, "E"], rif.loc[c, "E"], atol=1e-12)
    assert np.allclose(mio.loc[c, "netto"], rif.loc[c, "netto"], atol=1e-12)
    for g in ("2016-03-15", "2018-02-13", "2020-03-24", "2022-06-21", "2024-08-13"):   # alcuni giorni: stessa quota tenuta
        assert np.isclose(mio.loc[g, "E"], rif.loc[g, "E"])


@pytest.mark.parametrize("v", [1, 2])
def test_parita_prova61(d61, v):
    spy = d61["SPY"]
    assert spy.index[-1] <= vault.FINE_SVILUPPO
    df_r, _, pos_r, od_r = P61.serie_variante(d61, v)
    t0 = od_r.index[0]                                     # primo fine mese con segnali: la prova parte da zero li'
    bers, od, pos, _, mio = A.linea_61(spy, d61["fondi"], d61["DFF"], P61.VARIANTI[v], t0)
    pd.testing.assert_frame_equal(od.astype(float), od_r.astype(float), check_freq=False, check_names=False)
    c = mio.index
    assert np.allclose(pos.loc[c].to_numpy(), pos_r.loc[c].to_numpy(), atol=1e-12)
    assert np.allclose(mio["gamba_netto"], df_r.loc[c, "netto"], atol=1e-12)
    assert np.allclose(mio["gamba_lordo"], df_r.loc[c, "lordo"], atol=1e-12)
    spy_r = spy["AdjClose"].pct_change()
    assert np.allclose(mio["netto"].iloc[1:], (spy_r.loc[c] + df_r.loc[c, "netto"]).iloc[1:], atol=1e-12)   # l'insieme dal secondo giorno
    for g in ("2016-02-01", "2018-07-02", "2020-04-01", "2022-10-03", "2024-06-03"):  # alcuni giorni: stesse posizioni
        assert np.allclose(pos.loc[g].to_numpy(), pos_r.loc[g].to_numpy())

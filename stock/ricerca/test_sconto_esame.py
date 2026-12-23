"""Lo sconto per le versioni provate dentro l'esame (decisione del proprietario del 17/12/2026, messa nel codice il 23/12/2026)."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C


def _serie(media, seme=7, n=2268):
    g = np.random.default_rng(seme).normal(0, 0.01, n)
    return pd.Series(g - g.mean() + media, index=pd.bdate_range("2016-01-04", periods=n))


def test_senza_versioni_avvisa_e_non_cambia_i_numeri():
    with pytest.warns(UserWarning, match="senza lo sconto"):
        r = E.esame(_serie(0.0006))
    assert r["esame"]["sconto"] is None


def test_lo_sconto_abbassa_la_probabilita_e_decide():
    x = _serie(0.0004); versioni = [0.1, 0.3, -0.2, 0.5, E.sharpe(x)]
    r = E.esame(x, sharpe_versioni=versioni, n_versioni=40); s = r["esame"]["sconto"]
    assert s["versioni"] == 40 and s["probabilita"] < s["probabilita_senza"]
    n = min(r["in_vigore"]["giorni_efficaci"], len(x)); m = r["misure"]
    assert s["probabilita"] == pytest.approx(C.sharpe_corretto(m["sharpe"], n, m["asimmetria"], m["curtosi"], versioni, 40))
    piu = E.esame(x, sharpe_versioni=versioni, n_versioni=4000)["esame"]["sconto"]["probabilita"]
    assert piu < s["probabilita"]
    assert any("sconto" in k for k in E.esame(_serie(0.0001), sharpe_versioni=versioni, n_versioni=40)["esame"]["motivi"])


def test_una_versione_sola_non_basta():
    with pytest.raises(ValueError):
        E.esame(_serie(0.0004), sharpe_versioni=[0.6])

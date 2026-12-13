"""Test della prova 39: tabella dei costi, fasce, motore con costo per titolo identico all'originale con la stima, controllo con la stima."""
import json
from pathlib import Path

import numpy as np
import pytest

from stock.ricerca.prova_039 import costi as cs

QUI = Path(__file__).parent


def test_tabella_costi():
    t = cs.tabella()
    assert len(t) == 8
    assert 1.4e-4 < t[("rango 1-25", "chiusura")] < 1.6e-4
    assert t[("rango 251-500", "apertura")] > t[("rango 251-500", "chiusura")]
    for f in cs.FASCE:
        assert t[(f, "apertura")] > t[(f, "chiusura")]


def test_fasce_e_fuori_elenco():
    t = cs.tabella()
    R = np.array([[0, 24, 25, 99, 100, 249, 250, 499, 500, np.nan]])
    c = cs.costo_da_rango(R, "chiusura", t)[0]
    attesi = [t[(f, "chiusura")] for f in (cs.FASCE[0],) * 2 + (cs.FASCE[1],) * 2 + (cs.FASCE[2],) * 2 + (cs.FASCE[3],) * 4]
    assert np.allclose(c, attesi)


def test_simula_con_costo_stima_uguale_originale():
    from stock.ricerca.prova_018 import fabbrica as fb
    from stock.ricerca.prova_039 import lancia as la
    rng = np.random.default_rng(1)
    T, N = 60, 30
    C = 50 * np.cumprod(1 + rng.normal(0, 0.01, (T, N)), axis=0)
    top = np.zeros((T, N), bool); top[:, :10] = True
    import pandas as pd
    p = fb.Pannello(date=pd.bdate_range("2020-01-01", periods=T), simboli=np.array([f"S{i}" for i in range(N)]), O=C, C=C, V=C * 1e6,
                    ammessi=np.ones((T, N), bool), top100=top, spy=C[:, 0])
    sig = rng.normal(size=(T, N))
    P, prima = fb.posizioni(sig, p)
    a = la._orig_simula(P, 5, p, prima)
    p.extra["lato"] = np.where(top, fb.COSTO_TOP100, fb.COSTO_ALTRE)
    b = la.simula(P, 5, p, prima)
    assert np.allclose(a["netta"].to_numpy(), b["netta"].to_numpy(), atol=0, rtol=1e-12)


@pytest.mark.skipif(not (QUI / "risultati/sintesi.json").exists(), reason="prova non ancora lanciata")
def test_controllo_con_la_stima():
    s = json.loads((QUI / "risultati/sintesi.json").read_text())
    assert s["controllo_max_totale"] < 1e-9


@pytest.mark.skipif(not (QUI / "varianti.csv").exists(), reason="prova non ancora lanciata")
def test_486_varianti_due_modi():
    import pandas as pd
    d = pd.read_csv(QUI / "varianti.csv")
    assert len(d) == 972 and d.groupby("modo_costo").size().to_dict() == {"misurato": 486, "stima": 486}
    assert d.groupby("prova_origine").size().to_dict() == {4: 6, 6: 6, 18: 222, 21: 504, 31: 234}

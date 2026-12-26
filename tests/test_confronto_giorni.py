"""Il confronto di tutte le strategie dallo stesso giorno (research/miglioramenti/confronto, 26 dicembre 2026)."""
from pathlib import Path

import pandas as pd
import pytest

from research.miglioramenti.confronto import confronto_giorni as c


def test_ogni_strategia_si_legge_dallo_stato_di_oggi():
    v = c.leggi_stato((Path(__file__).resolve().parents[1] / "docs" / "state.md").read_text(encoding="utf-8"))
    assert set(v) == set(c.ORDINE) and all(x > 0 for x in v.values())
    assert v["Demo 2 (F5 tendenza, tetto 50%)"] < 5000 < v["F5"]                  # il demo parte da 1.000, il paper da 10.000


def test_i_giorni_di_rialzo_e_di_ribasso_si_separano():
    g = pd.date_range("2026-12-21", periods=4)
    eq = pd.DataFrame({"A": [100.0, 110.0, 99.0, 99.0]}, index=g)
    me = pd.DataFrame({"media": [0.02, -0.01, 0.03]}, index=g[:3])
    r, s, su = c.tabelle(eq, me)
    assert su == 2 and list(r["A"].round(6)) == [0.1, -0.1, 0.0]
    assert s.loc["A", "mercato che sale"] == pytest.approx(0.1) and s.loc["A", "mercato che scende"] == pytest.approx(-0.1)
    assert s.loc["A", "totale"] == pytest.approx(-0.01)


def test_un_giorno_senza_valore_non_si_unisce_al_dopo():
    g = pd.to_datetime(["2026-12-21", "2026-12-23", "2026-12-24"])
    r, _, _ = c.tabelle(pd.DataFrame({"A": [100.0, 120.0, 132.0]}, index=g), pd.DataFrame({"media": [0.01] * 4}, index=pd.date_range("2026-12-21", periods=4)))
    assert list(r.index) == [g[1]] and r["A"].iloc[0] == pytest.approx(0.1)

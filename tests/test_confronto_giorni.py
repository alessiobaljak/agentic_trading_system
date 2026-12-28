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


def test_i_conti_sul_mercato_vero_si_leggono_dalla_loro_sezione():
    t = ("- F5: equity: **$11,000.00**\n" + c.SEZIONE_MERCATO + " (1.000 USDT)\n- F5: acceso, equity 1,012.50 (+1.25%), 3 long\n"
         "- Ordini sotto il prezzo, 4 ore: acceso, equity 1,000.00 (+0.00%)\n  - ultima ora: 23 ordini\n- G1: non ancora partito\n"
         "- mercato demo, letture pubbliche: regole: 746 voci\n\n## Altro\n- G1: acceso, equity 5.00 (+0.00%)\n")
    assert c.leggi_mercato(t) == {"F5": 1012.5, "Ordini sotto il prezzo, 4 ore": 1000.0}


def test_i_conti_nuovi_partono_da_mille_il_28_dicembre(monkeypatch, tmp_path):
    monkeypatch.setattr(c, "EQUITY_MERCATO", tmp_path / "e.csv")
    monkeypatch.setattr(c, "aggiorna_equity", lambda file, primo, leggi, colonne: pd.DataFrame({"F5": [1010.0]}, index=[primo]))
    t = c.aggiorna_mercato_vero()
    assert list(t.index) == list(pd.date_range("2026-12-28", periods=2)) and list(t["F5"]) == [1000.0, 1010.0]
    monkeypatch.setattr(c, "aggiorna_equity", lambda *a: pd.DataFrame())
    assert len(c.aggiorna_mercato_vero()) == 0

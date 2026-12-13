"""Test della prova 42: voto del credito senza guardare avanti, combinazioni, periodo chiuso."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_042 import prova as p


def test_segnale_media_e_prodotto():
    w = pd.Series([1.0, 0.5, 0.0])
    v = pd.Series([1.0, 0.0, 1.0])
    assert list(p.segnale(w, v, "media")) == [1.0, 0.25, 0.5]
    assert list(p.segnale(w, v, "prodotto")) == [1.0, 0.0, 0.0]


def test_voto_credito_media_include_t_e_non_guarda_avanti(monkeypatch):
    idx = pd.bdate_range("2020-01-01", periods=10)
    h = pd.DataFrame({"AdjClose": np.arange(1.0, 11.0)}, index=idx)
    monkeypatch.setattr(p, "scarica", lambda: h)
    monkeypatch.setattr(p.pd, "read_csv", lambda *a, **k: pd.DataFrame({"AdjClose": np.ones(10)}, index=idx))
    v = p.voto_credito(idx, 3)
    assert v.iloc[:2].isna().all() and (v.iloc[2:] == 1.0).all()   # C cresce: sempre sopra la media dei 3 giorni
    h2 = h.copy()
    h2.iloc[-1] = 0.001   # cambiare l'ultimo giorno non cambia i voti passati
    monkeypatch.setattr(p, "scarica", lambda: h2)
    assert (p.voto_credito(idx, 3).iloc[:-1].dropna() == 1.0).all()


def test_periodo_chiuso():
    from stock.ricerca import vault
    s = pd.Series(1.0, index=pd.to_datetime(["2024-12-31", "2025-01-02"]))
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(s)

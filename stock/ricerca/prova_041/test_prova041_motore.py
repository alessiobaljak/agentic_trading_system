"""Test della prova 41: combinazioni, voto della struttura a termine, ordine all'apertura, periodo chiuso."""
import pandas as pd
import pytest

from stock.ricerca.prova_041 import prova as p


def test_segnale_media_e_prodotto():
    w = pd.Series([1.0, 0.5, 0.0])
    v = pd.Series([1.0, 0.0, 1.0])
    assert list(p.segnale(w, v, "media")) == [1.0, 0.25, 0.5]
    assert list(p.segnale(w, v, "prodotto")) == [1.0, 0.0, 0.0]


def test_voto_S_stretto_e_senza_dati(monkeypatch):
    idx = pd.bdate_range("2020-01-01", periods=4)
    def fake(path, **k):
        n = str(path)
        vals = [19.0, 20.0, 21.0, float("nan")] if "VIX3M" not in n else [20.0] * 4
        return pd.DataFrame({"Close": vals}, index=idx)
    monkeypatch.setattr(p.pd, "read_csv", fake)
    v = p.voto_S(idx, 1.0)
    assert v.iloc[0] == 1.0 and v.iloc[1] == 0.0 and v.iloc[2] == 0.0 and pd.isna(v.iloc[3])


def test_ordine_apertura_shift_tre():
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    assert pd.isna(p.pos_apertura(s).iloc[2]) and p.pos_apertura(s).iloc[3] == 1.0


def test_periodo_chiuso():
    from stock.ricerca import vault
    s = pd.Series(1.0, index=pd.to_datetime(["2024-12-31", "2025-01-02"]))
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(s)

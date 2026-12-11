import pandas as pd
import pytest

from stock import vault


def test_taglia_toglie_il_periodo_chiuso():
    s = pd.Series(1.0, index=pd.to_datetime(["2024-12-30", "2024-12-31", "2025-01-02", "2026-10-05"]))
    t = vault.taglia(s)
    assert list(t.index.strftime("%Y-%m-%d")) == ["2024-12-30", "2024-12-31"]
    vault.controlla_serie(t)


def test_controlla_serie_rifiuta_il_2025():
    s = pd.Series(1.0, index=pd.to_datetime(["2024-12-31", "2025-01-02"]))
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(s)


def test_fuso_di_new_york():
    # 2025-01-01 03:00 UTC è ancora il 31 dicembre a New York: resta nel periodo di sviluppo
    s = pd.Series(1.0, index=pd.to_datetime(["2025-01-01 03:00"]).tz_localize("UTC"))
    vault.controlla_serie(s)


def test_apertura_una_volta_sola(tmp_path):
    p = tmp_path / "aperture.json"
    with pytest.raises(vault.PeriodoChiuso):
        vault.deve_essere_aperto("P999", p)
    vault.segna_apertura("P999", "prova", p)
    vault.deve_essere_aperto("P999", p)
    with pytest.raises(vault.PeriodoChiuso):
        vault.segna_apertura("P999", "di nuovo", p)

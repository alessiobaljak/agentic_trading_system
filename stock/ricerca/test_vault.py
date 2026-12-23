import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import vault  # noqa: E402


def test_taglia_e_controlla():
    s = pd.Series(1.0, index=pd.date_range("2024-12-30", "2025-01-03"))
    t = vault.taglia(s)
    assert t.index.max() == pd.Timestamp("2024-12-31")
    vault.controlla_serie(t)
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(s)


def test_dalla_159_serve_il_revisore_o_il_proprietario(tmp_path, monkeypatch):
    monkeypatch.setattr(vault, "APERTURE", tmp_path / "aperture.json")
    rapporto = tmp_path / "revisione.md"
    rapporto.write_text("Verdetto: FAIL", encoding="utf-8")
    for quali in ({}, {"revisione": str(tmp_path / "manca.md")}, {"revisione": str(rapporto)}, {"decisione": "  "}):
        with pytest.raises(vault.PeriodoChiuso):
            vault.segna_apertura(159, "prova", **quali)
    rapporto.write_text("Verdetto: PASS", encoding="utf-8")
    vault.segna_apertura(159, "prova", revisione=str(rapporto))
    vault.segna_apertura(160, "prova", decisione="«Apri»")
    assert vault.aperta(159) and vault.aperta(160)
    with pytest.raises(vault.PeriodoChiuso):
        vault.segna_apertura(159, "di nuovo", revisione=str(rapporto))

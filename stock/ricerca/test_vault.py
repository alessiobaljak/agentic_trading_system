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


def test_il_pass_sui_numeri_non_apre_una_prova_che_non_passa(tmp_path, monkeypatch):
    from stock.ricerca import vault as V
    r = tmp_path / "rev.md"; r.write_text("## Verdetto: PASS sui numeri\n"); g = tmp_path / "REGISTRO.md"; g.write_text("| 210 | data | **non passa, 4 condizioni su 7** |\n| 212 | data | passa la lettura; esame intero: passa |\n")
    monkeypatch.setattr(V, "REGISTRO", g); monkeypatch.setattr(V, "APERTURE", tmp_path / "aperture.json")
    try: V.segna_apertura(210, "prova", revisione=str(r)); assert False
    except V.PeriodoChiuso as e: assert "lettura" in str(e)
    V.segna_apertura(212, "prova", revisione=str(r)); assert V.aperta(212) and not V.aperta(210)


def test_dalla_212_serve_anche_l_esame_intero(tmp_path, monkeypatch):
    monkeypatch.setattr(vault, "APERTURE", tmp_path / "aperture.json"); monkeypatch.setattr(vault, "REGISTRO", tmp_path / "REGISTRO.md")
    r = tmp_path / "rev.md"; r.write_text("Verdetto: **PASS**\n", encoding="utf-8")
    (tmp_path / "REGISTRO.md").write_text("| 900 | x | **passa la lettura**; esame intero: no (2018 e 2022 negativi) |\n| 902 | x | **passa la lettura** |\n| 901 | x | **passa la lettura**; esame intero: passa |\n", encoding="utf-8")
    for n in (900, 902):                        # l'esame bocciato, o non scritto, ferma l'apertura
        with pytest.raises(vault.PeriodoChiuso, match="esame intero"):
            vault.segna_apertura(n, "prova", revisione=str(r))
    vault.segna_apertura(901, "prova", revisione=str(r))
    vault.segna_apertura(900, "prova", revisione=str(r), decisione="parole del proprietario")

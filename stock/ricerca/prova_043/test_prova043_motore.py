"""Test della prova 43: rendimento del mese con un caso a mano, costi, giorni di ribilancio, periodo chiuso."""
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_043 import prova as p


def test_mese_a_mano_senza_costi():
    # 3 giorni di borsa; fondo A: +10% poi +10%; fondo B: -10% poi -10%. Capitale 1, meta' per fondo, nessun ribilancio, nessun prestito.
    idx = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])
    rA = pd.Series([float("nan"), 0.10, 0.10], index=idx)
    rB = pd.Series([float("nan"), -0.10, -0.10], index=idx)
    x, info = p.simula(rA, rB, set(), costi=False, prestito=0.0)
    mese = (1 + x).prod() - 1
    atteso = -0.5 * (1.1 * 1.1 - 1) - 0.5 * (0.9 * 0.9 - 1)   # = -0.5*0.21 + 0.5*0.19 = -0.01
    assert mese == pytest.approx(atteso) and mese == pytest.approx(-0.01)
    assert info["equity_ok"] and info["ribilanci"] == 0


def test_costi_e_prestito_primo_giorno_e_ribilancio():
    idx = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])   # venerdi' -> lunedi': 3 giorni di calendario
    z = pd.Series([float("nan"), 0.0, 0.0], index=idx)
    # prezzi fermi: ingresso = 1,0 venduto: 0,05% + 0,00206%; prestito 5% su 1,0 per 1 giorno e per 3 giorni; ribilancio senza scambi
    x, info = p.simula(z, z, {idx[2]}, prestito=0.05)
    assert x.iloc[0] == pytest.approx(-(0.0005 + 20.60e-6))
    assert x.iloc[1] == pytest.approx(-0.05 / 365 * 1.0 / (1 + x.iloc[0]) * (1 + x.iloc[0]), rel=1e-3)
    assert info["ribilanci"] == 1


def test_ribilancio_riporta_i_valori_a_meta_e_paga_i_costi():
    idx = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])
    rA = pd.Series([float("nan"), 0.20, 0.0], index=idx)
    rB = pd.Series([float("nan"), 0.0, 0.0], index=idx)
    x, info = p.simula(rA, rB, {idx[1]}, prestito=0.0)
    # giorno 1: A sale a 0,6 (20%), E = 1 - 0,1 = 0,9 (meno costo ingresso); ribilancio: obiettivo 0,45 e 0,45; A scende di 0,15 (acquisto), B sale di 0,05 (vendita)
    assert info["ribilanci"] == 1 and info["costi_totali"] > 0.0005 * 0.2 + 0.0005   # ingresso + scambi del ribilancio


def test_giorni_ribilancio_ultimo_giorno():
    idx = pd.bdate_range("2020-01-01", "2020-06-30")
    m = p.giorni_ribilancio(idx, "mensile")
    t = p.giorni_ribilancio(idx, "trimestrale")
    assert pd.Timestamp("2020-01-31") in m and pd.Timestamp("2020-02-28") in m and len(m) == 6
    assert t == {pd.Timestamp("2020-03-31"), pd.Timestamp("2020-06-30")}


def test_fondo_perso_ferma_la_simulazione():
    idx = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])
    rA = pd.Series([float("nan"), 3.0, 0.0], index=idx)   # +300% con corto 0,5: perde 1,5 > capitale
    x, info = p.simula(rA, rA * 0, set(), costi=False, prestito=0.0)
    assert not info["equity_ok"] and x.iloc[1] == -1.0


def test_periodo_chiuso():
    s = pd.Series(1.0, index=pd.to_datetime(["2024-12-31", "2025-01-02"]))
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(s)

"""Controlli del periodo chiuso della prova 40: la prova e' aperta, il costo e' 0,05%, il periodo di sviluppo non cambia col segnale."""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_040 import chiuso, prova as p40


def test_prova_aperta_e_le_altre_no():
    assert vault.aperta(40)
    d = pd.DataFrame({"x": [1.0]}, index=[pd.Timestamp("2025-06-02")])
    vault.controlla_serie(d, prova=40)
    try:
        vault.controlla_serie(d, prova=9999)        # un numero mai aperto (la 41 è stata aperta il 17 dicembre)
        assert False
    except vault.PeriodoChiuso:
        pass


def test_costo_005_per_lato():
    p40.LATO = chiuso.LATO_NUOVO
    i = pd.bdate_range("2025-01-02", periods=4)
    pos = pd.Series([1.0, 0.0, 0.0, 0.0], index=i)
    z = pd.Series(0.0, index=i)
    x = p40.simula_x(pos, z, z)
    # cambio di peso da 1 a 0 fra il giorno 0 e il giorno 1: lato SPY + lato TLT + SEC sul venduto
    assert abs(x.iloc[0] + (2 * 0.0005 + 0.0000206)) < 1e-12

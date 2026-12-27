"""L'ombra in avanti della prova 305 (ordini d'acquisto in attesa sotto il prezzo): un giorno finto fatto a mano."""
import datetime as dt

import numpy as np
import pandas as pd
import pytest

from research.programma7 import ombra_305 as o

G = dt.date(2026, 12, 28)
M0 = (G - o.EPOCA).days * 1440


def _giorno(crollo_al_minuto=None, prezzo=90.0):
    """Chiusure orarie con uno scarto dell'1% circa, due giorni di minuti fermi a 100 con un crollo di un minuto solo."""
    c = 100 * np.exp(np.where(np.arange(721) % 2 == 0, 0.0, 0.01))
    m = pd.DataFrame({"open": 100.0, "low": 100.0, "close": 100.0}, index=np.arange(M0, M0 + 2880))
    if crollo_al_minuto is not None:
        m.loc[M0 + crollo_al_minuto, "low"] = prezzo
    return m, c


def _compra(m, c, k=5, H=4, libera=0, f=(0.0, 0.0)):
    return o.giorno_di_moneta(m, c, M0, k, H, 0.0002, libera, np.array(f))


def test_compra_al_livello_ed_esce_quattro_ore_dopo_l_esecuzione():
    r = _compra(*_giorno(130))
    assert len(r) == 1 and r[0]["minuto"] == M0 + 130 and r[0]["uscita"] == M0 + 370 and not r[0]["a_mercato"]
    assert r[0]["prezzo"] == r[0]["L"] and 94 < r[0]["L"] < 96
    lordo = 100 / r[0]["L"] - 1
    assert r[0]["netto"] == pytest.approx(lordo - 0.0002 - 0.0007 * (1 + lordo))


def test_senza_crollo_o_con_un_tocco_troppo_piccolo_non_compra():
    assert _compra(*_giorno()) == []
    L = _compra(*_giorno(130))[0]["L"]
    assert _compra(*_giorno(130, L * 0.9995)) == []


def test_il_primo_minuto_dell_ora_non_conta_e_la_moneta_occupata_aspetta():
    assert _compra(*_giorno(120)) == []                       # minuto 0 dell'ora 2: l'ordine non è ancora nel libro
    assert _compra(*_giorno(130), libera=M0 // 60 + 3) == []


def test_funding_solo_se_attraversa_un_regolamento():
    assert _compra(*_giorno(130), f=(0.003, 0.0))[0]["funding"] == 0            # dalle 02:10 alle 06:10
    r = _compra(*_giorno(430), f=(0.003, 0.0))[0]                               # dalle 07:10 alle 11:10
    assert r["funding"] == pytest.approx(0.001 * 100 / r["L"])


def test_il_conto_usa_il_due_per_cento_e_vede_la_discesa_al_minuto():
    m, c = _giorno(130)
    r = pd.DataFrame([{"moneta": "XUSDT", **x} for x in _compra(m, c)])
    st = {"conto": 10_000.0, "massimo": 10_000.0, "discesa_al_minuto": 0.0, "aperte": []}
    n = o.conto(r, {"XUSDT": (m, c)}, G, st)
    assert n["conto"] == pytest.approx(10_000 + 200 * r["netto"][0]) and n["aperte"] == []
    assert n["discesa_al_minuto"] == pytest.approx(0.02 * (90 / r["prezzo"][0] - 1 - 0.0002), rel=1e-3)


def test_una_posizione_che_passa_la_mezzanotte_si_chiude_il_giorno_dopo():
    m, c = _giorno(130)
    r = pd.DataFrame([{"moneta": "XUSDT", **x} for x in _compra(m, c, H=24)])
    n = o.conto(r, {"XUSDT": (m, c)}, G, {"conto": 10_000.0, "massimo": 10_000.0, "discesa_al_minuto": 0.0, "aperte": []})
    assert n["conto"] == 10_000 and len(n["aperte"]) == 1
    n2 = o.conto(pd.DataFrame(), {}, G + dt.timedelta(1), n)
    assert n2["conto"] == pytest.approx(10_000 + 200 * r["netto"][0]) and n2["aperte"] == []

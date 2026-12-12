"""Prove del codice della prova 27 (dati finti, niente rete): entrata dopo il deposito, un solo evento ogni H giorni, moduli /A esclusi."""
from types import SimpleNamespace

import numpy as np
import pandas as pd

from stock.ricerca.prova_027 import prova as p


def pannello(T=40, N=2):
    date = pd.bdate_range("2020-01-01", periods=T)
    return SimpleNamespace(date=date, C=np.full((T, N), 10.0), ammessi=np.ones((T, N), bool), simboli=np.array(["A", "B"][:N]))


def test_voci_e_moduli():
    righe = [["8-K", "4.02,9.01", "2020-01-10", "", ""], ["8-K/A", "4.02", "2020-01-11", "", ""], ["NT 10-K", "", "2020-01-12", "", ""],
             ["SC 13D/A", "", "2020-01-13", "", ""], ["SC 13D", "", "2020-01-14", "", ""], ["8-K", "2.02", "2020-01-15", "", ""]]
    assert p.date_segnale(righe, "VOCE_4_02") == ["2020-01-10"]
    assert p.date_segnale(righe, "NT_10K") == ["2020-01-12"]
    assert p.date_segnale(righe, "SC_13D") == ["2020-01-14"]
    assert p.date_segnale(righe, "GRUPPO_CONTABILE") == ["2020-01-10", "2020-01-12"]


def test_entrata_dopo_il_deposito_e_un_solo_evento_ogni_H():
    pann = pannello()
    # deposito di venerdi' 2020-01-10 -> entra lunedi' 2020-01-13 (riga 8), tenuta 5: righe 8..12; secondo evento dopo 3 giorni ignorato;
    # terzo evento (deposito lunedi' 20, entra martedi' 21 = riga 14): accettato
    righe = [["8-K", "4.02", d, "", ""] for d in ("2020-01-10", "2020-01-15", "2020-01-20")]
    A, grezzi, entrati = p.attivi({0: righe}, pann, "VOCE_4_02", 5)
    date = pann.date
    assert grezzi == 3 and entrati == 2
    assert list(np.flatnonzero(A[:, 0])) == list(range(8, 13)) + list(range(14, 19))
    assert not A[:, 1].any()
    assert date[8] > pd.Timestamp("2020-01-10")
    p.controlla_ingressi({0: righe}, pann, A, "VOCE_4_02", 5)


def test_titolo_non_ammesso_non_entra():
    pann = pannello()
    pann.ammessi[8, 0] = False
    A, grezzi, entrati = p.attivi({0: [["8-K", "4.02", "2020-01-10", "", ""]]}, pann, "VOCE_4_02", 5)
    assert grezzi == 0 and not A.any()

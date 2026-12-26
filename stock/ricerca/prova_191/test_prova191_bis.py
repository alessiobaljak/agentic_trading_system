"""Prove brevi delle regole dei rinvii della 191 bis."""
import pandas as pd
from stock.ricerca.prova_191 import bis_eventi as E


def menzioni(*righe):
    return pd.DataFrame([{"noto": pd.Timestamp(a), "data": pd.Timestamp(b), "acc": c, "file": "f", "brano": "", "cik": 1, "nome": "x"} for a, c, b in righe])


def finali(g, rinvio=True):
    out, r = E.lega(g, rinvio=lambda *a: rinvio)
    return sorted(d["storia"][-1][1].strftime("%Y-%m-%d") for d in out), r


def test_cinque_giorni_stessa_decisione():
    assert finali(menzioni(("2019-01-02", "a", "2019-06-01"), ("2019-02-02", "b", "2019-06-04")))[0] == ["2019-06-04"]


def test_rinvio_di_tre_mesi_con_e_senza_parola():
    g = menzioni(("2019-01-02", "a", "2019-06-01"), ("2019-05-02", "b", "2019-09-01"))
    assert finali(g)[0] == ["2019-09-01"]
    assert finali(g, rinvio=False)[0] == ["2019-06-01", "2019-09-01"]


def test_annuncio_dopo_la_vecchia_data_non_e_rinvio():
    assert finali(menzioni(("2019-01-02", "a", "2019-06-01"), ("2019-06-10", "b", "2019-09-01")))[0] == ["2019-06-01", "2019-09-01"]


def test_la_vecchia_citata_dopo_annulla_il_rinvio():
    date, r = finali(menzioni(("2019-01-02", "a", "2019-06-01"), ("2019-04-02", "b", "2019-09-01"), ("2019-05-02", "c", "2019-06-01")))
    assert date == ["2019-06-01", "2019-09-01"] and r[0]["annullato"]

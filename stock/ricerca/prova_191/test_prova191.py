"""Prove brevi dell'estrattore, del legame fra annunci e della seduta di entrata (prova 191)."""
import pandas as pd
from stock.ricerca.prova_191 import eventi as E
from stock.ricerca.prova_191 import controlli as C

GIORNO = pd.Timestamp("2019-01-07")


def date(testo):
    return sorted(x[3].strftime("%Y-%m-%d") for x in E.date_in(testo, GIORNO)[1])


def test_data_dopo_e_prima_della_frase():
    assert date("The FDA assigned a PDUFA goal date of May 7, 2019.") == ["2019-05-07"]
    assert date("The FDA has established September 15, 2019 as the Prescription Drug User Fee Act (PDUFA) action date.") == ["2019-09-15"]


def test_data_passata_lontana_o_di_riunione_scartata():
    assert date("The PDUFA date was May 7, 2018.") == []
    assert date("The PDUFA date is May 7, 2021.") == []
    assert date("Under PDUFA, the advisory committee meeting is on May 7, 2019.") == []


def test_rinvio_prende_la_data_nuova():
    assert date("The PDUFA date was extended from March 1, 2019 to June 1, 2019.") == ["2019-06-01"]


def test_lega_rinvio_stesso_farmaco():
    g = pd.DataFrame([{"noto": pd.Timestamp(a), "data": pd.Timestamp(b), "farmaco": "abcmab", "nomi": "abcmab", "estesa": False,
                       "cik": 1, "nome": "x", "acc": "a", "file": "f", "brano": ""} for a, b in (("2019-01-07", "2019-05-07"), ("2019-04-01", "2019-08-07"))])
    d = E.lega(g)
    assert len(d) == 1 and d[0]["storia"][-1][1] == pd.Timestamp("2019-08-07")


def test_entrata_mai_prima_dell_annuncio_e_uscita_due_sedute_prima():
    cal = pd.DatetimeIndex(pd.bdate_range("2019-01-01", "2019-12-31"))
    d = int(cal.searchsorted(pd.Timestamp("2019-06-03")))
    assert C.entrata(cal, [("2019-01-07 17:00", "2019-06-03")], 30) == (d - 30, d - 2)
    t, _ = C.entrata(cal, [("2019-05-20 17:00", "2019-06-03")], 30)          # annuncio tardivo: la seduta dopo
    assert cal[t] == pd.Timestamp("2019-05-21")
    assert C.entrata(cal, [("2019-05-29 09:00", "2019-06-03")], 30) is None  # mancano meno di 5 sedute

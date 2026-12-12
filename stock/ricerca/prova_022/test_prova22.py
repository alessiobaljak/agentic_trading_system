"""Test della prova 22: nessun valore prima della sua data di deposito, giorno di reazione, quarto trimestre, flussi."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_022 import segnali22 as sg


class PannelloFinto:
    def __init__(self, n=40, m=2):
        self.date = pd.bdate_range("2020-01-01", periods=n)
        self.simboli = np.array(["A", "B"][:m])
        self.T = n
        self.C = np.full((n, m), 10.0)
        self.spy = np.full(n, 100.0)


def test_data_reazione():
    # 15:59 a New York (20:59 UTC) = quel giorno; 16:00 = il giorno dopo; sabato = lunedi'
    assert sg.data_reazione("2020-01-29T20:59:00.000Z") == np.datetime64("2020-01-29")
    assert sg.data_reazione("2020-01-29T21:00:00.000Z") == np.datetime64("2020-01-30")
    assert sg.data_reazione("2020-01-31T21:30:00.000Z") == np.datetime64("2020-02-03")   # venerdi' dopo le 16 -> lunedi'
    assert sg.data_reazione("2020-02-01T15:00:00.000Z") == np.datetime64("2020-02-03")   # sabato -> lunedi'
    assert sg.data_reazione("2020-01-29T13:00:00.000Z") == np.datetime64("2020-01-29")   # prima delle 9:30 (8:00 NY)


def test_il_valore_entra_dopo_il_deposito():
    p = PannelloFinto()
    ev = sg.Eventi(p)
    ev.aggiungi_deposito(0, "2020-01-10", 5.0)          # venerdi'
    M = ev.matrice()
    sg.controlla_deposito(ev, M)
    d = p.date
    riga_deposito = int(np.flatnonzero(d == pd.Timestamp("2020-01-10"))[0])
    assert np.isnan(M[:riga_deposito + 1, 0]).all()     # nemmeno il giorno del deposito
    assert M[riga_deposito + 1, 0] == 5.0
    assert np.isnan(M[:, 1]).all()


def test_ultimo_valore_vince_e_scade():
    p = PannelloFinto(n=40)
    ev = sg.Eventi(p)
    ev.aggiungi_deposito(0, "2020-01-03", 1.0, validita_giorni=7)
    ev.aggiungi_deposito(0, "2020-01-20", 2.0)
    M = ev.matrice()
    assert M[1, 0] != M[1, 0] or M[1, 0] == 1.0         # il primo non e' ancora noto il giorno 1 se il deposito e' il 3 (riga 2)
    riga = lambda s: int(np.flatnonzero(p.date == pd.Timestamp(s))[0])
    assert M[riga("2020-01-06"), 0] == 1.0
    assert np.isnan(M[riga("2020-01-15"), 0])           # scaduto dopo 7 giorni, il successivo non c'e' ancora
    assert M[riga("2020-01-21"), 0] == 2.0


def test_ear_valido_63_giorni():
    p = PannelloFinto(n=100)
    ev = sg.Eventi(p)
    ev.aggiungi_riga(0, 10, 63, 0.1, p.date[10].to_datetime64())
    M = ev.matrice()
    assert np.isnan(M[9, 0]) and M[10, 0] == 0.1 and M[72, 0] == 0.1 and np.isnan(M[73, 0])


def test_quarto_trimestre_e_flusso():
    ft = pd.DataFrame([
        ["EarningsPerShareDiluted", "2019-01-01", "2019-03-31", 1.0, "2019-05-01", "10-Q", "USD/shares"],
        ["EarningsPerShareDiluted", "2019-04-01", "2019-06-30", 1.5, "2019-08-01", "10-Q", "USD/shares"],
        ["EarningsPerShareDiluted", "2019-07-01", "2019-09-30", 2.0, "2019-11-01", "10-Q", "USD/shares"],
        ["EarningsPerShareDiluted", "2019-01-01", "2019-12-31", 6.0, "2020-02-15", "10-K", "USD/shares"],
        ["PaymentsForRepurchaseOfCommonStock", "2019-01-01", "2019-03-31", 10.0, "2019-05-01", "10-Q", "USD"],
        ["PaymentsForRepurchaseOfCommonStock", "2019-01-01", "2019-06-30", 25.0, "2019-08-01", "10-Q", "USD"],
        ["PaymentsForRepurchaseOfCommonStock", "2019-01-01", "2019-09-30", 45.0, "2019-11-01", "10-Q", "USD"],
        ["PaymentsForRepurchaseOfCommonStock", "2019-01-01", "2019-12-31", 70.0, "2020-02-15", "10-K", "USD"],
    ], columns=["c", "start", "end", "val", "filed", "form", "unit"])
    t = sg.trimestri_eps(ft)
    assert list(t["val"]) == [1.0, 1.5, 2.0, 1.5]       # il quarto = 6 - (1 + 1,5 + 2)
    assert t["filed"].iloc[-1] == "2020-02-15"
    q = sg.trimestri_flusso(ft, "PaymentsForRepurchaseOfCommonStock")
    assert list(q["val"]) == [10.0, 15.0, 20.0, 25.0]


def test_sue_stagionale():
    # 12 trimestri: EPS cresce di 1 ogni anno -> tutte le differenze 1, deviazione zero -> nessun segnale; con una differenza diversa il segnale c'e'
    fine = pd.date_range("2016-03-31", periods=12, freq="QE")
    eps = [1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4]
    tr = pd.DataFrame({"end": [f.strftime("%Y-%m-%d") for f in fine], "val": eps, "filed": [(f + pd.Timedelta(days=30)).strftime("%Y-%m-%d") for f in fine]})
    d = sg.differenze_eps(tr)
    assert len(d) == 8 and d["sue"].iloc[-1] > 0
    assert d["sue"].iloc[:-1].isna().all()               # servono 8 differenze: solo l'ultima ha la deviazione

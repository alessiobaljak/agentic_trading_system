"""Test brevi della prova 190: python3 -m pytest stock/ricerca/prova_190/test_prova190.py -q"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_190 import classifica as C, conto as K, eventi as V

BLOCCO = ("Prospectus Supplement 3,000,000 Shares Acme Inc. Common Stock The selling stockholders are offering 3,000,000 shares of our common stock. "
          "We will not receive any proceeds from the sale of the shares by the selling stockholders. The underwriter has agreed to purchase the shares "
          "from the selling stockholders at a price of $42.26 per share. ")


def test_blocco_valido_con_prezzo_e_quote():
    r = C.classifica(BLOCCO, "2019-05-03")
    assert r["esito"] == "valido" and r["prezzo"] == 42.26 and r["quote"] == 3_000_000


def test_scartati_misto_preliminare_e_senza_prezzo():
    assert C.classifica(BLOCCO + "We are offering 1,000,000 shares of our common stock.", "2019-05-03")["esito"].startswith("misto")
    assert C.classifica("Subject to Completion " + BLOCCO, "2019-05-03")["esito"] == "preliminare"
    assert C.classifica(BLOCCO.replace(" at a price of $42.26 per share", ""), "2019-05-03")["esito"] == "senza prezzo fisso"


def test_entrata_alle_15_30_e_seduta_corta():
    cal = pd.DatetimeIndex(["2018-11-21", "2018-11-23", "2018-11-26"])
    assert V.seduta_di_entrata(pd.Timestamp("2018-11-21 15:30"), cal) == 0
    assert V.seduta_di_entrata(pd.Timestamp("2018-11-21 15:31"), cal) == 1
    assert V.seduta_di_entrata(pd.Timestamp("2018-11-23 12:45"), cal) == 2          # seduta che chiude alle 13:00
    assert V.seduta_di_entrata(pd.Timestamp("2018-11-24 09:00"), cal) == 2


def test_un_evento_ogni_cinque_sedute():
    d = pd.DataFrame({"cik": [1, 1, 1], "acc": list("abc"), "accettato": pd.to_datetime(["2019-01-02", "2019-01-07", "2019-01-09"]), "e": [0, 4, 5]})
    assert list(V.raggruppa(d).acc) == ["a", "c"]


def test_universo_solo_sedute_prima():
    cal = pd.bdate_range("2019-01-01", periods=30)
    raw = pd.DataFrame({"Close": 10.0, "Volume": 2e6}, index=cal); raw.iloc[25:] = 1.0
    assert V.misura_universo(raw, cal[25], cal) == (10.0, 2e7)
    assert V.misura_universo(raw, cal[10], cal) is None


def test_conto_senza_debito_venti_posti_e_spese():
    n, m = 30, 25
    P = np.full((n, m), 10.0); B = np.ones((n, m), bool); S = np.full(n, 100.0)
    ev = [dict(e=2, col=c, ordine=float(c)) for c in range(m)]
    r, aperti, oper = K.simula(ev, P, B, S, 0, 10)
    assert aperti.max() == 20 and {o["col"] for o in oper} == set(range(5, 25))
    assert -0.01 < float(np.prod(1 + r) - 1) < 0
    assert all(o["x"] == 12 for o in oper) and aperti[12] == 0


def test_scarto_dei_simboli_riusati():
    from stock.ricerca.prova_190 import prova as P
    ev = pd.DataFrame({"stato": ["ok"] * 5 + ["senza simbolo"], "prezzo": [8.5, 11.5, 8.4, 11.6, "", 10], "chiusura_prima": [10.0] * 6})
    nuovo, via = P.scarto(ev)
    assert list(nuovo.stato) == ["ok", "ok", "simbolo riusato", "simbolo riusato", "simbolo riusato", "senza simbolo"] and len(via) == 3


def test_errore_per_giorno():
    from stock.ricerca.prova_190 import prova as P
    r = P.per_giorno(pd.DataFrame({"e": [1, 1, 2, 3], "x": [0.02, 0.02, -0.01, 0.01]}), "x")
    assert r["giorni"] == 3 and abs(r["media"] - 0.01) < 1e-12 and r["errore"] > 0

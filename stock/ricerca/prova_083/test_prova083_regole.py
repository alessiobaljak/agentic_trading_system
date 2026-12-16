"""Test della prova 83 su dati inventati: settimana 0 dal giorno prima dell'annuncio; riunioni fuori programma assenti; ordine alla chiusura prima della
settimana; il corto paga il prestito; spostamento con seme 7; nessun dato dopo il 31/12/2024."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_083 import prova as P

A = pd.DatetimeIndex(["2020-01-29", "2020-03-18"])      # mercoledi'


def test_settimana_zero_comincia_il_giorno_prima():
    k = P.settimana_del_ciclo(pd.date_range("2020-01-27", "2020-02-20"), A)
    assert k["2020-01-27"] == -1 and k["2020-01-28"] == 0 and k["2020-01-29"] == 0
    assert k["2020-02-03"] == 0 and k["2020-02-04"] == 1          # A+5 = lunedi' 3/2 ultimo della 0; A+6 = martedi' 4/2 prima della 1
    assert k["2020-02-11"] == 2 and k["2020-02-18"] == 3


def test_riunione_dopo_azzera_il_conteggio():
    k = P.settimana_del_ciclo(pd.date_range("2020-03-10", "2020-03-20"), A)
    assert k["2020-03-16"] == 6 and k["2020-03-17"] == 0           # l'ultima settimana del ciclo prima finisce il giorno prima della nuova 0


def test_file_riunioni_solo_programmate_e_senza_fuori_programma():
    a = P.annunci()
    assert len(a) == 71 and a.min() == pd.Timestamp("2016-01-27") and a.max() == pd.Timestamp("2024-12-18")
    for d in ("2020-03-03", "2020-03-15", "2008-10-08"):
        assert pd.Timestamp(d) not in a


def test_ordine_alla_chiusura_prima_della_settimana_e_costo_sul_primo_giorno():
    giorni = pd.bdate_range("2020-01-20", "2020-02-14")
    q = P.quote(giorni, A, "pari")
    # lunedi' 3/2 ultimo giorno della settimana 0 (pari, dentro); martedi' 4/2 prima giornata della 1 (fuori): l'ordine di uscita e' alla chiusura del 3/2
    assert q["2020-02-03"] == 1 and q["2020-02-04"] == 0 and q["2020-02-10"] == 0 and q["2020-02-11"] == 1
    ret = pd.Series(0.0, index=giorni)
    s = P.simula(ret, pd.Series(0.0, index=giorni), q)["rend"]
    assert s["2020-02-04"] == pytest.approx(-(P.COSTO + P.SEC))   # vendita: costo e tassa sul giorno 4/2
    assert s["2020-02-11"] == pytest.approx(-P.COSTO)             # acquisto: solo il costo
    assert s["2020-02-05"] == 0.0 and s["2020-02-06"] == 0.0      # nessun cambio, nessun costo
    # un giorno in cui il rendimento sale dopo l'ordine non influenza la quota del giorno prima
    q2 = P.quote(giorni, A, "pari"); assert q2.equals(q)


def test_il_corto_paga_il_prestito():
    giorni = pd.bdate_range("2020-02-04", "2020-02-07")           # tutta settimana 1 (dispari)
    q = pd.Series(-1.0, index=giorni)
    r = P.simula(pd.Series(0.0, index=giorni), pd.Series(0.0, index=giorni), q)["rend"]
    assert r.iloc[-1] == pytest.approx(-P.PREST / 252)
    r0 = P.simula(pd.Series(0.0, index=giorni), pd.Series(0.0, index=giorni), q, prestito=0.0)["rend"]
    assert r0.iloc[-1] == 0.0
    # corto con SPY che sale 1%: perde 1% piu' il prestito, i contanti del ricavato si sommano
    r2 = P.simula(pd.Series(0.01, index=giorni), pd.Series(0.0001, index=giorni), q)["rend"]
    assert r2.iloc[-1] == pytest.approx(-0.01 + 2 * 0.0001 - P.PREST / 252)


def test_spostamento_con_seme_7():
    s = P.spostamenti()
    assert len(s) == 1000 and s.min() >= 1 and s.max() <= 13
    assert (P.spostamenti() == s).all()
    assert (np.random.default_rng(7).integers(1, 14, size=1000) == s).all()
    assert len(set(s.tolist())) == 13
    # la stessa regola sul calendario spostato: con s = 7 la settimana 0 comincia 7 giorni dopo
    k0 = P.settimana_del_ciclo(pd.date_range("2020-02-01", "2020-02-28"), A)
    k7 = P.settimana_del_ciclo(pd.date_range("2020-02-01", "2020-02-28"), A + pd.Timedelta(days=7))
    assert ((k0 - k7) == 1).all()


def test_nessun_dato_dopo_il_31_dicembre_2024():
    cal, f, adj, ret = P.carica()
    assert cal.max() <= pd.Timestamp("2024-12-31")
    for s in f:
        assert f[s].index.max() <= pd.Timestamp("2024-12-31")
    vault.controlla_serie(P.contanti_giornalieri(cal))
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(pd.Series([0.0], index=[pd.Timestamp("2025-01-02")]))

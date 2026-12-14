"""Prova 49: il calendario (venerdì -> lunedì, feste) e l'assenza di sguardo nel futuro."""
import pandas as pd

from stock.ricerca.prova_049.prova import giorno_ordine, pubblicazione, punteggi_noti, z_per_lunedi

GIORNI = pd.bdate_range("2013-01-01", "2013-12-31").drop(pd.Timestamp("2013-01-21"))   # lunedì 21/1/2013 festa di borsa


def test_pubblicazione_il_venerdi():
    assert pubblicazione("2013-06-04") == pd.Timestamp("2013-06-07")     # martedì -> venerdì stessa settimana
    assert pubblicazione("2012-12-24") == pd.Timestamp("2012-12-28")     # rapporto datato lunedì


def test_venerdi_festa_pubblica_il_lunedi_dopo():
    assert pubblicazione("2020-12-21") == pd.Timestamp("2020-12-28")     # venerdì 25/12 festa
    assert pubblicazione("2023-07-03") == pd.Timestamp("2023-07-07")     # venerdì normale


def test_ordine_il_lunedi_o_primo_giorno_aperto():
    assert giorno_ordine("2013-06-10", GIORNI) == pd.Timestamp("2013-06-10")
    assert giorno_ordine("2013-01-21", GIORNI) == pd.Timestamp("2013-01-22")   # lunedì festa -> martedì


def test_nessuno_sguardo_avanti():
    d = pd.date_range("2011-01-04", periods=200, freq="7D")        # martedì
    n = pd.Series([float(i % 17) for i in range(200)], index=d)
    tab = punteggi_noti(n)
    r = d[170]
    pub = tab.loc[r, "pubblicazione"]
    assert pub == r + pd.Timedelta(days=3)
    lunedi_dopo = pub + pd.Timedelta(days=3)
    # il lunedì dopo la pubblicazione vede il rapporto r, il lunedì della settimana stessa (prima del venerdì) no
    assert z_per_lunedi(tab, lunedi_dopo) == tab.loc[r, "z"]
    assert z_per_lunedi(tab, r - pd.Timedelta(days=1)) == tab.loc[d[169], "z"]
    # il lunedì stesso della pubblicazione (pub di lunedì per festa) non vede il rapporto: strettamente prima
    assert z_per_lunedi(tab, pub) == tab.loc[d[169], "z"]
    # la finestra non piena non dà peso
    assert pd.isna(tab["z"].iloc[154]) and pd.notna(tab["z"].iloc[155])

"""Test della prova 31. Lanciare: python3 -m pytest stock/ricerca/prova_031/test_universo.py -q"""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_031 import universo as un

G = np.arange("2019-01-01", "2020-12-31", dtype="datetime64[D]")
G = G[(G.astype("datetime64[D]").astype(int) + 4) % 7 < 5]           # solo giorni feriali


def mondo(split_giorno=None, fattore=2.0, prezzo=100.0):
    """Un titolo X: prezzo non aggiustato 100 (50 dopo un frazionamento 2:1). Close con frazionamenti = prezzo storico ricalcolato in unita' finali."""
    T = len(G)
    raw = np.full(T, prezzo)
    adj = np.full(T, prezzo)
    if split_giorno is not None:
        dopo = G >= np.datetime64(split_giorno)
        raw = np.where(dopo, prezzo / fattore, prezzo)
        adj = np.full(T, prezzo / fattore)                           # tutto riportato alle unita' di oggi (come Alpaca 'split')
    return raw[:, None], (adj / raw)[:, None]


def test_nessun_prezzo_aggiustato_per_frazionamenti_futuri():
    """Il valore di borsa al giorno d non cambia se dopo d c'e' un frazionamento (l'errore della prova 22)."""
    fatti = {"X": (np.array(["2019-02-01"], "datetime64[D]"), np.array([1000.0]))}
    d = np.datetime64("2019-06-03")
    raw0, a0 = mondo()
    v0, _ = un.valore_di_borsa_mese(d, G, raw0, a0, fatti, ["X"], {"X"})
    raw1, a1 = mondo(split_giorno="2020-03-02")                    # 2:1 nel futuro
    v1, _ = un.valore_di_borsa_mese(d, G, raw1, a1, fatti, ["X"], {"X"})
    assert v0[0] == pytest.approx(1000 * 100) == pytest.approx(v1[0])
    # con il prezzo aggiustato per il futuro (l'errore) il valore sarebbe dimezzato: il test lo distingue
    assert 1000 * (100 / 2) != pytest.approx(v1[0])


def test_frazionamento_fra_deposito_e_giorno_corregge_le_azioni():
    """Fatto depositato prima di un frazionamento 2:1, d dopo: le azioni si raddoppiano, il prezzo e' quello nuovo (non aggiustato)."""
    fatti = {"X": (np.array(["2019-02-01"], "datetime64[D]"), np.array([1000.0]))}
    raw, a = mondo(split_giorno="2019-04-01")
    v, _ = un.valore_di_borsa_mese(np.datetime64("2019-06-03"), G, raw, a, fatti, ["X"], {"X"})
    assert v[0] == pytest.approx(2000 * 50)


def test_fatto_depositato_il_giorno_d_non_si_usa_e_fatto_vecchio_escluso():
    raw, a = mondo()
    d = np.datetime64("2019-06-03")
    fatti = {"X": (np.array(["2019-06-03"], "datetime64[D]"), np.array([1000.0]))}
    v, m = un.valore_di_borsa_mese(d, G, raw, a, fatti, ["X"], {"X"})
    assert np.isnan(v[0]) and m[0] == "senza_fatto"
    fatti = {"X": (np.array(["2018-01-02"], "datetime64[D]"), np.array([1000.0]))}
    v, m = un.valore_di_borsa_mese(d, G, raw, a, fatti, ["X"], {"X"})
    assert m[0] == "fatto_vecchio"
    v, m = un.valore_di_borsa_mese(d, G, raw, a, {}, ["X"], set())
    assert m[0] == "senza_cik"


def test_il_prezzo_e_quello_del_giorno_prima_di_d():
    raw, a = mondo()
    i = int(np.searchsorted(G, np.datetime64("2019-06-03")))
    raw[i, 0] = 1.0                                                  # il prezzo di d e' diverso: non conta
    raw[i - 1, 0] = 100.0
    fatti = {"X": (np.array(["2019-02-01"], "datetime64[D]"), np.array([10.0]))}
    v, _ = un.valore_di_borsa_mese(np.datetime64("2019-06-03"), G, raw, a, fatti, ["X"], {"X"})
    assert v[0] == pytest.approx(1000.0)


def test_senza_dati_prima_del_deposito_escluso_e_prezzo_sotto_5():
    raw, a = mondo()
    fatti = {"X": (np.array(["2018-12-20"], "datetime64[D]"), np.array([10.0]))}      # prima dell'inizio dei dati
    v, m = un.valore_di_borsa_mese(np.datetime64("2019-06-03"), G, raw, a, fatti, ["X"], {"X"})
    assert m[0] == "senza_fattore_frazionamento"
    raw2, a2 = mondo(prezzo=4.0)
    fatti = {"X": (np.array(["2019-02-01"], "datetime64[D]"), np.array([10.0]))}
    v, m = un.valore_di_borsa_mese(np.datetime64("2019-06-03"), G, raw2, a2, fatti, ["X"], {"X"})
    assert m[0] == "prezzo_sotto_5"


def test_classifica_parita_alfabetica():
    val = np.array([5.0, 7.0, np.nan, 7.0])
    assert list(un.classifica_mese(val, ["B", "C", "D", "A"], 2)) == [3, 1]


@pytest.mark.skipif(not (un.DATI / "p20_raw_universo.csv.gz").exists(), reason="dati non in casa")
def test_aapl_reale_senza_futuro():
    """AAPL (frazionamento 4:1 del 31 agosto 2020): a gennaio 2019 il valore deve essere quello di allora (circa 0,7-0,8 mila miliardi),
    non quattro volte meno; a settembre 2020 circa 2 mila miliardi."""
    sc = {"AAPL": 320193}
    fatti = un.fatti_azioni(sc, ["AAPL"])
    gg, Craw, A = un.prezzi_raw_e_fattore(["AAPL"], None)
    Af = pd.DataFrame(A).ffill().to_numpy()
    giorni = gg.to_numpy("datetime64[D]")
    for d, lo, hi in (("2019-02-01", 6e11, 9.5e11), ("2020-09-01", 1.8e12, 2.6e12)):
        v, m = un.valore_di_borsa_mese(np.datetime64(d), giorni, Craw, Af, fatti, ["AAPL"], {"AAPL"})
        assert lo < v[0] < hi, (d, v[0], m)

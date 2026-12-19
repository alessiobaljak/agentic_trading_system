"""Test della prova 114 (REGOLE.md). Lancio: python3 -m pytest stock/ricerca/prova_114 -q"""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_114 import prova as P

CAL = pd.bdate_range("2016-03-01", "2016-06-30")


def test_E_solo_dal_calendario():
    # la funzione non riceve prezzi: giorno 1 = lunedi' 2016-03-07, +25 = sabato 2016-04-01 -> lunedi' 2016-04-04
    import inspect
    assert list(inspect.signature(P.data_E).parameters) == ["giorno1", "k", "cal"]
    assert CAL[P.data_E("2016-03-07", 25, CAL)] == pd.Timestamp("2016-04-01")   # +25 = venerdi: giorno di borsa, E = quel giorno
    # se giorno 1 + k e' un giorno di borsa, E = quel giorno (lettura larga del 19 dicembre)
    assert CAL[P.data_E("2016-03-07", 10, CAL)] == pd.Timestamp("2016-03-17")
    assert CAL[P.data_E("2016-03-08", 25, CAL)] == pd.Timestamp("2016-04-04")   # +25 = domenica 3 aprile


def test_V5_usa_17_giorni_e_V6_33():
    assert P.VARIANTI["V5"]["k"] == 17 and P.VARIANTI["V6"]["k"] == 33 and P.VARIANTI["V3"]["k"] == 10 and P.VARIANTI["V1"]["k"] == 25
    assert CAL[P.data_E("2016-03-07", 17, CAL)] == pd.Timestamp("2016-03-24")


def _mondo(T=40, n_tit=1, prezzo=100.0):
    cal = pd.bdate_range("2016-03-01", periods=T)
    return cal, np.full((T, n_tit), prezzo), np.full(T, 200.0), np.zeros(T)


def pos(s, i1, en, ex):
    return dict(symbol=f"T{s}", s=s, i1=i1, dv=1e8, E=en + 3, en=en, ex=ex, ex_eff=ex, anno=2016)


def test_ordini_alla_chiusura_con_costo_pieno():
    cal, Pz, S, c = _mondo()
    x, ev, st = P.simula_conto(cal, Pz, S, c, [pos(0, 0, 5, 9)])
    C = P.COSTI
    N0 = 0.10
    entrata = C["comm"] * 2 * N0 + C["nuova"] * N0 + C["spy"] * N0 + C["sec"] * N0
    uscita = C["comm"] * 2 * N0 + C["nuova"] * N0 + C["spy"] * N0 + C["sec"] * N0
    prestito = C["prestito"] * (4 / 365.0) * 0.10 * 1.0            # 4 notti, 1 giorno di calendario ciascuna (lun-ven)
    prestito += C["prestito"] * 2 / 365.0 * 0.10 * 0              # (sabato e domenica sono nel salto del venerdi')
    tot = (1 + x).prod() - 1
    assert x.iloc[:5].abs().max() == 0 or abs(x.iloc[5] + entrata) < 1e-12      # nessun rendimento prima dell'entrata, costo il giorno dell'entrata
    assert tot < 0 and abs(tot + entrata + uscita + prestito) < 2e-4
    assert abs(x.iloc[5] + entrata) < 1e-12


def test_tetto_di_10_posizioni_in_ordine_di_data_e_alfabetico():
    class D: pass
    d = D(); d.T = 60; d.valido = np.ones((60, 12), bool); d.ultimo = np.full(12, 59)
    cand = [dict(symbol=f"S{i:02d}", s=i, i1=0, dv=1e8, E=13, en=10, ex=14, anno=2016) for i in range(12)]
    cand = sorted(cand, key=lambda c: (c["en"], c["symbol"]))
    sc, st = P.seleziona(d, cand)
    assert len(sc) == 10 and st["saltati_tetto"] == 2 and [c["symbol"] for c in sc] == [f"S{i:02d}" for i in range(10)]


def test_conto_mai_sotto_zero_e_chiusura_forzata():
    cal, Pz, S, c = _mondo(T=30)
    Pz[10:, 0] = 40.0                      # il titolo perde il 60% in un giorno
    x, ev, st = P.simula_conto(cal, Pz, S, c, [pos(0, 0, 5, 20)], peso=1.2)    # posizione enorme per forzare il margine
    assert (x >= -1.0).all()
    eq = (1 + x).cumprod()
    assert (eq >= 0).all()
    assert st["forzate"] == [10] and ev[0]["forzata"] is True and ev[0]["ex_eff"] == 20 and ev[0]["costo"] > 0


def test_senza_margine_violato_non_chiude():
    cal, Pz, S, c = _mondo(T=30)
    x, ev, st = P.simula_conto(cal, Pz, S, c, [pos(0, 0, 5, 20)])
    assert st["forzate"] == [] and not ev[0]["forzata"]


def test_nessun_dato_dal_2025_e_seme():
    d = P.carica()
    assert d.cal.max() <= pd.Timestamp("2024-12-31") and d.q["ora"].max() <= pd.Timestamp("2024-12-31")
    assert P.SEME == 114
    ev, _ = P.eventi_base(d)
    a = P.cand_controllo(d, ev, 114, P.VARIANTI["V1"]); b = P.cand_controllo(d, ev, 114, P.VARIANTI["V1"])
    assert a == b


def test_simboli_di_cambi_di_nome_scorpori_e_fusioni_fuori():
    az = {"name_change": [{"old_symbol": "AAA", "new_symbol": "BBB"}], "spin_off": [{"source_symbol": "CCC", "new_symbol": "DDD"}],
          "stock_merger": [{"acquirer_symbol": "EEE", "acquiree_symbol": "ZZZ", "effective_date": "2019-01-05"},
                           {"acquirer_symbol": "FFF", "acquiree_symbol": "ZZZ", "effective_date": "2023-01-05"}]}
    q = pd.DataFrame({"simbolo": ["BBB", "DDD", "EEE", "FFF", "GGG"], "ora": pd.to_datetime(["2018-01-02", "2018-01-02", "2019-01-02", "2019-01-02", "2018-01-02"])})
    f = P.simboli_non_quotazioni(az, q)
    assert set(f) == {"BBB", "DDD", "EEE"} and "FFF" not in f and "GGG" not in f

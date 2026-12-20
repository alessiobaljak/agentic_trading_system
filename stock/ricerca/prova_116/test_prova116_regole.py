"""Test della prova 116: percentile solo sui 504 giorni prima, ordine all'apertura di t+2, conto mai sotto zero e chiusura forzata, niente dal 2025, seme 116, file con data di scarico."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_116 import prova as P


def _serie(n=700, seed=3):
    g = np.random.default_rng(seed)
    return g.normal(size=n), g.normal(size=n)


def test_percentile_solo_sui_504_giorni_prima_di_t():
    d, g = _serie()
    a = P.segnali(d, g)
    t = 650
    d2, g2 = d.copy(), g.copy()
    d2[t + 1:] = 99.0; g2[t + 1:] = -99.0                  # il futuro cambia: il segnale di t no
    assert (P.segnali(d2, g2).iloc[t][["D50", "D20", "G20"]] == a.iloc[t][["D50", "D20", "G20"]]).all()
    d3 = d.copy(); d3[:t - 504] = 99.0                      # prima della finestra: nessun effetto
    assert (P.segnali(d3, g)["D50"].iloc[t]) == a["D50"].iloc[t]
    d4 = d.copy(); d4[t] = 1e6                              # t escluso dalla finestra: il suo valore non sposta la soglia
    assert P.segnali(d4, g)["D50"].iloc[t] and not P.segnali(d, g).iloc[:504]["valido"].any()


def test_ordine_all_apertura_di_t_piu_2():
    cal = pd.bdate_range("2020-01-01", periods=10)
    tg = pd.Series(0.0, index=cal); tg.iloc[3] = 1.0; tg.iloc[4:] = 1.0
    w = P.sul_calendario(tg, cal)
    assert w.iloc[4] == 0.0 and w.iloc[5] == 1.0           # segnale a t=3: non vale a t+1 (4), vale a t+2 (5)
    assert P.sul_calendario(tg, cal, 1).iloc[4] == 1.0


def test_conto_mai_sotto_zero_e_chiusura_forzata():
    n = 4
    rn = np.zeros(n); ri = np.array([0.0, 0.6, 0.0, 0.0]); c = np.zeros(n)
    r = P.simula(np.array([-1.0, -1.0, -1.0, -1.0]), rn, ri, c)   # corto 100%, SPY +60% in un giorno: conto sotto il margine
    assert r["forzate"] == [1] and not r["morto"]
    assert (np.cumprod(1 + r["x"]) > 0).all() and r["x"][1] > -1.0
    ri2 = np.array([0.0, 1.6, 0.0, 0.0])                            # +160%: conto a zero, non sotto
    r2 = P.simula(np.array([-1.0] * n), rn, ri2, c)
    assert r2["morto"] and (np.cumprod(1 + r2["x"]) >= 0).all() and r2["x"][1] == -1.0


def test_niente_dal_2025():
    assert P.carica_dix().index.max() <= pd.Timestamp("2024-12-31")
    assert P.carica_spy().index.max() <= pd.Timestamp("2024-12-31")


def test_seme_116_riproduce():
    out = np.r_[np.zeros(100, bool), np.ones(30, bool), np.zeros(70, bool), np.ones(20, bool), np.zeros(80, bool)]
    a = P.caso_blocchi(out, np.random.default_rng(P.SEME)); b = P.caso_blocchi(out, np.random.default_rng(P.SEME))
    assert P.SEME == 116 and (a == b).all() and a.sum() == out.sum()


def test_file_salvato_con_la_data_di_scarico():
    t = (P.DATI / "scarico.txt").read_text()
    assert "scaricato_il_utc=2026-12-" in t and (P.DATI / "DIX_raw.csv").exists()
